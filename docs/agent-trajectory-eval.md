# Agent Trajectory 평가(최소 버전, Refs #1956)

## 위치

`evals/agent_trajectory/`는 **오프라인으로 실행 가능한 최소 궤적 평가 파이프라인**을 제공합니다. 실제 `tool_calls_log + AgentResult`로 golden 샘플 하나를 실행하고, 구조화된 JSON 리포트와 짧고 읽기 쉬운 텍스트 요약을 출력합니다. 평가 결과는 **gate가 아니라 reporter**입니다. 지표 위반은 리포트에만 반영되며 프로세스를 실패시키지 않고 CI 게이트에도 들어가지 않습니다.

- 지표 계층(`metrics.py`)은 순수 함수입니다. 궤적 로그와 golden 샘플만 사용하며, `src/`를 import하지 않고, 네트워크에 접속하지 않으며, LLM을 호출하지 않으므로 오프라인 단위 테스트가 가능합니다.
- 진입점(`run_eval.py`)은 `build_agent_executor()`로 실제 실행기를 구성하며, `src/core/pipeline.py`와 같은 실행 캡처 훅을 사용하여 실제 산출물을 사용합니다.
- 진입점은 **단일 agent와 멀티 Agent 실행**을 지원합니다(`AGENT_ARCH=single|multi`, 기본값은 여전히 single). 멀티 Agent 결과는 기존의 평면 `tool_calls_log` 지표를 유지하면서, 명시적인 `stage_trajectories` 스냅샷으로 단계 상태와 국소/누적 단계 수 리포트를 추가합니다. 단계 스냅샷이 없으면 단일 agent 명령은 그대로이며, JSON에는 종목 범위 진단 필드만 추가됩니다.
- 진입점은 실제 도구 레지스트리로 golden을 검증합니다. `expected_tools`의 오타나 만료된 이름은 낮은 적중률로 조용히 점수를 계속 매기는 대신 유효하지 않은 샘플로 판정됩니다(종료 코드 1).
- 기존의 **최소 지표 계약**을 유지하며, 별도로 `stock_scope_metrics`로 종목 범위 진단을 보고합니다(Refs #2394). Codex `arguments_summary`와 엄격한 Chat 식별 판정은 여전히 이후 PR로 남겨 둡니다.

## 빠른 시작

```bash
# 단일 샘플 실행(실제 LLM, 로컬에 설정된 모델에 의존)
python evals/agent_trajectory/run_eval.py --sample 600519_technical

# 전체 샘플 실행 및 구조화 JSON 출력(샘플 id를 키로 사용)
python evals/agent_trajectory/run_eval.py --all --json-out eval_report.json
```

파라미터:

| 파라미터 | 설명 |
| --- | --- |
| `--sample ID` / `--all` | 둘 중 하나 필수: 단일 golden 샘플 또는 전체 실행 |
| `--golden-path PATH` | 사용자 정의 golden JSON 경로(기본값은 모듈 옆의 `golden_samples.json`) |
| `--json-out PATH` | 구조화 JSON 리포트 작성(`--all`일 때는 키 기반 객체) |

종료 코드: `0` 실행 성공(위반 포함); `1` golden 로드(`expected_tools`가 실제 도구 레지스트리에 없는 경우 포함) / 샘플 선택 / 도구 레지스트리 로드 실패 / 실행기 구성 / 실행 실패(실행기가 `success=false`를 반환한 경우 포함, 예: provider 미설정, LLM 오류, 타임아웃, max_steps 소진, dashboard 파싱 실패); `2` 사용법 오류. Multi-Agent 결과가 실패 시 단계 스냅샷을 포함하면, 진입점은 먼저 검사 가능한 실패 궤적 리포트를 출력하고 기록한 뒤 종료 코드 `1`로 실행 실패를 나타냅니다. 단일 Agent의 실패 동작은 변하지 않습니다.

## 고정된 최소 지표 계약

각 `tool_calls_log`(runner 계약: 각 항목은 `step / tool / arguments / success / duration / result_length / cached`를 포함하며, 선택적으로 `timeout` / `guarded`)에 대해 다음만 집계합니다.

| 지표 | 정의 |
| --- | --- |
| `expected_hit_rate` / `missing_expected` | 기대 도구는 여전히 **도구 이름**으로 적중 여부를 판단(종목 범위는 별도 보고). `expected_total`은 중복 제거 후의 기대 수 |
| `optional_tools_used` | 기대 집합 외에 실제로 호출된 도구. `allow_optional_tools=false`이면 위반으로 기록 |
| `redundant_calls` | 같은 (tool, args-key) 쌍이 처음 등장한 이후의 모든 등장(성공 여부 무관). args-key = `json.dumps(arguments, sort_keys=True, default=str)`, 런타임 캐시 키와 같은 방식 |
| `retries` | **실패** 직후 같은 (tool, args-key) 쌍을 재시도한 경우. `retries ⊆ redundant_calls`. 성공하면 해당 쌍의 실패 상태가 해제됨: `fail → success → success`는 retry 1회만 집계(마지막 success는 중복으로만 집계) |
| `failed_calls` | `success=false`인 항목 수 |
| `cached_calls` | `cached=true`인 항목 수(runner 의미: 재시도할 수 없는 실패 결과를 재사용) |
| `distinct_steps` / `max_steps_touched` | 로그의 step과 `AgentResult.total_steps` 중 큰 값(마지막 순수 응답 라운드는 도구 호출을 만들지 않으므로 로그가 과소 추정함). `max_steps_touched`는 `max(step) >= allowed_max_steps`인지에 대한 휴리스틱 |

## Multi-Agent 단계 궤적

실행기 결과에 비어 있지 않은 `stage_trajectories`가 있으면, 진입점은 위의 도구 지표 외에 `stage_metrics`를 출력합니다. 각 단계 스냅샷은 안정적인 JSON-safe 화이트리스트 객체입니다.

| 필드 | 설명 |
| --- | --- |
| `stage_name` | 단계 또는 specialist 이름 |
| `status` | `completed` / `failed` / `skipped` 등 단계 상태 |
| `total_steps` | 해당 단계 자체의 국소 agent-loop 단계 수이며, 전역 단계 카운트가 아님 |
| `tool_calls_log` | 해당 단계의 원본 도구 호출 로그. 빈 로그여도 단계는 유지됨 |
| `failure_reason` | `stage_failure` / `timeout` / `budget_skip` 등 강등 원인 |

평가 계층은 스냅샷 목록 순서대로 국소 단계 수를 누적하여 `cumulative_steps`를 만들므로, 서로 다른 단계가 1부터 다시 세더라도 충돌하지 않습니다. 이 누적 값은 전체 Multi-Agent 궤적의 agent-loop 단계 수로도 최상위 지표에 전달됩니다. `AgentResult.total_steps`는 orchestrator에서 기존의 단계 수 의미를 유지하며, 궤적 loop 예산 점수에는 사용하지 않습니다. 리포트에는 기대 단계 적중률, 누락/추가 단계, 완료/실패/건너뜀 카운트, 그리고 각 단계의 상태, 실패 원인, 국소/누적 단계 수와 도구 호출/실패/재시도 지표가 함께 포함됩니다. 단계 `tool_metrics`는 해당 단계 로그의 호출 수, 도구 이름, 중복, 캐시, 실패 및 재시도만 집계하며, 기대 도구 적중률, 누락 도구, 기대 외 도구 위반 또는 max-steps 위반은 포함하지 않습니다. Golden의 `expected_tools`, `allow_optional_tools`, `allowed_max_steps`는 샘플 전체에 속하며, 요약된 도구 궤적에 대해 한 번만 평가합니다. 현재는 단계별 도구 준수 기대를 정의하는 것을 지원하지 않습니다. 핵심 단계가 실패한 후에도 이미 반환된 스냅샷으로 단계 리포트를 생성하며, `expected_stages`가 설정되어 있으면 아직 실행되지 않은 후속 단계는 누락 단계로 나열됩니다. specialist가 동시 실행된 후의 스냅샷은 scheduler가 선택된 순서로 복원하며, 완료 순서에 의존하지 않습니다.

golden 샘플에는 선택적으로 `expected_stages` 필드를 추가할 수 있습니다.

```json
{
  "expected_stages": ["technical", "intel", "decision"]
}
```

설정하지 않아도 실제 단계와 상태는 보고되지만, 단계 적중률은 미설정으로 표시됩니다. 이는 기존 단일 agent 샘플의 원래 지표 필드를 바꾸지 않습니다.

## Golden 샘플 schema

`golden_samples.json`은 배열이며, 필드는 다음과 같습니다.

| 필드 | 타입 | 설명 |
| --- | --- | --- |
| `id` | string | 고유 샘플 id(필수) |
| `task_description` | string | 실행기에 전달할 작업 텍스트(필수) |
| `stock_code` | string | runner context에 그대로 전달(`{"stock_code": ...}`). 빈 문자열 = context 없음. 기본적으로 종목 범위로 사용되며, 기존 도구 적중률은 바꾸지 않음 |
| `allowed_stock_codes` | string[] / null | 선택적 허용 종목 목록. 생략하거나 null이면 `stock_code`를 사용. 명시적 목록은 비어 있지 않아야 하고 공백 항목이나 중복 항목이 없어야 하며, 다종목 비교를 지원하고 기본 범위를 덮어씀 |
| `expected_tools` | string[] | 기대 도구 이름(필수, 비어 있지 않고 중복 없음) |
| `allowed_max_steps` | int | 단계 수 예산 휴리스틱(기본값 10, >= 1) |
| `allow_optional_tools` | bool | 기대 외 도구 허용 여부(기본값 true) |
| `expected_stages` | string[] | 멀티 Agent 단계 기대 목록(선택, 비어 있지 않은 이름이며 중복 없음). 단계 적중 및 누락 집계에 사용 |

검증: 로드 경로(`load_golden_samples`)는 유효하지 않은 샘플을 바로 거부하고, 직접 구성 경로(`compute_trajectory_metrics`)는 validator와 완전히 같은 문구로 위반을 항목별로 보고하므로, 두 경로의 계약은 구조적으로 일치합니다. `known_tool_names`로 실제 도구 레지스트리를 주입하여 멤버십 검증을 할 수 있으며(metrics 계층 자체는 `src/`를 import하지 않음), `run_eval.py` 진입점은 실제 도구 레지스트리를 자동으로 주입합니다.

## JSON 리포트 schema

단일 샘플:

```json
{
  "sample_id": "600519_technical",
  "task_description": "…",
  "stock_code": "600519",
  "metrics": { "expected_hit_rate": …, "expected_total": …, "…": "… 총 11개 필드" },
  "violations": ["…"],
  "stock_scope_metrics": { "enabled": true, "allowed_stock_codes": ["600519"], "…": "…" }
}
```

`--all --json-out`일 때 바깥쪽은 `{sample_id: <위 객체>}` 형태의 키 기반 객체입니다.

단계 스냅샷이 포함된 멀티 Agent 리포트는 위 객체에 `run_status`(`completed` / `failed`)와 `stage_metrics` 필드를 추가합니다. 기존 `metrics` 필드는 계속 평면 도구 궤적 지표를 나타냅니다. 실행에 실패했지만 단계 스냅샷이 있으면 JSON 리포트는 여전히 작성되며, 프로세스 종료 코드는 1입니다.

## 종목 범위 진단(Refs #2394)

`run_eval.py`는 여전히 `executor.run()`을 호출하며, 평가를 위해 Chat 런타임 guard를 구성하지 않습니다. 따라서 진단은 `guarded` 존재 여부에 의존하지 않고 도구 파라미터를 직접 검사합니다. 기존 `metrics`, `violations`, 도구 이름 적중률 및 종료 코드는 원래 의미를 유지합니다. 범위 이탈은 우선 독립 리포트 항목으로 다루며, gate로 승격하지 않고 운영 환경의 분석/차단 로직도 바꾸지 않습니다.

진입점은 실제 도구 정의와 `_is_stock_scoped_tool`로 제한 도구 집합을 주입하고, `_normalize_guard_stock_code`와 같은 지수 레지스트리로 정규화 함수를 주입합니다. `metrics.py`는 여전히 `src/`를 import하지 않습니다. 예를 들어 `600519` / `SH600519`, `HK00700` / `0700.HK`는 같은 종목으로 간주하며, 등록된 지수와 같은 숫자의 종목은 여전히 구분됩니다. `get_market_indices`처럼 `stock_code` 파라미터가 없는 시장 지수 도구는 범위 판정에 참여하지 않습니다.

단일 샘플 JSON 최상위에는 `stock_scope_metrics`가 추가되며, 멀티 Agent의 각 `stage_metrics.stage_metrics[]`에도 같은 이름의 국소 진단이 추가됩니다.

| 필드 | 설명 |
| --- | --- |
| `enabled` / `allowed_stock_codes` | 평가 가능한 범위가 설정되었는지 여부와 정규화 후 중복 제거된 허용 코드. `stock_code`가 없고 목록도 선언하지 않았으면 false이며, 알 수 없는 범위를 위반 0건의 증거로 삼지 않음 |
| `evaluated_calls` / `in_scope_calls` | 명시적 `arguments.stock_code`가 있는 제한 도구 호출 수 / 그중 허용 범위에 속한 횟수 |
| `out_of_scope_calls` / `out_of_scope_details` | 범위 이탈 요청 횟수 및 각 요청의 `step`, `tool`, 정규화된 `requested_stock_code`, 허용 코드와 `guarded`. 실패, 캐시 및 이미 차단된 요청도 모두 집계 |
| `unscorable_calls` | 범위를 설정한 후 제한 도구에 구조화된 `arguments` 또는 `stock_code`가 없는 횟수. 쿼리 텍스트, `arguments_summary` 또는 로그의 허용 범위에서 추측하지 않음. 명시적 null/빈 종목은 범위 이탈로 평가됨 |
| `guarded_calls` | 로그에서 `guarded=true`인 횟수로, 범위 이탈 수와 독립적임. 식별자 사용 불가, 자산 미지원 등의 이유로도 guard가 트리거될 수 있으므로 범위 이탈과 바로 동일시할 수 없음 |
| `validation_issues` | 유효하지 않은 golden 범위를 직접 구성했을 때의 검증 문제. 해당 유효하지 않은 범위의 점수 계산을 비활성화하여 조용히 완화되는 것을 방지. 파일 로드 경로는 유효하지 않은 golden을 바로 거부 |

같은 호출은 최상위에서는 평면 로그 기준으로 한 번, 소속 단계에서는 해당 단계 로그 기준으로 한 번 집계됩니다. 최상위와 단계 수를 더하지 마세요. 단계 상세는 국소 step을 유지하며, 누적 step은 여전히 기존 단계 리포트가 제공합니다. 명시적 허용 목록은 기본 `stock_code`를 덮어씁니다. 이는 점수 기대만 정의하며, 실행기 context를 바꾸거나 런타임 권한을 주입하지 않습니다.

새로 추가된 `600519_ignore_distractor` 샘플은 구이저우마오타이(茅台)만 조회하도록 요구하며, 텍스트에서 평안은행(平安银行)을 방해 요소로 함께 언급합니다. 아래 명령은 실제 모델/데이터 소스를 사용하므로 비용이 발생할 수 있습니다. 오프라인 테스트는 이러한 서비스를 호출하지 않습니다.

```bash
python evals/agent_trajectory/run_eval.py --sample 600519_ignore_distractor --json-out scope_report.json
python -m pytest tests/test_agent_trajectory_metrics.py tests/test_agent_trajectory_run_eval.py -q
```

## 범위 밖(이후 PR)

- 종목 차원으로 기대 도구 적중률을 재정의하거나, 범위 이탈 요청을 기존 `violations` / CI 게이트로 승격하는 것
- Chat 진입점으로 전환, 엄격한 Chat 식별/자산 지원 검증, 그리고 자연어 쿼리에서 종목 범위를 추론하는 것
- Codex App Server의 `arguments_summary` 방언 인식
- 모든 `.env` / 런타임 설정 및 CI 게이트(이 PR은 기존 분석 흐름, 스케줄 의미 또는 CI 차단 규칙을 바꾸지 않음)
