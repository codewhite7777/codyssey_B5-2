"""커밋이 늘어나면 어느 명령이 먼저 느려지는지 직접 재 보는 스크립트.

실행 (레포 맨 위 폴더에서):
    python3 bench/scale_bench.py                  # 커밋 1천 · 1만 · 10만 개
    python3 bench/scale_bench.py 1000 10000       # 크기를 직접 지정

하는 일
    1. 연산별 시간      : 명령마다 걸리는 시간을 크기별로 잰다
    2. 개선 전 / 후     : 고친 두 곳(PATH, LOG)을 예전 방식과 나란히 잰다
    3. 색인 모양        : 역색인에 단어가 몇 개이고, 어느 단어에 커밋이 몰리는지 센다
    4. 색인 분산 실험   : 색인을 4개로 나눌 때 "단어 기준"과 "커밋 기준"의 쏠림을 비교한다
    5. 정렬 결과 유지   : 매번 전체 정렬 vs 정렬된 결과에 새 커밋 1개만 끼워 넣기

결과는 마크다운 표로 출력되고, docs/evaluation.md 의 숫자는 이 출력에서 가져왔다.
(제품 코드가 아니라 측정용이다. 정렬 표준 API와 그래프 라이브러리는 여기서도 쓰지 않는다.)
"""

import hashlib
import os
import random
import sys
import time
import tracemalloc
from collections import deque
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import format_commit  # noqa: E402
from minigit.index import tokenize  # noqa: E402
from minigit.repository import Repository  # noqa: E402
from minigit.sorting import merge_sort  # noqa: E402

AUTHORS = ["Alice", "Bob", "Carol", "Dave", "Erin"]
VERBS = ["Fix"] * 8 + ["Add"] * 5 + ["Update"] * 4 + ["Remove"] * 2 + ["Refactor"]  # Fix 40%, Add 25% ...
AREAS = ["login", "payment", "search", "cart", "profile", "order", "review", "coupon", "admin", "report",
         "upload", "export", "signup", "invoice", "shipping", "refund", "message", "alarm", "setting", "banner"]
THINGS = ["page", "api", "test", "bug", "cache", "form", "query", "button", "log", "style"]
SHARDS = 4


# ----------------------------------------------------------------------
# 측정용 저장소 만들기
# ----------------------------------------------------------------------
def build_repo(n):
    """커밋 n개짜리 저장소를 만든다. 같은 n이면 항상 같은 모양이 나온다 (seed 고정).

    - main에 커밋을 쌓다가 50개마다 feature 브랜치를 만들어 5개를 커밋하고 돌아온다
      (커밋 약 55개마다 브랜치 1개 -> 10만 커밋이면 브랜치 약 1,800개)
    - 메시지는 "Fix login bug #123" 모양: 흔한 단어(Fix)와 딱 한 번 나오는 단어(#123)가 섞인다
    - 작성자는 5명
    """
    rng = random.Random(42)
    now = [datetime(2026, 1, 1, 9, 0, 0)]

    def clock():
        now[0] += timedelta(seconds=30)
        return now[0]

    repo = Repository(AUTHORS[0], clock)

    def one_commit(i):
        repo.user = rng.choice(AUTHORS)
        repo.commit(f"{rng.choice(VERBS)} {rng.choice(AREAS)} {rng.choice(THINGS)} #{i}")

    made, branch_no = 0, 0
    while made < n:
        for _ in range(50):
            if made >= n:
                break
            made += 1
            one_commit(made)
        if made >= n:
            break
        branch_no += 1
        repo.create_branch(f"feature-{branch_no}")
        repo.switch(f"feature-{branch_no}")
        for _ in range(5):
            if made >= n:
                break
            made += 1
            one_commit(made)
        repo.switch("main")
    return repo


# ----------------------------------------------------------------------
# 시간 재기
# ----------------------------------------------------------------------
def measure(fn):
    """fn() 한 번에 걸리는 시간(ms). 짧은 작업은 여러 번 재서 가장 빠른 값을 쓴다."""
    start = time.perf_counter()
    fn()
    first = (time.perf_counter() - start) * 1000
    if first > 300:          # 이미 충분히 길면 한 번으로 끝낸다
        return first
    repeat = 5 if first > 20 else 30
    best = first
    for _ in range(repeat):
        start = time.perf_counter()
        fn()
        best = min(best, (time.perf_counter() - start) * 1000)
    return best


def fmt_ms(ms):
    if ms >= 100:
        return f"{ms:,.0f} ms"
    if ms >= 1:
        return f"{ms:.1f} ms"
    if ms >= 0.01:
        return f"{ms:.2f} ms"
    if ms >= 0.001:
        return f"{ms * 1000:.1f} µs"
    return f"{ms * 1000:.2f} µs"


def growth(values):
    """크기가 10배 될 때 시간이 몇 배가 됐는지 (마지막 두 크기 기준)."""
    if len(values) < 2 or values[-2] == 0:
        return "-"
    ratio = values[-1] / values[-2]
    return f"약 {ratio:.0f}배" if ratio >= 1.5 else "거의 그대로"


def table(title, header, rows):
    print(f"\n### {title}\n")
    print("| " + " | ".join(header) + " |")
    print("|" + "|".join(["---"] + ["---:"] * (len(header) - 1)) + "|")
    for row in rows:
        print("| " + " | ".join(row) + " |")


# ----------------------------------------------------------------------
# 개선 전 방식 (비교용으로만 여기 남겨 둔다)
# ----------------------------------------------------------------------
def old_path(repo, start, goal):
    """예전 PATH: 도착점에서 그래프 '전체'의 거리를 구한 뒤 걷는다."""
    neighbors = repo._undirected_neighbors
    dist = {goal: 0}
    queue = deque([goal])
    while queue:                      # 출발점을 만나도 멈추지 않고 끝까지 돈다
        node = queue.popleft()
        for nxt in neighbors(node):
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    if start not in dist:
        return None
    path, node = [start], start
    while node != goal:
        best = None
        for nxt in neighbors(node):
            if dist.get(nxt) == dist[node] - 1 and (best is None or nxt < best):
                best = nxt
        path.append(best)
        node = best
    return path


def old_log_text(repo, commits):
    """예전 LOG 출력: 커밋마다 모든 브랜치를 훑어 이름표를 찾는다. O(커밋 x 브랜치)"""
    lines = []
    for commit in commits:
        labels = []
        for name, tip in repo.branches.items():
            if tip == commit.hash:
                labels.append(f"HEAD -> {name}" if name == repo.head else name)
        lines.append(format_commit(commit, labels))
    return "\n".join(lines)


def new_log_text(repo, commits):
    """지금 LOG 출력: 이름표 표를 한 번 만들고 커밋마다 꺼내 쓴다. O(커밋 + 브랜치)"""
    labels = repo.branch_labels()
    return "\n".join(format_commit(c, labels.get(c.hash)) for c in commits)


def scan_search(repo, word):
    """역색인이 없다면: 모든 커밋 메시지를 처음부터 읽는다. O(커밋 x 메시지 길이)"""
    return [c for c in repo.commits.values() if word in tokenize(c.message)]


# ----------------------------------------------------------------------
# 실험: 색인을 여러 개(샤드)로 나누기
# ----------------------------------------------------------------------
def word_shard(word):
    """방식 A에서 단어가 들어갈 조각 번호. (파이썬 hash()는 실행마다 달라서 sha1을 쓴다)"""
    return int(hashlib.sha1(word.encode()).hexdigest()[:8], 16) % SHARDS


def shard_experiment(repo, hot_word):
    """역색인을 SHARDS개로 나눌 때, 두 방식에서 각 조각이 맡는 양을 센다.

    방식 A (단어 기준): hash(단어) % 4 번 조각에 그 단어의 목록 전체를 둔다
    방식 B (커밋 기준): 커밋을 만든 순서대로 4구간으로 자르고, 구간마다 작은 색인을 따로 둔다
    """
    index = repo.keyword_index._table
    order = {h: i for i, h in enumerate(repo.commits)}
    total = len(order)

    def commit_shard(commit_hash):
        return order[commit_hash] * SHARDS // total

    load_a, load_b = [0] * SHARDS, [0] * SHARDS          # 조각별 저장량 (적힌 hash 개수)
    for word, hashes in index.items():
        load_a[word_shard(word)] += len(hashes)
        for h in hashes:
            load_b[commit_shard(h)] += 1

    hot_b = [0] * SHARDS                                 # 흔한 단어 목록이 조각마다 몇 개씩 나뉘나
    for h in index[hot_word]:
        hot_b[commit_shard(h)] += 1

    touched = 0                                          # 커밋 1번이 건드리는 조각 수 (방식 A)
    for commit in repo.commits.values():
        touched += len({word_shard(w) for w in tokenize(commit.message)})

    return {
        "load_a": load_a, "load_b": load_b,
        "hot_a": len(index[hot_word]), "hot_b": max(hot_b),
        "write_a": touched / total,
    }


def shares(loads):
    total = sum(loads)
    return " / ".join(f"{load * 100 / total:.0f}%" for load in loads)


def heaviest(loads):
    return f"{max(loads) * SHARDS / sum(loads):.2f}배"


# ----------------------------------------------------------------------
# 실험: 정렬 결과를 유지하기
# ----------------------------------------------------------------------
def insert_sorted(items, new, key):
    """이미 정렬된 items에 new 하나를 제자리에 끼워 넣는다 (같은 값이면 뒤에 -> 안정)."""
    low, high = 0, len(items)
    target = key(new)
    while low < high:                 # 이분 탐색: O(log n)
        mid = (low + high) // 2
        if key(items[mid]) <= target:
            low = mid + 1
        else:
            high = mid
    items.insert(low, new)            # 뒤쪽을 한 칸씩 미는 비용: O(n)
    return low


def time_insert(items, new, key, repeat=30):
    """insert_sorted 한 번에 걸리는 시간(ms). 잰 뒤에는 다시 빼서 원래대로 둔다."""
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        position = insert_sorted(items, new, key)
        best = min(best, (time.perf_counter() - start) * 1000)
        items.pop(position)
    return best


# ----------------------------------------------------------------------
def main():
    sizes = [int(a) for a in sys.argv[1:]] or [1000, 10000, 100000]
    results = {}      # 행 이름 -> 크기별 ms
    facts = {}        # 표 3~5용

    def record(name, ms):
        results.setdefault(name, []).append(ms)

    for n in sizes:
        print(f"커밋 {n:,}개 저장소 측정 중 ...", file=sys.stderr)
        start = time.perf_counter()
        repo = build_repo(n)
        build_ms = (time.perf_counter() - start) * 1000

        hashes = list(repo.commits)
        first, tip = hashes[0], repo.branches["main"]
        near = repo.commits[repo.commits[tip].parents[0]].parents[0]     # tip에서 2칸 위
        commits_in_order = repo.log_topological()
        rng = random.Random(7)
        sample = [rng.choice(hashes) for _ in range(1000)]
        rare = f"#{n // 2}"

        record("COMMIT 1번 (hash 생성 + 저장 + 색인)", build_ms / n)
        record("hash로 커밋 찾기 1번", measure(lambda: [repo.get_commit(h) for h in sample]) / 1000)
        record("LOG 순서 계산 (위상 정렬)", measure(repo.log_topological))
        record("LOG 화면 글자 만들기", measure(lambda: new_log_text(repo, commits_in_order)))
        record("LOG --sort-by=author (병합 정렬)", measure(lambda: repo.log_sorted("author")))
        record("LOG --sort-by=date (병합 정렬)", measure(lambda: repo.log_sorted("date")))
        record("PATH 가장 먼 두 커밋", measure(lambda: repo.path(first, tip)))
        record("PATH 가까운 두 커밋 (2칸)", measure(lambda: repo.path(tip, near)))
        record("ANCESTORS 맨 끝 커밋", measure(lambda: repo.ancestors(tip)))
        record("SEARCH 드문 단어 (결과 1개)", measure(lambda: repo.search_keyword(rare)))
        record("SEARCH 흔한 단어 fix", measure(lambda: repo.search_keyword("fix")))
        record("SEARCH 두 단어 fix login", measure(lambda: repo.search_keyword("fix login")))
        record("SEARCH --author=alice", measure(lambda: repo.search_author("alice")))

        record("old PATH 가까운 두 커밋", measure(lambda: old_path(repo, tip, near)))
        record("old LOG 화면 글자 만들기", measure(lambda: old_log_text(repo, commits_in_order)))
        record("scan 드문 단어 검색", measure(lambda: scan_search(repo, rare)))

        assert old_path(repo, tip, near) == repo.path(tip, near)
        assert old_path(repo, first, tip) == repo.path(first, tip)
        assert old_log_text(repo, commits_in_order) == new_log_text(repo, commits_in_order)
        assert scan_search(repo, rare) == repo.search_keyword(rare)

        # 표 3: 색인 모양
        index = repo.keyword_index._table
        postings = sum(len(v) for v in index.values())
        top_word = max(index, key=lambda w: len(index[w]))
        shard = shard_experiment(repo, top_word)

        # 표 5: 정렬 결과 유지
        by_author = repo.log_sorted("author")
        newest = repo.commits[tip]
        insert_ms = time_insert(list(by_author), newest, lambda c: c.author.lower())

        facts[n] = {
            "branches": len(repo.branches),
            "collisions": repo._counter - n,
            "words": len(index),
            "postings": postings,
            "top": f"{top_word} ({len(index[top_word]):,}개, 전체 커밋의 {len(index[top_word]) * 100 / n:.0f}%)",
            "top_word": top_word,
            "shard": shard,
            "sort_ms": results["LOG --sort-by=author (병합 정렬)"][-1],
            "insert_ms": insert_ms,
        }

        # 메모리는 따로 한 번 더 만들어서 잰다 (tracemalloc을 켜면 느려지므로 시간 측정과 분리)
        del repo, commits_in_order, by_author, index
        tracemalloc.start()
        repo = build_repo(n)
        facts[n]["memory"] = tracemalloc.get_traced_memory()[0] / 1024 / 1024
        tracemalloc.stop()
        del repo

    head = ["연산"] + [f"{n:,}개" for n in sizes] + ["10배 늘면"]
    main_rows = [name for name in results if not name.startswith(("old ", "scan "))]
    table("1. 연산별 시간", head,
          [[name] + [fmt_ms(v) for v in results[name]] + [growth(results[name])] for name in main_rows])

    pairs = [
        ("PATH 가까운 두 커밋 (2칸)", "old PATH 가까운 두 커밋", "PATH 가까운 두 커밋"),
        ("LOG 화면 글자 만들기", "old LOG 화면 글자 만들기", "LOG 화면 글자 만들기"),
        ("SEARCH 드문 단어 (결과 1개)", "scan 드문 단어 검색", "드문 단어 검색 (역색인이 없다면 → 역색인)"),
    ]
    rows = []
    for new_name, old_name, label in pairs:
        rows.append([f"{label} · 전"] + [fmt_ms(v) for v in results[old_name]])
        rows.append([f"{label} · 후"] + [fmt_ms(v) for v in results[new_name]])
        rows.append(["↳ 빨라진 정도"] + [f"{o / max(v, 1e-9):,.0f}배" for o, v in zip(results[old_name], results[new_name])])
    table("2. 개선 전 / 후", ["연산"] + [f"{n:,}개" for n in sizes], rows)

    table("3. 저장소와 색인의 모양", ["항목"] + [f"{n:,}개" for n in sizes], [
        ["브랜치 수"] + [f"{facts[n]['branches']:,}" for n in sizes],
        ["7자리 hash가 겹쳐 다시 만든 횟수"] + [f"{facts[n]['collisions']:,}" for n in sizes],
        ["색인에 든 단어 수"] + [f"{facts[n]['words']:,}" for n in sizes],
        ["색인에 적힌 커밋 hash 총 개수"] + [f"{facts[n]['postings']:,}" for n in sizes],
        ["가장 긴 목록"] + [facts[n]["top"] for n in sizes],
        ["메모리 (저장소 전체)"] + [f"{facts[n]['memory']:.1f} MB" for n in sizes],
    ])

    big = sizes[-1]
    sh, hot = facts[big]["shard"], facts[big]["top_word"]
    table(f"4. 색인을 {SHARDS}개로 나눈다면 (커밋 {big:,}개 기준)",
          ["비교", "A. 단어 기준 (hash(단어) % 4)", "B. 커밋 기준 (만든 순서로 4구간)"], [
        ["조각별 저장량", shares(sh["load_a"]), shares(sh["load_b"])],
        ["가장 무거운 조각 / 평균", heaviest(sh["load_a"]), heaviest(sh["load_b"])],
        [f"흔한 단어 {hot}의 목록이 한 조각에 몰리는 최대 길이", f"{sh['hot_a']:,}개 (나뉘지 않음)", f"{sh['hot_b']:,}개"],
        ["한 단어 검색이 물어보는 조각 수", "1", str(SHARDS)],
        ["COMMIT 1번이 건드리는 조각 수", f"평균 {sh['write_a']:.1f}", "1 (가장 최근 조각만)"],
    ])

    table("5. 정렬 결과를 유지한다면", ["방식"] + [f"{n:,}개" for n in sizes], [
        ["지금: LOG --sort-by 때마다 전체 정렬"] + [fmt_ms(facts[n]["sort_ms"]) for n in sizes],
        ["대안: 정렬된 결과에 새 커밋 1개만 끼워 넣기"] + [fmt_ms(facts[n]["insert_ms"]) for n in sizes],
    ])
    print(f"\n측정 환경: Python {sys.version.split()[0]}, {sys.platform}. 숫자는 기계마다 다르고, 늘어나는 '모양'을 보는 용도입니다.")


if __name__ == "__main__":
    main()
