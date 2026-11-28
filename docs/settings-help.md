# 설정 페이지 설정 도움말 유지 관리 안내

설정 페이지의 설정 도움말은 설정 항목의 핵심 설명을 WebUI 내부에 배치하여, 사용자가 설정 페이지와 문서 사이를 반복해서 오가는 일을 줄이기 위한 것입니다. 페이지에는 여전히 짧은 설명이 표시되며, 자세한 설명은 설정 항목 제목 옆의 help icon으로 엽니다.

이 문서는 도움말 시스템의 유지 관리 규칙만 설명하며, 전체 설정 문서를 대체하지 않습니다. 설정 의미, 기본값, 런타임 우선순위 및 문제 해결 세부 사항은 여전히 `.env.example`, `docs/full-guide.md` 및 해당 주제별 문서를 사실의 원천으로 삼습니다.

## 데이터 구조

백엔드 설정 레지스트리는 `src/core/config_registry.py`에서 필드에 도움말 메타데이터를 추가합니다.

- `help_key`: 프런트엔드 다국어 도움말 문구의 안정적인 key.
- `examples`: 그대로 표시할 수 있는 설정 예시. 민감한 필드는 `sk-xxxx`, `your_token` 같은 플레이스홀더만 사용할 수 있습니다.
- `docs`: 관련 문서 링크. 저장소 내 기존 주제별 문서나 전체 가이드를 우선 가리킵니다.
- `warning_codes`: 프런트엔드 또는 이후 검증 확장을 위한 안정적인 안내 code.

프런트엔드의 긴 문구는 `apps/dsa-web/src/locales/settingsHelp.ts`에서 관리합니다.

- 기본적으로 중국어 문구를 표시합니다.
- 영어 문구도 같은 구조를 유지하여 이후 언어 전환 확장을 쉽게 합니다.
- 문구는 용도, 값 설명, 영향 범위, 주의 사항 및 관련 문서를 설명해야 하며, 전체 주제별 문서를 복사해서는 안 됩니다.

## WebUI 언어 안내(설정 항목 아님)

이 프로젝트에는 정적 페이지 문구, 내비게이션 및 공용 컨트롤 문구에 사용되는 독립적인 WebUI 인터페이스 언어 기능(`zh` / `en`)이 새로 추가되었습니다. 이 상태는 `REPORT_LANGUAGE`와 분리되어 있으며, 리포트 언어의 의미를 변경하지 않습니다.

- 상태 키: `dsa.uiLanguage`(`localStorage`, 브라우저 측 영구 저장).
- 초기화 우선순위: `localStorage`의 유효한 값이 우선이며, 그다음 브라우저 언어(`zh-*` / `en-*`)를 인식하고, 마지막으로 `zh`로 폴백합니다.
- 이 언어 스위치는 `.env` 설정 필드에 속하지 않으며, `system/config`의 설정 가능 필드 목록에도 나타나지 않습니다.
- 인터페이스를 전환하면 접근성 의미를 위해 `document.documentElement.lang`(`zh-CN` 또는 `en`)도 함께 동기화됩니다.

## 적용 범위

PR1은 인프라와 첫 번째 대표 설정 항목을 다룹니다.

- `STOCK_LIST`
- `LITELLM_MODEL`
- `LLM_CHANNELS`
- `FEISHU_WEBHOOK_URL`
- `WEBUI_HOST`

PR2는 자주 사용되고 잘못 입력하기 쉬운 설정 항목을 계속 다룹니다.

- AI 모델 런타임: Agent 기본 모델, fallback 모델, 고급 YAML 라우팅, temperature, provider API Key, OpenAI-compatible Base URL.
- LLM Channels 편집기 내부 필드: 채널 이름, 프로토콜, Base URL, API Key, 모델 목록, 런타임 기능 감지, 기본 모델, Agent 기본 모델, fallback, Vision 및 temperature.
- 데이터 소스와 검색: Tushare, 종목 인덱스 원격 업데이트 스위치, 실시간 시세 우선순위, 실시간 기술 지표, 검색 API Key, SearXNG, 매물대(칩 분포), 뉴스 윈도.
- 알림: Webhook, Telegram, 이메일, Discord/Slack 등 채팅 플랫폼, 리포트 출력, Webhook SSL 검증.
- WebUI / auth / schedule / proxy: Host, Port, 로그인 보호, 신뢰할 수 있는 리버스 프록시, 정기 작업, 거래일 확인, 네트워크 프록시.

PR3 registered-field slice / 단계적 보완: Web 설정 페이지에서 실제로 표시/설정 가능한 필드의 Help 보완에 집중하며, 일반 설정 카드에 현재 보이는 필드와 AI legacy 조건부 표시 필드를 포함합니다.

- Agent 설정(22개 필드): 종목 문의 생성 방식, Agent 모드, 최대 추론 단계 수, 전략 목록, 전략 디렉터리, 자연어 라우팅, 아키텍처, 오케스트레이터 모드, 타임아웃, 리스크 거부권, Deep Research 예산/타임아웃, 메모리, 전략 자동 가중치, 전략 라우팅, 종목 문의 가시 대화 컨텍스트 압축, 이벤트 모니터링 스위치/간격, 알림 규칙 JSON. 일반 사용자에게는 새로운 `AGENT_BACKEND` 선택기만 보이며, 기존 `AGENT_GENERATION_BACKEND`는 설정 호환성을 위해서만 유지됩니다.
- 백테스트 설정(5개 필드): 백테스트 스위치, 평가 윈도, 최소 레코드 기간, 엔진 버전, 중립 수익 밴드.
- 리포트 설정(9개 필드): 요약만 푸시, 모델명 표시, 템플릿 디렉터리, 렌더링 엔진, 무결성 검증/재시도, 과거 신호 비교, 종목별 푸시, 이메일 병합.
- 알림 라우팅 설정(9개 필드): 리포트/알림/시스템 오류 채널 라우팅, 중복 제거/쿨다운, 무음 시간대/시간대, 최소 등급, 일일 요약(예약).
- 시스템 런타임(7개 필드): 로그 레벨, 디버그 모드, 최대 동시 실행 수, 분석 간격, 시장 지수 분석 스위치/시장/색상 구성.
- AI legacy 및 Anspire 설정: provider 전용 다중 Key, 모델명, 온도, Vision 모델, max tokens 및 Anspire LLM 게이트웨이 필드.
- 데이터 소스와 검색: TickPlus(A주 / ETF 최우선 추천, 가입 링크 포함), TickFlow, SerpAPI, Brave, Bocha, MiniMax, SearXNG 공개 인스턴스, BIAS 임곗값 및 Pytdx 서버 필드.
- 알림 고급 필드: Feishu(飞书) 고급 보안/애플리케이션 필드, Telegram topic, Discord/Slack 고급 필드, Pushover, ntfy, Gotify, PushPlus, ServerChan3, AstrBot 및 사용자 정의 Webhook 고급 템플릿/인증 필드.

Issue #1512 마무리 이후 Web 설정 페이지는 백엔드 설정 레지스트리에 등록된 정식 필드만 표시합니다. 등록되지 않은 `.env` key는 더 이상 일반 편집 가능한 설정 항목으로 표시되지 않으며, 이를 통해 raw key, `Auto-inferred field metadata.` 및 help 버튼이 없는 설정 항목이 중국어 인터페이스에 노출되는 것을 방지합니다. 이러한 key는 여전히 `.env` 파일이나 가져오기/내보내기 기능을 통해 유지 관리할 수 있습니다.

예외: `LLM_CHANNELS`가 선언한 동적 채널 상세 키(예: `LLM_DEEPSEEK_API_KEY`, `LLM_MY_PROXY_MODELS`)는 "AI 모델 연동" 편집기가 읽고 저장할 수 있도록 설정 인터페이스 응답에 유지됩니다. 이들은 일반 설정 카드로 표시되지 않으며, `WEB_SETTINGS_HIDDEN_FROM_UI`의 운영용 숨김 의미도 재사용하지 않습니다.

당분간 Web 설정 페이지에 표시하지 않는 저빈도/운영용 `.env` 변수에는 `DATABASE_PATH`, `SQLITE_*`, `USE_PROXY`, `PROXY_HOST`, `PROXY_PORT` 등이 있습니다. 이후 Web에서 이 필드들을 편집해야 한다면 자동 추론에 의존하지 말고, 먼저 `src/core/config_registry.py`에 정식으로 등록하고 help 메타데이터를 보완해야 합니다.

### 적용 경계

- `settingsHelp.ts`의 `settings.llm_channel.*` 계열은 LLM 채널 편집기 내부 필드 설명으로, 프런트엔드 렌더링에만 사용되며 `.env`의 개별 설정 항목에 대응하지 않습니다. 이는 편집기 사용성을 높이기 위한 PR2의 의도적인 "내장 확장" 설계입니다.
- 나머지 help 문구는 모두 `src/core/config_registry.py`의 특정 필드 `help_key`를 통해 백엔드 등록 메타데이터로 매핑될 수 있어야 하며, 문서 원천 및 `warning_codes`와 함께 통일적으로 유지 관리할 수 있어야 합니다.

## 사실 원천 우선순위

도움말 문구를 추가하거나 수정할 때는 다음 위치에서 우선 확인하세요.

1. `.env.example`: 설정 키 이름, 기본값, 예시 형식 및 민감 정보 플레이스홀더.
2. `docs/full-guide.md`: 주요 설정 설명, 실행 진입점 및 배포 맥락.
3. `docs/LLM_CONFIG_GUIDE.md`, `docs/llm-providers.md`: LLM 우선순위, Channels, provider/model, 호환 경계 및 문제 해결 안내.
4. 주제별 문서: 예를 들어 `docs/bot/feishu-bot-config.md`, `docs/deploy-webui-cloud.md`, `docs/desktop-package.md`.
5. 코드 구현 및 테스트: 문서와 코드가 일치하지 않을 때는 실행 가능한 구현을 우선 기준으로 삼고 문서를 함께 수정합니다.

## 유지 관리 경계

- 도움말 문구는 설정 저장, 검증, 런타임 우선순위, `.env` 쓰기 또는 환경 변수 오버라이드의 의미를 변경할 수 없습니다.
- 실제 키, 계정, token, Webhook 전체 값 또는 로컬 절대 경로를 표시하지 않습니다.
- LLM 관련 예시에 구체적인 provider 접두사, 모델명 또는 Base URL을 기재하는 경우 현재 저장소 문서나 공식 출처로 추적 가능해야 합니다. 그렇지 않으면 플레이스홀더를 사용하거나 사실 원천으로 링크해야 합니다.
- 서드파티 모델/API의 가용성, LiteLLM 호환 기간 또는 provider fallback 규칙은 설정 도움말에서 별도로 약속하지 않습니다. 변경이 필요하면 주제별 문서와 PR 호환성 설명을 반드시 함께 업데이트해야 합니다.
- 중국어·영어 이중 언어 문구는 같은 의미 범위를 유지해야 합니다. 한 언어만 업데이트하는 경우 전달 설명에 그 이유를 명시해야 합니다.
- 첫 화면의 짧은 설명은 간결하게 유지하고, 자세한 설명은 help dialog에 두어 hover tooltip과 상시 표시되는 짧은 설명이 중복되지 않도록 합니다.

## 재시작 의미

설정 페이지에서 저장하면 일반적으로 `.env`에만 기록하고 런타임에 다시 로드 가능한 설정 새로고침을 트리거합니다. 도움말 문구와 `warning_codes`는 다음 경우를 명시적으로 구분해야 합니다.

- `WEBUI_HOST`, `WEBUI_PORT`: 수신 주소와 포트는 프로세스 시작 시에만 바인딩되므로, 저장 후 현재 프로세스, Docker 컨테이너 또는 서비스 관리자를 재시작해야 적용됩니다.
- `RUN_IMMEDIATELY`: 비 schedule 모드의 시작 시 1회 실행 설정으로, 저장해도 이미 실행 중인 WebUI/API 프로세스가 즉시 분석을 트리거하지 않습니다.
- Web 설정 페이지는 `SCHEDULE_TIME` / `SCHEDULE_TIMES` / `SCHEDULE_RUN_IMMEDIATELY` 등의 내부 키를 직접 노출하지 않습니다. 사용자는 "정기 작업" 카드에서 활성화 상태, 여러 실행 시각 및 즉시 1회 실행을 관리합니다.
- `SCHEDULE_ENABLED`: WebUI/API/Desktop 장기 실행 프로세스(`python main.py --serve --schedule` 포함)는 저장 후 새 값에 따라 runtime scheduler를 시작하거나 중지합니다. `--serve-only` 또는 Desktop 프로세스를 재시작할 때도 활성화된 daily jobs를 복원하지만, 그로 인해 즉시 분석을 실행하지는 않습니다. 순수 CLI schedule 모드(`python main.py --schedule`)는 여전히 시작 시의 인자와 설정에 따라 실행됩니다.
- `SCHEDULE_TIME`, `SCHEDULE_TIMES`: 재시작이 필요한 항목이 아닙니다. `SCHEDULE_TIMES`가 비어 있으면 `SCHEDULE_TIME`을 사용하며, 이미 실행 중인 scheduler는 새 시각에 따라 daily jobs를 다시 구성합니다.
- `SCHEDULE_RUN_IMMEDIATELY`: schedule 모드의 시작 동작으로, 저장해도 현재 프로세스가 즉시 분석을 1회 실행하지 않습니다. 수동 실행은 runtime scheduler의 run-now API를 사용하세요.
- `SCHEDULE_STARTUP_DEDUP`: 순수 CLI schedule 모드(`python main.py --schedule`)에서 시작 시 즉시 실행의 당일 중복 제거 스위치이며, Web 설정 페이지는 이 키를 직접 노출하지 않습니다. 자세한 내용은 `docs/full-guide.md` 설정 표를 참고하세요.
- runtime scheduler의 run-now API는 실행 중인 분석 작업이 없을 때만 요청을 수락합니다. 이미 분석이 실행 중이면 바쁨 상태를 반환하며, Web 설정 페이지는 잠시 후 다시 시도하라고 안내합니다.
