"""Mini Git 요구사항 확인 테스트.

실행 (레포 맨 위 폴더에서):
    python3 -m unittest

시간이 들어가는 출력(LOG)은 '가짜 시계'를 넣어 항상 같은 결과가 나오게 한다.
가짜 시계는 2026-01-01 09:00:00 에서 시작해 커밋할 때마다 1분씩 흐른다.
"""

import ast
import io
import os
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from unittest import mock

import main
from main import MiniGitCLI, parse_line
from minigit.graph import bfs_distances, bfs_order, find_ancestors, shortest_path, topological_order
from minigit.index import InvertedIndex, tokenize
from minigit.repository import Repository
from minigit.sorting import merge_sort

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# README '따라 치며 검증하기'와 같은 명령. 커밋 hash는 항상 아래 4개가 나온다.
C1, C2, C3, C4 = "356a192", "da4b923", "77de68d", "1b64538"
STORY = [
    'init "Alice"',
    'commit "Initial commit"',        # C1  main
    "branch feature",
    "switch feature",
    'commit "Add login feature"',     # C2  feature
    "switch main",
    'commit "Add payment feature"',   # C3  main
    'init "Bob"',
    'commit "Fix login bug"',         # C4  main (Bob)
]


def fake_clock():
    """부를 때마다 1분씩 흐르는 시계."""
    now = [datetime(2026, 1, 1, 8, 59, 0)]

    def tick():
        now[0] += timedelta(minutes=1)
        return now[0]

    return tick


def new_cli(lines=()):
    cli = MiniGitCLI(clock=fake_clock())
    for line in lines:
        cli.execute(line)
    return cli


def is_ordered(values):
    """앞의 값이 뒤의 값보다 크지 않은가 (정렬 표준 API 없이 확인)."""
    return all(values[i] <= values[i + 1] for i in range(len(values) - 1))


def graph_fns(parents):
    """{노드: [부모]} 표에서 부모/자식/무방향 이웃 함수를 만든다."""
    children = {node: [] for node in parents}
    for node, ps in parents.items():
        for p in ps:
            children[p].append(node)
    return parents.__getitem__, children.__getitem__, lambda n: parents[n] + children[n]


# 다이아몬드: a <- b, a <- c, (b, c) <- d   (d는 부모가 둘인 merge 모양)
DIAMOND = {"a": [], "b": ["a"], "c": ["a"], "d": ["c", "b"]}


class TestGraph(unittest.TestCase):
    def test_bfs_visits_near_nodes_first_and_once(self):
        _, _, both = graph_fns(DIAMOND)
        order = bfs_order("a", both)
        self.assertEqual(order[0], "a")
        self.assertEqual(order[-1], "d")              # 가장 먼 d가 마지막
        self.assertEqual(len(order), 4)               # 두 길로 만나는 d도 한 번만

    def test_ancestors_all_and_no_duplicates(self):
        parents_of, _, _ = graph_fns(DIAMOND)
        found = find_ancestors("d", parents_of)
        self.assertEqual(len(found), 3)               # a를 두 길로 만나도 한 번만
        self.assertEqual(set(found), {"a", "b", "c"})
        self.assertEqual(find_ancestors("a", parents_of), [])

    def test_shortest_path_picks_smallest_when_tied(self):
        _, _, both = graph_fns(DIAMOND)
        self.assertEqual(shortest_path("a", "d", both), ["a", "b", "d"])   # a->b->d < a->c->d
        self.assertEqual(shortest_path("d", "a", both), ["d", "b", "a"])
        self.assertEqual(shortest_path("b", "b", both), ["b"])

    def test_shortest_path_none_when_disconnected(self):
        _, _, both = graph_fns({"a": [], "b": ["a"], "x": []})
        self.assertIsNone(shortest_path("a", "x", both))

    def test_early_stop_gives_same_distances_on_the_path(self):
        # 일렬로 긴 그래프: n0 <- n1 <- ... <- n29
        chain = {f"n{i:02d}": ([f"n{i - 1:02d}"] if i else []) for i in range(30)}
        _, _, both = graph_fns(chain)
        full = bfs_distances("n29", both)
        early = bfs_distances("n29", both, stop_at="n27")
        self.assertEqual(len(full), 30)               # 멈추지 않으면 30개 전부 본다
        self.assertEqual(len(early), 3)               # 멈추면 n29, n28, n27 만 본다
        for node, d in early.items():
            self.assertEqual(d, full[node])
        self.assertEqual(shortest_path("n27", "n29", both), ["n27", "n28", "n29"])

    def test_topological_order_parents_first(self):
        parents_of, children_of, _ = graph_fns(DIAMOND)
        order = topological_order(list(DIAMOND), parents_of, children_of)
        for node, ps in DIAMOND.items():
            for p in ps:
                self.assertLess(order.index(p), order.index(node))

    def test_topological_order_detects_cycle(self):
        cycle = {"x": ["y"], "y": ["x"]}
        parents_of, children_of, _ = graph_fns(cycle)
        with self.assertRaises(ValueError):
            topological_order(list(cycle), parents_of, children_of)


class TestSorting(unittest.TestCase):
    def test_sorts_and_keeps_input(self):
        data = [38, 27, 43, 3, 9, 82, 10]
        result = merge_sort(data, key=lambda x: x)
        self.assertTrue(is_ordered(result))
        self.assertEqual(len(result), len(data))
        self.assertEqual(data, [38, 27, 43, 3, 9, 82, 10])    # 원본은 그대로
        self.assertEqual(merge_sort([], key=lambda x: x), [])

    def test_stable_same_key_keeps_original_order(self):
        data = [("zoe", 1), ("alice", 2), ("zoe", 3), ("bob", 4), ("alice", 5)]
        result = merge_sort(data, key=lambda pair: pair[0])
        self.assertEqual(result, [("alice", 2), ("alice", 5), ("bob", 4), ("zoe", 1), ("zoe", 3)])

    def test_key_changes_the_order(self):
        data = [("b", 2), ("a", 3), ("c", 1)]
        self.assertEqual([p[0] for p in merge_sort(data, key=lambda p: p[0])], ["a", "b", "c"])
        self.assertEqual([p[1] for p in merge_sort(data, key=lambda p: p[1])], [1, 2, 3])


class TestIndex(unittest.TestCase):
    def test_tokenize_split_and_lower(self):
        self.assertEqual(tokenize("Add  Login feature"), ["add", "login", "feature"])

    def test_same_word_twice_is_indexed_once(self):
        index = InvertedIndex()
        for word in tokenize("fix fix bug"):
            index.add(word, "h1")
        self.assertEqual(index.get("fix"), ["h1"])
        self.assertEqual(index.get("nothing"), [])


class TestCommands(unittest.TestCase):
    def test_init_sets_branch_head_user(self):
        cli = new_cli()
        out = cli.execute('INIT "Alice"')
        self.assertEqual(out, "Initialized repository.\nCurrent branch: main\nCurrent user: Alice")
        self.assertEqual(cli.repo.head, "main")
        self.assertEqual(cli.repo.branches, {"main": None})
        self.assertEqual(cli.repo.user, "Alice")

    def test_commit_goes_to_current_branch(self):
        cli = new_cli(STORY[:4])
        self.assertEqual(cli.execute('commit "Add login feature"'), f"[feature {C2}] Add login feature")
        self.assertEqual(cli.repo.branches, {"main": C1, "feature": C2})
        self.assertEqual(cli.repo.commits[C2].parents, [C1])

    def test_branches_grow_separately(self):
        repo = new_cli(STORY).repo
        self.assertEqual(repo.branches, {"main": C4, "feature": C2})
        self.assertEqual(repo.commits[C3].parents, [C1])     # C2가 아니라 C1에서 갈라진다
        self.assertEqual(repo.commits[C4].parents, [C3])
        self.assertEqual(repo.commits[C4].author, "Bob")
        self.assertEqual(repo.children[C1], [C2, C3])

    def test_commit_fields(self):
        commit = new_cli(STORY).repo.commits[C1]
        self.assertEqual((commit.hash, commit.message, commit.author, commit.parents),
                         (C1, "Initial commit", "Alice", []))
        self.assertEqual(commit.timestamp, datetime(2026, 1, 1, 9, 0, 0))

    def test_log_parents_before_children(self):
        cli = new_cli(STORY)
        order = [c.hash for c in cli.repo.log_topological()]
        self.assertEqual(order, [C1, C2, C3, C4])
        for commit in cli.repo.commits.values():
            for parent in commit.parents:
                self.assertLess(order.index(parent), order.index(commit.hash))
        out = cli.execute("log")
        self.assertIn(f"commit {C2} (Alice, 2026-01-01 09:01:00) [feature]", out)
        self.assertIn(f"commit {C4} (Bob, 2026-01-01 09:03:00) [HEAD -> main]", out)
        self.assertEqual(new_cli(STORY[:1]).execute("log"), "No commits yet.")

    def test_path(self):
        cli = new_cli(STORY)
        self.assertEqual(cli.execute(f"path {C2} {C4}"), f"Path: {C2} -> {C1} -> {C3} -> {C4}")
        self.assertEqual(cli.execute(f"path {C1} {C3}"), f"Path: {C1} -> {C3}")
        self.assertEqual(cli.execute(f"path {C3} {C3}"), f"Path: {C3}")

    def test_no_path_between_unconnected_commits(self):
        cli = new_cli(['init "Alice"', "branch island", 'commit "Initial commit"',
                       "switch island", 'commit "Island root"'])
        self.assertEqual(cli.repo.commits[C2].parents, [])
        self.assertEqual(cli.execute(f"path {C1} {C2}"), "No path")

    def test_ancestors(self):
        cli = new_cli(STORY)
        self.assertEqual([c.hash for c in cli.repo.ancestors(C4)], [C3, C1])   # 형제 가지 C2는 조상이 아니다
        self.assertEqual(cli.execute(f"ancestors {C1}"), f"No ancestors: {C1} is a root commit")
        self.assertEqual(cli.execute(f"ancestors {C4}"),
                         f"Ancestors of {C4} (2 commits):\n- {C3}: Add payment feature (Alice)\n- {C1}: Initial commit (Alice)")

    def test_search_keyword_uses_index_and_ignores_case(self):
        cli = new_cli(STORY)
        self.assertEqual([c.hash for c in cli.repo.search_keyword("login")], [C2, C4])
        self.assertEqual(cli.execute("search LOGIN"), cli.execute('search "login"'))
        self.assertEqual([c.hash for c in cli.repo.search_keyword("add feature")], [C2, C3])
        self.assertEqual([c.hash for c in cli.repo.search_keyword("login bug")], [C4])
        self.assertEqual(cli.execute("search nothing"), "No commits found.")
        self.assertEqual(cli.repo.keyword_index.get("feature"), [C2, C3])      # 커밋할 때 이미 색인됨

    def test_search_author(self):
        cli = new_cli(STORY)
        self.assertEqual(cli.execute("search --author=bob"), f"Found 1 commit:\n- {C4}: Fix login bug (Bob)")
        self.assertEqual([c.hash for c in cli.repo.search_author("ALICE")], [C1, C2, C3])

    def test_log_sort_by_author_and_date(self):
        cli = new_cli(['init "Zoe"', 'commit "Initial commit"', 'init "Alice"', 'commit "Add login"',
                       'init "Zoe"', 'commit "Fix typo"', 'init "Bob"', 'commit "Add docs"'])
        by_author = cli.repo.log_sorted("author")
        self.assertEqual([c.author for c in by_author], ["Alice", "Bob", "Zoe", "Zoe"])
        self.assertEqual([c.hash for c in by_author][2:], [C1, C3])            # Zoe 두 커밋은 만든 순서 그대로
        self.assertTrue(is_ordered([c.timestamp for c in cli.repo.log_sorted("date")]))
        self.assertTrue(cli.execute("LOG --SORT-BY=AUTHOR").startswith(f"commit {C2} (Alice"))


class TestInputRules(unittest.TestCase):
    def test_command_name_ignores_case_and_quotes_keep_spaces(self):
        self.assertEqual(parse_line('CoMMit "Add login feature"'), ("commit", ["Add login feature"]))
        self.assertEqual(parse_line("   "), (None, []))

    def test_error_messages(self):
        cli = new_cli()
        self.assertEqual(cli.execute("log"), "Not initialized. Run INIT <user_name> first.")
        cli = new_cli(STORY)
        self.assertEqual(cli.execute("switch dev"), "Unknown branch: dev")
        self.assertEqual(cli.execute("ancestors abc1234"), "Unknown commit: abc1234")
        self.assertEqual(cli.execute(f"path {C1} zzz"), "Unknown commit: zzz")
        self.assertEqual(cli.execute(f"path {C1}"), "Invalid args\nUsage: PATH <commit1> <commit2>")
        self.assertEqual(cli.execute("log --sort-by=size"), "Invalid args\nUsage: LOG [--sort-by=date|author]")
        self.assertEqual(cli.execute("commit"), "Invalid args\nUsage: COMMIT <message>")
        self.assertEqual(cli.execute("branch feature"), "Branch already exists: feature")
        self.assertEqual(cli.execute('commit "oops'), "Invalid args (check your quotes)")
        self.assertEqual(cli.execute("hello"), "Unknown command: hello (type HELP)")

    def test_init_again_keeps_history_and_changes_user(self):
        cli = new_cli(STORY[:2])
        self.assertEqual(cli.execute('init "Bob"'), "Repository already initialized.\nCurrent user: Bob")
        self.assertEqual(len(cli.repo.commits), 1)
        self.assertEqual(cli.repo.user, "Bob")


class TestHash(unittest.TestCase):
    def test_same_commands_give_same_hashes(self):
        self.assertEqual(list(new_cli(STORY).repo.commits), [C1, C2, C3, C4])

    def test_unique_even_when_seven_chars_collide(self):
        repo = Repository("Alice", fake_clock())
        for i in range(30000):
            repo.commit(f"commit {i}")
        self.assertEqual(len(repo.commits), 30000)        # 하나도 덮어쓰이지 않았다
        self.assertGreaterEqual(repo._counter, 30000)     # 겹친 후보가 있었다면 카운터가 더 나아간다

    def test_collision_is_retried(self):
        repo = Repository("Alice", fake_clock())
        repo.commits[C1] = "이미 있는 커밋 자리"            # 첫 후보 356a192를 일부러 막아 둔다
        self.assertEqual(repo._new_hash(), C2)            # 건너뛰고 다음 후보를 쓴다


class TestConstraints(unittest.TestCase):
    def test_no_sort_api_and_no_graph_library(self):
        """제품 코드(main.py, minigit/)에 sorted(), .sort(), 그래프 라이브러리가 없는지 코드를 읽어 확인."""
        files = [os.path.join(ROOT, "main.py")]
        package = os.path.join(ROOT, "minigit")
        files += [os.path.join(package, name) for name in os.listdir(package) if name.endswith(".py")]
        banned_modules = {"networkx", "graphlib", "igraph", "heapq", "bisect"}
        for path in files:
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read())
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    func = node.func
                    self.assertFalse(isinstance(func, ast.Name) and func.id == "sorted", f"sorted() in {path}")
                    self.assertFalse(isinstance(func, ast.Attribute) and func.attr == "sort", f".sort() in {path}")
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertNotIn(alias.name.split(".")[0], banned_modules, path)
                if isinstance(node, ast.ImportFrom):
                    self.assertNotIn((node.module or "").split(".")[0], banned_modules, path)


class TestPractice(unittest.TestCase):
    def test_practice_files_match_expected(self):
        """practice/NN_이름.txt 를 넣으면 NN_이름.expected 와 같은 화면이 나오는가 (가짜 시계 사용)."""
        folder = os.path.join(ROOT, "practice")
        names = [n[:-4] for n in os.listdir(folder) if n.endswith(".txt")]
        self.assertGreaterEqual(len(names), 5)
        for name in names:
            with open(os.path.join(folder, name + ".txt"), encoding="utf-8") as f:
                lines = f.read().splitlines()
            with open(os.path.join(folder, name + ".expected"), encoding="utf-8") as f:
                expected = f.read()
            self.assertEqual(run_like_terminal(lines), expected, name)


def run_like_terminal(lines):
    """`python3 main.py < 파일` 과 같은 화면을 만든다. (입력은 화면에 다시 찍히지 않는다)"""
    feed = iter(lines)
    out = io.StringIO()

    def fake_input(prompt):
        out.write(prompt)
        try:
            return next(feed)
        except StopIteration:
            raise EOFError from None

    with mock.patch("builtins.input", fake_input), redirect_stdout(out):
        main.main(MiniGitCLI(clock=fake_clock()))
    return out.getvalue()


if __name__ == "__main__":
    unittest.main()
