# 오바댜 전 1장 수록·재생성 절차 (전 1장 완결)

구약 서른한 번째 권 **오바댜(Obadiah)** 전 1장 **오바댜 1:1~1:21**(21절 자리)을 `data/books/oba.json`에 실어 **한 번에 전 1장을 완결**했습니다.
`book.chapters = 1`, `book.total_chapters = 1`, `book.is_partial = false`입니다.
15장 이하 책은 한 권 통째로 싣는 고속 기준(2026-12-30 23:36 승인)에 따라 나누지 않고 전 1장을 한 묶음으로 반영했습니다.
원천에서 다시 만들거나 검증할 때 쓰는 절차를 정리합니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 신약 27권·창세기~아모스와 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어(구약) | **Westminster Leningrad Codex (WLC 4.20)** · `openscriptures/morphhb` `wlc/Obad.xml` (commit `2408955`, SHA-256 `1e893e552a7ed7e2e6d4048637ff5da8a2853a9e4432f4095cede80b959d850c`) | Public Domain(WLC 원문) · Open Scriptures Hebrew Bible(CC BY 4.0 표기) · **`원문` 배지** (번역본 아님) |

- 구약 히브리어는 레닌그라드 사본(서기 1008년) 기반 **원어 원문**이라 신약 Delitzsch의 `번역본` 배지와 구분해 **`원문`** 배지를 표시합니다.
- 오바댜 전 1장: 개역한글(1961) **21절** · WLC 원문 **21절** → **21 절 자리** (1:1~1:21). 절 자리 번호는 **개역한글(1961) 장·절 번호**입니다.
  - 개역한글(1961) 장별 절 수(1장): `21` (21)
  - WLC Obad.xml 장별 절 수(1장): `21` (21) — 개역한글과 같은 1장
  - 절 자리(개역한글 번호) 장별(1장): `21` (21)
- **절 번호 차이 0자리** — 오바댜는 WLC와 개역한글이 장·절 번호 **1:1**입니다(`he_ref` 없음, `he_note`의 절 번호 차이 안내 없음). WLC 오바댜 전체에 `KJV:` 상호참조 주석이 **하나도 없습니다**(0개).
  - 21절 자리 전부가 WLC 21절과 한 번씩 대응합니다(합본·나눔 없음).
- **개역한글(1961) 미수록 0절** — 21절 모두 개역한글(1961)과 `krv1961.sqlite`에 있습니다. 삭제·추가·«상동» 처리 없음(건너뛴 절 번호도 없음).
- **히브리어 WLC(4.20) 미수록 0절** — `he_omitted`를 쓰는 절이 없습니다. 표제(제목) 절도 없습니다.
- **아람어 구간 없음** — 오바댜는 전 1장이 히브리어입니다(`book.aramaic_span` 없음).

### WLC 본문 표기 규칙 (오바댜 1장)

- 니쿠드(모음)와 악센트(캔틸레이션), 마카프(`־`, U+05BE)·파세크(`׀`, U+05C0)·소프 파수크(`׃`, U+05C3)를 저본 그대로 보존합니다.
  - **21/21 히브리어 자리가 소프 파수크로 끝납니다** — WLC 4.20 오바댜에서 소프 파수크 없이 끝나는 절은 **0곳**입니다(UXLC 2.6·morphhb 양쪽에서 같습니다).
  - 파세크 **0절**(0개)
  - 마카프 **17절**(44개; 절 자리 장별 `17`, 표시 수 장별 `44`)
- **반전 눈(reversed nun, `׆`, U+05C6)**: 오바댜 WLC 4.20 전체에 없습니다.
- **점 표시(puncta extraordinaria, U+05C4/U+05C5)**: 전체에 없습니다.
- **큰 글자/작은 글자/매달린 글자**: 전체에 없습니다(`x-large`/`x-small`/`x-suspended` `<seg>` 0개 — `<seg>` 종류는 `x-maqqef` 44개·`x-sof-pasuq` 21개뿐).
- **케티브 마카프 `<seg subType="x-ketiv">` 없음** — 오바댜 WLC 4.20에는 `subType="x-ketiv"` `<seg>`가 없습니다(케티브는 `<w type="x-ketiv">` 1개 — 1:11 `שערו`).
- `openscriptures/morphhb` XML의 단어 안 형태 구분 표시(`/`)는 이어 붙여 제거했고, 문단 표시 `x-pe` 0개·`x-samekh` 0개, `type="variant"`가 아닌 편집 주석 6개를 본문에서 뺐습니다. `<note>`는 모두 **7개**(변이 1 + 편집 6 + `KJV:` 0)입니다.
  - 편집 주석 6개 = `n="c"` 2 · `n="Q"` 1 · `n="n"` 1 · `n="U"` 1 · `n="C"` 1 — 1:1에 `Q/c/n` 세트, 1:17에 `U`, 1:18에 `C/c`.
  - `KJV:` 주석 0개 — 절 번호 차이·부분 나눔 없음(절 중간 분할 0).
  - 변이 주석 1개 = 케티브/케레 1절 1쌍 그대로입니다.
  - 변이 주석 안의 `<catchWord>`는 본문이 아니어서 싣지 않았습니다.
- **케티브/케레**: 오바댜에 **1절 1쌍**이 있습니다 — 본문 칸(`he`)에는 읽는 말인 **케레**를 싣고, 절 객체에 `ketiv`·`qere`·`he_note`를 함께 남겨 쓴 말(케티브)을 잃지 않게 했습니다. 케레만 있는 절 0 · 케티브만 있는 절 0.
  - 1:11 케티브 `שערו` · 케레 `שְׁעָרָ֗יו`

### 개역한글(1961) 표기 보존 (오바댜 1장)

- 원문 그대로 실었습니다(동일성유지권 — 현대화·교정 없음).
  - 쉼표 `,`가 **0절 0개**입니다.
- 괄호 `( )`·대괄호 `[ ]`·마침표 `.`·말줄임표(`......`/`…`)·낫표(`「」`)·셀라(`셀라`)는 오바댜 1장에 없습니다.

## 파일

```text
data/books/oba.json            # 오바댜 데이터 (chapter 1, book.chapters = 1, total_chapters = 1, is_partial = false)
data/index.json                # 책 목록 — OBA 항목 추가(chapters 1, verse_slots 21, ko_verses 21, he_verses 21, is_partial false). 항목 57 → 58개, 기존 57개 항목은 그대로
scripts/build_oba_data.py      # 원천 → oba.json 생성 (+ index.json OBA 항목 갱신) — 단일 배치(1장, 완결)
scripts/verify_oba_data.py     # 무결성 감사 (1장 + 기존 57권 index 항목 무변경)
docs/oba-sequential.md         # 이 문서
README.md                      # 오바댜 수록 규칙 1줄 추가
index.html                     # 설명(meta description)·출처·라이선스 정보 모달 문단 추가 (js/css 무변경 — 자산 쿼리 ?v= 그대로)
```

- `data/index.json`의 OBA 항목은 `code: "OBA"`, `slug: "oba"`, `name: "오바댜"`, `name_en: "Obadiah"`, `testament: "OT"`, `chapters: 1`, `total_chapters: 1`, `is_partial: false`, `verse_slots: 21`, `ko_verses: 21`, `he_verses: 21`, `editions: {"ko": "krv1961", "he": "wlc"}`, `he_is_translation: false`, `path: "data/books/oba.json"`이며 **아모스(`amo`) 바로 다음, 마태복음(`mat`) 앞(서른한 번째 OT 항목, index 30)**에 들어갑니다. 58항목(구약 31 + 신약 27) 모두 완결이라 **부분 수록 배지 0개**입니다.
- `data/books/mat.json`~`rev.json` 27개 파일과 `data/books/gen.json`~`amo.json` 30개 파일은 읽지도 쓰지도 않으며, 기존 57권 JSON의 SHA-256은 바이트 단위로 그대로입니다.
- 새 책 추가라서 `data/index.json` 항목 수가 57 → 58로 늘었습니다. 항목 수를 하드코딩한 기존 구약 `verify_*_data.py` 27개(`1ch`·`1ki`·`1sa`·`2ch`·`2ki`·`2sa`·`amo`·`dan`·`deu`·`ecc`·`est`·`ezk`·`ezr`·`hos`·`isa`·`jdg`·`jer`·`job`·`jol`·`jos`·`lam`·`neh`·`num`·`pro`·`psa`·`rut`·`sng`)의 `57 → 58`(그중 15개 스크립트 `2ch`·`amo`·`dan`·`ecc`·`est`·`ezk`·`hos`·`isa`·`jer`·`job`·`jol`·`lam`·`pro`·`psa`·`sng`의 OT 항목 `30 → 31`)만 최소 수정했습니다.
- 오바댜는 `he_omitted`·`ko_omitted`를 쓰지 않으므로 `js/core.js`·`js/app.js`·`js/ppt.js`·`css/oled.css`는 건드리지 않았습니다(`he_note`는 기존 렌더러가 표시).
- 오바댜 데이터의 절 객체는 `v`·`ko`·`he`·`ko_omitted: false`(+ 케티브/케레 1절에 `ketiv`·`qere`·`he_note`)이고, 장 객체에는 `omitted_ko_verses: []`, `counts`에는 `ko_omitted: []`가 있습니다.
- 웹뷰 기본 진입 책은 기존처럼 마태복음(`mat`)입니다.

## 다시 만들기 · 검증

```bash
# 1장 생성 — 기존 파일 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_oba_data.py \
  --krv /path/to/krv1961.sqlite \
  --wlc /path/to/morphhb/wlc/Obad.xml --upto 1

# 무결성 감사 (1장)
python3 scripts/verify_oba_data.py \
  --data data/books/oba.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --wlc /path/to/morphhb/wlc/Obad.xml
```

- `build_oba_data.py`의 배치 경계는 `1` 하나이고(`BATCH_CHAPTERS = 1`, 기본값 `--upto 1`), 기존 수록 장 수보다 작게 줄 수 없습니다. `--upto 0` 등 다른 값은 배치 경계가 아니라 거부합니다.
- `wlc/Obad.xml`은 SHA-256 `1e893e552a7ed7e2e6d4048637ff5da8a2853a9e4432f4095cede80b959d850c`(`openscriptures/morphhb` commit `2408955b1f3a1ea8acfdf5f51155674917e491b0`)로 고정해 확인합니다.
- WLC와 개역한글 모두 1장(21절)이고 절 번호가 1:1이라 장 수 분기 없이 같은 표를 씁니다(`WLC_CHAPTERS = TOTAL_CHAPTERS = 1`).
- 검증은 `RESULT: PASS — 172/172 checks passed`(원천 없이 157/157)와 `CHAPTERS: 1/1 — complete`를 확인합니다.
- 전체 회귀: `verify_*_data.py` 58개 스크립트 ALL PASS (58/58).
- 빌드 idempotence: `--upto 1` 재실행 후 `data/books/oba.json`·`data/index.json` SHA-256 동일.
- `data/index.json`의 `chapters`(1)·`total_chapters`(1)·`is_partial`(false)를 웹뷰가 그대로 장 선택 그리드와 완결 표시에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.

## 수록 현황 (오바댜 1장, 전 1장 완결)

| 장 | 개역한글 절 수 | WLC 원문 절 수 | 절 자리 | 비고 |
| ---: | ---: | ---: | ---: | --- |
| 1 | 21 | 21 | 21 | 전 21자리 1:1 · 파세크 0 · 마카프 17절(44개) · **케티브/케레 1:11(1쌍)** · 소프 파수크 21/21(예외 없음) · 쉼표·괄호·마침표 없음 |
| **1장 합계** | **21** | **21** | **21** | 개역한글 미수록 0절 · 히브리어 WLC 미수록 0절 · 절 번호 차이 0자리 · 케티브/케레 1절 1쌍 · 소프 파수크 21/21(예외 없음) · `is_partial: false` (완결) |

- WLC `x-pe` 0·`x-samekh` 0은 단락 표시가 없어 본문 제외 항목도 없습니다.
- WLC `<note>` 7개 = 변이 1 + 편집 6 + `KJV:` 0.

## 원천 대조 (오바댜 1장, 2027-01-01)

- **WLC 원문**: 1차 원천 `openscriptures/morphhb` `wlc/Obad.xml`(WLC 4.20, commit `2408955`, SHA-256 `1e893e552a7ed7e2e6d4048637ff5da8a2853a9e4432f4095cede80b959d850c`)을 그대로 씁니다.
  독립 교차 원문 2종과 비교했습니다(1장, 21절, 번호 1:1).
  - **tanach.us Unicode/XML Leningrad Codex (UXLC 2.6, `Books/Obadiah.xml`, SHA-256 `c459204f51a1c831c45a7aaeec5f1792fe056a0622659f5c3cb85c5a2c930cfb`)**:
    - 절 수: 21/21 (장별 `21` 동일)
    - 자음(히브리어 글자만, 케레 읽기 기준): **21/21 일치 · 차이 0절**
    - NFC 정규화·CGJ(U+034F)·ZWJ/ZWNJ 제거·마카프/파세크 공백 정규화 후 전체 발음 표기: **15/21 완전 일치**, 차이 **6절 = 악센트만 2절(1:11·1:15) + 니쿠드/표기 4절(1:3·1:8·1:12·1:16)**입니다. 니쿠드/표기 4절은 마카프 뒤 공백·하이픈 유무(1:3·1:12·1:16)와 1:8 `נְאֻם־יְהוָה`(morphhb 마카프 있음) vs UXLC `נְאֻם יְהוָה`(마카프 없음), 1:16 `וְהָי֖וּ כְּל֥וֹא הָיֽוּ` vs UXLC `הָֽיוּ` 철자 차이입니다. 저장소 본문은 1차 원천 morphhb 표기를 그대로 씁니다.
    - 케티브/케레: morphhb **1절 1쌍**, UXLC **1절 1쌍**(1:11) — 절 집합 같고 케티브 1/1·케레(자음) 1/1 일치. 케티브만/케레만 있는 절: 양쪽 다 0.
    - 반전 눈·점 표시·큰 글자·작은 글자·매달린 글자: 양쪽 다 0. 소프 파수크 없음: 양쪽 다 0.
  - **scrollmapper/bible_databases `WLC.json`**(commit `e1b254c`, SHA-256 `9e126b91beee6feb87378b7bb84092093c2f76752cf0f043f3c81b611a3473fa`, UXLC 2.6 계열 미러): 21절 모두 수록(books의 Obadiah, 장별 `21`). NFC·CGJ 정규화 후 UXLC와 15/21 일치, 자음 기준으로 WLC 4.20과 20/21 일치 — **자음 차이 1절은 케티브/케레 절**(1:11 — 스크롤매퍼가 케티브와 케레를 나란히 인쇄). UXLC와의 나머지 차이 5절은 형식 자국·마카프 공백 차이입니다 — 1:3·1:8·1:12·1:16(마카프 공백/유무) · 1:21(끝에 `21 1 4 4` 숫자 표기가 붙어 소프 파수크 없음으로 잡힘). 반전 눈·점 표시 0. 교차 확인용이며 저장소 본문은 morphhb 원천을 씁니다.
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 1장 21절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL, `klccl.org/bible/oba/1.html`)과는 **13절 완전 일치 · 띄어쓰기만 차이 4절 · 표기 변이 4절**이 있었고, 원천 본문은 수정하지 않았습니다. KLCCL은 21절 모두 있어 누락·추가가 없습니다(개역한글 번호 기준, 장별 `21`).
  - 표기 변이 4절은 `-찌-`→`-지-` 표기 차이(1:1 `일어날찌어다`→`일어날지어다` · 1:4 `깃들일찌라도`→`깃들일지라도` · 1:5 `이르렀을찌라도` 2곳→`이르렀을지라도` — KLCCL 현대어 표기, 1:5의 `어찌`는 그대로)와 1:15의 어구·철자 차이(`가까왔나니`→`가까웠나니`, `행한대로`→`행한 대로`)입니다.

## 웹뷰 쪽 연결 (완결 표시)

- `is_partial: false`, `chapters: 1`, `total_chapters: 1`이라 사이드바 범위가 `1장`, 책 선택 버튼이 `1장`(완결)으로 표시되고, 장 선택 그리드가 1장 버튼 하나입니다.
- 마지막 장(1장)에서는 `다음` 버튼이 비활성이고 끝 안내 `오바댜 마지막 장(1장)입니다.`가 표시됩니다.
- 절 번호 차이가 없어(모든 21절이 WLC와 1:1) `he_ref`·절 번호 차이 안내가 없습니다.
- 케티브/케레 1절(1:11)에는 `ketiv`·`qere`·`he_note`(예: `케티브/케레: 쓰인 말(케티브) שערו · 읽는 말(케레) שְׁעָרָ֗יו — 본문 칸에는 읽는 말(케레)을 실었습니다.`)가 붙어 리더·PPT에서 절 제목·안내로 보입니다.
