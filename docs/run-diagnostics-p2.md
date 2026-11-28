# 실행 진단 및 데이터 신뢰성 1.0 (Phase 2)

이 문서는 #1391 Phase 2의 백엔드 구현 범위를 기록합니다: Phase 1의 `trace_id`와 provider run 기록을 바탕으로 사용자가 읽을 수 있는 실행 진단 요약을 생성하고, 복사 가능한 마스킹된 트러블슈팅 텍스트를 제공합니다.

## 이번 라운드 범위

- `RunDiagnosticSummary` 집계 로직을 추가하여 전체 상태를 출력합니다:
  - `normal` / 정상
  - `degraded` / 부분 강등
  - `failed` / 실패
  - `unknown` / 알 수 없음
- 요약은 다음 핵심 경로를 포괄합니다:
  - 실시간 시세
  - 일봉 데이터
  - 뉴스 검색
  - LLM
  - 알림
  - 이력 저장
- `AnalysisService`의 동기/비동기 작업 결과에 선택적 `diagnostic_summary`가 추가됩니다.
- 이력 리포트 진단 API를 추가합니다:

```http
GET /api/v1/history/{record_id}/diagnostics
```

`record_id`는 이력 기록 기본 키 ID 또는 `query_id`를 지원하며, 진단 요약과 `copy_text`를 반환합니다.

## 트러블슈팅 정보 복사

`copy_text`는 issue/트러블슈팅용 일반 텍스트이며 다음을 포함합니다:

- `trace_id`
- `query_id`
- `stock_code`
- `trigger_source`
- 전체 `data_status`
- 실시간 시세, 일봉, 뉴스, LLM, 알림, 이력 저장의 간단한 상태
- 주요 원인

생성 전에 실행 진단 마스킹 규칙을 재사용하여 token, API key, Authorization, Cookie, webhook URL, 이메일 비밀번호, 프록시 자격 증명 등 민감한 정보가 출력되지 않도록 합니다.

## 호환성 경계

- 이번 라운드에서는 설정 항목을 추가하지 않고, 데이터 소스 우선순위와 fallback 전략을 변경하지 않습니다.
- 이번 라운드에서는 LLM/provider/Base URL/설정 마이그레이션 의미를 변경하지 않으며, 이력 스냅샷의 진단 필드와 조회 인터페이스만 추가합니다.
- API는 선택적 필드와 새 읽기 전용 인터페이스만 추가하며, 기존 클라이언트는 이를 무시할 수 있습니다.
- 오래된 리포트에 `context_snapshot.diagnostics`가 없으면 오류 없이 `unknown`을 반환합니다.
- 알림 진단은 현재 작업 컨텍스트에서 기록됩니다. 이력 리포트 저장 시점에 알림 증거가 아직 없으면 요약에서 알림 결과가 알 수 없음으로 표시됩니다.
- 진단 요약 생성 실패가 리포트 읽기나 분석 주 흐름에 영향을 주어서는 안 됩니다.

### 구조화 검사 경고에 대한 설명

- 자동화 검사가 감지한 "모델/provider/base URL 호환성 위험"의 출처는 `src/agent/factory.py`에 `agent_max_steps`와 `agent_orchestrator_timeout_s`에 대한 **숫자 안전 폴백**(`_coerce_config_int`)이 추가된 것입니다. 이 때문에 스캔이 이를 설정 민감 경로로 오인할 수 있습니다. 이 감지는 테스트 및 라우팅 보호에 의해 촉발된 것이며, 런타임 설정이나 호환성 의미의 변경이 아닙니다.
- 숫자 설정에 잘못된 값이 있으면 시스템은 `src.agent.factory` 로그에 `warning`을 기록하고(예: `[AgentFactory] Invalid value for agent_max_steps...`) 기본값으로 폴백합니다. 이 로그는 "파라미터가 적용되지 않음" 유형의 문제를 찾는 데 쓰이며, 모델/provider/base URL 호환성과는 무관합니다.
- 이번 라운드에서 조용한 마이그레이션/초기화/재작성이 없음을 확인했습니다:
  - `src/core/pipeline.py`와 `src/services/analysis_service.py`는 진단 기록만 추가하며, `Config`의 `litellm_model`, `agent_litellm_model`, `openai_base_url` 또는 채널 `LLM_*` 필드를 수정하지 않습니다.
  - `src/agent/factory.py`의 `_coerce_config_int`는 실행 파라미터를 구성할 때만 `max_steps`와 `timeout_seconds`를 계산하며, `config` 객체에 다시 쓰지 않습니다. `litellm_model`, `agent_litellm_model`, `openai_base_url`의 원래 값은 구성 경로에서 그대로 전달됩니다.
  - 이번 라운드는 `Config`의 런타임 정리, 영속화 재기록 또는 마이그레이션 흐름을 트리거하지 않으므로, 재기록으로 인해 런타임 설정이 덮어써질 위험이 없습니다.
- 회귀 검증: `tests/test_agent_pipeline.py::TestAgentConfig::test_build_agent_executor_does_not_mutate_llm_route_config`와 `tests/test_agent_pipeline.py::TestAgentConfig::test_build_agent_executor_multi_arch_does_not_mutate_llm_route_config`가 위 필드들이 `build_agent_executor` 이후에도 원래 값을 유지함을 명시적으로 단언합니다.
- 롤백 경로: 이전 동작으로 되돌려야 한다면 이번 라운드의 관련 커밋을 제거하거나, `diag_*` 필드를 `context_snapshot`/`RunDiagnosticSummary`의 역직렬화 경로에서 제거합니다. 주 경로와 모델/provider 설정은 추가 마이그레이션이나 수정이 필요하지 않습니다.

## 검증 권장 사항

```bash
python -m pytest tests/test_run_diagnostics_p2.py tests/test_run_diagnostics_p1.py
python -m py_compile src/services/run_diagnostics.py src/services/history_service.py api/v1/endpoints/history.py api/v1/schemas/history.py
```
