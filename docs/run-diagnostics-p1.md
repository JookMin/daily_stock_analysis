# 실행 진단 및 데이터 신뢰성 1.0 (Phase 1)

이 문서는 #1391 Phase 1의 최소 런타임 구현 범위를 기록합니다: `trace_id`를 통일하고, 첫 번째 핵심 데이터 경로에 대해 구조화된 provider 시도를 기록합니다.

## 이번 라운드 범위

- API / Web 비동기 작업 생성 시 `TaskInfo`는 `task_id`를 기본 `trace_id`로 사용합니다.
- 작업 목록, 작업 상태 및 SSE 이벤트에 `trace_id` 필드가 추가되며, 기존 클라이언트는 이 필드를 무시할 수 있습니다.
- 동기 분석은 해당 실행의 `query_id`를 기본 `trace_id`로 사용합니다.
- pipeline 런타임에 경량 진단 컨텍스트를 구성하여 일봉 준비와 개별 종목 분석 전체에 걸쳐 유지합니다.
- `data_provider/base.py`는 다음 경로에 대해 `ProviderRun` 스타일 이벤트를 기록합니다:
  - `daily_data`
  - `realtime_quote`
- 진단 기록은 메모리 컨텍스트에 쓰이고 분석의 `context_snapshot.diagnostics`와 함께 저장됩니다. 오래된 이력 기록에 이 필드가 없어도 호환성이 유지됩니다.

## `ProviderRun` 필드

첫 버전의 필드는 최소로 유지합니다:

- `trace_id`
- `data_type`
- `provider`
- `operation`
- `success`
- `latency_ms`
- `error_type`
- `error_message_sanitized`
- `fallback_to`
- `record_count`
- `created_at`

오류 요약에는 기본 마스킹이 적용되어 token, API key, Authorization, Cookie, 민감한 파라미터를 포함한 webhook URL 등이 출력되지 않도록 합니다.

## 안정성 경계

- 진단 기록 실패는 warning만 기록하며, 주 분석, 데이터 소스 fallback 또는 이력 저장에 영향을 주지 않습니다.
- 이번 라운드에서는 설정 항목을 추가하지 않고, 데이터 소스 우선순위와 fallback 전략을 변경하지 않습니다.
- 이번 라운드에서는 Web 표시 컴포넌트를 추가하지 않습니다. `trace_id`와 provider runs는 우선 API/SSE/이력 스냅샷에 들어가며, 이후 Phase 2/3의 집계와 표시에서 재사용됩니다.

## 검증 권장 사항

```bash
python -m pytest tests/test_run_diagnostics_p1.py tests/test_analysis_api_contract.py::AnalysisApiContractTestCase::test_get_analysis_status_normalizes_completed_queue_result_contract
python -m py_compile src/services/run_diagnostics.py src/services/task_queue.py src/services/analysis_service.py src/core/pipeline.py data_provider/base.py api/v1/schemas/analysis.py api/v1/endpoints/analysis.py
```
