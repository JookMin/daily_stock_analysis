---
name: daily-stock-analysis
description: daily_stock_analysis API를 호출하여 주식 분석을 수행합니다. 사용자가 「分析茅台」「analyze AAPL」「帮我看看 600519」처럼 말하거나 시장 지수 장 마감 리뷰를 원할 때 사용합니다. 종목 코드를 우선 사용합니다.
---

# daily_stock_analysis

이 Skill은 Grok Bot(2026-08-11 AI teammate)용입니다. HTTP로 배포된 DSA를 호출하며, Bot을 LiteLLM provider로 설정하지 마십시오.

환경 변수 `DSA_BASE_URL`(DSA API 루트 주소, 끝에 슬래시 없음)이 필요합니다.

## 사용 시점

- 단일 또는 여러 종목 분석
- 특정 종목의 최신 DecisionSignal 조회(아침 브리핑 / 장중 모니터링 Routine)
- 시장 지수 장 마감 리뷰

## 작업 흐름

1. 종목 코드 추출: A주 6자리(`600519`), 홍콩 주식 `hk00700`, 미국 주식 `AAPL`, 대만 주식 `.TW` / `.TWO`. 중국어 이름만 있는 경우 먼저 사용자에게 코드를 요청하거나 일반적인 매핑을 사용합니다(茅台(마오타이) → `600519`).
2. 전체 분석이 필요하면 POST `{DSA_BASE_URL}/api/v1/analysis/analyze`를 호출합니다. **Routine이거나 Bot HTTP 타임아웃을 초과할 것으로 예상되는 분석은 처음부터 비동기를 사용**하고, 동기로 먼저 보낸 뒤 비동기로 다시 보내지 마십시오. 동기 호출이 타임아웃되어도 서버의 `_handle_sync_analysis`는 계속 실행되며 `TaskQueue`에 들어가지 않으므로, 이후 `async_mode: true`를 보내면 큐 중복 제거를 우회하여 과금과 푸시가 중복됩니다.

```json
{
  "stock_code": "<code>",
  "report_type": "detailed",
  "force_refresh": true,
  "async_mode": true
}
```

202 + `task_id`가 반환되면 `status: completed`가 될 때까지 `GET {DSA_BASE_URL}/api/v1/analysis/status/{task_id}`를 폴링합니다. 완료된 리포트는 `result.report`에 있으며, 응답 루트의 `report`를 읽지 마십시오.

Bot HTTP 타임아웃이 300초 이상이고 사용자가 단일 동기 결과를 기다리는 경우에만 `async_mode: false`를 사용합니다. 동기 호출이 타임아웃된 뒤 비동기로 다시 실행하지 마십시오. 먼저 해당 종목에 진행 중인 작업이 있는지(409 / status) 조회하거나 최신 DecisionSignal을 읽습니다.

3. 분석을 다시 실행하지 않고 최신 제안만 필요한 경우: `GET {DSA_BASE_URL}/api/v1/decision-signals/latest/{stock_code}`.
4. 시장 지수 장 마감 리뷰: `POST {DSA_BASE_URL}/api/v1/analysis/market-review`. 대화 내에서 확인할 때는 `"send_notification": false`를 명시적으로 전달해야 합니다(기본값 `true`; 개별 종목용 `notify`는 읽지 않음). 항상 202 + `task_id`를 반환하며 리뷰 본문이 아닙니다. 같은 status 인터페이스를 폴링하고, 완료 후 최상위의 `market_review_report` 또는 `market_review_payload`를 읽습니다(`result.report`에 있지 않음).
5. 헬스 체크에 실패하면 먼저 `GET {DSA_BASE_URL}/api/health`를 호출합니다.

## 결과 제시 방법

- 동기 분석: `report.summary.operation_advice`, `trend_prediction`, `analysis_summary`
- 비동기 분석: `result.report.summary.operation_advice`, `result.report.summary.trend_prediction`, `result.report.summary.analysis_summary`
- 구조화된 동작: `action` / `action_label`(`buy|add|hold|reduce|sell|watch|avoid|alert`); 비동기일 때는 `result.report.summary`에 있음
- 계획: 동기 `report.strategy.ideal_buy` / `stop_loss` / `take_profit`; 비동기 `result.report.strategy.*`
- 시장 지수 장 마감 리뷰: `market_review_report`(텍스트) 또는 `market_review_payload`(구조화)
- 필드가 없으면 `operation_advice`로 대체하며, 기존 3상태 통계는 여전히 `decision_type`을 봅니다
- DecisionSignal은 제안만 표시하며, 주문하거나 포지션을 조정하지 않습니다

## 오류

| 상태 | 처리 |
| --- | --- |
| 연결 실패 | DSA가 실행 중인지, `DSA_BASE_URL`이 올바른지 확인 |
| 400 | `stock_code` 확인 |
| 409 | 해당 종목이 분석 중이므로 기존 `existing_task_id`의 status를 조회; 별도의 분석을 새로 시작하지 않음 |
| 500 | DSA 로그 확인; `LITELLM_MODEL`과 해당 Key(선택 사항 `XAI_API_KEY` 포함) 확인 |

`ADMIN_AUTH_ENABLED=true`인 경우 현재 API는 Cookie만 인정하며 Bearer는 인정하지 않습니다. `XAI_API_KEY`를 DSA API 키로 사용하지 마십시오.
