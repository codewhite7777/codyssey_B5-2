# 피어 평가 준비

평가표 항목 1~4의 질문마다 **무엇을 보여주고, 어떻게 답할지**를 정리합니다.

[← README](../README.md) · [개념 정리](concepts.md) · ▶ [작동 원리 애니메이션](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html) · ▶ [메모리 속 모습](https://codewhite7777.github.io/codyssey_B5-2/docs/memory.html)

| 항목 | 묻는 것 | 보여줄 것 |
|---|---|---|
| [1](#e1) | INIT, BRANCH/SWITCH/COMMIT, LOG, PATH, ANCESTORS, SEARCH/정렬이 요구대로 동작하는가 | README 따라 치기 2~7단계를 한 줄씩 시연 + 테스트 31개 |
| [2](#e2-1) | 저장소 구조 분리, hash 조회와 중복 방지, 역색인 갱신 시점, 탐색 재사용, docstring 기준 | 코드 위치 + 애니메이션 장면 + 테스트 |
| [3](#e3-1) | 왜 DAG, 위상 정렬, BFS와 무방향, 정렬 복잡도와 안정성, 역색인이 빠른 이유 | 그림 + 따라 치기 화면 + 애니메이션 장면 |
| [4](#e4-1) | 10배 병목과 개선, PATH를 부모 방향만, 작성자순 + 부모 먼저, 카운터 ↔ 난수 hash | **측정값** + 그림 + 고친 코드 |

![평가표 한눈에 보기](images/eval_map.svg)

---

## 평가 진행 순서 (시연)

README의 [구조](../README.md#구조) 그림으로 전체를 먼저 보여주고, [따라 치며 검증하기](../README.md#따라-치며-검증하기)를 0단계부터 한 줄씩 치면서 아래 질문에 답합니다. 단계마다 같은 장면의 **애니메이션** 링크가 있어서, 결과(항목 1)와 안쪽 원리(항목 2, 3)를 같은 자리에서 보여줄 수 있습니다.

| 순서 | 할 것 | 답하는 항목 |
|---|---|---|
| 1 | README **구조**: 질문마다 맡은 자료구조 표, 파일 구성 그림 → [애니메이션 구조](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-1)(명령 한 줄이 지나가는 길) → [메모리 속 모습](https://codewhite7777.github.io/codyssey_B5-2/docs/memory.html)으로 저장소 표와 명령별 읽기 · 쓰기 | 항목 2 |
| 2 | [따라 치기 1단계](../README.md#1단계-init) INIT → [2단계](../README.md#2단계-branch--switch--commit) COMMIT → BRANCH → SWITCH → COMMIT → 애니메이션으로 hash 만들기, 이름표 이동, 색인 갱신 | 항목 1, 2 |
| 3 | [3단계](../README.md#3단계-log): LOG → 애니메이션으로 부모 수 세기와 대기 줄 | 항목 1, 3 |
| 4 | [4단계](../README.md#4단계-path) PATH, No path → [5단계](../README.md#5단계-ancestors) ANCESTORS → 애니메이션으로 거리를 적어 가는 순서, 같은 BFS에 이웃만 다른 것 | 항목 1, 2, 3 |
| 5 | [6단계](../README.md#6단계-search와-정렬): SEARCH, 정렬 → 색인 한 줄, 값이 같을 때 왼쪽 먼저 | 항목 1, 3 |
| 6 | [7단계](../README.md#7단계-에러-처리): 에러 메시지 | 항목 1 |
| 7 | 테스트 31개: `python3 -m unittest` (방금 보여 준 동작을 자동으로 다시 확인) | 항목 1 |
| 8 | `python3 bench/scale_bench.py` 결과 표와 이 문서의 항목 4 | 항목 4 |

---

<a id="e1"></a>
## 항목 1. 결과물이 요구사항대로 동작하는가

| 평가 질문 | 상태 | 보여줄 곳 |
|---|---|---|
| `INIT <user_name>` 실행 후 main 브랜치 / HEAD / 현재 사용자가 정상 초기화되는가? | ✅ | 따라 치기 [1단계](../README.md#1단계-init), `test_init_sets_branch_head_user`, [애니메이션](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-11) |
| `BRANCH <name>` 생성 후 `SWITCH <name>`으로 전환되며, 이후 COMMIT이 해당 브랜치에 반영되는가? | ✅ | [2단계](../README.md#2단계-branch--switch--commit) 2-2, 2-3 (`practice/01_commit_branch`), `test_commit_goes_to_current_branch`, `test_branches_grow_separately`, [애니메이션](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-34) |
| LOG가 "부모 커밋이 자식 커밋보다 먼저" 출력되는가? | ✅ | [3단계](../README.md#3단계-log) (`practice/02_log`), `test_log_parents_before_children` |
| `PATH <a> <b>`가 경로가 있으면 최단 경로를, 없으면 `No path`를 출력하는가? | ✅ | [4단계](../README.md#4단계-path) 4-1, 4-2 (`practice/03`, `04_no_path`), `test_path`, `test_no_path_between_unconnected_commits`, 사전순 규칙은 `test_shortest_path_picks_smallest_when_tied` |
| `ANCESTORS <hash>`가 모든 조상을 빠짐없이 출력하는가? | ✅ | [5단계](../README.md#5단계-ancestors), `test_ancestors`, `test_ancestors_all_and_no_duplicates` |
| `SEARCH <keyword>` / `SEARCH --author=<name>` / `LOG --sort-by=date\|author`가 요구대로 동작하는가? | ✅ | [6단계](../README.md#6단계-search와-정렬) (`practice/05_search`, `06_sort`), `test_search_*`, `test_log_sort_by_author_and_date` |

실행 화면은 README 따라 치기에 **실제 출력 그대로** 있고, `practice/`의 기대 결과와 비교할 수 있습니다. 커밋 hash는 카운터로 만들기 때문에 누가 언제 실행해도 `356a192`, `da4b923`, `77de68d`, `1b64538` 순서로 나옵니다.

**말하기**
> "과제 결과 예시를 그대로 넣으면 같은 흐름이 나옵니다. LOG는 각 커밋의 parents 줄에 적힌 hash가 항상 자기보다 위에 있는 것으로 '부모 먼저'를 확인하실 수 있습니다. PATH는 다른 가지의 두 커밋을 넣어서 부모로 올라갔다 내려오는 길이 나오는 것, 이어지지 않은 두 커밋에서 No path가 나오는 것을 보여드리겠습니다. 이 동작들은 테스트 31개로 자동 확인하고, LOG처럼 시간이 찍히는 출력은 고정된 시계를 넣어 글자 하나까지 비교합니다."

---

## 항목 2. 구조를 설명할 수 있는가

<a id="e2-1"></a>
### Q. 커밋 저장소 / 브랜치 / HEAD / 사용자 정보를 어떤 구조로 분리했고, 각 책임은?

**보여줄 곳**: [`repository.py`](../minigit/repository.py) `Repository.__init__` · [애니메이션 INIT 9~14단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-9) (Repository 구조체의 칸 8개를 INIT이 위에서부터 하나씩 채우는 모습: user와 head는 문자열, branches · commits · children · 찾아보기는 dict, _counter는 정수)

**직접 확인**: [애니메이션 26~62단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-26) (BRANCH는 이름표 한 줄만 늘고, SWITCH는 `head` 글자만 바뀌고, COMMIT은 현재 브랜치 이름표만 움직이는 것) · [메모리 속 모습](https://codewhite7777.github.io/codyssey_B5-2/docs/memory.html) (명령을 직접 쳐서 읽은 칸과 쓴 칸을 확인. 맨 아래 표에 명령마다 읽고 쓰는 표가 정리돼 있음)

![프로젝트 구조](images/architecture.svg)

| 가진 것 | 구조 | 책임 |
|---|---|---|
| `commits` | `dict` hash → `Commit` | 커밋 기록 보관, hash로 O(1) 조회. 한 번 넣으면 바뀌지 않음 |
| `children` | `dict` hash → 자식 hash 목록 | 부모 → 자식 방향으로 가는 길. LOG(진입 차수 줄이기), PATH(양쪽 이동)가 씀 |
| `branches` | `dict` 이름 → hash 또는 `None` | 브랜치 = 커밋 하나를 가리키는 이름표. COMMIT 때 이 값만 바뀜 |
| `head` | 문자열 (브랜치 **이름**) | "지금 어느 브랜치에 있나". 실제 Git처럼 커밋이 아니라 브랜치를 가리킴 |
| `user` | 문자열 | 새 커밋의 author |
| `keyword_index`, `author_index` | `InvertedIndex` | 검색 전용 |

파일도 역할로 나눴습니다: 화면([`main.py`](../main.py)) / 데이터([`repository.py`](../minigit/repository.py)) / 계산([`graph.py`](../minigit/graph.py), [`sorting.py`](../minigit/sorting.py), [`index.py`](../minigit/index.py)).

**말하기**
> "커밋은 한 번 만들면 바뀌지 않는 기록이고, 브랜치와 HEAD는 움직이는 이름표라서 서로 다른 딕셔너리에 뒀습니다. HEAD는 커밋 hash가 아니라 브랜치 이름을 담습니다. 그래서 COMMIT은 `branches[head]` 한 곳만 바꾸면 현재 브랜치가 한 칸 전진하고, SWITCH는 글자 하나만 바꾸면 됩니다. 계산하는 코드는 저장소를 모르게 따로 빼서, 저장소 없이도 테스트하고 다시 쓸 수 있습니다."

<a id="e2-2"></a>
### Q. 커밋 hash로 빠르게 조회하기 위해 어떤 키-값 구조를 사용했고, 중복/충돌을 어떻게 방지했나?

**보여줄 곳**: [`repository.py`](../minigit/repository.py) `get_commit`, `_new_hash`

**직접 확인**: [애니메이션 19단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-19) (카운터 → SHA-1 → 앞 7자리 → 있는지 확인) · 테스트 `test_collision_is_retried` (첫 후보를 일부러 막아 두면 다음 후보를 씀), `test_unique_even_when_seven_chars_collide`

```python
def _new_hash(self):
    while True:
        self._counter += 1
        candidate = hashlib.sha1(str(self._counter).encode()).hexdigest()[:7]
        if candidate not in self.commits:     # 딕셔너리라 O(1). 이미 있으면 버리고 다음 카운터로
            return candidate
```

- **조회**: `commits`는 파이썬 `dict`(해시 테이블)입니다. `commits[hash]`와 `hash in commits`가 평균 O(1). 측정해 보면 커밋 1천 개에서 0.05 µs, 10만 개에서 0.06 µs로 **커밋 수와 상관없습니다.**
- **중복 방지**: 카운터는 같은 값이 두 번 나오지 않습니다. 다만 SHA-1을 7자리로 **잘랐기 때문에** 서로 다른 카운터가 같은 7자리가 될 수 있습니다. 그래서 `commits`에 이미 있는지 확인하고, 있으면 다시 만듭니다.
- **실제로 겹치나**: 벤치에서 커밋 10만 개를 만들면 7자리가 **17번** 겹쳤고, 이 확인 덕분에 하나도 덮어쓰이지 않았습니다.

![hash 전략](images/hash_strategy.svg)

**말하기**
> "커밋은 딕셔너리에 hash를 키로 넣어서, 커밋이 10만 개여도 한 번에 찾습니다. hash는 카운터를 SHA-1에 넣고 앞 7자리를 씁니다. 7자리로 자르면 겹칠 수 있어서, 만든 값이 이미 있으면 카운터를 올려 다시 만듭니다. 실제로 10만 개를 만들면 17번 겹치는데 한 번도 덮어쓰이지 않습니다."

<a id="e2-3"></a>
### Q. 커밋이 추가될 때 역색인(author/keyword)을 어떤 시점에, 어떤 방식으로 갱신하나?

**보여줄 곳**: [`repository.py`](../minigit/repository.py) `commit`의 마지막 세 줄, [`index.py`](../minigit/index.py) `tokenize`, `InvertedIndex.add`

**직접 확인**: [애니메이션 22단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-22) (커밋 직후 색인에 줄이 생김) · [18~23단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-18) (commit() 코드 순서) · [메모리 속 모습](https://codewhite7777.github.io/codyssey_B5-2/docs/memory.html)에서 `commit` 실행 (8단계 중 7, 8번째가 색인 쓰기) · 테스트 `test_search_keyword_uses_index_and_ignores_case`, `test_same_word_twice_is_indexed_once`

![COMMIT 한 번에 일어나는 일](images/commit_process.svg)

- **시점**: `Repository.commit()` 안에서, 커밋을 표에 넣고 브랜치를 옮긴 **바로 다음**입니다. 커밋 저장과 색인이 한 함수 안에서 함께 끝납니다.
- **방식**:
  - `tokenize(message)` = 메시지를 공백으로 나누고(`split`) 소문자로(`lower`) → 단어마다 `keyword_index.add(단어, hash)`
  - `author_index.add(user.lower(), hash)`
  - 한 메시지에 같은 단어가 두 번 나와도(`"fix fix bug"`) 목록의 마지막 값과 비교해 **한 번만** 넣습니다
- 검색할 때는 아무것도 계산하지 않고 **꺼내기만** 합니다.

**말하기**
> "색인은 검색할 때가 아니라 커밋할 때 갱신합니다. commit 함수 안에서 메시지를 공백으로 나누고 소문자로 바꾼 단어마다, 그리고 작성자에 이 커밋의 hash를 붙입니다. 커밋 저장과 색인이 같은 함수에서 끝나기 때문에 커밋은 있는데 검색이 안 되는 어긋난 상태가 생기지 않습니다."

<a id="e2-4"></a>
### Q. LOG, PATH, ANCESTORS에서 사용하는 그래프 탐색 로직을 어떻게 재사용 가능하게 구성했나?

**보여줄 곳**: [`graph.py`](../minigit/graph.py) 맨 위 설명과 `bfs_order`, [`repository.py`](../minigit/repository.py) `_parents_of`, `_children_of`, `_undirected_neighbors`

**직접 확인**: [애니메이션 103~105단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-103) (ANCESTORS는 부모만, PATH는 부모 + 자식을 이웃으로) · 흐름: [PATH](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-78), [ANCESTORS](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-97) · 테스트 `TestGraph` (저장소 없이 딕셔너리만으로 탐색 함수를 확인)

`graph.py`의 함수는 저장소를 모르고, **"이 노드의 이웃을 돌려주는 함수"를 인자로 받습니다.** 같은 BFS에 넘기는 함수만 바꿔 다른 질문에 답합니다.

| 명령 | graph.py 함수 | 넘기는 이웃 함수 |
|---|---|---|
| ANCESTORS | `find_ancestors` → `bfs_order` | `_parents_of` (부모만) |
| PATH | `shortest_path` → `bfs_distances` | `_undirected_neighbors` (부모 + 자식) |
| LOG | `topological_order` | `_parents_of` (진입 차수), `_children_of` (차수 줄이기) |

```python
# repository.py
def ancestors(self, commit_hash):
    return [self.commits[h] for h in find_ancestors(commit_hash, self._parents_of)]

def path(self, start, goal):
    return shortest_path(start, goal, self._undirected_neighbors)
```

**말하기**
> "탐색 함수는 저장소를 직접 보지 않고 이웃을 알려 주는 함수를 인자로 받습니다. ANCESTORS는 부모만 돌려주는 함수를, PATH는 부모와 자식을 함께 돌려주는 함수를 넘깁니다. 그래서 BFS 코드는 하나이고, 간선 정의를 바꾸라는 요구가 와도 넘기는 함수만 바꾸면 됩니다. 테스트도 저장소 없이 딕셔너리로 만든 작은 그래프로 합니다."

<a id="e2-5"></a>
### Q. 주요 함수/클래스에 docstring/주석을 어떤 기준으로 작성했나?

**보여줄 곳**: [`graph.py`](../minigit/graph.py) (파일 맨 위, `shortest_path`, `topological_order`), [`sorting.py`](../minigit/sorting.py) `_merge`의 주석

| 어디에 | 무엇을 적나 | 예 |
|---|---|---|
| 모든 파일 맨 위 | 이 파일이 맡은 책임 | `graph.py`: "저장소를 모르고 이웃 함수만 받는다" |
| 모든 클래스 · 공개 함수 | 무엇을 받아 무엇을 돌려주나, 실패하면 무엇이 되나 | `shortest_path`: "없으면 None" |
| 알고리즘 함수 | 단계(1, 2, 3)와 **시간복잡도** | `topological_order`: Kahn 3단계, O(V + E) |
| 한 줄 주석 | 코드만 봐서는 안 보이는 **이유**만 | `_merge`: "같으면 왼쪽 먼저 → 안정 정렬" |

코드를 그대로 읽어 주는 주석(`i += 1  # i를 1 올린다`)은 쓰지 않았습니다.

**말하기**
> "파일 맨 위에는 그 파일의 책임을, 함수에는 입력과 출력과 실패했을 때의 결과를 적었습니다. 알고리즘 함수에는 단계와 시간복잡도를 넣었고, 한 줄 주석은 왜 그렇게 했는지가 코드에 안 보이는 곳에만 달았습니다."

---

## 항목 3. 개념을 설명할 수 있는가

<a id="e3-1"></a>
### Q. 커밋 그래프가 왜 DAG여야 하는지, 사이클이 생기면 어떤 문제가 발생하나?

**직접 확인**: [개념: DAG 147~153단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-147) · [애니메이션 73~75단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-73) (사이클이 있으면 진입 차수 0인 커밋이 없어 LOG가 시작도 못 함) · 테스트 `test_topological_order_detects_cycle`

![DAG와 사이클](images/dag.svg)

- **방향(Directed)**: 커밋은 "내 부모는 누구"만 기억합니다. 자식 → 부모 한 방향.
- **비순환(Acyclic)**: 화살표를 따라가도 출발한 커밋으로 돌아오지 않습니다.
- **사이클이 생기면**
  - LOG: 모두가 "내 부모가 먼저"를 기다려서 **아무도 먼저 나갈 수 없습니다** (위상 정렬 불가 → 코드는 `ValueError`)
  - ANCESTORS: 방문 표시가 없으면 끝없이 돌고, 있어도 "내가 내 조상"이라는 말이 안 되는 결과가 나옵니다
  - 의미: "이 변경은 저 변경 다음에 일어났다"는 순서 자체가 깨집니다
- **Mini Git에서 보장되는 이유**: 새 커밋의 부모는 항상 **이미 있는 커밋**(HEAD)입니다. 아직 없는 커밋을 부모로 둘 방법이 없어서 화살표는 늘 과거를 향합니다.

**말하기**
> "커밋은 부모만 가리키고, 부모는 항상 먼저 만들어진 커밋이라 화살표를 따라가면 과거로만 갑니다. 만약 사이클이 있으면 서로가 서로의 부모가 되어서 LOG에서 누구를 먼저 출력할지 정할 수 없고 조상 찾기도 끝나지 않습니다. 저희 코드는 부모를 HEAD로만 정하기 때문에 사이클이 생길 수 없고, 그래도 위상 정렬에서 출력 개수가 모자라면 에러를 내도록 해 뒀습니다."

<a id="e3-2"></a>
### Q. LOG에서 "부모가 먼저" 조건을 만족시키기 위해 어떤 접근을 적용했나?

**보여줄 곳**: [`graph.py`](../minigit/graph.py) `topological_order`

**직접 확인**: [개념: 위상 정렬 154~159단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-154) · [애니메이션 65~72단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-65) (부모 수 세기 → 대기 줄에서 꺼낼 때마다 한 커밋씩 출력) · 따라 치기 [3단계](../README.md#3단계-log)

![위상 정렬](images/topo_sort.svg)

| 단계 | 하는 일 |
|---|---|
| ① | 커밋마다 **진입 차수 = 부모 수**를 센다 |
| ② | 진입 차수가 0인 커밋(root)을 큐에 넣는다 (만든 순서대로) |
| ③ | 큐에서 꺼내 출력하고, 그 **자식들의 진입 차수를 1씩** 줄인다 |
| ④ | 0이 된 자식을 큐에 넣고, 큐가 빌 때까지 반복 |

진입 차수가 0이 됐다는 것은 "내 부모가 모두 출력됐다"는 뜻이므로, 부모 먼저가 **정의상** 지켜집니다. 시간은 O(V + E).

**말하기**
> "위상 정렬, 그중 Kahn 알고리즘을 썼습니다. 커밋마다 아직 출력 안 된 부모 수를 세고, 그 수가 0인 커밋만 큐에서 꺼내 출력합니다. 출력할 때마다 그 자식의 남은 부모 수를 1씩 줄이고, 0이 되면 큐에 넣습니다. 시간순으로 정렬하지 않은 이유는, 시간은 시계가 틀리면 순서가 뒤집힐 수 있지만 부모-자식 관계는 틀릴 수 없기 때문입니다."

<a id="e3-3"></a>
### Q. PATH에서 최단 경로를 찾기 위해 어떤 알고리즘을 선택했고, 간선을 무방향으로 정의한 이유는?

**보여줄 곳**: [`graph.py`](../minigit/graph.py) `shortest_path`, `bfs_distances`

**직접 확인**: [개념: BFS 160~166단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-160) · [애니메이션 78~85단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-78) (도착점에서 거리 0, 1, 2, 3 → 출발점에서 걷기) · [86~88단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-86) (사전순) · [89~94단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-89) (No path) · 따라 치기 [4단계](../README.md#4단계-path)

![BFS 최단 경로](images/bfs_path.svg)

- **BFS를 고른 이유**: 모든 연결의 비용이 한 칸으로 같습니다. BFS는 거리 1인 커밋을 전부 본 다음에야 거리 2로 넘어가므로, **처음 적힌 거리가 가장 짧은 거리**입니다. (비용이 서로 다르면 다익스트라가 필요)
- **무방향인 이유**: 서로 다른 가지의 두 커밋(`da4b923`, `1b64538`)은 서로의 조상이 아닙니다. 부모 방향만 허용하면 둘 사이는 항상 `No path`입니다. 양쪽으로 다닐 수 있게 하면 **공통 조상까지 올라갔다 내려오는 길**이 생겨서 두 커밋이 이력상 몇 칸 떨어져 있는지 알 수 있습니다.
- **사전순 최소 경로**: 도착점에서 BFS로 "남은 거리"를 구한 뒤, 출발점부터 **남은 거리가 1 줄어드는 이웃 중 hash가 가장 작은 것**을 고릅니다. hash 길이가 모두 7이라 한 칸씩 작은 것을 고르면 문자열 전체도 가장 작습니다.

**말하기**
> "한 칸의 비용이 모두 같아서 BFS를 썼습니다. BFS는 가까운 커밋부터 보기 때문에 처음 닿은 거리가 최단 거리입니다. 무방향으로 본 이유는 다른 브랜치의 커밋끼리는 서로 조상이 아니라서 부모 방향만으로는 만날 수 없기 때문입니다. 도착점에서 거리를 먼저 재고, 출발점에서 거리가 줄어드는 가장 작은 hash를 따라가서 사전순 규칙도 함께 만족합니다."

<a id="e3-4"></a>
### Q. 정렬 알고리즘의 평균/최악 시간복잡도와 안정 정렬 여부는?

**보여줄 곳**: [`sorting.py`](../minigit/sorting.py) `merge_sort`, `_merge`

**직접 확인**: [개념: 병합 정렬 167~171단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-167) · [애니메이션 129~136단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-129) (134단계: Zoe와 Zoe가 만났을 때 왼쪽 먼저) · 따라 치기 [6단계](../README.md#6단계-search와-정렬) · 테스트 `test_stable_same_key_keeps_original_order`

![병합 정렬](images/merge_sort.svg)

| | 병합 정렬 (이 프로젝트) | 참고: 퀵 정렬 | 참고: 삽입 정렬 |
|---|---|---|---|
| 평균 | O(n log n) | O(n log n) | O(n²) |
| 최악 | **O(n log n)** | O(n²) | O(n²) |
| 안정 정렬 | **예** | 아니오 | 예 |
| 추가 메모리 | O(n) | O(log n) | O(1) |

- **왜 항상 n log n**: 반씩 나누면 층이 log n개, 층마다 n개를 한 번씩 비교하며 합칩니다. 입력이 어떤 모양이어도 같습니다. 측정에서도 1만 → 10만 개에서 18.0 ms → 242 ms로 약 13배(10배보다 조금 더)입니다.
- **왜 안정**: `_merge`는 오른쪽이 **더 작을 때만** 오른쪽을 먼저 넣습니다. 값이 같으면 왼쪽(원래 앞에 있던 것)이 먼저 나갑니다.
- **병합 정렬을 고른 이유**: 작성자가 같은 커밋이 많아서 만든 순서가 유지돼야 결과를 예측할 수 있고, 최악에도 느려지지 않습니다.

**말하기**
> "병합 정렬을 직접 구현했습니다. 평균과 최악 모두 n log n이고 안정 정렬입니다. 합칠 때 값이 같으면 왼쪽을 먼저 넣기 때문에, 작성자순으로 정렬해도 같은 작성자의 커밋은 만든 순서 그대로 나옵니다. 비교 기준은 key 함수로 넘겨서 날짜와 작성자 정렬이 같은 함수를 씁니다."

<a id="e3-5"></a>
### Q. 역색인이 순회 검색보다 빠른 이유를 자료구조/시간복잡도 관점에서?

**보여줄 곳**: [`index.py`](../minigit/index.py) `InvertedIndex`, [`repository.py`](../minigit/repository.py) `search_keyword`

**직접 확인**: [애니메이션 108~122단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-108) (색인에서 한 줄만 켜짐) · [메모리 속 모습](https://codewhite7777.github.io/codyssey_B5-2/docs/memory.html)에서 `search login` 실행 (예시 상태의 23칸 중 색인 1줄 + 결과 커밋 2줄, 3칸만 읽음) · 따라 치기 [6단계](../README.md#6단계-search와-정렬)

![역색인](images/inverted_index.svg)

| | 순회 검색 | 역색인 |
|---|---|---|
| 자료구조 | 커밋 목록 | `dict` 단어 → hash 목록 |
| 검색 1번 | 모든 메시지를 나눠서 비교 **O(N × L)** | 해시 테이블 조회 **O(1)** + 결과 꺼내기 **O(K)** |
| 미리 하는 일 | 없음 | 커밋할 때 단어 수만큼 추가 |
| 측정 (커밋 10만 개, 결과 1개) | 26.9 ms | 0.36 µs (**약 7만 배**) |

N = 커밋 수, L = 메시지 길이, K = 결과 개수. 측정은 `bench/scale_bench.py`가 두 방식을 같은 저장소에서 잰 값입니다.

**말하기**
> "순회 검색은 커밋 메시지를 전부 읽어서 커밋 수에 비례합니다. 역색인은 커밋할 때 단어마다 hash 목록을 딕셔너리에 적어 두기 때문에, 검색은 키 하나로 한 번에 꺼냅니다. 커밋은 한 번 하고 검색은 여러 번 하니까 일을 커밋 쪽으로 옮긴 것입니다. 10만 개로 재 보면 0.36 마이크로초와 26.9 밀리초로 약 7만 배 차이가 납니다."

---

## 항목 4. 확장 질문

<a id="e4-1"></a>
### Q1. 커밋 수가 10배 늘어났을 때 병목이 될 지점과 개선 방향(자료구조/알고리즘)은?

**보여줄 곳**: [`bench/scale_bench.py`](../bench/scale_bench.py) (측정), [`graph.py`](../minigit/graph.py) `bfs_distances(stop_at=...)`와 [`repository.py`](../minigit/repository.py) `branch_labels` (고친 코드)

**직접 확인**: `python3 bench/scale_bench.py` (약 25초, 아래 표 5개가 그대로 출력됨) · [애니메이션 142~145단계](https://codewhite7777.github.io/codyssey_B5-2/docs/animation.html#step-142) · 테스트 `test_early_stop_gives_same_distances_on_the_path`

예측만 하지 않고 **① 재고 → ② 느린 곳을 찾아 고치고 → ③ 남은 것은 방향을 정하고 → ④ 한 대를 넘어설 때의 분산까지** 정리했습니다.

#### ① 측정: 커밋 1천 · 1만 · 10만 개

측정용 저장소: main에 50개 커밋할 때마다 feature 브랜치를 만들어 5개를 커밋(브랜치가 커밋 55개마다 1개 → 10만 개일 때 1,819개), 작성자 5명, 메시지는 `Fix login bug #123` 모양(흔한 단어 `fix`는 커밋의 40%, `#123`은 딱 한 번).

![커밋 100,000개일 때 연산별 시간](images/scale_measured.svg)

| 연산 | 1,000개 | 10,000개 | 100,000개 | 10배 늘면 | 시간복잡도 |
|---|---:|---:|---:|---|---|
| COMMIT 1번 (hash + 저장 + 색인) | 4.7 µs | 4.0 µs | 4.5 µs | 그대로 | O(단어 수) |
| hash로 커밋 찾기 1번 | 0.05 µs | 0.06 µs | 0.06 µs | 그대로 | O(1) |
| LOG 순서 계산 (위상 정렬) | 0.31 ms | 3.2 ms | 71.0 ms | 약 22배 | O(V + E) |
| LOG 화면 글자 만들기 | 1.2 ms | 12.5 ms | 139 ms | 약 11배 | O(V + B) |
| LOG --sort-by=author (병합 정렬) | 1.5 ms | 18.0 ms | 242 ms | 약 13배 | O(n log n) |
| LOG --sort-by=date (병합 정렬) | 0.81 ms | 9.4 ms | 126 ms | 약 13배 | O(n log n) |
| PATH 가장 먼 두 커밋 | 0.46 ms | 6.2 ms | 76.5 ms | 약 12배 | O(V + E) |
| PATH 가까운 두 커밋 (2칸) | 1.5 µs | 1.4 µs | 1.4 µs | 그대로 | O(가까운 주변) |
| ANCESTORS 맨 끝 커밋 | 0.12 ms | 1.9 ms | 29.9 ms | 약 16배 | O(조상 수) |
| SEARCH 드문 단어 (결과 1개) | 0.35 µs | 0.35 µs | 0.36 µs | 그대로 | O(1) |
| SEARCH 흔한 단어 `fix` | 8.5 µs | 0.10 ms | 2.3 ms | 약 24배 | O(K), K = 결과 수 |
| SEARCH 두 단어 `fix login` | 7.9 µs | 0.09 ms | 1.5 ms | 약 17배 | O(목록 길이의 합) |
| SEARCH --author=alice | 4.3 µs | 0.05 ms | 1.3 ms | 약 27배 | O(K) |

V = 커밋 수, E = 부모 연결 수, B = 브랜치 수. 측정 환경은 Python 3.13, 한 프로세스입니다. 숫자는 기계마다 다르지만 **늘어나는 모양**은 같습니다. 10배보다 더 늘어난 칸(22배, 24배 등)은 데이터가 커지면서 메모리 접근이 느려지는 영향이 더해진 것입니다.

| 저장소의 모양 | 1,000개 | 10,000개 | 100,000개 |
|---|---:|---:|---:|
| 브랜치 수 | 19 | 182 | 1,819 |
| 7자리 hash가 겹쳐 다시 만든 횟수 | 0 | 0 | 17 |
| 색인에 든 단어 수 | 1,035 | 10,035 | 100,035 |
| 색인에 적힌 커밋 hash 총 개수 | 4,000 | 40,000 | 400,000 |
| 가장 긴 목록 | `fix` 396개 | `fix` 4,018개 | `fix` 39,749개 (커밋의 40%) |
| 메모리 (저장소 전체) | 0.6 MB | 6.2 MB | 66.9 MB |

**읽는 법**

| 묶음 | 어떤 연산 | 왜 |
|---|---|---|
| 그대로 | COMMIT, hash 조회, 드문 단어 검색, 가까운 PATH | 딕셔너리에서 한 번에 꺼내는 일 |
| 커밋 수만큼 늘어남 | LOG, 먼 PATH, ANCESTORS, 흔한 단어 SEARCH | 그래프나 목록 **전체**를 한 번 도는 일 |
| 가장 무거움 | LOG --sort-by | 부를 때마다 전체를 **다시** 정렬 |

**병목 순서 (10만 개 기준)**: ① `LOG --sort-by=author` 242 ms → ② `LOG` 210 ms (순서 71 + 글자 139) → ③ 먼 `PATH` 76.5 ms → ④ `ANCESTORS` 29.9 ms → ⑤ 흔한 단어 `SEARCH` 2.3 ms. 10배 더 늘어 100만 개가 되면 ①, ②는 2~3초가 됩니다.

#### ② 재 보고 고친 곳 (코드에 반영)

처음 쟀을 때는 위 표에 없던 큰 병목이 둘 있었습니다. 둘 다 "필요 없는 것까지 훑는" 문제라 코드를 고쳤고, 벤치는 고치기 전 방식을 비교용으로 남겨 **결과가 같은지 확인**하면서 시간을 잽니다.

![개선 전 / 후](images/scale_fixes.svg)

| 고친 곳 | 크기 | 전 | 후 | 빨라진 정도 |
|---|---|---:|---:|---:|
| PATH 가까운 두 커밋 | 1,000개 | 0.23 ms | 1.5 µs | 149배 |
| | 10,000개 | 3.2 ms | 1.4 µs | 2,337배 |
| | 100,000개 | 61.1 ms | 1.4 µs | 43,386배 |
| LOG 화면 글자 만들기 | 1,000개 (브랜치 19) | 1.8 ms | 1.2 ms | 1.5배 |
| | 10,000개 (브랜치 182) | 58.9 ms | 12.5 ms | 5배 |
| | 100,000개 (브랜치 1,819) | 5,379 ms | 139 ms | 39배 |

**PATH: 출발점을 만나면 멈춘다** — 예전에는 바로 옆 커밋 사이의 경로를 물어도 도착점에서 **그래프 전체**의 거리를 구했습니다(O(V + E)). BFS는 가까운 커밋부터 거리를 정하므로, 출발점의 거리가 정해진 순간 그보다 가까운 커밋은 이미 다 적혀 있고 더 먼 커밋은 경로에 쓰이지 않습니다. 그래서 거기서 멈춥니다.

```python
# minigit/graph.py  bfs_distances()
dist[nxt] = dist[node] + 1
if nxt == stop_at:        # 출발점의 거리가 정해졌다
    return dist           # 이보다 먼 노드는 경로에 쓰이지 않는다
queue.append(nxt)
```

**LOG: 브랜치 이름표를 한 번만 표로 만든다** — LOG는 커밋 옆에 `[HEAD -> main]` 같은 이름표를 붙입니다. 예전에는 커밋마다 모든 브랜치를 훑어서 O(V × B), 10만 × 1,819 ≈ 1억 8천만 번 비교였습니다. 지금은 `{hash: [브랜치 이름]}` 딕셔너리를 한 번 만들고(O(B)) 커밋마다 꺼내 씁니다(O(1)). 역색인과 같은 생각("훑지 말고, 한 번 모아 두고 꺼내기")입니다.

```python
# minigit/repository.py
def branch_labels(self):
    labels = {}
    for name, tip in self.branches.items():           # 브랜치를 한 번만 돈다
        if tip is not None:
            labels.setdefault(tip, []).append(f"HEAD -> {name}" if name == self.head else name)
    return labels
```

#### ③ 남은 병목의 개선 방향 (자료구조 / 알고리즘)

과제 범위를 넘는 구현은 하지 않고, 어느 방향이 효과가 있는지 **측정으로 근거만** 남겼습니다.

| 병목 | 지금 | 개선 방향 | 근거 |
|---|---|---|---|
| `LOG --sort-by` | 부를 때마다 전체 병합 정렬 O(n log n), 242 ms | **정렬된 목록을 유지**: COMMIT 때 새 커밋 1개만 이분 탐색(O(log n))으로 자리를 찾아 끼워 넣기. date 기준은 만든 순서가 곧 시간 순서라 끝에 붙이기만 하면 됨 | 벤치 표 5: 전체 정렬 242 ms ↔ 끼워 넣기 4.7 µs |
| `LOG` | 순서 계산 71 ms + 글자 139 ms, 출력 30만 줄 | **최근 N개만** 보여 주기(페이지). 순서는 매번 계산하지 않고 만든 순서 목록을 유지(부모가 항상 먼저 만들어지므로 만든 순서 = 부모 먼저인 순서) | 시간이 출력 줄 수에 비례 |
| 먼 `PATH` | 한쪽(도착점)에서 전체를 넓혀 감, 76.5 ms | **양방향 BFS**: 출발점과 도착점에서 동시에 넓혀 가다 만나면 멈춤. 자주 묻는 쌍은 결과 기억 | 가까운 쌍은 ②에서 이미 해결 |
| `ANCESTORS` | 조상 수만큼, 29.9 ms | 결과 기억(커밋은 바뀌지 않으므로 한 번 구한 조상은 계속 유효), 필요한 깊이까지만 | 출력할 조상 수 자체는 줄일 수 없음 |
| 흔한 단어 `SEARCH` | 목록 39,749개를 통째로 꺼냄 | 여러 단어 검색은 **가장 짧은 목록부터** 교집합, 결과는 앞 N개만. 너무 흔한 단어는 색인에서 제외 | `fix`가 커밋의 40% |
| hash 7자리 | 10만 개에서 17번 겹침 | 커밋이 늘면 **자릿수 늘리기**. 겹치는 횟수는 커밋 수의 제곱에 비례해서, 100만 개로 세어 보면 1,894번 | 지금도 다시 만들기로 중복은 0 |

| 정렬 결과를 유지한다면 (벤치 표 5) | 1,000개 | 10,000개 | 100,000개 |
|---|---:|---:|---:|
| 지금: LOG --sort-by 때마다 전체 정렬 | 1.5 ms | 18.0 ms | 242 ms |
| 대안: 정렬된 결과에 새 커밋 1개만 끼워 넣기 | 0.97 µs | 2.2 µs | 4.7 µs |

#### ④ 한 대를 넘어설 때: 색인 분산 전략

**언제 필요한가**: 시간보다 **메모리**가 먼저 한계에 닿습니다. 10만 개에 66.9 MB(커밋 1개당 약 670바이트)이므로 1,000만 개면 약 6.7 GB를 한 프로세스가 들고 있어야 합니다. 그리고 요청(트래픽)이 늘면 한 프로세스가 검색을 모두 받아야 합니다.

**어떻게 나눌까**: 색인을 4조각으로 나누는 두 가지 기준을 같은 데이터로 비교했습니다.

![색인 분산](images/index_shards.svg)

| 비교 (커밋 100,000개, 벤치 표 4) | A. 단어 기준 `hash(단어) % 4` | B. 커밋을 만든 순서로 4구간 |
|---|---|---|
| 조각별 저장량 | 25% / 23% / 25% / 27% | 25% / 25% / 25% / 25% |
| 가장 무거운 조각 / 평균 | 1.10배 | 1.00배 |
| 흔한 단어 `fix` 목록이 한 조각에 몰리는 길이 | 39,749개 (나뉘지 않음) | 10,007개 |
| COMMIT 1번이 건드리는 조각 | 평균 2.8개 | 1개 (최신 조각) |
| 한 단어 검색이 물어보는 조각 | 1개 | 4개 (동시에) |
| 결과를 "만든 순서"로 돌려주려면 | 조각 안에서는 유지되지만, 여러 단어 교집합은 조각 사이에 목록을 보내야 함 | 조각 순서대로 이어 붙이면 그대로 유지 |

**고른 방향: B (커밋 순서로 나누기)**

- 커밋은 **추가만** 됩니다. 그래서 옛 조각은 다시 바뀌지 않고, 새 커밋은 최신 조각 하나만 건드립니다.
- 바뀌지 않는 조각은 **복사본을 여러 개** 둬도 내용이 어긋나지 않습니다. 요청이 늘면 읽기를 복사본들이 나눠 받습니다.
- 검색은 조각마다 동시에 묻고 조각 순서대로 이어 붙이면, 지금과 같은 "만든 순서" 결과가 나옵니다.
- 대가: 한 단어 검색도 모든 조각에 물어야 합니다. A는 한 조각만 물으면 되지만, 흔한 단어의 목록이 한 조각에서 끝없이 길어지고 COMMIT이 여러 조각을 건드립니다.

커밋 그래프(`commits`, `children`)는 PATH와 ANCESTORS가 조각 경계를 넘나들어야 해서 나누기 어렵습니다. 그래서 그래프는 한곳에 두고 **색인부터** 나누는 순서가 맞습니다.

**말하기**
> "예측만 하지 않고 커밋 1천, 1만, 10만 개로 직접 쟀습니다. 커밋 저장, hash 조회, 드문 단어 검색은 딕셔너리 한 번이라 10만 개에서도 그대로입니다. 병목은 전체를 도는 쪽으로, 10만 개 기준 `LOG --sort-by`가 242밀리초로 가장 무겁고 LOG, 먼 PATH 순서입니다. 재는 과정에서 예상 못 한 병목 두 개를 찾아 고쳤습니다. PATH는 출발점을 만나면 멈추게 해서 가까운 커밋 사이가 61밀리초에서 1.4마이크로초가 됐고, LOG는 커밋마다 브랜치를 전부 훑던 것을 표로 한 번 모아서 5.4초에서 0.14초가 됐습니다. 남은 정렬 병목은 정렬된 목록을 유지하고 새 커밋만 끼워 넣는 방향이고, 측정상 242밀리초가 4.7마이크로초가 됩니다. 메모리가 한 대를 넘으면 색인을 커밋 순서 구간으로 나눕니다. 저장량이 25퍼센트씩 고르게 나뉘고 새 커밋이 최신 조각만 건드리기 때문입니다."

<a id="e4-2"></a>
### Q2. PATH의 간선 정의를 "부모 방향만 허용"으로 바꾸면 결과가 어떻게 달라지고, 구현은 무엇을 바꿔야 하나?

**보여줄 곳**: [`graph.py`](../minigit/graph.py) `shortest_path`, [`repository.py`](../minigit/repository.py) `path`

![부모 방향만 PATH](images/path_directed.svg)

**결과**: `a → b` 경로는 **b가 a의 조상일 때만** 생깁니다.

| 명령 | 지금 (무방향) | 부모 방향만 |
|---|---|---|
| `PATH 1b64538 356a192` (자식 → 조상) | `1b64538 -> 77de68d -> 356a192` | 그대로 |
| `PATH da4b923 1b64538` (다른 가지) | `da4b923 -> 356a192 -> 77de68d -> 1b64538` | `No path` |
| `PATH 356a192 1b64538` (조상 → 자식) | `356a192 -> 77de68d -> 1b64538` | `No path` |

**구현**: BFS 코드는 그대로 두고 넘기는 이웃 함수를 바꿉니다. 주의할 점이 하나 있습니다. `shortest_path`는 ① **도착점에서** 거리를 재고 ② **출발점에서** 걷습니다. 무방향일 때는 두 방향의 이웃이 같아 함수 하나로 충분했지만, 방향이 생기면 ①은 화살표를 **거꾸로** 따라가야 합니다. 그래서 이웃 함수 인자를 둘로 나눕니다.

```python
def shortest_path(start, goal, forward, backward):
    dist = bfs_distances(goal, backward, stop_at=start)   # ① 도착점에서 거꾸로
    ...
    for nxt in forward(node):                             # ② 출발점에서 앞으로
        ...

# repository.py
shortest_path(start, goal, self._parents_of, self._children_of)                     # 부모 방향만
shortest_path(start, goal, self._undirected_neighbors, self._undirected_neighbors)  # 지금 (무방향)
```

`_parents_of` 하나만 넘기면 도착점의 **조상** 쪽으로 거리를 재게 되어 `PATH 1b64538 356a192`까지 `No path`가 됩니다 (직접 해 보고 확인한 버그).

**말하기**
> "부모 방향만 허용하면 도착 커밋이 출발 커밋의 조상일 때만 경로가 나옵니다. 다른 가지끼리는 No path가 됩니다. 구현은 BFS를 그대로 두고 이웃 함수만 바꾸면 되는데, 저희 PATH는 도착점에서 거리를 재기 때문에 그쪽에는 반대 방향인 자식 함수를, 걷는 쪽에는 부모 함수를 넘겨야 합니다."

<a id="e4-3"></a>
### Q3. LOG --sort-by=author 요구사항이 "부모-자식 선후도 유지"로 강화된다면, 어떤 전략으로 해결하나?

**보여줄 곳**: [`graph.py`](../minigit/graph.py) `topological_order` (바꿀 곳은 큐 한 군데)

![작성자순 + 위상 정렬](images/author_topo.svg)

- 일반 정렬은 커밋을 **두 개씩만** 비교하기 때문에 "부모가 먼저"라는 그래프 조건을 지킬 수 없습니다. 따라 치기 [6단계](../README.md#6단계-search와-정렬)에서도 Alice의 `da4b923`이 부모 `356a192`(Zoe)보다 먼저 나옵니다.
- **전략: 위상 정렬 + 우선순위.** Kahn 알고리즘은 그대로 두고, "지금 나갈 수 있는(진입 차수 0) 커밋 중 무엇을 먼저 꺼낼지"만 **작성자 이름이 가장 앞인 것**으로 정합니다.
  - 부모 먼저 → 위상 정렬이 보장
  - 그 안에서 가능한 한 작성자순 → 꺼내는 순서가 보장
- **구현**: `topological_order`의 큐(`deque`)를 `(작성자, 만든 순서, hash)`를 키로 하는 **최소 힙**(B5-1에서 직접 만든 것과 같은 구조)으로 바꿉니다. 만든 순서를 키에 넣으면 같은 작성자끼리는 만든 순서도 유지됩니다. 시간은 O((V + E) log V).

**말하기**
> "정렬만으로는 부모 순서를 지킬 수 없어서 위상 정렬을 바탕으로 둡니다. 큐에서 꺼낼 때 먼저 들어온 순서가 아니라 작성자 이름이 가장 앞인 커밋을 꺼내도록, 큐를 작성자 기준 최소 힙으로 바꿉니다. 부모가 먼저라는 조건은 위상 정렬이 지키고, 그 안에서 작성자순은 힙이 맞춥니다."

<a id="e4-4"></a>
### Q4. 해시 생성 방식을 카운터 기반 ↔ 난수 기반으로 바꿀 때 테스트/재현성/디버깅에 미치는 영향은?

**보여줄 곳**: [`repository.py`](../minigit/repository.py) `_new_hash`, [`tests/test_mini_git.py`](../tests/test_mini_git.py) 맨 위의 `C1, C2, C3, C4`

![hash 전략](images/hash_strategy.svg)

| | 카운터 기반 (지금) | 난수 기반 |
|---|---|---|
| **테스트** | 기대값에 hash를 그대로 적음 (`[main 356a192]`). `practice/*.expected`와 글자 단위로 비교 가능 | 실행마다 달라져서 hash를 뺀 나머지만 비교하거나, 출력에서 hash를 읽어 다음 명령에 넣어야 함 |
| **재현성** | 같은 명령 순서 = 같은 hash. 문서, 애니메이션, 실제 실행이 모두 같은 값 | 시드를 고정하고 기록해야만 재현 |
| **디버깅** | 버그 보고에 적힌 hash를 그대로 다시 만들 수 있음. 몇 번째 커밋인지 추적 가능 | 같은 상태를 다시 만들기 어려움 |
| **중복** | 카운터는 겹치지 않고, 7자리로 자른 뒤 겹치는 것만 다시 만듦 (10만 개에서 17번) | 처음부터 확률적으로 겹침. 같은 "있으면 다시" 확인이 반드시 필요 |
| **여러 저장소를 합칠 때** | 둘 다 1번부터 세므로 hash가 겹침 | 겹칠 확률이 낮음 (실제 Git은 내용으로 hash를 만들어 해결) |

바꾸려면 `_new_hash`의 `str(self._counter)` 자리를 난수로 바꾸면 되고, "이미 있으면 다시" 확인은 그대로 둡니다.

**말하기**
> "카운터 기반은 같은 순서로 명령하면 항상 같은 hash가 나와서 테스트 기대값에 hash를 그대로 적을 수 있고, 버그를 그대로 재현할 수 있습니다. 난수로 바꾸면 실행마다 달라져서 시드를 고정하거나 hash를 뺀 나머지로 비교해야 합니다. 이 과제는 한 세션, 한 저장소이고 피어 평가에서 같은 화면을 재현하는 게 중요해서 카운터를 골랐습니다. 어느 쪽이든 이미 있는 값이면 다시 만드는 확인은 필요합니다."

---

## 그 밖의 예상 꼬리질문

| 질문 | 답 |
|---|---|
| `children`을 왜 따로 두나요? 부모만 있으면 되지 않나요? | 부모 목록만으로는 "내 자식이 누구인지" 알려면 모든 커밋을 훑어야 합니다. LOG는 자식의 진입 차수를 줄여야 하고 PATH는 자식 방향으로도 가야 해서, COMMIT 때 부모 쪽 표에도 적어 둡니다. |
| HEAD를 왜 hash가 아니라 브랜치 이름으로 뒀나요? | hash로 두면 COMMIT 때 HEAD와 브랜치를 둘 다 고쳐야 합니다. 이름으로 두면 `branches[head]` 한 곳만 고치면 되고, 실제 Git도 이렇게 합니다. |
| 왜 DFS가 아니라 BFS인가요? | PATH는 최단 거리가 필요한데, 가까운 순서로 방문하는 것은 BFS입니다. ANCESTORS는 둘 다 되지만 BFS 함수를 그대로 다시 쓰려고 같은 것을 썼습니다. |
| merge가 없는데 사전순 규칙은 어떻게 확인했나요? | CLI로는 같은 길이의 길이 둘 생기지 않습니다. 그래서 탐색 함수에 부모가 둘인 그래프를 직접 넣는 테스트(`test_shortest_path_picks_smallest_when_tied`)로 확인합니다. 탐색 함수가 저장소를 모르게 만든 덕분입니다. |
| `parents`가 왜 목록인가요? 항상 1개 아닌가요? | 과제가 "0개 이상의 부모"를 요구합니다. 첫 커밋은 0개이고, merge를 만든다면 2개가 됩니다. 탐색 코드는 이미 부모가 여럿인 경우를 처리합니다(다이아몬드 그래프 테스트). |
| INIT을 두 번 하면요? | 기록은 그대로 두고 사용자만 바꿉니다. 작성자가 여러 명인 상황을 만들 방법이 과제 명령에 따로 없어서 이렇게 정했습니다. |
| 시각이 같은 커밋 둘은 date 정렬에서 어떻게 되나요? | 병합 정렬이 안정 정렬이고 입력을 만든 순서로 넘기므로, 먼저 만든 커밋이 먼저 나옵니다. |
| 검색 결과 순서는 무엇 기준인가요? | 커밋을 만든 순서입니다. 색인 목록에 커밋할 때마다 끝에 붙이기 때문입니다. |
| 테스트에서 `sorted()`를 안 썼는지는 어떻게 아나요? | `test_no_sort_api_and_no_graph_library`가 `main.py`와 `minigit/`의 코드를 읽어서(AST) `sorted()` 호출, `.sort()` 호출, 그래프·정렬 관련 모듈 import가 없는지 확인합니다. 테스트와 벤치에서도 쓰지 않았습니다. |
