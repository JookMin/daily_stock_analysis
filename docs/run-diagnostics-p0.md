# 실행 진단 및 데이터 신뢰성 1.0 (Phase 0)

이 문서는 #1391의 **Phase 0(P0)** 를 정의합니다. 새 페이지를 도입하지 않고, 전역 분석 전략과 fallback 핵심 의미를 바꾸지 않는다는 전제에서 계약 경계를 정리하고 이번 라운드의 런타임 수정 범위를 한정합니다.

## 목표

- 후속 구현에 통일된 용어를 제공합니다: `trace_id`, 핵심 경로 기록, 진단 요약, 마스킹된 트러블슈팅 정보.
- 1단계 범위를 명확히 하여 요구 사항이 "완전한 관측 플랫폼"으로 확장되지 않도록 합니다.
- fail-open, 보안 및 retention 기준선을 고정하여 회귀 위험을 낮춥니다.

## 현재 문서 범위(이번 라운드)

- 이 파일은 Phase 0 계약 및 수용 경계 문서이며, 현재 PR은 docs + runtime fix입니다. 이번 라운드에서 `baostock_fetcher.py`, `pytdx_fetcher.py`, `tushare_fetcher.py`의 A주 코드 귀속 경계를 함께 보완하고, `tests/test_a_share_fetcher_code_conversion.py`로 회귀 검증을 수행합니다.
- 귀속 경계는 접두사 없는 코드와 접두사 코드(예: `000001`, `000001.SZ`, `SH000001`, `SH.000001`, `SZ000001`, `SZ.000001`)를 모두 포괄해야 하며, SH/SZ 접두사 의미를 잘못 분류하지 않도록 합니다.
- LLM 관련 provider/model/Base URL 의미 마이그레이션 요구가 새로 없다면, 이번 라운드에서는 Tushare A주 귀속 범위를 `600/601/603/605/688`, `000/001/002/003/300/301`로 정리하고 `605`, `001`, `003`, `301` 시나리오를 함께 회귀 검증합니다. 이 범위 변경은 provider 설정/라우팅 전략 확장으로 간주하지 않습니다.

## 비목표

- OpenTelemetry / APM / Grafana 스타일의 모니터링 시스템은 만들지 않습니다.
- 첫 버전에서는 p95, 전체 Provider 호출 상세, 완전한 운영 대시보드를 표시하지 않습니다.
- 기존 데이터 소스 우선순위, 분석 전략, 알림 전략을 변경하지 않습니다.
- LLM provider 목록, Base URL, `llm_call` 런타임 파라미터, `REPORT_*` 설정 의미 및 마이그레이션 경로를 변경하지 않습니다. 이번 라운드의 변경은 A주 코드 귀속 파싱과 진단 필드 경계로 한정됩니다.

### 수용 경계(이번 라운드)

- 이번 라운드는 `fix`(docs + runtime fix)이며, 변경은 A주 코드 귀속 의미 정리에 한정되고 provider 목록, Base URL, `llm_call` 런타임 의미, `REPORT_*` 설정 마이그레이션 경로는 바꾸지 않습니다.
- `data_provider/baostock_fetcher.py`, `data_provider/pytdx_fetcher.py`, `data_provider/tushare_fetcher.py`는 이번 라운드에서 다음만 처리합니다:
  - 접두사 없는 코드와 접미사 코드: `000001`, `000001.SH`, `000001.SZ`
  - 접두사 코드: `SH000001`, `SH.000001`, `SZ000001`, `SZ.000001`
- `SH000001`/`SH.000001`/`SZ000001`/`SZ.000001` 시나리오는 correctness blocker이며, `tests/test_a_share_fetcher_code_conversion.py`로 회귀를 커버해야 합니다.
- 최소 회귀 기준은 `python -m pytest tests/test_a_share_fetcher_code_conversion.py`와 `./scripts/ci_gate.sh`이며, PR 설명에 결과와 블로커를 함께 기재합니다.
- 롤백 우선순위는 이번 라운드의 세 파일 변경을 병합 이전 커밋으로 되돌리는 것이며, 그 외 범위는 함께 되돌리지 않아야 합니다.

## 용어와 계약(P0 초안)

### 1) `trace_id`

- 의미: 한 번의 분석 실행 경로에 대한 통일된 연관 ID.
- 요구 사항:
  - 각 분석 작업은 `trace_id`를 하나만 가집니다.
  - 진입점에서 생성하거나 기존 작업 ID에서 매핑할 수 있습니다(예: Web 작업).
  - 로그/구조화된 진단에 나타나 트러블슈팅 연관에 사용됩니다.

### 2) `RunDiagnosticSummary`

- 의미: 사용자에게 보여 주는 간단한 실행 진단 요약.
- 권장 필드(첫 버전은 최소로 유지):
  - `trace_id`
  - `status`: `ok` / `degraded` / `failed`
  - `data_status`: 핵심 데이터 경로가 강등(degraded)되었는지 여부
  - `notify_status`: 알림 결과 요약
  - `error_hint`: 마스킹된 간단한 원인
- 설명: 이는 사용자가 인지할 수 있는 기능이며, 내부 전체 이벤트 로그와 같지 않습니다.

### 3) 핵심 경로 기록(최소 집합)

첫 버전은 다음 핵심 노드의 결과(성공/실패/강등 + 간단한 원인)만 기록하도록 요구합니다:

- `realtime_quote`
- `daily_data`
- `llm_call`
- `report_persist`
- `notification_dispatch`

> 설명: `news`, `fundamental`, `capital_flow` 등은 후속 확장으로 미루며, 첫 버전의 차단 항목이 아닙니다.

## 보안 및 안정성 경계(P0에서 반드시 준수)

### Fail-open

- 진단 기록 실패가 주 분석 흐름을 차단해서는 안 됩니다.
- 진단 쓰기에 실패하더라도 분석 결과는 계속 산출되어야 합니다(주 흐름 자체가 실패한 경우는 제외).

### 마스킹

- 복사용 트러블슈팅 정보에는 키, token, 전체 webhook URL, 사용자 계정 식별자를 포함해서는 안 됩니다.
- 오류 문구는 요약 위주로 출력하여 서드파티가 반환한 민감한 원문이 노출되지 않도록 합니다.

### Retention

- 진단 데이터 보존 기간은 설정 가능하거나 일괄 정리가 가능해야 합니다.
- 기본 전략은 보수적인 쪽을 우선합니다(예: 필요한 시간 창만 보존)하여 무한 증가를 방지합니다.

### 호환성

- 새 필드는 추가 방식을 우선하며, 기존 API / Web / Desktop 읽기 경로를 깨뜨리지 않아야 합니다.
- 오래된 이력 기록에 새 필드가 없을 때 안전하게 폴백할 수 있어야 합니다.

## Phase 0 산출물 체크리스트

- [x] 목표/비목표를 명확히 하여 범위가 통제 불능이 되지 않도록 함.
- [x] `trace_id`와 `RunDiagnosticSummary`의 최소 계약 정의.
- [x] 첫 버전의 핵심 경로 커버 범위 명확화.
- [x] fail-open, 마스킹, retention, 호환성 기준선 고정.

## 후속 단계(설명만, P0에서는 구현하지 않음)

- Phase 1: `trace_id` 관통 및 핵심 경로 최소 기록 구현.
- Phase 2: `RunDiagnosticSummary` 생성 및 영속화, 마스킹된 트러블슈팅 정보 복사 지원.
- Phase 3: Web 측 최소 표시(기본 접힘), 문서 및 롤백 설명 보완.
