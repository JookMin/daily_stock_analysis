# 개별 종목 리서치 집계 API

이 문서는 Issue #2279의 백엔드 계약 단계를 설명합니다. 목표는 이후 `/stocks/:code` 워크벤치가 브라우저에서 시세, 이력, 리포트, 뉴스, 보유 포지션 및 모니터링 인터페이스를 동시에 조합하는 대신 단일 엔드포인트로 데이터를 사용하도록 하는 것입니다.

## 엔드포인트

`GET /api/v1/stocks/{stock_code}/profile?history_days=60`

엔드포인트는 먼저 입력을 canonical code로 통일합니다. 실시간 시세, 이력 및 리포트 체인은 canonical code를 사용합니다. 기존 진입점에서 별칭으로 저장되었을 수 있는 intelligence 및 monitor 레코드는 읽을 때 저장소의 기존 동등 코드 집합을 확장하고 ID로 중복을 제거합니다.

- A주: `SH600519`, `600519.SH` 등은 `600519`로 수렴합니다. 진입점에 이미 `SH` / `SZ` / `BJ`가 명시되어 있으면 이후 리포트, 뉴스 및 모니터링 별칭 확장에서도 해당 시장 식별자를 계속 유지합니다. 종목 인덱스에 같은 형태의 일본·한국 코드가 있더라도 숫자만으로 다른 시장으로 다시 추론하지 않습니다. 명시된 거래소와 코드 규칙이 충돌하면(예: `600519.SZ`) 400을 반환하며, 거래소를 떼어 내고 다른 종목을 조회하지 않습니다.
- 일본 주식: `7203.T`는 Yahoo canonical suffix를 유지하며 `market=jp`를 반환합니다.
- 한국 주식: `005930.KS`, `247540.KQ`는 Yahoo canonical suffix를 유지하며 `market=kr`를 반환합니다. 종목 인덱스로 유일하게 식별되는 기존 접미사 없는 코드도 해석된 한국 시장 식별자를 그대로 사용합니다. 캐시된 보유 포지션의 기존 접미사 없는 6자리 한국 주식은 market이 `kr`로 명확할 때 해석된 식별자와 프로필 suffix의 숫자 부분을 비교하며, market이 없는 A주 규칙으로 다시 해석하지 않습니다.
- 대만 주식: profile 진입점은 4–6자리 `.TW` / `.TWO` Yahoo suffix(6자리 ETF 포함)를 허용하며 `market=tw`를 반환합니다. 시장을 한정한 뉴스 조회는 기존 접미사 없는 숫자 scope와 호환되지만, `global` 조회는 이 모호한 별칭을 계속 제외합니다. 캐시된 보유 포지션에 `market=tw`가 명시되어 있으면 기존 접미사 없는 코드를 같은 시장의 숫자 부분으로 프로필과 매칭합니다.
- 홍콩 주식: `00700`, `00700.HK`, `HK00700`은 `HK00700`으로 수렴합니다. 캐시된 보유 포지션에 `market=hk`가 명시되어 있으면 `700` 같은 기존 짧은 형식도 0을 채워 식별자 비교에 참여합니다.
- 미국 주식 ticker는 접미사 없는 대문자 형식으로 통일됩니다. 예를 들어 `aapl`, `AAPL.US`는 모두 `AAPL`로 수렴하며, 저장된 데이터를 읽을 때는 여전히 접미사 없는 ticker와 `.US` 등 동등 별칭을 조회합니다.

응답에는 `quote`, `history`, `research`, `intelligence`, `portfolio`, `monitors` 6개의 독립 블록과 최상위 `evidence_quality` 요약이 포함됩니다. 각 블록의 `status`는 다음 값만 허용합니다.

| 상태 | 의미 |
| --- | --- |
| `fresh` | 이번 요청에서 사용 가능한 데이터를 성공적으로 가져왔습니다. 모든 외부 소스가 같은 시간대나 갱신 빈도를 가진다는 뜻은 아닙니다 |
| `partial` | 핵심 정보는 여전히 사용 가능하지만 명확한 제한이 있습니다. 예: 리포트 목록만 있고 상세가 없거나, 보유 포지션 관계가 캐시에서만 나온 경우 |
| `unavailable` | 이번에는 사용 가능한 데이터가 없습니다. 원인은 안정적인 `limitations` code로 반환되며, 원본 예외나 키를 노출하지 않습니다 |

선택 블록 중 하나가 실패해도 다른 블록이 사라지지 않습니다. 예를 들어 quote가 실패해도 과거 리포트, 구조화된 ResearchArtifact, symbol intelligence 및 모니터링 규칙은 계속 반환될 수 있습니다. 최신 리포트 상세가 실패하면 `research.recent_reports`는 유지되고, `structured_report`는 `null`이 되며 `latest_report_detail_unavailable`로 표시됩니다.

## 데이터 출처와 경계

- quote/history: `StockService`를 재사용하며, 새로운 데이터 수집기를 추가하지 않습니다.
- research: `HistoryService`와 #2291의 `ResearchArtifact` builder를 재사용합니다. 리포트 조회는 프로필 진입점에서 이미 해석한 market hint를 `HistoryService`의 후보 생성 계층으로 전달합니다. 힌트 없이 해석해도 현재 시장에 속한다고 확인할 수 있는 접미사 없는 숫자 별칭만 유지합니다. 예를 들어 `600519`는 A주의 기존 레코드와 계속 호환되고, `005930`은 한국 주식으로 유일하게 등록된 기존 리포트와 호환되지만, 한국 주식과 형태가 같은 명시적 A주 `SZ000660`은 접미사 없는 `000660`을 조회하지 않습니다. 일본·한국·대만 조회는 거래소 접미사와 같은 시장으로 확인된 기타 기존 숫자 코드를 유지하지만, 다른 시장의 이력 레코드와 일치할 수 있는 별칭은 확장하지 않습니다. 시장을 한정한 후 후보가 비어 있으면 필터 없는 조회로 퇴화하지 않고 바로 빈 페이지를 반환합니다. artifact는 이력 상세의 컨텍스트, raw result 및 독립 펀더멘털 스냅샷 fallback도 함께 재사용하여, 재무제표, 배당 및 시장 구조 관련 전용 근거와 그 source count를 보존합니다.
- service import 경계: `api.v1`의 router는 지연 export로 변경되었으므로, `StockProfileService -> ResearchArtifact schema`가 역으로 모든 API endpoints를 트리거하지 않습니다. CLI, 독립 스크립트 및 단위 테스트는 `api.app`을 먼저 import하지 않고도 profile service를 직접 import할 수 있습니다.
- intelligence: `IntelligenceService`의 symbol scope 조회를 재사용하며, canonical, 거래소 접두사/접미사, 홍콩 주식 접두사/접미사, 대소문자 혼용 및 일본·한국·대만 시장으로 한정된 접미사 없는 숫자 이력 별칭과 호환됩니다. 힌트 없이 현재 시장으로 해석할 수 없는 모호한 접미사 없는 코드는 `global` 조회에 포함되지 않습니다. 조회 별칭은 casefold identity로 중복을 제거하며, repository의 symbol-only 대소문자 무시 필터로 과거 대소문자 차이와 호환되어 중복 count/select를 방지합니다. 별칭/시장 조회 중 하나라도 실패하면 블록은 partial limitation을 유지하며, 나머지 조회가 성공했지만 비어 있더라도 뉴스가 없음이 확인된 것으로 잘못 보고하지 않습니다.
- portfolio: `PortfolioRepository.list_cached_position_identities()`만 읽으며, 각 캐시된 보유 포지션 자체의 market으로 기존 접미사 없는 코드를 해석합니다. market이 프로필 식별자와 일치할 때만 보유로 간주합니다. 개별 종목 페이지를 열기 위해 실시간 평가를 트리거하거나 snapshot을 쓰지 않으므로, 상태는 항상 `partial`이며 `cached_positions_only`를 포함합니다.
- monitors: `AlertService.list_rules()`를 재사용하여 대소문자를 구분하지 않는 symbol 필터로 페이지 단위 집계를 하고, canonical code 및 동등 이력 별칭의 `single_symbol` 규칙에서 중복을 제거합니다. 기존 알림 대상에는 독립적인 market 필드가 없으므로, 일본·한국·대만 프로필은 A주/홍콩 주식과 형태가 같을 수 있는 접미사 없는 숫자 별칭을 조회하지 않아 시장 간 규칙이 잘못 귀속되는 것을 방지합니다.

이 단계에서는 Web 라우트/페이지를 추가하지 않고, Home/Watchlist/Screening/Portfolio/Report 진입점을 연결하지 않으며, 캘린더 이벤트도 포함하지 않습니다. 이후 Web PR은 반드시 이 엔드포인트를 사용하여 블록별 상태를 각각 렌더링해야 하며, 다중 요청 기반 페이지 집계를 다시 도입해서는 안 됩니다. 캘린더 이벤트는 #2307 계약이 병합된 후 독립 블록으로 확장합니다.

## 롤백

이 PR을 Revert하면 profile schema, service, endpoint, 테스트 및 문서가 제거됩니다. 데이터베이스 마이그레이션, 설정 변경 또는 데이터 정리 단계는 없습니다.
