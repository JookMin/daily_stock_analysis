# 시장 지원 범위와 경계

## 일본/한국 개별 종목 suffix-only MVP (Issue #1718, Refs #1718)

현재 단계에서는 일본, 한국 주식의 Yahoo Finance 접미사 코드를 수동으로 입력하여 기존 개별 종목 분석, 이력 저장 및 기본 리포트 표시 경로에 진입하는 것을 지원합니다. Web 자동 완성에는 자주 쓰이는 일본/한국 주식 시드 인덱스가 내장되어 있으며, suffix 코드, 중국어/영어 이름 또는 자주 쓰는 별칭으로 검색할 수 있습니다.

지원 형식:

- 일본: `7203.T`, `6758.T`
- 한국 KOSPI: `005930.KS`
- 한국 KOSDAQ: `247540.KQ`

제약과 경계:

- 접두사 없는 코드를 수동 입력하면 먼저 로컬/원격 종목 풀을 검색합니다. `005930`, `000660` 등 접미사 없는 코드가 `005930.KS`, `000660.KS` 등 일본/한국 항목에 적중하면 적중한 시장으로 분석을 제출합니다. 종목 풀에 적중하지 않으면 기존 6자리 숫자 코드 규칙에 따라 기본적으로 A주 의미로 처리되며, 추적 가능한 시장 간 모호성 경계로 남겨 둡니다.
- 일본/한국 주식 suffix 인식은 공용 시장 코드 도구로 통합되었으며, 데이터 소스 라우팅, Prompt 시장 인식, 거래 캘린더 및 종목 인덱스의 접미사 없는 코드 해석이 동일한 규칙 세트를 재사용하여 이후 시장 확장 시 규칙이 어긋나는 것을 줄입니다.
- 일본/한국 주식의 일봉과 기본 실시간/준실시간 시세는 `YfinanceFetcher`만 사용하며, AkShare, Tushare, Efinance, Pytdx, Baostock 등 A주 전용 데이터 소스는 시도하지 않습니다. yfinance 시세에는 가능한 한 `market`, `currency`, `data_quality`, `missing_fields` 등 품질 메타데이터를 포함합니다.
- 펀더멘털은 기존 offshore yfinance 경량 경로를 재사용합니다. A주 전용 자금 흐름, 룽후방(龙虎榜), 섹터 등의 기능은 `not_supported`로 강등되며, offshore 펀더멘털 컨텍스트에도 provider, as_of, data_quality 및 누락 블록이 표시됩니다.
- 리포트 Prompt에 일본/한국 주식 시장 의미를 추가하여 A주의 상한가/하한가, 북향 자금, 룽후방, 신용거래(融资融券) 등의 개념을 그대로 적용하지 않도록 했습니다.
- 거래 캘린더에 `jp: XTKS / Asia/Tokyo`와 `kr: XKRX / Asia/Seoul`을 등록합니다. 일본 주식의 정규 단계는 장 시작 전, 장중, 점심 휴장, 15:25-15:30 종가 단일가 매매, 장 마감 후 및 비거래일을 인식할 수 있으며, 한국 주식의 정규 단계는 장 시작 전, 장중, 15:20-15:30 종가 단일가 매매, 장 마감 후 및 비거래일을 인식할 수 있습니다. 로컬 `exchange-calendars` 버전에 해당 캘린더가 없으면 기존 fail-open/fail-closed 의미가 그대로 유지됩니다.

호환성 및 롤백 설명(구조화 검사 감지 항목 대상):

- `#1815`는 이번에 `yfinance` 시세/펀더멘털 컨텍스트에 선택적 필드 메타데이터(`market`, `currency`, `data_quality`, `missing_fields`, `provider` 등)만 추가했으며, LLM provider/model/base URL, 설정 Schema, 런타임 환경 변수, 데이터베이스 필드, 기존 캐시 직렬화 또는 메시지 프로토콜 버전은 변경하지 않았습니다.
- 이 PR과 관련된 설정 의미에서 provider, model, base URL을 추가하거나 교체하지 않았고, 설정 정리/마이그레이션 분기도 추가하지 않았습니다. 저장된 설정은 그대로 유지되며, 롤백 방법은 해당 커밋을 되돌리는 것입니다.
- 외부 API 경계는 여전히 기존 `yfinance` fetch 경로(`Ticker`/`history`/`fast_info` 포함)와 기존 폴백 로직으로 한정됩니다. API 게이트웨이/host를 추가하거나 이전하지 않았으며, `YFINANCE_PRIORITY`가 영향을 받는 유일한 가시적 파라미터입니다. JP/KR 주요 지수와 Yahoo symbol의 대응은 다음과 같습니다(검증 가능):
  - 닛케이225: `^N225`(<https://finance.yahoo.com/quote/%5EN225/>)
  - TOPIX(도쿄증권거래소 지수): `^TOPX`(<https://finance.yahoo.com/quote/%5ETOPX/>)
  - KOSPI: `^KS11`(<https://finance.yahoo.com/quote/%5EKS11/>)
  - KOSDAQ: `^KQ11`(<https://finance.yahoo.com/quote/%5EKQ11/>)
  - 의존성 버전: `requirements.txt`의 `yfinance>=0.2.0`. 회귀 커버 경로는 `tests/test_yfinance_jp_kr_indices.py`와 `tests/test_yfinance_hk_indices.py`를 참고하세요.
- 호환성 및 롤백: `MARKET_REVIEW_REGION`은 유효한 쉼표 부분 집합(예: `cn,us`)을 유지하고 `both`의 전체 동작을 유지합니다. 잘못된 값이나 빈 값은 `cn`으로 폴백하며, 저장된 설정을 비우거나 마이그레이션하지 않습니다.
- 런타임 경계: JP/KR 지수는 market_review의 fail-open 규약에 따라 항목별로 수집합니다. 단일 항목 실패가 나머지 지수나 다른 시장을 막지 않으며, 두 시장 모두 사용 가능한 주요 지수 시세가 없으면 로컬에서 보이는 `None/비어 있음`을 반환하고, 주 흐름은 나머지 시장으로 출력하거나 바로 강등하여 계속 진행할 수 있습니다.
- 호환성 검증 근거: 시세/펀더멘털 컨텍스트는 `data_provider/base.py`와 `realtime_types.py`에서 기존 `getattr`/선택적 필드 규약에 따라 다운스트림으로 전달되며, 새 필드의 읽기/쓰기를 강제하지 않습니다. 설정 마이그레이션 스크립트가 없으며, provider/model/base URL fallback 경로 변경도 관찰되지 않았습니다.
- 롤백 방법: 새 메타데이터 필드가 어느 쪽에서 호환성 문제를 일으키면, 먼저 해당 필드를 무시하고 기존 시장 판정 + 시세 표시 경로로 실행할 수 있습니다. 필요하면 이번 커밋을 롤백하거나 `jp/kr` `MarketSymbol` 및 라우팅 확장을 제거하여 이전 동작을 복원합니다.

보장하지 않는 항목:

- 실시간 시세는 보장하지 않습니다. Yahoo Finance 데이터는 지연되거나 필드가 누락될 수 있습니다.
- 완전한 펀더멘털, 업종/섹터, 시장 폭 또는 상승/하락 종목 수는 보장하지 않습니다. JP/KR 시장 지수 장 마감 리뷰 v1은 주요 지수, 뉴스 단서 및 템플릿/LLM 리뷰만 제공하며, 일본/한국 시장 폭이나 섹터 순위는 제공하지 않습니다.
- 일본/한국 전체 시장 종목 목록은 보장하지 않습니다. Web 자동 완성은 현재 저장소 내 시드 인덱스의 자주 쓰는 종목(각 약 30개 상위 종목으로 확장됨)만 커버하며, 적중하지 않으면 suffix 코드를 수동으로 입력할 수 있습니다.
- Portfolio의 JPY/KRW 환율, 원가, 시가총액의 완전한 기준은 보완하지 않습니다. 관련 필드는 프런트엔드/백엔드 검증에서 거부되지 않도록 시장 유형만 허용합니다.

롤백 방법: `jp/kr` 시장 인식, 거래 캘린더 등록, YFinance 라우팅 확장, Web/API 유형 허용, `scripts/stock_index_seeds/`의 일본/한국 시드 인덱스를 제거하고, 이 문서의 기능 선언을 삭제합니다.

## 일본/한국 시장 지수 장 마감 리뷰 v1 (Issue #1815 Phase 2)

시장 지수 장 마감 리뷰 `MARKET_REVIEW_REGION`에 `jp`와 `kr`이 추가되어 다중 시장 리뷰에 포함됩니다. 현재 `both`의 순서는 `cn,hk,us,jp,kr,tw`입니다(아래 대만 주식 확장 포함).

지원 범위:

- `jp`: Yahoo Finance에서 닛케이225 `^N225`와 TOPIX `^TOPX`를 가져와 일본 주식 시장 지수 장 마감 리뷰를 출력합니다. 검증 가능한 페이지:
  - `^N225`: <https://finance.yahoo.com/quote/%5EN225/>
  - `^TOPX`: <https://finance.yahoo.com/quote/%5ETOPX/>
- `kr`: Yahoo Finance에서 KOSPI `^KS11`과 KOSDAQ `^KQ11`을 가져와 한국 주식 시장 지수 장 마감 리뷰를 출력합니다. 검증 가능한 페이지:
  - `^KS11`: <https://finance.yahoo.com/quote/%5EKS11/>
  - `^KQ11`: <https://finance.yahoo.com/quote/%5EKQ11/>
- Web 설정 페이지에서는 `MARKET_REVIEW_REGION` 텍스트 상자에 쉼표로 구분된 부분 집합(예: `cn,jp`, `cn,us,jp,kr`)을 입력합니다. 거래일 검사는 `XTKS / Asia/Tokyo`와 `XKRX / Asia/Seoul`에 따라 `both` 중 당일 개장한 시장을 필터링합니다.
- 리뷰 전략, 뉴스 검색어, Prompt 시장 의미 및 중국어/영어 알림 제목은 모두 JP/KR 독립 profile로 처리됩니다.

설명(호환성 및 수용 기준):

- 온라인 데이터 가용성은 Yahoo Finance 지수 페이지와 인터페이스 계약에 따르며, 현재 구현은 `data_provider/yfinance_fetcher.py`의 지수 라우팅과 강등 동작만 커버합니다. 실시간 시세 연결성에 대해서는 안정성을 보장하지 않습니다.
- 이 항목과 관련된 로컬 자동화 검증은 기본적으로 오프라인 회귀를 사용합니다: `tests/test_yfinance_jp_kr_indices.py`, `tests/test_yfinance_hk_indices.py`(공통 매핑/폴백)와 `tests/test_trading_calendar.py`(거래일 필터링). 실시간 가용성 재검증을 추가하려면 인터넷 연결 환경에서 위의 Yahoo Finance 페이지에 직접 접속하여 일회성 샘플 점검을 할 수 있습니다.

- 외부 호환성 경계(현재 구현의 기본 가정):
  - 데이터 소스: `yfinance`(최소 버전은 `requirements.txt`의 `yfinance>=0.2.0`)
  - 장기 제약: `^N225`, `^TOPX`, `^KS11`, `^KQ11`은 Yahoo Finance 측에 검색 가능한 quote 페이지가 있어야 합니다. 검색할 수 없으면 지수 수준에서 사용 불가로 간주하며, `market_review` fail-open 메커니즘에 의해 기존 시장 출력으로 강등되고 주 흐름은 중단되지 않습니다.
- 호환성 검증(검증 가능):
  - <https://finance.yahoo.com/quote/%5EN225/>
  - <https://finance.yahoo.com/quote/%5ETOPX/>
  - <https://finance.yahoo.com/quote/%5EKS11/>
  - <https://finance.yahoo.com/quote/%5EKQ11/>
  - 재현 가능한 온라인 재검증 명령(선택):
```bash
python - <<'PY'
from yfinance import Ticker
for symbol in ("^N225", "^TOPX", "^KS11", "^KQ11"):
    data = Ticker(symbol).history(period="5d")
    print(symbol, "rows", len(data))
PY
```

경계:

- JP/KR 시장 지수 장 마감 리뷰 v1은 상승/하락 종목 수, 상한가/하한가, 업종/섹터 순위 또는 자금 흐름 통계를 제공하지 않습니다. 구조화 payload의 `breadth`는 여전히 시장 폭 데이터가 있을 때만 나타납니다.
- 단일 JP/KR 지수 가져오기 실패는 기존 yfinance fail-open 로직에 따라 건너뛰며, 다른 지수나 다른 시장을 무너뜨리지 않습니다.
- `exchange-calendars`에 해당 거래소 캘린더가 없으면 기존 거래일 fail-open/fail-closed 의미를 계속 따릅니다.

롤백 방법: `MARKET_REVIEW_REGION` 유효값, Web 설정 열거형, MarketProfile/MarketStrategy, `_MARKET_REVIEW_MARKETS` 및 이 문서에서 `jp` / `kr`을 제거합니다.

## 대만 개별 종목 지원 (suffix-only, Issue #1772 / #1777)

현재 단계에서는 대만 주식의 Yahoo Finance 접미사 코드를 수동으로 입력하여 기존 개별 종목 분석, 이력 저장, 리포트 렌더링, DecisionSignal, Portfolio 및 Intelligence 경로에 진입하는 것을 지원합니다. TWSE 상장 주식은 `.TW` 접미사를, TPEx 장외(OTC) 주식은 `.TWO` 접미사를 사용하며, 두 가지는 동일한 `tw` 시장 태그로 통합됩니다.

최근 대만 주식 경로는 초기 MVP에서 정식 개별 종목 분석 시장으로 정리되었습니다: 시장 인식, 데이터 라우팅, 거래 캘린더/시장 단계, YFinance 일봉 및 기본 시세, 주요 지수, 서비스 계층/API/Web 시장 열거형, TWD 통화 표기, 3대 법인(三大法人) 리포트 블록 및 LLM prompt 소비가 모두 연결되었습니다. 여전히 남아 있는 경계는 대만 주식 종목 풀 시드/자동 완성, Market Light 시장 지수 신호등 알림, 완전한 대만 시장 폭/섹터 순위가 아직 포함되지 않았다는 점입니다.

지원 형식:

- 상장(TWSE): `2330.TW`, `0050.TW`
- 장외(TPEx / OTC): `6488.TWO`, `5483.TWO`
- 코드 base는 4-6자리 숫자입니다(보통주 4자리, ETF/기타는 최대 6자리, 예: `00878.TW`, `006208.TW`). 일본 주식 `.T`의 4-5자리보다 범위가 넓습니다.

제약과 경계:

- **엄격한 suffix-only**: 접미사가 없는 `2330`, `00878` 등의 코드는 대만 주식 의미로 들어가지 않습니다(`detect_market` / `get_market_for_stock`은 명시적인 `.TW`/`.TWO` 접미사가 있을 때만 `tw`를 반환). 현재 대만 주식 종목 인덱스/시드 해석이 내장되어 있지 않으며, Web 자동 완성은 완전한 대만 종목 풀을 보장하지 않습니다. 적중하지 않으면 전체 suffix 코드를 수동으로 입력하세요.
- 대만 주식의 일봉과 기본 실시간/준실시간 시세는 `YfinanceFetcher`만 사용하며, AkShare, Tushare, Efinance, Pytdx, Baostock 등 A주 전용 데이터 소스는 시도하지 않습니다.
- 펀더멘털은 기존 offshore yfinance 경량 경로를 재사용합니다. `institution` 블록은 추가로 대만 3대 법인 데이터를 소비하여 리포트에 렌더링하며, A주 전용 자금 흐름, 룽후방, 섹터 등의 기능은 `not_supported`로 강등됩니다.
- 리포트 Prompt에 대만 주식 시장 의미(신타이완달러, 3대 법인, TWSE/TPEx ±10% 상한가/하한가)를 추가했으며, 3대 법인 순매수/순매도를 LLM 분석 컨텍스트에 주입하여 A주의 북향 자금, 룽후방 등의 개념을 그대로 적용하지 않도록 했습니다.
- 거래 캘린더에 `tw: XTAI / Asia/Taipei`를 등록합니다. TWSE는 09:00–13:30 연속 거래이며 점심 휴장이 없습니다. 종가 단일가 매매 13:25–13:30은 5분 휴리스틱 창으로 모델링되어 있습니다(`_CLOSING_AUCTION_WINDOW_MINUTES["tw"]=5`, `market_phase`가 `closing_auction`을 반환할 수 있음). JP/KR도 정규 거래 시간에 따라 종가 단일가 매매 창을 보완했습니다(JP 15:25-15:30, KR 15:20-15:30). 로컬 `exchange-calendars` 버전에 해당 캘린더가 없으면 기존 fail-open/fail-closed 의미가 그대로 유지됩니다.
- 주요 지수로 가권지수 `^TWII`와 장외(OTC) 지수 `^TWOII`를 제공합니다.
- 3대 법인 순매수/순매도(institutional flows) 데이터 계층: `TwInstitutionalFetcher`(`data_provider/tw_institutional_fetcher.py`)는 상장(TWSE T86, legacy `rwd` 엔드포인트) / 장외(TPEx OpenAPI)의 일별 외국인·투자신탁·자기매매·3대 법인 순매수/순매도(단위: **주식 수**. 날짜+시장별로 하루치 전체 시장을 캐시한 뒤 개별 종목을 필터링하며, TPEx 민국 연도 → 서기 연도 변환은 단위 테스트로 커버됨)를 제공합니다. 인터페이스 실패/속도 제한/빈 응답/필드 누락은 모두 **fail-open**으로 데이터 없음을 반환하며 분석을 중단하지 않습니다. `.TW`/`.TWO`에만 적용되며 기존 시장 흐름은 변경하지 않습니다. 데이터 출처는 정부 공개 데이터이며, 「政府资料开放授权条款第 1 版」(정부 데이터 공개 라이선스 제1판, OGDL v1, 상업적 이용 및 재배포 허용, 출처 표시 필요)를 따릅니다.
- 3대 법인 fetcher는 동시 요청 캐시 브레이크다운 방지와 TWSE/TPEx별로 분리된 서킷 브레이커 보호를 갖추고 있습니다. TPEx OpenAPI는 최신 거래일만 제공하므로, 서비스 날짜와 일치하지 않는 명시적 날짜를 전달하면 fail-open으로 데이터 없음을 반환하여 잘못된 날짜의 데이터가 조용히 리포트에 들어가지 않도록 합니다.
- 대만 주식 재무 금액은 TWD -> 「新台币」(신타이완달러)로 표기하여 A주 맥락의 기본값 「元」으로 처리되지 않도록 합니다.

보장하지 않는 항목:

- 실시간 시세는 보장하지 않습니다. Yahoo Finance 데이터는 지연되거나 필드가 누락될 수 있습니다.
- 완전한 펀더멘털, 업종/섹터, 시장 폭 또는 상승/하락 종목 수는 보장하지 않습니다. 대만 시장 지수 장 마감 리뷰는 다음 절에서 설명하는 지수와 뉴스 범위만 커버합니다.
- 대만 주식 종목 인덱스/시드와 Web 자동 완성은 아직 완전히 연결되지 않았습니다. 알림 MarketRegion과 백엔드 Market Light 알림은 여전히 `cn/hk/us`이며 `tw`를 포함하지 않습니다.
- Portfolio의 TWD 환율, 원가, 시가총액의 완전한 기준은 보완하지 않습니다. 대만 주식 Portfolio는 현재 partial valuation 시장에 속합니다.

롤백 방법: `tw` 시장 인식, 거래 캘린더 등록, YFinance 라우팅 확장, 3대 법인 데이터 계층/리포트 소비, TWD 표기, 서비스 계층/API 시장 열거형 및 프런트엔드 시장 유형 허용을 제거하고, 이 문서의 기능 선언을 삭제합니다.

## 대만 시장 지수 장 마감 리뷰: 지수와 뉴스 (Issue #2482)

- `MARKET_REVIEW_REGION=tw`를 설정하거나, 홈 화면의 시장 지수 장 마감 리뷰 시장 선택기에서 대만 주식을 체크합니다. `cn,tw` 등의 부분 집합을 지원하며, API `POST /api/v1/analysis/market-review`에 `{"region":"tw"}`를 전달하여 일회성으로 덮어쓸 수 있고 전역 설정은 다시 쓰지 않습니다.
- 기존 YFinance 주요 지수 라우팅을 재사용합니다: 가권지수 `TWII` / `^TWII`, 장외(OTC) 지수 `TWOII` / `^TWOII` 및 기존 뉴스 검색. 새로운 시세 소스, 자격 증명 또는 외부 API 호환 규칙은 추가하지 않았습니다.
- 독립된 대만 주식 profile, 전략 및 뉴스 키워드를 사용하며, 중국어/영어 리포트와 한국어 LLM 출력 지시를 지원합니다. 시세는 지연될 수 있으며, 단일 항목이 실패하면 리포트와 공유 이미지에 누락된 지수를 명확히 표시합니다. 이미지는 모든 "데이터 경계" 장의 제한 항목(이력 기록 및 포트폴리오 시장 포함)을 유지하며, 기존 장이나 두 항목 절단 때문에 안내가 사라지지 않습니다. 모두 실패하면 사용 가능한 뉴스/템플릿만 유지하며, A주 대체 리포트를 생성하지 않고 데이터가 없는 것을 횡보로 판단하지도 않습니다.
- 시장 폭, 상한가/하한가 통계, 3대 법인 자금 흐름, 거래대금 합계, 업종/테마 순위, Market Light 점수 또는 알림은 제공하지 않습니다. 거래대금이 없으면 `N/A`로 표시하며, 금액 단위는 신타이완달러입니다.
- 거래일 검사를 활성화하면 기존 `XTAI / Asia/Taipei` 캘린더로 대만 주식을 필터링합니다. A주가 휴장이어도 선택된 대만 주식은 독립적으로 실행될 수 있습니다. 이력 기록, 알림, 일일 시장 컨텍스트 및 공유 이미지에는 `tw` 태그가 유지됩니다.
- `both`는 6개 시장 전체 `cn,hk,us,jp,kr,tw`를 의미하며, 대만 주식 데이터/뉴스/LLM 호출과 소요 시간이 늘어납니다. 이전 범위를 유지하려면 `cn,hk,us,jp,kr`로 명시적으로 설정하세요. 기본값은 여전히 `cn`이며, 이력 설정을 자동으로 다시 쓰지 않습니다.

롤백: 이번 대만 주식 리뷰 커밋을 revert하고, 설정의 `tw`를 제거하거나 다른 지원 시장으로 변경합니다. 데이터베이스 마이그레이션은 관련되지 않으며, 기존 대만 개별 종목 분석에도 영향을 주지 않습니다.

## 일본/한국 Portfolio 및 Market Light 경계 (Issue #1815 Phase 3)

Portfolio는 JP/KR 계좌, 거래 및 보유 포지션 스냅샷이 기존 경로에 들어오는 것을 허용하지만, 계좌/보유 포지션 스냅샷을 `data_quality=partial`로 표시하고 `limitations`를 통해 `realtime_quote_best_effort`, `fx_and_cost_basis_partial`, `sector_and_risk_metrics_limited`를 명시합니다. JPY/KRW 환율, 원가, 시가총액, 업종 집중도 또는 포트폴리오 위험 지표의 완전한 기준은 보장하지 않습니다.

- JP/KR 계좌, 거래, 현금 흐름 내역 및 기업 행위 API는 생성/조회 가능 상태를 유지합니다. 현재 JPY/KRW 환율 소스, 세금/수수료 모델, 거래 단위/최소 호가 단위 검증 또는 업종 매핑은 추가하지 않습니다.
- Market Light 스냅샷과 Market Light 알림은 여전히 `cn` / `hk` / `us`만 지원합니다.
- Web 알림 시장 드롭다운에는 `jp` / `kr`이 표시되지 않으며, 백엔드 `normalize_market_region()`은 `jp` / `kr`에 대해 명시적인 unsupported 오류를 반환합니다.
- Web 설정 페이지의 `MARKET_REVIEW_REGION`은 고정 열거형 드롭다운에서 자유 텍스트 입력으로 바뀌어 `cn,us,jp`, `cn,hk,us` 등 쉼표로 구분된 부분 집합을 저장하는 데 사용됩니다. 이 UI 변경은 시장 지수 장 마감 리뷰 설정에만 영향을 주며, Market Light 알림 시장 열거형에는 영향을 주지 않습니다.
- `MARKET_REVIEW_REGION`의 기존 `cn`, `hk`, `us`는 그대로 유지할 수 있습니다. JP/KR 확장 이전 `both`에 해당하던 3개 시장 리뷰 경계를 유지하려면 `cn,hk,us`로 변경해야 하며, 5개 시장 리뷰를 포함하려면 `cn,hk,us,jp,kr`로 명시적으로 설정합니다. `both`는 이제 대만 주식을 포함한 6개 시장 리뷰입니다.
- 이번 경계 정리는 LLM Provider / Model / Base URL의 영속화 의미를 변경하지 않으며, 기본 모델, 런타임 설정 정리 또는 재기록도 실행하지 않습니다. 설정 업데이트는 여전히 **원자적 upsert**(`ConfigManager.apply_updates`)이며, 저장/가져오기는 제출된 키만 쓰고, 제출되지 않은 `LITELLM_MODEL`, `LITELLM_FALLBACK_MODELS`, `AGENT_LITELLM_MODEL`, `VISION_MODEL`, `OPENAI_BASE_URL` 등의 기존 값은 비우지 않고 유지합니다.
- 직접 검증 가능한 설정 호환성 증거: 이번 라운드에서는 외부 provider/model/Base URL을 추가하거나 교체하지 않았으며, 여전히 LiteLLM OpenAI-compatible 라우팅(<https://docs.litellm.ai/docs/providers/openai_compatible>), OpenAI Chat Completions 요청 형태(<https://platform.openai.com/docs/api-reference/chat/create>), 그리고 [LLM 서비스 제공자 설정 가이드](llm-providers.md#공식-출처와-호환성)에서 일괄 관리하는 각 provider 공식 출처 링크를 따릅니다. 현재 런타임 의존성 범위는 `requirements.txt`의 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`을 기준으로 합니다. 이전 설정에는 마이그레이션 스크립트나 정리 분기가 없으며, 저장/가져오기는 여전히 `ConfigManager.apply_updates`를 통해 이번에 제출된 키만 씁니다. 롤백 경로는 변경 이전 `.env`/설정 백업의 `MARKET_REVIEW_REGION`을 복원하거나, 이 PR을 직접 revert하는 것입니다. 제출되지 않은 `LITELLM_CONFIG`, `LLM_CHANNELS`, `LLM_OPENAI_*`, `LITELLM_MODEL`, `AGENT_LITELLM_MODEL`, `LITELLM_FALLBACK_MODELS`, `VISION_MODEL`, `OPENAI_*` 등 기존 런타임 설정은 마이그레이션할 필요가 없습니다. 회귀 증거는 `tests/test_system_config_service.py::SystemConfigServiceTestCase::test_update_market_review_region_does_not_trigger_runtime_model_cleanup`과 `tests/test_config_env_compat.py::test_market_review_region_updates_do_not_change_llm_provider_model_contract`입니다.
- Web UI 시각적 증거 기준: Market Light 알림 대상 범위를 "시장 지수 시장"으로 전환하면 시장 지역 드롭다운에는 A주, 홍콩 주식, 미국 주식만 표시되고 일본/한국 주식은 표시되지 않습니다. 설정 페이지의 `MARKET_REVIEW_REGION`은 쉼표로 구분된 값을 입력할 수 있는 텍스트 상자로 렌더링됩니다. 현재 저장소에는 일회성 스크린샷 증거를 보관하지 않으며, 대체 증거는 `apps/dsa-web/src/components/alerts/__tests__/AlertRuleForm.test.tsx`, `apps/dsa-web/src/components/settings/__tests__/SettingsField.test.tsx` 및 `apps/dsa-web/tests/system_config_i18n.test.ts`의 단언입니다.

롤백 방법: Portfolio snapshot의 `data_quality` / `limitations` 확장을 제거하고, 알림 프런트엔드/백엔드의 시장 열거형에 대한 이전 경계 설명을 복원합니다. 전체 롤백이 필요하면 `jp/kr` 시장 인식, 거래 캘린더 등록, YFinance 라우팅 확장, Web/API 유형 허용, `scripts/stock_index_seeds/`의 일본/한국 시드 인덱스를 제거하고, 이 문서의 기능 선언을 삭제합니다.
