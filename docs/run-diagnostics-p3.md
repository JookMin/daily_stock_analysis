# 실행 진단 및 데이터 신뢰성 1.0 (Phase 3)

이 문서는 #1391 Phase 3의 산출 범위를 기록합니다: 설정을 추가하지 않는 전제에서 실행 진단의 가시성을 보완하고, 이력 트러블슈팅 정보를 백엔드 컨텍스트 스냅샷에 채워 넣어 셀프 호스팅 환경에서 이상을 빠르게 찾을 수 있도록 합니다.

## 이번 라운드 범위

- 이력 리포트 상세에 기본 접힘 상태의 「실행 진단 / 데이터 신뢰성」 영역을 추가합니다. #1523 이후 Web 표시 제목은 「실행 진단 / 실행 상태」로 조정되었으며, 이력 단계 제목은 변경되지 않았습니다.
- 작업 패널은 진행 중인 작업에 대해 기본 접힘 상태의 trace 정보를 표시하여 백엔드 로그, SSE, 이력 리포트 진단과 연결하기 쉽게 합니다.
- 이력 리포트는 읽기 전용 인터페이스로 진단 요약을 가져옵니다:

```http
GET /api/v1/history/{record_id}/diagnostics
```

- 동기 분석 응답에 이미 `diagnostic_summary`가 포함되어 있으면 프런트엔드는 이력 인터페이스를 추가로 요청하지 않고 바로 표시할 수 있습니다.
- 진단 패널은 백엔드가 생성한 마스킹된 `copy_text` 복사를 지원하며, issue 작성이나 배포 트러블슈팅에 사용합니다.
- 분석 경로는 이력 저장 후 작업/Provider/LLM/알림 진단을 `context_snapshot.diagnostics`에 보완하며, 이력 진단 인터페이스는 이를 사용자가 읽을 수 있는 요약으로 일괄 집계합니다.
- 홈 화면의 실행 흐름 패널은 동일한 RunFlowSnapshot 계약을 재사용하여 active task, completed report, 시장 지수 장 마감 리뷰를 표시합니다. active task는 작업 SSE의 선택적 증분 이벤트를 통해 이벤트 스트림을 실시간으로 추가하고, 완료되거나 연결이 끊긴 뒤에는 스냅샷을 다시 refetch하여 최종 일관성을 보장합니다.

## 실행 흐름 실시간 증분

실행 흐름 증분은 별도의 SSE endpoint를 추가하지 않고 다음을 계속 재사용합니다:

```http
GET /api/v1/analysis/tasks/stream
```

호환 계약:

- 이벤트 유형은 여전히 `task_progress`입니다.
- 기존 task payload 필드는 그대로 유지됩니다.
- 이번 진행 업데이트가 실행 진단에서 온 경우 `flow_event` 필드를 선택적으로 추가합니다. 기존 클라이언트는 이 필드를 무시하면 됩니다.
- `flow_event`는 `RunFlowSnapshot.events[]`와 동일한 마스킹된 이벤트 구조를 사용합니다: `id`, `timestamp`, `severity`, `type`, `node_id`, `title`, `message`, `metadata`.
- active task는 `provider_run_started` / `llm_run_started` 실시간 이벤트를 추가할 수 있습니다. 이 이벤트들은 실행 중인 running 카드 표시에만 사용되며, 완료 후에는 같은 `node_id`의 `provider_run` / `llm_run` 결과 이벤트가 상태를 덮어씁니다. 이력 진단은 여전히 최종 결과를 기준으로 합니다.
- 백엔드 TaskQueue는 active task마다 최근 N개의 실행 흐름 이벤트만 보관하여 메모리의 무한 증가를 방지합니다. 전체 이력은 여전히 `context_snapshot.diagnostics`와 이력 RunFlowSnapshot을 기준으로 합니다.

예시:

```json
{
  "task_id": "3f87...",
  "trace_id": "3f87...",
  "stock_code": "600519",
  "status": "processing",
  "progress": 64,
  "message": "LLM 正在生成分析结果",
  "flow_event": {
    "id": "flow_0002",
    "timestamp": "2026-06-08T22:30:24",
    "severity": "success",
    "type": "llm_run",
    "node_id": "llm_analysis_1",
    "title": "LLM 成功",
    "message": "LLM deepseek-chat 成功"
  }
}
```

실행 진단 기록 함수는 provider, LLM, 이력 저장, 알림 기록이 메모리 진단에 성공적으로 쓰인 후 fail-open 방식으로 event sink를 트리거합니다. sink 실패는 warning만 기록하며, 분석, 저장 또는 알림의 성공/실패 판정을 바꾸지 않습니다.

뉴스 인텔리전스 검색도 동일한 provider 진단 의미에 포함됩니다: `SearchService.search_stock_news()`는 `data_type=news_search`로 Tavily, SearXNG, Bocha, Brave 등 검색 provider의 시도, 필터링 후 결과 수, 캐시 적중 및 실패 원인을 기록합니다. 여러 검색 provider를 연속으로 시도하는 경우 Web 실행 흐름 메인 그래프는 기본적으로 하나의 "뉴스 여론" 노드로 집계하며, 카드에는 provider 경로와 상태를, 노드 상세에는 성공/실패 횟수와 fallback / retry 횟수를 표시합니다. 트러블슈팅이 필요하면 해당 집계 노드를 펼쳐 개별 provider 시도를 확인할 수 있습니다.

실행 흐름 토폴로지의 데이터 소스 스윔레인은 노드 시작 시간 순으로 우선 정렬됩니다. provider / LLM 노드에 완료 시간과 소요 시간만 있는 경우 `ended_at - duration_ms`로 `started_at`을 추정하고 카드에 시작 시간을 표시합니다. 사용 가능한 시간이 없는 노드는 기존 표시 순서를 폴백으로 유지합니다. 메인 그래프는 "진입점 -> 데이터 소스 -> ContextPack -> LLM -> 저장/알림"의 흐름 구조를 표현하며, 전체 트러블슈팅 세부 사항은 이벤트 스트림, 노드 상세 및 집계 노드의 펼침 상태에 남겨 둡니다.

Web 실행 흐름 메인 그래프는 프런트엔드 내부 표시 모델을 사용하며, 백엔드 `RunFlowSnapshot` 계약을 변경하지 않습니다:

- provider attempts는 `metadata.data_type`별로 데이터 소스 노드로 집계됩니다. 예: 실시간 시세, 일봉 데이터, 뉴스 여론.
- `context_block_*` 노드는 기본적으로 `ContextPack` 상세 안으로 접혀, 데이터 소스 스윔레인에서 provider attempts와 섞이지 않도록 합니다.
- 집계 노드를 클릭하면 상세 영역에서 attempts 표를 볼 수 있으며, "시도 펼치기"를 클릭하면 현재 집계 그룹의 하위 provider 노드가 토폴로지에 다시 나타납니다.
- 이벤트 스트림은 여전히 전체 이벤트를 표시합니다. 이벤트에 연결된 노드는 현재 보이는 노드에 매핑되며, 접힌 상태에서는 집계 노드를, 펼친 상태에서는 구체적인 attempt를 가리킵니다.
- 토폴로지 연결선은 다중 연결점 전략을 사용합니다: 가로 방향 주 흐름은 좌우 포트를, 같은 스윔레인의 상하 관계는 아래에서 위로 연결하며, fallback / retry는 계속 텍스트 라벨과 점선 스타일로 표현합니다.

## 실행 흐름 API

```http
GET /api/v1/analysis/tasks/{task_id}/flow
GET /api/v1/history/{record_id}/flow
```

- 두 인터페이스는 동일한 `RunFlowSnapshot` 계약을 반환합니다.
- active task에 diagnostics가 없으면 skeleton flow를 반환하며, provider / LLM 이벤트를 위조하지 않습니다.
- active task에 이미 recent `flow_event`가 있으면 snapshot은 이 실제 이벤트들을 반환하고, 이벤트 안의 노드 메타데이터를 바탕으로 임시 노드를 보충할 수 있습니다.
- completed history는 `context_snapshot.diagnostics`와 `analysis_context_pack_overview`에서 전체 토폴로지를 우선 구성합니다.
- 시장 지수 장 마감 리뷰 이력 기록은 `code=MARKET`, `report_type=market_review`를 사용하며, 마찬가지로 `/history/{record_id}/flow`와 Web 실행 흐름 패널을 사용하고 별도의 UI 분기를 제공하지 않습니다.
- `cancel_requested`와 `cancelled`는 유효한 실행 흐름 상태이며, 사용자 취소를 `failed`로 매핑해서는 안 됩니다.

## 실행 흐름 뷰

실행 흐름 뷰는 실행 진단 요약 위에 있는 시각화된 트러블슈팅 진입점으로, 한 번의 분석이 트리거, 데이터 수집, ContextPack 조립, LLM 생성을 거쳐 저장/알림에 이르는 대략적인 경로를 연결해 보여 줍니다. 진단 요약의 `copy_text`를 대체하지 않으며, 동일한 마스킹된 진단 증거를 노드, 연결선, 이벤트 및 요약 지표로 구성하여 Web 홈 화면에서 이상 또는 강등 구간을 빠르게 찾을 수 있게 합니다.

백엔드는 두 개의 읽기 전용 스냅샷 인터페이스를 제공합니다:

```http
GET /api/v1/analysis/tasks/{task_id}/flow
GET /api/v1/history/{record_id}/flow
```

- `tasks/{task_id}/flow`는 활성 작업을 대상으로 합니다. 작업이 아직 메모리 큐에 있으면 현재 작업 스냅샷을 우선 반환하고, 작업이 완료되었으면 같은 `task_id/query_id`로 이력 진단 읽기를 시도할 수 있습니다. 진단이 없으면 skeleton flow를 반환하며, provider, LLM 또는 알림 이벤트를 위조하지 않습니다.
- `history/{record_id}/flow`는 이력 리포트를 대상으로 하며, 이력 기록 기본 키 ID 또는 해석 가능한 `query_id`를 지원합니다. 일반 개별 종목 분석과 `MARKET/market_review` 시장 지수 장 마감 리뷰는 동일한 `RunFlowSnapshot` 계약을 재사용합니다.
- 같은 페이지에서 개별 종목 분석을 트리거할 때, 개별 종목 흐름은 필요에 따라 당일 시장 지수 컨텍스트를 생성하거나 재사용할 수 있습니다. 이는 독립적인 개별 종목 분석 단계가 아니라 Prompt 배경 생성입니다. 백그라운드에서는 별도의 `market_context_*` query_id와 `scope=daily_market_context`로 해당 시장 지수 컨텍스트를 저장하여 개별 종목 리포트와 query_id를 공유하지 않도록 합니다.
- 초기에 기록된 혼합 진단과의 호환을 위해, 실행 흐름은 이력을 읽을 때 리포트 유형별로 저위험 필터링을 수행합니다: `MARKET/market_review` 기록에서는 개별 종목 시세, 일봉, 기술, 펀더멘털 및 매물대(칩 분포) provider 노드를 숨기고, 개별 종목 기록에서는 첫 개별 종목 시세 이전의 시장 지수 뉴스 검색과 첫 개별 종목 LLM 이전의 시장 지수 저장/알림 노드를 숨깁니다.
- 알림이 건너뛰어졌거나 설정되지 않은 경우 `attempts=0`을 허용하며, 실행 흐름에는 skipped로 표시합니다. 더 이상 Pydantic 검증 실패로 `/flow`가 500을 반환하지 않습니다.
- 스냅샷 최상위에는 `summary`, `lanes`, `nodes`, `edges`, `events`, `generated_at`이 포함됩니다. 노드 상태는 `pending/running/success/failed/degraded/fallback/timeout/cancel_requested/cancelled/skipped/unknown`을 사용하며, 이 중 사용자 취소 계열 상태는 `failed`로 매핑되지 않습니다.
- 오래된 이력, `context_snapshot.diagnostics` 누락 또는 증거 부족 시 백엔드는 `unknown` 또는 skeleton 노드를 반환합니다. Web 측은 빈/알 수 없음 상태로 표시하며, 리포트 상세 읽기에는 영향을 주지 않습니다.

Web 진입점:

- 홈 화면의 활성 작업 카드에 실행 흐름 진입점이 있으며, 드로어를 열면 `task_id`로 작업 스냅샷을 가져옵니다.
- 이력 리포트 요약과 실행 진단 영역에 실행 흐름 진입점이 있으며, 드로어를 열면 이력 기록 ID로 이력 스냅샷을 가져옵니다.
- 패널은 요약, 기본 토폴로지, 이벤트 스트림 및 노드 상세를 표시합니다. 복잡한 토폴로지 집계, 실시간 증분 이벤트 및 레이아웃 polish는 후속 단계에서 계속 다듬습니다.

마스킹 및 호환 경계:

- 실행 흐름은 기존 작업 정보, 이력 결과 및 `context_snapshot.diagnostics`의 저민감도 진단 필드만 읽으며, 설정 항목을 추가하지 않고 데이터베이스 구조를 바꾸지 않으며 오래된 이력을 마이그레이션하지 않습니다.
- `model`, `provider`, `fallback_model`은 실제로 진단된 호출 정보를 표시하는 데만 쓰이며, 모델 선택, 요청 라우팅, Base URL 해석 또는 설정 저장에 관여하지 않습니다.
- `metadata`, 오류 정보 및 로컬 경로는 백엔드에서 잘라내기와 마스킹을 거쳐 API key, token, cookie, webhook, prompt/raw response, 프록시 헤더 및 로컬 절대 경로가 노출되지 않도록 합니다.
- 롤백 시 Web 진입점과 조회 경로를 제거할 수 있습니다. 백엔드에 추가된 읽기 전용 스냅샷 인터페이스는 기존 분석, 이력, 알림 또는 진단 요약 인터페이스의 성공/실패 의미를 바꾸지 않습니다.

## 상태 문구

전체 상태:

- `normal`: 정상
- `degraded`: 부분 강등
- `failed`: 실패
- `unknown`: 알 수 없음

컴포넌트 상태:

- `ok`: 정상
- `degraded`: 최근 실패 후 강등됨
- `failed`: 실패
- `unknown`: 알 수 없음
- `not_configured`: 설정되지 않음
- `skipped`: 건너뜀

## 상호작용 경계

- 진단 영역은 기본적으로 접혀 있어 리포트 주요 내용을 밀어내지 않습니다.
- 첫 화면에는 전체 상태, 주요 원인 및 필요한 trace 정보만 표시합니다.
- 컴포넌트 상태와 고급 JSON 필드는 펼침 영역 안에 두며, 고급 필드는 다시 2단계로 접어 정보 과부하를 방지합니다.
- 오래된 리포트, 인터페이스 실패 또는 증거 부족 시 `unknown`을 표시하며, 리포트 읽기에는 영향을 주지 않습니다.

## 호환성 경계

- 이번 라운드에서는 `.env` 설정 항목을 추가하지 않고, 데이터베이스 구조를 수정하지 않으며, 데이터 마이그레이션을 도입하지 않습니다.
- Web은 Phase 1/2에서 이미 추가된 선택적 필드와 읽기 전용 진단 인터페이스만 사용합니다. 백엔드는 `src/core/pipeline.py`, `src/services/run_diagnostics.py`, `src/storage.py`, `src/services/history_service.py`의 진단 영속화 및 갱신 로직을 보완하고, `api/v1/endpoints/history.py`를 통해 읽기 가능한 엔드포인트를 제공합니다.
- 백엔드 변경 범위에는 작업 오케스트레이션, 이력 저장 후 보완 기록, 이력 진단 조회 및 알림 결과 진단 기록이 포함됩니다. 이 경로들은 `context_snapshot.diagnostics` 진단 스냅샷과 요약만 추가하며, 분석 주 흐름, 알림 발송 성공/실패 의미 또는 이력 리포트 본문 필드를 바꾸지 않습니다.
- 복사 텍스트는 백엔드가 생성하고 마스킹하며, 프런트엔드는 표시와 복사만 담당합니다.
- Desktop은 Web 빌드 산출물을 재사용하며, Electron 메인 프로세스나 패키징 스크립트를 별도로 변경하지 않았습니다.
- 런타임 설정/모델/provider/base_url 호환 의미는 조정하지 않습니다: 진단 영속화 경로 외에는 provider 우선순위, LiteLLM 라우팅, 런타임 정리 및 설정 폴백 로직을 변경하지 않습니다.
- 오래된 이력 및 오래된 설정의 호환 규칙은 그대로입니다: 이력 진단 조회에 추가된 선택적 필드는 기존 이력 조회 응답 파싱에 영향을 주지 않습니다. 롤백 방법은 이번 라운드의 표시 및 관련 프런트엔드 조회 경로를 제거하거나, 기존 가이드에 따라 모델과 설정을 복원하는 것입니다.
- 롤백 전략: 프런트엔드 표시와 조회 진입점을 우선 롤백합니다. 새로 추가된 경로를 완전히 격리해야 한다면 이번 라운드 PR을 롤백할 수 있습니다(롤백 후 이력 기록의 기존 응답은 유지되며, 새 진단 엔드포인트는 더 이상 Web에 표시되지 않습니다).

### 구조화 검사에 대한 설명

이번 라운드 review의 구조화 검사가 외부 모델/API 호환성 및 런타임 설정 마이그레이션 위험을 감지했습니다. 재검토 후 결론은 다음과 같습니다:

- 모델명/provider/Base URL: 이번 라운드는 어떤 모델명, provider, Base URL, channel 또는 fallback 기본값도 추가, 교체, 재정렬하지 않으며, `LITELLM_MODEL`, `AGENT_LITELLM_MODEL`, `VISION_MODEL`, `LITELLM_FALLBACK_MODELS`, `OPENAI_*`, `GEMINI_*`, `ANTHROPIC_*`, `DEEPSEEK_*`의 해석 우선순위도 바꾸지 않습니다.
- SDK/의존성 기본값: 이번 라운드는 `requirements.txt`, `package.json` 의존성 제약이나 LiteLLM/OpenAI-compatible 호출 기본 파라미터를 수정하지 않습니다. 외부 출처는 여전히 `docs/llm-providers.md`와 `docs/LLM_CONFIG_GUIDE*.md`에 기록된 공식 문서와 현재 고정된 의존성 설명을 기준으로 합니다.
- 저장 전 정리/설정 마이그레이션: 이번 라운드는 `.env`, Web 설정 페이지 channel, 데스크톱 사용자 데이터 디렉터리, Docker 런타임 설정 파일 또는 이전 설정의 마이그레이션, 정리, 삭제, 재기록 전략 변경을 트리거하지 않습니다.
- 이번 라운드의 실제 런타임 변경은 기존 분석 trace, provider/LLM/알림 결과 및 마스킹된 오류 요약을 `context_snapshot.diagnostics`에 기록하고, 이력 읽기 전용 인터페이스와 Web의 기본 접힘 패널로 표시하는 것뿐입니다. 진단 기록 실패는 fail-open으로 처리되며, 분석이나 알림의 성공/실패 판정을 바꾸지 않습니다.
- 따라서 이번 건은 구조화 검사 오탐/문서 설명에 해당하며, 새 공식 출처, 이전 설정 마이그레이션 단계 또는 provider 폴백 경로를 실행할 필요가 없습니다. 롤백이 필요하면 이 절의 롤백 전략에 따라 진단 표시/조회 진입점을 제거하면 되며, 모델과 런타임 설정 복원 경로는 변하지 않습니다.

## 호환성 회귀 및 검증(PR 병합 전 핵심 증거)

- 백엔드 회귀 커버리지:
  - `tests/test_pipeline_market_phase_context.py`
  - `tests/test_realtime_types.py`
  - `tests/test_scheduler_background.py`
  - `tests/test_analysis_api_contract.py`(부분 집합: 진단 컨텍스트 입출력 파라미터/상태 조회 계약)
  - `tests/test_analysis_history.py`(부분 집합: 이력 API 및 영속화 경로)
- 커버 관계: API 계약은 `tests/test_analysis_api_contract.py`와 `tests/test_analysis_history.py`가 커버하고, 작업 오케스트레이션, 이력 저장 및 `context_snapshot.diagnostics`는 `tests/test_pipeline_market_phase_context.py`가 커버합니다. 알림 경로는 `./scripts/ci_gate.sh`의 기존 알림 회귀와 import 검사로 보완합니다.
- 회귀 명령(PR 병합 전 최소한 모두 통과함을 확인):

```bash
./scripts/ci_gate.sh
python -m pytest tests/test_realtime_types.py tests/test_scheduler_background.py tests/test_pipeline_market_phase_context.py tests/test_analysis_api_contract.py tests/test_analysis_history.py
cd apps/dsa-web && npm run lint && npm run build
```

## 검증 권장 사항

```bash
cd apps/dsa-web
npm run lint
npm run build
```

추가로 실행 가능(비차단):

```bash
cd apps/dsa-web
npm test -- --run src/components/report/__tests__/ReportDiagnostics.test.tsx src/components/tasks/__tests__/TaskPanel.test.tsx src/hooks/__tests__/useTaskStream.test.tsx
```

추가로 결정적 스크립트 검증 가능:

```bash
python -m py_compile api/v1/endpoints/analysis.py api/v1/endpoints/history.py api/v1/schemas/analysis.py api/v1/schemas/history.py src/core/pipeline.py src/services/run_diagnostics.py src/storage.py
```

## 롤백

최소 롤백 방법: Phase 3 PR을 revert합니다. 이번 라운드는 선택적 필드와 읽기 가능 인터페이스 강화이므로, 롤백 후에도 백엔드 이력 스냅샷과 이미 저장된 데이터는 유지되며, Web은 더 이상 진단 패널과 trace 진단 진입점을 표시하지 않습니다.
