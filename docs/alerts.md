# 실시간 알림 센터

이 문서는 Issue #1202 알림 센터의 운영 기준선, 데이터 계약, 단계별 구현 범위 및 호환성 경계를 기록합니다.

## 현재 기준선

현재 런타임 알림은 `src/services/alert_worker.py`의 백그라운드 worker가 통합 스케줄링하며, 하위 규칙 평가는 `src/services/alert_service.py`와 `src/agent/events.py`의 EventMonitor 규칙 모델을 재사용합니다.

- 설정 진입점: `AGENT_EVENT_MONITOR_ENABLED`, `AGENT_EVENT_MONITOR_INTERVAL_MINUTES`, `AGENT_EVENT_ALERT_RULES_JSON`.
- 실행 진입점: `main.py`가 schedule 모드에서 `agent_event_monitor` 백그라운드 작업을 등록합니다. 백그라운드 worker는 매 회차 영속화된 active rules를 읽으며, legacy `AGENT_EVENT_ALERT_RULES_JSON`과의 호환도 계속 유지합니다.
- 통지 전송: 트리거 후 `NotificationService.send(..., route_type="alert")`를 재사용하며, 통지 게이트웨이의 alert 라우팅 설정을 계속 따릅니다.
- Web/System 설정 검증: `src/services/system_config_service.py`가 `AGENT_EVENT_ALERT_RULES_JSON`에 대해 JSON 및 규칙 의미 검증을 수행합니다.

현재 runtime은 세 종류의 규칙을 지원합니다:

| `alert_type` | 방향 필드 | 임계값 필드 | 현재 의미 |
| --- | --- | --- | --- |
| `price_cross` | `direction`: `above` / `below` | `price` | 실시간 가격이 고정 가격을 상향 또는 하향 돌파 |
| `price_change_percent` | `direction`: `up` / `down` | `change_pct` | 실시간 등락률이 지정 백분율에 도달 |
| `volume_spike` | - | `multiplier` | 최신 거래량이 최근 20일 평균 거래량의 지정 배수를 초과 |

`sentiment_shift`, `risk_flag`, `custom` 등의 유형은 향후 확장을 위한 자리표시일 뿐이며, 현재 런타임은 이 유형들을 실행 가능한 규칙으로 받아들이지 않습니다.

## Legacy 설정 호환

규칙 목록은 이제 읽기 전용 `rule_sources`를 반환합니다. `legacy_configured`는 검증을 통과한 환경 규칙 항목 수이고, `legacy_effective`는 활성화된 데이터베이스 규칙과 백그라운드 worker의 기존 로직에 따라 중복 제거한 뒤의 환경 규칙 수입니다. 이는 필터링하지 않은 설정 로딩 결과를 설명할 뿐, 폴링이 시작되었음을 의미하지 않습니다. 중복된 환경 항목은 전자에는 포함될 수 있지만 후자에는 한 번만 포함됩니다. 유효하지 않은 항목은 worker의 건너뛰기 규칙을 그대로 따릅니다.

출처 통계는 백그라운드 규칙 우선순위, 데이터베이스 및 전개 대상 수량 상한과 중복 제거 의미를 유지합니다. 보유 포지션 대상은 읽기 전용 원장 재생으로 가져오며, 실시간 시세를 조회하지 않고 보유 포지션 캐시, 배치 또는 일일 스냅샷을 다시 쓰지 않습니다. 같은 목록 요청 안에서 대상 범위와 계좌가 같은 규칙은 전개 결과를 재사용하여 중복 재생을 피합니다. 전개 실패도 한 번만 시도하며, 각 규칙은 여전히 독립적인 실패 페이로드와 수량 자리표시를 유지합니다. 캐시는 요청 간에 공유되지 않으므로, 새 요청은 여전히 최신 보유 포지션을 읽고 이전 실패를 재시도합니다. 목록 필터링, 페이지 이동 및 모니터링 스위치는 이 경계를 바꾸지 않습니다. 백그라운드 폴링과 규칙 시험 실행은 여전히 기존 시세 및 스냅샷 로딩 방식을 사용합니다.

Web은 유효한 환경 규칙을 감지하면 데이터베이스 목록이 비어 있거나 환경 규칙이 현재 모두 같은 조건의 활성화된 데이터베이스 규칙에 덮여 있더라도 항상 출처 안내를 표시합니다. 페이지에서의 삭제와 비활성화는 데이터베이스만 조작하며 환경 규칙을 수정하지 않습니다. 데이터베이스 규칙을 비활성화하거나 삭제하면 같은 조건의 환경 규칙이 다시 폴링에 참여할 수 있습니다. 환경 규칙을 중지하려면 실제 배포 설정에서 `AGENT_EVENT_ALERT_RULES_JSON`을 수정하고 설정을 다시 불러와야 합니다. 이번 변경은 설정을 자동 마이그레이션하지 않으며, 실행, 쿨다운 또는 푸시 의미도 바꾸지 않습니다.

시각적 회귀: `apps/dsa-web`에서 `npx playwright test --config playwright.fixture.config.ts`를 실행합니다(백엔드나 로그인 비밀번호 불필요). 통제된 API 응답을 사용해 데이터베이스 목록이 비어 있을 때의 데스크톱/좁은 화면 안내를 검수하고 `test-results/fixtures/**/alerts-sources-*.png`를 생성합니다. 이 테스트는 UI를 검증할 뿐 백엔드의 실제 설정 로딩 회귀 테스트를 대체하지 않습니다. 이 주제별 문서에는 영문 대응 버전이 없습니다.

`AGENT_EVENT_ALERT_RULES_JSON`은 legacy 런타임 규칙 출처로 계속 유지되며, 사용자의 기존 `.env` / Web 설정을 자동으로 마이그레이션, 삭제, 덮어쓰기 또는 수정하지 않습니다.

- 빈 문자열이나 빈 배열은 legacy 규칙이 설정되지 않았음을 의미합니다. schedule 모드는 여전히 백그라운드 worker를 등록하므로, 이후 API로 생성한 영속 active rules를 재시작 없이 평가할 수 있습니다.
- Web/System 설정 저장 시 엄격한 검증을 수행하며, JSON 무효, 필드 누락, 잘못된 방향, 잘못된 임계값 또는 unsupported rule type은 모두 설정 오류를 반환해야 합니다.
- 런타임 로딩 시에는 유효하지 않은 단일 규칙을 건너뛰고 나머지 유효한 규칙은 계속 동작하도록 허용하여, 단일 설정이 전체 schedule 프로세스를 망가뜨리지 않도록 합니다.
- 현재 worker는 프로세스 내 fingerprint를 사용해 지속적인 트리거 조건이 중복 푸시되는 것을 막습니다. 이는 알림 센터의 쿨다운 모델이 아니며, 프로세스 간 또는 재시작 후의 쿨다운 상태를 제공하지 않습니다.

## 데이터 계약

아래 계약은 이후 P1+ API, worker, Web 및 저장소 구현을 맞추기 위한 것입니다. P0는 필드와 의미 경계만 정의하며, 현재 이 영속 엔터티들이 이미 존재한다는 의미는 아닙니다.

### `alert_rule`

관리 가능한 알림 규칙.

| 필드 | 설명 |
| --- | --- |
| `id` | 규칙 ID. legacy JSON 규칙은 P0에서 영속 ID가 없음 |
| `name` | 사용자가 읽을 수 있는 이름. 제공되지 않으면 규칙 유형과 대상으로 생성 가능 |
| `target_scope` | 대상 범위. 예: single symbol, watchlist, portfolio, market |
| `target` | 대상 종목 또는 대상 참조. 예: 종목 코드, watchlist ID, portfolio ID |
| `alert_type` | 규칙 유형. P1 초기에는 `price_cross`, `price_change_percent`, `volume_spike`만 허용 |
| `parameters` | 규칙 파라미터. 예: `direction`, `price`, `change_pct`, `multiplier` |
| `severity` | 알림 등급. 예: info, warning, critical |
| `enabled` | 활성화 여부 |
| `cooldown_policy` | 쿨다운 정책. P0는 필드만 정의하며, 실행 의미는 P4에서 구현 |
| `notification_policy` | 통지 정책. 기본적으로 `NotificationService`의 alert 라우팅을 재사용 |
| `source` | 생성 출처. 예: legacy_env, web, api, import |
| `created_at` / `updated_at` | 생성 및 수정 시각 |

### `alert_trigger`

실제로 발생했거나 기록 가능한 한 번의 규칙 트리거.

| 필드 | 설명 |
| --- | --- |
| `id` | 트리거 레코드 ID |
| `rule_id` | 대응 규칙 ID. legacy env 규칙은 임시 참조를 기록할 수 있음 |
| `target` | 실제 트리거 대상 |
| `observed_value` | 관측값. 예: 현재가, 등락률, 거래량 배수 |
| `threshold` | 트리거 임계값 |
| `reason` | 읽을 수 있는 트리거 원인 |
| `data_source` | 데이터 소스 또는 provider |
| `data_timestamp` | 데이터 시각. 없을 때 현재 시각으로 위조해서는 안 됨 |
| `triggered_at` | 트리거 시각 |
| `status` | 트리거 상태. 예: triggered, skipped, degraded, failed |
| `diagnostics` | 마스킹된 진단 정보 |

### `alert_notification`

한 번의 트리거에 대응하는 통지 시도.

| 필드 | 설명 |
| --- | --- |
| `id` | 통지 시도 ID |
| `trigger_id` | 대응 트리거 레코드 ID |
| `channel` | 통지 채널 |
| `attempt` | 몇 번째 시도인지 |
| `success` | 성공 여부 |
| `error_code` | 구조화된 오류 코드 |
| `retryable` | 재시도 권장 여부 |
| `latency_ms` | 소요 시간 |
| `diagnostics` | 마스킹된 발송 진단. token, 전체 webhook URL, 이메일 비밀번호 또는 bot secret을 포함해서는 안 됨 |
| `created_at` | 시도 시각 |

### `alert_cooldown`

규칙 또는 대상 차원의 쿨다운 상태.

| 필드 | 설명 |
| --- | --- |
| `rule_id` | 대응 규칙 ID |
| `target` | 쿨다운 대상 |
| `severity` | 선택적 등급 차원 |
| `last_triggered_at` | 최근 트리거 시각 |
| `cooldown_until` | 쿨다운 종료 시각 |
| `reason` | 쿨다운 원인 |
| `state` | 현재 상태. 예: active, expired |
| `updated_at` | 수정 시각 |

## 저장 방안 평가

현재 저장소에는 이미 SQLite 저장 계층과 repository/service 계층 구조가 있습니다:

- `src/storage.py`는 SQLite 연결, SQLAlchemy ORM 모델 및 `DatabaseManager`를 관리합니다.
- `src/repositories/`에는 `PortfolioRepository` 같은 데이터 접근 계층이 있습니다.
- `src/services/`에는 `PortfolioService`, `PortfolioRiskService` 같은 비즈니스 서비스 계층이 있습니다.
- 기본 데이터베이스 경로는 기존 설정을 따르며, 보통 `data/stock_analysis.db`에 위치합니다.

P1/P2에서 알림 영속화를 구현할 때는 위 패턴을 우선 재사용할 것을 권장합니다. storage 계층에서 alert ORM 모델을 정의하고, repository 계층에서 CRUD와 조회를 캡슐화하며, service 계층에서 규칙 검증, 평가 상태, 통지 결과 및 쿨다운 의미를 처리합니다. P0는 새 테이블을 만들지 않으며 기존 데이터베이스를 바꾸지 않습니다.

이후 PR에서 schema 변경이 필요하면 다음을 함께 제시해야 합니다:

- 멱등 초기화: 반복 시작하거나 초기화를 반복 실행해도 기존 데이터를 망가뜨려서는 안 됩니다.
- 하위 호환: 알림 센터를 설정하지 않았을 때 일일 분석, 종목 문답, 통지, 시장 장 마감 리뷰 및 보유 포지션 기능에 영향을 주지 않아야 합니다.
- 롤백 설명: 최소 롤백 방식에는 최소한 PR revert가 포함되어야 합니다. 새 테이블이나 인덱스를 생성했다면 데이터를 유지할지, 어떻게 수동으로 정리할지 설명해야 합니다.
- 데이터 마이그레이션 경계: 사용자가 명시적으로 가져오기 작업을 실행하지 않는 한, `AGENT_EVENT_ALERT_RULES_JSON`을 자동으로 마이그레이션, 삭제 또는 덮어써서는 안 됩니다.

## P1 Alert API MVP

P1은 백엔드 Alert API와 schema를 추가하여 알림 센터의 최소 API 계약을 확정하며, Web 페이지나 백그라운드 worker에는 연결하지 않습니다.

- 새 API 파일: `api/v1/endpoints/alerts.py`.
- 새 schema 파일: `api/v1/schemas/alerts.py`.
- API 범위:
  - `GET /api/v1/alerts/rules`
  - `POST /api/v1/alerts/rules`
  - `GET /api/v1/alerts/rules/{rule_id}`
  - `PATCH /api/v1/alerts/rules/{rule_id}`
  - `DELETE /api/v1/alerts/rules/{rule_id}`
  - `POST /api/v1/alerts/rules/{rule_id}/enable`
  - `POST /api/v1/alerts/rules/{rule_id}/disable`
  - `POST /api/v1/alerts/rules/{rule_id}/test`
  - `GET /api/v1/alerts/triggers`
  - `GET /api/v1/alerts/notifications`
- 초판 규칙은 여전히 `price_cross`, `price_change_percent`, `volume_spike`만 지원합니다. `sentiment_shift`, `risk_flag`, `custom` 등 향후 유형은 구조화된 unsupported 오류를 반환합니다.
- `test` 인터페이스는 일회성 dry-run 평가만 수행하며, 통지를 보내지 않고 실제 트리거 레코드나 통지 attempt를 기록하지 않습니다.
- `cooldown_policy` / `notification_policy`는 P1에서 예약 필드일 뿐입니다. API는 이러한 opaque 설정을 저장하고 반환할 수 있지만, 쿨다운이나 사용자 정의 통지 의미를 실행하지 않습니다.
- API 응답은 반드시 마스킹되어야 하며, token, 전체 webhook URL, 이메일 비밀번호, cookie, bot secret을 그대로 돌려주지 않습니다.
- `AGENT_EVENT_ALERT_RULES_JSON`은 legacy 설정 진입점으로 계속 유지됩니다. P1은 legacy 설정을 자동으로 마이그레이션, 삭제, 덮어쓰기 또는 수정하지 않습니다.

P1에서 하지 않는 것:

- Web 알림 센터 페이지, 라우트 또는 사이드바 진입점을 추가하지 않습니다.
- schedule worker가 영속 active rules를 불러오게 하지 않으며, 영속 규칙과 legacy JSON의 병합/중복 제거도 구현하지 않습니다.
- 실제 `alert_trigger` / `alert_notification` 기록을 구현하지 않습니다. P1은 조회 인터페이스와 테이블 구조만 제공합니다.
- `alert_cooldown` 실행 의미를 구현하지 않습니다.
- MACD, KDJ, CCI, RSI, 보유 포지션 리스크 또는 Market Light 알림 규칙을 구현하지 않습니다.

## P2 알림 평가 Worker

P2는 schedule 런타임을 시작 시 legacy `EventMonitor`를 한 번 구축하는 방식에서, 매 회차 백그라운드 worker가 영속 active rules와 legacy JSON 규칙을 평가하는 방식으로 전환합니다.

- `AGENT_EVENT_MONITOR_ENABLED`는 계속 전체 스위치로 쓰이며, 백그라운드 작업 이름은 `agent_event_monitor`로 유지됩니다.
- worker는 매 회차 DB에서 `enabled=true`인 `alert_rules`를 읽고 `AGENT_EVENT_ALERT_RULES_JSON`을 다시 파싱합니다. 새로 추가한 API 규칙은 schedule 프로세스를 재시작할 필요가 없습니다.
- DB 규칙과 legacy 규칙은 `target_scope + target + alert_type + canonical(parameters)` 기준으로 중복 제거하며, 충돌 시 DB 규칙이 우선합니다. legacy 설정은 자동으로 마이그레이션, 삭제 또는 수정되지 않습니다.
- 각 규칙은 독립적으로 평가되며, 단일 규칙의 실패는 `failed` 평가 상태만 기록하고 같은 회차의 다른 규칙이나 주 분석 흐름에 영향을 주지 않습니다.
- `alert_triggers`는 P2에서 최소 평가 이력을 기록하는 데 사용됩니다: `triggered`, `skipped`, `degraded`, `failed`. 정상적인 `not_triggered`는 이력에 기록하지 않아 폴링이 테이블을 채우는 것을 방지합니다.
- 실시간 시세 누락, 필드 누락 또는 평가할 수 없는 상황은 `skipped`로 기록하고, 일봉 데이터를 사용할 수 없거나 구조가 불완전하면 `degraded`로 기록합니다. 진단 정보는 마스킹됩니다.
- 트리거 후에는 여전히 `NotificationService.send(..., route_type="alert")`를 호출합니다. 프로세스 내 fingerprint는 지속 트리거 조건의 중복 푸시만 막을 뿐, `cooldown_policy`를 실행하지 않습니다.

P2에서 하지 않는 것:

- Web 알림 센터 페이지, 라우트 또는 사이드바 진입점을 추가하지 않습니다.
- `alert_notifications`를 기록하지 않으며, per-channel notification attempt도 기록하지 않습니다.
- `alert_cooldown`, `cooldown_policy` 또는 `notification_policy` 실행 의미를 구현하지 않습니다.
- MACD, KDJ, CCI, RSI, 보유 포지션 리스크 또는 Market Light 알림 규칙을 구현하지 않습니다.

## P3 Web 알림 센터 MVP

P3는 WebUI에 `/alerts` 알림 센터 진입점을 추가하여, 사용자가 legacy JSON을 직접 편집하지 않고도 현재 세 종류의 런타임 규칙을 관리할 수 있도록 합니다.

- 사이드바에 "알림" 진입점이 추가되며, 페이지는 규칙 목록, 페이지 나누기, 활성/비활성 필터 및 규칙 유형 필터를 지원합니다.
- 규칙 생성 폼은 `single_symbol` 대상 범위와 현재 실행 가능한 세 종류의 규칙만 지원합니다:
  - `price_cross`: `direction`은 `above` / `below`이며, `price`를 입력합니다.
  - `price_change_percent`: `direction`은 `up` / `down`이며, `change_pct`를 입력합니다.
  - `volume_spike`: `multiplier`를 입력합니다.
- 규칙 조작은 활성화, 비활성화, 삭제 및 일회성 dry-run 테스트를 지원합니다.
- 규칙을 생성, 활성화, 비활성화 또는 삭제하는 동안 필터나 페이지를 전환하면, 작업 완료 후의 목록 새로 고침은 현재 필터 조건을 사용합니다. 생성에 성공하면 여전히 현재 필터 기준의 첫 페이지로 돌아갑니다.
- dry-run 테스트는 `AlertRuleTestResponse`에 선언된 필드만 표시합니다: 규칙 ID, 상태, 트리거 여부, 관측값 및 메시지. `threshold`, `data_source`, `data_timestamp` 등의 확장 진단 필드는 백엔드 schema가 명시적으로 노출한 뒤에 표시해야 합니다.
- 트리거 이력은 P2 worker가 이미 기록한 `triggered`, `skipped`, `degraded`, `failed` 레코드를 표시합니다. 정상적인 `not_triggered`는 여전히 이력에 기록되지 않습니다.
- 통지 시도 영역은 기존 `GET /api/v1/alerts/notifications`만 조회합니다. P2 런타임이 per-channel notification attempt를 기록하지 않으므로, 현재는 보통 "暂无通知尝试记录"(통지 시도 기록 없음) 빈 상태가 표시되며, 트리거 상태를 통지 전송 결과로 추론하지 않습니다.
- Web 페이지는 `AGENT_EVENT_ALERT_RULES_JSON` 편집 진입점을 노출하지 않으며, legacy 설정을 자동으로 마이그레이션, 삭제 또는 수정하지 않습니다.

P3에서 하지 않는 것:

- 백엔드 API, schema, storage 또는 worker 동작을 추가하거나 수정하지 않습니다.
- 규칙 편집, target/source 고급 필터, watchlist/portfolio 대상, 기술 지표 규칙 또는 Market Light 연동을 구현하지 않습니다.
- `cooldown_policy` / `notification_policy`를 실행하지 않으며, `alert_notifications`를 기록하지 않습니다.

## P4 통지 결과와 영속 쿨다운

P4는 실제 알림 트리거가 장애 분석 가능한 통지 결과를 갖추도록 하고, Alert API로 생성한 영속 규칙이 재시작 후에도 유지되는 비즈니스 쿨다운 상태를 갖추도록 합니다.

- DB 영속 규칙의 `triggered` 이력은 `rule_id + target + data_source + data_timestamp` 기준으로 같은 데이터 포인트를 중복 제거합니다. 같은 트리거 이벤트는 가장 이른 `alert_triggers` 한 건만 남기며, 반복 폴링 적중은 기존 트리거 레코드를 재사용합니다. `data_timestamp`가 없으면 같은 출처임을 증명할 수 없는 데이터 포인트를 잘못 병합하지 않도록 중복 제거를 하지 않습니다. 이후 쿨다운이나 통지 노이즈 억제로 억제되더라도, `alert_notifications`에 대응하는 통지 시도나 synthetic 억제 상태를 계속 기록합니다.
- `alert_notifications`는 `channel`, `success`, `error_code`, `retryable`, `latency_ms` 및 마스킹된 `diagnostics`를 포함한 실제 per-channel notification attempt를 기록합니다.
- 채널 발송이 아닌 상태는 synthetic channel로 기록합니다:
  - `__cooldown__`: 알림 비즈니스 쿨다운 억제, `error_code="cooldown_active"`.
  - `__cooldown_read_failed__`: 영속 쿨다운 상태 읽기에 실패한 뒤 worker 프로세스 내에서 임시로 대체 억제, `error_code="cooldown_read_failed"`.
  - `__noise_suppressed__`: 통지 인프라 노이즈 억제, `error_code="noise_suppressed"`.
  - `__no_channel__`: alert 라우팅이 사용 가능한 통지 채널에 하나도 매칭되지 않음.
  - `__dispatch__`: 통지 스케줄링 수준의 fallback 또는 예외.
- cooldown 계층:
  - DB 영속 규칙의 정상 경로는 `alert_cooldowns`를 알림 비즈니스 쿨다운으로 사용하며, 더 이상 worker 프로세스 내 fingerprint가 결정하지 않습니다. 영속 쿨다운 상태 읽기에 실패한 경우에만 임시로 프로세스 내 fingerprint를 사용해, DB 이상 기간 동안 같은 규칙이 매 회차 중복 푸시되는 것을 방지합니다.
  - legacy `AGENT_EVENT_ALERT_RULES_JSON` 규칙은 계속 worker 프로세스 내 fingerprint를 사용하며, `alert_cooldowns`를 기록하지 않습니다.
  - `notification_noise.py`는 여전히 통지 인프라 계층의 전역 안전망입니다. 이는 알림 비즈니스 cooldown이 아니며, 이에 의해 억제되더라도 `alert_cooldowns`를 기록하거나 연장하지 않습니다.
- DB 규칙의 `cooldown_policy.cooldown_seconds`는 음수가 아닌 정수로 정규화됩니다. 없으면 기본 24시간 비즈니스 쿨다운을 사용하며, `0`은 DB 비즈니스 쿨다운을 끈다는 의미입니다.
- `GET /api/v1/alerts/rules`는 읽기 전용 `last_triggered_at` / `cooldown_until` / `cooldown_active` 요약을 반환합니다. `cooldown_active`는 백엔드가 같은 쿨다운 시간 의미로 계산하며, Web은 브라우저 로컬에서 naive ISO 문자열을 파싱해 상태를 추론하지 않습니다.
- Web 알림 센터는 쿨다운 상태와 통지 결과를 읽기 전용으로 표시하며, cooldown policy 편집 폼은 제공하지 않습니다.

P4에서 하지 않는 것:

- 기술 지표, 보유 포지션, 관심 종목, portfolio, watchlist 또는 Market Light 알림 규칙을 추가하지 않습니다.
- target-level 규칙 간 병합 쿨다운을 구현하지 않습니다. 대상 수준 병합은 보유 포지션/시장 연동 단계로 미룹니다.
- 통지 채널 게이트웨이를 다시 작성하지 않습니다. `NotificationService.send()`는 계속 불리언 반환 호환성을 유지하며, 구조화된 결과는 새로 추가된 호환 인터페이스로 제공합니다.
- legacy `AGENT_EVENT_ALERT_RULES_JSON`을 자동으로 마이그레이션, 삭제 또는 수정하지 않습니다.

## P5 기술 지표 규칙

P5는 기존 Alert API, Web 알림 센터 및 `src/services/alert_worker.py` 평가 경로에 일봉 기술 지표 규칙을 추가합니다. 규칙은 여전히 `alert_rules`에 기록되며, 트리거, 강등, 실패, 통지 결과 및 영속 쿨다운은 P2-P4의 `alert_triggers`, `alert_notifications`, `alert_cooldowns` 의미를 계속 재사용합니다.

P5가 지원하는 `alert_type`과 `parameters`:

| alert_type | parameters | 트리거 의미 |
| --- | --- | --- |
| `ma_price_cross` | `direction=above|below`, `window` 기본값 `20`, 정수 `[2,250]` | close가 MA(window)를 엣지 기준으로 상향/하향 돌파 |
| `rsi_threshold` | `direction=above|below`, `period` 기본값 `12`, 정수 `[2,250]`, `threshold` 필수이며 `0..100` | RSI가 임계값을 엣지 기준으로 상향/하향 돌파 |
| `macd_cross` | `direction=bullish_cross|bearish_cross`, `fast_period=12`, `slow_period=26`, `signal_period=9`, 모두 `[2,250]`이며 `fast_period < slow_period` | DIF/DEA 엣지 골든크로스/데드크로스 |
| `kdj_cross` | `direction=bullish_cross|bearish_cross`, `period=9`, `k_period=3`, `d_period=3`, 모두 `[2,250]` | K/D 엣지 골든크로스/데드크로스 |
| `cci_threshold` | `direction=above|below`, `period` 기본값 `14`, 정수 `[2,250]`, `threshold` 필수이며 유한한 숫자 | CCI가 임계값을 엣지 기준으로 상향/하향 돌파 |

평가 규칙:

- 초판은 일봉 close를 일괄 사용하며, 분봉은 다루지 않습니다.
- 엣지 트리거는 가장 최근의 마감된 일봉 두 개만 비교합니다. 엣지가 아니지만 현재 level이 이미 임계값을 충족한 경우에도 `not_triggered`를 반환하여, 규칙 생성 첫날 과거 상태를 새 트리거로 잘못 보고하지 않도록 합니다.
- 엣지 트리거에는 직전 봉이 임계값이나 0축과 정확히 같은 경우도 포함됩니다. `above` / `bullish_cross`는 `prev <= threshold < current`를, `below` / `bearish_cross`는 `prev >= threshold > current`를 사용합니다.
- partial bar는 서버 로컬 시간대 휴리스틱만 사용합니다. 현재 로컬 시각이 16:00 이전이면, 마지막 행의 날짜가 로컬 오늘과 같거나 날짜를 판정할 수 없는 경우 모두 보수적으로 버립니다. A주, 홍콩 주식, 미국 주식의 시장 시간대나 거래일 캘린더는 구분하지 않습니다. Issue #1386 P0의 시장 단계 기준선은 아직 기술 지표 규칙에 연결하지 않으며, 알림 partial bar의 정확한 판정은 이후 단계로 미룹니다.
- `src/services/alert_indicators.py`는 OHLCV를 자체적으로 정규화하고 MA, RSI, MACD, KDJ, CCI를 계산하며, fetcher가 미리 계산한 MA5/MA10/MA20에 의존하지 않습니다.
- RSI는 공유 `src/utils/rsi.py`(`wilder_rsi`, `fin-primitives` 기반, TA-Lib과 일치)를 사용합니다. `avg_gain` / `avg_loss`는 먼저 처음 `period`개 등락폭의 단순 평균으로 시작하고, 이후 Wilder's SMMA로 재귀 계산하며(`alpha=1/period`, 즉 `avg = (avg * (period - 1) + 현재값) / period`), rolling SMA는 사용하지 않습니다. 알림 돌파 판단은 `fill_warmup=False`를 사용하며, 워밍업 기간은 NaN으로 돌파 판단에 참여하지 않습니다.
- MACD는 `EMA(fast_period) - EMA(slow_period)`로 DIF를 구하고, DEA는 DIF의 `EMA(signal_period)`입니다. 골든크로스/데드크로스는 DIF-DEA가 0을 엣지 기준으로 돌파하는지 비교합니다.
- KDJ는 최근 `period`일의 최고/최저가로 RSV를 계산하고, `alpha=1/k_period`, `alpha=1/d_period`의 EMA로 K/D를 구합니다. 골든크로스/데드크로스는 K-D가 0을 엣지 기준으로 돌파하는지 비교합니다.
- CCI는 대표 가격 `(high + low + close) / 3`을 사용하며, `period`일 평균과 평균 절대 편차로 `(TP - MA(TP)) / (0.015 * mean_deviation)`을 계산합니다.
- `compute_required_bars(alert_type, params)`는 최소 유효 closed bars를 정의합니다: MA=`window+1`, RSI=`period+2`(첫 유효 RSI에는 period개의 등락폭이 필요하고, 돌파를 판단하려면 실제 값 두 개가 있어야 하므로 한 봉이 더 필요), MACD=`slow_period+signal_period+1`, KDJ=`period+k_period+d_period+1`, CCI=`period+1`.
- 수집 일수는 `requested_days = min(max(required_bars * 3, required_bars + 30), 365)`를 사용합니다. API는 `required_bars > 365`인 조합 주기를 거부하여 영구적으로 표본이 부족한 규칙이 생성되지 않도록 합니다. 같은 worker 회차는 `(stock_code, requested_days)` 기준으로 일봉 데이터를 캐시하며, 회차가 끝나면 해제합니다.
- 데이터 누락, 열 누락 또는 유효 표본이 `required_bars`보다 적으면 `degraded`로 기록합니다. 데이터 소스 예외는 `volume_spike` 의미를 그대로 따라 `evaluation_error` / `failed`를 반환하며, 통지를 보내지 않습니다.

호환성 경계:

- `AGENT_EVENT_ALERT_RULES_JSON`은 여전히 legacy JSON 경로로, `price_cross`, `price_change_percent`, `volume_spike` 세 종류의 규칙만 지원합니다. P5 기술 지표는 Alert API / Web으로만 생성합니다.
- `src/agent/events.py`의 legacy `AlertType`이나 `_RUNTIME_SUPPORTED_ALERT_TYPES`를 확장하지 않습니다.
- P5 생성/수정 파라미터 오류는 기존 Alert API 오류 계약을 따릅니다: HTTP 400 + `validation_error`. unsupported 유형은 HTTP 400 + `unsupported_alert_type`을 반환합니다.
- Web 알림 센터는 기존 생성 폼, 목록 표시, 유형 필터 및 dry-run 테스트만 확장하며, 규칙 편집기는 추가하지 않습니다. dry-run 테스트는 트리거 이력을 기록하지 않으며, API 응답은 여전히 `triggered` / `not_triggered` / `evaluation_error` 세 상태를 따릅니다. worker가 기록한 `degraded` 상태는 트리거 이력에서 확인합니다.
- P5 PR을 롤백하면 데이터베이스에 이미 생성된 기술 지표 규칙 레코드는 유지됩니다. 이전 코드는 worker 로딩 단계에서 unsupported `alert_type`을 만나면 skip하므로, legacy 세 종류 규칙의 실행에는 영향을 주지 않습니다. 정리가 필요하면 메인테이너 확인 후 관련 `alert_rules` 레코드를 수동으로 삭제해야 합니다.

P5에서 하지 않는 것:

- MACD 히스토그램 확대/축소를 지원하지 않습니다.
- KDJ 과매수/과매도 구간 규칙을 지원하지 않습니다.
- MA와 MA의 이중 이동평균선 교차를 지원하지 않습니다.
- 분봉, 시장 캘린더 정밀 판정 또는 다중 시장 시간대의 정밀 partial bar를 지원하지 않습니다.
- legacy `AGENT_EVENT_ALERT_RULES_JSON` 기술 지표 규칙을 지원하지 않습니다.
- DSL, 규칙 엔진, 새 데이터베이스 테이블 또는 분석 리포트 pipeline 내부의 기술 지표 규칙 엔진을 도입하지 않습니다.

## P6 보유 포지션 및 관심 종목 연동

P6는 기존 Alert API, Web 알림 센터 및 `src/services/alert_worker.py` 평가 경로에 `watchlist`, `portfolio_holdings`, `portfolio_account` 세 종류의 대상 범위를 추가합니다. 규칙은 여전히 `alert_rules`에 기록되며, 트리거, 강등, 실패, 통지 결과 및 영속 쿨다운은 P2-P4의 `alert_triggers`, `alert_notifications`, `alert_cooldowns` 의미를 계속 재사용하고, 테이블이나 마이그레이션을 추가하지 않습니다.

### P6 scope/type 매트릭스

| `target_scope` | `target` | 허용되는 `alert_type` | 평가 방식 |
| --- | --- | --- | --- |
| `single_symbol` | 종목 코드 | P1 세 종류 가격/거래량 규칙 + P5 기술 지표 | 단일 규칙 단일 종목 |
| `watchlist` | `default` | P1 세 종류 가격/거래량 규칙 + P5 기술 지표 | 매 회차 현재 `STOCK_LIST`를 새로 읽어 종목 코드별로 전개 |
| `portfolio_holdings` | `all` 또는 active account ID | P1 세 종류 가격/거래량 규칙 + P5 기술 지표 | 보유 포지션 snapshot의 0이 아닌 보유 종목에서 symbol을 전개하고 symbol 기준으로 중복 제거 |
| `portfolio_account` | `all` 또는 active account ID | `portfolio_stop_loss`, `portfolio_concentration`, `portfolio_drawdown`, `portfolio_price_stale` | 계좌 수준 리스크 평가이며 단일 종목으로 전개하지 않음 |

규칙을 생성/수정할 때 `watchlist` / `portfolio_holdings`는 상위 `target`을 종목 코드로 검증하지 않습니다. `portfolio_account`는 price/volume/기술 지표 유형을 금지합니다. `portfolio_holdings`와 `portfolio_account`는 `target=<id>`일 때 계좌가 존재하고 active인지 검증하며, 존재하지 않으면 HTTP 400 + `validation_error`를 반환합니다. legacy `AGENT_EVENT_ALERT_RULES_JSON`은 watchlist, portfolio 또는 기술 지표 확장을 지원하지 않으며, 계속 `single_symbol`의 `price_cross`, `price_change_percent`, `volume_spike`만 지원합니다.

### Target Identity Contract

P6는 표시 가능한 대상과 영속 가능한 대상을 분리합니다:

| 상황 | `effective_target` | `display_target` |
| --- | --- | --- |
| `single_symbol` | `<symbol>` | `<symbol>` |
| `watchlist` 전개 하위 대상 | `<symbol>` | `自选股 - <symbol>` |
| `portfolio_holdings` 전개 하위 대상 | `<symbol>` | `持仓 - <symbol>` |
| `portfolio_account target=all` | `account:all` | `全部账户` |
| `portfolio_account target=<id>` | `account:<id>` | `账户 <id>` |

- `alert_triggers.target`, `alert_cooldowns.target`, P4 `rule_id + target + data_source + data_timestamp` 중복 제거는 모두 `effective_target`을 사용합니다.
- `RuntimeAlertRule.key`는 전개된 하위 대상에 대해 `{parent_key}|{effective_target}`을 사용하여, DB cooldown 읽기 실패 시의 프로세스 내 fallback이 같은 상위 규칙 아래의 서로 다른 하위 대상을 서로 suppress하지 않도록 합니다.
- `display_target`은 `alert_triggers.target`에 기록하지 않으며, 통지 제목, dry-run `target_results` 및 Web 표시에만 사용합니다.
- P6는 규칙 간 같은 종목에 대한 통지 병합을 하지 않습니다. 같은 종목이 watchlist 하위 규칙과 독립 `single_symbol` 규칙에 동시에 적중하면 규칙별로 독립적으로 기록하고 통지합니다.

### Dry-run 집계

- `POST /api/v1/alerts/rules/{rule_id}/test`는 일괄 규칙에 대해 집계 필드를 반환합니다: `evaluated_count`, `triggered_count`, `degraded_count`, `skipped_count`, `target_results`.
- 전개 대상의 soft cap은 100입니다. dry-run에서 soft cap을 넘는 대상은 `degraded` 집계 결과로 기록하고 로그를 남깁니다. worker 런타임은 앞의 100개 전개 대상만 평가하고 warning을 기록하며, overflow 자체에 대해서는 `alert_triggers` 이력을 기록하지 않습니다.
- dry-run은 제한된 동시성으로 평가하며, 단일 대상 타임아웃은 10초, 전체 평가 타임아웃은 30초입니다. 완료되지 않은 대상은 `skipped`로 기록합니다.
- 어느 한 대상이라도 triggered이면 최상위 `status=triggered`입니다. 트리거는 없지만 성공한 평가, skipped 또는 degraded가 있으면 최상위 `status=not_triggered`입니다. 전개할 수 없거나 모두 실패했을 때만 `evaluation_error`를 반환합니다.
- 빈 watchlist / 빈 holdings: dry-run은 `not_triggered`를 반환하고 `target_results`에 `record_status=skipped`를 제공합니다. worker는 `skipped` 이력을 기록합니다.
- `degraded_count`는 모든 전개 평가 결과 중 `record_status=degraded`인 항목을 집계합니다. `target_results`는 앞의 20건만 표시하며, triggered 우선, 그다음 degraded/failed, 그다음 target 순으로 정렬합니다.

### 보유 포지션 리스크 규칙

| `alert_type` | 파라미터 | 관측값 | 트리거 의미 |
| --- | --- | --- | --- |
| `portfolio_stop_loss` | `mode=near|breach`, 기본값 `near` | 영향을 받는 종목의 최대 `loss_pct` | `near`는 `stop_loss.near_alert`를 사용하고, `breach`는 `is_triggered=true`인 items만 집계. 계좌당 회차마다 최대 한 건의 trigger |
| `portfolio_concentration` | - | `concentration.top_weight_pct` | `top_weight_pct >= portfolio_risk_concentration_alert_pct` |
| `portfolio_drawdown` | - | `drawdown.max_drawdown_pct` | `PortfolioRiskService`의 `drawdown.alert`를 재사용. `current_drawdown_pct`는 diagnostics에 기록 |
| `portfolio_price_stale` | - | stale/missing 가격 보유 종목 수 | 어느 position이든 `price_stale=true` 또는 `price_available=false` |

portfolio diagnostics에는 `account_id`(또는 `all`), `currency`, `as_of`, `price_stale`, `fx_stale`, `data_available`, `top_affected_symbols`가 반드시 포함됩니다. `portfolio_stop_loss`, `portfolio_concentration`, `portfolio_drawdown`은 `PortfolioRiskService.get_risk_report()`를 재사용하고, `portfolio_price_stale`은 `PortfolioService.get_portfolio_snapshot()`의 position price metadata를 재사용합니다.

### Web과 cooldown 요약

- Web 생성 폼에 대상 범위 선택이 추가됩니다. `watchlist` / `portfolio_holdings`는 price/volume/P5 기술 지표 유형만 표시하고, `portfolio_account`는 네 종류의 portfolio 리스크 유형만 표시합니다.
- `portfolio_holdings` / `portfolio_account`에서 계좌 목록 로딩에 실패하면 폼은 `all` 옵션을 유지하고 오류를 표시합니다.
- 규칙 목록의 `cooldown_active`는 `single_symbol`과 `portfolio_account`에 대해서는 정확합니다. `watchlist` / `portfolio_holdings`는 상위 규칙 요약이므로 각 하위 대상의 쿨다운 상태를 나타내지 않으며, 하위 대상의 쿨다운은 트리거 이력과 `effective_target`을 기준으로 합니다.
- dry-run UI는 집계 개수와 최대 20건의 `target_results` 상세를 표시합니다.

P6에서 하지 않는 것:

- P7 Market Light는 하지 않습니다.
- 실적 발표일 전, 배당 권리락일 전 알림은 하지 않습니다. 이러한 규칙은 안정적인 날짜 계약이 마련된 뒤 별도 follow-up으로 진행해야 합니다.
- sector 수준 집중도 알림은 하지 않습니다. P6 집중도는 symbol 차원의 `top_weight_pct`를 사용합니다.
- 규칙 간 같은 종목 통지 병합, 분봉, 다중 시장 시간대 정밀 판정 또는 legacy JSON 확장은 하지 않습니다.

## 단계 인식과 공개 요약 연동(Refs #1386 P6)

이 절은 #1386 P6의 알림 가시성 연동을 설명하며, 위의 "P6 보유 포지션 및 관심 종목 연동"과는 다릅니다. 이 연동은 알림 테이블을 추가하지 않고, migration을 하지 않으며, 경량 LLM 분석을 자동으로 트리거하지 않고, 트리거 당시 공개 가능한 phase/pack 요약을 기존 트리거 이력에 기록할 뿐입니다.

- `AlertTriggerItem`은 `diagnostics` 문자열을 유지하고, 파생 필드 `market_phase_summary`, `analysis_context_pack_overview`, `analysis_visibility_source`를 추가합니다.
- 실제 `status=triggered`인 worker 레코드는 JSON diagnostics에 sibling key `analysis_visibility`를 병합하며, 여기에는 `market_phase_summary`, `analysis_context_pack_overview`, `source`가 포함됩니다. 이전 순수 텍스트 diagnostics는 원문을 유지하며, API 파생 필드는 `null`을, source는 `legacy_text`를 반환합니다.
- `analysis_visibility_source`의 값은 `alert_trigger_market_context`, `analysis_history_snapshot`, `evaluator_snapshot`, `legacy_text` 또는 `null`입니다.
- symbol 대상은 `get_market_for_stock(normalize_stock_code(effective_target))`로 트리거 시점의 phase를 구성합니다. `target_scope=market`은 `normalize_market_region(target)`을 직접 사용하며, `cn|hk|us|jp|kr`을 종목 코드로 추론하지 않습니다. 계좌 수준에서 시장을 유일하게 특정할 수 없으면 summary가 `unknown`이 되는 것을 허용합니다.
- `analysis_context_pack_overview`는 evaluator가 이미 가진 overview 또는 최근 30일 이내의 이력 snapshot에서만 옵니다. 최근 이력 조회는 이력 서비스의 코드 변형 후보를 재사용하며, best-effort + 배치 내 단기 캐시 방식으로 실행합니다. 없거나 파싱에 실패하면 `null`을 반환하며 pack을 위조하지 않습니다.
- 알림 통지는 공개 요약만 출력합니다: 단계 라벨, trigger source, partial-bar warning, 데이터 품질 등급 및 앞의 두 개 limitations. 통지에는 raw context pack, Prompt, 뉴스 본문, 전체 diagnostics JSON, webhook URL, token 또는 보유 포지션 민감 세부 정보를 출력해서는 안 됩니다.
- Web 알림 이력은 phase badge, 데이터 품질 등급 및 limitations 빈 상태를 표시합니다. 이전 트리거 레코드에 공개 요약이 없어도 목록 읽기에는 영향을 주지 않습니다.
- #1390 P6는 `DecisionSignal`을 추가로 재사용합니다. 종목 수준의 실제 트리거는 같은 종목의 latest active 신호와 우선 연결하고, 저민감도 `decision_signal_summary`를 diagnostics에 기록합니다. active 신호가 없으면 최소한의 `source_type=alert/action=alert` 신호만 생성합니다. `trace_id=alert-rule-<hash>`는 같은 출처 재시도에 대한 best-effort 멱등 중복 제거에만 사용하며 active 신호를 덮어쓰지 않습니다. 새로 생성하는 알림 신호는 `market_phase`를 기록하지 않아 같은 규칙이 단계를 넘어 중복 생성되지 않도록 합니다. `market`, `portfolio_account`, overflow 또는 특정 종목으로 해석할 수 없는 트리거는 개별 종목 신호를 생성하지 않습니다.

DecisionSignal 필드, 마스킹, 마이그레이션 및 롤백 경계는 [DecisionSignal 의사결정 신호 주제 문서](decision-signals.md)를 참고하세요.

#1386 P7의 사용자 경계: 알림 연동은 트리거 시점에 이미 공개 가능한 단계 및 데이터 품질 요약만 설명하며, 경량 LLM 장중 분석을 자동으로 시작하지 않고, 알림 테이블, 규칙 유형, 환경 변수 또는 migration도 추가하지 않습니다. 단계별 분석이 필요하면 여전히 분석 API / Web 수동 분석 진입점으로 트리거해야 합니다. 알림 통지는 단계 라벨, trigger source, partial-bar warning, 데이터 품질 등급 및 앞의 두 개 limitations만 유지합니다.

이 연동을 롤백하려면 worker/API/Web 변경만 revert하면 됩니다. 기존 `diagnostics.analysis_visibility`는 일반 JSON diagnostics로 유지되며, 이전 코드는 이 sibling key를 읽지 않습니다.

## P7 시장 지수 신호등 구조화 알림

P7은 기존 Alert API, Web 알림 센터 및 `src/services/alert_worker.py`에 `target_scope=market`을 추가하여 구조화된 `MarketLightSnapshot`을 소비합니다. Markdown을 파싱하지 않고, legacy `AGENT_EVENT_ALERT_RULES_JSON`을 확장하지 않으며, 테이블을 추가하지 않습니다. 시장 장 마감 리뷰 이력은 여전히 `analysis_history(code=MARKET, report_type=market_review)` 한 건으로 기록되며, 다중 시장 장 마감 리뷰는 `context_snapshot.market_light_snapshots`를 통해 이번에 실제로 리뷰한 스냅샷 map을 region별로 저장합니다.

### P7 scope/type 매트릭스

| `target_scope` | `target` | 허용되는 `alert_type` | 파라미터 | 트리거 의미 |
| --- | --- | --- | --- | --- |
| `market` | `cn` / `hk` / `us` / `jp` / `kr` | `market_light_status` | `statuses=["red","yellow"]`, `red/yellow`만 허용, 기본값 `["red","yellow"]` | 현재 `MarketLightSnapshot.status`가 목록에 적중하면 트리거 |
| `market` | `cn` / `hk` / `us` / `jp` / `kr` | `market_light_score_drop` | `min_drop > 0` | `prev.score - current.score >= min_drop`이며 `prev.trade_date < current.trade_date` |

scope/type 검증은 양방향 제약입니다. `target_scope=market`은 두 종류의 Market Light 규칙만 사용할 수 있고, `market_light_*` 규칙도 `target_scope=market`만 사용할 수 있습니다. `target`은 `strip().lower()` 후 `cn|hk|us|jp|kr`로 엄격히 제한되며, 잘못된 target은 HTTP 400 + `validation_error`를 반환합니다.

### `MarketLightSnapshot` 계약

구조화된 스냅샷 필드는 `region`, `trade_date`, `status`, `score`, `label`, `temperature_label`, `reasons`, `guidance`, `dimensions`, `data_quality`입니다. `trade_date`는 초판에서 `MarketOverview.date`로 고정됩니다. P7은 provider quote as-of를 파싱하지 않습니다.

`dimensions`는 canonical scorer를 단일 출처로 사용하며, `build_market_light_snapshot()`, 시장 장 마감 리뷰 주입 블록 및 알림 service는 scoring을 중복 구현하지 않습니다. `_build_market_temperature()`는 thin wrapper일 뿐입니다. 신호등 `status` 임계값은 `60/40`, temperature label 임계값은 `70/55/40`으로 유지됩니다.

| dimension | `available=true` 조건 | fallback score |
| --- | --- | --- |
| `breadth` | `has_market_stats && (up_count + down_count) > 0` | `50` |
| `index` | `VIX` / `^VIX`를 제외한 후 최소 한 개 지수의 `change_pct != None` | `50` |
| `limit` | `has_market_stats && (limit_up_count + limit_down_count) > 0` | `50` |

지수 차원과 중국어/영어 「主要指数平均涨跌幅」(주요 지수 평균 등락률)은 같은 방향성 지수 데이터를 사용합니다. VIX의 등락률은 변동성 변화를 나타내므로 주가지수 수익률 평균에 섞지 않습니다. `code`로 `VIX` / `^VIX`를 식별하며(대소문자와 앞뒤 공백 무시), 그 원시 시세는 리포트 지수 표, 모델 컨텍스트 및 구조화된 `indices`에 그대로 남습니다. VIX만 있거나, 나머지 지수의 등락률이 모두 없거나, 지수 목록이 비어 있으면 `index.available=false`입니다. 일반 지수의 실제 `0.0` 등락률은 여전히 평균에 포함됩니다. 스코어링 가중치와 상태 임계값은 그대로 유지됩니다.

`data_quality=unavailable`은 `index.available=false`를 의미하며, 두 종류의 market rule 모두 `skipped`를 반환하고 통지를 트리거하지 않습니다. `partial`은 최소 한 개 차원이 fallback임을, `ok`는 세 항목이 모두 available임을 의미합니다. `market_light_status`는 `ok/partial`에서 트리거될 수 있으며, `partial`로 트리거될 때 diagnostics에는 반드시 `missing_dimensions`가 포함됩니다. `market_light_score_drop`은 canonical aggregate score를 직접 비교합니다. 어느 한쪽이 `partial`이어도 비교는 허용되지만, diagnostics에는 반드시 `partial_comparison=true`와 `missing_dimensions`가 포함됩니다.

VIX 기준 수정은 기존 리포트나 이력 스냅샷을 다시 쓰지 않습니다. 업그레이드 후 첫 점수 하락 비교에서는 이전 기준의 이력 점수가 사용될 수 있습니다. 완전히 같은 기준의 비교가 필요하면 새 기준으로 생성된 서로 다른 두 거래일의 스냅샷을 기준선으로 삼아야 합니다.

### 기준선, 거래일 및 중복 제거

- 시장 장 마감 리뷰 영속화는 리포트 생성과 공유하는 동일한 `MarketOverview`로 `MarketLightSnapshot`을 생성해야 하며, persist 단계에서 시세를 다시 가져오는 것은 금지됩니다.
- `load_previous_snapshot(region, before_trade_date)`는 `analysis_history(code=MARKET, report_type=market_review)`를 스캔하며, `context_snapshot.market_light_snapshots[region]`이 없는 legacy 레코드는 건너뜁니다. 먼저 `before_trade_date`보다 작은 최대 `snapshot.trade_date`를 고른 뒤, 같은 `trade_date` 안에서 `created_at DESC, id DESC` 순으로 최신 valid 스냅샷을 가져옵니다. 나중에 삽입된 이전 거래일 backfill이 올바른 기준선을 덮어쓰지 않습니다.
- 대상 `trade_date`에 손상된 스냅샷만 있으면 `market_light_score_drop`은 `degraded`를 반환하며, 더 이전 거래일로 자동 후퇴해 best-effort 비교를 하지 않습니다.
- `market_light_score_drop` 초판은 거래일 간 비교만 합니다. 이전 거래일 기준선이 없거나 같은 날 기준선이면 `skipped`를, 조회/파싱 예외는 `degraded`를 반환합니다.
- worker는 `target_scope=market`에 대해 region 거래일 gate를 적용하며, `TRADING_DAY_CHECK_ENABLED` / `config.trading_day_check_enabled`를 따릅니다. 검사가 꺼져 있으면 평가를 허용하고, 검사가 켜져 있고 region이 거래일이 아니면 `skipped`를 반환하며 현재 스냅샷을 가져오지 않습니다.
- 트리거 이력에는 `target=<region>`, `observed_value=<score>`, `data_source=market_light`, `data_timestamp=<trade_date 00:00:00>`를 기록하며, P4의 `rule_id + target + data_source + data_timestamp` 중복 제거를 계속 재사용합니다.

### Web과 롤백 경계

- Web 알림 센터에 `market` scope, region 선택, 두 종류 market rule의 파라미터 컨트롤, 유형 필터, region 표시 및 파라미터 표시가 추가됩니다. API snake_case 매핑은 `statuses`와 `min_drop`을 사용합니다.
- legacy `AGENT_EVENT_ALERT_RULES_JSON`은 market 규칙을 지원하지 않습니다. P7은 새 설정 항목이 없으므로 `.env.example`을 업데이트하지 않습니다.
- P7은 지수 하락폭, 섹터 이상 변동, 상한가·하한가 구조 악화, 분봉, 다중 시장 시간대의 정밀 quote as-of 파싱을 하지 않으며, DSL/규칙 엔진도 추가하지 않습니다.

## P8 사용자 설정과 배포 경계

P8은 규칙 유형, API, 테이블 구조 또는 worker 동작을 추가하지 않습니다. P0-P7에서 병합된 기능을 사용자와 배포자를 위한 설정 설명으로 정리할 뿐입니다. 알림 worker는 schedule 모드에서만 등록되며, 핵심 스위치는 여전히 `AGENT_EVENT_MONITOR_ENABLED`, 폴링 간격은 여전히 `AGENT_EVENT_MONITOR_INTERVAL_MINUTES`입니다. 통지 채널은 계속 alert 라우팅을 따르며, 자세한 내용은 [통지 설정](notifications.md)의 `NOTIFICATION_ALERT_CHANNELS`와 `route_type=alert`를 참고하세요.

### 로컬 설정

로컬에서 `python main.py --schedule`, `python main.py --serve --schedule` 또는 동등한 내장 스케줄링 모드를 실행할 때 `AGENT_EVENT_MONITOR_ENABLED=true`를 설정하면 백그라운드 알림 worker가 시작됩니다. `AGENT_EVENT_MONITOR_INTERVAL_MINUTES`가 폴링 간격을 제어합니다.

규칙 출처는 두 가지입니다:

- Alert API / Web 알림 센터 영속 규칙: 권장 진입점이며, `single_symbol`, `watchlist`, `portfolio_holdings`, `portfolio_account`, `market`을 지원하고 실시간 가격, 등락률, 거래량, 일봉 기술 지표, 보유 포지션 리스크 및 시장 지수 신호등 규칙을 다룹니다.
- legacy `AGENT_EVENT_ALERT_RULES_JSON`: `single_symbol`의 `price_cross`, `price_change_percent`, `volume_spike` 세 종류 기본 규칙만 호환합니다. P5 기술 지표, P6 watchlist/portfolio 또는 P7 market light는 지원하지 않습니다. 시스템은 legacy JSON을 자동으로 마이그레이션, 삭제 또는 수정하지 않습니다.

### Docker

저장소 `docker/Dockerfile`의 기본 명령은 `python main.py --schedule`이므로, 컨테이너 안에서 `AGENT_EVENT_MONITOR_ENABLED=true`만 설정하면 schedule 모드에서 알림 worker가 활성화됩니다. Web/API 영속 규칙은 애플리케이션 데이터베이스에 의존하므로, Docker 배포 시 `data/` 데이터베이스 볼륨을 유지하여 컨테이너 재생성 후 규칙, 트리거 이력, 통지 시도 및 쿨다운 상태를 잃지 않도록 해야 합니다. legacy JSON은 여전히 환경 변수로 주입되며, Docker 전용 설정 체계가 아닙니다.

### GitHub Actions

저장소에 포함된 `.github/workflows/00-daily-analysis.yml`은 일회성 분석 workflow로, 실제로는 `python main.py`, `python main.py --market-review` 또는 `python main.py --no-market-review`를 호출하며, `--schedule` 백그라운드 alert worker를 실행하지 않고 `AGENT_EVENT_*` 변수도 매핑하지 않습니다. repository Secrets / Variables에 `AGENT_EVENT_MONITOR_ENABLED`나 `AGENT_EVENT_ALERT_RULES_JSON`을 추가하는 것만으로는 기본 Actions가 알림을 지속적으로 폴링하지 않습니다.

GitHub Actions에서 알림 폴링이 필요하다면, 이후 별도 PR에서 schedule 시작 방식, env 매핑, 규칙 출처 및 영속 데이터베이스 전략을 명확히 해야 합니다. P8은 기존 workflow를 바꾸지 않습니다.

### Web과 Desktop

Web 알림 센터 `/alerts`가 영속 규칙의 주요 진입점입니다. 규칙을 생성, 활성화/비활성화, 삭제하고, 일회성 dry-run 테스트를 실행하며, 트리거 이력, 통지 시도 및 읽기 전용 쿨다운 상태를 확인할 수 있습니다. 일괄 규칙의 목록 쿨다운 상태는 상위 규칙 요약이며, 하위 대상의 쿨다운 여부는 트리거 이력의 `target` / `effective_target`을 기준으로 합니다.

Desktop은 네이티브 알림 관리 화면을 추가하지 않습니다. 데스크톱 사용자는 내장 또는 외부 WebUI의 `/alerts` 페이지를 재사용합니다. Desktop 롤백 시 추가 상태를 정리할 필요가 없습니다.

### 상태, 통지 및 롤백

worker는 `triggered`, `skipped`, `degraded`, `failed`를 평가 이력으로 `alert_triggers`에 기록합니다. 정상적으로 트리거되지 않은 경우는 이력에 기록하지 않습니다. `skipped`는 규칙에 이번 회차에 평가할 조건이 없음을 의미하며, 예를 들어 market이 거래일이 아니거나 이전 거래일 기준선이 없는 경우입니다. `degraded`는 데이터 소스, 보유 포지션 스냅샷, 이력 스냅샷 또는 파싱 과정에서 이상이 발생해 결과를 통지 트리거에 사용할 수 없음을 의미합니다.

실제 트리거 후에는 `alert_notifications`와 `alert_cooldowns`에 기록합니다. DB 영속 규칙은 `rule_id + target + data_source + data_timestamp` 기준으로 같은 데이터 포인트에 대해 best-effort 중복 제거를 합니다. legacy JSON 규칙은 계속 프로세스 내 fingerprint만 사용하며, 영속 쿨다운을 기록하지 않습니다.

P8 롤백은 문서, 설정 설명 및 Web 문구 변경만 revert하면 됩니다. 데이터베이스 마이그레이션이나 사용자 데이터 정리는 없습니다. 이전 Phase를 롤백할 때 이미 생성된 영속 규칙은 자동으로 삭제되지 않으므로, 아래의 Phase 롤백 설명에 따라 처리합니다.

## Phase 경계

- P0: 이 문서, 계약, 저장 방안 평가 및 호환성 테스트.
- P1: Alert API MVP. 초판은 기존 세 종류 runtime 규칙만 다룹니다.
- P2: 알림 평가 worker와 runtime 통합. 영속 active rules와 legacy JSON이 공존하도록 합니다.
- P3: Web 알림 센터 MVP.
- P4: 트리거 이력, 통지 결과 및 쿨다운 상태.
- P5: 기술 지표 규칙.
- P6: 보유 포지션 및 관심 종목 연동.
- P7: 시장 지수 신호등과 시장 연동.
- P8: 문서, 마이그레이션 및 마무리.

## P0에서 하지 않는 것

- P0 단계에서는 `api/v1/schemas/alerts.py`나 Alert API를 추가하지 않습니다.
- P0 단계에서는 Web 알림 센터 페이지, 라우트 또는 사이드바 진입점을 추가하지 않습니다.
- P0 단계에서는 데이터베이스 테이블, repository 또는 migration을 추가하지 않습니다.
- P0 단계에서는 트리거 이력, 통지 결과 또는 쿨다운 상태 기록을 구현하지 않습니다.
- P0 단계에서는 `AGENT_EVENT_ALERT_RULES_JSON`을 자동으로 마이그레이션, 삭제 또는 덮어쓰지 않습니다.
- P0 단계에서는 MACD, KDJ, CCI, RSI, 보유 포지션 리스크 또는 Market Light 알림 규칙을 구현하지 않습니다.
- P0 단계에서는 `NotificationService`나 통지 라우팅 프레임워크를 다시 작성하지 않습니다.

## 롤백

- P0는 문서와 테스트 마무리입니다. P0만 롤백하려면 해당 PR을 revert하면 되며, 추가로 처리해야 할 데이터베이스, 설정 또는 사용자 데이터 마이그레이션은 없습니다.
- P1은 Alert API 코드와 `alert_rules` / `alert_triggers` / `alert_notifications` SQLite 테이블을 추가합니다. 최소 롤백 방식은 P1 PR을 revert하는 것입니다. revert하면 API, service, repository, schema 및 ORM 정의가 제거되지만, 이미 `Base.metadata.create_all()`로 생성된 SQLite 테이블과 데이터는 자동으로 삭제되지 않습니다. 정리가 필요하면 메인테이너가 이력 데이터가 더 이상 필요 없음을 확인한 후 관련 테이블을 수동으로 삭제해야 합니다.
- P3는 Web과 문서 변경입니다. 최소 롤백 방식은 P3 PR을 revert하는 것이며, 기존 규칙, 트리거 이력 또는 legacy JSON 설정은 삭제되지 않습니다.
- P4는 `alert_cooldowns` SQLite 테이블을 추가하고 `alert_notifications` 기록을 시작합니다. 최소 롤백 방식은 P4 PR을 revert하는 것입니다. 이미 생성된 `alert_cooldowns`, `alert_triggers`, `alert_notifications` 데이터는 자동으로 삭제되지 않습니다. 정리가 필요하면 메인테이너 확인 후 해당 테이블이나 레코드를 수동으로 삭제해야 합니다.
- P5는 Alert API/Web이 지원하는 기술 지표 규칙을 추가합니다. 최소 롤백 방식은 P5 PR을 revert하는 것입니다. 이미 생성된 P5 `alert_rules` 레코드는 자동으로 삭제되지 않으며, 이전 코드는 worker 로딩 단계에서 unsupported `alert_type`을 skip하므로 legacy 세 종류 규칙 실행에는 영향을 주지 않습니다. 정리가 필요하면 메인테이너 확인 후 관련 규칙 레코드를 수동으로 삭제해야 합니다.
- P6는 Alert API/Web이 지원하는 watchlist, portfolio holdings 및 portfolio account 규칙을 추가합니다. 최소 롤백 방식은 P6 PR을 revert하는 것입니다. 새 테이블이나 마이그레이션은 없으며, 이미 생성된 P6 `alert_rules`는 유지됩니다. 롤백 전에 `single_symbol`이 아닌 P6 규칙을 disable/delete할 것을 권장합니다. 그렇지 않으면 이전 worker가 `watchlist` / `portfolio_holdings`의 상위 `target`을 종목 코드로 평가하여 failed/skipped 노이즈를 만들 수 있으며, portfolio 전용 `alert_type`은 worker 로딩 단계에서 skip됩니다.
- P7은 Alert API/Web이 지원하는 `market` 규칙과 시장 장 마감 리뷰 `market_light_snapshots` 이력 스냅샷을 추가합니다. 최소 롤백 방식은 P7 PR을 revert하는 것입니다. 새 테이블이나 마이그레이션은 없으며, 이미 생성된 P7 `alert_rules`는 유지됩니다. 롤백 전에 `target_scope=market` 규칙을 disable/delete할 것을 권장합니다. 이전 worker는 unsupported `market_light_*` 유형을 skip하거나 scope/type을 인식하지 못해 설정 노이즈를 만들 수 있습니다.

### 페이지 출처 안내의 시각적 검증

`cd apps/dsa-web && npx playwright install chromium && npx playwright test --config playwright.fixture.config.ts`를 실행합니다. 실제 알림 페이지와 가로챈 API fixture를 사용하므로 백엔드나 로그인 비밀번호가 필요 없습니다. 빈 데이터베이스에서도 유효한 환경 설정 2건, 중복 제거 후 규칙 1건 및 비활성화 경계가 표시됩니다. 1440px 데스크톱과 390px 좁은 화면을 다루며, 가로 넘침이 없습니다. 스크린샷은 `apps/dsa-web/test-results/fixtures/`에 저장되고, web-gate가 `web-ui-evidence-<head SHA>` artifact로 업로드하며, 저장소에는 포함하지 않습니다.
