# openclaw Skill 연동 가이드

이 문서는 [openclaw](https://github.com/openclaw/openclaw) Skill을 통해 daily_stock_analysis의 REST API를 호출하여, openclaw 대화에서 종목 분석을 트리거하는 방법을 설명합니다.

## 개요

- **연동 방식**: openclaw Skill이 HTTP로 daily_stock_analysis(DSA) REST API를 호출
- **적용 시나리오**: DSA API 서비스를 이미 배포했고, openclaw 대화에서 분석을 트리거하고 싶은 경우(예: 「마오타이 분석해 줘」「analyze AAPL」)
- **같은 유형의 소비자**: 2026-08-11에 출시된 [Grok Bot](https://x.ai/bot)(Skills / Routines / MCP / computer use)도 같은 REST 계약을 사용하므로, 별도의 병렬 API를 만들지 마세요. [Grok Bot 연동](grok-bot-integration.md)을 참고하세요.

## 사전 조건

1. **daily_stock_analysis가 반드시 실행 중이어야 함**: `python main.py --serve-only`를 실행하거나 Docker로 배포하여 API를 장기적으로 사용할 수 있게 합니다
2. **openclaw에 HTTP 호출 기능이 있어야 함**: 예를 들어 `system.run`으로 curl을 실행하거나, 내장 HTTP 도구(api-tester 등)를 사용합니다
3. **안내**: GitHub Actions는 정기 작업만 수행하며 API를 장기적으로 노출하지 않으므로, DSA를 로컬 또는 Docker에서 실행해야 합니다

## 핵심 API 참고

| 인터페이스 | 메서드 | 용도 |
|------|------|------|
| `/api/v1/analysis/analyze` | POST | 분석 트리거(주 진입점) |
| `/api/v1/analysis/status/{task_id}` | GET | 비동기 작업 상태 |
| `/api/v1/agent/chat` | POST | Agent 전략 종목 문의(`AGENT_MODE=true` 필요) |
| `/api/health` | GET | 헬스 체크 |

### 분석 트리거 요청 본문

```json
{
  "stock_code": "600519",
  "report_type": "detailed",
  "force_refresh": true,
  "async_mode": false,
  "notify": false
}
```

- `stock_code`: 종목 코드(필수)
- `report_type`: `simple` | `detailed` | `brief`
- `force_refresh`: 불리언, 강제 새로고침 여부(캐시 무시)
- `async_mode`: 불리언, `false`이면 동기로 반환하고, `true`이면 202 + `task_id`를 반환하므로 폴링이 필요
- `notify`: 불리언, 설정된 외부 알림 채널로 푸시할지 여부. **API 기본값은 `true`**입니다. 대화 중 채팅에서만 결과를 보고 싶다면 반드시 `false`를 명시적으로 전달하세요

**주의**: `force_refresh`, `async_mode`, `notify`는 문자열이 아니라 불리언 타입입니다.

### 응답 예시(동기 모드)

```json
{
  "query_id": "abc123def456",
  "stock_code": "600519",
  "stock_name": "贵州茅台",
  "report": {
    "summary": {
      "analysis_summary": "...",
      "operation_advice": "持有",
      "action": "hold",
      "action_label": "持有",
      "trend_prediction": "看多",
      "sentiment_score": 75
    },
    "strategy": {
      "ideal_buy": "1850",
      "stop_loss": "1780",
      "take_profit": "1950"
    }
  },
  "created_at": "2026-03-13T10:00:00"
}
```

## 중요한 제한 사항과 안내

- **종목 코드만 지원**: API는 중국어 이름(예: 「茅台」)을 받지 않으므로, Skill 측에서 해석하거나 사용자에게 코드(예: 600519, AAPL)를 제공하도록 안내해야 합니다
- **동기 모드 소요 시간**: `async_mode: false`일 때 1회 분석에 약 2–5분이 걸리므로, openclaw 또는 HTTP 클라이언트의 타임아웃이 충분한지 확인하세요
- **비동기 모드**: `async_mode: true`이면 202 + `task_id`를 반환하며, `status: completed`가 될 때까지 `GET /api/v1/analysis/status/{task_id}`를 폴링해야 합니다

## 종목 코드 형식

| 유형 | 형식 | 예시 |
|------|------|------|
| A주 | 6자리 숫자 | `600519`, `000001`, `300750` |
| 베이징증권거래소 | 8/4/92로 시작하는 6자리, `BJ` 접두사 또는 `.BJ` 접미사 지원 | `920748`, `BJ920493`, `920493.BJ` |
| 홍콩 주식 | hk + 5자리 숫자 | `hk00700`, `hk09988` |
| 미국 주식 | 1-5개 알파벳(선택적 .X 접미사) | `AAPL`, `TSLA`, `BRK.B` |
| 미국 지수 | SPX/DJI/IXIC 등 | `SPX`, `DJI`, `NASDAQ`, `VIX` |

## 설정 방법

`~/.openclaw/openclaw.json`에 설정합니다.

```json
{
  "skills": {
    "entries": {
      "daily-stock-analysis": {
        "enabled": true,
        "env": {
          "DSA_BASE_URL": "http://localhost:8000"
        }
      }
    }
  }
}
```

- 로컬 배포: `http://localhost:8000` 또는 `http://127.0.0.1:8000`
- 원격 배포: 실제 URL로 바꿉니다
- **권장**: `DSA_BASE_URL`을 `/`로 끝내지 마세요

## 오류 응답 형식

| 상태 코드 | error 필드 | 설명 |
|--------|-------------|------|
| 400 | `validation_error` | 파라미터 오류(예: stock_code 누락) |
| 409 | `duplicate_task` | 해당 종목이 이미 분석 중이므로 중복 제출 거부 |
| 500 | `internal_error` / `analysis_failed` | 분석 과정에서 오류 발생 |

## 전체 SKILL.md 예시

다음 내용을 `~/.openclaw/skills/daily-stock-analysis/SKILL.md`에 저장합니다.

```markdown
---
name: daily-stock-analysis
description: daily_stock_analysis API를 호출하여 종목 스마트 분석을 수행합니다. 사용자가 「마오타이 분석해 줘」「analyze AAPL」「600519 좀 봐 줘」 등을 요청할 때 사용합니다. 종목 코드만 지원하며 중국어 이름은 지원하지 않습니다.
metadata:
  {"openclaw": {"requires": {"env": ["DSA_BASE_URL"]}, "primaryEnv": "DSA_BASE_URL"}}
---

## 트리거 조건

사용자가 특정 종목의 분석을 요청할 때(예: 「마오타이 분석해 줘」「analyze AAPL」「600519 좀 봐 줘」) 이 Skill을 사용합니다.

## 워크플로

1. **종목 코드 추출**: 사용자 메시지에서 종목 코드(예: 600519, AAPL, hk00700)를 식별합니다. 사용자가 이름(예: 「茅台」/마오타이)만 제공했다면 종목 코드를 제공하도록 안내하거나, 일반적인 매핑(茅台→600519)을 사용합니다.
2. **API 호출**: `{DSA_BASE_URL}/api/v1/analysis/analyze`로 POST 요청을 보냅니다. 요청 본문:
   ```json
   {"stock_code": "<추출한 코드>", "report_type": "detailed", "force_refresh": true, "async_mode": false, "notify": false, "skills": ["bull_trend"]}
   ```
   > 대화 중 분석에서는 반드시 `"notify": false`를 명시적으로 전달하세요(생략하면 API 기본값이 `true`이므로 설정된 채널로 푸시됩니다). `skills`는 선택적 전략 ID 배열입니다. 과거 필드 `strategies`도 호환을 위해 유지되지만 `skills` 사용을 권장합니다.
3. **응답 대기**: 동기 모드에서는 분석에 약 2–5분이 걸리므로 HTTP 클라이언트 타임아웃이 충분한지 확인하세요(300초 이상 권장).
4. **결과 파싱**: 응답의 `report.summary`에서 `operation_advice`, `trend_prediction`, `analysis_summary`를, `report.strategy`에서 `ideal_buy`, `stop_loss`, `take_profit`을 추출하여 간결한 형식으로 사용자에게 보여 줍니다. 외부 연동은 자유 텍스트 `operation_advice`만 계속 읽어도 됩니다. 구조화된 표시가 필요하면 선택적 `action` / `action_label`(8가지 상태: `buy|add|hold|reduce|sell|watch|avoid|alert`)을 우선 읽을 수 있습니다. 과거 기록에 필드가 없으면 `operation_advice` 텍스트 표시로 폴백할 수 있지만, 이 폴백은 안정적인 API action과 동등하지 않습니다. 기존 3가지 상태 통계 기준은 여전히 `decision_type`입니다.
5. **오류 처리**:
   - 연결 실패: DSA가 실행 중인지, DSA_BASE_URL이 올바른지 확인하도록 안내
   - 400: stock_code 형식 확인
   - 409: 해당 종목이 분석 중이므로 잠시 후 재시도하거나 작업 상태를 조회
   - 500: DSA 로그를 확인하여 문제를 해결하도록 안내

## 종목 코드 형식

- A주: 6자리 숫자(600519, 000001)
- 베이징증권거래소: 8/4/92로 시작하는 6자리, BJ 접두사 또는 .BJ 접미사 지원(920748, BJ920493, 920493.BJ)
- 홍콩 주식: hk + 5자리 숫자(hk00700)
- 미국 주식: 1–5개 알파벳(AAPL, TSLA, BRK.B)
- 미국 지수: SPX, DJI, IXIC 등
```

## Agent 전략 종목 문의(선택)

daily_stock_analysis에서 `AGENT_MODE=true`를 활성화했다면 Agent 전략 종목 문의 인터페이스를 호출할 수 있으며, 다중 턴 대화와 다양한 전략(전론(缠论), 이동평균선 골든크로스 등)을 지원합니다.

```bash
# {DSA_BASE_URL}을 실제로 설정한 API 주소로 바꾸세요(예: http://localhost:8000)
curl -X POST {DSA_BASE_URL}/api/v1/agent/chat \
  -H 'Content-Type: application/json' \
  -d '{"message": "用缠论分析 600519", "session_id": "optional-session-id"}'
```

응답에는 `content`(분석 결론)와 `session_id`(다중 턴 대화용)가 포함됩니다. (예시 메시지 "用缠论分析 600519"는 "전론으로 600519를 분석해 줘"라는 뜻이며, 한국어 등 다른 언어로 질문해도 됩니다.)

## 문제 해결

| 증상 | 가능한 원인 | 처리 권장 사항 |
|------|----------|----------|
| 연결 실패 | DSA 미실행, 포트 오류, 방화벽 | `python main.py --serve-only`가 시작되었는지 확인하고 `DSA_BASE_URL`을 점검 |
| 400 오류 | stock_code 형식 오류 또는 누락 | 코드 형식을 확인하고(위 표 참고), 요청 본문에 `stock_code`가 포함되어 있는지 확인 |
| 500 오류 | AI 설정, 데이터 소스, 네트워크 문제 | DSA 로그를 확인하고, `LITELLM_MODEL`과 해당 Key(예: `GEMINI_API_KEY` / `XAI_API_KEY`)가 설정되었는지 확인 |
| Agent 400 | Agent 모드 미활성화 | DSA의 `.env`에 `AGENT_MODE=true` 설정 |
| 분석 타임아웃 | 동기 모드 대기 시간이 너무 김 | HTTP 클라이언트 타임아웃을 늘리거나 `async_mode: true`로 바꿔 상태를 폴링 |

## 인증 안내

기본적으로 DSA API는 인증이 필요하지 않습니다. `.env`에서 `ADMIN_AUTH_ENABLED=true`를 활성화했다면 Skill 호출 시 로그인 후 받은 Cookie를 함께 보내야 하며, 구체적인 방법은 openclaw의 HTTP 도구 기능에 따라 다릅니다(현재 API는 Cookie 인증만 지원하며 Bearer Token은 지원하지 않음).
