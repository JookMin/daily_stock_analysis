# Grok Bot 연동 안내

이 문서는 [daily_stock_analysis](https://github.com/ZhuLinsen/daily_stock_analysis)(DSA)가 **2026-08-11**에 출시된 [Grok Bot](https://x.ai/bot)(xAI의 AI teammate 제품으로, 일반 Grok 채팅이 아님)과 어떻게 연동되는지 설명합니다.

새로운 API, 환경 변수, provider 또는 런타임 분기를 추가하지 않습니다. Grok Bot은 기존 REST / Skill 계약만 사용합니다.

## 먼저 두 경로를 구분하세요

| 경로 | 무엇인가 | 설정 방법 | 아닌 것 |
| --- | --- | --- | --- |
| **Grok을 분석 모델로 사용** | LiteLLM이 `xai/*`에 직접 연결되어 DSA가 Grok으로 리포트를 작성 | `XAI_API_KEY` + `LITELLM_MODEL=xai/<공식 모델 ID>`, [LLM 설정 가이드](LLM_CONFIG_GUIDE.md) 참고 | Grok Bot 제품이 아님 |
| **Grok Bot을 팀원으로 사용** | 영구 클라우드 컴퓨터, Skills, Routines, MCP/Connectors, computer use를 갖춘 teammate | Bot이 DSA에 배포된 HTTP API를 호출하거나, 자신의 컴퓨터에서 `python main.py` 실행 | Bot을 `LITELLM_MODEL`로 설정하지 말 것 |

두 경로는 동시에 사용할 수 있습니다. DSA는 `xai/grok-*`로 분석하고, Grok Bot이 다시 리포트 / `DecisionSignal`을 읽습니다.

## 권장 연동 순서

1. 먼저 DSA API가 장기적으로 접근 가능하도록 합니다: `python main.py --serve-only` 또는 Docker. GitHub Actions는 정기 작업만 수행하며 API를 장기적으로 노출하지 않습니다.
2. Grok Bot에 Skill을 하나 넣습니다([openclaw Skill](openclaw-skill-integration.md)의 `SKILL.md` 예시를 직접 수정하거나 [`docs/examples/grok_bot/SKILL.md`](examples/grok_bot/SKILL.md)를 사용).
3. 장중 모니터링 / 아침 브리핑이 필요할 때는 전체 분석을 반복 실행하지 말고 Bot Routine으로 `DecisionSignal` 조회를 호출합니다.
4. Bot이 HTTP를 안정적으로 호출할 수 있게 된 후에만 같은 인터페이스를 MCP Connector에 연결하는 것을 고려하세요. 이 저장소는 **P0에서 MCP server를 제공하지 않습니다**.

## Skill: 개별 종목 분석 트리거

openclaw와 동일한 주 진입점입니다. Bot / Routine은 **기본적으로 `async_mode: true`**를 사용합니다.

```http
POST {DSA_BASE_URL}/api/v1/analysis/analyze
Content-Type: application/json

{
  "stock_code": "600519",
  "report_type": "detailed",
  "force_refresh": true,
  "async_mode": true
}
```

- 비동기: 202 + `task_id`를 반환하며, 이후 `status: completed`가 될 때까지 `GET /api/v1/analysis/status/{task_id}`를 호출합니다. 완료된 리포트는 `result.report`에 있으며(`TaskStatus.result`는 `AnalysisResultResponse`), 응답 루트의 `report`를 읽지 마세요.
- 동기 타임아웃 후 비동기로 다시 실행하지 마세요. 동기 타임아웃 후에도 서버의 `_handle_sync_analysis`는 계속 실행되며 `TaskQueue`에 들어가지 않습니다. 이때 다시 `async_mode: true`로 요청하면 큐 중복 제거를 우회하여 LLM 비용과 푸시가 중복 발생합니다.
- HTTP 타임아웃이 300초 이상이고 사용자가 단일 결과를 기다리는 경우에만 `async_mode: false`를 사용하세요. 동기 응답의 리포트는 루트 수준 `report`에 있습니다.
- 헬스 체크: `GET /api/health`.
- 종목 문의 Agent(`AGENT_MODE=true` 필요): `POST /api/v1/agent/chat`.

결과 읽기 규칙(openclaw Skill과 동일하며, 병렬 필드를 피함):

- 자유 텍스트: `report.summary.operation_advice`, `trend_prediction`, `analysis_summary`(비동기는 접두사 `result.`)
- 구조화된 동작: 선택적 `action` / `action_label`(8가지 상태 `buy|add|hold|reduce|sell|watch|avoid|alert`)
- 과거 기록에 필드가 없으면 `operation_advice`로 폴백하며, 기존 3가지 상태 통계는 여전히 `decision_type`을 기준으로 합니다

Grok Bot Skill 본문은 [`docs/examples/grok_bot/SKILL.md`](examples/grok_bot/SKILL.md)를 참고하거나 [openclaw Skill](openclaw-skill-integration.md) 예시를 재사용할 수 있습니다. 환경 변수는 `DSA_BASE_URL`로 통일합니다.

## Skill: 시장 지수 장 마감 리뷰

`POST {DSA_BASE_URL}/api/v1/analysis/market-review`는 항상 202 수락 본문 + `task_id`를 반환하며, 장 마감 리뷰 본문이 아닙니다. 요청 본문에는 `send_notification`, `region`을 전달할 수 있습니다. 대화 중 채팅에서만 장 마감 리뷰를 보고 싶다면 반드시 `"send_notification": false`를 명시적으로 전달해야 합니다(API 기본값은 `true`이며, 이 인터페이스는 개별 종목 분석의 `notify` 필드를 읽지 않습니다).

`status: completed`가 될 때까지 `GET /api/v1/analysis/status/{task_id}`를 폴링하고, `TaskStatus` 최상위에서 `market_review_report` 또는 `market_review_payload`를 읽습니다(`result.report`에 있지 않음).

## Routine: DecisionSignal 사용

Routine이 매번 분석을 다시 실행하게 하지 마세요. 공개 조회 엔드포인트:

| 용도 | 인터페이스 |
| --- | --- |
| 특정 종목의 최신 active 신호 | `GET /api/v1/decision-signals/latest/{stock_code}` |
| 페이지 단위 필터링 | `GET /api/v1/decision-signals` |
| 사후 통계 | `GET /api/v1/decision-signals/outcomes/stats` |
| 유용 / 무용 피드백 | `GET/PUT /api/v1/decision-signals/{signal_id}/feedback` |

필드와 수명 주기는 [DecisionSignal 주제 문서](decision-signals.md)를 참고하세요. `DecisionSignal`은 권고만 기록하며, 주문이나 포지션 조정을 실행하지 않습니다.

Bot에 민감도가 낮은 컨텍스트를 제공해야 할 때는 [AnalysisContextPack](analysis-context-pack.md)의 공개 overview를 사용하고, 전체 `context_snapshot`을 Skill 프롬프트에 넣지 마세요.

## MCP / Connector / computer use

- **MCP**: 위 표의 REST를 tool로 감싸면 됩니다(`analyze_stock`, `get_latest_signal`, `market_review`). FastAPI 계약과 이중 원천으로 어긋나는 것을 피하기 위해 이 저장소는 당분간 MCP server를 내장하지 않습니다.
- **Connectors**: Grok Bot은 Feishu(飞书) / 이메일 등에 로그인할 수 있습니다. DSA 자체 알림 채널은 여전히 `.env`에 있는 기존 webhook을 사용하며, Bot을 거쳐 전달할 필요가 없습니다.
- **Computer use**: Bot의 클라우드 컴퓨터에 이미 clone하고 `.env`를 설정한 경우에만 `python main.py --stocks 600519,AAPL` 또는 `python main.py --market-review` 실행에 적합합니다. 인증, 타임아웃 및 비동기 작업 처리를 위해 기본적으로는 여전히 HTTP를 권장합니다.

## 인증

기본적으로 DSA API는 인증이 필요하지 않습니다. `ADMIN_AUTH_ENABLED=true`인 경우 현재는 로그인 후의 Cookie만 지원하며, **Bearer Token은 지원하지 않습니다**. Grok Bot이 `Authorization: Bearer`만 보낼 수 있다면, API를 인증 없이 유지하고 수신 네트워크 대역을 제한하거나 리버스 프록시 계층에서 별도 인증을 수행하세요. `XAI_API_KEY`를 DSA API의 인증 키로 사용하지 마세요.

## 명시적으로 하지 않는 것

- Grok Bot을 LiteLLM managed channel로 등록하지 않습니다.
- `GROK_BOT_*` 환경 변수를 추가하지 않습니다.
- 병렬 `DecisionSignal` / `AnalysisContextPack` schema를 따로 복제하지 않습니다.
- 이 페이지에서 특정 `grok-*` 모델이 현재 `litellm` 제약 내에서 반드시 사용 가능하다고 약속하지 않습니다. 모델은 [xAI 문서](https://docs.x.ai/docs)를 기준으로 하며, `python scripts/check_env.py --llm`으로 실측하세요.

## 최소 인수 테스트

1. DSA: `python scripts/check_env.py --config`; xAI 모델을 사용한다면 `python scripts/check_env.py --llm`도 실행합니다.
2. `GET {DSA_BASE_URL}/api/health`가 성공합니다.
3. Bot Skill이 실제 코드 하나(예: `AAPL` 또는 `600519`)에 대해 `operation_advice` 또는 `action`을 받습니다(비동기 경로는 `result.report`에서 읽음).
4. 시장 지수 장 마감 리뷰가 202 accepted만 받는 것이 아니라 status에서 `market_review_report` 또는 `market_review_payload`를 받을 수 있습니다.
5. Routine이 분석을 다시 실행하지 않고도 `GET /api/v1/decision-signals/latest/{stock_code}`의 JSON을 읽을 수 있습니다.
