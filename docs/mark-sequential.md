# 마가복음 순차 수록 (1장 → 16장)

마가복음은 **한 번에 한 장씩, 장 번호 순서대로** 같은 브랜치(`feat/mark-sequential`)와 같은 DRAFT PR에 이어 붙입니다.
현재 수록 상태는 `data/books/mrk.json`의 `book.chapters` 값(지금은 **1장**, 45절)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음과 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 마가복음 전체: Delitzsch **678절** · 개역한글(1961) **674절**.
- 개역한글(1961)에 없고 Delitzsch에만 있는 4개 절: **마가복음 9:44, 9:46, 11:26, 15:28**.
  해당 장(9·11·15장)을 넣는 순간부터 그 자리에 `ko: null`, `ko_omitted: true`, `ko_note`가 자동으로 들어갑니다.
- 1장(1:1~1:45)에는 개역한글 미수록 절이 없습니다 — 45절 모두 한·히 짝이 있습니다.

## 파일

```text
data/books/mrk.json            # 마가복음 데이터 (chapters 1..N, book.chapters = N)
data/index.json                # 책 목록 — MRK 항목만 갱신되고 MAT 항목·mat.json은 건드리지 않음
scripts/build_mark_data.py     # 원천 → mrk.json 재생성(+ index.json MRK 항목 갱신)
scripts/verify_mark_data.py    # 무결성 감사 (수록된 1..N장 전체)
docs/mark-sequential.md        # 이 문서
```

## 다음 장(2장, 3장 …) 추가 절차

아래 `--upto N`만 바꿔 실행합니다. **N장을 넣으면 1..N장을 항상 같은 원천에서 다시 만들어** 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다(다르면 중단). `--upto`를 기존보다 작게 줄 수는 없습니다.

```bash
# 예: 2장 추가 (기존 파일이 1장이면 --upto 2)
python3 scripts/build_mark_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 2

# 무결성 감사 (수록된 1..2장 전체)
python3 scripts/verify_mark_data.py \
  --data data/books/mrk.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- 빌드 성공 시 마지막 줄이 `NEXT: add chapter N+1 with --upto N+1`로 다음 할 일을 알려 줍니다. 16장을 넣으면 `DONE`이 나옵니다.
- 검증은 `RESULT: PASS — 43/43 checks passed`와 `CHAPTERS: N/16 — next: N+1`을 확인합니다.
- `data/books/mat.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 `data/books/mat.json`이 나타나면 잘못된 것입니다.
- 웹뷰는 `data/index.json`의 `chapters`(수록 장 수)를 그대로 장 선택 그리드에 쓰므로, 2장을 넣으면 **새로 고침만으로 2장이 바로 보입니다.** 따로 UI를 고칠 필요가 없습니다.
- 같은 브랜치에 커밋·푸시하면 열려 있는 DRAFT PR이 자동으로 갱신됩니다. `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

### 커밋 예시

```bash
git add data/books/mrk.json data/index.json
git commit -m "feat(mark): 마가복음 2장 한·히 대조 데이터 추가 (2/16장)"
git push origin feat/mark-sequential
```

## 수록 현황 확인

```bash
python3 - <<'EOF'
import json
d = json.load(open('data/books/mrk.json', encoding='utf-8'))
print(d['book']['chapters'], '/ 16장 |', d['counts'])
EOF
```

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 45 | 45 | — |
| 2 | 28 | 28 | — |
| 3 | 35 | 35 | — |
| 4 | 41 | 41 | — |
| 5 | 43 | 43 | — |
| 6 | 56 | 56 | — |
| 7 | 37 | 37 | — |
| 8 | 38 | 38 | — |
| 9 | 48 | 50 | 9:44, 9:46 개역한글 미수록 |
| 10 | 52 | 52 | — |
| 11 | 32 | 33 | 11:26 개역한글 미수록 |
| 12 | 44 | 44 | — |
| 13 | 37 | 37 | — |
| 14 | 72 | 72 | — |
| 15 | 46 | 47 | 15:28 개역한글 미수록 |
| 16 | 20 | 20 | — |
| **합계** | **674** | **678** | 678 절 자리 |

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
