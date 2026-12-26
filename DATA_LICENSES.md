# 성경 본문 데이터 라이선스 및 준수 기준 (`DATA_LICENSES.md`)

이 문서는 이 저장소가 사용하거나 후속 확장(M5)에서 포함할 **성경 본문 데이터**의 저작권 상태, 출처 표기 의무, 사용 금지 판본을 코드 라이선스(`LICENSE`, MIT)와 엄격히 분리해 명시한다.

---

## 1. 허용 데이터 목록 및 준수 의무

### 1) 한글 본문 (구약 39권 · 후속 신약 27권)
- **판본**: **성경전서 개역한글판 (1961)**
- **권리 상태**: 저작재산권 소멸 (`2011-12-31` 만료, 대한성서공회 공식 저작권 표 기준)
- **필수 준수 의무 (저작인격권)**:
  - **성명표시권**: README 및 앱 내 정보 화면에 **대한성서공회 / 개역한글판(1961)** 출처를 반드시 표기한다.
  - **동일성유지권**: 본문 단어·띄어쓰기·문장을 임의로 현대화하거나 수정하지 않는다.

### 2) 구약 히브리어 원전 (39권)
- **판본**: **Westminster Leningrad Codex (WLC)** — `openscriptures/morphhb` XML
- **권리 상태**: 본문 **Public Domain** · OSHB/morphhb 마크업 **CC BY 4.0**
- **필수 준수 의무**: README 및 앱 내 정보 화면에 WLC 및 Open Scriptures Hebrew Bible (OSHB, CC BY 4.0) 출처를 명시한다.

### 3) 신약 헬라어 원전 (27권 · 후속 M5)
- **판본**: **SBL Greek New Testament (SBLGNT)** — `https://github.com/faithlife/SBLGNT` (`v1.2`, 2023-07)
- **권리 상태**: **CC BY 4.0** (Copyright 2010 Society of Biblical Literature and Logos Bible Software)
- **필수 준수 의무**: 출처 표기(`SBLGNT, CC BY 4.0`)를 유지하고 변경 사항이 있을 경우 명시한다.

### 4) 신약 히브리어 번역본 (27권 · 선택 후속 M5)
- **판본**: **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** — `https://github.com/HebrewNewTestament/HebDelitzsch`
- **권리 상태**: **Public Domain**
- **필수 표기 의무**: 헬라어 원전이 아닌 **2차 번역본**이므로 UI 화면 상단 및 해당 모드에 **`"번역본"` 배지를 필수 표시**한다.

---

## 2. 혼입 금지 판본 (엄격 금지)

아래 판본은 저작권 보호 대상이거나 침해 판결이 확정된 판본이므로 데이터·코드·릴리스 산출물 어디에도 절대 포함하지 않는다.

- **개역개정판** (대한성서공회 — 비상업 용도라도 본문 사용량 무관 허가 필수)
- **바른성경** (서울중앙지방법원 `2014가합555536`, 2019-02-18 저작권 침해 판결·확정)
- **BHS / BHQ** (히브리어 비평본 — 보호 대상)
- **NA28 / UBS5** (헬라어 비평본 — 보호 대상)
- **현대 히브리어 신약 번역본** (Bible Society in Israel 1976 등 — 보호 대상)

---

## 3. 자동 점검 기준 (CI / 배포 전)

1. `data/` 내 모든 데이터 파일이 위 1절 허용 판본에서만 생성됐는지 `scripts/build_data.py`로 재현 가능해야 한다.
2. 앱 내 하단 정보 화면에 개역한글(1961)·WLC/OSHB(및 M5 적용 시 SBLGNT·Delitzsch `"번역본"`) 고지가 항상 노출되어야 한다.
3. 배포 전 금지 판본 문자열·외부 유료 파일 혼입이 **0건**임을 확인한다.
