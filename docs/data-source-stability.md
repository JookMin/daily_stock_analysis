# 데이터 소스 안정성과 장애 처리 도해

이 문서는 사용자, 배포 담당자 및 유지 관리자를 대상으로, DSA에 연결된 데이터 소스가 분석, 종목 스크리닝 및 시장 지수 장 마감 리뷰에 어떻게 참여하는지, 그리고 데이터 소스가 실패할 때 시스템이 어떻게 강등되는지를 설명합니다.

핵심 원칙: 프로젝트에 이미 연결되어 검증된 데이터 소스를 먼저 사용하고 실패 경로를 명확히 설명합니다. 새 외부 데이터 소스는 2단계로 미루어 유지 관리 범위가 먼저 커지는 것을 피합니다.

## 펀더멘털 보고 기간과 종목 범위

AkShare의 실적 예고와 실적 속보는 `date=YYYYMMDD`로 조회하는 전체 시장 표이며, 기관 보유는 "연도+분기"로 조회합니다. 어댑터는 최근 종료된 두 분기를 차례로 시도하고, 반환 전에 현재 종목만 필터링합니다. 표에 대상 종목이 없거나 코드 열이 없으면 이전 기간을 계속 시도하며, 다른 종목의 첫 행을 사용하지 않고 인터페이스에 내장된 수년 전 기본 날짜로 되돌아가지도 않습니다. 10대 주주 조회는 기존 상하이/선전/베이징 코드 변환을 재사용하여, 시장 접두사가 붙은 종목과 보고 기간을 명시적으로 전달합니다.

기관 추천은 기관 보유 변화를 의미하지 않으며, 일반 주주 수도 10대 주주 보유 변화를 의미하지 않습니다. 이처럼 의미가 다른 데이터는 더 이상 해당 필드의 대체 출처로 사용되지 않습니다. 실적 보고서도 더 이상 실적 예고를 대체하지 않습니다. 미공시, 데이터 누락 또는 업스트림 파싱 실패 시 부분 데이터와 오류 진단을 유지하며, `partial` 자체는 모든 데이터 수집이 실패했음을 의미하지 않습니다. 이 수정은 타임아웃 예산, 일반 일봉(日K) 데이터 소스 우선순위, API/리포트 필드 또는 사용자 설정을 바꾸지 않으며, 업스트림 Eastmoney(东方财富) 반환 구조가 항상 사용 가능함을 보장하지도 않습니다.

실적 속보 요약은 실제로 반환된 매출, 순이익, 전년 대비 증감, 주당순이익 및 자기자본이익률로만 생성하며, 0과 음수 값을 유지합니다. 공시 날짜는 속보 내용으로 취급하지 않습니다. 실적 예고는 명확한 공시 텍스트 필드에서 추출하며, 날짜나 변동 폭 수치를 요약으로 취급하지 않습니다. 날짜만 있거나 지표가 모두 없는 경우에는 유효한 요약을 생성하지 않아, 캐시와 Agent 출력이 메타데이터를 실적 정보로 오인하지 않도록 합니다.

## 사용자에게 한 문장으로 답하기

"데이터 소스 실패"를 만났다면, 보통 시스템이 하나의 소스만 쓸 수 있어서가 아니라 무료 소스가 속도 제한에 걸렸거나, 업스트림 인터페이스가 일시적으로 바뀌었거나, 네트워크가 불안정하거나, 현재 시장/종목이 지원되지 않기 때문입니다. DSA는 이미 다중 데이터 소스 fallback을 내장하고 있어 시나리오별로 다음 소스를 자동으로 시도합니다. 더 안정적으로 사용하고 싶다면 token 기반 안정 소스를 하나 이상 설정하는 것을 권장합니다:

- A주 개별 종목 / ETF 시세: [TickPlus](http://www.tickplus.org/register?reg=5433cf922395)를 우선 추천하며 `TICKPLUS_API_KEY`를 설정합니다. 종목 스크리닝 전체 시장 스냅샷에는 여전히 `TUSHARE_TOKEN`을 설정할 수 있으며, 무료 소스와 기타 상용 소스를 폴백으로 유지합니다. 일반 개별 종목 일봉은 priority 설정에 따라 정렬됩니다.
- 등록된 A주 지수: Tencent → AkShare → TickFlow → YFinance 순으로 고정 강등하며, 일반 일봉의 `*_PRIORITY` 설정은 읽지 않습니다.
- A주 시장 지수 장 마감 리뷰: `TICKFLOW_API_KEY`를 설정하면 리뷰 집계에 필요한 지수와 시장 폭은 TickFlow를 우선 시도하고, 실패하면 기존 무료 소스로 폴백합니다. 이는 단일 종목 지수 일봉의 Tencent-first 고정 체인과는 다른 진입점입니다.
- 홍콩 주식: `FUTU_OPEND_HOST`를 설정하면 Futu가 홍콩 주식 실시간 및 펀더멘털 주 소스가 될 수 있습니다. `FUTU_HK_REALTIME_SOURCE_PRIORITY`가 홍콩 주식 실시간 시세 순서를 제어하며, Longbridge, AkShare, YFinance는 fallback으로 유지됩니다. OpenD가 실행 중이 아니거나 5초 안에 프로토콜 준비가 완료되지 않으면 해당 요청은 바로 폴백하고 5분 동안 Futu를 건너뛰어 전체 분석이 막히지 않도록 합니다.
- 미국 주식: `LONGBRIDGE_*`를 설정하면 Longbridge를 우선 사용할 수 있으며, YFinance는 실시간 주 체인 fallback으로 유지됩니다. Finnhub, AlphaVantage는 주 소스가 이미 시세를 반환한 뒤 필드를 보완하거나 일봉 체인에 참여할 뿐이며, Longbridge/YFinance가 모두 실패했을 때 독립적으로 실시간 시세를 반환할 수 없습니다.
- 핫 테마: 종목 스크리닝의 핫 테마 구현은 AlphaSift를 참고하며, 기본적으로 EastMoney provider를 사용하고 로컬 last-good cache로 실시간 인터페이스 실패의 영향을 줄입니다.

## 연결된 데이터 소스 매트릭스

| 시나리오 | 연결된 소스 | 기본 사용 방식 | 실패 처리 |
| --- | --- | --- | --- |
| A주 개별 종목 일봉 / 기술적 지표 | TickPlus(우선 추천), Efinance, Tencent, AkShare, Tushare, TickFlow, Pytdx, Baostock, YFinance | `DataFetcherManager`가 priority 순으로 시도합니다. `TUSHARE_TOKEN`을 설정하면 Tushare가 자동으로 후보 소스에 들어갑니다 | 단일 소스가 실패하면 다음 소스를 시도하며, 연속 실패 시 해당 소스를 단기간 서킷 브레이크합니다 |
| 등록된 A주 지수 일봉 / 기술적 지표 | Tencent, AkShare, TickFlow, YFinance | 현재 5개 `IndexRegistry` 종목은 Tencent → AkShare → TickFlow → YFinance 순으로 고정 시도하며, 일반 일봉의 `*_PRIORITY` 설정은 읽지 않습니다 | 미설정, 서킷 브레이크, 예외 또는 빈 결과 모두 다음 소스로 넘어갑니다. 모두 실패하면 빈 결과를 반환하고 요약 경고를 기록합니다 |
| A주 실시간 시세 | TickPlus(우선 추천), Tencent, AkShare Sina, Efinance, AkShare EM, Tushare, TickFlow | `REALTIME_SOURCE_PRIORITY`가 순서를 제어합니다. 순서를 명시하지 않고 TickPlus Key를 설정하면 자동으로 TickPlus를 우선 사용하며, Key가 없으면 기본적으로 Tencent / Sina 경량 소스를 사용합니다 | 실패한 소스는 `fallback_from`에 기록되고, 성공한 소스가 계속 반환합니다 |
| A주 시장 지수 장 마감 리뷰 | TickFlow, AkShare, Tushare, Efinance | `TICKFLOW_API_KEY`를 설정하면 리뷰 집계의 주요 지수와 시장 폭은 TickFlow를 우선 시도합니다. 단일 종목 지수 일봉 체인과 같지 않습니다 | TickFlow 권한이 부족하거나 실패하면 AkShare / Tushare / Efinance 경로로 폴백합니다 |
| 종목 스크리닝 스냅샷 | Tushare, Sina, Efinance, AkShare EM, EastMoney Datacenter | `TUSHARE_TOKEN`이 있으면 `tushare`를 자동으로 스냅샷 우선순위에 넣고, 없으면 무료 소스 경로를 사용합니다 | 스크리닝 엔진이 source health를 관리하며, 상태 인터페이스가 snapshot/daily health를 노출합니다 |
| 종목 스크리닝 일봉 특징 보완 | `DataFetcherManager` | 스크리닝 엔진은 기존 일봉 및 캐시 경로를 우선 재사용합니다 | 기존 경로가 실패한 뒤에야 엔진 자체의 일봉 소스로 돌아갑니다 |
| 종목 스크리닝 핫 테마 | EastMoney provider, AlphaSift를 참고한 hotspot 구현, last-good cache | provider를 지정하지 않으면 기본적으로 EastMoney provider를 사용합니다 | 실시간 실패 시 핫 테마 캐시로 폴백하며, 캐시가 없으면 안정적인 빈 상태와 읽을 수 있는 오류를 반환합니다 |
| 홍콩 주식 | Futu, Longbridge, YFinance, AkShare, Tushare | `FUTU_OPEND_HOST`를 설정하면 Futu가 실시간 및 펀더멘털 주 소스가 되며, `FUTU_HK_REALTIME_SOURCE_PRIORITY` 순서로 시도합니다 | Futu가 실패하면 Longbridge / AkShare / YFinance로 폴백하며, Longbridge가 쿨다운 중이거나 실패하면 YFinance / 기타 사용 가능한 소스로 계속 폴백합니다 |
| 미국 주식 | Longbridge, YFinance, AkShare, Tushare, Finnhub, AlphaVantage, Stooq | Longbridge 자격 증명을 설정하면 미국 주식 일봉/실시간 주 체인에 참여합니다. YFinance는 실시간 기본 fallback을 유지하며, Finnhub/AlphaVantage는 기존 시세 필드를 보완하고 일봉 체인에 참여할 수 있습니다 | Longbridge가 쿨다운 중이거나 실패하면 실시간 주 체인은 YFinance로 폴백합니다. 둘 다 실패하면 보완 소스를 독립적으로 시세를 반환할 수 있는 fallback으로 위장하지 않습니다 |

## 통합 데이터 기능 읽기 전용 계약

Web/API는 `GET /api/v1/data/overview`와 동등한 별칭 `GET /api/v1/data/capabilities`를 제공하여, 데이터 소스 기능, 데이터셋 품질 및 시나리오 우선순위를 동일한 읽기 전용 구조로 홈 대시보드, 데이터 센터, 개별 종목 상세, 관심 종목 및 종목 스크리닝 페이지에 노출합니다.

첫 버전 계약은 설정과 `DataFetcherManager`의 fetcher 스냅샷만 읽으며, 외부 시세 요청을 트리거하지 않고 원본 키도 반환하지 않습니다. 응답은 세 계층으로 나뉩니다:

- `providers`: 각 provider의 `enabled`, `configured`, `status`, `markets`, `datasets`, 정확한 `dataset_markets` 및 민감하지 않은 warning. `markets`와 `datasets`는 집계 인덱스일 뿐이므로 데카르트 곱으로 추론할 수 없습니다. 예를 들어 YFinance는 A주 시세에 참여할 수 있지만 A주 펀더멘털은 AkShare로 고정되어 있으므로 `dataset_markets.financial.snapshot`에는 `cn`이 포함되지 않습니다. Finnhub/AlphaVantage의 미국 주식 시세 handler는 현재 Longbridge/YFinance가 주 시세를 반환한 뒤에만 필드를 보완하므로, `quote.realtime` 독립 라우팅 기능을 선언하지 않습니다.
- `datasets`: `quote.realtime`, `kline.daily`, `index.daily`, `market.overview`, `financial.snapshot`, `news.events`, `strategy.screening`, `alert.monitor`, `portfolio.account`의 `status/source/fallback_from/stale/warnings`. 이 중 `quote.realtime`, `kline.daily`, `market.overview`, `financial.snapshot`은 모두 시장 수준 coverage를 집계하여 단일 시장의 건강 상태를 전역 가용으로 잘못 보고하지 않도록 합니다. A주 실시간은 추가로 `cn` 종목 우선순위, `cn.index.exchange` 고정 지수 체인, `cn.index.csi` Efinance-only 체인으로 분리되며, 미국 주식 실시간은 `us` 개별 종목 동적 우선순위와 `us.index` 고정 YFinance-only 체인으로 분리됩니다. AkShare Tencent/Sina/EM, AkShare HK 이중 하위 소스, Efinance 종목/지수 하위 소스 수준 서킷 브레이크 및 일봉 breaker가 provider-wide unknown 판정보다 먼저 적용되어 overview와 런타임 건너뛰기 동작이 일치합니다. YFinance의 홍콩 주식 실시간 선언은 실제 `.HK` 실행 경로에 대응합니다. OpenD가 설정되지 않으면 HK priority는 런타임과 마찬가지로 Futu를 건너뛰며, 미국 개별 종목 실시간도 현재 요청 가용성에 따라 연결 쿨다운 중인 Longbridge를 건너뛰어 YFinance가 가짜 fallback이 아니라 실제 주 소스가 되도록 합니다. PyTDX는 통합 route에 연결되지 않은 실시간 기능을 선언하지 않으며, YFinance 지수 일봉은 실제로 실행 가능한 CN/US route만 선언합니다. 런타임 순서에 따라 시도되는 모든 데이터셋은 첫 번째 우선 소스가 아직 탐지되지 않았고 더 구체적인 open breaker 증거가 없을 때 `unknown`을 유지하며, 이를 건너뛰고 후속 소스가 선택되었다고 선언하지 않습니다. `alert.monitor`는 스위치가 켜져 있고 현재 API 프로세스의 scheduler가 실제로 `agent_event_monitor`를 등록하여 실행 중일 때만 `ok`입니다. 스위치가 꺼져 있으면 `agent_event_monitor_disabled`를, scheduler가 실행 중이 아니면 `agent_event_monitor_not_running`을 반환합니다.
- `priorities`: `cn.realtime`, `hk.realtime`, `us.realtime`, `daily.generic`, `cn.index.daily`, `market.overview`, `screening.snapshot`, `news.events`의 현재 source order. `daily.generic`은 런타임과 마찬가지로 현재 요청에서 사용할 수 없거나 연결 쿨다운 중인 fetcher를 먼저 제외하며, 이미 건너뛴 데이터 소스를 fallback으로 기록하지 않습니다.
- `index.daily`는 추가로 `cn.exchange`, `cn.csi`와 `us` coverage를 구분합니다: 상하이·선전 거래소 지수는 Tencent, AkShare, TickFlow, YFinance 고정 다중 소스 체인을 사용하고, CSI 지수는 런타임 계약에 따라 AkShare만 인정하며, 미국 지수는 현재 지수 symbol을 받을 수 있는 YFinance만 선언합니다. Finnhub의 현재 fetcher는 지수 symbol을 거부하므로 가짜 fallback으로 취급하지 않습니다. Tushare는 지수 일봉 기능을 선언하지 않습니다. CN/HK realtime은 모두 해당 런타임에 실제로 handler가 있는 source token만 받으며, Tushare realtime 기능은 A주에 대해서만 선언됩니다.

여기서 `unknown`은 아직 런타임 탐지를 실행하지 않았음을, `unconfigured`는 필요한 설정이 없음을, `degraded`는 앞선 우선 소스를 사용할 수 없지만 후속 소스는 여전히 사용할 수 있음을 의미합니다. 종목 스크리닝 source health는 콜드 스타트 시 성공 수와 실패 수가 모두 0이면 `unknown`을 유지하며, 아직 호출되지 않은 데이터 소스를 미리 `ok`로 표시하지 않습니다. 이후 Data Center는 같은 구조 위에 last_success, coverage, cooldown 및 실행 이력을 추가할 수 있으며, 각 페이지가 데이터 품질 기준을 따로 관리할 필요가 없습니다.

## 전체 경로도

```mermaid
flowchart TD
    Q[사용자가 분석/종목 스크리닝/시장 지수 장 마감 리뷰 트리거] --> S{시나리오}

    S --> D[개별 종목 일봉과 기술적 지표]
    S --> R[실시간 시세]
    S --> A[종목 스크리닝/핫 테마]
    S --> M[시장 지수 장 마감 리뷰]

    D --> C[로컬 stock_daily 캐시]
    C -->|적중 및 최신| COK[캐시 재사용]
    C -->|누락 또는 만료| DM{시장}
    DM -->|A주 개별 종목/미등록 종목| CN[priority 동적 정렬: TickPlus/Efinance/AkShare/Tushare/TickFlow/Pytdx/Baostock/YFinance/Tencent]
    DM -->|등록된 상하이·선전 지수| CNI[Tencent -> AkShare -> TickFlow -> YFinance]
    DM -->|홍콩 주식| HK[Futu if configured -> Longbridge/AkShare/YFinance fallback]
    DM -->|미국 주식| US[Longbridge/YFinance -> Finnhub/AlphaVantage -> Stooq]

    R --> RP[REALTIME_SOURCE_PRIORITY]
    RP --> RS[Tencent -> AkShare Sina -> Efinance -> AkShare EM]
    RP --> RT[Tushare can be placed first when token/points are available]

    A --> AS[Snapshot: Tushare/Sina/Efinance/AkShare EM/EM Datacenter]
    A --> AD[Daily features: DSA DataFetcherManager]
    A --> AH[Hotspots: DSA EastMoney provider]
    AH --> AC[hotspots.json / hotspot_details last-good cache]

    M --> TF{TICKFLOW_API_KEY configured?}
    TF -->|yes| TFM[TickFlow indices and market breadth]
    TF -->|no or failed| MF[AkShare/Tushare/Efinance fallback]

    CN --> QL[품질 표시: source/fallback/stale/fetch_failed]
    CNI --> QL
    HK --> QL
    US --> QL
    RS --> QL
    RT --> QL
    AS --> QL
    AD --> QL
    AC --> QL
    TFM --> QL
    MF --> QL
```

## 실패와 강등 도해

```mermaid
flowchart LR
    A[특정 데이터 블록 요청] --> B{현재 소스 성공 및 데이터 유효?}
    B -->|예| OK[데이터 반환 및 source 기록]
    B -->|아니오| E[실패 원인 기록]
    E --> F{다음 사용 가능한 소스가 있는가?}
    F -->|있음| N[다음 소스로 전환]
    N --> B
    F -->|없음| C{last-good cache가 있는가?}
    C -->|있음| STALE[stale/fallback 데이터 반환 및 강등 안내]
    C -->|없음| FAIL[fetch_failed/안정적인 빈 상태 반환]

    E --> H{같은 소스 연속 실패가 임계값 도달?}
    H -->|예| CB[해당 소스 단기 서킷 브레이크]
    H -->|아니오| KEEP[후보 체인에 유지]
    CB --> SKIP[이후 요청은 해당 소스를 먼저 건너뜀]
    SKIP --> RECOVER[쿨다운 후 half-open 탐지로 복구]
```

현재 일봉 소스 서킷 브레이크 전략은 연속 3회 실패 후 약 5분간 단기 쿨다운하는 것입니다. 목적은 데이터 소스를 영구적으로 비활성화하는 것이 아니라, 잠시 사용할 수 없는 소스 하나가 전체 일괄 분석을 느리게 만드는 것을 방지하는 것입니다.

포인트 등급별로 권한이 부여되는 Tushare Pro(및 `TUSHARE_HTTP_URL` 호환 게이트웨이)에 대해서는 시스템이 추가로 **인터페이스(`api_name`) 단위의 권한 서킷 브레이크 건너뛰기**를 제공합니다: 진입 장벽이 높은 인터페이스(`cyq_chips`, `moneyflow_ind_ths`, `daily_basic`, `hk_daily` 등)가 `40203` 또는 "没有访问该接口的权限 / 积分不足"(해당 인터페이스 접근 권한 없음 / 포인트 부족)를 반환하면 더 이상 재시도하지 않고 현재 Token 범위 내에서 해당 인터페이스를 자동으로 쿨다운하여 건너뜁니다(기본 6시간, Token을 바꾸면 즉시 갱신). 이후 종목은 분당 할당량을 소비하지 않고 바로 대체 소스로 폴백하며, 같은 Token에서 권한이 있는 인터페이스(`daily`, `trade_cal`, `stock_basic` 등)는 정상적으로 계속 사용됩니다. "每分钟/每天最多访问"(분당/일당 최대 접근) 빈도 제한은 여전히 할당량 속도 제한으로 처리되며, 권한 없음으로 오판되지 않습니다.

권한 범위는 접속 주소도 구분합니다: URL 프로토콜과 호스트명의 대소문자만 통일하고, 경로, 쿼리 파라미터 및 끝의 슬래시는 유지합니다. 대소문자가 다른 게이트웨이 라우트로 전환하면 Fetcher, 종목 스크리닝 스냅샷 및 일봉 경로는 이전 라우트의 권한 쿨다운을 이어받지 않습니다. 종목 스크리닝 일봉은 연속 실패 횟수도 초기화하여 `source="auto"`가 다시 Tushare를 우선 시도할 수 있도록 합니다. 형식이 잘못된 접속 주소는 요청 경로에서 실패로 보고되며, 권한 범위 계산이 대체 소스 폴백을 막지는 않습니다.

일봉 관리자는 위의 권한 거부(캐시 적중 포함)를 인터페이스 사용 불가로 간주하며, 소스 전체의 연속 장애 횟수에 포함하지 않고 이전의 네트워크 장애 기록도 지우지 않습니다. 따라서 권한이 없는 ETF `fund_daily`를 연속 조회해도 여전히 권한이 있는 A주 `daily`가 비활성화되지 않으며, 그 반대도 마찬가지입니다. 소스 전체가 이미 네트워크 장애로 half-open 탐지에 들어간 경우, 권한 거부는 해당 탐지를 해제하고 기존 단기 쿨다운으로 돌아가 half-open 슬롯이 점유되어 복구되지 못하는 일을 방지합니다. HTTP 서비스 장애 등은 여전히 기존 연속 실패 전략에 따라 서킷 브레이크됩니다.

## 종목 스크리닝과 핫 테마 경로

```mermaid
flowchart TD
    UI[Web 종목 스크리닝/핫 테마 진입점] --> API[/api/v1/screening/]

    API --> SCREEN{screen}
    SCREEN --> ENV[DSA LLM 및 데이터 소스 실행 환경 주입]
    ENV --> CACHE{5분 내 성공한 스냅샷이 있는가?}
    CACHE -->|yes| RESULT
    CACHE -->|no| SNAP[내장 snapshot 소스 우선순위]
    SNAP --> TS{TUSHARE_TOKEN?}
    TS -->|yes| SP1[tushare -> sina -> efinance -> akshare_em -> em_datacenter]
    TS -->|no| SP2[sina -> efinance -> akshare_em -> em_datacenter]
    ENV --> DAILY[DSA provider context]
    DAILY --> DFM[DataFetcherManager: TickPlus/Tushare/Efinance/Tencent/AkShare/TickFlow/Pytdx/Baostock/YFinance]
    DFM --> RESULT[후보 종목 + source_errors/warnings/llm_parse_errors]

    API --> HOT{hotspots, screen과 병렬}
    HOT --> HP{provider specified?}
    HP -->|no| EM[DSA EastMoney provider]
    HP -->|yes| CUSTOM[지정 provider/env provider]
    EM --> LIVE[실시간 핫 테마 순위, 상세는 필요 시 로드]
    LIVE -->|성공| HCACHE[핫 테마 last-good cache에 기록]
    LIVE -->|실패| OLD[hotspots.json / hotspot_details 읽기]
    OLD -->|캐시 없음| EMPTY[안정적인 빈 상태 + eastmoney_hotspot_unavailable]
```

## 권장 설정 프로필

### 무료 모드

개인 체험에 적합하며, 무료 소스의 자동 fallback에 의존합니다. 장점은 token이 필요 없다는 것이고, 단점은 업스트림 속도 제한이나 일시적인 인터페이스 변경을 더 쉽게 만난다는 것입니다.

```env
REALTIME_SOURCE_PRIORITY=tencent,akshare_sina,efinance,akshare_em
ENABLE_EASTMONEY_PATCH=true
```

### A주 안정 모드

종목 스크리닝, 일괄 분석을 자주 실행하거나 외부에 서비스를 제공하는 경우에 적합합니다. A주 / ETF 시세는 [TickPlus](http://www.tickplus.org/register?reg=5433cf922395)를 우선 추천하며, ETF 로테이션은 독립된 수정주가(前复权) 인스턴스를 사용합니다. Tushare는 일반 A주 일봉과 스냅샷의 안정성을 강화하는 데 사용됩니다. TickFlow는 일반 A주 일봉, 등록된 지수 고정 fallback, 실시간 시세 및 시장 지수 장 마감 리뷰를 강화할 수 있습니다(실시간 시세는 `REALTIME_SOURCE_PRIORITY`에 명시적으로 추가해야 함). 무료 소스는 계속 폴백으로 사용됩니다.

```env
TICKPLUS_API_KEY=your_tickplus_key
TUSHARE_TOKEN=your_tushare_token
# 선택: 지수 및 시장 지수 장 마감 리뷰 강화
# TICKFLOW_API_KEY=your_tickflow_key

REALTIME_SOURCE_PRIORITY=tickplus,tushare,tencent,akshare_sina,efinance,akshare_em
SNAPSHOT_SOURCE_PRIORITY=tushare,sina,efinance,akshare_em,em_datacenter

# 종목 스크리닝 런타임 기본값. 명시적으로 설정하면 사용자 값이 유지됩니다
DAILY_FETCH_RETRIES=3
DAILY_FETCH_MAX_WORKERS=1
```

주의: TickFlow 기능은 요금제 권한별로 계층화되어 있습니다. 권한이 부족하거나 요청이 실패하면 fail-open으로 기존 무료 소스로 폴백하므로, 이를 모든 시장 시세의 유일한 출처로 삼는 것은 권장하지 않습니다.

### 홍콩 주식 / 미국 주식 안정 모드

홍콩·미국 주식 포트폴리오, 보유 포지션 및 개별 종목 분석에 적합합니다. Longbridge를 설정하면 홍콩·미국 주식 경로에 우선 참여하며, YFinance, Finnhub, AlphaVantage가 폴백으로 사용됩니다.

```env
LONGBRIDGE_OAUTH_CLIENT_ID=your_client_id
LONGBRIDGE_OAUTH_TOKEN_CACHE_B64=your_token_cache_base64

FINNHUB_API_KEY=your_finnhub_key
ALPHAVANTAGE_API_KEY=your_alphavantage_key
```

여전히 Legacy Longbridge 자격 증명을 사용한다면 계속 설정할 수 있습니다:

```env
LONGBRIDGE_APP_KEY=your_app_key
LONGBRIDGE_APP_SECRET=your_app_secret
LONGBRIDGE_ACCESS_TOKEN=your_access_token
```

## 사용자에게 보이는 안내 권장 사항

외부와 소통할 때는 세 가지 상황을 구분하는 것을 권장합니다:

| 상황 | 권장 안내 |
| --- | --- |
| 단일 소스가 실패했지만 fallback이 성공 | 이번에는 강등된 데이터 소스를 사용했으며 분석은 계속 진행됩니다. 리포트에 실제로 성공한 소스가 표시됩니다. |
| 여러 소스가 실패했지만 캐시가 있음 | 실시간 소스를 사용할 수 없어 이번에는 마지막으로 성공한 캐시를 사용했습니다. 결론의 신뢰도가 낮아집니다. |
| 모든 소스가 실패하고 캐시도 없음 | 현재 데이터를 사용할 수 없으니 잠시 후 다시 시도하세요. 일반 A주 / ETF는 TickPlus를 먼저 확인하고 그다음 Tushare/TickFlow를 확인하세요. 등록된 지수는 Tencent/AkShare 연결성을 확인하거나 TickFlow를 설정하세요. 홍콩·미국 주식은 Longbridge를 확인하세요. |

일반 A주 일봉은 `cn` 건강 상태 네임스페이스를 사용하고, 등록된 지수 고정 체인은 독립된 `cn_index` 네임스페이스를 사용합니다. 어느 한 체인의 연속 실패가 다른 체인을 서킷 브레이크하지 않습니다. 지수 소스가 빈 결과를 반환하면 계속 fallback하고 진단을 기록하며, 네 소스가 모두 실패하면 빈 결과와 빈 출처를 반환합니다. 일반 종목은 기존의 최종 예외 의미를 유지합니다.

### 뉴스 측면 증거 누락 리포트 표시(구현됨)

리포트는 뉴스 검색이 **실행되지 않음**과 **실행 후 적중 0건**을 구분하여 각각 해당 안내를 렌더링합니다:

> ⚠️ 검색 채널이 설정되지 않아, 이번 분석에는 뉴스 측면 증거가 포함되지 않았습니다.

> ⚠️ 이번에는 사용 가능한 뉴스 데이터를 가져오지 못해, 아래 결론에는 뉴스 차원의 증거가 포함되지 않았습니다.

dashboard, brief, 개별 종목 및 일일 리포트의 네 가지 렌더링 경로와 이력 Markdown, 공유 이미지 및 Web
리포트 상세를 커버하며, 중국어, 영어, 한국어 리포트는 각각의 공시 문구를 사용합니다. 이 안내의 판정은 모델 출력과 독립적입니다:
LLM이 schema에 따라 `market_sentiment` / `hot_topics`를 작성했더라도 검색 적중이 0건이면 그대로 안내를 표시하여,
「모델이 생성한 심리 판단은 보여 주면서 뉴스 증거가 없다는 사실은 숨기는」 조합이 나타나지 않도록 합니다.

판정 근거는 `AnalysisResult.news_result_count`입니다:

| 값 | 의미 | 안내 여부 |
| --- | --- | --- |
| `None` | 검색 미실행(검색 채널 미설정) | **예**——이번 분석에 뉴스 측면 증거가 없음을 명확히 설명 |
| `0` | 검색은 실행했지만 적중 0건(검색 소스 속도 제한, 전체 실패 등) | **예** |
| `> 0` | 정상적으로 뉴스를 가져옴 | 아니오 |

새 기록은 이 세 가지 상태 값을 분석 결과와 함께 영속화하여 실시간 리포트와 이력 리포트의 일관성을 보장합니다. 이전 기록에
`news_result_count`가 저장되어 있지 않으면 해당 뉴스 검색 상태는 알 수 없음으로만 간주되며, 이력 표시는 그대로 유지되고 "검색 채널 미설정"으로 역추론하지 않습니다.

## 자금 흐름 데이터 경계

개별 종목 자금 흐름은 AkShare `stock_individual_fund_flow`에 종목 코드와 상하이·선전·베이징 시장을 명시적으로 전달하고, 유효한 날짜에 따라 최신 거래일을 선택하여 `主力净流入-净额`(위안)을 읽습니다. 순비율, 순위, 기본 종목 또는 다른 종목의 데이터를 대상 종목의 자금 흐름으로 취급하지 않습니다. 현재 일봉 인터페이스는 5일 / 10일 누적 금액을 제공하지 않으므로, 이 두 필드는 누락 상태로 유지됩니다.

업종 순위는 `stock_sector_fund_flow_rank`의 `今日主力净流入-净额`만 읽으며, 특정 업종의 개별 종목 상세 표로 강등하지 않습니다. 업종 금액의 누락 값과 양/음의 무한대 값은 필터링되고, 0과 음수 값은 유지됩니다. 모든 금액이 유효하지 않으면 빈 순위를 반환하지만, 이미 가져온 개별 종목 금액과 출처 체인은 유지됩니다. 개별 종목 소스가 실패해도 업종 순위는 반환될 수 있으며, 유효한 날짜나 유한한 금액이 없으면 개별 종목 자금 흐름을 성공으로 표시하지 않습니다. 위 경계는 [AkShare 공식 인터페이스 계약](https://akshare.akfamily.xyz/data/stock/stock.html)을 따릅니다. 이 절은 중국어 원문 주제 설명이며, 대응하는 영어 문서가 없습니다.

## 향후 가능한 제품화 강화

1. 데이터 소스 Doctor 페이지: 각 소스의 최근 성공 시간, 실패 원인, 서킷 브레이크 상태 및 다음 복구 탐지 시간을 표시합니다.
2. 원클릭 권장 설정: 시장 선택에 따라 `.env` 조각을 생성합니다. 예: "A주 안정 모드", "홍콩·미국 주식 안정 모드", "무료 모드".
3. 종목 스크리닝 상태 패널: snapshot/daily source health를 직접 표시하여 사용자가 Sina, Efinance, AkShare, Tushare 중 어디에 문제가 있는지 알 수 있게 합니다.
4. 일괄 작업 속도 제한 전략: 무료 소스에 대해 동시성을 자동으로 낮추고, 로컬 일봉 캐시를 우선 재사용하여 업스트림 속도 제한 발생을 줄입니다.
5. 선택적 상용 소스 연결: 기존 Tushare / TickFlow / Longbridge / Finnhub / AlphaVantage로도 요구를 충족할 수 없을 때에만 Twelve Data, Massive/Polygon, Nasdaq Data Link 등의 소스 추가를 고려합니다.

## 재무 요약 표 구조

Sina(新浪)는 현재 `营业总收入增长率`, `归属母公司净利润增长率`, `净资产收益率(ROE)`, `经营现金流量净额`도 사용합니다. 이 라벨들은 기존 정규 필드와 명확하게 매핑되며, 모호한 매칭으로 금액과 증가율을 섞어 쓰지 않습니다. 기존의 단위가 포함된 라벨도 계속 지원됩니다.

AkShare `stock_financial_abstract`는 "지표 행 + 보고 기간 열" 형태의 와이드 테이블을 반환합니다. 어댑터 계층은 최신 유효 보고 기간 열을 선택하고, 명확한 지표명으로 매출, 지배주주 순이익, 영업 현금 흐름, 전년 대비 증가율, ROE 및 매출총이익률을 읽습니다. 전년 대비 백분율을 금액 필드에 넣을 수 없으며, 누락 값은 누락 상태로 유지하고 보고 기간을 넘어 값을 보충하지 않습니다. 보고 날짜만 있거나 모든 지표가 비어 있으면 재무 데이터를 성공으로 표시하지 않습니다. 일반 행 테이블은 여전히 기존 파싱 경로를 따릅니다.

지표 별칭은 업스트림의 단위가 포함된 이름과 호환되며, `营业总收入(元)`, `归属净利润(元)`, `营业总收入同比增长(%)`, `归属净利润同比增长(%)`, `经营现金流量净额(元)`, `净资产收益率(加权)(%)`, `销售毛利率(%)`를 포함합니다. 여전히 전체 이름으로 정확히 매칭하여 금액, 백분율 및 기준이 다른 지표가 혼동되지 않도록 합니다.

인터페이스 형태는 [AkShare 공식 문서](https://akshare.akfamily.xyz/data/stock/stock.html)를 참고했습니다. 이 절은 중국어 원문 주제 설명이며, 대응하는 영어 문서가 없습니다.

## 펀더멘털 소요 시간 진단

펀더멘털 호출의 `duration_ms`는 이번 호출에서 실제로 대기한 밀리초 수를 나타내며, 단조 시계로 측정하고 성공, 예외, 대기 시간 초과 및 스레드 풀 거부를 모두 포함합니다. 이는 설정된 타임아웃 예산을 의미하지 않으며, 스레드 풀이 가득 차면 보통 빠르게 반환됩니다. 타임아웃은 현재 대기만 멈출 뿐 백그라운드 요청이 종료되었음을 증명하지 않으므로, 소요 시간이 예산과 같은지만으로 요청이 "멈췄다"고 판단할 수 없습니다. 이번 진단 수정은 스레드 슬롯과 취소 의미를 바꾸지 않습니다. 이 설명에는 대응하는 영어 주제 문서가 없습니다.

## 펀더멘털 타임아웃과 백그라운드 작업

펀더멘털 fetch 타임아웃은 이번 대기만 끝낼 뿐이며, Python 스레드 안의 서드파티 호출은 계속 실행될 수 있습니다. 각 관리자의 8개 백그라운드 슬롯은 실제 작업이 끝난 뒤에만 해제되므로, "timeout 반환"을 취소 성공으로 간주할 수 없습니다.

AkShare 재무 패키지, 자금 흐름, 룽후방(龙虎榜)의 세 가지 독립 작업에 대해서는, 첫 타임아웃 이후 해당 작업에 아직 백그라운드에서 실행 중인 타임아웃 작업이 있는 한, 현재 프로세스 내의 후속 요청(다른 종목, 새로 생성된 분석 관리자 포함)은 빠르게 `timeout: previous request still running`을 반환하며 같은 작업을 다시 시작하지 않습니다. 실제 작업이 성공하거나 예외로 종료되면 보호가 자동으로 해제됩니다. 같은 배치의 동시 실행 중 여러 작업이 이미 타임아웃되었다면 모두 종료되어야 합니다. 정상 호출의 동시성은 변하지 않으며, 실시간 밸류에이션, 섹터 다중 소스 fallback 및 기타 제공자의 경로는 이 보호 키의 영향을 받지 않습니다.

이는 중복 요청 억제이며, 백그라운드 취소나 프로세스 전체 스레드 상한이 아닙니다. 보호가 적용되기 전에 이미 동시에 진입한 요청은 중단되지 않으며, 보호 키에 연결되지 않은 작업은 여전히 기존의 관리자별 슬롯 제한을 받습니다. 어떤 작업이 영구적으로 멈추면 해당 작업은 현재 프로세스에서 계속 강등되지만 다른 작업은 계속 진행할 수 있습니다. 영구적으로 멈춘 서드파티 호출을 완전히 회수하려면 여전히 하위 네트워크 timeout 또는 별도로 설계된 프로세스 격리가 필요하며, 데스크톱 프리즈 패키지와 크로스 플랫폼 호환성도 검증해야 합니다. 보호는 프로세스 간에 공유되지 않고, 늦게 도착한 결과를 캐시하지 않으며, 기존 펀더멘털 캐시 TTL도 바꾸지 않습니다. 새로운 설정이나 API 필드는 추가되지 않았습니다. 이 절은 중국어 원문 주제 설명이며, 대응하는 영어 문서가 없습니다.

## 공식 자료

- Tushare: https://tushare.pro/document/2
- TickPlus(A주 / ETF 우선 추천): http://www.tickplus.org/register?reg=5433cf922395
- TickFlow: https://tickflow.org/
- AkShare: https://akshare.akfamily.xyz/
- Longbridge OpenAPI: https://open.longportapp.com/
- Finnhub API: https://finnhub.io/docs/api
- Alpha Vantage API: https://www.alphavantage.co/documentation/
