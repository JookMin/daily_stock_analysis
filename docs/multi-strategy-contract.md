# 다중 전략 투자 제안 계약: Baseline 의미, Phase 1 수렴, Phase 2/3/4 경계

이 페이지는 Issue #1964「다중 전략 투자 제안」의 주제별 문서로, 2개 이상의 전략/스킬(skill) 관점이 시스템 안에서 갖는 **의미 수렴 경계**를 기록합니다: 유효 증거 집합, 무효 관점 격리, 진영 분류, 합의도, 소비 면 간 일관성. Baseline은 계약 경계와 현황 점검을 담당합니다. Phase 1은 Baseline 계약 안에서 유효 증거 집합 분류, `strategy_synthesis` 결정론적 합성, DecisionAgent prompt 수렴, 네 가지 renderer 일관성 및 E2E 반례 커버만 완료합니다. Phase 1.5는 Phase 1 계약 위에 통제된 협업 추론 v0(mediator_v0)를 추가하며, 충돌 의제, 전략 응답, softened 수정 및 신뢰도 할인 사유만 기록합니다. Phase 1.6은 주입 가능한 LLM mediator v1(llm_mediator_v1)을 추가하며, schema상 합법적인 구조화 수정만 허용하고 누락, 예외 또는 범위 초과 시 v0로 폴백합니다. Phase 1.7은 주입 가능한 strategy self-review v2(self_review_v2)를 추가하며, 충돌에 참여한 전략만 고정 schema에 따라 자가 검토하도록 허용하고, 어느 참여자든 범위를 넘으면 전체 회차를 baseline으로 폴백합니다. Phase 1.8은 수정 투영 v3(revision_projection)를 추가하며, softened 수정을 채택한 후의 종합 신호, 신뢰도 및 충돌 상태만 미리 보여 줄 뿐 권위 있는 `final_signal`을 덮어쓰지 않습니다. Phase 1.9는 설정 가능한 다중 라운드 협업 추론 v4(multi_round_v4)를 추가하며, `max_rounds`에 따라 구조화 수정을 이어가고 `round_history`를 유지하며, 어느 라운드든 범위를 넘으면 직전 라운드의 검증된 결과로 돌아갑니다. Phase 2는 Phase 1/1.5/1.6/1.7/1.8/1.9 계약 아래에서 2–4개 전략의 동시 스케줄링과 단계 스케줄링만 추가합니다. Phase 3는 Phase 2 위에 프런트엔드 다국어 완전 표시만 보완합니다. Phase 4는 같은 `CONTRACT_VERSION = "1.0"` 안에서 실제 Skill Outcome 가중치 피드백 루프만 보완합니다. Baseline의 모든 제약은 이후 Phase에 영구적으로 적용되며, Phase N은 Baseline에 이미 고정된 경계를 조용히 완화해서는 안 됩니다.

## Skill opinion 샘플 경계(Issue #1904 P2 PR1)

`AgentRuntimeFacts.skill_opinions`는 individual SkillAgent의 저민감도 필드만 투영합니다: `skill_id`, canonical `signal`, `confidence` 및 opinion 시각. `skill_consensus` / `strategy_consensus`, DecisionAgent, 기본 Agent 및 Invalid Opinion은 모두 이 집합에 들어갈 수 없습니다. 같은 실행에서 같은 `skill_id`의 유효 관점이 여러 개 나오면 마지막 것만 유지합니다. SkillAgent는 처음 파싱할 때 숫자가 아니거나, 유한하지 않거나, `[0, 1]`을 벗어나는 confidence를 반드시 거부해야 합니다. AgentOpinion은 RuntimeFacts의 방어적 검증을 위해 입력 합법성 표시를 유지하며, 잘못된 입력을 clamp한 뒤 유효 샘플로 계속 사용하는 것은 금지됩니다.

분석 이력이 성공적으로 저장된 후 Pipeline은 best-effort 방식으로 `skill_opinion_samples` sidecar를 기록합니다. 상위 이력 존재 여부 검사와 샘플 삽입은 반드시 같은 SQLite 원자적 쓰기 트랜잭션 안에 있어야 하며, 이력 삭제도 같은 쓰기 트랜잭션과 locked retry를 재사용합니다. 삽입과 삭제 중 어느 쪽이 먼저 실행되든 고아 샘플을 남겨서는 안 됩니다. 멱등 키는 `(analysis_history_id, skill_id, sample_schema_version)`이며, 반복 실행이 처음 저장된 불변 샘플을 덮어써서는 안 됩니다. 쓰기 실패는 저민감도 오류 유형만 기록하며, 리포트, 이력 레코드 또는 DecisionSignal 주 흐름을 실패시켜서는 안 됩니다.

현재 `sample_schema_version=skill-opinion-sample-v1`입니다. `skill_version`과 `horizon`은 빈 값 호환 자리로만 유지됩니다. 기존 Skill 정의와 SkillAgent 출력에는 신뢰할 수 있는 버전 및 주기 계약이 없으므로, 이 단계에서는 LLM `raw_data`에서 추측하거나 위조해서는 안 됩니다. PR1은 outcome을 생성하지 않고, skill 성과 통계를 제공하지 않으며, `get_skill_summary()`를 구현하지 않고, `AgentMemory` / `SkillAggregator` 가중치도 바꾸지 않습니다.

## Skill Opinion Outcome 경계(Issue #1904 P2)

`skill_opinion_outcomes`는 불변 `skill_opinion_sample` 한 건이 하나의 `horizon`, 하나의 `engine_version`에서 갖는 독립적인 사후 결과를 나타내며, 고유 키는 `(skill_opinion_sample_id, horizon, engine_version)`입니다. 초기 horizon은 `1d`, `3d`, `5d`, `10d`만 허용합니다. 실행마다의 `limit`은 처리 대기 중인 `sample × horizon` outcome key 수를 제한하며, sample 수가 아닙니다. 명시적인 빈 horizons, 공백 skill/stock 필터 및 범위를 벗어난 limit은 반드시 fail closed해야 하며, 전체 실행으로 퇴화해서는 안 됩니다.

각 outcome은 sample 자체의 canonical `signal`만 사용하며, 최종 Agent decision, `skill_consensus` 또는 다른 skill의 signal을 읽어서는 안 됩니다. `strong_buy` / `buy`는 bullish로, `strong_sell` / `sell`은 bearish로 평가합니다. 방향 수익이 0보다 엄격히 클 때만 `hit`이며, 수익 0은 `miss`입니다. `hold`는 가격 구간이 완전해진 후 `observational`로 저장되며, 방향 정확도를 산출하지 않습니다.

과거 분석 날짜는 `enhanced_context.date`에서 가져오며, 없을 때만 이력 레코드 생성 날짜로 폴백합니다. Backtest와 Outcome은 종목 식별 해석, 지원되는 이전 시장 스냅샷 재구성 및 권위 있는 시작 session 판정을 공유합니다. 시장이 일치하고 합법적인 `market_phase_summary.effective_daily_bar_date`를 우선 사용하며, 이 필드가 없으면 phase와 거래일 캘린더로 시작점을 증명할 수 있을 때만 추론하고, 그렇지 않으면 fail closed하며 임의의 더 이른 로컬 일봉을 선택하는 것은 허용되지 않습니다. Outcome은 판정을 통과한 `expected_start_date`만 받습니다. Backtest는 기존 이력과의 호환을 위해, session이 아닌 `effective_daily_bar_date`에 해당하는 정확한 로컬 bar가 이미 존재할 때 명시적 `backtest_start_date`로 읽기 전용 재생을 할 수 있습니다. 이 fallback은 권위 있는 Outcome 샘플에 속하지 않으며, 무효 날짜 refill을 트리거하지 않고, Skill Outcome 통계나 가중치 보정에도 들어가지 않습니다. 공유 구간 resolver는 지정된 시작점에서 완전한 구간을 우선하며, 시작 bar와 forward bars는 반드시 같은 stored code shape에서 와야 하고, 후보 간에 이어 붙여서는 안 됩니다.

Outcome의 경우 권위 있는 시작 session은 확정되었지만 해당 시작 bar가 아직 기록되지 않았거나 향후 로컬 일봉이 부족하면, 재시도 가능한 `pending`으로 저장합니다. 후보 key는 마지막 시도 시각(outcome이 없으면 sample 생성 시각) 기준으로 공정하게 스케줄링됩니다. 재시도할 때마다 `pending.updated_at`을 갱신하고 대기열 끝으로 옮겨, 계속 새로 추가되는 누락 key가 이전 재시도를 굶기지 않도록 하고 재시도가 새 샘플을 역으로 막지도 않도록 합니다. 손상되었거나 분석 날짜보다 늦은 `effective_daily_bar_date`, 종목 시장과 스냅샷 시장의 충돌, 그리고 신뢰할 수 있는 phase와 거래일 캘린더로 시작점을 증명할 수 없는 경우 등 영구적으로 무효한 메타데이터는 종결 상태 `unable`로 저장하며, `missing_start_bar`로 위장해 계속 재시도해서는 안 됩니다. 같은 engine version에서는 `pending`만 업데이트할 수 있으며, `evaluated`, `observational`, `unable`은 모두 덮어쓸 수 없습니다. 규칙이 바뀌면 반드시 engine version을 올려야 합니다. 이력 삭제는 같은 쓰기 트랜잭션 안에서 outcome → sample → history 순으로 명시적으로 정리하며, SQLite 외래 키 스위치에 의존할 수 없습니다.

Outcome 핵심 단계(#2116)는 이미 병합된 #2073을 바탕으로 Outcome evaluator, repository 및 service 핵심만 제공하며, 당시에는 성과 통계, 샘플 충분도, 순위 또는 가중치 조정을 포함하지 않았습니다. 이후의 읽기 전용 통계 단계는 다음 절에서 별도로 정의합니다. 이 단계에서도 여전히 관리자 API, Schema, OpenAPI 또는 주 Pipeline 자동 트리거를 추가하지 않으며, 런타임 가중치도 조정하지 않습니다. 이후 운영 진입점이 필요하다면 실제 호출자와 권한 계약을 근거로 별도로 검토해야 합니다.

### Skill Opinion Outcome 성과 통계

Outcome 통계는 읽기 전용 데이터 면이며, `skill_id + horizon + engine_version` 기준으로 독립적인 bucket을 나눕니다. 어떤 bucket도 같은 skill의 다른 horizon, 다른 skill, 다른 engine version 또는 전역 샘플을 빌려 지표를 잠금 해제할 수 없습니다. 현재 고정 기준은 `evaluated >= 30`입니다. individual skill opinion 자체의 signal로 산출된 `hit` / `miss`만 evaluated에 포함되며, `pending`, `observational` 및 `unable`은 개수만 유지하고 샘플 충분도에는 포함되지 않습니다.

샘플이 부족하면 bucket의 `sample_status`는 `observational`이며, 개수는 계속 반환되지만 `hit_rate_pct`, `miss_rate_pct`, `avg_directional_return_pct` 및 `unable_rate_pct`는 모두 `null`이고, 순위를 출력하거나 가중치를 추론해서는 안 됩니다. 샘플이 충분하면 hit/miss rate는 `hit + miss`를 분모로 하고, 평균 방향 수익은 evaluated rows만 사용합니다. unable rate는 종결 레코드 `evaluated + observational + unable`을 분모로 하며, 임시 `pending`이 영구 실패 비율을 희석해서는 안 됩니다.

읽기 전용 통계 단계(PR #2119) 자체는 `BacktestService.get_skill_summary()`, `AgentMemory` 또는 `SkillAggregator`를 수정하지 않으며, API, Pipeline 자동 트리거 및 Web 표시도 추가하지 않습니다. 이 페이지 뒤쪽의 Phase 4는 이 통계 계약 위에 보수적인 런타임 가중치를 별도로 연결합니다. 현재 조합 구현은 이미 영속화된 Outcome을 읽기 전용으로 소비할 뿐, evaluator를 자동으로 트리거하는 책임은 지지 않습니다.

## 용어와 경계

현재 저장소에는 opinion / signal / consensus / synthesis라는 이름의 데이터 면이 여러 개 있으므로, Baseline은 먼저 이를 구분하여 기존 런타임 구조를 향후 phase로 잘못 기술하지 않도록 해야 합니다.

| 용어 | 현재 의미 | 현재 주요 소비자 | Baseline 경계 |
| --- | --- | --- | --- |
| `AgentOpinion` | `src/agent/protocols.py`에서 모든 Agent(SkillAgent, TechnicalAgent, IntelAgent, RiskAgent, DecisionAgent 포함)가 산출하는 관점 데이터 클래스로, `agent_name` / `signal` / `confidence` / `reasoning` / `key_levels` / `raw_data`를 포함합니다. | Orchestrator, Aggregator, DecisionAgent, Disagreement, Renderer | 원시 관점 담체로 기록합니다. Baseline은 필드를 추가하지 않으며, `AgentOpinion`을 두 종류로 분리하지도 않습니다. |
| `StrategyOpinion` | `src/agent/protocols.py`의 내부 정규화 뷰로, `skill_id` / `signal` / `original_signal` / `invalid_signal`을 포함하며 Aggregator/Synthesizer 내부에서만 사용됩니다. | `SkillAggregator`, `ConflictDetector`, `StrategySynthesizer` | 내부 계산용 정규화 뷰로 기록하며, `ctx.opinions`, 공개 payload, DecisionAgent prompt에 들어가지 않습니다. |
| Signal / Canonical Signal | 매매 신호 정규화 라벨로, Canonical 값은 `strong_buy` / `buy` / `hold` / `sell` / `strong_sell` 다섯 개의 소문자 문자열로 한정됩니다. | 전체 경로 | 하위의 모든 계산에서 허용되는 유일한 입력 형태로 기록합니다. 대문자 별칭, `"strong buy"`, Signal 열거형 원값은 모두 먼저 `normalize_strategy_signal()`을 거쳐 canonical로 변환한 뒤 계산에 참여해야 합니다. |
| Valid Opinion / Invalid Opinion | `is_valid_strategy_signal(signal) == True`를 통과하고 `invalid_signal=True`로 표시되지 않은 관점은 Valid이며, 나머지는 Invalid입니다. | Orchestrator 분류, Aggregator, DecisionAgent | 계약 계층의 합법/비합법 판정으로 기록합니다. Baseline은 판정 함수와 의미만 정의하며, 분류 위치는 미리 정하지 않습니다. |
| Evidence Chain | DecisionAgent prompt와 `strategy_synthesis` 수치 계산에 들어가는 **유효 관점 집합**. | DecisionAgent, Aggregator | 의사결정 입력 면으로 기록합니다. Baseline은 Evidence Chain이 Valid Opinion으로만 구성되며 Invalid가 섞여서는 안 된다고 규정합니다. |
| Diagnostics | 무효 관점의 진단 보관 위치로, 로그, 디버깅, 사용자에게 보이는 "추가로 N개 전략 파싱 실패" 개수에만 사용됩니다. | Renderer 표시, 로그 | 진단 면으로 기록합니다. Baseline은 Invalid가 반드시 Diagnostics로 가야 하며, 조용히 `hold`로 변환되어 Evidence Chain에 섞여서는 안 된다고 규정합니다. |
| `strategy_synthesis` | `dashboard.strategy_synthesis` 최상위 payload로, `final_signal` / `consensus_level` / `conflict_severity` / `supporting_skills` / `opposing_skills` / `summary_params`를 포함합니다. | Markdown, WeChat, Notification, History 네 가지 renderer | 공개 저민감도 payload로 기록합니다. Baseline은 이 payload가 **유일한 권위 있는 합성 출처**이며, LLM dashboard가 역으로 덮어써서는 안 된다고 규정합니다. |
| `disagreement_summary` | `ctx.meta["agent_disagreement_summary"]`, `build_agent_disagreement_summary()`에서 나온 저민감도 Agent 간 의견 차이 요약입니다. | DecisionAgent prompt, 로그 | 의사결정 경로의 힌트 면으로 기록합니다. Baseline은 Valid Opinion으로만 bucket을 만들며, Invalid가 `bullish_agents` / `bearish_agents` / `neutral_agents`에 들어가서는 안 된다고 규정합니다. |
| Consensus Level | `strategy_synthesis.consensus_level`, 값은 `high` / `medium` / `low` / `insufficient`입니다. | Renderer 표시, Aggregator 내부 판정 | 합의도 열거형으로 기록합니다. Baseline은 valid가 1개 이하이거나 `sum(confidence) == 0`이면 `insufficient`를 강제하며, `high`를 출력해서는 안 된다고 규정합니다. |

## Baseline 범위와 비목표

Baseline의 목표는 Phase 1/2/3/4가 PR마다 "유효 관점", "합의", "지지 측"을 다시 정의하는 대신, 모두 같은 의미 계약에 기반해 런타임 변경을 설계하도록 하는 것입니다.

- Baseline은 SkillAgent → Orchestrator → Aggregator → Synthesizer → DecisionAgent → Disagreement → Renderer 일곱 개 소비 면의 의미 수렴 경계를 다룹니다.
- Baseline은 Canonical Signal 열거형, Valid/Invalid 판정 함수, Evidence Chain / Diagnostics 분리 원칙, 동적 이분 진영 의미, 합의 기준 단계, `strategy_synthesis` payload schema, 불변식 목록 및 반례 매트릭스를 고정합니다. Phase 1은 이 경계들의 첫 번째 코드 구현입니다.
- Baseline은 동시 스케줄링, 프런트엔드 다국어 완전 표시, 가중치 백테스트 피드백을 도입하지 않습니다. 이는 Phase 2/3/4로 남겨 둡니다.
- Baseline은 기존 `AgentOpinion` 필드를 바꾸지 않고, 데이터베이스 필드를 추가하지 않으며, API 반환 구조를 바꾸지 않고(`strategy_synthesis`는 이전 PR에서 이미 추가됨), 설정 항목을 추가하지 않습니다.
- Baseline은 계약을 범용 opinion registry로 확장하지 않습니다. `AgentOpinion` 구조는 기존 코드가 유지하며, 이 계약은 그 **의미 처리 흐름**만 규정합니다.

## Baseline 내부 계약

### Canonical Signal과 Valid 판정

Canonical Signal은 Baseline이 허용하는 **유일한 스코어링/가중/분류 입력 형태**입니다. 정규화 진입점은 `src/agent/protocols.py`의 두 함수입니다:

- `normalize_strategy_signal(signal)`은 `(canonical, invalid, original)` 3-튜플을 반환합니다. `Signal` 열거형, 대소문자 문자열, `"strong buy"` / `"strong-buy"` 별칭을 받아 canonical 집합으로 통일해 매핑합니다. 매핑할 수 없으면 `invalid=True`이고, `canonical`은 `default`(기본값 `"hold"`)로 퇴화하지만 **반드시** `invalid=True`와 함께 하위로 전달되어야 하며 단독으로 사용되어서는 안 됩니다.
- `is_valid_strategy_signal(signal)`은 Baseline 전체 경로의 합법성 판정에 대한 **단일 원본**입니다. 어떤 모듈이든 "이 opinion이 Evidence Chain에 들어갈 자격이 있는지"를 판단할 때는 반드시 이 함수를 호출해야 합니다.

Baseline은 `_STRATEGY_SIGNAL_ALIASES` 외에 두 번째 canonical 매핑 표를 유지하는 것을 금지합니다. ConflictDetector와 Synthesizer 내부의 `strategy_signal_score(canonical)`는 canonical 값만 받으며, `op.original_signal`이나 대소문자 변형으로 표를 조회하는 것은 금지됩니다.

### Evidence Chain과 Diagnostics 분리

Baseline은 다음을 규정합니다:

- **Evidence Chain은 Valid Opinion 집합이며 오직 그것뿐입니다**. DecisionAgent prompt, `strategy_synthesis` 수치 계산, `disagreement_summary` bucket 구성은 모두 같은 Evidence Chain에서 읽어야 합니다.
- **Invalid Opinion은 반드시 Diagnostics로 가야 합니다**(`ctx.meta["invalid_opinions"]` 또는 동등한 필드). 로그, 진단, 사용자에게 보이는 "추가로 N개 전략 파싱 실패" 개수에만 사용됩니다.
- 두 집합은 **서로 배타적이며 합집합이 전체를 포괄합니다**. opinion 하나는 Evidence Chain에 있거나 Diagnostics에 있어야 하며, 동시에 나타나거나 둘 다에 없어서는 안 됩니다.
- Invalid Opinion은 조용히 `hold`로 변환되거나 / `confidence` 원값을 유지하거나 / 익명으로 `bullish_agents` / `bearish_agents` / `neutral_agents` bucket에 섞여서는 **안 됩니다**.

Diagnostics 구조:

```python
ctx.meta["invalid_opinions"] = [
    {
        "agent_name": str,          # 원래 agent_name
        "raw_signal": str | None,   # 원래 signal 리터럴(정규화 전)
        "confidence": float,        # 원래 confidence, 진단 전용이며 어떤 계산에도 참여하지 않음
        "reason": str,              # "missing_signal" | "unrecognized_signal" | "invalid_flag"
    },
    ...
]
```

Baseline은 이 구조만 규정하며, 분류가 일어나는 **코드 위치**는 규정하지 않습니다. Phase 1에서 분류를 Orchestrator에 둡니다.

### 동적 이분 진영(Supporting / Opposing)

최종 신호 `final_signal`과 canonical score `final_score = strategy_signal_score(final_signal)`가 주어지면, 각 Valid Opinion `op`에 대해 `op_score = strategy_signal_score(op.signal)`을 계산합니다:

- **`final_signal == "hold"`(즉 `final_score == 3.0`)일 때**:
  - `op_score == 3.0` → `supporting_skills`
  - `op_score != 3.0` → `opposing_skills`(이의와 의견 차이로 수용하여, 관망 및 의견 차이 관점이 조용히 버려지지 않도록 하고 표시 시 이의의 배경이 사라지지 않도록 함)

- **`final_signal`이 방향성 신호(`strong_buy` / `buy` / `sell` / `strong_sell`)일 때**:
  - 같은 방향(둘 다 강세 또는 둘 다 약세)이고 `abs(op_score - final_score) ≤ 1.0` → `supporting_skills`
  - 반대 방향이고 `abs(op_score - final_score) ≥ 2.0` → `opposing_skills`
  - 나머지(`abs(diff) < 2.0`이면서 같은 방향이 아님) → `opposing_skills`(이의에 포함하여 세 번째 진영 `neutral_skills`를 차단)

Baseline은 **`neutral_skills`를 payload의 정식 필드로 두지 않는다**고 명시합니다. 각 Valid Opinion은 반드시 `supporting_skills` 또는 `opposing_skills` 중 **정확히** 하나에 들어가야 하며, 분류 결과의 총수는 `summary_params.opinion_count`와 같아야 합니다.

### 합의도 기준

Baseline은 valid 샘플 수에 따른 단계로 합의도를 판정하도록 고정합니다:

| valid 수 | consensus_level | 설명 |
| --- | --- | --- |
| 0 | `insufficient` | 종합할 증거가 없으며, final_signal은 `hold`로 강제되고 `confidence=0.0` |
| 1 | `insufficient` | 단일 샘플은 "합의"를 구성하지 않으므로, final과 완전히 일치하더라도 `high`를 출력해서는 안 됨 |
| ≥ 2, `sum(confidence) == 0` | `insufficient` | 유효 증거의 신뢰도가 0이므로 합의를 세울 수 없음 |
| ≥ 2, `sum(confidence) > 0` | aligned_ratio 판정으로 진입 | 아래 표 참고 |

Aligned Ratio 판정(valid ≥ 2이고 `sum(confidence) > 0`):

| 조건 | consensus_level |
| --- | --- |
| `conflict_severity == "high"` | `low` |
| `aligned_ratio ≥ 2/3`이고 `conflict_count == 0`(`conflict_severity == "none"`과 동등) | `high` |
| `conflict_severity == "medium"`이고 `aligned_ratio < 0.5` | `low` |
| 그 외 | `medium` |

여기서 `aligned = final_signal과 같은 방향이고 score 거리 ≤ 1.0인 valid 수`, `aligned_ratio = aligned / len(valid)`입니다.

Baseline은 `sum(...) or 1.0` 같은 대체 처리로 0 가중치를 분모 1로 가리는 것을 금지합니다. 0 가중치는 반드시 명시적으로 `insufficient` 분기로 가야 하며, `final_signal`을 `hold`로 되돌려야 합니다.

### `strategy_synthesis` Payload Schema

```json
{
  "final_signal": "hold",                 // canonical signal
  "weighted_score": 3.0,                  // 소수점 4자리 유지
  "confidence": 0.72,                     // 할인 후 신뢰도
  "original_confidence": 0.80,            // 할인 전 가중 신뢰도
  "conflict_count": 0,
  "conflict_severity": "none",            // none | low | medium | high
  "conflicts": [ /* ConflictDetector가 출력한 dict 목록 */ ],
  "supporting_skills": [ /* opinion item */ ],
  "opposing_skills":   [ /* opinion item */ ],
  "consensus_level": "high",              // high | medium | low | insufficient
  "summary_key": "strategy_synthesis.no_conflicts",   // 동적 i18n 요약 키 이름, 합의 및 충돌 상태에 따라 결정
  "summary_params": {
    "opinion_count": 2,                   // valid 샘플 수(Evidence Chain 크기)
    "total_opinion_count": 4,             // valid + invalid(분류 전 원시 입력 총수)
    "invalid_opinion_count": 2,           // Diagnostics 길이
    "final_signal": "hold",
    "consensus_level": "high",
    "conflict_severity": "none",
    "conflict_count": 0
  },
  "deliberation": {                       // 선택 사항, material conflicts에서만 트리거
    "status": "completed",
    "mode": "multi_round_v4",
    "rounds": 2,
    "agenda": [ /* conflict agenda item */ ],
    "responses": [ /* per-agenda participant response */ ],
    "summary": {
      "resolution_status": "partially_resolved",
      "resolved_conflict_count": 0,
      "unresolved_conflict_count": 1,
      "minority_view_preserved": true,
      "confidence_adjustment": -0.06,
      "confidence_adjustment_reason_key": "deliberation.confidence.high_partially_resolved"
    },
    "round_history": [
      {
        "round": 1,
        "source_mode": "mediator_v0",
        "status": "baseline",
        "changed_response_count": 2,
        "confidence_adjustment": -0.06
      },
      {
        "round": 2,
        "source_mode": "multi_round_v4",
        "status": "accepted",
        "changed_response_count": 1,
        "confidence_adjustment": -0.09
      }
    ]
  },
  "revision_projection": {                // 선택 사항, deliberation이 있을 때만 생성되는 preview
    "status": "computed",
    "mode": "preview_only",
    "source_mode": "mediator_v0",
    "projected_signal": "hold",
    "projected_weighted_score": 3.0,
    "projected_confidence": 0.6696,
    "projected_original_confidence": 0.72,
    "projected_conflict_count": 1,
    "projected_conflict_severity": "medium",
    "projected_consensus_level": "low",
    "changed_skill_count": 2,
    "changed_skills": ["trend_v1", "theme_v1"],
    "final_signal_overridden": false
  }
}
```

Opinion Item 구조(`supporting_skills` / `opposing_skills`의 각 요소):

```json
{
  "skill_id": "trend_v1",
  "agent_name": "skill_trend_v1",
  "signal": "hold",              // canonical
  "confidence": 0.80,            // 소수점 4자리 유지
  "reasoning": "...",
  "score_adjustment": 0,
  "conditions_met": []
}
```

Baseline은 `strategy_synthesis`가 **SkillAggregator의 결정론적 알고리즘이 산출하는 유일한 권위 있는 합성 결과**라고 명시합니다. Orchestrator의 `_collect_strategy_synthesis()`는 반드시 `ctx.get_data("skill_consensus")`의 synthesis를 우선 사용해야 하며, SkillAggregator가 산출하지 않은 경우에만 `ctx.opinions`의 `skill_consensus` opinion으로 폴백할 수 있습니다. **LLM이 반환한 dashboard는 `dashboard.strategy_synthesis`를 덮어쓰거나 수정해서는 안 됩니다**. `normalize_dashboard_payload`는 LLM 출력을 받으면 LLM 측의 `strategy_synthesis` 필드를 제거하여, LLM 환각이 권위 있는 합성 결과를 오염시키지 않도록 해야 합니다.

### Strategy Deliberation v0(Phase 1.5)

`strategy_synthesis.deliberation`은 선택적인 협업 추론 블록으로, 중·고강도 충돌이나 명확한 핵심 충돌 유형이 나타날 때만 생성됩니다. v0는 결정론적 `mediator_v0`를 사용하며, LLM을 호출하지 않고, 전략끼리 자유롭게 대화하게 하지 않으며, 원시 opinion을 수정하지 않고, `final_signal`을 다시 계산하지 않습니다. 그 역할은 충돌을 감사 가능한 의제로 바꾸고, 전략 응답, 경량 수정 및 종합 신뢰도 할인 사유를 기록하는 것입니다.

트리거 조건:

- `len(valid_opinions) >= 2`
- 그리고 `severity in {"medium", "high"}`인 conflict가 있거나, conflict type이 `directional_opposition` / `high_confidence_dissent`에 속함

v0 revision은 다음만 허용합니다:

- `unchanged`: 원래 관점을 유지합니다.
- `softened`: confidence만 낮추거나, `strong_buy -> buy`, `strong_sell -> sell`로 바꿉니다. `buy` / `sell` / `hold`는 반전하지 않으며 confidence만 낮출 수 있습니다.

v0가 명시적으로 금지하는 것:

- `reversed`: 관점을 반전해서는 안 됩니다.
- `final_signal`을 다시 계산하는 것.
- 다중 라운드 debate, 동시 스케줄링, 프런트엔드 표시 또는 새 설정 항목을 도입하는 것.

`deliberation.summary.confidence_adjustment`는 `StrategySynthesizer`가 원래 conflict severity에 따라 할인한 뒤의 추가적인 보수적 할인으로만 사용됩니다. 고충돌이 부분적으로 완화되면 기본 약 `-0.06`, 완화되지 않으면 약 `-0.08`입니다. 중충돌이 부분적으로 완화되면 기본 약 `-0.04`, 완화되지 않으면 약 `-0.05`입니다. 이 필드는 반드시 payload에 유지되어야 하며, 이후 renderer나 Web UI가 "왜 신뢰도가 추가로 하향되었는지"를 표시할 수 있도록 합니다.

### LLM Mediator v1(Phase 1.6)

`llm_mediator_v1`은 `StrategyDeliberation`의 주입 가능한 강화 모드이며, 기본 런타임 동작이 아닙니다. 호출자는 `StrategySynthesizer(deliberation_mediator=...)`에 `LLMDeliberationMediator`를 주입할 수 있으며, 이 mediator가 먼저 v0 baseline agenda를 생성한 뒤 저민감도 구조화 opinions/conflicts/baseline payload를 LLM callable에 보냅니다. LLM은 같은 schema의 JSON 객체만 반환할 수 있습니다. 텍스트, 잘못된 JSON, 필드 누락, ID 드리프트 또는 범위를 넘는 revision을 반환하면 무조건 v0로 폴백해야 합니다.

v1 schema guard:

- `agenda`는 v0의 `agenda_id` 집합을 유지해야 하며, 참여자를 추가, 삭제 또는 교체해서는 안 됩니다.
- `responses`는 v0의 `(agenda_id, skill_id)` 집합을 모두 다뤄야 하며, 참여하지 않은 전략을 추가해서는 안 됩니다.
- `revision`은 `unchanged` / `softened`만 허용하며, `reversed`는 계속 금지됩니다.
- v0 baseline에서 이미 `softened`인 response는 계속 `softened`를 유지해야 하며, original signal을 복원해서는 안 되고, `revised_confidence`가 baseline의 검증된 값보다 높아서는 안 됩니다.
- v0 baseline에서 `unchanged`인 response는 그대로 유지하거나 원래 규칙에 따라 계속 `softened`할 수 있습니다. signal을 반전하거나 confidence를 높여서는 안 됩니다.
- `summary.confidence_adjustment`는 v0 baseline보다 더 낙관적이어서는 안 되며, 1회 추가 할인의 하한은 `-0.10`으로, LLM이 결정론적 할인을 취소하지 못하도록 합니다.

v1 출력이 검증을 통과하면 `deliberation.mode="llm_mediator_v1"`이며, 그렇지 않으면 `mediator_v0` 출력을 유지합니다. v1은 여전히 전략 agent 자가 검토를 호출하지 않고, 다중 라운드 debate를 하지 않으며, `final_signal`을 다시 계산하지 않고, 설정 항목도 추가하지 않습니다.

### Strategy Self-Review v2(Phase 1.7)

`self_review_v2`는 `StrategyDeliberation`의 주입 가능한 자가 검토 모드이며, 기본 런타임 동작이 아닙니다. 호출자는 `StrategySynthesizer(deliberation_mediator=...)`에 `StrategySelfReviewMediator`를 주입할 수 있으며, 이 mediator가 먼저 baseline deliberation(`mediator_v0` 또는 검증을 통과한 `llm_mediator_v1`일 수 있음)을 가져온 뒤, 각 baseline response의 `(agenda_id, skill_id)`에 따라 자가 검토 callable을 호출합니다. 향후 이 callable은 실제 충돌에 참여한 strategy agent가 실행할 수 있습니다. 현재 계약은 입력/출력과 강등 동작만 규정합니다.

v2 self-review guard:

- 각 baseline response는 반드시 자신의 response JSON만 반환해야 하며, 다른 전략의 응답을 수정해서는 안 됩니다.
- 반환된 `agenda_id` / `skill_id`는 baseline response와 완전히 일치해야 합니다.
- `revision`은 여전히 `unchanged` / `softened`만 허용하며, `reversed`는 계속 금지됩니다.
- baseline이 이미 `softened`이면 `unchanged`로 되돌리거나, original signal을 복원하거나, baseline `revised_confidence`를 높여서는 안 됩니다.
- baseline이 `unchanged`이면 그대로 유지하거나 원래 규칙에 따라 계속 `softened`할 수 있습니다. signal을 반전하거나 confidence를 높여서는 안 됩니다.
- v2가 검증을 통과한 responses로 summary를 다시 계산할 때, 최종 `confidence_adjustment`는 입력 baseline보다 더 낙관적이어서는 안 됩니다.
- 어느 참여자든 누락, 잘못된 JSON, ID 드리프트, 권한 밖 수정 또는 `reversed` 시도가 있으면 전체 회차의 self-review를 baseline deliberation으로 폴백하며, 일부만 유효한 자가 검토를 섞는 것은 금지됩니다.

v2 출력이 검증을 통과하면 `deliberation.mode="self_review_v2"`입니다. v2는 여전히 한 라운드만 수행하며, 동시 스케줄링을 추가하지 않고, `final_signal`을 다시 계산하지 않으며, 원시 opinion을 바꾸지 않고, 설정 항목도 추가하지 않습니다.

### Revision Projection v3(Phase 1.8)

`strategy_synthesis.revision_projection`은 선택적인 미리보기 블록으로, `deliberation`이 있을 때만 `StrategySynthesizer`가 계산합니다. v0/v1/v2 schema guard를 이미 통과한 `responses`를 읽어, `revision="softened"`인 응답을 임시 `StrategyOpinion` 사본에 적용한 뒤 confidence-weighted score로 새로운 종합 결과를 미리 보여 줍니다.

v3 출력 경계:

- `revision_projection.mode`는 `preview_only`로 고정됩니다.
- `source_mode`는 투영 출처를 기록합니다: `mediator_v0` / `llm_mediator_v1` / `self_review_v2`.
- `projected_signal` / `projected_weighted_score` / `projected_confidence`는 softened 수정을 채택한 후의 미리보기 결과만 설명합니다.
- `projected_conflict_count` / `projected_conflict_severity` / `projected_consensus_level`은 임시 수정 사본을 기준으로 다시 감지하며, 원래 conflicts를 다시 쓰지 않습니다.
- `changed_skill_count` / `changed_skills`는 실제로 softened된 전략만 집계합니다.
- `final_signal_overridden`은 반드시 `false`로 고정되어야 하며, v3가 권위 있는 최종 신호를 덮어쓰지 않음을 명확히 합니다.

v3가 명시적으로 금지하는 것:

- `projected_signal`을 최상위 `final_signal`에 다시 쓰는 것.
- `projected_weighted_score`를 최상위 `weighted_score`에 다시 쓰는 것.
- `projected_confidence`를 최상위 `confidence`에 다시 쓰는 것.
- `deliberation`이 없는 상황에서 빈 projection을 출력하는 것.
- v0/v1/v2 guard를 거치지 않은 자유 텍스트, 반전된 신호 또는 새로 추가된 전략 응답을 받아들이는 것.

v3는 투영 진입점에서 `original_signal`, 허용되는 softened signal 및 `revised_confidence` 상한을 다시 대조합니다. 호출자가 내장 mediator guard를 사용하지 않은 사용자 정의 결과를 주입하더라도, 더 공격적인 response를 임시 opinion 사본에 적용하지 않습니다.

### Configurable Multi-Round Deliberation v4(Phase 1.9)

`multi_round_v4`는 `StrategyDeliberation`의 주입 가능한 다중 라운드 강화 모드이며, 기본 런타임 동작이 아닙니다. 호출자는 `StrategySynthesizer(deliberation_mediator=...)`에 `MultiRoundDeliberationMediator`를 주입하고, 생성자 인자로 다음을 설정할 수 있습니다:

- `fallback`: 첫 라운드 baseline mediator로, `mediator_v0`, `llm_mediator_v1` 또는 `self_review_v2`일 수 있습니다.
- `max_rounds`: 총 라운드 수 상한, 범위 `1–4`. `1`은 fallback baseline만 유지하는 것과 동등합니다.
- `stop_when_stable`: 어떤 라운드에서 response 변화가 전혀 없을 때 조기 중단할지 여부이며, 기본적으로 켜져 있습니다.
- `round_completion(round_index, messages)`: 다음 라운드 구조화 수정 callable로, 같은 schema의 JSON만 반환할 수 있습니다.

v4 round guard:

- 각 라운드는 이전 라운드의 `agenda_id` 집합과 `(agenda_id, skill_id)` response 집합을 유지해야 하며, 참여자를 추가, 삭제 또는 교체해서는 안 됩니다.
- `revision`은 여전히 `unchanged` / `softened`만 허용하며, `reversed`는 계속 금지됩니다.
- 이전 라운드에서 이미 `softened`된 response는 `unchanged`로 돌아갈 수 없습니다.
- 이전 라운드에서 이미 `softened`된 response는 `revised_signal`을 바꿀 수 없고, `revised_confidence`를 높일 수도 없습니다.
- 이전 라운드에서 `unchanged`인 response는 계속 `unchanged`이거나, 원래 규칙에 따라 `softened`될 수 있습니다.
- `summary.confidence_adjustment`는 양수일 수 없고 이전 라운드보다 더 낙관적일 수도 없습니다. 라운드별 하한은 여전히 v1 guard에 따라 `-0.10`으로 고정됩니다.
- 어느 라운드든 잘못된 JSON, ID 드리프트, 범위를 넘는 revision, softened 취소 또는 confidence 상승이 있으면 이후 라운드를 중단하고 이전 라운드의 검증된 결과를 반환합니다. 2라운드에서 바로 실패하면 fallback baseline을 유지합니다.

v4 출력:

- 추가 수정을 최소 한 라운드라도 수락하면 `deliberation.mode="multi_round_v4"`입니다.
- `deliberation.rounds`는 실제로 수락된 총 라운드 수를 기록합니다.
- `deliberation.round_history`는 baseline과 수락된 각 라운드의 `round`, `source_mode`, `status`, `changed_response_count` 및 `confidence_adjustment`를 기록합니다.
- v4는 여전히 최상위 `final_signal`을 다시 계산하지 않고, 원시 opinion을 바꾸지 않으며, 최상위 `weighted_score`나 `confidence`를 직접 덮어쓰지 않습니다. 최상위 confidence는 최종 `deliberation.summary.confidence_adjustment`만 계속 읽어 보수적으로 할인합니다.

### 핵심 불변식

Baseline의 의미 경계는 아홉 가지 불변식으로 수렴합니다. 모든 Phase N의 구현은 이 아홉 가지를 동시에 만족해야 하며, 하나라도 위반하면 계약 파괴로 간주합니다.

| ID | 불변식 | 상황 | 기대 |
| --- | --- | --- | --- |
| I-1 | Evidence Chain 배타성 | 어떤 모듈이든 Evidence Chain을 읽을 때 | 집합 안의 모든 항목은 반드시 `is_valid_strategy_signal == True`여야 하며, Invalid가 나타나는 것은 허용되지 않음 |
| I-2 | 조용한 변환 금지 | 누락되었거나 식별할 수 없는 signal | Diagnostics로 분류하며, `hold`로 변환한 뒤 Evidence Chain에 섞거나 bucket을 구성해서는 안 됨 |
| I-3 | 증거 0 → insufficient | 임의의 유효 신호이지만 `sum(confidences) == 0`이거나 valid 수 = 0 | `final_signal="hold"`, `weighted_confidence=0.0`, `consensus_level="insufficient"`. `strong_sell` 또는 어떤 방향성 신호도 출력 금지 |
| I-4 | 단일 샘플 → insufficient | valid opinion이 정확히 1개 | final과 완전히 일치하더라도 `consensus_level="insufficient"` |
| I-5 | Hold-final 일관성 | `final_signal == "hold"`이고 hold valid opinion이 2개 이상 존재 | 모든 hold opinion은 `supporting_skills`로 분류되어야 함. consensus_level과 supporting_skills 수의 관계가 자체적으로 일관되어야 함(`high`일 때 supporting이 2/3 이상을 차지) |
| I-6 | Payload와 renderer 의미 일치 | `dashboard.strategy_synthesis` 값 | 네 가지 renderer(Markdown / WeChat / Notification / History)의 실제 텍스트가 payload와 완전히 일치해야 하며, "합의도: 높음 + 지지 전략: 없음" 같은 자기모순 조합이 나타나서는 안 됨 |
| I-7 | Canonical-First 스코어링 | Aggregator / ConflictDetector / Synthesizer 내부의 스코어링, 가중, 충돌 판정, 분류 | 반드시 `normalize_strategy_signal()`이 반환한 canonical 소문자 값을 사용해야 함. 대문자 `"BUY"`, 별칭 등 원시 문자열로 `strategy_signal_score`를 직접 조회하는 것 금지 |
| I-8 | 다국어 빈 자리표시 | `supporting_skills` / `opposing_skills`가 비어 있을 때의 표시 | 반드시 `labels.none_label`을 통해 `report_language`에 따라 표를 조회해야 함. 코드나 템플릿에 중국어 `"无"` / 영어 `"None"` / 한국어 `"없음"` 리터럴을 하드코딩하는 것 금지 |
| I-9 | Deliberation 단조 보수성 | v1/v2/v4가 이전 계층의 검증된 baseline을 바탕으로 수정하고, v3가 projection을 적용할 때 | 기존 `softened` 취소, original signal 복원, baseline revised confidence 상승 또는 baseline confidence adjustment 상승을 해서는 안 됨. 범위를 넘는 결과는 이전 계층으로 폴백 |

## Phase 1 의미 수렴(이 PR의 전달 범위)

Phase 1은 Baseline 계약의 첫 번째 코드 구현입니다. Phase 1은 **계약 조항을 추가하지 않으며**, Baseline에 이미 고정된 경계를 구체적인 코드로 옮길 뿐입니다: Orchestrator 분류, Aggregator/Synthesizer 계산 수렴, DecisionAgent prompt 수렴, Disagreement 수렴, 네 가지 renderer 일관성, E2E 반례 커버.

Phase 1이 관련된 진입점:

- `src/agent/protocols.py`: `is_valid_strategy_signal()` 단일 원본을 추가하고, `normalize_strategy_signal()`은 invalid 상태 비트를 유지합니다.
- `src/agent/skills/engine.py`: `StrategyEngine.process()`는 `partition_only()`로 유일한 권위 있는 분류를 완료한 뒤, `process_partition()`으로 집계와 합성을 구동합니다. Valid는 Evidence Chain에 남고, Invalid는 Diagnostics에 기록됩니다.
- `src/agent/orchestrator.py`: DecisionAgent 실행 전에 `_run_strategy_engine(ctx)`를 호출합니다. timeout / budget-skip 조기 종료 경로는 `_apply_partition_fallback(ctx)`를 호출하여 분류만 하고 합성은 하지 않으며, Invalid가 증거 체인으로 역류하지 않도록 합니다.
- `src/agent/skills/aggregator.py`: `StrategyEngine`이 `valid_skill_opinions`를 `SkillAggregator.calculate()`에 넘깁니다. 수학 계산은 valid opinion만 사용하며, `valid_weight_sum == 0`이면 명시적으로 `insufficient` 분기로 갑니다.
- `src/agent/skills/synthesis.py`: `ConflictDetector` / `StrategySynthesizer`는 canonical signal로 계산합니다. `_group_opinions()`는 §"동적 이분 진영"에 따라, `_consensus_level()`은 §"합의도 기준"에 따라 구현됩니다. `summary_params`에 `invalid_opinion_count` / `total_opinion_count`를 보완합니다.
- `src/agent/agents/decision_agent.py`: `build_user_message()`는 `ctx.opinions`를 직접 소비하며 더 이상 2차 필터링을 하지 않습니다. prompt에 `ctx.meta["invalid_opinions"]` 개수를 그대로 표시합니다.
- `src/agent/disagreement.py`: `build_agent_disagreement_summary()`는 `ctx.opinions`를 직접 소비하며(StrategyEngine이 분류를 완료하고 Orchestrator가 다시 기록했기 때문), Invalid는 `bullish_agents` / `bearish_agents` / `neutral_agents` 세 bucket에 전혀 나타나지 않습니다.
- `src/services/report_renderer.py`, `templates/report_markdown.j2`, `templates/report_wechat.j2`, `src/notification.py`, `src/services/history_service.py`: `strategy_synthesis.supporting_skills` / `opposing_skills` / `consensus_level` / `summary_params.invalid_opinion_count`를 읽습니다. 빈 목록은 `labels.none_label`로 출력하며, 더 이상 `neutral_skills`를 소비하지 않습니다.
- `src/report_language.py`: `labels.none_label`이 zh/en/ko 세 언어에서 완비되어 있으며, 합의도와 진단 개수 문구도 완비되어 있습니다.
- `tests/test_multi_agent.py`: E2E-A..G 반례 매트릭스를 추가하여, SkillAgent 입력 → StrategyEngine 분류/집계 → DecisionAgent prompt → dashboard payload → renderer 실제 텍스트까지 전체 경로를 단언합니다.

Phase 1은 `AgentOpinion` 필드, API 반환 구조, 데이터베이스 schema를 바꾸지 않으며, 설정 항목을 추가하지 않고, 기존 skill의 실행 방식도 바꾸지 않습니다.

## Phase 2 동시 스케줄링

Phase 2는 Phase 1/1.5/1.6/1.7/1.8/1.9 계약 아래에서 2–4개 전략의 동시 스케줄링과 단계 스케줄링만 추가합니다:

- `src/agent/skills/scheduler.py::AgentSkillScheduler`는 thread pool로 specialist skill agents를 동시에 실행합니다. 각 skill은 `AgentContext` 사본으로 실행되며, 독립적인 `copy_context()`를 통해 주 파이프라인이 고정한 target date 등의 `ContextVar` 상태를 worker로 전파합니다. 주 스레드는 라우팅 순서대로 구조화 opinion을 병합하여, 여러 skill이 공유 `ctx.opinions`에 동시에 쓰는 것을 방지합니다.
- specialist 최종 진입점은 최대 4개 전략을 선택합니다. `AGENT_SKILL_CONCURRENCY`는 동시에 실행되는 worker 수를 제어하며, 기본값은 `3`, 범위는 `1–4`입니다. 기본값에서 4번째 전략은 다음 concurrency wave로 들어가며, 라우팅 계층에서 조용히 버려지지 않습니다.
- `AGENT_SKILL_AGENT_TIMEOUT_S`는 계속 단일 skill의 독립 타임아웃 상한으로 사용됩니다. Pipeline 전체 예산이 켜져 있으면 `_run_stage_agent()`는 여전히 Pipeline 남은 예산과 skill 독립 상한 중 작은 값을 취합니다.
- 단일 skill의 타임아웃이나 예외는 Diagnostics 경로(`reason="skill_timeout"` / `"skill_error"`)를 따라 `ctx.meta["invalid_opinions"]`에 들어가며, 다른 skill과 주 흐름을 막지 않습니다.
- Phase 2는 Baseline의 Evidence Chain / Diagnostics 분리 원칙, 진영 의미, 합의 기준, `strategy_synthesis` payload schema를 바꾸지 않습니다.
- Phase 2는 renderer 표시 로직을 바꾸지 않습니다. scheduler timeout/error/no-opinion과 signal 검증 실패는 모두 StrategyEngine의 authoritative Diagnostics로 통일되며, `invalid_opinion_count` / `total_opinion_count`가 이러한 실패 skill을 포함합니다.
- `ctx.meta["skill_scheduler"]`는 런타임 진단 용도로만 사용되며, 스케줄링 모드, 동시성 수, 단일 skill timeout, 스케줄링 수, 완료 수 및 invalid 수를 기록합니다. 종합 스코어링에 참여해서는 안 됩니다.

## Phase 3 프런트엔드 다국어 완전 표시(이 PR에서는 하지 않음)

Phase 3는 Phase 2 위에 프런트엔드(`apps/dsa-web/`, `apps/dsa-desktop/`)의 `strategy_synthesis` 완전 다국어 표시만 보완합니다:

- Web 리포트 상세 페이지에 `final_signal` / `consensus_level` / `supporting_skills` / `opposing_skills` / `conflicts` / `invalid_opinion_count`를 표시합니다.
- 데스크톱은 Web 표시 로직을 재사용합니다.
- 다국어 label 표는 `src/report_language.py`에 이미 있는 zh/en/ko 세 언어를 재사용합니다. 프런트엔드는 투영만 하며 다시 정의하지 않습니다.
- Phase 3는 Baseline 계약을 바꾸지 않으며, payload 필드나 API 엔드포인트를 추가하지 않습니다.

## Phase 4 Skill Outcome 가중치 피드백 루프

Phase 4는 같은 `CONTRACT_VERSION = "1.0"` 안에서 실제적이고 귀속 가능한
individual Skill Outcome만 사용해 런타임 상대 가중치를 조정합니다. 가중치 통계는 계속 엄격하게
`skill_id + horizon + engine_version` 기준으로 bucket을 나눕니다. 각 horizon은 반드시 독립적으로
`evaluated >= 30`을 충족해야 하며, horizon, skill 또는 engine version을 넘나들며 샘플을 이어 붙여 가중치를 잠금 해제해서는 안 됩니다.

충분한 단일 bucket은 대칭 `Beta(15, 15)` 사전 분포로 적중률을 수축합니다:

```text
n = hit + miss
posterior_hit_rate = (hit + 15) / (n + 30)
direction_score = 2 * posterior_hit_rate - 1
unable_rate = unable / (evaluated + observational + unable)
bucket_score = clamp(direction_score - 0.25 * unable_rate, -1, 1)
evidence_strength = n / (n + 30)
```

`pending`은 unable rate 분모에 들어가지 않으며, `observational` / `unable`은
evaluated 기준을 채울 수 없습니다. 현재 opinion에는 신뢰할 수 있는 horizon이 없으므로, 각각 이미 기준을 충족한
bucket에 대해서만 증거 강도 가중 모델 평균을 수행합니다:

```text
combined_score =
    sum(bucket_score * evidence_strength)
    / sum(evidence_strength)
performance_factor = exp(ln(1.2) * combined_score)
effective_weight = opinion.confidence * performance_factor
```

`performance_factor`는 곱셈 대칭 구간 `[1 / 1.2, 1.2]`로 제한됩니다. 충분한
bucket이 없거나, 통계 읽기에 실패했거나, bucket이 손상되었거나, 수치가 유한하지 않거나,
`AGENT_SKILL_AUTOWEIGHT=false`이면 반드시 중립 계수 `1.0`을 반환해야 합니다. 가중치 실패가
분석을 중단시켜서는 안 됩니다. 런타임은 더 이상 `BacktestService`의 전역 또는 귀속 불가능한 summary로 Skill
성과를 대신하지 않습니다. 이 단계는 이미 영속화된 Outcome을 읽기 전용으로 소비할 뿐, evaluator의 Pipeline, API
또는 정기 트리거 진입점을 추가하지 않습니다.

`avg_directional_return_pct`는 현재 여전히 읽기 전용 설명 지표이며 가중치에 참여하지 않습니다. 평균값만 있고
분산이나 표준 오차가 없을 때 공식에 바로 넣으면 가짜 정밀도를 만들게 됩니다. 이후 수익을 사용하려면 먼저
버전이 관리되는 리스크 조정 수익 계약을 세워야 합니다.

Phase 4는 Baseline의 canonical signal / valid 판정 / 합의 기준 / 진영 의미를 바꾸지 않습니다.
가중치 변화는 `weighted_score`와 `confidence`에만 영향을 주며, `consensus_level`
판정 경로에는 영향을 주지 않습니다. `AGENT_ARCH=single`은 `SkillAggregator`를 거치지 않으므로 호환성을 유지합니다.

현재 `SkillOpinionWeightService.compute_smoothed_weights()`는 명시적으로 호출하는 보조 API이며,
아직 `SkillAggregator`의 런타임 경로에 연결되지 않았습니다. 현재 지원되는 horizon만 받으며,
`skill_id + horizon` 기준으로 중복 제거하고, evaluated가 30건 미만인 샘플에도 `Beta(6, 6)`
사전 분포 평활화를 허용합니다. `unable`은 여전히 `unable / (evaluated + observational + unable)`로 기존
0.25 페널티에 반영되며, 손상된 bucket, 통계 읽기 실패 또는 알 수 없는 Skill은 중립 `1.0`을 유지합니다. 정식 런타임은 여전히
위의 Beta(15, 15)와 evaluated 기준 계약을 사용합니다.

## 소비 면 점검

Baseline의 일곱 소비 면은 반드시 아래 표에 따라 엄격히 분업해야 하며, 경계를 넘어 서로의 내부 데이터를 소비해서는 안 됩니다.

### SkillAgent

각 skill은 `src/agent/skills/skill_agent.py`를 통해 `AgentOpinion`을 산출합니다. Baseline은 skill이 임의의 signal 리터럴(대문자, 별칭, `Signal` 열거형 포함)을 출력하는 것을 허용하며, 데이터 부족으로 `signal=None` / 필드 누락을 산출하는 것도 허용합니다. 이러한 경우는 하위 분류가 처리하며, skill 자체는 자기 필터링을 하지 않습니다.

### StrategyEngine / Orchestrator(분류와 연결)

Phase 1은 DecisionAgent 실행 전에 Orchestrator가 `_run_strategy_engine(ctx)`를 호출합니다:

- `StrategyEngine.partition_only()`는 `agent_name`이 `is_skill_agent_name()`에 해당하는 모든 관점을 순회하며, `normalize_strategy_signal()`로 canonical signal을 유지합니다.
- Invalid는 Evidence Chain에서 제거되어 `StrategyResult.invalid_records`에 기록되며, Orchestrator가 이를 다시 `ctx.meta["invalid_opinions"]`에 할당합니다.
- `StrategyEngine.process_partition()`은 `valid_skill_opinions`만 Aggregator/Synthesizer에 넘깁니다. 산출된 consensus opinion과 `skill_consensus`는 `_run_strategy_engine()`이 한 번에 context에 다시 기록합니다.
- timeout / budget-skip이 전체 engine 실행 전에 발생하면 `_apply_partition_fallback()`이 `partition_only()`를 재사용하여 분류와 Diagnostics 기록만 완료하며, consensus는 생성하지 않습니다.

Baseline은 `StrategyEngine.partition_only()`가 **유일한 권위 있는 분류 구현**이라고 규정합니다. Aggregator / DecisionAgent / Disagreement는 더 이상 각자 Valid/Invalid 규칙을 정의하지 않고, engine이 수렴한 Evidence Chain을 직접 소비합니다. Orchestrator에 남아 있는 이전 wrapper는 기존 내부 호출/테스트와의 호환을 위한 것일 뿐, 정상 런타임 경로에 속하지 않습니다.

### SkillAggregator

정상 런타임에서는 `StrategyEngine`이 `SkillAggregator.calculate(valid_skill_opinions)`를 호출합니다. Aggregator는 입력을 내부 `StrategyOpinion`으로 변환하고, 수학 계산은 valid opinion만 사용하며, canonical signal로 `strategy_signal_score`를 엄격히 조회합니다. 호환 진입점이 분류되지 않은 입력을 받더라도 Invalid가 가중치에 참여하게 해서는 안 됩니다. 다음 세 가지 상태에서는 명시적으로 `insufficient` 분기로 갑니다:

- `len(valid) == 0`: `final_signal="hold"`, `confidence=0.0`.
- `len(valid) == 1`: 해당 opinion의 canonical signal로 `final_signal`을 출력하지만 `consensus_level="insufficient"`.
- `len(valid) ≥ 2`이고 `sum(confidence) == 0`: `final_signal="hold"`, `confidence=0.0`.

산출된 `strategy_synthesis`는 `StrategyEngine`이 `StrategyResult.skill_consensus_data`에 담고, 다시 Orchestrator가 `ctx.set_data("skill_consensus", {...})`에 붙입니다. `_collect_strategy_synthesis()`는 여기서 읽어 dashboard의 권위 있는 합성 출처로 사용합니다.

### DecisionAgent

`build_user_message()`는 `ctx.opinions`에서 관점을 읽어 prompt에 기록합니다. Orchestrator 분류가 `ctx.opinions`에 Valid만 있음을 보장하므로, DecisionAgent는 **더 이상** 2차 필터링을 하지 않습니다. Prompt의 "추가로 N개 전략 파싱 실패" 표시는 `ctx.meta["invalid_opinions"]` 길이를 직접 읽습니다.

DecisionAgent가 출력하는 dashboard JSON은 `dashboard.strategy_synthesis`를 덮어써서는 안 됩니다. LLM 반환에 이 필드가 포함되어 있으면 `normalize_dashboard_payload()`가 반드시 제거하고, Aggregator 측의 권위 있는 합성을 유지해야 합니다.

### Disagreement

`build_agent_disagreement_summary()`는 `ctx.opinions`로만 `bullish_agents` / `bearish_agents` / `neutral_agents` 세 bucket을 만듭니다. `ctx.opinions`에는 이미 Valid만 있으므로 Invalid는 세 bucket에 전혀 나타나지 않으며, `_normalize_signal()`에 의해 조용히 `hold`로 대체되지도 않습니다.

`ctx.meta["invalid_opinions"]` 길이는 `disagreement_summary.diagnostics.invalid_count`로 DecisionAgent prompt에 별도로 노출되어, LLM이 `data_limitations` 문구를 생성할 때 참고하도록 합니다.

### Renderer(네 가지)

모든 renderer는 `dashboard.strategy_synthesis`를 읽어 표시합니다:

- `final_signal` / `consensus_level` / `conflict_severity` / `conflict_count`.
- `supporting_skills` / `opposing_skills`(더 이상 `neutral_skills`를 소비하지 않음).
- `summary_params.invalid_opinion_count` → 언어에 따라 "추가로 N개 전략 무효/파싱 실패"를 표시.

빈 목록 자리표시는 반드시 `labels.none_label`(`report_language`에 따라 표 조회)로 출력해야 합니다. 네 가지 renderer가 표시하는 최종 텍스트는 payload와 완전히 일치해야 하며, "합의도: 높음 + 지지 전략: 없음" 같은 내부 모순이 나타나서는 안 됩니다.

이력 레코드와 외부 호출자는 계약 도입 이전의 느슨한 shape를 유지하고 있을 수 있습니다. 네 가지 renderer는 반드시 먼저 `normalize_strategy_synthesis_payload()`를 통해 dict가 아닌 최상위 값을 누락으로 간주하고, dict가 아닌 전략/충돌 목록 항목을 걸러내야 합니다. `strategy_invalid_opinion_count()`가 진단 개수를 통일해서 읽으며, 순수 십진 양의 정수 문자열에 대해서만 좁은 변환을 하고 나머지 잘못된 값은 0으로 강등합니다. History, Notification 또는 템플릿에 병렬적인 수작업 읽기 로직을 남겨 두는 것은 금지됩니다.

### Diagnostics

`ctx.meta["invalid_opinions"]`는 다음 세 종류의 소비만 허용됩니다:

- 로그: 문제 해결을 위해 `agent_name` / `raw_signal` / `reason`을 기록합니다.
- DecisionAgent prompt: "추가로 N개 전략 파싱 실패"의 개수 출처로 사용합니다.
- Renderer: `summary_params.invalid_opinion_count`의 출처로 사용합니다.

Diagnostics의 `confidence`를 어떤 가중 계산에도 참여시키는 것을 금지합니다. `raw_signal`을 `ctx.opinions`에 다시 넣는 것을 금지합니다.

## 반례 매트릭스

Phase 1은 반드시 다음 E2E 반례 커버를 제공해야 합니다. E2E는 SkillAgent 입력에서 시작해 Orchestrator 분류 → SkillAggregator → DecisionAgent prompt → 최종 dashboard payload → 네 가지 renderer 실제 텍스트 출력까지 통과하는 것으로 정의합니다. 국소 단위 테스트를 E2E로 위장하는 것은 금지됩니다.

| 번호 | 입력 | 단언 지점 | 커버하는 불변식 |
| --- | --- | --- | --- |
| E2E-A | 1 valid `buy/0.8` + 2 invalid `moon/0.9` | ① DecisionAgent prompt에 `moon` 리터럴, invalid `agent_name`, `0.9` 맥락이 포함되지 않음. ② `ctx.meta["invalid_opinions"]` 길이 = 2. ③ `strategy_synthesis.summary_params.opinion_count == 1`, `invalid_opinion_count == 2`. ④ `consensus_level == "insufficient"`. ⑤ 네 가지 renderer 출력 텍스트에 "추가로 2개 전략 무효/파싱 실패"(언어별)가 포함됨. ⑥ `disagreement_summary.bullish_agents` / `neutral_agents` / `bearish_agents` 어디에도 moon이 변환된 hold/0.9가 나타나지 않음 | I-1, I-2, I-4 |
| E2E-B | 2 valid `hold/0.0` | `final_signal="hold"`, `weighted_confidence=0.0`, `consensus_level="insufficient"`, `strong_sell`은 **절대** 나타나지 않음. 모든 renderer가 "증거 부족(관망)"(언어별)을 표시 | I-3 |
| E2E-C | 1 valid `buy/0.0` + 1 valid `hold/0.0` | 혼합 0 가중치 상황: `final="hold"`, `confidence=0.0`, `consensus="insufficient"`, `strong_sell` 없음 | I-3 |
| E2E-D | 2 valid `hold/0.8` | ① `final_signal="hold"`, `consensus_level="high"`. ② `supporting_skills` 길이 = 2, `opposing_skills` 길이 = 0. ③ 네 가지 renderer의 실제 텍스트에 "높은 합의"와 두 skill 이름이 함께 포함되어야 하며, "지지 전략: 없음"과 "합의도: 높음"의 조합이 나타나서는 안 됨 | I-5, I-6 |
| E2E-E | 1 valid `buy/0.8` + 9 invalid | `consensus_level="insufficient"`(high가 **되어서는 안 됨**). 네 가지 renderer가 "유효 전략 1개 기준으로 판단(추가로 9개 전략 무효/파싱 실패)"을 표시 | I-4, I-6 |
| E2E-F | valid opinion 2개, 그중 하나는 `signal="BUY"`(대문자) | Aggregator 내부에서 `weighted_score`를 계산할 때 canonical `buy`로 점수를 조회(4.0)하며, 대문자 조회 실패로 0을 얻어서는 **안 됨**. `strategy_synthesis.final_signal`은 canonical 소문자로 출력 | I-7 |
| E2E-G | 빈 `supporting_skills` + `report_language="en"` | 네 가지 renderer 출력에 중국어 `"无"`가 나타나지 않고 `"None"`(또는 해당 언어의 `labels.none_label`)이 나타남 | I-8 |

## 소스 코드 앵커

| 도메인 | 앵커 |
| --- | --- |
| Signal 정규화와 Valid 판정 | `src/agent/protocols.py::normalize_strategy_signal`, `is_valid_strategy_signal`, `strategy_signal_score` |
| StrategyEngine 분류 및 합성 파사드 | `src/agent/skills/engine.py::StrategyEngine.partition_only`, `process`, `process_partition` |
| Orchestrator 연결 및 조기 종료 분류 | `src/agent/orchestrator.py::_run_strategy_engine`, `_apply_partition_fallback` |
| SkillAggregator | `src/agent/skills/aggregator.py::SkillAggregator.calculate`, `aggregate`(호환 진입점) |
| ConflictDetector / StrategySynthesizer | `src/agent/skills/synthesis.py::ConflictDetector`, `StrategySynthesizer` |
| DecisionAgent prompt | `src/agent/agents/decision_agent.py::build_user_message` |
| Disagreement | `src/agent/disagreement.py::build_agent_disagreement_summary` |
| Dashboard 합성 연결 | `src/agent/orchestrator.py::_collect_strategy_synthesis` |
| Renderer · Markdown | `src/services/report_renderer.py::render`, `templates/report_markdown.j2` |
| Renderer · WeChat | `templates/report_wechat.j2` |
| Renderer · Notification | `src/notification.py`(전략 종합 행 렌더링) |
| Renderer · History | `src/services/history_service.py`(이력 상세 전략 종합 블록) |
| 다국어 및 느슨한 payload 방어 | `src/report_language.py::_REPORT_LABELS`, `normalize_strategy_synthesis_payload`, `strategy_invalid_opinion_count`, `localize_strategy_synthesis_summary`, `labels.none_label` |
| E2E 반례 매트릭스 | `tests/test_multi_agent.py::TestP1SemanticConvergence`, `TestStrategyEngineE2E` |

## 호환성과 롤백

### 폐기된 동작(Phase 1 도입 후)

| 이전 동작 | 계약 이후 |
| --- | --- |
| `normalize_strategy_signal`이 알 수 없는 신호에 대해 조용히 `default="hold"`를 반환하고 증거 체인에 섞음 | 알 수 없는 신호는 반드시 Diagnostics로 분류되며, `ctx.opinions`에 나타나는 것이 허용되지 않음 |
| Aggregator가 `sum(...) or 1.0`으로 0 가중치를 가림 | `valid_weight_sum == 0`을 명시적으로 판정하여 `insufficient` 분기로 가며, `final_signal="hold"` |
| Renderer가 `"无"`를 하드코딩해 빈 진영을 표시 | `labels.none_label`을 통해 언어별로 표 조회 |
| DecisionAgent가 prompt 계층에서 직접 invalid를 필터링 | 분류는 Orchestrator에서 완료되며, DecisionAgent는 `ctx.opinions`를 직접 소비 |
| `strategy_synthesis`가 `neutral_skills`를 출력 | 계약 이후 이 필드는 존재하지 않으며, renderer도 더 이상 소비하지 않음 |
| LLM dashboard가 `strategy_synthesis`를 덮어씀 | 권위 있는 합성은 Aggregator에서 오며, LLM 측 필드는 `normalize_dashboard_payload`가 제거 |

### 추가된 필드

- `ctx.meta["invalid_opinions"]`: Diagnostics 보관 위치(구조는 "Evidence Chain과 Diagnostics 분리" 참고).
- `strategy_synthesis.summary_params.invalid_opinion_count`: Diagnostics 길이.
- `strategy_synthesis.summary_params.total_opinion_count`: valid + invalid의 원시 총수.

### 롤백 방식

| 수단 | 효과 | 할 수 없는 것 |
| --- | --- | --- |
| Phase 1 관련 커밋의 버전 롤백 | Orchestrator 분류, Aggregator/Synthesizer 수렴, renderer 일관성 변경 제거 | 일부 불변식만 롤백할 수 없음. 계약은 전체적으로 수렴함 |
| 계약 문서만 유지하고 코드 롤백 | Baseline 텍스트를 유지하고 이전 동작으로 돌아감 | 문서적 의미만 있으며 런타임 이점은 없음. 권장하지 않음 |
| Phase 2/3/4 독립 롤백 | 각 Phase의 런타임 변경을 독립적으로 롤백 | Baseline은 롤백할 수 없으며, 어떤 Phase든 항상 Baseline의 여덟 가지 불변식을 충족해야 함 |

Baseline은 설정 항목을 추가하지 않으므로 env 수준의 롤백 스위치가 없습니다. 이는 의도적인 선택으로, 계약 경계는 환경 변수로 강등하지 않고 코드에서 항상 적용되어야 합니다.
