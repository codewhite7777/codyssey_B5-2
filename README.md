# B5-2 · Mini Git

파일이 언제 어떻게 바뀌었는지 기록하는 작은 프로그램. Git의 **커밋 · 브랜치 · HEAD · 로그 · 검색**을 메모리 위에 직접 만들면서, 그 안의 **커밋 그래프(DAG) · 위상 정렬 · BFS · 병합 정렬 · 역색인**을 구현했습니다.

> ✅ 필수 요구사항 전부 구현 · ✅ 테스트 31개 통과 · Python 3.10 이상, 외부 라이브러리 없음 · 보너스 제외

**바로 가기**: [3분 확인](#3분-확인) · [구조](#구조) · [요구사항 대응](#과제-요구사항-대응) · [따라 치며 검증하기](#따라-치며-검증하기) · [규모가 커지면](#규모가-커지면) · ▶ [작동 원리 애니메이션](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html) · ▶ [메모리 속 모습](https://codewhite7777.github.io/codyssey_B5-2/docs/memory.html) · [평가 문서](docs/evaluation.md) · [개념 정리](docs/concepts.md)

## 3분 확인

```bash
git clone https://github.com/codewhite7777/codyssey_B5-2.git
cd codyssey_B5-2
python3 main.py
```

`mini-git>`가 나오면 과제 문서의 결과 예시를 그대로 칩니다.

```text
mini-git> init "Alice"
Initialized repository.
Current branch: main
Current user: Alice
mini-git> commit "Initial commit"
[main 356a192] Initial commit
mini-git> branch feature
Created branch: feature
mini-git> switch feature
Switched to branch: feature
mini-git> commit "Add login feature"
[feature da4b923] Add login feature
mini-git> switch main
Switched to branch: main
mini-git> commit "Add payment feature"
[main 77de68d] Add payment feature
mini-git> log
commit 356a192 (Alice, 2026-01-01 09:00:00)
    parents: (none)
    Initial commit
commit da4b923 (Alice, 2026-01-01 09:01:00) [feature]
    parents: 356a192
    Add login feature
commit 77de68d (Alice, 2026-01-01 09:02:00) [HEAD -> main]
    parents: 356a192
    Add payment feature
mini-git> path 356a192 77de68d
Path: 356a192 -> 77de68d
mini-git> search "login"
Found 1 commit:
- da4b923: Add login feature (Alice)
```

커밋 hash는 **언제 실행해도 위와 같은 값**이 나옵니다(카운터로 만들기 때문). 시간만 실행한 시각으로 나옵니다. LOG는 최신순이 아니라 **부모 커밋이 항상 자식보다 먼저** 나옵니다. 각 커밋의 `parents` 줄에 적힌 hash가 자기보다 위에 있는지 보면 됩니다. 한 줄씩 무슨 일이 일어나는지는 [따라 치며 검증하기](#따라-치며-검증하기), 그림으로는 ▶ [애니메이션](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-11)에서 봅니다.

테스트 31개는 `python3 -m unittest`로 한 번에 돌립니다 (마지막 줄 `OK`).

---

## 구조

### Git은 무엇이고, 이 과제는 어디를 만드나

- **Git** = 파일이 바뀐 이력을 **커밋**이라는 기록으로 쌓아 두는 도구입니다. 커밋은 "바로 앞 커밋(부모)"을 가리키고, **브랜치**는 커밋 하나를 가리키는 이름표입니다.
- 커밋을 점, "내 부모는 저 커밋"을 화살표로 그리면 이력 전체가 **그래프**가 됩니다. `git log`, `git merge-base` 같은 명령은 모두 이 그래프를 돌아다니는 일입니다.
- **이 과제(Mini Git)는 그 그래프와, 그 위에서 도는 탐색 · 정렬 · 검색**을 만듭니다. 파일 내용은 저장하지 않고 커밋의 정보(누가, 언제, 어떤 메시지로, 어느 커밋 다음에)만 메모리에 둡니다.

![한눈에 보는 단계별 흐름](docs/images/steps.svg)

### 컨셉: 질문마다 알맞은 자료구조와 알고리즘

명령 하나는 질문 하나입니다. 질문마다 **전부 뒤지지 않고 답할 수 있는** 구조를 골라 썼습니다.

| 질문 | 맡은 것 | 명령 | 걸리는 시간 |
|---|---|---|---|
| "356a192 커밋 어디 있지?" | **해시맵** `commits[hash]` | 모든 명령 | 평균 O(1) |
| "부모가 먼저 나오게 줄 세우면?" | **위상 정렬** (진입 차수 + 큐) | `LOG` | O(V + E) |
| "두 커밋 사이 가장 짧은 길은?" | **BFS** (부모 + 자식을 이웃으로) | `PATH` | 최악 O(V + E), 가까우면 그 주변만 |
| "이 커밋의 조상은 누구누구?" | **같은 BFS** (부모만 이웃으로) | `ANCESTORS` | O(조상 수) |
| "login이 들어간 커밋은?" | **역색인** 단어 → 커밋 목록 | `SEARCH` | O(1) + 결과 수 |
| "작성자순 · 날짜순으로 보면?" | **병합 정렬** (직접 구현) | `LOG --sort-by` | O(n log n) |

> **O(1)** = 커밋이 10개든 10만 개든 걸리는 시간이 거의 같다. **O(n)** = 커밋이 많을수록 그만큼 오래 걸린다. V = 커밋 수, E = 부모 연결 수.
> 실제로 커밋 10만 개까지 늘려 잰 숫자는 [규모가 커지면](#규모가-커지면)에 있습니다.

### 파일 구성

입력 한 줄은 **main.py가 나누고 → repository.py가 표에 저장하고 → 계산은 graph · sorting · index가** 합니다.

![프로젝트 구조](docs/images/architecture.svg)

| 파일 | 하는 일 | 핵심 |
|---|---|---|
| [`main.py`](main.py) | 실행 진입점. 입력 나누기, 명령 고르기, 화면 글자 만들기, 에러 메시지 | `parse_line`, `MiniGitCLI.execute`, `main` |
| [`minigit/repository.py`](minigit/repository.py) | 저장소. 커밋 표 · 브랜치 · HEAD · 사용자 · 색인을 들고, 명령마다 어떤 알고리즘을 어떤 데이터로 부를지 정함 | `Repository`, `Commit` |
| [`minigit/graph.py`](minigit/graph.py) | 그래프 탐색. BFS, 최단 경로, 조상 탐색, 위상 정렬 | `bfs_order`, `bfs_distances`, `shortest_path`, `find_ancestors`, `topological_order` |
| [`minigit/sorting.py`](minigit/sorting.py) | 병합 정렬 (`sorted()`, `list.sort()` 없이) | `merge_sort(items, key)` |
| [`minigit/index.py`](minigit/index.py) | 역색인. 메시지를 단어로 나누기, 단어 → 커밋 목록 | `tokenize`, `InvertedIndex` |
| [`tests/test_mini_git.py`](tests/test_mini_git.py) | 요구사항 확인 테스트 31개 | 가짜 시계로 LOG의 시간까지 고정해서 확인 |
| [`practice/`](practice/) | 단계별 시나리오: 칠 명령 `NN_이름.txt` + 나와야 할 화면 `NN_이름.expected` | 01 커밋·브랜치 ~ 07 에러 |
| [`bench/scale_bench.py`](bench/scale_bench.py) | 커밋 1천 · 1만 · 10만 개에서 명령별 시간을 재는 스크립트 | [규모가 커지면](#규모가-커지면)의 숫자 출처 |

`graph.py` · `sorting.py` · `index.py`는 **저장소를 모릅니다.** 입력만 받아 계산하므로 저장소 없이 따로 테스트하고, 다른 명령에서 다시 씁니다.

### 커밋 하나가 저장되는 모습

커밋(`Commit`)은 한 번 만들면 바뀌지 않는 기록이고, 브랜치와 HEAD는 움직이는 이름표입니다. 그래서 서로 다른 표에 둡니다.

| 저장소가 들고 있는 것 | 구조 | 예 (`commit "Add login feature"` 직후) |
|---|---|---|
| `commits` | `dict` hash → Commit | `"da4b923"` → (message, author, timestamp, parents=`["356a192"]`) |
| `children` | `dict` hash → 자식 hash 목록 | `"356a192"` → `["da4b923"]` |
| `branches` | `dict` 브랜치 이름 → hash | `main` → `356a192`, `feature` → `da4b923` |
| `head` | 문자열 (브랜치 **이름**) | `"feature"` |
| `user` | 문자열 | `"Alice"` |
| `keyword_index`, `author_index` | 역색인 2종 | `login` → `[da4b923]`, `alice` → `[356a192, da4b923]` |

▶ **직접 확인**: [메모리 속 모습](https://codewhite7777.github.io/codyssey_B5-2/docs/memory.html)에서 명령을 치면 위 표들 가운데 **어느 칸을 읽고 어느 칸에 썼는지** 색으로 보입니다. `COMMIT`은 표 5곳(`commits`, `children`, `branches`, 색인 2개)에 함께 쓰고, `SEARCH`는 색인 한 줄과 결과 커밋만 읽습니다. 같은 페이지 맨 위에 B5-1(Mini Redis)과 구조를 비교한 표가 있습니다.

![COMMIT 한 번에 일어나는 일](docs/images/commit_process.svg)

### 자료구조와 알고리즘 요약

자세한 설명과 그림은 [docs/concepts.md](docs/concepts.md)에 있습니다.

| 이름 | 이 프로젝트에서의 역할 | 코드 | 개념 |
|---|---|---|---|
| 커밋 그래프 (DAG) | 커밋 = 점, 부모 = 화살표. 사이클이 없어야 LOG와 ANCESTORS가 성립 | `Commit.parents`, `Repository.children` | [보기](docs/concepts.md#c-dag) |
| 해시맵 | hash → 커밋을 한 번에 찾기, hash 중복 막기 | `Repository.commits`, `_new_hash` | [보기](docs/concepts.md#c-hashmap) |
| 위상 정렬 | 부모가 먼저 나오는 순서 | `topological_order` | [보기](docs/concepts.md#c-topo) |
| BFS | 가까운 커밋부터 넓혀 가기. PATH와 ANCESTORS가 함께 씀 | `bfs_order`, `bfs_distances` | [보기](docs/concepts.md#c-bfs) |
| 병합 정렬 | 날짜 · 작성자 기준 정렬, 같은 값은 만든 순서 유지 | `merge_sort` | [보기](docs/concepts.md#c-sort) |
| 역색인 | 단어 · 작성자로 커밋 찾기 | `InvertedIndex` | [보기](docs/concepts.md#c-index) |

---

## 과제 요구사항 대응

| 과제 요구 | 구현 위치 | 확인 |
|---|---|---|
| 명령어 대소문자 구분 없음 | [`main.py`](main.py) `parse_line` (`tokens[0].lower()`) | [1단계](#1단계-실행과-종료), `test_command_name_ignores_case_and_quotes_keep_spaces` |
| 공백 있는 인자는 따옴표 | `parse_line` (`shlex.split`) | [2단계](#2단계-커밋과-브랜치) |
| 옵션 표기 `--author=`, `--sort-by=` | `MiniGitCLI.cmd_search`, `cmd_log` | [5단계](#5단계-search), [6단계](#6단계-정렬) |
| 에러 메시지 표준 (`Invalid args`, `Unknown branch`, `Unknown commit`) | `MiniGitCLI.execute`, `MiniGitError` | [7단계](#7단계-에러-처리) `07_errors`, `test_error_messages` |
| 커밋 필드 hash / message / author / timestamp / parents | [`repository.py`](minigit/repository.py) `Commit` | `test_commit_fields` |
| 부모 0개 이상 | `Commit.parents` (목록) | 첫 커밋은 `[]`, [2단계](#2단계-커밋과-브랜치) |
| 커밋 그래프는 DAG | 부모는 항상 이미 있는 커밋(HEAD) + `topological_order`의 사이클 검사 | `test_topological_order_detects_cycle`, [애니메이션 사이클 장면](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-48) |
| hash로 빠르게 찾기 (해시맵) | `Repository.commits` (`dict`) | [규모가 커지면](#규모가-커지면): 10만 개에서도 0.06 µs |
| hash 세션 내 유일 | `Repository._new_hash` (카운터 + 있으면 다시) | `test_unique_even_when_seven_chars_collide`, `test_collision_is_retried`, [애니메이션 hash 만들기](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-19) |
| 역색인 2종 (keyword, author), 순회 없이 검색 | [`index.py`](minigit/index.py) `InvertedIndex`, `Repository.search_keyword`, `search_author` | [5단계](#5단계-search), `test_search_keyword_uses_index_and_ignores_case`, [애니메이션 SEARCH](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-70) |
| 키워드 = 공백으로 나누고 소문자로 | `tokenize` | `test_tokenize_split_and_lower` |
| 정렬 직접 구현, 기준을 바꿀 수 있게 | [`sorting.py`](minigit/sorting.py) `merge_sort(items, key)` | `TestSorting` 3개, [애니메이션 정렬](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-79) |
| `INIT`: main 브랜치, HEAD, 사용자 | `MiniGitCLI.cmd_init`, `Repository.__init__` | [2단계](#2단계-커밋과-브랜치), `test_init_sets_branch_head_user` |
| `BRANCH`: 현재 HEAD 커밋을 가리키는 새 브랜치 | `Repository.create_branch` | [2단계](#2단계-커밋과-브랜치), [애니메이션](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-27) |
| `SWITCH`: HEAD 이동 | `Repository.switch` | [2단계](#2단계-커밋과-브랜치), [애니메이션](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-32) |
| `COMMIT`: HEAD를 부모로 새 커밋, 그때 역색인 갱신 | `Repository.commit` | `test_commit_goes_to_current_branch`, `test_branches_grow_separately`, [애니메이션 COMMIT 흐름](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-18) |
| `LOG`: 부모가 항상 자식보다 먼저 | [`graph.py`](minigit/graph.py) `topological_order` | [3단계](#3단계-log), `test_log_parents_before_children`, [애니메이션 LOG](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-41) |
| `LOG --sort-by=date\|author` | `Repository.log_sorted` → `merge_sort` | [6단계](#6단계-정렬), `test_log_sort_by_author_and_date` |
| `PATH`: 무방향 최단 경로, 없으면 `No path` | `shortest_path` + `Repository._undirected_neighbors` | [4단계](#4단계-path와-ancestors), `test_path`, `test_no_path_between_unconnected_commits`, [애니메이션 PATH](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-51) |
| 최단 경로가 여러 개면 사전순 최소 | `shortest_path` (거리가 줄어드는 이웃 중 가장 작은 hash) | `test_shortest_path_picks_smallest_when_tied`, [애니메이션 설명용 장면](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-58) |
| `ANCESTORS`: 모든 조상을 빠짐없이 | `find_ancestors` → `bfs_order` | [4단계](#4단계-path와-ancestors), `test_ancestors`, `test_ancestors_all_and_no_duplicates` |
| `SEARCH <keyword>`, `SEARCH --author=` | `search_keyword`, `search_author` | [5단계](#5단계-search) `05_search` |
| `mini-git>` REPL, exit / quit | `main.py` `main` | [1단계](#1단계-실행과-종료) |
| `sorted()`, `list.sort()`, 그래프 라이브러리 금지 | 제품 코드(`main.py`, `minigit/`)에서 사용 안 함 | `test_no_sort_api_and_no_graph_library` (코드를 읽어 검사) |
| 알고리즘 로직은 독립 함수/클래스, docstring | `minigit/` 파일 3개, 모든 모듈 · 클래스 · 주요 함수 | 각 파일 맨 위 설명 |
| 파일 내용 추적, 네트워크, 파일 저장 없음 | 구현하지 않음 | - |
| 보너스 과제 (diff, merge, 정렬 성능 비교) | **하지 않음** (필수 범위만) | - |

---

## 따라 치며 검증하기

단계마다 제목 아래 **무엇을 확인하는지**와 **평가 질문**이 한 줄씩 있습니다. 회색 화면 블록이 쳤을 때 나와야 하는 화면 그대로이고, `mini-git>` 뒤의 명령을 한 줄씩 친 다음 아래 목록에서 그 줄의 뜻을 확인합니다. 2단계에서 만든 저장소를 **끄지 않고 5단계까지 이어서** 씁니다.

| 단계 | 확인하는 것 | 평가 |
|---|---|---|
| [0](#0단계-준비) | 레포 받기 | - |
| [1](#1단계-실행과-종료) | 실행과 종료, 대소문자 | 1 |
| [2](#2단계-커밋과-브랜치) | INIT, COMMIT, BRANCH, SWITCH | 1, 2 |
| [3](#3단계-log) | LOG: 부모가 먼저 | 1, 3 |
| [4](#4단계-path와-ancestors) | PATH 최단 경로 / No path, ANCESTORS | 1, 2, 3 |
| [5](#5단계-search) | SEARCH 단어 / 작성자 | 1, 3 |
| [6](#6단계-정렬) | LOG --sort-by=author / date | 1, 3 |
| [7](#7단계-에러-처리) | 에러 메시지 | 1 |

> **같은 명령을 파일로 한 번에**: `python3 main.py < practice/03_path_ancestors.txt`처럼 넣으면 `.expected`와 같은 화면이 나옵니다(입력한 줄은 다시 찍히지 않습니다). LOG가 들어간 `02_log`, `06_sort`는 **시간 칸만** 실행한 시각으로 달라지고, 나머지는 `diff`로 그대로 비교됩니다. 테스트 `TestPractice`는 고정된 시계를 넣어 7개 파일 모두 글자 하나까지 같은지 확인합니다.

### 0단계. 준비

```bash
git clone https://github.com/codewhite7777/codyssey_B5-2.git
cd codyssey_B5-2
python3 --version
```

Python 3.10 이상이면 됩니다. 이후 모든 명령은 이 폴더 안에서 칩니다.

### 1단계. 실행과 종료

`mini-git>`에서 입력 → 실행 → 출력이 반복되는지, 종료되는지 봅니다. · 평가: [항목 1](docs/evaluation.md#e1)

```text
$ python3 main.py
mini-git> help
Commands:
  INIT <user_name>
  BRANCH <branch_name>
  SWITCH <branch_name>
  COMMIT <message>
  LOG [--sort-by=date|author]
  PATH <commit1> <commit2>
  ANCESTORS <commit_hash>
  SEARCH <keyword> | SEARCH --author=<name>
  EXIT | QUIT
mini-git>
mini-git> exit
Bye!
```

- `python3 main.py`: `mini-git>`가 나오면 입력을 기다리는 상태. 한 줄 읽기 → 나누기 → 실행 → 출력을 반복합니다 (REPL)
- `help`: 명령 이름은 대소문자를 가리지 않습니다 (`HELP`, `Help`와 같음)
- 빈 줄(아무것도 안 치고 Enter): 아무것도 출력하지 않고 다시 `mini-git>`
- `exit`: 종료. `quit`, `Ctrl+D`도 됩니다. 데이터는 메모리에만 있어서 끄면 사라집니다 (파일 저장은 과제 범위 밖)

![REPL 흐름](docs/images/repl_flow.svg)

### 2단계. 커밋과 브랜치

INIT으로 main · HEAD · 사용자가 정해지고, BRANCH → SWITCH 뒤의 COMMIT이 그 브랜치에만 쌓이는지 봅니다. · 평가: [항목 1](docs/evaluation.md#e1) · [항목 2 구조 분리](docs/evaluation.md#e2-1) · [hash 중복 방지](docs/evaluation.md#e2-2) · ▶ [INIT · COMMIT](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-7) · [브랜치](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-26) · 파일: `practice/01_commit_branch`

`python3 main.py`를 띄워서 칩니다.

**2-1. 저장소 만들기와 첫 커밋**

```text
mini-git> init "Alice"
Initialized repository.
Current branch: main
Current user: Alice
mini-git> commit "Initial commit"
[main 356a192] Initial commit
```

- `init "Alice"`: main 브랜치가 생기고, HEAD는 main, 사용자는 Alice. 아직 커밋이 없어 main은 아무것도 가리키지 않음
- `commit "Initial commit"`: 큰따옴표는 메시지의 경계 표시라 저장되지 않음. `[main 356a192]` = main 브랜치에 hash 356a192로 저장됐다는 뜻. 부모가 없는 첫 커밋(root)

<details>
<summary>안에서는: COMMIT 의사코드</summary>

```text
COMMIT(message):  # 현재 HEAD를 부모로 하는 새 커밋을 만드는 명령
    parent = branches[head]  # HEAD(브랜치 이름) → 그 브랜치가 가리키는 커밋. 첫 커밋이면 None
    hash = 새 hash 만들기  # 카운터 +1 → SHA-1 → 앞 7자리, commits에 이미 있으면 다시 (_new_hash)
    commit = Commit(hash, message, user, 지금 시각, parents=[parent])  # 부모가 없으면 parents=[]
    commits[hash] = commit  # 저장소 표에 넣기 → 나중에 hash로 O(1) 조회
    children[hash] = []  # 내 자식 목록을 빈 채로 만들고
    children[parent]에 hash 추가  # 부모 쪽에도 "내 자식"을 적어 둠 (LOG, PATH가 씀)
    branches[head] = hash  # 현재 브랜치 이름표만 새 커밋으로 한 칸 이동
    message를 공백으로 나누고 소문자로 바꾼 단어마다:  # tokenize
        keyword_index[단어]에 hash 추가  # 커밋하는 순간 색인도 같이
    author_index[user 소문자]에 hash 추가
    return hash  # 화면에 [브랜치 hash] message
```

코드: [`minigit/repository.py`](minigit/repository.py) `commit`, `_new_hash` · [`minigit/index.py`](minigit/index.py) `tokenize`, `InvertedIndex.add`

</details>

**2-2. 브랜치를 만들고 옮겨 가서 커밋**

```text
mini-git> branch feature
Created branch: feature
mini-git> switch feature
Switched to branch: feature
mini-git> commit "Add login feature"
[feature da4b923] Add login feature
```

- `branch feature`: 지금 HEAD가 있는 커밋(356a192)을 가리키는 이름표가 하나 더 생김. 커밋은 늘지 않음
- `switch feature`: HEAD가 feature로. HEAD는 커밋이 아니라 **브랜치 이름**을 담음
- `commit "Add login feature"`: `[feature da4b923]` → feature에 저장. 부모는 356a192. main은 그대로 356a192

**2-3. main으로 돌아와 커밋 (가지가 갈라짐)**

```text
mini-git> switch main
Switched to branch: main
mini-git> commit "Add payment feature"
[main 77de68d] Add payment feature
```

- `switch main`: HEAD가 main으로. main은 아직 356a192를 가리킴
- `commit "Add payment feature"`: 부모가 da4b923이 아니라 **356a192**. 같은 부모에서 가지 두 개가 갈라짐

**2-4. 다른 사람으로 커밋**

```text
mini-git> init "Bob"
Repository already initialized.
Current user: Bob
mini-git> commit "Fix login bug"
[main 1b64538] Fix login bug
```

- `init "Bob"`: 이미 저장소가 있으면 기록은 그대로 두고 **사용자만** 바꿈 (작성자 검색 · 정렬을 보려고 이렇게 만듦)
- `commit "Fix login bug"`: 작성자 Bob, 부모 77de68d. 이제 커밋 4개

### 3단계. LOG

부모 커밋이 항상 자식 커밋보다 먼저 출력되는지 봅니다. · 평가: [항목 1](docs/evaluation.md#e1) · [항목 3 왜 DAG](docs/evaluation.md#e3-1) · [위상 정렬](docs/evaluation.md#e3-2) · ▶ [LOG](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-41) (큐에서 하나씩 꺼내 출력) · [사이클이 있다면](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-48) · 파일: `practice/02_log`

![위상 정렬](docs/images/topo_sort.svg)

```text
mini-git> log
commit 356a192 (Alice, 2026-01-01 09:00:00)
    parents: (none)
    Initial commit
commit da4b923 (Alice, 2026-01-01 09:01:00) [feature]
    parents: 356a192
    Add login feature
commit 77de68d (Alice, 2026-01-01 09:02:00)
    parents: 356a192
    Add payment feature
commit 1b64538 (Bob, 2026-01-01 09:03:00) [HEAD -> main]
    parents: 77de68d
    Fix login bug
```

- 커밋마다 3줄: `commit hash (작성자, 시각) [브랜치]` / `parents:` / 메시지. 시각은 실행한 때로 나옵니다
- **확인 방법**: 각 커밋의 `parents:`에 적힌 hash를 위쪽에서 찾을 수 있어야 합니다. 77de68d의 부모 356a192는 두 칸 위, 1b64538의 부모 77de68d는 바로 위
- `[feature]`, `[HEAD -> main]`: 그 커밋을 가리키는 브랜치. HEAD가 있는 브랜치에는 `HEAD ->`가 붙음
- 함께 나갈 수 있는 커밋(da4b923과 77de68d)끼리는 먼저 만든 것이 먼저

<details>
<summary>안에서는: LOG 의사코드</summary>

```text
LOG():  # 부모가 항상 먼저 나오는 순서로 출력 (위상 정렬, Kahn 알고리즘)
    커밋마다 진입 차수 = 부모 수  # 아직 출력 안 된 부모가 몇 개인가
    큐 = 진입 차수가 0인 커밋들 (만든 순서대로)  # 부모가 없는 root
    큐가 빌 때까지:
        커밋 = 큐 맨 앞에서 꺼내기  # popleft
        출력 순서에 추가
        children[커밋]의 자식마다:  # 부모 쪽 표로 자식을 찾음
            진입 차수 -= 1  # 부모 하나가 출력됐다
            if 진입 차수 == 0: 큐에 넣기  # 부모가 모두 출력됐으니 이제 나갈 수 있다
    if 출력한 수 != 전체 커밋 수: 에러  # 사이클이 있으면 일부가 끝까지 못 나온다
    이름표 표 = {hash: [브랜치 이름]}  # 브랜치를 한 번만 돌아 만든다 (branch_labels)
    순서대로 3줄씩 글자로 만들기  # format_commit
```

코드: [`minigit/graph.py`](minigit/graph.py) `topological_order` · [`minigit/repository.py`](minigit/repository.py) `log_topological`, `branch_labels` · [`main.py`](main.py) `cmd_log`, `format_commit`

</details>

### 4단계. PATH와 ANCESTORS

두 커밋 사이의 가장 짧은 길, 길이 없을 때의 `No path`, 그리고 조상이 빠짐없이 나오는지 봅니다. · 평가: [항목 1](docs/evaluation.md#e1) · [항목 2 탐색 재사용](docs/evaluation.md#e2-4) · [항목 3 BFS와 무방향](docs/evaluation.md#e3-3) · ▶ [PATH](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-51) · [사전순 규칙](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-58) · [No path](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-59) · [ANCESTORS](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-62) · 파일: `practice/03_path_ancestors`, `practice/04_no_path`

**4-1. 최단 경로**

```text
mini-git> path da4b923 1b64538
Path: da4b923 -> 356a192 -> 77de68d -> 1b64538
mini-git> path 356a192 77de68d
Path: 356a192 -> 77de68d
mini-git> path 77de68d 77de68d
Path: 77de68d
```

- `path da4b923 1b64538`: 서로 다른 가지의 두 커밋. 부모(356a192)로 올라갔다가 다른 가지로 내려오는 3칸짜리 길. 부모-자식 연결을 **양쪽으로 다닐 수 있는 길(무방향)**로 보기 때문에 가능
- `path 356a192 77de68d`: 부모와 자식 사이는 1칸
- `path 77de68d 77de68d`: 자기 자신은 0칸

![BFS 최단 경로](docs/images/bfs_path.svg)

<details>
<summary>안에서는: PATH 의사코드</summary>

```text
PATH(start, goal):  # 두 커밋 사이 가장 짧은 길 (간선 수 최소)
    start, goal이 commits에 없으면 Unknown commit 에러
    # ① 도착점에서 BFS로 "도착까지 남은 거리"를 적는다
    dist = {goal: 0}; 큐 = [goal]
    큐가 빌 때까지:
        커밋 = 큐 맨 앞에서 꺼내기
        이웃(부모 + 자식)마다:  # _undirected_neighbors
            if 처음 보는 커밋:
                dist[이웃] = dist[커밋] + 1
                if 이웃 == start: 여기서 멈춤  # 출발점의 거리가 정해졌다. 더 먼 커밋은 필요 없다
                큐에 넣기
    if start가 dist에 없으면: return None  # 화면에 No path
    # ② 출발점에서 남은 거리가 1씩 줄어드는 쪽으로 걷는다
    경로 = [start]
    goal에 닿을 때까지:
        다음 = 이웃 중 dist가 정확히 1 작은 것들 가운데 hash가 가장 작은 것  # 사전순 최소 경로
        경로에 추가
    return 경로  # 화면에 Path: a -> b -> c
```

코드: [`minigit/graph.py`](minigit/graph.py) `shortest_path`, `bfs_distances` · [`minigit/repository.py`](minigit/repository.py) `path`, `_undirected_neighbors`

</details>

**4-2. 조상 찾기**

```text
mini-git> ancestors 1b64538
Ancestors of 1b64538 (2 commits):
- 77de68d: Add payment feature (Alice)
- 356a192: Initial commit (Alice)
mini-git> ancestors da4b923
Ancestors of da4b923 (1 commit):
- 356a192: Initial commit (Alice)
mini-git> ancestors 356a192
No ancestors: 356a192 is a root commit
```

- `ancestors 1b64538`: 부모 방향으로만 끝까지. 77de68d → 356a192. **da4b923은 다른 가지라 조상이 아님**
- `ancestors da4b923`: feature 가지의 조상은 356a192 하나
- `ancestors 356a192`: 첫 커밋은 조상이 없음

<details>
<summary>안에서는: ANCESTORS 의사코드</summary>

```text
ANCESTORS(hash):  # 부모 방향으로 닿을 수 있는 모든 커밋
    hash가 commits에 없으면 Unknown commit 에러
    visited = {hash}; 큐 = [hash]; 결과 = []
    큐가 빌 때까지:
        커밋 = 큐 맨 앞에서 꺼내기
        부모마다:  # 이웃 함수가 _parents_of (PATH와 다른 점은 이 한 줄)
            if 처음 보는 커밋:  # 두 길로 만나도 한 번만
                visited에 추가; 결과에 추가; 큐에 넣기
    return 결과  # 가까운 조상부터
```

코드: [`minigit/graph.py`](minigit/graph.py) `find_ancestors` → `bfs_order` · [`minigit/repository.py`](minigit/repository.py) `ancestors`, `_parents_of`

</details>

**4-3. 길이 없을 때 (다른 터미널 창에서 확인)**

2단계의 저장소는 그대로 두고, **터미널 창을 하나 더 열어** `python3 main.py`를 띄운 뒤 칩니다. 첫 커밋 **전에** 브랜치를 만들어 두면, 두 브랜치에서 각각 부모 없는 커밋이 생겨 서로 이어지지 않습니다.

```text
mini-git> init "Alice"
Initialized repository.
Current branch: main
Current user: Alice
mini-git> branch island
Created branch: island
mini-git> commit "Initial commit"
[main 356a192] Initial commit
mini-git> switch island
Switched to branch: island
mini-git> commit "Island root"
[island da4b923] Island root
mini-git> path 356a192 da4b923
No path
mini-git> ancestors da4b923
No ancestors: da4b923 is a root commit
```

- `branch island`: 커밋이 없을 때 만든 브랜치는 아무것도 가리키지 않음
- `commit "Island root"`: island에는 부모로 삼을 커밋이 없어서 이 커밋도 root
- `path 356a192 da4b923`: 도착점에서 아무리 넓혀도 출발점이 안 나옴 → `No path`

확인이 끝나면 이 창은 `exit`로 닫고, 원래 창에서 5단계로 갑니다.

### 5단계. SEARCH

단어와 작성자로 커밋을 찾는지, 대소문자를 가리지 않는지 봅니다. · 평가: [항목 1](docs/evaluation.md#e1) · [항목 2 색인 갱신 시점](docs/evaluation.md#e2-3) · [항목 3 역색인이 빠른 이유](docs/evaluation.md#e3-5) · ▶ [SEARCH](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-70) · [색인이 채워지는 순간](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-22) · 파일: `practice/05_search`

![역색인](docs/images/inverted_index.svg)

```text
mini-git> search login
Found 2 commits:
- da4b923: Add login feature (Alice)
- 1b64538: Fix login bug (Bob)
mini-git> search LOGIN
Found 2 commits:
- da4b923: Add login feature (Alice)
- 1b64538: Fix login bug (Bob)
mini-git> search "add feature"
Found 2 commits:
- da4b923: Add login feature (Alice)
- 77de68d: Add payment feature (Alice)
mini-git> search "login bug"
Found 1 commit:
- 1b64538: Fix login bug (Bob)
mini-git> search nothing
No commits found.
mini-git> search --author=bob
Found 1 commit:
- 1b64538: Fix login bug (Bob)
mini-git> search --author=ALICE
Found 3 commits:
- 356a192: Initial commit (Alice)
- da4b923: Add login feature (Alice)
- 77de68d: Add payment feature (Alice)
```

- `search login`: 색인의 `login` 줄 `[da4b923, 1b64538]`을 꺼낸 것이 곧 답. 커밋 메시지를 하나씩 읽지 않음
- `search LOGIN`: 검색어도 소문자로 바꿔 같은 줄을 찾음
- `search "add feature"`, `search "login bug"`: 단어가 여러 개면 **모든 단어가 들어 있는** 커밋만 (목록끼리 겹치는 것)
- `search nothing`: 색인에 없는 단어
- `search --author=bob`, `--author=ALICE`: 작성자 색인. 역시 대소문자를 가리지 않음

<details>
<summary>안에서는: SEARCH 의사코드</summary>

```text
SEARCH(keyword):  # 단어가 들어간 커밋 찾기
    단어들 = keyword를 공백으로 나누고 소문자로  # 커밋할 때와 같은 규칙 (tokenize)
    결과 = keyword_index[첫 단어]  # 딕셔너리에서 한 번에 꺼냄. 없으면 빈 목록
    나머지 단어마다:
        결과 = 결과 중 keyword_index[단어]에도 있는 것만  # 교집합
    return 결과의 hash마다 commits[hash]  # 만든 순서 그대로

SEARCH --author=name:
    return author_index[name 소문자]의 hash마다 commits[hash]
```

코드: [`minigit/repository.py`](minigit/repository.py) `search_keyword`, `search_author` · [`minigit/index.py`](minigit/index.py) `InvertedIndex.get`

</details>

### 6단계. 정렬

작성자순 · 날짜순으로 정렬되고, 같은 작성자의 커밋은 만든 순서가 유지되는지 봅니다. · 평가: [항목 1](docs/evaluation.md#e1) · [항목 3 정렬 복잡도와 안정성](docs/evaluation.md#e3-4) · ▶ [정렬](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-79) · [값이 같을 때](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-82) · 파일: `practice/06_sort`

앞의 저장소는 작성자순으로 정렬해도 순서가 그대로라서, **새로 실행해** 작성자를 섞어 커밋합니다 (Zoe → Alice → Zoe → Bob).

```text
mini-git> init "Zoe"
Initialized repository.
Current branch: main
Current user: Zoe
mini-git> commit "Initial commit"
[main 356a192] Initial commit
mini-git> init "Alice"
Repository already initialized.
Current user: Alice
mini-git> commit "Add login"
[main da4b923] Add login
mini-git> init "Zoe"
Repository already initialized.
Current user: Zoe
mini-git> commit "Fix typo"
[main 77de68d] Fix typo
mini-git> init "Bob"
Repository already initialized.
Current user: Bob
mini-git> commit "Add docs"
[main 1b64538] Add docs
mini-git> log --sort-by=author
commit da4b923 (Alice, 2026-01-01 09:01:00)
    parents: 356a192
    Add login
commit 1b64538 (Bob, 2026-01-01 09:03:00) [HEAD -> main]
    parents: 77de68d
    Add docs
commit 356a192 (Zoe, 2026-01-01 09:00:00)
    parents: (none)
    Initial commit
commit 77de68d (Zoe, 2026-01-01 09:02:00)
    parents: da4b923
    Fix typo
mini-git> log --sort-by=date
commit 356a192 (Zoe, 2026-01-01 09:00:00)
    parents: (none)
    Initial commit
commit da4b923 (Alice, 2026-01-01 09:01:00)
    parents: 356a192
    Add login
commit 77de68d (Zoe, 2026-01-01 09:02:00)
    parents: da4b923
    Fix typo
commit 1b64538 (Bob, 2026-01-01 09:03:00) [HEAD -> main]
    parents: 77de68d
    Add docs
```

- `log --sort-by=author`: Alice → Bob → Zoe. **Zoe의 두 커밋은 만든 순서(356a192 → 77de68d) 그대로** = 안정 정렬
- 이 정렬에서는 부모(356a192)가 자식(da4b923)보다 아래에 올 수 있습니다. 과제 요구가 "작성자 기준"이기 때문이고, 부모 순서까지 지키려면 [평가 4 Q3](docs/evaluation.md#e4-3)처럼 바꿉니다
- `log --sort-by=date`: 시각이 이른 순서

![병합 정렬](docs/images/merge_sort.svg)

<details>
<summary>안에서는: 병합 정렬 의사코드</summary>

```text
merge_sort(items, key):  # key(item) 오름차순으로 정렬한 새 목록
    if 1개 이하: return 그대로  # 1개는 이미 정렬된 상태
    가운데에서 반으로 나눔
    left = merge_sort(왼쪽 반, key)  # 각자 정렬
    right = merge_sort(오른쪽 반, key)
    return 합치기(left, right)

합치기(left, right):  # 정렬된 두 줄을 하나로
    두 줄 모두 남아 있는 동안:
        if key(right 맨 앞) < key(left 맨 앞):  # 오른쪽이 "더 작을 때만"
            right 맨 앞을 결과에
        else:  # 같으면 왼쪽(원래 앞에 있던 것) 먼저 → 안정 정렬
            left 맨 앞을 결과에
    남은 것을 그대로 붙임

LOG --sort-by=author → merge_sort(커밋들, key = 작성자 소문자)
LOG --sort-by=date   → merge_sort(커밋들, key = timestamp)
```

코드: [`minigit/sorting.py`](minigit/sorting.py) `merge_sort`, `_merge` · [`minigit/repository.py`](minigit/repository.py) `log_sorted`

</details>

### 7단계. 에러 처리

잘못된 입력에 표준 메시지가 나오고 프로그램이 죽지 않는지 봅니다. · 평가: [항목 1](docs/evaluation.md#e1) · 파일: `practice/07_errors`

새로 실행해서 칩니다.

```text
mini-git> log
Not initialized. Run INIT <user_name> first.
mini-git> init "Alice"
Initialized repository.
Current branch: main
Current user: Alice
mini-git> commit "Initial commit"
[main 356a192] Initial commit
mini-git> switch dev
Unknown branch: dev
mini-git> ancestors abc1234
Unknown commit: abc1234
mini-git> path 356a192
Invalid args
Usage: PATH <commit1> <commit2>
mini-git> log --sort-by=size
Invalid args
Usage: LOG [--sort-by=date|author]
mini-git> commit
Invalid args
Usage: COMMIT <message>
mini-git> branch main
Branch already exists: main
mini-git> commit "oops
Invalid args (check your quotes)
mini-git> hello
Unknown command: hello (type HELP)
```

- `log` (INIT 전): 저장소가 없다는 안내
- `switch dev` → `Unknown branch: <name>`, `ancestors abc1234` → `Unknown commit: <hash>`: 과제 표준 메시지
- `path 356a192`, `log --sort-by=size`, `commit`: 인자 개수나 값이 틀리면 `Invalid args` + 올바른 쓰는 법
- `branch main`, `commit "oops`, `hello`: 과제 외 추가 에러 (이미 있는 브랜치, 따옴표 짝, 모르는 명령)

---

## 규모가 커지면

> 평가 항목 4의 첫 질문 **"커밋 수가 10배 늘어났을 때 병목이 될 지점과 개선 방향"**에 대한 근거입니다. 예측만 적지 않고 **직접 재고, 고칠 수 있는 곳은 고치고, 남은 것은 방향을 정했습니다.** 자세한 답변은 [평가 문서 4-1](docs/evaluation.md#e4-1).

**① 재 보기** — `python3 bench/scale_bench.py`가 커밋 1천 · 1만 · 10만 개짜리 저장소(브랜치는 커밋 55개마다 1개, 작성자 5명, 흔한 단어와 드문 단어가 섞인 메시지)를 만들어 명령마다 시간을 잽니다.

![커밋 100,000개일 때 연산별 시간](docs/images/scale_measured.svg)

| 연산 | 1,000개 | 10,000개 | 100,000개 | 10배 늘면 | 왜 |
|---|---:|---:|---:|---|---|
| COMMIT 1번 | 4.7 µs | 4.0 µs | 4.5 µs | 그대로 | 딕셔너리에 넣기 + 단어 몇 개 색인 |
| hash로 커밋 찾기 | 0.05 µs | 0.06 µs | 0.06 µs | 그대로 | 해시맵 O(1) |
| SEARCH 드문 단어 (결과 1개) | 0.35 µs | 0.35 µs | 0.36 µs | 그대로 | 역색인 O(1) |
| PATH 가까운 두 커밋 | 1.5 µs | 1.4 µs | 1.4 µs | 그대로 | 출발점을 만나면 멈춤 (②에서 고침) |
| SEARCH 흔한 단어 `fix` (커밋의 40%) | 8.5 µs | 0.10 ms | 2.3 ms | 약 24배 | 결과 4만 개를 꺼내는 비용 |
| ANCESTORS 맨 끝 커밋 | 0.12 ms | 1.9 ms | 29.9 ms | 약 16배 | 조상 수만큼 |
| PATH 가장 먼 두 커밋 | 0.46 ms | 6.2 ms | 76.5 ms | 약 12배 | 그래프 전체 O(V + E) |
| LOG (순서 계산 + 화면 글자) | 1.5 ms | 15.7 ms | 210 ms | 약 13배 | 커밋마다 한 번씩 O(V + E) |
| **LOG --sort-by=author** | 1.5 ms | 18.0 ms | **242 ms** | 약 13배 | **부를 때마다 전체를 다시 정렬 O(n log n)** |

**병목 순서**: ① 매번 전체를 정렬하는 `LOG --sort-by` → ② 전체를 출력하는 `LOG` → ③ 멀리 떨어진 `PATH` → ④ 깊은 `ANCESTORS` → ⑤ 흔한 단어 `SEARCH`. 커밋 저장과 hash 조회, 드문 단어 검색은 병목이 아닙니다.

**② 고친 곳** — 재 보니 예상 밖으로 느린 곳이 둘 있어서 코드를 고쳤습니다. 결과는 예전과 같고(벤치가 두 방식의 결과를 비교), 시간만 줄었습니다.

![개선 전 / 후](docs/images/scale_fixes.svg)

| 고친 곳 | 전 | 후 | 바꾼 것 | 코드 |
|---|---:|---:|---|---|
| PATH 가까운 두 커밋 | 61.1 ms | 1.4 µs | 도착점에서 거리를 재다가 **출발점을 만나면 멈춤**. 예전에는 바로 옆 커밋이어도 10만 개 전부의 거리를 구했음 | [`graph.py`](minigit/graph.py) `bfs_distances(stop_at=...)` |
| LOG 화면 글자 만들기 | 5,379 ms | 139 ms | 커밋마다 브랜치 1,819개를 훑던 것(O(V × B))을 **`{hash: [브랜치 이름]}` 표를 한 번 만들어 꺼내 쓰기**(O(V + B))로 | [`repository.py`](minigit/repository.py) `branch_labels` |

**③ 남은 병목의 개선 방향** (구현하지 않고 측정으로 근거만 남긴 것)

| 병목 | 자료구조 / 알고리즘 개선 | 근거 |
|---|---|---|
| `LOG --sort-by` 242 ms | 정렬된 목록을 **유지**하고, COMMIT 때 새 커밋 1개만 이분 탐색으로 제자리에 끼워 넣기 | 벤치 표 5: 전체 정렬 242 ms → 끼워 넣기 4.7 µs |
| `LOG` 210 ms, 출력 30만 줄 | 최근 N개만 보여 주기(페이지). 순서도 매번 계산하지 않고 **만든 순서 목록**을 유지(부모는 항상 자식보다 먼저 만들어지므로 만든 순서가 곧 '부모 먼저'인 순서) | 출력 줄 수가 커밋 수에 비례 |
| 먼 `PATH` 76.5 ms | 출발점과 도착점 **양쪽에서 동시에** 넓혀 가는 양방향 BFS, 자주 묻는 쌍은 결과 기억 | 지금은 한쪽에서 전체를 봄 |
| 흔한 단어 `SEARCH` 2.3 ms | 여러 단어 검색은 **가장 짧은 목록부터** 교집합, 결과는 앞 N개만 | `fix` 목록이 39,749개 (커밋의 40%) |
| 7자리 hash | 커밋이 늘면 hash 길이를 늘리기 | 10만 개에서 7자리가 **17번** 겹쳐 다시 만듦 (겹침은 커밋 수의 제곱에 비례) |

**④ 한 대에 다 못 담을 만큼 커지면: 색인 분산** — 커밋 10만 개에 메모리 66.9 MB이므로 1,000만 개면 약 6.7 GB를 한 프로세스가 들고 있어야 합니다. 그때는 색인을 여러 조각으로 나눕니다. 4조각으로 나눠 본 실험에서 **커밋을 만든 순서로 나누는 쪽**이 저장량이 고르고(25%씩), 새 커밋이 최신 조각 하나만 건드리며, 조각 순서대로 이어 붙이면 결과가 만든 순서 그대로라 이쪽을 고릅니다. 요청(트래픽)이 늘면 바뀌지 않는 옛 조각은 복사본을 여러 개 두고 읽기를 나눠 받습니다.

![색인 분산](docs/images/index_shards.svg)

---

## 함께 보는 문서

| 함께 보는 문서 | 내용 |
|---|---|
| [작동 원리 애니메이션](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html) (`docs/animation.html`) | **[다음] 버튼으로 보는 작동 원리.** 왼쪽에 순서, 가운데 위에 지금 하는 일 하나(무엇을, 왜, 그 결과, 자료구조), 그 아래에 그림, 오른쪽에 저장소. 네 칸의 자리와 크기는 처음부터 끝까지 같고 안의 내용만 바뀝니다. 한 장면에 한 줄씩 진행. 구조(명령 한 줄이 지나가는 길) → INIT → COMMIT → 브랜치 → SWITCH → LOG → PATH → ANCESTORS → SEARCH → 정렬 → 커지면? 순서이고, 그 줄이 바꾼 저장소 칸이 옆에 표시됨. 저장소는 Repository 구조체를 상자 하나로 그리고, 그 안에 칸 8개가 `__init__` 순서대로 쌓여 있음(아직 채우지 않은 칸은 "아직 없음"). INIT이 위에서부터 한 칸씩 채움. 칸 안은 자료구조 모양(문자열 상자, dict의 key → value)으로 그림 |
| [메모리 속 모습](https://codewhite7777.github.io/codyssey_B5-2/docs/memory.html) (`docs/memory.html`) | **명령을 직접 쳐 보는 저장소 표.** 실제 프로그램과 같은 규칙으로 동작하고, 방금 명령이 읽은 칸과 쓴 칸, 명령별 읽기 · 쓰기 표, B5-1(Mini Redis)과의 구조 비교를 보여 줌 |
| [practice/](practice/) | 따라 치기 2~7단계의 명령(`.txt`)과 나와야 할 화면(`.expected`) |
| [docs/evaluation.md](docs/evaluation.md) | **평가표 항목 1~4 정리.** 질문마다 보여줄 곳(그림, 코드 위치, 애니메이션 장면)과 말하기 예시 |
| [docs/concepts.md](docs/concepts.md) | 커밋 그래프, DAG, 해시맵, 위상 정렬, BFS, 병합 정렬, 역색인을 이 프로젝트의 실제 커밋으로 설명 |
| [bench/scale_bench.py](bench/scale_bench.py) | 규모별 측정 스크립트. `python3 bench/scale_bench.py`로 위 표를 다시 만들 수 있음 (약 25초) |
