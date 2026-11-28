# DecisionSignal 의사결정 신호 주제 문서

이 페이지는 #1390 P7을 마무리하며, DSA가 개별 종목 분석, Agent, 경보 및 포트폴리오 위험에서 나온 AI 제안을 조회, 피드백, 사후 평가가 가능한 `DecisionSignal` 자산으로 축적하는 방식을 설명합니다. 이는 리포트 위의 구조화된 인덱스이며, Markdown 리포트, `operation_advice`, 3가지 상태의 `decision_type`, 경보 규칙 또는 실제 거래 시스템을 대체하지 않습니다.

## 기능 경계

- `DecisionSignal`은 제안, 증거 요약, 위험, 관찰 조건, 생명 주기 및 출처만 기록하며, 주문이나 포지션 조정을 실행하지 않습니다.
- 쓰기 실패, 추출 실패, 경보 신호 연결 실패 및 알림 발송 실패는 모두 주 분석, 경보 트리거 또는 리포트 저장을 막지 않습니다.
- #1756은 `decision_profile`을 필드화하고 server-side filter, 중복 제거, 갱신 및 active 무효화 의미를 수정했습니다. #1757은 이 정식 필드 계약 위에 사용자 확인 후 reassess persist를 추가했습니다. 둘 다 환경 변수, config registry 항목 또는 `.env.example` 내용을 추가하지 않습니다.
- 현재 `DECISION_SIGNAL_*` 스위치는 없습니다. 신호 기능을 끄거나 롤백하려면 해당 코드를 revert합니다.

## 필드와 열거형

핵심 필드는 `api/v1/schemas/decision_signals.py`에서 정의하며, 주로 다음을 포함합니다:

- 식별과 출처: `stock_code`, `stock_name`, `market`, `source_type`, `source_agent`, `source_report_id`, `trace_id`, `decision_profile`, `trigger_source`.
- 제안 의미: `action`, `action_label`, `confidence`, `score`, `horizon`, `market_phase`, `plan_quality`, `status`.
- 계획과 설명: `entry_low`, `entry_high`, `stop_loss`, `target_price`, `invalidation`, `watch_conditions`, `reason`, `risk_summary`, `catalyst_summary`.
- 증거와 품질: `evidence`, `data_quality_summary`, `metadata`.
- 생명 주기: `expires_at`, `created_at`, `updated_at`.

열거형 값:

| 필드 | 값 |
| --- | --- |
| `market` | `cn`, `hk`, `us`, `jp`, `kr`, `tw` |
| `source_type` | `analysis`, `agent`, `alert`, `market_review`, `manual` |
| `market_phase` | `premarket`, `intraday`, `lunch_break`, `closing_auction`, `postmarket`, `non_trading`, `unknown` |
| `action` | `buy`, `add`, `hold`, `reduce`, `sell`, `watch`, `avoid`, `alert` |
| `horizon` | `intraday`, `1d`, `3d`, `5d`, `10d`, `swing`, `long` |
| `decision_profile` | `conservative`, `balanced`, `aggressive`. 데이터베이스 `NULL`은 legacy / unknown을 의미합니다 |
| `plan_quality` | `complete`, `partial`, `minimal`, `unknown` |
| `status` | `active`, `expired`, `invalidated`, `closed`, `archived` |

Web 표시에서는 이 wire value들을 현재 UI 언어의 사용자가 읽을 수 있는 라벨로 매핑해야 하며, API 응답은 원래 열거형 값을 계속 유지합니다.

## Canonical 점수와 action 기준

개별 종목 분석, 기술 점수 fallback, 리포트 표시 fallback 및 `DecisionSignal` 추출은 `decision-scale-v1` 기준을 공유합니다. `decision_type`은 `buy|hold|sell` 호환 통계만 유지하며, 더 세밀한 실행 가능 의미는 8가지 상태의 `action`을 기준으로 합니다.

- 사용자에게 보이는 영역에는 두 종류의 필드가 있습니다: `operation_advice`는 텍스트 기준(예: "보유 관찰")을 유지하고, `action`은 통일된 8가지 상태 의사결정 기준(예: `hold/watch/reduce`)으로서 리스크 관리, 백테스트 및 목록 표시에 사용됩니다. 새로 생성되거나 최종 저장 전에 재계산된 개별 종목 리포트는 두 필드를 우선 일치시켜야 합니다. 이력 기록이나 호환 페이로드에서 여전히 의미 충돌이 나타나면, 기본적으로 `action`을 목록, 백테스트, DecisionSignal 등 구조화된 표시의 우선 필드로 삼고, `operation_advice`는 설명 텍스트로만 유지합니다.

| score | signal key | `action` | legacy `decision_type` | 의미 |
| --- | --- | --- | --- | --- |
| 80-100 | `strong_buy` | `buy` | `buy` | 강력 매수, 승률이 높은 기회로 매수/추가 매수 계획을 실행할 수 있음 |
| 60-79 | `buy` | `buy` | `buy` | 다소 적극적인 기회, 소수의 확인 대기 항목 허용 |
| 40-59 | `watch` | `watch` | `hold` | 신호가 엇갈리거나 확인이 부족하여 트리거 조건을 기다림 |
| 20-39 | `reduce` | `reduce` | `sell` | 위험이 뚜렷하게 상승하여 노출 축소를 우선함 |
| 0-19 | `sell` | `sell` | `sell` | 추세나 위험이 크게 악화되어 청산을 우선함 |

`score >= 60`인데 최종 `action`이 `hold/watch`이거나, `score < 40`인데 최종 `action`이 여전히 `hold/watch`라면 명확한 guardrail 설명이 있어야 합니다. 예: `dashboard.decision_stability.reason`, `dashboard.decision_score_calibration.guardrail_reason` 또는 `metadata.guardrail_reason`. 리스크 관리 강등은 `raw_score`, `adjusted_score`, `raw_action`, `final_action` 및 원인을 유지합니다. 명확한 원인이 없는 중립 액션은 DecisionSignal 추출 시 canonical score에 맞춰 `buy/reduce/sell`로 정렬됩니다.

## 생명 주기, 중복 제거와 상태

`src/services/decision_signal_service.py`가 신호 생명 주기의 주 진입점입니다:

- `horizon`과 `expires_at`을 명시적으로 전달하면 이것이 우선합니다.
- `horizon`을 전달하지 않은 경우, `alert` 또는 장 시작 전/장중/점심 휴장/단일가 매매 단계에서는 기본값 `intraday`, 장 마감 후, 비거래 시간대, 알 수 없는 단계 또는 단계가 없는 경우에는 기본값 `3d`입니다.
- `intraday` 만료 시간은 저민감도 `metadata.market_phase_summary.minutes_to_close/minutes_to_open`을 우선 읽으며, 없으면 시장별 fallback TTL을 사용합니다.
- `expired`, `invalidated`, `closed`, `archived`는 `PATCH /status`로 직접 `active`로 복원할 수 없습니다.
- 동일 출처 중복 제거는 `(source_report_id, source_type, market, stock_code, decision_profile, action, horizon, market_phase)`를 우선 사용하며, report가 없지만 `trace_id`가 있으면 trace 차원을 사용합니다.
- `decision_profile`은 신호 식별에 참여합니다: `NULL`은 `NULL`과만 일치하고, 비어 있지 않은 profile은 같은 profile과만 일치합니다. Exact dedup, relaxed dedup, horizon/phase fill, expired refresh, active invalidation 및 stale backfill invalidation은 모두 이 same-profile 의미를 따릅니다.
- 새로운 반대 방향 active 신호는 같은 profile의 이전 active 신호만 `invalidated`로 표시하고, 무효화 출처를 metadata에 기록합니다. 서로 다른 비 `NULL` profile은 action이 반대이더라도 공존할 수 있습니다.
- Expired duplicate refresh는 `decision_profile`을 다시 쓰지 않으며, 같은 profile의 기록만 갱신할 수 있습니다.

## API

현재 공개 인터페이스는 `api/v1/endpoints/decision_signals.py`와 `docs/architecture/api_spec.json`에 기술되어 있습니다:

- `POST /api/v1/decision-signals`: 생성하거나 동일 출처 키로 중복 제거하며, `{ item, created }`를 반환합니다.
- `GET /api/v1/decision-signals`: 페이지 조회. 시장, 종목, 액션, 단계, `decision_profile`, 출처, 상태, 시간 범위 및 보유 포지션 필터를 지원합니다. `decision_profile`을 생략하거나 빈 값으로 전달하면 profile 조건을 추가하지 않고 모든 profile을 반환하며, `decision_profile=unknown`은 `NULL` 행을 조회하고, 유효한 profile은 정확히 일치시킵니다.
- `GET /api/v1/decision-signals/{signal_id}`: 단건 조회.
- `PATCH /api/v1/decision-signals/{signal_id}/status`: 상태와 선택적 metadata를 업데이트합니다.
- `GET /api/v1/decision-signals/latest/{stock_code}`: 종목의 최신 active 신호를 조회합니다.
- `POST /api/v1/decision-signals/outcomes/run`: 사후 평가를 명시적으로 트리거합니다.
- `GET /api/v1/decision-signals/outcomes`, `GET /api/v1/decision-signals/outcomes/stats`, `GET /api/v1/decision-signals/{signal_id}/outcomes`: 사후 결과와 통계를 조회합니다.
- `GET/PUT /api/v1/decision-signals/{signal_id}/feedback`: useful / not useful 피드백을 조회하거나 기록합니다.
- `POST /api/v1/decision-signals/reassess`: 출처 이력 리포트 스냅샷을 바탕으로 다른 의사결정 스타일에서의 신호를 다시 계산합니다. `persist=false`는 미리 보기만 하고, `persist=true`는 서버가 다시 계산하여 guardrail을 통과한 결과를 저장합니다.

이 인터페이스들은 기존 `/api/v1/*` 관리자 인증을 상속합니다. `ADMIN_AUTH_ENABLED=true`이면 유효한 관리자 세션 Cookie가 필요합니다.

## 의사결정 스타일별 과거 성과

#1758은 기존 `GET /api/v1/decision-signals/outcomes/stats` 응답에 `profile_calibration`을 추가했으며, 새 endpoint, 데이터베이스 테이블, 설정 항목 또는 시세 요청을 추가하지 않았습니다. 기존 전역 통계 필드와 8가지 단일 차원 breakdown은 원래 기준을 유지합니다. 하나의 샘플은 여전히 하나의 `(signal_id, horizon, engine_version)` outcome 기록이며, 같은 신호의 서로 다른 리뷰 기간은 각각 집계되므로 독립 신호 수로 이해해서는 안 됩니다.

`profile_calibration.minimum_completed_sample_size`는 `30`으로 고정되며, breakdowns에는 다음이 포함됩니다:

- `decision_profile`
- `decision_profile_action`
- `decision_profile_horizon`
- `decision_profile_market_phase`
- `decision_profile_data_quality_level`
- `profile_source`

각 bucket의 `dimensions`는 모두 구조화된 필드이며, 연결된 문자열을 사용하지 않습니다. Profile 보정은 다음 출처에 따라 해석합니다:

- `decision_profile`은 연결된 신호의 현재 정식 필드를 읽습니다. `NULL`이나 잘못된 값은 `unknown`으로 분류되며, `balanced`로 폴백하지 않습니다.
- `profile_source`는 연결된 신호의 현재 metadata를 읽으며, `auto_default`, `backfill_defaulted`, `legacy_unknown`, `user_selected`만 허용하고 그 외는 `unknown`으로 분류합니다. 이는 outcome 시점 스냅샷이 아니라 현재 귀속이므로, metadata가 정당하게 교체되면 통계 귀속이 바뀔 수 있습니다.
- `action`, `horizon`, `market_phase`, `data_quality_level`은 outcome에 고정된 필드를 읽습니다. 새 outcome을 만들 때 data quality는 `data_quality_summary`의 명시적 level을 우선 사용하며, summary가 없거나 유효한 JSON에 명시적 level이 없을 때만 정규화된 `metadata.data_quality_level`을 사용합니다. 이미 존재하는 outcome은 이 읽기 규칙에 의해 조용히 다시 쓰이지 않습니다.

각 bucket은 독립적으로 `completed >= 30` 기준을 사용하며, 상위 bucket, 전역 샘플 또는 다른 sibling bucket이 이를 해제할 수 없습니다. 샘플이 부족하면 counts는 여전히 반환되지만 `hit_rate_pct`, `avg_stock_return_pct`, `miss_rate_pct`, `unable_rate_pct`, `max_adverse_excursion_pct`는 모두 `null`이며, Web은 샘플 수와 "샘플이 부족하여 참고용으로만 제공됩니다."만 표시합니다. 샘플이 충분하면:

- 적중률은 `hit / (hit + miss)`, 미적중률은 `miss / (hit + miss)`이며, neutral은 이 두 분모에 포함되지 않습니다.
- 평가 불가율은 `unable / total`입니다.
- 종목 평균 구간 등락률은 기존 completed outcome의 `stock_return_pct` 평균값을 그대로 사용하며, 전략이나 포트폴리오 수익을 의미하지 않습니다.
- 최대 불리 변동은 outcome에 저장된 가격만 사용합니다. `buy/add/hold/watch/alert`는 `(start_price - min_low) / start_price`, `sell/reduce/avoid`는 `(max_high - start_price) / start_price`로 계산하며, 결과는 0보다 작지 않습니다. 가격이 없거나 유한하지 않거나 시작 가격이 양수가 아니면 해당 행은 계산할 수 없습니다. Bucket은 계산 가능한 행 중 최댓값을 반환하며, 계산 가능한 행이 없으면 `null`이고 지표를 채우기 위해 시세를 읽지 않습니다.

Web은 기존 "신호 성과 통계" 카드 안에 "보수 / 균형 / 공격" 세 가지 사용자 진입점을 제공하며, 기본 선택은 균형으로 고정되고 "제안 액션별"과 "리뷰 기간별" 두 가지 세부 보기만 제공합니다. 스타일 순위를 매기거나 추천하지 않으며, 요청, 라우트, 내비게이션 또는 설정 항목도 추가하지 않습니다. 이전 백엔드에 `profile_calibration`이 없으면 기존 통계 카드를 그대로 표시합니다.

## Reassess preview와 persist

`reassess`는 `source_report_id`에 해당하는 영속화된 이력 리포트 스냅샷만 사용합니다. `persist=false`는 사용자 확인 전 미리 보기에 사용되고, `persist=true`는 동일한 `source_report_id + decision_profile`로 서버에서 다시 계산하며, 이전 preview나 클라이언트가 캐시한 어떤 의사결정 필드도 신뢰하지 않습니다.

요청은 다음만 지원합니다:

```json
{
  "source_report_id": 123,
  "decision_profile": "aggressive",
  "persist": false
}
```

계약 경계:

- `source_report_id`가 유일한 사실 출처이며, 재평가는 해당 영속화된 이력 리포트 스냅샷만 읽습니다.
- Request는 `source_report_id`, `decision_profile`, `persist`만 허용합니다. `signal_id`는 지원하지 않으며, 클라이언트가 제출한 `action`, `score`, `confidence`, `horizon`, `invalidation`, `stop_loss`, `target_price`, `metadata`, `scoring_breakdown` 또는 `guardrail_result` 등 권위 필드도 받지 않습니다. 추가 필드는 조용히 무시되지 않고 HTTP 422를 반환합니다.
- 재평가는 실시간 시세를 조용히 가져오지 않으며, 현재 시장 데이터로 이력 스냅샷을 보완하지도 않습니다.
- 출처 리포트 내용 검증은 preview/persist에서 동일합니다: `source_report_id`가 없거나 잘못되면 HTTP 422를, 리포트가 존재하지 않으면 HTTP 404 `source_report_not_found`를, 개별 종목 리포트가 아니면 HTTP 400 `unsupported_report_type`을, 영속화된 스냅샷이 의사결정 신호를 생성하기에 부족하면 HTTP 400 `unsupported_report_snapshot`을 반환합니다. Persist는 추가로 출처 리포트에 유효한 `created_at`이 있어야 하며, 그렇지 않으면 HTTP 400 `unsupported_report_snapshot`을 반환하고 DB에 쓰지 않습니다. preview는 이 저장 생명 주기 필드에 의존하지 않습니다.
- data quality는 `high`, `medium`, `low`, `poor`, `unknown`으로 정규화되며, guardrail은 정규화된 등급만 사용합니다.
- Preview가 성공하면 `preview`, `item=null`, `created=false`를 반환합니다. DB에 쓰지 않으며 목록, latest 또는 타임라인에도 들어가지 않습니다.
- Persist가 성공하면 `preview=null`, 백엔드 권위 `item` 및 `persist_status`를 반환합니다. `persist_status=created`는 새로 생성됨을, `existing`은 같은 필드화 identity의 기록이 이미 존재하며 다시 쓰이지 않았음을, `refreshed`는 기존 expired refresh / dimension-fill 의미에 따라 기록을 재사용하고 갱신했음을 의미합니다. 호환 필드 `created`는 `created`일 때만 `true`입니다. `persist_status`는 이번 쓰기의 disposition만 설명하며, `item.status`가 반드시 active임을 의미하지 않습니다. 새로 생성된 이력 신호도 만료되었거나 더 새로운 반대 신호에 의해 대체되어 `expired/invalidated`로 반환될 수 있습니다.
- Reassess persist와 lazy backfill은 같은 이력 생명 주기를 사용합니다: `created_at`은 출처 리포트 시간에 고정되며, `expires_at`은 리포트 시간, horizon, market 및 영속화된 `market_phase_summary`로부터 계산됩니다. 단계 요약은 `phase/session_date/minutes_to_open/minutes_to_close`만 유지하며, 저장 당일이나 실시간 시세로 유효 기간을 다시 부여하지 않습니다.
- 출처 리포트의 생성 시간에 시간대 정보가 없으면, 시스템은 이를 서버 로컬 시간으로 간주하고 리포트 생성 당일의 서머타임 규칙에 따라 UTC로 환산합니다.
- 같은 profile의 반대 신호 무효화 순서도 이력 신호의 변경 불가능한 `created_at`으로 판단하며, expired refresh의 `updated_at`은 이력 우선순위를 바꾸지 않습니다. 오래된 리포트를 저장해도 더 새로운 반대 신호를 밀어내서는 안 됩니다. 아직 유효 기간 내이지만 더 새로운 반대 신호에 의해 대체된 이력 item은 `invalidated`로 반환되며, API는 무효화 처리 후의 최종 데이터베이스 상태를 반환합니다.
- `created` item은 `source_type=analysis`, 원래의 `source_report_id`, `source_agent=decision_profile_reassess`, `trigger_source=web:decision_profile_reassess` 및 정식 `decision_profile`을 기록하며, metadata에는 `profile_source=user_selected`, `profile_policy_version`, `signal_generation_version`, `scoring_version`, `scoring_breakdown`, `data_quality_level` 및 전체 `guardrail_result`를 저장합니다.
- `existing` item은 최초의 source fields와 metadata를 그대로 유지합니다. 예를 들어 일반 분석이 이미 같은 identity의 `balanced/auto_default` 신호를 자동 생성했다면, 사용자가 다시 balanced reassess를 확인할 때 해당 기록을 반환하며, `user_selected`로 덮어쓰지 않고 새로 생성에 성공했다고 주장하지도 않습니다. 종료 상태의 existing은 다시 활성화되지 않습니다.
- `refreshed` item은 변경 불가능한 원래 생성 provenance(`source_type`, `source_report_id`, `source_agent`, `trigger_source`, `created_at` 등)를 유지하며, #1756 repository의 두 가지 기존 하위 의미를 따릅니다: expired refresh는 변경이 허용된 의사결정 필드, 유효 기간 및 이번 reassess audit metadata를 업데이트하고, active relaxed dimension-fill은 누락된 horizon/market phase만 보완하며 원래 metadata를 유지합니다. 클라이언트는 백엔드가 반환한 item을 기준으로 해야 하며, `refreshed`만으로 metadata가 교체되었다고 추론해서는 안 됩니다.
- `guardrail_result`는 기계 감사 데이터로 `raw_action`, `final_action`, `passed`, `violations`, `adjustments`, `adjusted`를 기록합니다. `warnings`는 사용자가 읽을 수 있는 요약입니다. 테스트와 클라이언트 로직은 warning의 안정적인 `code`에 우선 의존해야 하며, `message`는 첫 버전 표시용으로만 사용합니다.
- `MIN_ACTIONABLE_CONFIDENCE = 0.5`. 모든 `buy/add`는 추가로 horizon, invalidation 또는 stop loss, 유효한 가격 관계를 갖춰야 하며, data quality가 `poor/unknown`이어서는 안 됩니다. aggressive `buy/add`는 추가로 명확한 invalidation을 요구하며, `long` horizon을 허용하지 않습니다.
- 신뢰도/invalidation이 없거나 데이터 품질이 부족하면 감사 가능하게 `watch`로 강등하고 `passed=true, adjusted=true`를 기록합니다. 가격 관계가 서로 모순되면 이력 스냅샷 의미를 다시 쓰지 않고는 유효한 계획을 저장할 수 없으므로 `passed=false`를 기록합니다.
- Preview-only의 `passed=false`는 여전히 HTTP 200으로 표시되며, UI는 `blocked_reason`을 강조해야 합니다. Persist 재계산 결과가 `passed=false`이면 HTTP 400 `guardrail_blocked`를 반환하며, `blocked_reason`과 구조화된 `warnings`를 포함하고 DB에 쓰지 않으며 `created=true`도 반환하지 않습니다.
- 각 persist 재계산은 먼저 `guardrail_result.passed=true`를 만족해야 쓰기 경로에 들어갈 수 있습니다. `created/refreshed`의 `item.action`은 이번 `guardrail_result.final_action`과 같습니다. `existing`은 원래 기록과 원래 metadata를 반환하며, 이번 guardrail audit을 위조하지 않습니다.
- 기본 분석과 lazy backfill은 여전히 `balanced`만 자동 생성합니다. 사용자는 balanced, conservative 또는 aggressive를 명시적으로 선택하고 확인하여 저장할 수 있으며, 이 중 conservative/aggressive는 자동 생성되지 않습니다.
- aggressive는 모델 샘플링 온도 의미가 아니며, 세 가지 profile 신호를 자동으로 생성하지도 않습니다.

## Web 표시

Web 진입점은 `/decision-signals`에 있습니다:

- 기본적으로 `status=active`를 조회합니다.
- 페이지 상단에 페이지 수준의 "현재 종목" 주 경로를 제공하며, 고급 목록 필터와는 독립적입니다. 사용자가 주 종목을 제출하거나 자동 완성 후보를 선택하거나 후보 chip을 클릭하면, latest active와 타임라인은 같은 적용된 종목 컨텍스트를 공유합니다. 입력 초안만 수정해서는 latest나 타임라인 조회가 트리거되지 않습니다.
- 현재 종목 후보는 최근 분석한 종목을 우선 표시합니다. 이력 후보가 없거나 이력 후보 로드에 실패하면, 종목 인덱스에서 active이면서 popularity가 높은 인기 종목으로 강등하여 표시합니다. 후보는 수동 클릭 진입점일 뿐이며, 페이지 로드 시 자동으로 조회를 제출하지 않습니다. 이력과 종목 인덱스를 모두 사용할 수 없으면 후보 없음 강등 문구만 표시합니다.
- 현재 종목 컨텍스트는 적용된 코드, 이름 및 추론 가능한 시장을 표시하고 지우기 진입점을 제공합니다. 지우면 latest와 타임라인이 안내 상태로 돌아가며, 고급 목록 필터나 목록 출처 상세 드로어에는 영향을 주지 않습니다.
- 시장, 종목 코드, 액션, 시장 단계, 출처, 출처 리포트 ID 및 상태로 고급 목록 필터링을 지원합니다. 이 필터들은 현재 종목 컨텍스트와 같지 않으며, latest active 조회에도 영향을 주지 않습니다.
- 단일 종목 신호 타임라인은 기존 `GET /api/v1/decision-signals` list API를 재사용하며, timeline endpoint를 추가하지 않습니다. 타임라인은 비어 있지 않은 현재 종목이 먼저 적용된 뒤에만 조회하며, 현재 종목이 없으면 안내 상태만 표시하고 market-only나 global timeline을 가져오지 않습니다.
- 타임라인은 `30d`, `90d`, `180d` 세 가지 시간 범위만 지원하며 기본값은 `90d`이고, 매번 최대 100건을 요청합니다. `total > items.length`가 반환되면 Web은 "최근 100건의 신호만 표시됩니다. 시간 범위를 좁혀 주세요"를 표시하여 불완전한 궤적을 조용히 표시하지 않도록 합니다.
- 타임라인 필터는 독립된 market, range, status 양식과 조회 버튼을 유지합니다. 새 현재 종목을 선택할 때 시장을 추론할 수 있으면 이번 초기화에서만 타임라인 market을 설정합니다. 사용자는 이후 market을 수동으로 바꿀 수 있으며, 조회는 버튼으로 제출할 때의 양식 스냅샷을 기준으로 합니다.
- 타임라인 status filter는 `all`과 `active`만 지원합니다: `all`은 `status`를 전달하지 않고, `active`는 `status=active`를 전달합니다. P1은 terminal status filter를 제공하지 않으며, 프런트엔드 terminal 필터링도 하지 않습니다.
- 타임라인은 profile filter를 지원하며, list API의 server-side `decision_profile` 조회를 재사용합니다. `unknown`은 legacy `NULL` 행을 필터링하고 표시하는 데만 사용됩니다. 일반 고급 목록에는 profile filter를 추가하지 않습니다.
- 신호 성과 통계는 전역의 이미 리뷰된 outcome 기준을 유지하며, 현재 보이는 신호 수와 같지 않고 현재 종목이나 고급 목록 필터에 따라 변하지도 않습니다. 리뷰된 샘플 수가 0이면 Web은 `0/-` 지표 묶음 대신 샘플 0건 빈 상태를 표시합니다.
- Web 표시는 정식 `decision_profile` 필드를 우선 읽으며, 필드가 없을 때만 legacy metadata로 폴백합니다. 과거에 profile이 없거나 잘못된 신호는 `unknown`으로 표시되며, `balanced`로 잘못 표시되지 않습니다.
- market filter는 API / 서비스 계층과 Web 프런트엔드 모두에서 `cn/hk/us/jp/kr/tw`를 지원합니다. `jp/kr/tw`의 프런트엔드 현지화 라벨은 모두 보완되었으며, `tw` 신호는 API로 정상 기록되고 `market=tw`로 조회할 수 있으며, Web DecisionSignal 페이지에서 시장 필터 항목으로 대만 주식(tw)을 선택할 수 있습니다. 경보(시장 지수 신호등) 시장은 `cn/hk/us/jp/kr`을 지원합니다.
- 상세 드로어는 액션, 상태, 점수, 신뢰도, 기간, 계획 품질, 시장 단계, 가격 계획, 위험, 관찰 조건, 증거, 데이터 품질 및 metadata를 표시합니다.
- 상세 드로어 또는 출처 리포트 ID가 있는 페이지 컨텍스트에서 reassess preview를 시작할 수 있으며, 사용 가능한 출처 리포트 ID가 없으면 진입점이 비활성화됩니다. Preview 자체는 목록, latest 또는 타임라인에 추가되지 않으며, guardrail을 통과하면 사용자가 2차 확인 후 저장할 수 있습니다. 저장 시 `persist=true`를 다시 요청하고, 성공 후에는 응답의 백엔드 `item`만 사용합니다. `created`, `existing`, `refreshed`는 서로 다른 피드백을 사용하며, existing은 새로 생성된 것으로 설명되지 않고, 종료 상태의 existing은 active latest/타임라인에 낙관적으로 주입되지 않으며, created/refreshed만 반환된 상태에 따라 업데이트되고 관련 뷰를 새로 고칩니다. Web은 preview를 로컬 신호로 조합하지 않습니다.
- 저장 시의 guardrail 조정 warning은 계속 표시됩니다. persist 재계산이 guardrail에 의해 차단되면 Web은 `blocked_reason`과 구조화된 warning을 표시하고, 사용자가 이해할 수 있도록 preview를 유지하며, 실패 결과를 타임라인에 추가하지 않습니다.
- 홈 화면 분석 양식은 `decision_profile`을 제공하지 않으며, 기본 자동 생성 경로는 여전히 `balanced`만 사용합니다.
- Web은 신호를 `closed`, `invalidated` 또는 `archived`로만 표시할 수 있으며, terminal 상태를 active로 복원하는 기능은 제공하지 않습니다.
- 이력 리포트 상세는 더 이상 리포트에 바인딩된 `source_type=analysis` 신호를 내장 표시하지 않으며, 리포트 상세를 연다고 해서 `source_report_id` 신호 조회가 트리거되지도 않습니다. 리포트 출처 신호를 보려면 `/decision-signals` 페이지에서 출처 리포트 ID로 정확히 필터링하거나, `/decision-signals?sourceReportId=<recordId>` deep link를 엽니다. 이 필터와 deep link는 모두 `source_type=analysis + source_report_id` 정확 조회를 사용하여, 오래된 리포트의 best-effort 지연 백필 진입점을 유지합니다.
- 보유 포지션 페이지는 각 고유 보유 포지션의 latest active 신호를 비동기로 조회하며, 단일 조회가 실패하면 강등 안내만 표시하고 포트폴리오 스냅샷이나 다른 보유 포지션 신호를 막지 않습니다.

사용자에게 보이는 모든 열거형은 i18n 라벨을 사용해야 합니다. 기술 ID, 종목 코드, API 필드명, env key, URL 예시는 영어로 유지할 수 있습니다.

## Decision profile identity

#1756 이후 `decision_profile`은 `decision_signals`의 정식 nullable 필드이며, metadata에는 호환 필드가 함께 유지됩니다:

- `decision_profile=balanced`
- `profile_source=auto_default`: 일반 신규 분석 생성 경로.
- `profile_source=backfill_defaulted`: 이력 리포트 lazy backfill 경로.
- `profile_policy_version=decision-profile-v1`
- `signal_generation_version=legacy-report-extractor-v1`
- `decision_signal_metadata_version=decision-signal-metadata-v1`

- 새로 기록할 때는 최상위의 유효한 `decision_profile`이 우선합니다. 최상위의 명시적 `null`, 빈 값 또는 잘못된 값은 바로 거부됩니다. 최상위 값이 없을 때만 유효한 `metadata.decision_profile`로 fallback하며, 둘 다 없거나 metadata profile이 잘못되었으면 기본적으로 `balanced`를 기록합니다.
- 새로 기록할 때 `metadata.decision_profile`을 정식 필드 값과 동기화하여 이중 출처 충돌을 방지합니다. metadata를 생략하거나 명시적 `null`로 전달하면 metadata 없음으로 처리하며, object는 얕은 복사되고 object가 아니면 거부됩니다.
- PATCH metadata를 생략하면 원래 값을 유지하고, 명시적 `null`이면 SQL `NULL`로 비우며, object이면 통째로 교체합니다. 정식 profile이 `NULL`이 아니면 metadata의 충돌 값을 덮어쓰며, 정식 profile이 legacy `NULL`이면 요청 object에서 profile key를 제거하고 정식 필드로 승격하지 않습니다.
- 자동 무효화 기록도 정식 필드 권위 의미를 따릅니다: 정식 profile이 `NULL`이 아니면 metadata profile을 동기화하고, legacy `NULL`이면 무효화 정보만 추가하며 원래 legacy metadata를 유지하고 profile을 주입하거나 삭제하지 않습니다.
- Legacy / unknown은 데이터베이스 `NULL`로만 표현합니다. 일반 자동 생성과 lazy backfill은 `scoring_version`이나 `scoring_breakdown`을 기록하지 않으며, 사용자가 명시적으로 시작한 reassess 경로만 profile policy에 따라 이 필드들을 생성하고 감사합니다. 이는 세 가지 profile을 자동 생성한다는 뜻이 아니며, #1758의 profile-aware outcome calibration도 포함하지 않습니다.
- Lazy backfill 의미: profile을 생략하면 기존의 `source_type=analysis + source_report_id` 지연 백필을 유지합니다. `decision_profile=balanced`는 balanced 백필을 생성할 수 있으며, `decision_profile=unknown`, `conservative`, `aggressive`는 자동으로 행을 만들지 않습니다. 백필과 reassess persist는 출처 리포트 시간, 이력 TTL 및 superseded 판단을 공유하며, 두 번째 이력 생명 주기는 존재하지 않습니다.

## 시장 구조 metadata

일반 개별 종목 분석과 Agent 개별 종목 분석에 `market_structure_context`가 포함되어 있으면, `DecisionSignal`을 자동 추출할 때 다음 저민감도 필드를 metadata에 추가합니다:

- `market_structure_version`
- `market_theme_version`
- `stock_market_position_version`
- `market_structure_status`
- `primary_theme`
- `theme_phase`
- `stock_role`
- `market_structure_risk_tags`

이 필드들은 신호가 놓인 테마 배경을 설명하는 데만 사용되며, `action`, `score`, `horizon`, 동일 출처 중복 제거 키 또는 생명 주기 계산에 관여하지 않습니다. 또한 테마 주도주임을 증명하는 것도 아닙니다. `market_structure_risk_tags`나 누락 증거가 구성 종목, leader stocks가 불완전함을 보여 주면, 클라이언트와 사후 분석은 이를 강등된 테마 증거로 처리해야 합니다.

스냅샷 필드의 `provider` / `dataset`은 시장 구조 추출 경로의 메타데이터에서 나오며, 실행 후 영속화된 증거에 해당합니다. LLM provider/model 라우팅, `base URL` 해석, `.env` 재기록 또는 설정 마이그레이션에 관여하지 않으며, 검증 가능한 범위는 `src/schemas/market_structure.py`를 참고하세요.

## 경보, 알림과 포트폴리오 위험

- 종목 수준의 실제 경보 트리거는 같은 종목의 latest active 신호를 우선 연결하고, 저민감도 `decision_signal_summary`를 `alert_triggers.diagnostics`에 기록합니다.
- active 신호가 없으면 경보 worker는 최소한의 `source_type=alert/action=alert` 신호만 생성합니다.
- 경보 신호의 `trace_id=alert-rule-<hash>`는 동일 출처 재시도의 best-effort 중복 제거에만 사용되며, active 신호 본체를 덮어쓰지 않습니다.
- 알림은 공개 요약 필드만 참조합니다: `action`, `horizon`, `reason`, `watch_conditions`, `risk_summary`, `source_report_id`.
- 알림의 `reason`은 마스킹 후 전체를 표시하여 고정 글자 수로 문장 중간에서 잘리지 않도록 합니다. `watch_conditions`와 `risk_summary`는 여전히 간결한 요약 상한을 유지합니다.
- 알림은 signal `metadata`, `evidence`, raw diagnostics, webhook URL, token 또는 cookie를 출력해서는 안 됩니다.
- `GET /api/v1/portfolio/risk`의 `decision_signal_risk`는 현재 보유 포지션의 active `sell/reduce/alert` 신호만 집계하며, 조회 실패 시 fail-open합니다.

경보와 알림에 대한 자세한 내용은 `docs/alerts.md`와 `docs/notifications.md`를 참고하세요.

## 사후 평가와 피드백

P5는 sidecar 테이블로 사용자 피드백과 사후 결과를 저장하며, `decision_signals` 주 테이블을 확장하지 않습니다:

- `decision_signal_feedback`은 각 신호의 최신 `useful|not_useful` 피드백, 선택적 원인/메모 및 출처를 저장합니다.
- `decision_signal_outcomes`는 `(signal_id, horizon, engine_version)` 기준으로 사후 평가 결과를 멱등적으로 저장합니다.
- 현재 `engine_version=decision-signal-v1`입니다.
- 사후 평가는 일봉으로 검증 가능한 `1d/3d/5d/10d`만 지원합니다. `intraday/swing/long`, 비방향성 액션, 가격 누락 및 forward bars 부족은 `eval_status=unable`과 명확한 `unable_reason`으로 기록됩니다.
- 평가 시 action, market, market_phase, source_type, source_agent, plan_quality, data_quality_level, holding_state 등 통계 차원을 고정하므로, 이력 통계는 이후의 live join에 의존하지 않습니다.

## 단일 종목 리뷰 요약 (ReviewMemory)

#1903은 P5 사후 데이터 위에 읽기 전용, 저민감도의 단일 종목 리뷰 요약을 추가하여, "계산은 되었지만 한 번도 소비되지 않은" outcome/feedback을 Agent 메모리로 다시 집계하고 결과 계층의 피드백 루프를 형성합니다:

- 읽기 전용 인터페이스 `GET /api/v1/decision-signals/stocks/{stock_code}/review`(선택적 `horizon=1d/3d/5d/10d` 필터)는 `DecisionSignalReviewMemory` 계약을 반환합니다: `stock_code`, `scope`, `sample_size`, `completed`, `hit_rate_pct`, `avg_return_pct`, `common_miss_reasons`, `confidence_adjustment`, `notes`. 집계는 `decision_signal_outcome_service.py` / `decision_signal_outcome_repo.py`에서 완료되며, agent 계층으로 들어가지 않습니다.
- 저민감도 경계: 계약에는 집계 값과 feedback `reason_code` 라벨만 포함되며, raw evidence, prompt 텍스트, 진단 정보, 보유 포지션 또는 feedback 메모 원문은 노출하지 않습니다.
- 보수적 판정: completed 샘플 < 10, unable 비율 > 50%, 또는 주된 데이터 품질이 `low/poor`이면 `confidence_adjustment`는 `observe`로 고정되고 `notes`가 원인 안내를 제공하며, 어떤 신뢰도 오프셋도 만들지 않습니다. 샘플이 충분하면 적중률에 따라 `upgrade`(≥60%)/`downgrade`(≤40%)/`neutral` 방향 제안을 제공하며, 여전히 관찰용으로만 사용됩니다.
- Agent 소비: `AGENT_MEMORY_ENABLED=true`일 때 `AgentMemory.get_decision_signal_review()`가 이 사전 요약을 읽고, `BaseAgent`가 독립된 `[Memory: decision-signal review]` section으로 prompt에 주입하며(AnalysisHistory 텍스트와 섞지 않음), "관찰용으로만 제공되며 매수/매도 강도의 근거로 사용하지 않음" 선언을 함께 붙입니다. flag가 꺼져 있으면 전체 경로의 동작은 이전과 완전히 같습니다.
- DecisionSignal의 비거래 경계는 바뀌지 않습니다: 과거 적중률이 우회적으로 포지션이나 매수/매도 강도 신호가 되어서는 안 됩니다.

## 마스킹과 저민감도 경계

신호 기록과 상태 업데이트는 `src/utils/sanitize.py`의 `sanitize_decision_signal_text()`와 `sanitize_decision_signal_payload()`를 사용합니다:

- 텍스트 필드, JSON 필드 및 표시용 짧은 텍스트는 기록 전에 마스킹됩니다.
- 민감한 key, Bearer, Authorization/Cookie header 또는 할당, token 형태의 문자열, webhook URL, URL userinfo, 그리고 민감한 query/fragment 파라미터를 포함한 URL을 커버합니다.
- 일반 증거 URL은 유지되어 출처를 추적할 수 있습니다.
- `trace_id`는 동일 출처 중복 제거 식별 필드입니다. 마스킹될 credential이 포함되어 있으면 API는 redaction으로 손상된 식별 값을 저장하는 대신 요청을 거부합니다.
- Web의 JSON 표시는 백엔드에서 이미 마스킹된 데이터만 표시하며, raw diagnostics나 설정 값을 다시 조합해서는 안 됩니다.

P7의 전역 수용 기준은 신호 풀, 알림 요약 및 Web 표시가 token, cookie, webhook URL, API key, 이메일 비밀번호 등 민감한 정보를 누출하지 않음을 확인하는 것입니다.

## 마이그레이션과 롤백

#1756은 SQLite에 대해 비파괴적 migration을 실행합니다.

마이그레이션 설명:

- 업그레이드 후 `.env`, `.env.example` 또는 Web 설정 항목을 추가할 필요가 없습니다.
- 기존 SQLite는 열이 없을 때만 `ALTER TABLE ADD COLUMN decision_profile`을 실행하며, `decision_signals`를 drop/rebuild하지 않고 이전 index도 삭제하지 않습니다.
- Migration은 profile-aware indexes를 멱등적으로 생성하고, `metadata_json`을 행 단위로 방어적으로 파싱합니다: 유효한 `metadata.decision_profile`만 정식 필드로 백필하며, invalid JSON, 비 object 또는 잘못된 profile은 `NULL`로 유지합니다. 시작 로그에는 backfilled, invalid JSON, non-object, invalid profile 및 skipped existing profile 통계가 기록되며, 이 통계는 진단용일 뿐 시작을 막지 않습니다.
- 오래된 이력 리포트는 일괄 백필되지 않습니다. 신호 목록 인터페이스를 명시적으로 호출하거나 Web AI 제안 페이지에서 출처 리포트 ID로 정확 조회 `source_type=analysis + source_report_id`를 트리거했는데 적중이 없을 때만 best-effort 지연 백필이 수행됩니다.
- 기존 `decision_signals`, feedback 및 outcome 데이터는 호환성을 유지합니다.

롤백 설명:

- 현재 `DECISION_SIGNAL_*` 스위치는 없습니다. 신호 추출/기록을 끄는 롤백 방법은 관련 코드를 revert하는 것입니다.
- 롤백 후에도 일반 리포트 저장, 경보 트리거, 알림 발송 및 포트폴리오 위험 주 흐름은 기존 경로대로 실행됩니다.
- 롤백은 이력 `decision_signals`, `decision_signal_feedback` 또는 `decision_signal_outcomes` 데이터를 자동으로 삭제하지 않습니다. 정리가 필요하면 유지 관리자가 별도로 데이터 정리 전략을 수립해야 합니다.
