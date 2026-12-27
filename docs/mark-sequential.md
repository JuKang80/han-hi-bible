# 마가복음 수록·재생성 절차 (1~16장)

마가복음 **전 16장**을 `data/books/mrk.json`에 수록했습니다. 마태복음과 같은 원천·같은 절 정렬 규칙을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/mrk.json`의 `book.chapters` 값(**16장**, 678절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음과 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 마가복음 전체: Delitzsch **678절** · 개역한글(1961) **674절** (678 절 자리).
- 개역한글(1961)에 없고 Delitzsch에만 있는 4개 절: **마가복음 9:44, 9:46, 11:26, 15:28**.
  원천 `krv1961.sqlite`에는 이 4절의 행이 없고(절 번호만 건너뜀), 데이터에는 `ko: null`,
  `ko_omitted: true`, `ko_note: "개역한글(1961)에 수록되지 않은 절입니다."`로 들어가 화면에는 히브리어만 표시됩니다.
- **마가복음 16:9~20**은 개역한글(1961)에도 Delitzsch에도 **본문이 있습니다**(누락 절 아님).
  개역한글(1961)은 이 12절을 대괄호로 묶어 표시하므로(`16:9`가 `[`로 시작하고 `16:20`이 `]`로 끝남),
  동일성유지권에 따라 **대괄호까지 원문 그대로** 실었습니다. Delitzsch 본문에는 대괄호가 없습니다.
- 그 밖에 개역한글(1961)이 괄호로 묶은 구절(7:3~4, 13:14, 15:22)도 원문 그대로입니다.

## 파일

```text
data/books/mrk.json            # 마가복음 데이터 (chapters 1..16, book.chapters = 16)
data/index.json                # 책 목록 — MRK 항목만 갱신되고 MAT 항목·mat.json은 건드리지 않음
scripts/build_mark_data.py     # 원천 → mrk.json 재생성 (+ index.json MRK 항목 갱신)
scripts/verify_mark_data.py    # 무결성 감사 (수록된 1..N장 전체)
docs/mark-sequential.md        # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1~16장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_mark_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 16

# 무결성 감사 (1~16장 전체)
python3 scripts/verify_mark_data.py \
  --data data/books/mrk.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 검증은 `RESULT: PASS — 43/43 checks passed`와 `CHAPTERS: 16/16 — complete`를 확인합니다.
- `data/books/mat.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 `data/books/mat.json`이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(16)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 45 | 45 | — |
| 2 | 28 | 28 | — |
| 3 | 35 | 35 | — |
| 4 | 41 | 41 | — |
| 5 | 43 | 43 | — |
| 6 | 56 | 56 | — |
| 7 | 37 | 37 | 괄호 구절 7:3~4 |
| 8 | 38 | 38 | — |
| 9 | 48 | 50 | 9:44, 9:46 개역한글 미수록 |
| 10 | 52 | 52 | — |
| 11 | 32 | 33 | 11:26 개역한글 미수록 |
| 12 | 44 | 44 | — |
| 13 | 37 | 37 | 괄호 구절 13:14 |
| 14 | 72 | 72 | — |
| 15 | 46 | 47 | 15:28 개역한글 미수록 · 괄호 구절 15:22 |
| 16 | 20 | 20 | 16:9~20 개역한글 대괄호 `[ ]` (본문은 양쪽 모두 수록) |
| **합계** | **674** | **678** | 678 절 자리 |

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
