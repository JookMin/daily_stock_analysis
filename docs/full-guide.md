# 📖 전체 설정 및 배포 가이드

이 문서는 A주 스마트 분석 시스템의 전체 설정 방법을 담고 있으며, 고급 기능이나 특수한 배포 방식이 필요한 사용자를 위한 것입니다.

> 💡 빠른 시작은 [README.md](../README.md)를 참고하세요. 이 문서는 고급 설정용입니다.

## 📁 프로젝트 구조

```
daily_stock_analysis/
├── main.py              # 메인 프로그램 진입점
├── src/                 # 핵심 비즈니스 로직
│   ├── analyzer.py      # AI 분석기
│   ├── config.py        # 설정 관리
│   ├── notification.py  # 메시지 푸시
│   └── ...
├── data_provider/       # 다중 데이터 소스 어댑터
├── bot/                 # 봇 상호작용 모듈
├── api/                 # FastAPI 백엔드 서비스
├── apps/dsa-web/        # React 프론트엔드
├── docker/              # Docker 설정
├── docs/                # 프로젝트 문서
└── .github/workflows/   # GitHub Actions
```

## 📑 목차

- [프로젝트 구조](#-프로젝트-구조)
- [GitHub Actions 상세 설정](#github-actions-상세-설정)
- [환경 변수 전체 목록](#환경-변수-전체-목록)
- [Docker 배포](#docker-배포)
- [로컬 실행 상세 설정](#로컬-실행-상세-설정)
- [예약 작업 설정](#예약-작업-설정)
- [알림 채널 상세 설정](#알림-채널-상세-설정)
- [데이터 소스 설정](#데이터-소스-설정)
- [고급 기능](#고급-기능)
- [백테스트 기능](#백테스트-기능)
- [로컬 WebUI 관리 화면](#로컬-webui-관리-화면)

---

## GitHub Actions 상세 설정

### 1. 이 저장소 Fork

오른쪽 상단의 `Fork` 버튼을 클릭합니다

### 2. Secrets 설정

Fork한 저장소로 이동 → `Settings` → `Secrets and variables` → `Actions` → `New repository secret`

<div align="center">
  <img src="assets/secret_config.png" alt="GitHub Secrets 설정 예시 이미지" width="600">
</div>

#### AI 모델 설정 (최소 하나 이상 설정)

| Secret 이름 | 설명 | 필수 |
|------------|------|:----:|
| `MODELFLARE_KEY` | [Modelflare](https://modelflare.dev/sign-up?utm_source=github&utm_campaign=daily_stock_analysis) API Key, 기본 주소와 모델을 자동으로 채워 줌 | 권장 |
| `LLM_X6AI_API_KEY` | [x6.ai](https://console.x6pro.io/register?code=zJ2qSdns) API Key, Claude, GPT 등 100개 이상의 모델에 저비용으로 접근 | 권장 |
| `GEMINI_API_KEY` | [Google AI Studio](https://aistudio.google.com/)에서 무료 Key 발급 | 선택 |
| `ANTHROPIC_API_KEY` | Anthropic Claude API Key | 선택 |
| `OPENAI_API_KEY` | OpenAI 호환 API Key (DeepSeek, 通义千问(Qwen) 등 지원) | 선택 |
| `OPENAI_BASE_URL` | OpenAI 호환 API 주소 (예: `https://api.deepseek.com`) | 선택 |
| `OPENAI_MODEL` | 모델 이름 (예: `gemini-3.6-flash`, `deepseek-flash`, `gpt-6.1-sol`) | 선택 |
| `AIHUBMIX_KEY` | [AIHubMix](https://inferera.com/?aff=CfMq) API Key (Base URL 자동 적용) | 선택 |
| `ANSPIRE_API_KEYS` | [Anspire](https://open.anspire.cn/dsa?share_code=QFBC0FYC) API Key (선택, 모델과 검색에 공용; 사용 가능 여부는 계정 권한에 따름) | 선택 |

> *참고: 위 모델 Key / 채널 중 최소 하나는 설정해야 합니다. Modelflare는 `MODELFLARE_KEY`만 입력하면 되며, 단일 채널 기본 모델은 `openai/gpt-6.1-sol`(`LITELLM_MODEL`로 재정의 가능), 접속 주소는 기본적으로 `https://modelflare.dev/v1`을 사용합니다. 전체 예시는 [LLM 설정 가이드](LLM_CONFIG_GUIDE.md#예시-modelflare)를 참고하세요. 실제 모델은 계정 권한에 따릅니다. 시작 시 설정 검증에서 사용 가능한 AI 모델 Key 또는 모델 채널이 없으면 명확한 오류 메시지를 표시합니다.

#### 알림 채널 설정 (여러 개를 동시에 설정 가능, 모두에 푸시)

> 알림 채널, minimal/advanced key 계층, Actions 매핑, `--check-notify` 진단, Web 원클릭 테스트 및 로컬 / Docker / GitHub Actions / Desktop 시나리오별 설명은 [알림 전용 문서](notifications.md)를 참고하세요.

| Secret 이름 | 설명 | 필수 |
|------------|------|:----:|
| `WECHAT_WEBHOOK_URL` | WeCom(企业微信) Webhook URL | 선택 |
| `FEISHU_WEBHOOK_URL` | Feishu(飞书) Webhook URL | 선택 |
| `FEISHU_WEBHOOK_SECRET` | Feishu Webhook 서명 키 ("서명 검증" 활성화 시 필수) | 선택 |
| `FEISHU_WEBHOOK_KEYWORD` | Feishu Webhook 키워드 ("키워드" 활성화 시 필수) | 선택 |
| `DINGTALK_WEBHOOK_URL` | DingTalk(钉钉) 그룹 봇 Webhook URL | 선택 |
| `DINGTALK_SECRET` | DingTalk 그룹 봇 서명 키 (SEC로 시작) | 선택 |
| `TELEGRAM_BOT_TOKEN` | Telegram Bot Token (@BotFather에서 발급) | 선택 |
| `TELEGRAM_CHAT_ID` | Telegram Chat ID | 선택 |
| `TELEGRAM_MESSAGE_THREAD_ID` | Telegram Topic ID (하위 토픽으로 보낼 때 사용) | 선택 |
| `DISCORD_WEBHOOK_URL` | Discord Webhook URL ([생성 방법](https://support.discord.com/hc/en-us/articles/228383668)) | 선택 |
| `DISCORD_BOT_TOKEN` | Discord Bot Token (Webhook과 둘 중 하나 선택) | 선택 |
| `DISCORD_MAIN_CHANNEL_ID` | Discord Channel ID (Bot 사용 시 필요) | 선택 |
| `DISCORD_INTERACTIONS_PUBLIC_KEY` | Discord Public Key (인바운드 Interaction/Webhook 콜백 서명 검증 시에만 필요) | 선택 |
| `SLACK_BOT_TOKEN` | Slack Bot Token (권장, 이미지 업로드 지원; 함께 설정하면 Webhook보다 우선) | 선택 |
| `SLACK_CHANNEL_ID` | Slack Channel ID (Bot 사용 시 필요) | 선택 |
| `SLACK_WEBHOOK_URL` | Slack Incoming Webhook URL (텍스트 전용, 이미지 미지원) | 선택 |
| `EMAIL_SENDER` | 발신자 이메일 (예: `xxx@qq.com`) | 선택 |
| `EMAIL_PASSWORD` | 이메일 인증 코드 (로그인 비밀번호 아님) | 선택 |
| `EMAIL_RECEIVERS` | 수신자 이메일 (여러 개는 쉼표로 구분, 비워 두면 자신에게 발송) | 선택 |
| `EMAIL_SENDER_NAME` | 발신자 표시 이름 (기본값: daily_stock_analysis股票分析助手) | 선택 |
| `PUSHPLUS_TOKEN` | PushPlus Token ([발급 주소](https://www.pushplus.plus), 중국 국내 푸시 서비스) | 선택 |
| `SERVERCHAN3_SENDKEY` | Server酱³(ServerChan³) Sendkey ([발급 주소](https://sc3.ft07.com/), 휴대폰 앱 푸시 서비스) | 선택 |
| `ASTRBOT_URL` | AstrBot Webhook URL | 선택 |
| `ASTRBOT_TOKEN` | AstrBot Bearer Token (선택) | 선택 |
| `NTFY_URL` | ntfy 전체 topic endpoint, 반드시 topic path를 포함해야 함. 예: `https://ntfy.sh/my-topic` | 선택 |
| `NTFY_TOKEN` | ntfy Bearer Token (선택) | 선택 |
| `GOTIFY_URL` | Gotify server base URL, `/message`는 포함하지 않음; 시스템이 `/message`를 자동으로 붙임 | 선택 |
| `GOTIFY_TOKEN` | Gotify application token, `X-Gotify-Key` Header로 전송 | 선택 |
| `CUSTOM_WEBHOOK_URLS` | 사용자 정의 Webhook (DingTalk 등 지원, 여러 개는 쉼표로 구분) | 선택 |
| `CUSTOM_WEBHOOK_BEARER_TOKEN` | 사용자 정의 Webhook의 Bearer Token (인증이 필요한 Webhook용) | 선택 |
| `CUSTOM_WEBHOOK_BODY_TEMPLATE` | 사용자 정의 Webhook JSON body 템플릿, AstrBot, NapCat, 자체 구축 서비스 등 특수 payload에 대응 | 선택 |
| `WEBHOOK_VERIFY_SSL` | 이 설정을 읽는 webhook-style HTTPS 알림 요청의 인증서 검증 (기본값 true). false로 설정하면 자체 서명 인증서를 지원합니다. 경고: 끄면 심각한 보안 위험(MITM)이 있으므로 신뢰할 수 있는 내부망에서만 사용하세요 | 선택 |

> *참고: 최소 하나의 채널을 설정해야 하며, 여러 개를 설정하면 동시에 푸시됩니다. 시작 시 설정 검증에서 Telegram / 이메일의 쌍으로 된 필드 누락과, 흔히 쓰는 Webhook URL이 `http://` 또는 `https://`로 시작하지 않는 문제를 알려 줍니다.
>
> 현재 기본 `00-daily-analysis.yml`은 고정된 Secret / Variable 이름만 명시적으로 매핑하며, `STOCK_GROUP_1`, `EMAIL_GROUP_1` 같은 임의 번호 변수를 실행 환경으로 자동으로 가져오지 않고, `NEWS_INTEL_AUTO_FETCH_ENABLED` 같은 새로 추가된 선택 스위치도 자동으로 가져오지 않습니다. 따라서 그룹별 이메일 기능과 로컬 뉴스 자동 새로고침 기능은 현재 저장소에 포함된 기본 GitHub Actions workflow에는 적용되지 않으며, 로컬 `.env`, Docker, 또는 직접 `env:` 매핑을 명시적으로 확장한 실행 환경에서 사용할 수 있습니다. Actions에는 `CUSTOM_WEBHOOK_BODY_TEMPLATE`, `WEBHOOK_VERIFY_SSL`, `FEISHU_WEBHOOK_SECRET`, `FEISHU_WEBHOOK_KEYWORD`, `PUSHPLUS_TOPIC`, `NTFY_URL`, `NTFY_TOKEN`, `GOTIFY_URL`, `GOTIFY_TOKEN`, P3 알림 라우팅 키 및 P4 알림 노이즈 감소 키가 명시적으로 매핑되어 있습니다. `MARKDOWN_TO_IMAGE_CHANNELS`와 `MERGE_EMAIL_NOTIFICATION`은 여전히 동작 스위치로서 기본 workflow에서 자동 매핑되지 않습니다.

#### 푸시 동작 설정

| Secret 이름 | 설명 | 필수 |
|------------|------|:----:|
| `SINGLE_STOCK_NOTIFY` | 단일 종목 푸시 모드: `true`로 설정하면 종목 하나의 분석이 끝날 때마다 즉시 푸시 | 선택 |
| `REPORT_TYPE` | 리포트 유형: `simple`(간략), `full`(전체), `brief`(3~5문장 요약), Docker 환경에서는 `full` 권장 | 선택 |
| `REPORT_LANGUAGE` | 리포트와 Agent Chat의 기본 출력 언어: `zh`(기본 중국어) / `en`(영어) / `ko`(한국어). Prompt, 템플릿, 알림 fallback, Web 리포트 페이지 고정 문구, 그리고 `context.report_language`를 명시적으로 전달하지 않은 종목 질의 답변에도 함께 반영됩니다. `ko`는 영어 구조 골격을 재사용하고 출력 언어 지시로 모델이 한국어로 출력하도록 제약하며, 알림은 리포트 언어에 맞춰 현지화된 라벨로 렌더링됩니다. 저장소에 포함된 `00-daily-analysis.yml`이 이 변수를 이미 명시적으로 매핑하므로 Actions Secrets/Variables에 설정하기만 하면 바로 적용됩니다 | 선택 |
| `REPORT_SUMMARY_ONLY` | 분석 결과 요약만: `true`로 설정하면 종합 요약만 푸시하고 개별 종목 상세는 포함하지 않음; 종목이 많을 때 빠르게 훑어보기에 적합 (기본값 false, Issue #262) | 선택 |
| `REPORT_SHOW_LLM_MODEL` | 알림 리포트 하단에 이번 분석에 사용한 LLM 모델 이름을 표시할지 여부, 기본값 `true`; `false`로 설정하면 런타임 모델 정보를 숨길 수 있습니다. 이 변수는 표시만 조정하며 provider/model/Base URL, LiteLLM 라우팅 또는 런타임 모델 저장/마이그레이션/정리 의미에는 영향을 주지 않습니다. | 선택 |
| `REPORT_TEMPLATES_DIR` | Jinja2 템플릿 디렉터리 (프로젝트 루트 기준 상대 경로, 기본값 `templates`) | 선택 |
| `REPORT_RENDERER_ENABLED` | Jinja2 템플릿 렌더링 활성화 (기본값 `false`, 회귀 없음 보장) | 선택 |
| `REPORT_INTEGRITY_ENABLED` | 리포트 무결성 검증 활성화, 필수 필드가 누락되면 재시도하거나 플레이스홀더로 보완 (기본값 `true`) | 선택 |
| `REPORT_INTEGRITY_RETRY` | 무결성 검증 재시도 횟수 (기본값 `1`, `0`은 플레이스홀더만 넣고 재시도하지 않음) | 선택 |
| `REPORT_HISTORY_COMPARE_N` | 과거 신호 비교 건수, `0`은 끔(기본값), `>0`이면 활성화 | 선택 |
| `ANALYSIS_DELAY` | 개별 종목 분석과 시장 지수 분석 사이의 지연(초), API 호출 제한 회피용, 예: `10` | 선택 |
| `SAVE_CONTEXT_SNAPSHOT` | 분석 이력 `context_snapshot` 저장 여부, 기본값 `true`; `false`로 설정하거나 `--no-context-snapshot`을 사용하면 전체 컨텍스트 스냅샷을 영구 저장하지 않음 | 선택 |
| `MERGE_EMAIL_NOTIFICATION` | 개별 종목과 시장 장 마감 리뷰를 합쳐서 푸시 (기본값 false), 이메일 수를 줄이고 스팸 위험을 낮춤; `SINGLE_STOCK_NOTIFY`와 상호 배타적 (단일 종목 모드에서는 합치기가 적용되지 않음) | 선택 |
| `MARKDOWN_TO_IMAGE_CHANNELS` | Markdown을 이미지로 변환해 보낼 채널 (쉼표로 구분): telegram,wechat,custom,email,slack; 단일 종목 푸시에서도 쓰려면 함께 설정하고 이미지 변환 도구를 설치해야 함 | 선택 |
| `NOTIFICATION_REPORT_CHANNELS` | report 라우팅 채널 (단일 종목 푸시, 통합 일일 리포트, 시장 장 마감 리뷰, 합쳐진 푸시 등); 비워 두면 설정된 모든 채널 | 선택 |
| `NOTIFICATION_ALERT_CHANNELS` | alert 라우팅 채널 (EventMonitor 경보); 비워 두면 설정된 모든 채널 | 선택 |
| `NOTIFICATION_SYSTEM_ERROR_CHANNELS` | system_error 예약 라우팅 채널; 현재 자동 시스템 오류 생성자는 추가되지 않으며, 비워 두면 설정된 모든 채널 | 선택 |
| `NOTIFICATION_DEDUP_TTL_SECONDS` | 알림 중복 제거 TTL(초), `0`은 끔; 동일한 안정 중복 제거 key는 TTL 내에 한 번만 발송 | 선택 |
| `NOTIFICATION_COOLDOWN_SECONDS` | 알림 쿨다운(초), `0`은 끔; 동일한 쿨다운 key는 윈도우 내에서 빈도 제한 | 선택 |
| `NOTIFICATION_QUIET_HOURS` | 알림 무음 시간대, 형식 `HH:MM-HH:MM`, 자정을 넘는 구간 지원; 비워 두면 끔 | 선택 |
| `NOTIFICATION_TIMEZONE` | 무음 시간대에 사용할 IANA 시간대, 예: `Asia/Shanghai`; 비워 두면 `TZ` 또는 시스템 로컬 시간대를 따름 | 선택 |
| `NOTIFICATION_MIN_SEVERITY` | 최소 알림 수준: `info`, `warning`, `error`, `critical`; 비워 두면 현재 동작 유지 | 선택 |
| `NOTIFICATION_DAILY_DIGEST_ENABLED` | 일일 요약 예약 스위치; 현재는 요약을 발송하거나 요약 내용을 영구 저장하지 않음 | 선택 |
| `MARKDOWN_TO_IMAGE_MAX_CHARS` | 이 길이를 넘으면 이미지로 변환하지 않아 지나치게 큰 이미지를 방지 (기본값 15000) | 선택 |
| `MD2IMG_ENGINE` | 이미지 변환 엔진: `wkhtmltoimage`(기본값), `markdown-to-file` 또는 `playwright`(Web 의존성과 Chromium 설치 필요) | 선택 |
| `SHARE_IMAGE_XIAOHONGSHU_URL` | 공유 이미지의 Xiaohongshu(小红书) 홈페이지 URL; 비워 두면 링크를 표시하지 않을 수 있음 | 선택 |
| `SHARE_IMAGE_XIAOHONGSHU_HANDLE` | 공유 이미지의 Xiaohongshu 닉네임; Xiaohongshu 설정을 모두 비워 두면 내장 닉네임 `@霸天土小豆` 표시 | 선택 |
| `SHARE_IMAGE_XIAOHONGSHU_QR_PATH` | 공유 이미지의 Xiaohongshu QR 코드 파일 경로; 절대 경로 또는 프로젝트 루트 기준 상대 경로 지원, Xiaohongshu 설정을 모두 비워 두면 저장소 내장 QR 코드 사용 | 선택 |
| `PREFETCH_REALTIME_QUOTES` | `false`로 설정하면 실시간 시세 사전 조회를 비활성화하여 efinance/akshare_em의 전체 시장 조회를 피함 (기본값 true) | 선택 |

> 호환성 안내: `REPORT_SHOW_LLM_MODEL`은 기본값 `true`의 원래 표시 의미를 유지하며, 끄면 하단 모델 문구 출력에만 영향을 줍니다. 이 설정은 provider/model/Base URL, LiteLLM 라우팅, 모델 저장, 마이그레이션 또는 정리 의미를 바꾸지 않습니다. 되돌리려면 이 변수를 복원하거나 삭제하고 `true`로 설정하면 됩니다.

> 참고: `REPORT_LANGUAGE`는 리포트 텍스트, Web 리포트 페이지 고정 문구 및 언어를 명시하지 않은 Agent Chat 답변에 영향을 줍니다. WebUI 페이지 언어(내비게이션, 로그인 페이지, 사이드바, 설정 페이지, 공통 컨트롤)는 별도 상태를 사용하며 이와 연동되지 않습니다.

> 시세 스냅샷의 데이터 소스 이름은 현재 중국어/영어 매핑만 제공합니다. 한국어 리포트는 영어 데이터 소스 이름을 사용하며, 알 수 없는 데이터 소스는 원래 이름을 유지합니다.
> WebUI 언어 상태는 브라우저 `localStorage`의 `dsa.uiLanguage`에 저장되며, 결정 순서는 다음과 같습니다.
> 1) 명시적 선택 (`localStorage.dsa.uiLanguage`, `zh`/`en`만 지원)
> 2) 브라우저 언어 감지 (`navigator.languages` / `navigator.language`, `zh-*` 또는 `en-*`)
> 3) 기본값 `zh`로 폴백.

#### 기타 설정

| Secret 이름 | 설명 | 필수 |
|------------|------|:----:|
| `STOCK_LIST` | 관심 종목 코드, 예: `600519,300750,002594,7203.T,005930.KS`; 영문 쉼표 사용을 권장하며, 중국어 쉼표, 모점(、), 세미콜론, 공백과 줄바꿈도 인식되어 영문 쉼표로 정규화됨 | ✅ |
| `SERPAPI_API_KEYS` | [SerpAPI](https://serpapi.com/github-daily-stock-analysis) 검색 엔진 결과 보강, 실시간 금융 뉴스에 적합 | 권장 |
| `ANSPIRE_API_KEYS` | [Anspire](https://open.anspire.cn/dsa?share_code=QFBC0FYC) API Key (선택, 모델과 검색에 공용; 사용 가능 여부는 계정 권한에 따름) | 선택 |
| `TAVILY_API_KEYS` | [Tavily](https://tavily.com/) 검색 API (뉴스 검색) | 선택 |
| `BOCHA_API_KEYS` | [Bocha(博查) 검색](https://open.bocha.cn/) Web Search API (중국어 검색 최적화, AI 요약 지원, 여러 key는 쉼표로 구분) | 선택 |
| `BRAVE_API_KEYS` | [Brave Search](https://brave.com/search/api/) API (프라이버시 우선, 미국 주식 최적화, 여러 key는 쉼표로 구분) | 선택 |
| `MINIMAX_API_KEYS` | [MiniMax](https://platform.minimax.io/) Coding Plan Web Search (구조화된 검색 결과) | 선택 |
| `SEARXNG_BASE_URLS` | SearXNG 자체 구축 인스턴스 (할당량 없는 최후 수단, settings.yml에서 format: json 활성화 필요); 비워 두면 공개 인스턴스 탐색을 명시적으로 활성화한 경우에만 `searx.space` 사용 | 선택 |
| `SEARXNG_PUBLIC_INSTANCES_ENABLED` | `SEARXNG_BASE_URLS`가 비어 있을 때 `searx.space`에서 공개 인스턴스를 자동으로 가져올지 여부 (기본값 `false`). 공개 인스턴스는 대부분 속도 제한이 있거나 JSON 출력을 켜지 않았기 때문에, 켜면 분석마다 30~60초가 더 걸리고 뉴스 정보가 비어 있을 수 있음 | 선택 |
| `SEARXNG_TIMEOUT_SECONDS` | 자체 구축 SearXNG의 1회 검색 타임아웃 (초, 기본값 `10`, 최소 `1`); 인스턴스가 느린 경우(예: 집계 엔진이 많은 NAS 배포) 늘릴 수 있으며 공개 인스턴스 타임아웃에는 영향 없음. GitHub Actions에서는 이 변수를 명시적으로 매핑해야 함 | 선택 |
| `TUSHARE_TOKEN` | [Tushare Pro](https://tushare.pro/weborder/#/login?reg=834638 ) Token | 선택 |
| `TUSHARE_HTTP_URL` | Tushare Pro HTTP 접속 주소; 비워 두면(또는 미설정/공백) 공식 엔드포인트 `http://api.tushare.pro`를 사용하며, 사내 프록시, 해외 네트워크 또는 자체 미러를 거쳐야 할 때만 `http://` 또는 `https://`로 시작하는 전체 주소를 입력 | 선택 |
| `TICKPLUS_API_KEY` | [TickPlus (최우선 권장)](http://www.tickplus.org/register?reg=5433cf922395) A주 / ETF 일봉, 실시간 지표 및 종목명 조회, 실패 시 자동 폴백, 자세한 내용은 [연동 안내](tickplus.md) 참고 | 권장 |
| `TICKPLUS_PRIORITY` | TickPlus 일반 일봉 우선순위 (같은 값이면 내장 소스보다 우선); 이미 등록된 지수 라우팅에는 영향 없음; 기본값 `0` | 선택 |
| `TICKFLOW_API_KEY` | [TickFlow](https://tickflow.org) API Key; 선택 사항이며 A주 일봉, 실시간 시세, 종목 목록/종목명 및 시장 장 마감 리뷰 강화에 사용; 실패하거나 권한이 부족하면 자동 폴백. | 선택 |
| `MX_APIKEY` / `MX_PRIORITY` | Miaoxiang(妙想, Eastmoney MX_API) 보조 데이터 소스: Eastmoney 공개 API가 실패하거나 호출 제한에 걸릴 때 매물대(칩 분포)와 개별 종목 자금 흐름을 대신 가져옴. **엄격한 opt-in 방식의 서드파티 기능**: 사용자가 직접 Key를 준비해야 하며(Miaoxiang Skills 페이지), 한시 무료/회원 할당량 정책은 바뀔 수 있고 장기 무료를 보장하지 않음; 설정하지 않으면 활성화되지 않고 동작도 변하지 않음. `MX_PRIORITY` 기본값 `6`. GitHub Actions에서는 Secrets에 `MX_APIKEY`를 설정해야 함 | 선택 |
| `LONGBRIDGE_OAUTH_CLIENT_ID` | [Longbridge OpenAPI](https://open.longbridge.com/) OAuth client_id; 비워 두고 Legacy Access Token도 없으면 호환용으로 `LONGBRIDGE_APP_KEY`를 사용 | 선택 |
| `LONGBRIDGE_OAUTH_TOKEN_CACHE_B64` | OAuth token 캐시 파일의 base64 내용, GitHub Actions / Docker 등 headless 환경에서 SDK token 캐시를 복원하는 데 사용 | 선택 |
| `LONGBRIDGE_APP_KEY` | Longbridge Legacy App Key; `LONGBRIDGE_ACCESS_TOKEN`이 없으면 OAuth client_id의 호환 별칭으로도 사용 가능 | 선택 |
| `LONGBRIDGE_APP_SECRET` | Longbridge App Secret | 선택 |
| `LONGBRIDGE_ACCESS_TOKEN` | Longbridge Legacy Access Token (OAuth access token이 아님) | 선택 |
| `LONGBRIDGE_STATIC_INFO_TTL_SECONDS` | Longbridge `static_info` 프로세스 내 캐시 시간(초) (기본값 86400, 0=캐시 안 함) | 선택 |
| `LONGBRIDGE_CONNECTION_COOLDOWN_SECONDS` | Longbridge 연결 종료류 예외 후 쿨다운 시간(초) (기본값 15; 쿨다운 기간에는 Longbridge를 일시적으로 건너뛰어 잦은 재연결을 방지) | 선택 |
| `LONGBRIDGE_HTTP_URL` | HTTP API 주소 (기본값 `https://openapi.longbridge.com`) | 선택 |
| `LONGBRIDGE_QUOTE_WS_URL` | 시세 WebSocket 주소 (기본값 `wss://openapi-quote.longbridge.com/v2`) | 선택 |
| `LONGBRIDGE_TRADE_WS_URL` | 거래 WebSocket 주소 (기본값 `wss://openapi-trade.longbridge.com/v2`) | 선택 |
| `LONGBRIDGE_REGION` | 접속 지점 재정의; SDK가 네트워크에 따라 자동 선택하며 기본값은 `hk`, 판단이 틀리면 설정 가능 (예: `cn`, `hk`) | 선택 |
| `LONGBRIDGE_ENABLE_OVERNIGHT` | 야간장 시세 활성화 여부 `true` / `false`, 기본값 `false` | 선택 |
| `LONGBRIDGE_PUSH_CANDLESTICK_MODE` | 캔들 푸시 모드: `realtime` 또는 `confirmed` (기본값 `realtime`) | 선택 |
| `LONGBRIDGE_PRINT_QUOTE_PACKAGES` | 연결 시 시세 패키지 출력 여부 (미설정 시 기본값 `false`; `1`/`true`/`yes`로 설정하면 켬) | 선택 |
| `ENABLE_CHIP_DISTRIBUTION` | 매물대(칩 분포) 활성화 (Actions 기본값 false; 매물대 데이터가 필요하면 Variables에서 true로 설정, API가 불안정할 수 있음) | 선택 |

Miaoxiang(妙想) 매물대/자금 흐름은 같은 프로세스 안에서 네트워크 요청 진입 잠금을 공유합니다. 조회 메서드에 진입할 때 아직 끝나지 않은 요청이 있으면 새 조회는 바로 건너뛰며, 이 잠금에서 대기하지 않습니다. 자금 흐름 보조 조회의 타임아웃 격리는 실제 백그라운드 요청이 종료될 때까지 유지되고, 다른 데이터 소스로의 폴백은 계속 가능합니다. 이미 보낸 요청은 취소하지 않으며, 매니저의 기존 매물대 호출 직렬화도 바꾸지 않습니다. 이 보조 소스는 기능 검사를 통해 모든 일봉 요청에서 제외되며, 테이블 선택과 파싱 시 딕셔너리/리스트 형태의 `nameMap`을 모두 지원합니다.

Miaoxiang 자금 흐름은 명확한 주력 순유입 금액 지표만 사용합니다. 종가, 비중 및 누락된 금액은 자금 흐름 폴백 값으로 쓰지 않습니다. 최근 거래일 금액이 누락되면 알 수 없음으로 유지하고, 5/10일 윈도우에 누락된 금액이 포함되면 합계를 출력하지 않으며, 더 이전 날짜로 채우지 않습니다.

> **GitHub Actions:** 저장소에 포함된 `00-daily-analysis.yml`은 `TUSHARE_TOKEN`, `TICKFLOW_API_KEY` / `TICKFLOW_*` 및 위 표의 `LONGBRIDGE_*`를 작업 환경에 이미 매핑해 두었습니다. TickFlow API Key는 **Secrets**에 두는 것을 권장하며, 우선순위, 수정주가 및 일괄 처리 스위치는 **Variables** 또는 **Secrets**에 둘 수 있습니다. Longbridge OAuth 방식에는 client_id 하나가 필요하며(우선 `LONGBRIDGE_OAUTH_CLIENT_ID`; 비워 두고 Legacy Access Token도 없으면 호환용으로 `LONGBRIDGE_APP_KEY` 사용), 로컬의 `~/.longbridge/openapi/tokens/<client_id>` 파일을 base64로 인코딩해 Secret `LONGBRIDGE_OAUTH_TOKEN_CACHE_B64`로 저장합니다. Legacy 방식은 여전히 `LONGBRIDGE_APP_KEY`, `LONGBRIDGE_APP_SECRET`, `LONGBRIDGE_ACCESS_TOKEN`으로 설정할 수 있습니다. 선택적 접속 지점 변수(예: `LONGBRIDGE_REGION`)는 **Variables** 또는 **Secrets**에 둘 수 있습니다.

> **일일 workflow에서의 TUSHARE_HTTP_URL 매핑:** `00-daily-analysis.yml`은 `TUSHARE_HTTP_URL`을 이미 명시적으로 매핑했습니다(`vars.TUSHARE_HTTP_URL || secrets.TUSHARE_HTTP_URL` 우선순위를 사용하며, 저장소의 기존 `TICKFLOW_PRIORITY` 등 비민감 설정의 값 결정 방식과 같습니다). 이 주소는 자격 증명이 아닌 "접속 주소" 설정이므로, 팀 review와 버전 감사가 쉽도록 **Variables**에 두는 것을 권장합니다. 주의: 실제 우선순위는 `vars`가 비어 있지 않으면 무조건 이기며, **Secrets의 같은 이름 변수는 비어 있지 않은 Variables를 덮어쓸 수 없습니다**. 둘 중 vars가 비어 있을 때만 secrets가 사용되므로, 이 실제 의미에 맞춰 보안 모델링을 하세요. GitHub는 Variables와 Secrets를 서로 독립된 두 가지 쓰기 권한 모델로 설계했습니다. repository Variables에 쓰기 권한이 있는 사람이나 자동화는 Secrets를 읽거나 수정하지 않고도 비어 있지 않은 Variable 하나를 설정해 런타임 엔드포인트를 바꿀 수 있습니다(`TUSHARE_TOKEN`과 전체 요청 본문을 공격자가 제어하는 주소로 보내는 것 포함). Secrets는 값의 기밀성만 보호할 뿐 "엔드포인트 무결성"이나 "우선순위 재정의"를 자동으로 보장하지 않습니다. 엔드포인트에 더 강한 접근 통제가 꼭 필요하다면 GitHub Environment protection rules, CODEOWNERS, branch protection 또는 별도의 배포 승인 절차를 사용하고, **"Secrets에만 두고 Variables는 비워 두는 것"을 변조 방지 장치로 여기지 마세요**. 미설정이거나 비워 두면 fetcher는 여전히 공식 `http://api.tushare.pro` 엔드포인트를 사용하며, 이 변수가 없다고 오류가 나지는 않습니다.

> **Longbridge 런타임 동작:** 자격 증명을 설정하지 않으면 Longbridge라는 선택적 fetcher를 인스턴스화하지 않습니다. 런타임에 `client is closed`, `context closed`, `connection closed` 같은 연결 종료류 예외를 만나면 쿨다운 기간(기본 15초, `LONGBRIDGE_CONNECTION_COOLDOWN_SECONDS`로 조정 가능)에 들어가며, 쿨다운 기간 동안 미국 주식/홍콩 주식의 실시간 및 일봉 요청은 Longbridge를 자동으로 건너뛰고 YFinance / AkShare 등의 대체 경로로 돌아갑니다.

> 추가 설명
- TUSHARE_TOKEN: 이 파라미터를 설정했더라도 홍콩 주식 일봉 API 권한이 없으면, 홍콩 주식 데이터가 조회되지 않거나 잘못 조회될 수 있으며, 이는 이전 버전에서 홍콩 주식 미지원으로 안내되던 것과 같은 결과입니다

#### ✅ 최소 설정 예시

빠르게 시작하려면 최소한 다음 항목을 설정해야 합니다.

1. **AI 모델**: [Modelflare Channels 예시](LLM_CONFIG_GUIDE.md#예시-modelflare)에 따라 설정하거나, `GEMINI_API_KEY`, `OPENAI_API_KEY`, `AIHUBMIX_KEY` 등을 사용
2. **알림 채널**: 최소 하나 설정, 예: `WECHAT_WEBHOOK_URL` 또는 `EMAIL_SENDER` + `EMAIL_PASSWORD`
3. **종목 목록**: `STOCK_LIST` (필수)
4. **검색 API**: `SERPAPI_API_KEYS`, `TAVILY_API_KEYS` 또는 `ANSPIRE_API_KEYS`

> 💡 위 4가지만 설정하면 바로 사용할 수 있습니다!

### 3. Actions 활성화

1. Fork한 저장소로 이동
2. 상단의 `Actions` 탭 클릭
3. 안내 문구가 보이면 `I understand my workflows, go ahead and enable them` 클릭

### 4. 수동 테스트

1. `Actions` 탭으로 이동
2. 왼쪽에서 `每日股票分析`(일일 주식 분석) workflow 선택
3. 오른쪽의 `Run workflow` 버튼 클릭
4. 실행 모드 선택
5. 초록색 `Run workflow`를 클릭해 확인

### 5. 완료!

기본적으로 매 영업일 **18:00(베이징 시간)**에 자동 실행됩니다.

---

## 환경 변수 전체 목록

### AI 모델 설정

> 전체 설명은 [LLM 설정 가이드](LLM_CONFIG_GUIDE.md)(3계층 설정, 채널 모드, Vision, Agent, 문제 해결)를 참고하세요. 자주 쓰는 서비스 제공자 프리셋, Actions 변수 대조표 및 오류 해결은 [LLM 서비스 제공자 설정 가이드](llm-providers.md)를 참고하세요.
> 호환성 안내(Issue #1306/#1391, #1381도 함께 확인): 이 절의 관련 변경은 기존 이력 기록 경로를 재사용해 시장 장 마감 리뷰 결과를 표시할 뿐이며, 새로운 API/API 파라미터, Web 단계별 결과 독립 표시, 일일 리포트 4단계 구조화 영구 저장 또는 일일 리포트 상태 테이블을 추가하지 않고, `provider` / `model` / `base_url` 런타임 라우팅과 기본 모델 동작을 수정하지 않습니다. #1381 역시 백엔드 runtime 재사용일 뿐이며 설정 마이그레이션/정리/역기록 분기를 추가하지 않습니다. Issue #1381의 API/Web/일일 리포트 구조화 인수 기준이 함께 반영되지 않았다면 이 PR은 완전한 납품으로 마무리되어서는 안 되며 후속 PR에서 계속 진행해야 합니다. 되돌리는 경로는 릴리스 롤백입니다(현재 커밋을 바로 revert하거나 기존 설정 롤백 경로를 따름). 호환성 검증은 주로 기존 제약 검사(`requirements.txt`: `litellm` 버전 제약)와 기존 설정 회귀 테스트를 그대로 사용합니다: `tests/test_system_config_service.py`, `tests/test_system_config_api.py`, `tests/test_llm_channel_config.py`, `tests/test_market_review_runtime.py`; 공식 참고 자료: [LiteLLM OpenAI-compatible](https://docs.litellm.ai/docs/providers/openai_compatible), [OpenAI Chat Completion API](https://platform.openai.com/docs/api-reference/chat).
> #1391 Phase 2의 구조화 감지 위험은 `src/agent/factory.py`의 `agent_max_steps` / `agent_orchestrator_timeout_s` int 안전 폴백에서 비롯되며, 이는 설정 읽기 측의 타입 호환성 강화로서 `litellm_model`, `agent_litellm_model`, `openai_base_url` 또는 `LLM_*` 라우팅 상태를 덮어쓰지 않습니다. 회귀는 `tests/test_agent_pipeline.py::TestAgentConfig::test_build_agent_executor_does_not_mutate_llm_route_config`와 `tests/test_agent_pipeline.py::TestAgentConfig::test_build_agent_executor_multi_arch_does_not_mutate_llm_route_config`로 재확인할 수 있습니다. 설정 값이 유효하지 않으면(예: 숫자가 아님) `src.agent.factory`가 warning을 기록하고 기본값으로 폴백하므로, 문제 해결이 쉽고 설정이 적용되었다고 오판하는 일을 막을 수 있습니다.
> #1815 Phase 3의 호환성 경계 안내: 이번에는 JP/KR과 Market Light의 서비스 경계만 정리하며, 새로운 LLM provider/model/base_url 마이그레이션 로직을 추가하지 않고 `.env` 주 라우팅 모델의 영구 저장 의미를 바꾸지 않습니다. `MarketSymbol`, 경보 열거형 및 스냅샷 `data_quality/limitations` 조정은 기존 `.env` 원자적 upsert 의미에 따라 저장된 설정에 기록되며, 명시적으로 제출되지 않은 키는 비워지지 않습니다.
> 이 절은 모델/채널 설정 목록만 동기화하며, 새로운 외부 provider / Base URL 호환 규약을 추가로 도입하지 않습니다. 호환 의미는 현재 저장소의 `requirements.txt` 의존성 제약과 관련 테스트를 기준으로 하며, 과거 롤백 경로는 위 두 문서의 "롤백/복구" 설명을 참고하세요.

| 변수명 | 설명 | 기본값 | 필수 |
|--------|------|--------|:----:|
| `GENERATION_BACKEND` | 일반 분석 생성 백엔드; `litellm` 또는 명시적 opt-in 방식의 `codex_cli` / `claude_code_cli` / `opencode_cli`(experimental/limited) 지원 | `litellm` | 아니요 |
| `OPENCODE_CLI_MODEL` | `GENERATION_BACKEND=opencode_cli`일 때 OpenCode `--model`에 선택적으로 전달할 모델 재정의; 비워 두면 로컬 OpenCode 기본 모델을 사용하며, 인증과 모델 사용 가능 여부는 로컬 OpenCode 설정이 담당 | 비어 있음 | 아니요 |
| `GENERATION_FALLBACK_BACKEND` | backend 수준 fallback; 미설정 시 기본값 `litellm`, 빈 값이면 비활성화, self fallback은 no-op으로 해석 | `litellm` | 아니요 |
| `GENERATION_BACKEND_TIMEOUT_SECONDS` | generation backend 1회 호출 타임아웃(초), 주로 로컬 CLI backend용; 범위 `1-3600` | `300` | 아니요 |
| `GENERATION_BACKEND_MAX_OUTPUT_BYTES` | 로컬 CLI backend 1회 호출 시 진단용 stdout/stderr와 최종 응답 캡처의 총 상한; `--output-last-message`가 stdout에 중복 출력한 최종 응답은 중복 계산하지 않음; 범위 `1-33554432` | `1048576` | 아니요 |
| `GENERATION_BACKEND_MAX_CONCURRENCY` | generation backend 전역 동시 실행 상한; 범위 `1-16`, LiteLLM Router / `MAX_WORKERS` 동작은 바꾸지 않음 | `1` | 아니요 |
| `LOCAL_CLI_BACKEND_MAX_CONCURRENCY` | 로컬 CLI backend 동시 실행 상한; 범위 `1-4`, 실제 동시 실행 수는 이 값과 `GENERATION_BACKEND_MAX_CONCURRENCY` 중 작은 값 | `1` | 아니요 |
| `AGENT_BACKEND` | 종목 질의 Chat 실행 방식: `auto`(권장, 기본 LiteLLM 유지) 또는 `litellm` | `auto` | 아니요 |
| `AGENT_GENERATION_BACKEND` | Agent Chat 생성 백엔드; Web 설정 페이지에서는 `auto|litellm`만 노출되며, local CLI backend를 직접 입력하면 unsupported tool-calling 진단을 반환 | `auto` | 아니요 |
| `AGENT_SKILL_CONCURRENCY` | `specialist` 모드 전략 전문가 worker 동시 실행 상한, 범위 `1-4`; 전략은 최대 4개까지 선택하며 기본 3개가 동시 실행되고, 4번째는 다음 배치로 넘어가 전체 타임아웃 예산을 공유 | `3` | 아니요 |
| `AGENT_DATA_TOOL_TIMEOUT_S` | Agent `data` 계열 도구의 기본 타임아웃(초); `market` 계열 도구(`get_market_indices` / `get_sector_rankings` 등 네트워크 데이터 호출)의 계열 기본값으로도 사용; `0`은 끔이며 전역 예산으로 폴백; 실제 타임아웃은 first-wins로 결정: 명시적 per-run `tool_call_timeout_seconds` > 개별 도구의 명시적 `timeout_seconds` > 계열 기본값 > 무제한, 남은 wall-clock 예산은 넘을 수 없는 외부 cap으로만 작용하며 `inf`/`nan`/음수는 「무제한」으로 강등; 타임아웃은 best-effort 소프트 인터럽트: Python 스레드는 강제로 멈출 수 없어 handler가 타임아웃 후에도 계속 실행될 수 있으며, 타임아웃 결과는 `retriable: false`로 표시되고 `non_retriable_tool_results`에 기록되어 재시도를 막고, 아직 백그라운드에 있는 handler에 협조적 취소 신호를 걸어(`is_tool_cancellation_requested()`와 기존 `check_tool_execution()` 체크포인트가 모두 응답하며, handler가 전혀 폴링하지 않으면 동작은 변하지 않음) 부작용을 최소화 | `0` | 아니요 |
| `AGENT_SEARCH_TOOL_TIMEOUT_S` | Agent `search` 계열 도구의 기본 타임아웃(초); `0`은 끔이며 전역 예산으로 폴백 | `0` | 아니요 |
| `AGENT_ANALYSIS_TOOL_TIMEOUT_S` | Agent `analysis` 계열 도구의 기본 타임아웃(초); `0`은 끔이며 전역 예산으로 폴백 | `0` | 아니요 |
| `AGENT_ACTION_TOOL_TIMEOUT_S` | Agent `action` 계열 도구의 기본 타임아웃(초); `0`은 끔이며 전역 예산으로 폴백 | `0` | 아니요 |
| `LITELLM_MODEL` | 주 모델, 형식 `provider/model`(예: `gemini/gemini-3.6-flash`), 우선 사용 권장 | - | 아니요 |
| `AGENT_LITELLM_MODEL` | 「기본 모델」 종목 질의의 주 모델(선택); 비워 두면 주 모델을 상속하고, provider 접두사가 없으면 `openai/<model>`로 해석; Codex는 이 항목을 사용하지 않음 | - | 아니요 |
| `AGENT_CONTEXT_COMPRESSION_ENABLED` | 「기본 모델」 종목 질의의 가시 이력 LLM 압축 스위치; Codex는 최근 20개의 가시 대화를 사용하며 이 설정을 유지 | `false` | 아니요 |
| `AGENT_CONTEXT_COMPRESSION_PROFILE` | 종목 질의 컨텍스트 압축 전략: `cost` / `balanced` / `long_context_raw_first` | `balanced` | 아니요 |
| `AGENT_CONTEXT_COMPRESSION_TRIGGER_TOKENS` | 이력 token 추정치가 이 값을 넘으면 압축 실행; 비워 두면 profile preset을 따름 | - | 아니요 |
| `AGENT_CONTEXT_PROTECTED_TURNS` | 압축 시 최근 N개의 사용자 턴과 그 이후 응답은 원문 유지; 비워 두면 profile preset을 따름 | - | 아니요 |
| `LITELLM_FALLBACK_MODELS` | 대체 모델, 쉼표로 구분 | - | 아니요 |
| `LLM_CHANNELS` | 채널 이름 목록(쉼표로 구분), `LLM_{NAME}_*`와 함께 사용, 자세한 내용은 [LLM 설정 가이드](LLM_CONFIG_GUIDE.md) 참고 | - | 아니요 |
| `MODELFLARE_KEY` | Modelflare 단일 Key 접속, 기본 채널을 자동 활성화; Actions에서는 Secrets에서만 읽음 | - | 선택 시 |
| `LLM_MODELFLARE_API_KEY` | 고급 채널 Key, MODELFLARE_KEY보다 우선; 여러 Key는 `LLM_MODELFLARE_API_KEYS` 사용 가능 | - | 아니요 |
| `LLM_MODELFLARE_PROTOCOL` | Modelflare 채널 프로토콜, 기본 주소는 `openai`로 자동 인식 | `openai` | 아니요 |
| `LLM_MODELFLARE_API_SURFACE` | Modelflare 채널 API Surface, 빠른 시작 예시는 `chat_completions` 사용 | `chat_completions` | 아니요 |
| `LLM_MODELFLARE_BASE_URL` | Modelflare 접속 주소, 명시적 설정이 기본값보다 우선 | `https://modelflare.dev/v1` | 아니요 |
| `LLM_MODELFLARE_MODELS` | 고급 명시적 채널 모델 목록; 단일 Modelflare 채널은 LITELLM_MODEL 재사용 가능 | 단일 채널은 자동 추론 | 아니요 |
| `LLM_HERMES_API_KEY` | Hermes reserved 로컬 HTTP generation의 단일 API Key; `.env`, 런타임 설정 또는 Secrets에서만 가져와야 함 | - | Hermes 사용 시 필수 |
| `LLM_HERMES_BASE_URL` | Hermes 로컬 loopback `/v1` 주소; 기본값 `http://127.0.0.1:8642/v1`, 원격 주소는 지원하지 않음 | `http://127.0.0.1:8642/v1` | 아니요 |
| `LLM_HERMES_MODELS` | Hermes 원본 모델 목록; Phase 3 기본값은 `hermes-agent`, 런타임 route는 `openai/hermes-agent`, Vision / stream / tools / Agent tools 미지원 | `hermes-agent` | 아니요 |
| `LITELLM_CONFIG` | 고급 모델 라우팅 YAML 설정 파일 경로(고급) | - | 아니요 |
| `LLM_PROMPT_CACHE_TELEMETRY_ENABLED` | Provider prompt cache usage / diagnostics 텔레메트리; provider implicit cache는 제어하지 않음 | `true` | 아니요 |
| `LLM_PROMPT_CACHE_HINTS_ENABLED` | 주 분석 경로에서 검증된 provider-specific prompt cache hints를 능동적으로 보낼지 여부; Agent 경로는 현재 diagnostics만 기록하고 hints는 보내지 않음; 기본값 꺼짐 | `false` | 아니요 |
| `LLM_PROMPT_CACHE_DIAGNOSTICS_LEVEL` | Prompt cache 진단 수준: `off` / `basic` / `debug`; basic/debug는 debug 로그와 테스트 관찰 객체에서만 마스킹된 진단을 제공하며, 공개 Usage API나 일반 설정 페이지에는 출력하지 않음 | `off` | 아니요 |
| `LLM_USAGE_HMAC_SECRET` | LLM 사용량 텔레메트리 message HMAC 키; 비워 두면 데이터 디렉터리의 로컬 키 파일을 자동 사용 | - | 아니요 |
| `LLM_USAGE_HMAC_KEY_VERSION` | LLM 사용량 텔레메트리 HMAC 키 버전 라벨, 키를 교체할 때 함께 갱신 | `local-v1` | 아니요 |
| `GEMINI_API_KEY` | Google Gemini API Key | - | 선택 |
| `GEMINI_MODEL` | 주 모델 이름(legacy, `LITELLM_MODEL`이 우선) | `gemini-3.6-flash` | 아니요 |
| `GEMINI_MODEL_FALLBACK` | 대체 모델(legacy) | `gemini-3.5-flash-lite` | 아니요 |
| `OPENAI_API_KEY` | OpenAI 호환 API Key | - | 선택 |
| `OPENAI_BASE_URL` | OpenAI 호환 API 주소 | - | 선택 |
| `OLLAMA_API_BASE` | Ollama 로컬 서비스 주소(예: `http://localhost:11434`), 자세한 내용은 [LLM 설정 가이드](LLM_CONFIG_GUIDE.md) 참고 | - | 선택 |
| `OPENAI_MODEL` | OpenAI 모델 이름(legacy, 예: `gpt-6.1-sol`) | `gpt-6.1-sol` | 선택 |
| `ANTHROPIC_API_KEY` | Anthropic Claude API Key | - | 선택 |
| `ANTHROPIC_MODEL` | Claude 모델 이름 | `claude-sonnet-4-6` | 선택 |
| `ANTHROPIC_TEMPERATURE` | Claude 온도 파라미터(0.0-1.0) | `0.7` | 선택 |
| `ANTHROPIC_MAX_TOKENS` | Claude 응답 최대 token 수 | `8192` | 선택 |
| `AIHUBMIX_KEY` | [AIHubmix](https://inferera.com/?aff=CfMq) API Key(`https://aihubmix.com/v1` 자동 적용) | - | 선택 |
| `ANSPIRE_API_KEYS` | [Anspire](https://open.anspire.cn/dsa?share_code=QFBC0FYC) API Key(선택, 모델과 검색에 공용; 사용 가능 여부는 계정 권한에 따름) | - | 선택 |

> GitHub Actions 안내: 저장소에 포함된 `00-daily-analysis.yml`은 `GENERATION_FALLBACK_BACKEND`가 설정되지 않은 경우 명시적으로 `litellm`을 사용하여, 설정되지 않은 Secret/Variable이 빈 값으로 내보내져 backend fallback이 의도치 않게 비활성화되는 것을 막습니다. Actions에서 backend fallback을 비활성화하려면 fallback을 primary backend와 같게 설정해 resolver가 self no-op을 타도록 하세요.

> 생성 백엔드 상태 안내: Web 설정 페이지의 빠른 검사는 저장된 설정과 저장되지 않은 초안만 읽고 로컬 CLI 실행 파일이 보이는지 확인할 뿐, 실제 모델 요청은 보내지 않습니다. JSON 스모크 테스트는 별도의 명시적 작업으로, 서버 측에 고정된 JSON 프롬프트와 schema로 실제 요청을 한 번 보냅니다. `health_status`와 `last_error_code/message`는 이번 상태 계산 또는 스모크 테스트 결과만 나타내며, 과거부터 영구 저장된 건강 상태가 아닙니다.

> *참고: 사용 가능한 `LLM_CHANNELS` / `LITELLM_CONFIG`, 또는 legacy provider Key / `OLLAMA_API_BASE` 중 최소 하나는 설정해야 합니다. Modelflare는 Channels로 접속합니다. 기존 `ANSPIRE_API_KEYS`와 `AIHUBMIX_KEY`의 legacy 호환 진입점은 여전히 `OPENAI_BASE_URL`을 설정할 필요가 없으며 시스템이 자동으로 적용합니다.

> 종목 질의 single-agent 경로는 DeepSeek V4 thinking + tool-call을 위해 백그라운드에서 최근 3개의 provider trace를 저장하고, 원래 순서대로 `reasoning_content` / tool 결과를 재생합니다. 이 기능은 새 설정 항목을 추가하지 않고 Web 이력 API에도 들어가지 않으며, Claude extended thinking은 오프라인 plumbing만 다루고 multi-agent trace 주입은 후속 개선 과제로 남겨 둡니다.

> Codex App Server 종목 질의 백엔드는 제거되었습니다. `AGENT_BACKEND`는 `auto`(권장, 기본 LiteLLM 유지) 또는 `litellm`만 지원합니다. 기존 `codex_app_server` 값은 불러오기, 표시, 내보내기가 가능하지만 실행 요청은 준비 및 제출 수락 전에 `backend_removed`를 반환하며, 모델, 계정 또는 provider를 자동으로 바꾸지 않습니다. 「설정 → Agent 설정 → 종목 질의 생성 방식」에서 유효한 값을 직접 선택해 저장하세요. 기존의 옛 값이 있어도 무관한 설정 저장은 막지 않지만, 옛 값을 명시적으로 저장하거나 가져오면 거부되며 부분 기록도 하지 않습니다. 상태와 초안 미리보기는 설정만 검사하며 Codex 명령이나 schema/version 프로브를 실행하지 않고 모델도 호출하지 않습니다. 과거 세션, 종목 식별 정보, Skill, 단일/다중 Agent 및 provider trace는 기존 계약을 유지합니다. 별도의 `GENERATION_BACKEND=codex_cli` 일반 리포트와 기타 generation-only 기능은 이번 제거의 영향을 받지 않으며, 여전히 각자의 CLI와 기존 의존성이 필요합니다.

### 알림 채널 설정

더 많은 알림 설정 기준, 진단 및 배포 시나리오 설명은 [알림 전용 문서](notifications.md)를 참고하세요.

| 변수명 | 설명 | 필수 |
|--------|------|:----:|
| `WECHAT_WEBHOOK_URL` | WeCom 봇 Webhook URL | 선택 |
| `FEISHU_WEBHOOK_URL` | Feishu 봇 Webhook URL | 선택 |
| `FEISHU_WEBHOOK_SECRET` | Feishu 봇 서명 키(봇 보안 설정에서 "서명 검증"을 활성화한 경우에만 입력) | 선택 |
| `FEISHU_WEBHOOK_KEYWORD` | Feishu 봇 키워드(봇 보안 설정에서 "키워드"를 활성화한 경우에만 입력) | 선택 |
| `TELEGRAM_BOT_TOKEN` | Telegram Bot Token | 선택 |
| `TELEGRAM_CHAT_ID` | Telegram Chat ID | 선택 |
| `TELEGRAM_MESSAGE_THREAD_ID` | Telegram Topic ID | 선택 |
| `DISCORD_WEBHOOK_URL` | Discord Webhook URL | 선택 |
| `DISCORD_BOT_TOKEN` | Discord Bot Token(Webhook과 둘 중 하나 선택) | 선택 |
| `DISCORD_MAIN_CHANNEL_ID` | Discord Channel ID(Bot 사용 시 필요) | 선택 |
| `DISCORD_INTERACTIONS_PUBLIC_KEY` | Discord Public Key(인바운드 Interaction/Webhook 콜백 서명 검증 시에만 필요) | 선택 |
| `DISCORD_MAX_WORDS` | Discord 단일 메시지 content 상한(기본값 2000; 런타임에서는 Discord의 2000자 제한을 넘지 않으며, 긴 리포트는 자동으로 분할하고 429 호출 제한에는 제한된 횟수만큼 재시도) | 선택 |
| `SLACK_BOT_TOKEN` | Slack Bot Token(권장, 이미지 업로드 지원; 함께 설정하면 Webhook보다 우선) | 선택 |
| `SLACK_CHANNEL_ID` | Slack Channel ID(Bot 사용 시 필요) | 선택 |
| `SLACK_WEBHOOK_URL` | Slack Incoming Webhook URL(텍스트 전용, 이미지 미지원) | 선택 |
| `EMAIL_SENDER` | 발신자 이메일 | 선택 |
| `EMAIL_PASSWORD` | 이메일 인증 코드(로그인 비밀번호 아님) | 선택 |
| `EMAIL_RECEIVERS` | 수신자 이메일(쉼표로 구분, 비워 두면 자신에게 발송) | 선택 |
| `EMAIL_SENDER_NAME` | 발신자 표시 이름 | 선택 |
| `STOCK_GROUP_N` / `EMAIL_GROUP_N` | 이메일 그룹 라우팅(Issue #268): `STOCK_GROUP_N`은 `STOCK_LIST`의 부분집합이어야 하며, 이메일 수신자에만 영향을 주고 분석 범위나 다른 알림 채널은 바꾸지 않음 | 선택 |
| `CUSTOM_WEBHOOK_URLS` | 사용자 정의 Webhook(쉼표로 구분) | 선택 |
| `CUSTOM_WEBHOOK_BEARER_TOKEN` | 사용자 정의 Webhook Bearer Token | 선택 |
| `WEBHOOK_VERIFY_SSL` | 이 설정을 읽는 webhook-style HTTPS 알림 요청의 인증서 검증(기본값 true). false로 설정하면 자체 서명을 지원합니다. 경고: 끄면 심각한 보안 위험이 있음 | 선택 |
| `PUSHOVER_USER_KEY` | Pushover 사용자 Key | 선택 |
| `PUSHOVER_API_TOKEN` | Pushover API Token | 선택 |
| `NTFY_URL` | ntfy 전체 topic endpoint, 반드시 topic path를 포함해야 함. 예: `https://ntfy.sh/my-topic` | 선택 |
| `NTFY_TOKEN` | ntfy Bearer Token(선택) | 선택 |
| `GOTIFY_URL` | Gotify server base URL, `/message`는 포함하지 않음 | 선택 |
| `GOTIFY_TOKEN` | Gotify application token, `X-Gotify-Key` Header로 전송 | 선택 |
| `PUSHPLUS_TOKEN` | PushPlus Token(중국 국내 푸시 서비스) | 선택 |
| `SERVERCHAN3_SENDKEY` | Server酱³(ServerChan³) Sendkey | 선택 |
| `ASTRBOT_URL` | AstrBot Webhook URL | 선택 |
| `ASTRBOT_TOKEN` | AstrBot Bearer Token(선택) | 선택 |
| `NOTIFICATION_REPORT_CHANNELS` | report 라우팅 채널, 쉼표로 구분; 허용 값: wechat,feishu,telegram,email,pushover,ntfy,gotify,pushplus,serverchan3,custom,discord,slack,astrbot | 선택 |
| `NOTIFICATION_ALERT_CHANNELS` | alert 라우팅 채널, 쉼표로 구분; 비워 두면 전체 채널 유지 | 선택 |
| `NOTIFICATION_SYSTEM_ERROR_CHANNELS` | system_error 예약 라우팅 채널, 쉼표로 구분; 비워 두면 전체 채널 유지 | 선택 |
| `NOTIFICATION_DEDUP_TTL_SECONDS` | 알림 중복 제거 TTL(초), `0`은 끔 | 선택 |
| `NOTIFICATION_COOLDOWN_SECONDS` | 알림 쿨다운(초), `0`은 끔 | 선택 |
| `NOTIFICATION_QUIET_HOURS` | 무음 시간대, 형식 `HH:MM-HH:MM`, 자정을 넘는 구간 지원 | 선택 |
| `NOTIFICATION_TIMEZONE` | 무음 시간대의 시간대, 예: `Asia/Shanghai`; 비워 두면 `TZ` 또는 시스템 로컬 시간대를 따름 | 선택 |
| `NOTIFICATION_MIN_SEVERITY` | 최소 알림 수준: info, warning, error, critical; 비워 두면 현재 동작 유지 | 선택 |
| `NOTIFICATION_DAILY_DIGEST_ENABLED` | 일일 요약 예약 스위치; 현재는 요약을 발송하지 않음 | 선택 |

> 참고: 기본 `00-daily-analysis.yml` GitHub Actions workflow는 고정된 변수명만 매핑하며, 임의 번호의 `STOCK_GROUP_N` / `EMAIL_GROUP_N`을 자동으로 가져오지 않습니다. 따라서 그룹별 이메일은 현재 로컬 `.env`, Docker 또는 이 환경 변수들을 명시적으로 주입한 기타 실행 환경에서만 동작합니다. 직접 운영하는 GitHub Actions에서 사용하려면 workflow의 job `env:`에 그룹별로 하나씩 명시적으로 매핑해야 합니다.

#### Feishu 클라우드 문서 설정(선택, 메시지 잘림 문제 해결)

| 변수명 | 설명 | 필수 |
|--------|------|:----:|
| `FEISHU_APP_ID` | Feishu 앱 ID | 선택 |
| `FEISHU_APP_SECRET` | Feishu 앱 Secret | 선택 |
| `FEISHU_FOLDER_TOKEN` | Feishu 클라우드 드라이브 폴더 Token | 선택 |
| `FEISHU_SEND_AS_FILE` | Feishu App Bot이 리포트를 파일 형태로 발송(기본값 `false`) | 선택 |

> Feishu 클라우드 문서 설정 절차:
> 1. [Feishu 개발자 콘솔](https://open.feishu.cn/app)에서 앱 생성
> 2. GitHub Secrets 설정
> 3. 그룹을 만들고 앱 봇 추가
> 4. 클라우드 드라이브 폴더에 그룹을 협업자로 추가(관리 권한)
>
> 참고: `FEISHU_APP_ID` / `FEISHU_APP_SECRET`은 Feishu 앱, 클라우드 문서 또는 Stream Bot 모드에 사용되며, 그룹 Webhook 푸시를 직접 활성화하지는 않습니다. 간단히 그룹 알림만 받고 싶다면 `FEISHU_WEBHOOK_URL`을 우선 설정하세요.
>
> 추가: `FEISHU_APP_ID`, `FEISHU_APP_SECRET`, `FEISHU_CHAT_ID`를 함께 설정하면 Feishu App Bot 능동 알림 채널을 활성화할 수 있어, Webhook 없이도 지정한 chat이나 사용자에게 능동적으로 푸시할 수 있습니다. `FEISHU_RECEIVE_ID_TYPE`의 기본값은 `chat_id`이며, 1:1 채팅에서는 `open_id`로 바꿉니다. 이 방식은 Feishu OpenAPI Bot 세션을 사용하며, 그룹 Webhook과는 별개의 두 경로입니다.

### 검색 서비스 설정

| 변수명 | 설명 | 필수 |
|--------|------|:----:|
| `SERPAPI_API_KEYS` | SerpAPI 검색 엔진 결과 보강, 실시간 금융 뉴스에 적합 | 권장 |
| `ANSPIRE_API_KEYS` | [Anspire](https://open.anspire.cn/dsa?share_code=QFBC0FYC) API Key(선택, 모델과 검색에 공용; 사용 가능 여부는 계정 권한에 따름) | 선택 |
| `TAVILY_API_KEYS` | Tavily 검색 API Key | 선택 |
| `BOCHA_API_KEYS` | Bocha(博查) 검색 API Key(중국어 최적화) | 선택 |
| `BRAVE_API_KEYS` | Brave Search API Key(미국 주식 최적화) | 선택 |
| `MINIMAX_API_KEYS` | MiniMax Coding Plan Web Search(구조화된 검색 결과) | 선택 |
| `SOCIAL_SENTIMENT_API_KEY` | Stock Sentiment API Key(Reddit / X / Polymarket, 선택) | 선택 |
| `SOCIAL_SENTIMENT_API_URL` | Stock Sentiment API 주소(기본값 `https://api.adanos.org`) | 선택 |
| `SEARXNG_BASE_URLS` | SearXNG 자체 구축 인스턴스(할당량 없는 최후 수단, settings.yml에서 format: json 활성화 필요); 비워 두면 공개 인스턴스 탐색을 명시적으로 활성화한 경우에만 `searx.space` 사용 | 선택 |
| `SEARXNG_PUBLIC_INSTANCES_ENABLED` | `SEARXNG_BASE_URLS`가 비어 있을 때 `searx.space`에서 공개 인스턴스를 자동으로 가져올지 여부(기본값 `false`). 공개 인스턴스는 대부분 속도 제한이 있거나 JSON 출력을 켜지 않았기 때문에, 켜면 분석마다 30~60초가 더 걸리고 뉴스 정보가 비어 있을 수 있음 | 선택 |
| `SEARXNG_TIMEOUT_SECONDS` | 자체 구축 SearXNG의 1회 검색 타임아웃(초, 기본값 `10`, 최소 `1`); 인스턴스가 느린 경우(예: 집계 엔진이 많은 NAS 배포) 늘릴 수 있으며 공개 인스턴스 타임아웃에는 영향 없음. GitHub Actions에서는 이 변수를 명시적으로 매핑해야 함 | 선택 |
| `NEWS_STRATEGY_PROFILE` | 뉴스 전략 윈도우 단계: `ultra_short`(1일)/`short`(3일)/`medium`(7일)/`long`(30일); 실제 윈도우는 `NEWS_MAX_AGE_DAYS`와 비교해 더 작은 값 | 기본값 `short` |
| `NEWS_MAX_AGE_DAYS` | 뉴스 최대 유효 기간(일), 검색 시 결과를 최근 기간으로 제한 | 기본값 `3` |
| `BIAS_THRESHOLD` | 이격도 임계값(%), 넘으면 추격 매수 자제를 안내; 강한 추세 종목은 자동으로 1.5배까지 완화 | 기본값 `5.0` |

> Anspire는 선택 서비스로 유지됩니다. 검색 순서는 Bocha → Tavily → Brave → SerpAPI → Anspire → MiniMax → SearXNG이며, 설정되어 있고 사용 가능한 채널을 순서대로 시도합니다. Anspire만 설정해도 바로 사용할 수 있습니다.

> 동작 안내: 검색 서비스와 소셜 여론 서비스는 선택적 강화 경로입니다. 어느 서비스든 초기화에 실패하면 시스템은 warning을 기록하고 해당 서비스를 건너뛰도록 강등하며, 해당 단계에만 영향을 줄 뿐 기술적 분석 주 경로와 주 작업 흐름을 막지 않습니다.

### 뉴스 검색의 설명 가능한 정렬(Issue #1356)

`search_stock_news`는 각 후보 뉴스에 대해 「설명 가능한 관련도」를 계산하고 3가지 라벨로 확정합니다.

- `direct_company_news`: 대상 코드, 회사명에 일치(공식/거래소 출처 가중치 포함);
- `sector_related_news`: 업종 섹터 의미에 일치;
- `macro_market_news`: 대상 주체에 일치하지 않는 거시/시장 맥락 뉴스.

정렬 전략은 먼저 카테고리 우선순위(direct > sector > macro)로 정렬하고, 그다음 언어 선호(중국어 우선), 이어서 점수 순으로 정렬합니다. 따라서 같은 시간 윈도우 안에 대상 종목이 명확히 일치하는 뉴스가 있으면 우선 표시됩니다.

정렬 후에는 도메인과 무관한 진입 필터가 한 번 더 적용됩니다. 명백한 다운로드/설치 패키지/앱 평점 페이지, 성인/성매매 알선 스팸 페이지는 제거됩니다. 같은 배치에 이미 직접 대상 종목이나 점수가 있는 업종/시장 후보가 있으면, `score=0`인 배경 채움 항목은 `news_context`, Agent 도구 출력 또는 과거 인텔리전스 캐시에 들어가지 않습니다. 이 규칙은 특정 사이트 블랙리스트를 내장하지 않아, 도메인을 일일이 나열해 관리하는 방식을 피합니다.

종합 인텔리전스의 업종 차원은 공급자에게 180일 윈도우를 요청합니다. 실제 회수 결과는 공급자가 요청을 어떻게 처리하는지에 따라 달라집니다. 로컬에서는 날짜를 다시 필터링하고 관련도 진입 검사를 먼저 한 뒤, 제목과 날짜가 같은 사본을 합칩니다. 날짜를 알 수 없는 결과에는 「日期未知·勿作短期催化」(날짜 미상·단기 촉매로 보지 말 것) 표시가 붙습니다.

디버깅 진입점:

- 각 반환 항목에는 `relevance_score` / `relevance_category` / `relevance_reasons` 메타데이터가 유지되며, 최종 `to_text()`와 인텔리전스 컨텍스트에는 해당 「关联度」(관련도) 설명이 붙습니다;
- 검색 경로 로그에는 `[NewsRelevance]` 통계가 출력되어, 해당 배치가 왜 direct/sector/macro 계층으로 나뉘었는지 사후 검토하기 쉽습니다.

호환 및 롤백 안내: 이 변경은 모델, provider, Base URL, LiteLLM route, 설정 정리 또는 역기록 로직을 추가/수정하지 않습니다. 이상이 생기면 이번 커밋을 롤백하는 방법으로만 이전 정렬 동작을 복구할 수 있으며, 과거 설정 마이그레이션은 관련이 없습니다.

### Futu 보유 포지션 가져오기 설정

| 변수명 | 설명 | 기본값 | 필수 |
|--------|------|--------|:----:|
| `FUTU_OPEND_HOST` | OpenD 주소; 고정된 `futu-api==10.8.6808`은 IPv4 주소 또는 IPv4로 해석되는 호스트명만 지원합니다. 다른 호스트로 연결할 때는 신뢰할 수 있는 네트워크나 로컬 포트 포워딩만 사용해야 합니다. | `127.0.0.1` | 선택 |
| `FUTU_OPEND_PORT` | OpenD 포트, 유효 범위 `1-65535`. | `11111` | 선택 |
| `FUTU_SECURITY_FIRM` | Futu `SecurityFirm` 열거형 이름; `NONE`은 SDK 공식 자동 인식을 한 번 사용한다는 뜻이며, 증권사를 명시적으로 지정할 수도 있습니다. | `NONE` | 선택 |
| `FUTU_ACC_ID` | 조건에 맞는 REAL 계좌 ID 하나를 지정; 비워 두면 상태가 `ACTIVE`인 `NORMAL`(일반) 및 `MASTER`(주) 증권 계좌를 모두 합칩니다. 계좌 ID는 민감한 설정으로 취급하고 저장소에 커밋하지 마세요. | 비어 있음 | 선택 |

`MASTER`는 Futu의 주 계좌 역할을 뜻할 뿐, 계좌가 읽기 전용 속성을 가진다는 의미가 아닙니다. 이 연동의 읽기 전용 경계는 계좌, 보유 포지션 및 증권 정보 조회 API만 호출하고, 거래 잠금 해제, 주문, 주문 정정 또는 주문 취소 API를 호출하지 않는다는 데서 나옵니다.

### 데이터 소스 설정

| 변수명 | 설명 | 기본값 | 필수 |
|--------|------|--------|:----:|
| `TUSHARE_TOKEN` | Tushare Pro Token | - | 선택 |
| `TUSHARE_HTTP_URL` | Tushare Pro HTTP 접속 주소; 비워 두면 공식 엔드포인트 `http://api.tushare.pro`를 사용하며, 사내 프록시, 해외 네트워크 또는 자체 미러를 거쳐야 할 때만 `http://` 또는 `https://`로 시작하는 전체 주소를 입력 | `http://api.tushare.pro` | 선택 |
| `TICKPLUS_API_KEY` | [TickPlus (최우선 권장)](http://www.tickplus.org/register?reg=5433cf922395) A주 / ETF 일봉, 실시간 지표 및 종목명 조회, 실패 시 자동 폴백, 자세한 내용은 [연동 안내](tickplus.md) 참고 | - | 선택 |
| `TICKPLUS_PRIORITY` | TickPlus 일반 일봉 우선순위(같은 값이면 내장 소스보다 우선); 이미 등록된 지수 라우팅에는 영향 없음 | `0` | 선택 |
| `TICKFLOW_API_KEY` | TickFlow API Key; 선택 사항이며 A주 일봉, 실시간 시세, 종목 목록/종목명 및 시장 장 마감 리뷰 강화에 사용; 실패하거나 권한이 부족하면 자동 폴백. | - | 선택 |
| `TICKFLOW_PRIORITY` | TickFlow 일반 A주 일봉 데이터 소스 우선순위; 숫자가 작을수록 먼저 시도, 기본값 `2`; API Key를 설정하지 않으면 활성화되지 않음; 등록된 지수는 별도의 고정 체인을 사용하며 이 변수를 읽지 않음; 실시간 시세에는 영향 없음. | `2` | 선택 |
| `TENCENT_PRIORITY` | Tencent(腾讯) 직접 연결 일반 A주 일봉 데이터 소스 우선순위; 숫자가 작을수록 먼저 시도, 기본값 `5`, 범용 경로의 최종 대체 수단; 등록된 지수는 별도의 고정 체인을 사용하며 이 변수를 읽지 않음; 실시간 시세에는 영향 없음. | `5` | 선택 |
| `TICKFLOW_KLINE_ADJUST` | TickFlow 일봉 수정주가 모드: `none`, `forward`, `backward`, `forward_additive`, `backward_additive`. | `none` | 선택 |
| `TICKFLOW_BATCH_DAILY_ENABLED` | TickFlow 일봉 일괄 사전 조회 활성화 여부; 권한이 부족하면 실패 상태를 짧게 캐시하고 일반 폴백 경로를 계속 탐. | `true` | 선택 |
| `TICKFLOW_BATCH_SIZE` | TickFlow 일봉 및 실시간 시세 일괄 요청의 배치당 최대 종목 수. | `100` | 선택 |
| `FUTU_HK_REALTIME_SOURCE_PRIORITY` | 홍콩 주식 실시간 시세 전용 우선순위, `futu`, `longbridge`, `akshare`, `yfinance` 중 선택해 쉼표로 구분; 실패 시 자동 폴백. | `futu,longbridge,akshare,yfinance` | 선택 |
| `LONGBRIDGE_OAUTH_CLIENT_ID` | Longbridge OAuth client_id; 비워 두고 Legacy Access Token도 없으면 호환용으로 `LONGBRIDGE_APP_KEY`를 사용 | - | 선택 |
| `LONGBRIDGE_OAUTH_TOKEN_CACHE_B64` | OAuth token 캐시 파일의 base64 내용, GitHub Actions / Docker 등 headless 환경용 | - | 선택 |
| `LONGBRIDGE_APP_KEY` | Longbridge Legacy App Key; `LONGBRIDGE_ACCESS_TOKEN`이 없으면 OAuth client_id의 호환 별칭으로도 사용 가능 | - | 선택 |
| `LONGBRIDGE_APP_SECRET` | Longbridge App Secret | - | 선택 |
| `LONGBRIDGE_ACCESS_TOKEN` | Longbridge Legacy Access Token(OAuth access token이 아님) | - | 선택 |
| `LONGBRIDGE_*`(선택) | 공식 [환경 변수](https://open.longbridge.com/zh-CN/docs/getting-started#环境变量) 문서 참고; 이 외에 `LONGBRIDGE_STATIC_INFO_TTL_SECONDS`와 `LONGBRIDGE_CONNECTION_COOLDOWN_SECONDS`가 있음 | - | 선택 |
| `ENABLE_REALTIME_QUOTE` | 실시간 시세 활성화(끄면 과거 종가로 분석) | `true` | 선택 |
| `ENABLE_REALTIME_TECHNICAL_INDICATORS` | 장중 실시간 기술적 지표: 켜면 실시간 가격으로 MA5/MA10/MA20과 정배열을 계산(Issue #234); 끄면 전일 종가 사용 | `true` | 선택 |
| `ENABLE_CHIP_DISTRIBUTION` | 매물대(칩 분포) 분석 활성화(이 API는 불안정하므로 클라우드 배포에서는 끄는 것을 권장). GitHub Actions 사용자는 Repository Variables에서 `ENABLE_CHIP_DISTRIBUTION=true`로 설정해야 활성화되며, workflow 기본값은 꺼짐. | `true` | 선택 |
| `ENABLE_EASTMONEY_PATCH` | Eastmoney API 패치: Eastmoney API가 자주 실패하는 경우(예: RemoteDisconnected, 연결 종료) `true`로 설정하는 것을 권장하며, NID 토큰과 무작위 User-Agent를 주입해 호출 제한에 걸릴 확률을 낮춤 | `false` | 선택 |
| `REALTIME_SOURCE_PRIORITY` | 실시간 시세 소스 우선순위, 쉼표로 구분; Actions에서 이 Variable을 설정하지 않으면 빈 값으로 두고, 런타임이 설정된 Key에 따라 TickPlus / Tushare / 무료 소스를 자동 선택; 명시적으로 설정하면 사용자 순서를 유지. TickFlow 실시간 시세를 쓰려면 `tickflow`를 명시적으로 추가해야 함. | `.env.example` 참고 | 선택 |
| `ENABLE_FUNDAMENTAL_PIPELINE` | 펀더멘털 집계 마스터 스위치; 끄면 `not_supported` 블록만 반환하며 기존 분석 경로는 바뀌지 않음 | `true` | 선택 |
| `FUNDAMENTAL_STAGE_TIMEOUT_SECONDS` | 펀더멘털 단계 전체 지연 예산(초) | `8.0` | 선택 |
| `FUNDAMENTAL_FETCH_TIMEOUT_SECONDS` | 단일 기능 소스 호출 타임아웃(초); 시장 구조의 업종/테마 순위도 이 예산을 재사용 | `8.0` | 선택 |
| `FUNDAMENTAL_RETRY_MAX` | 펀더멘털 기능 재시도 횟수(첫 시도 포함) | `1` | 선택 |
| `FUNDAMENTAL_CACHE_TTL_SECONDS` | 펀더멘털 집계 캐시 TTL(초), 짧은 캐시로 중복 조회를 줄임 | `120` | 선택 |
| `FUNDAMENTAL_CACHE_MAX_ENTRIES` | 펀더멘털 캐시 최대 항목 수(TTL 내에서 시간순으로 제거) | `256` | 선택 |

> 동작 안내:
> - A주 / ETF에는 [TickPlus](http://www.tickplus.org/register?reg=5433cf922395)를 최우선으로 권장합니다. `TICKPLUS_API_KEY`를 설정하면 일반 일봉은 기본적으로 우선 사용되며, 실시간 순서를 명시적으로 설정하지 않았다면 `tickplus`가 자동으로 1순위가 됩니다. 거래량 비율, 회전율 등은 `fullfactor`를 사용하고 실패하면 기본 시세로 폴백합니다. 일괄 사전 조회는 주식 / ETF별로 묶어 배치당 최대 100개, 30초 캐시를 적용합니다. ETF 로테이션은 요청별로 독립된 수정주가(전진 수정) 인스턴스를 사용하고, 일반 분석은 수정주가를 적용하지 않습니다. 지수, 시장 지수, 펀더멘털 및 해외 시장의 기존 경로는 그대로 유지됩니다. 자세한 내용은 [연동 안내](tickplus.md)를 참고하세요.
> - A주: `valuation/growth/earnings/institution/capital_flow/dragon_tiger/boards` 집계 기능별로 반환합니다;
> - ETF: 얻을 수 있는 항목을 반환하고 없는 기능은 `not_supported`로 표시하며, 전체 흐름에는 영향을 주지 않습니다;
> - 미국 주식/홍콩 주식: yfinance 어댑터를 통해 `valuation/growth/earnings/belong_boards`(출처 `info.sector`/`industry`)를 반환하며, `institution/capital_flow/dragon_tiger/boards`는 아직 대응 데이터 소스가 없어 여전히 `not_supported`로 표시합니다. yfinance를 사용할 수 없거나 필드가 없으면 전체가 `not_supported`로 강등되며 여전히 fail-open으로 처리합니다;
> - 일본 주식/한국 주식: 현재는 Yfinance 기본 경로로만 일봉과 실시간 시세를 가져옵니다. `institution`, `capital_flow`, `dragon_tiger`, `boards` 등 A주 전용 소스/해외 완전판에 의존하는 기능은 `not_supported`로 강등됩니다(자세한 내용은 [시장 지원 및 경계](market-support.md) 참고);
> - 대만 주식: 미국 주식/홍콩 주식 offshore 기본 경로에 더해, `institution` 블록에 3대 법인 원시 순매수/순매도 금액을 추가로 표시합니다(TWSE T86 / TPEx, 기본 활성화, fail-open, 데이터를 못 가져오면 `not_supported` 유지). `capital_flow`, `dragon_tiger`, `boards`는 여전히 `not_supported`입니다;
> - 어떤 예외든 fail-open으로 처리하여 오류만 기록하고, 기술적 분석/뉴스/매물대 주 경로에는 영향을 주지 않습니다.
> - `TICKFLOW_API_KEY`를 설정하면 TickFlow는 선택적 A주 일봉 데이터 소스이자 시장 장 마감 리뷰 강화 소스로 인스턴스화됩니다. `TICKFLOW_PRIORITY`는 일반 A주 일봉/범용 데이터 소스 폴백 체인에만 영향을 줍니다. 실시간 시세 우선순위는 `REALTIME_SOURCE_PRIORITY`가 별도로 제어하며, `tickflow`를 명시적으로 포함한 경우에만 TickFlow 실시간 시세를 사용합니다. `REALTIME_SOURCE_PRIORITY`에서 `tickflow`보다 앞에 있는 데이터 소스가 먼저 시도됩니다.
> - 현재 `IndexRegistry`에 등록된 모든 상하이/선전 지수(`sh`/`sz`/`csi` 접두사, 구체적인 목록은 [지수 관심 종목 설정](#지수-관심-종목-설정)의 레지스트리 설명과 `scripts/stock_index_seeds/index_registry.csv`를 기준으로 함)는 명시적 시장 입력(`000016.SH` 같은 거래소 접미사 형식도 허용)을 사용할 때 범용 priority 정렬에 참여하지 않고, 항상 Tencent → AkShare → TickFlow → YFinance 순으로 강등합니다. 설정되지 않았거나 사용할 수 없는 소스는 건너뜁니다. 접미사 없는 `000016` 같은 코드는 여전히 주식으로 처리하며 지수 체인을 타지 않습니다. 이 고정 체인은 `EFINANCE_PRIORITY`, `AKSHARE_PRIORITY`, `TUSHARE_PRIORITY`, `TICKFLOW_PRIORITY`, `PYTDX_PRIORITY`, `BAOSTOCK_PRIORITY`, `YFINANCE_PRIORITY` 또는 `TENCENT_PRIORITY`를 읽지 않으며, 일반 주식과 실시간 시세의 기존 순서에도 영향을 주지 않습니다.
> - 등록된 지수의 이름은 로컬 레지스트리를 우선 사용합니다. 등록된 이름이 유효하지 않을 때만 Tencent → AkShare → TickFlow 순으로 조회하며, 이름 체인에는 YFinance를 사용하지 않습니다. 지수 일봉 4개 소스가 모두 실패하면 빈 결과를 반환하고 종합 경보를 기록합니다. 일반 주식은 기존의 `DataFetchError` 최종 실패 계약을 그대로 유지합니다.
> - TickFlow 일봉 기본값은 `TICKFLOW_KLINE_ADJUST=none`입니다. 일봉 `volume`은 수(手, 100주) 단위에서 주 단위로 통일 변환하고, `amount`는 위안 기준을 유지합니다.
> - TickFlow 일봉 구간 요청은 `start_time` / `end_time` / `count`를 명시적으로 전달합니다. 공식 quickstart에 따르면 시간 범위 조회도 여전히 `count` 제한을 받습니다. 반환 결과가 비어 있지 않지만 행 수가 `count`를 꽉 채우고 첫 반환 거래일이 요청 시작 거래일보다 늦으면, 시스템은 잘림이 의심된다고 판단해 캐시에 쓰지 않고 manager가 계속 폴백하도록 합니다.
> - 일괄 분석 시 `prefetch_daily_klines()`가 종목별 `get_daily_data()` 이전에 프로세스 내 캐시를 미리 데우며, 외부 호출 경로는 바뀌지 않습니다.
> - TickFlow 기능은 요금제 권한에 따라 계층화됩니다. 제한된 권한의 요금제에서도 주요 지수 조회는 사용할 수 있으며, `CN_Equity_A` 종목 풀 조회를 지원하는 요금제에서만 TickFlow 시장 통계가 활성화됩니다.
> - TickFlow는 申万(Shenwan) 1급 업종 종목 풀과 전체 A주 시세로 업종 등락 순위를 만들 수 있으며, 시장 구조 업종 주도주 fallback에 우선 참여합니다. 테마/개념 순위는 여전히 기존 AkShare / Tushare / Efinance 경로에서 제공합니다.
> - TickFlow 공식 quickstart는 `quotes.get(universes=["CN_Equity_A"])` 사용법을 제공하지만, API Key마다 해당 권한이 있는 것은 아닙니다. 일괄 일봉, 호가 깊이, 재무 등의 기능도 권한에 따라 fail-open으로 처리됩니다.
> - TickFlow가 실제로 반환하는 `change_pct` / `amplitude`는 비율 값이며, 시스템은 연동 계층에서 이를 백분율 값으로 통일 변환해 기존 데이터 소스 필드 의미와 일치시킵니다.
> - A주 시장 장 마감 리뷰 리포트는 장 마감 후 워크벤치형 구조를 사용합니다. 시장 신호, 지수 상세, 섹터 Top 표, 최근 3일 시장 단서, 내일 매매 계획과 위험 안내를 고정으로 포함합니다. 시장 신호는 `66/100（偏暖，可进攻）`(66/100, 다소 강세, 공격 가능)처럼 순수 텍스트 점수로 표현해 색상 블록 진행 막대가 터미널마다 다르게 보이는 문제를 피합니다. 최근 3일 시장 단서는 제목, 출처, 링크만 나열하며 검색 요약 조각은 더 이상 표시하지 않습니다. 일부 데이터 소스가 없으면 사용할 수 있는 블록은 유지하고 해당 위치에서 강등 표시합니다.
> - 필드 계약:
>   - `fundamental_context.belong_boards` = 개별 종목의 관련 섹터 목록; A주는 AkShare 섹터 명단에서, 미국 주식/홍콩 주식은 yfinance `info.sector` / `info.industry`에서 기록하며, 데이터가 없으면 `[]`;
>   - `fundamental_context.boards.data` = `sector_rankings`(섹터 등락 순위, 구조 `{top, bottom}`, HK/US는 현재 미제공);
>   - `fundamental_context.concept_boards.data` = `concept_rankings`(개념/테마 등락 순위, 구조 `{top, bottom}`, 현재 A주만 제공; 사용할 수 없으면 fail-open으로 비어 있거나 누락);
>   - `fundamental_context.earnings.data.financial_report` = 재무 보고서 요약(보고 기간, 매출, 지배주주 순이익, 영업 현금 흐름, ROE 및 `currency`, 출처 `info.financialCurrency`, HK ADR은 흔히 CNY);
>   - `fundamental_context.earnings.data.dividend` = 배당 지표(현금 배당 세전 기준만, `events`, `ttm_cash_dividend_per_share`, `ttm_dividend_yield_pct`, `currency` 포함). `currency`는 `info.currency`에서 독립적으로 읽으며 `financial_report.currency`와 다를 수 있습니다(HK ADR 재무 보고서는 CNY, 배당은 HKD). TTM yield는 기본적으로 `ttm_cash / latest_price * 100`(동일 통화)으로 즉시 재계산하며, TTM cash나 latest price가 없을 때만 yfinance `trailingAnnualDividendYield` 또는 `dividendYield`로 폴백;
>   - `get_stock_info.belong_boards` = 개별 종목의 소속 섹터 목록;
>   - `get_stock_info.boards`는 호환 별칭이며 값은 `belong_boards`와 같음(향후 메이저 버전에서만 제거 검토);
>   - `get_stock_info.sector_rankings`는 `fundamental_context.boards.data`와 일치.
>   - `AnalysisReport.details.belong_boards` = 구조화 리포트 상세의 관련 섹터 목록;
>   - `AnalysisReport.details.sector_rankings` = 구조화 리포트 상세의 섹터 등락 순위(프론트엔드 섹터 연동 표시에 사용).
>   - `AnalysisReport.details.concept_rankings` = 구조화 리포트 상세의 개념/테마 등락 순위(프론트엔드 관련 섹터 신호 매칭, 그리고 알림 표에서 유형별로 업종/개념을 구분하는 데 사용).
> - 섹터 등락 순위의 데이터 소스 순서: 전역 priority와 동일.
> - 타임아웃 제어는 `best-effort` 소프트 타임아웃입니다. 단계는 예산에 따라 빠르게 강등해 계속 실행하지만, 하위 서드파티 호출의 강제 중단은 보장하지 않습니다.
> - `FUNDAMENTAL_STAGE_TIMEOUT_SECONDS=8.0`은 새로 추가된 펀더멘털 단계의 목표 예산이며 엄격한 하드 SLA가 아닙니다. Windows, Docker 또는 무료 데이터 소스가 호출 제한에 걸리는 경우 `12-15s`까지 더 올릴 수 있습니다.
> - 하드 SLA가 필요하다면 이후 버전에서 하위 프로세스 격리 실행으로 업그레이드하고 타임아웃 후 강제 종료하도록 하세요.

#### 시장 장 마감 리뷰 구조화 필드(Issue #1584)

시장 장 마감 리뷰는 기존 Markdown 리포트 및 이력 기록과의 호환성을 유지하면서 다음 선택적 구조화 필드를 새로 추가합니다(기존 소비자는 알 수 없는 필드를 무시하며, payload에 필드가 없으면 Web/이력/푸시 렌더링은 이전 버전과 완전히 같습니다).

- `summary`: 시장 온도(0-100; LLM이 제공하지 않으면 시장 신호등 점수로 대체), 시장 상태(약세 조정/횡보 분화/강세 확산/지수 강세지만 개별 종목 약세 등), 권장 비중(예: 0~30%), 핵심 결론 한 문장(전반적 상승/전반적 하락/대형주 지수 방어/성장주 급락/위험 선호 후퇴 등의 구조를 짚어 줌).
- `indices[].comment`: 지수 한 줄 평; 미국 주식은 대형 비중 종목의 견인/부담 식별을, A주는 대형주 지수 방어/성장주 급락/중소형주 확산 식별을 지원합니다. 지수 시세에는 과거 종가나 이동평균선 값이 없으므로 이동평균선 상태 필드는 제공하지 않습니다(시세 근거 없는 추론 표시를 피하기 위함이며, 이후 실제 이동평균선 계산을 연동한 뒤 표시할 예정). Prompt는 각 지수 시세 뒤에 내부 코드를 붙이고 부록에서 그대로 돌려주도록 요구합니다. 소비 측은 흔한 시세 기호 별칭(`^N225`, `000001.SH`, `^GSPC` 등)과 호환되며 이름 기반 폴백도 지원하고, 일치 결과가 유일하지 않으면 연결하지 않습니다.
- `breadth.divergence_diagnosis`: 상승/하락 종목 수, 상한가/하한가, 거래대금과 지수 구조를 결합한 시장 폭 및 분화 진단입니다. LLM이 제공하지 않으면 "지수 등락과 상승 종목 비율의 괴리"에 따라 결정론적으로 대체 조립하며, 시장 폭 데이터가 있을 때만 나타납니다. 지수 시세가 모두 없으면 대체 결과는 상승/하락 종목 수 결론만 서술하고 "仅基于涨跌家数统计、未与指数表现对比"(상승/하락 종목 수 통계에만 근거, 지수 성과와 비교하지 않음)를 명확히 표시하며, "시장 폭과 지수 일치"라는 결론은 내리지 않습니다.
- `style_rotation`: 성장/방어/자원/소비 등 스타일 전환 신호(`signal`)와 설명(`comment`).
- `catalysts[]`: 뉴스 촉매를 `direction`(bullish/bearish/neutral, 중국어/영어 입력 자동 정규화), `scope`(영향 범위), `persistence`(일회성/단기/중기), `digested`(시장에 이미 반영되었는지 여부)로 분류합니다. `title`이 없는 항목은 버리고 최대 8개까지 유지합니다.
- `next_day_plan`: 내일 관찰 목록(`watchlist`), 비중 조정 제안(`position_advice`) 및 무효화 조건(`invalidation`).
- `cross_market_note`(선택 P3): 다른 시장(미국/일본/한국)이 내일 흐름에 주는 종합 참고 텍스트; 어떤 외부 데이터 소스에 대한 새 의존성도 도입하지 않습니다.

구현 방식: 장 마감 리뷰 Prompt는 LLM이 리포트 끝에 ```json 구조화 부록을 하나 출력하도록 요구합니다. 백엔드는 이를 추출해 Markdown에서 떼어 낸 뒤 payload에 합치며, 파싱에 실패하거나 필드가 없으면 필드별로 null/생략으로 강등하고, 텍스트 필드에서는 짝이 맞지 않는 UTF-16 서로게이트 코드 포인트를 제거합니다(이력 스냅샷의 DB 기록 실패 방지). 장 마감 리뷰 생성은 절대 중단되지 않으며, 새로운 환경 설정 키도 추가하지 않습니다. Web 「시장 장 마감 리뷰」 화면은 위 필드를 선택적으로 렌더링합니다(필드가 없으면 이전 버전과 차이 없음).

### 기타 설정

| 변수명 | 설명 | 기본값 |
|--------|------|--------|
| `STOCK_LIST` | 관심 종목 코드(쉼표로 구분) | - |
| `ADMIN_AUTH_ENABLED` | Web 로그인: `true`로 설정하면 비밀번호 보호 활성화; 처음 접속할 때 웹페이지에서 초기 비밀번호를 설정하고, 「시스템 설정 > 비밀번호 변경」에서 바꿀 수 있음; 비밀번호를 잊었다면 `python -m src.auth reset_password` 실행. Web의 `.env` 백업 가져오기/내보내기는 이 스위치를 켠 경우에만 사용 가능(데스크톱 앱은 이 제한을 받지 않음). | `false` |
| `TRUST_X_FORWARDED_FOR` | 단일 계층의 신뢰할 수 있는 리버스 프록시 배포 시 `true`로 설정하면 `X-Forwarded-For`의 가장 오른쪽 값을 실제 클라이언트 IP로 사용(로그인 호출 제한 등에 사용); 공용망에 직접 연결할 때는 위조 방지를 위해 `false` 유지. 다단계 프록시/CDN 환경에서는 호출 제한 key가 엣지 프록시 IP로 퇴화할 수 있어 추가 검토 필요 | `false` |
| `MAX_WORKERS` | 동시 실행 스레드 수 | `3` |
| `PER_STOCK_TIMEOUT_SECONDS` | 일괄 분석 시 종목당 제한 시간(초). 종목당 제한 시간에 도달하면 분석을 취소하고 이후 결과는 버리며, 슬롯은 관련 작업 스레드가 종료된 뒤 재사용됩니다. `0`으로 설정하면 제한 해제 | `300` |
| `GUARD_ENABLED` | 선택적 [fastapi-guard](https://github.com/Guard-Core/fastapi-guard) 보안 미들웨어 활성화: IP별 호출 제한, IP 화이트/블랙리스트, 경로/쿼리 파라미터/요청 헤더 패턴 차단(`ssrf`를 제외한 모든 탐지 범주: 브라우저는 페이지 주소를 `Referer`로 보내는데, guard-core 4.4.0은 그 안의 localhost와 LAN 주소를 ssrf로 판정함), 스캐너 자동 차단. 로그인 실패 호출 제한을 대체하지 않고 함께 적용되며, 상태는 프로세스 메모리에 있어 Redis가 필요 없고, 수정 후에는 재시작해야 함. CORS는 여전히 기존 CORS 미들웨어가 처리(guard 바깥쪽에 위치하므로 429/403에도 CORS 헤더 포함). `fastapi-guard` 의존성 필요(`requirements.txt`에 포함되어 있으며, 설치되지 않은 상태에서 활성화하면 오류 발생) | `false` |
| `GUARD_RATE_LIMIT` / `GUARD_RATE_LIMIT_WINDOW` | IP당 윈도우(초) 내 최대 요청 수. 정적 리소스와 헬스 체크도 똑같이 계산되며, 콜드 캐시에서 WebUI 페이지 하나를 불러오면 약 14~34개의 요청이 발생 | `300` / `60` |
| `GUARD_WHITELIST` / `GUARD_BLACKLIST` | IP 화이트/블랙리스트(쉼표로 구분, CIDR 지원). 화이트리스트가 비어 있지 않으면 목록 밖의 IP는 모두 403; 목록 안의 IP는 호출 제한을 받지 않음 | 비어 있음 |
| `GUARD_TRUSTED_PROXIES` | `TRUST_X_FORWARDED_FOR=true`일 때만 적용: 신뢰할 수 있는 리버스 프록시 주소, 기본값은 로컬 루프백만. 이 주소에서 온 연결만 `X-Forwarded-For`의 가장 오른쪽 값을 신뢰하며, 다른 출처에서 위조한 해당 헤더는 무시됨(로그인 호출 제한의 `get_client_ip()`도 가장 오른쪽 값을 쓰지만 프록시 출처는 검증하지 않음); `TRUST_X_FORWARDED_FOR`가 `false`이면 항상 TCP 상대 주소를 사용. guard를 활성화하면 내장 시작 진입점(`main.py`, `server.py`, `webui.py`)은 Uvicorn이 같은 프록시 집합만 신뢰하도록 하고, `TRUST_X_FORWARDED_FOR=false`이면 Uvicorn의 프록시 헤더 처리를 끄므로 리버스 프록시 뒤에 배포할 때는 `TRUST_X_FORWARDED_FOR=true`로 설정하세요. guard를 활성화하고 `TRUST_X_FORWARDED_FOR=false`이면 Uvicorn의 프록시 헤더 처리가 꺼져 HTTPS 리버스 프록시 뒤에서 로그인 cookie에 `Secure` 플래그가 붙지 않으므로(`_cookie_params()`는 `request.url.scheme`을 읽음) HTTPS 프록시 뒤에서는 `TRUST_X_FORWARDED_FOR=true`로 설정하세요. `uvicorn` 명령으로 직접 시작할 때는 `FORWARDED_ALLOW_IPS`를 이 항목과 일치시키거나 `--no-proxy-headers`를 추가하세요. Docker에서 프록시가 루프백에 있지 않으면 프록시 주소를 입력해야 하며, 그렇지 않으면 모든 사용자가 같은 호출 제한 key를 공유하게 됨 | `127.0.0.1,::1` |
| `GUARD_SCAN_BODY` | 요청 본문도 함께 검사할지 여부(기본적으로 경로, 쿼리 파라미터, 요청 헤더만 검사) | `false` |
| `GUARD_PASSIVE_MODE` | 차단하지 않고 로그만 기록하여 먼저 관찰하기 쉽게 함 | `false` |
| `MARKET_REVIEW_ENABLED` | 시장 장 마감 리뷰 활성화 | `true` |
| `DAILY_MARKET_CONTEXT_ENABLED` | 당일 시장 환경 요약을 개별 종목 분석 Prompt에 주입하고, 고위험/퇴조 환경에서는 공격적인 매수 제안을 완화; 기본값 켜짐, `false`로 설정해도 시장 장 마감 리뷰는 계속 실행 가능 | `true` |
| `MARKET_REVIEW_REGION` | 시장 장 마감 리뷰 대상 지역: cn(A주), hk(홍콩 주식), us(미국 주식), jp(일본 주식), kr(한국 주식), tw(대만 주식), both(6개 시장 전체), 쉼표로 부분집합 지정 가능(예: cn,tw) | `cn` |
| `MARKET_REVIEW_COLOR_SCHEME` | 시장 장 마감 리뷰 지수 등락 색상: `green_up`=상승 초록/하락 빨강(기본값), `red_up`=상승 빨강/하락 초록 | `green_up` |
| `TRADING_DAY_CHECK_ENABLED` | 거래일 확인: 기본값 `true`, 비거래일에는 실행을 건너뜀; `false`로 설정하거나 `--force-run`을 사용하면 강제 실행(Issue #373) | `true` |
| `SCHEDULE_ENABLED` | 예약 작업 활성화 | `false` |
| `SCHEDULE_TIME` | 예약 실행 시각 | `18:00` |
| `SCHEDULE_TIMES` | 여러 예약 실행 시각, 쉼표로 구분; 비어 있으면 `SCHEDULE_TIME` 사용 | 비어 있음 |
| `DSA_RUNTIME_SCHEDULER_TIMEOUT_SECONDS` | Web/API runtime scheduler 1회 분석 하드 타임아웃(초, 최소 60초); 타임아웃되면 독립 분석 프로세스를 종료하며 후속 작업을 막지 않음 | `2700` |
| `DSA_TIMEOUT_PARTIAL_NOTIFY` | **기본값 켜짐(동작 변경)**: 하드 타임아웃 후 이미 DB에 저장된 개별 종목에 대해 「부분 완료」 알림을 발송; 이전에는 타임아웃 시 푸시하지 않았음. `false`이면 구조화된 `last_error`는 여전히 기록하지만 푸시하지 않음 | `true` |
| `LOG_DIR` | 로그 디렉터리 | `./logs` |
| `SAVE_CONTEXT_SNAPSHOT` | 분석 이력 `context_snapshot` 저장; `false`로 설정하면 새 이력에 enhanced_context, market_phase_summary, AnalysisContextPack overview 또는 진단 스냅샷을 저장하지 않지만, 해당 회차 Prompt의 저민감 요약은 끄지 않음 | `true` |

`PER_STOCK_TIMEOUT_SECONDS`는 CLI, 일일 GitHub Actions, 예약 분석 및 Bot 일괄 분석에 적용됩니다. Web과 데스크톱의 대화형 분석 요청은 API 분석 큐를 통해 단일 종목 작업을 직접 실행하며, 해당 큐의 실행 메커니즘을 사용합니다.

같은 프로세스 안에서 단일 종목 분석이 종목당 제한 시간에 도달하면, 작업 스레드와 진행 중인 호출이 종료된 뒤에야 슬롯을 재사용할 수 있으며, 다음 배치 분석도 이 제약을 받습니다. 사전 조회 데이터도 같은 타임아웃 상한을 사용하며, 모든 슬롯이 사용 중이면 사전 조회를 건너뜁니다. 이미 시작된 다른 종목은 각자 시간을 재며 정상적으로 완료될 수 있습니다. 남은 종목이 모두 대기 중이라면, 빈 슬롯을 기다리는 시간이 종목당 제한 시간에 도달했을 때 해당 종목을 건너뜁니다. 취소 시에는 이미 시작된 로컬 생성 명령을 정리하고, 진행 중이던 요청이 돌아오면 취소 상태를 다시 확인합니다. `0`으로 설정하면 일괄 타임아웃 격리를 끌 수 있습니다. 가격대, 뉴스 및 위험 요약 변경을 완전히 되돌리려면 관련 코드를 롤백해야 합니다.

Agent 도구, efinance 또는 펀더멘털 호출이 먼저 자체 제한 시간에 도달했더라도 개별 종목 분석이 제시간에 끝났다면 슬롯은 즉시 재사용할 수 있습니다. 진행 중인 요청은 서버가 응답하거나 네트워크 타임아웃이 날 때까지 계속 실행될 수 있습니다. 과거 리포트와 뉴스 기록은 데이터베이스 쓰기 잠금을 얻은 뒤, 커밋하기 전에 취소 상태를 다시 확인합니다.

타임아웃 격리를 활성화하면 LiteLLM 요청의 타임아웃 파라미터는 남은 종목당 제한 시간의 제약을 받으며, [Router의 동일 모델 배포 재시도](https://docs.litellm.ai/docs/routing)는 유지됩니다. 모델 전환과 파라미터 재시도는 먼저 마감 시간을 확인합니다. SDK 내부 재시도는 종목당 제한 시간 이후까지 계속될 수 있으며, 일괄 실행기는 늦게 도착한 결과를 버립니다.

GitHub Actions 일일 분석은 같은 이름의 Variable을 먼저 읽고, 그다음 Secret을 읽습니다. 어느 출처든 `0`이면 격리를 끌 수 있습니다.

---

## Docker 배포

Dockerfile은 멀티 스테이지 빌드를 사용하며, 프론트엔드는 이미지 빌드 시 자동으로 번들링되어 `static/`에 내장됩니다.
정적 리소스를 덮어쓰려면 로컬 `static/`을 컨테이너 내부의 `/app/static`에 마운트하면 됩니다.
실행 중인 `server` 컨테이너는 기본적으로 `/app/static`의 사전 빌드 산출물을 바로 재사용하며, 컨테이너 안에 `apps/dsa-web` 소스 디렉터리를 두거나 런타임에 `npm`을 설치할 필요가 없습니다. WebUI가 열리지 않으면 먼저 `/app/static/index.html`이 있는지 확인하세요.

현재 공식 이미지 배포 주소:

- GHCR: `ghcr.io/zhulinsen/daily_stock_analysis:<tag>`
- Docker Hub: `<DOCKERHUB_USERNAME>/daily_stock_analysis:<tag>`(배포자의 `DOCKERHUB_USERNAME` secret에 따라 결정되며, 공식 배포는 `zhulinsen/daily_stock_analysis`)

### 빠른 시작

```bash
# 1. 저장소 클론
git clone https://github.com/ZhuLinsen/daily_stock_analysis.git
cd daily_stock_analysis

# 2. 환경 변수 설정
cp .env.example .env
vim .env  # API Key와 설정 입력

# 3. 컨테이너 시작
docker-compose -f ./docker/docker-compose.yml up -d server     # Web 서비스 모드(권장, API와 WebUI 제공)
docker-compose -f ./docker/docker-compose.yml up -d analyzer   # 예약 작업 모드
docker-compose -f ./docker/docker-compose.yml up -d            # 두 모드를 동시에 시작

# 4. WebUI 접속
# http://localhost:8000

# 5. 로그 확인
docker-compose -f ./docker/docker-compose.yml logs -f server
```

기본 Compose는 서비스마다 `limits.memory: 1G`, `reservations.memory: 512M`을 설정합니다. `512M`은 가벼운 Web/API, 단일 종목, 낮은 동시성 환경에서만 권장하며 `MAX_WORKERS=1`로 설정해야 합니다. 일반적인 전체 분석에는 `1G`를 권장하며, `server + analyzer`를 동시에 시작하거나 여러 종목, 시장 장 마감 리뷰, 뉴스 확장, 이미지 리포트 또는 종목 스크리닝을 사용할 때는 `2G+`를 권장합니다. `512M`만 쓸 수 있다면 두 서비스를 동시에 시작하지 말고 무거운 기능을 줄이세요.

### 공식 이미지를 바로 받아 실행

대상 머신에 소스 코드를 둘 계획이 없다면 공식 이미지를 바로 받을 수 있습니다.

```bash
# Web/API 모드
docker pull zhulinsen/daily_stock_analysis:latest
docker run -d \
  --name dsa-server \
  --env-file .env \
  -p 8000:8000 \
  -v "$(pwd)/data:/app/data" \
  -v "$(pwd)/logs:/app/logs" \
  -v "$(pwd)/reports:/app/reports" \
  zhulinsen/daily_stock_analysis:latest \
  python main.py --serve-only --host 0.0.0.0 --port 8000

# 예약 작업 모드
docker run -d \
  --name dsa-analyzer \
  --env-file .env \
  -v "$(pwd)/data:/app/data" \
  -v "$(pwd)/logs:/app/logs" \
  -v "$(pwd)/reports:/app/reports" \
  zhulinsen/daily_stock_analysis:latest
```

버전을 고정하거나 롤백을 쉽게 하려면 `latest`를 구체적인 버전 tag(예: `v3.13.0`)로 바꾸세요.

### 실행 모드 설명

| 명령 | 설명 | 포트 |
|------|------|------|
| `docker-compose -f ./docker/docker-compose.yml up -d server` | Web 서비스 모드, API와 WebUI 제공 | 8000 |
| `docker-compose -f ./docker/docker-compose.yml up -d analyzer` | 예약 작업 모드, 매일 자동 실행 | - |
| `docker-compose -f ./docker/docker-compose.yml up -d` | 두 모드를 동시에 시작 | 8000 |

### Docker Compose 설정

`docker-compose.yml`은 YAML 앵커로 설정을 재사용합니다.

```yaml
version: '3.8'

x-common: &common
  build:
    context: ..
    dockerfile: docker/Dockerfile
  restart: unless-stopped
  env_file:
    - ../.env
  environment:
    - TZ=Asia/Shanghai
  volumes:
    - ../data:/app/data
    - ../logs:/app/logs
    - ../reports:/app/reports
    - ../strategies:/app/strategies:ro
  deploy:
    resources:
      limits:
        memory: 1G
      reservations:
        memory: 512M

services:
  # 예약 작업 모드
  analyzer:
    <<: *common
    container_name: stock-analyzer

  # FastAPI 모드
  server:
    <<: *common
    container_name: stock-server
    command: ["python", "main.py", "--serve-only", "--host", "0.0.0.0", "--port", "${API_PORT:-8000}"]
    ports:
      - "${API_PORT:-8000}:${API_PORT:-8000}"
```

### `.env`와 데이터 디렉터리 매핑 안내

`docker run`을 쓰든 Compose를 쓰든, 시작 시 환경 변수 주입과 런타임 파일 쓰기를 구분해야 합니다.

- 환경 변수 주입: `--env-file .env` 또는 Compose의 `env_file`
  역할: `.env`의 키-값을 컨테이너 시작 시 환경 변수로 Python 프로세스에 전달합니다.
- 런타임 설정 쓰기: 호스트의 `.env`를 단일 파일 bind mount로 컨테이너 내부의 `.env` 경로에 덮어쓰지 마세요. Docker는 단일 파일 마운트 대상을 mount point로 취급하므로, 설정 저장 시 `os.replace()` 원자적 갱신이 실패하며 `Device or resource busy`를 보고할 수 있고, 대체 쓰기도 권한 제한을 받을 수 있습니다.

기본 Compose와 `docker run` 예시는 `env_file` / `--env-file`로만 시작 설정을 주입하며, 호스트의 `.env` 단일 파일을 더 이상 컨테이너에 마운트하지 않습니다. WebUI 설정 페이지는 현재 활성 `.env` 파일에 일부 키가 없으면 시작 시 주입된 같은 이름의 환경 변수를 대체로 표시하여, Docker 사용자가 설정이 전혀 읽히지 않았다고 오해하지 않도록 합니다. 다만 "`.env` 내보내기"는 여전히 현재 활성 설정 파일의 내용만 내보냅니다.

WebUI에서 저장한 런타임 설정은 기본적으로 컨테이너 내부 설정 파일에 기록되며, 호스트의 `.env`에 역기록하는 것과는 다릅니다. 컨테이너를 삭제하거나 다시 만들면 여전히 시작 시 주입된 `.env`가 기준이 됩니다. 런타임 설정을 영구 저장하려면 쓰기 대상을 쓰기 가능한 데이터 볼륨에 두세요(예: `ENV_FILE=/app/data/runtime.env`로 `data` volume 안의 파일을 가리킴). `.env` 단일 파일 bind mount는 사용하지 마세요. 주의: 시작 시 `env_file`, `--env-file`, `docker run -e` 또는 Compose `environment:`에 같은 이름의 옛 값이 남아 있으면, 컨테이너를 재시작할 때 이 프로세스 환경 변수가 런타임 파일에 저장된 값을 여전히 덮어쓸 수 있습니다. WebUI 저장 값이 우선하도록 하려면 시작 환경의 같은 이름 재정의를 함께 수정하거나 제거하세요.

다음 디렉터리들을 함께 매핑하는 것을 권장합니다.

- `./data:/app/data`: 데이터베이스, 캐시 및 런타임 데이터
- `./logs:/app/logs`: 로그 출력
- `./reports:/app/reports`: 생성된 분석 리포트
- `./strategies:/app/strategies:ro`: 사용자 정의 전략 YAML(읽기 전용 마운트)

공식 Docker 이미지는 시작 시 `/app/data`, `/app/logs`, `/app/reports` 마운트 디렉터리를 자동으로 만들고 권한을 바로잡은 뒤, 컨테이너 내부의 non-root 사용자 `dsa`(UID/GID `1000:1000`)로 권한을 낮춰 애플리케이션을 실행합니다. 일반적인 Docker / Compose 배포에서는 호스트 디렉터리에 `chown`이나 `chmod`를 직접 할 필요가 없습니다.

`--user` 또는 Compose `user:`로 다른 실행 사용자를 지정했거나, 읽기 전용 마운트, rootless Docker, NFS 등 `chown`을 제한하는 스토리지 환경을 사용한다면 자동 수정이 동작하지 않을 수 있습니다. 이 경우 실제 실행 사용자가 `data`, `logs`, `reports`에 쓰기 권한을 갖도록 하거나 쓰기 가능한 볼륨을 사용하세요.

내장 정적 리소스를 덮어써야 한다면 추가로 다음을 마운트할 수 있습니다.

- `./static:/app/static:ro`

### 자주 쓰는 명령

```bash
# 실행 상태 확인
docker-compose -f ./docker/docker-compose.yml ps

# 로그 확인
docker-compose -f ./docker/docker-compose.yml logs -f server

# 서비스 중지
docker-compose -f ./docker/docker-compose.yml down

# 이미지 재빌드(코드 업데이트 후)
docker-compose -f ./docker/docker-compose.yml build --no-cache
docker-compose -f ./docker/docker-compose.yml up -d server
```

### 이미지 수동 빌드

```bash
docker build -f docker/Dockerfile -t stock-analysis .
docker run -d \
  --name dsa-server-local \
  --env-file .env \
  -p 8000:8000 \
  -v "$(pwd)/data:/app/data" \
  -v "$(pwd)/logs:/app/logs" \
  -v "$(pwd)/reports:/app/reports" \
  stock-analysis \
  python main.py --serve-only --host 0.0.0.0 --port 8000
```

---

## 로컬 실행 상세 설정

### 의존성 설치

```bash
# Python 3.10+ 권장
pip install -r requirements.txt

# 또는 conda 사용
conda create -n stock python=3.10
conda activate stock
pip install -r requirements.txt
```

Windows PowerShell이 아직 시스템 기본 코드 페이지를 사용한다면, 처음 의존성을 설치하거나 환경 검사를 실행하기 전에 UTF-8을 먼저 활성화해 서드파티 도구나 터미널 출력이 중국어 문자에서 실패하지 않도록 하는 것을 권장합니다.

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONIOENCODING='utf-8'
python -m pip install -r requirements.txt
python scripts/check_env.py --config
```

**스마트 가져오기 의존성**: `pypinyin`(종목명→코드 병음 매칭)과 `openpyxl`(Excel .xlsx 파싱)은 `requirements.txt`에 포함되어 있어, 위의 `pip install -r requirements.txt`를 실행하면 자동으로 설치됩니다. 스마트 가져오기(이미지/CSV/Excel/클립보드) 기능을 사용한다면 의존성이 제대로 설치되었는지 확인하세요. 없으면 `ModuleNotFoundError`가 발생할 수 있습니다.

### 명령줄 인자

```bash
python main.py                        # 전체 분석(개별 종목 + 시장 장 마감 리뷰)
python main.py --market-review        # 시장 장 마감 리뷰만
python main.py --no-market-review     # 개별 종목 분석만
python main.py --etf-rotation         # ETF 로테이션 신호 + 규칙 기반 백테스트(LLM 호출 안 함, docs/etf-rotation.md 참고)
python main.py --stocks 600519,300750 # 종목 지정
python main.py --portfolio futu       # Futu 실제 LONG 보통주 보유 포지션 사용(--stocks/STOCK_LIST 재정의)
python main.py --dry-run              # 데이터만 가져오고 AI 분석은 안 함
python main.py --no-notify            # 푸시 발송 안 함
python main.py --schedule             # 예약 작업 모드
python main.py --force-run            # 비거래일에도 강제 실행(Issue #373)
python main.py --debug                # 디버그 모드(상세 로그)
python main.py --workers 5            # 동시 실행 수 지정
```

> **`--doctor` 의미 안내**: `python main.py --doctor`와 `python main.py --doctor --json`은 오프라인 읽기 전용 마스킹 검사만 실행합니다(로그나 데이터베이스 파일에 쓰지 않음). 종료 코드 규약: `0`은 통과 또는 경고만 있음(예: 알림 채널 미설정은 경고로만 처리되며 막지 않음); `1`은 설정, LLM, 스토리지 쓰기 가능성 또는 반쯤 설정된 알림 채널 오류가 있음; `2`는 인자 오용(`--json`은 반드시 `--doctor`와 함께 사용해야 함).

### 지수 일회성 분석(Phase 1)

`--stocks` 일회성 진입점은 등록된 SH, SZ 및 CSI 지수에 대한 전체 분석을 지원합니다. 지수 대상은 `sh`/`sz` 접두사(예: `sh000016`) 또는 `.CSI` alias(예: `000300.CSI`, `930955.CSI`)로 명시적으로 지정하며, 접두사 없는 6자리 코드(예: `000016`)는 항상 주식으로 처리합니다.

```bash
# 上证50(SSE 50), 沪深300(CSI 300), 红利低波100(배당 저변동 100) 세 지수를 같은 배치로 분석
python main.py --stocks sh000016,000300.CSI,930955.CSI
# 지수와 일반 주식을 같은 배치로 분석(000016은 주식으로 실행)
python main.py --stocks sh000016,000016
# 지수 데이터만 가져오고 AI 분석은 실행하지 않음
python main.py --stocks sh000016 --dry-run
```

지수 대상은 Pipeline 안에서 `market=cn`으로 시장 단계, 일봉 대상 날짜, 이어받기 날짜, 이력 윈도우와 `DecisionSignal`을 일괄 처리하며, 매물대(칩 분포), 펀더멘털, 섹터 소속, 자금 흐름, 龙虎榜(일일 거래 상위 종목 공시)과 기업 이벤트 등 개별 종목 전용 모듈은 일괄적으로 건너뜁니다. 등록되지 않은 `.CSI` 입력(예: `930956.CSI`)은 어떤 시세 데이터 provider 요청보다도 먼저 명확히 거부됩니다. CLI `--stocks`와 Actions 일일 workflow는 등록되지 않은 대상이 포함된 배치 전체에 대해 이번 실행을 거부하며(같은 배치의 어떤 대상도 실행하지 않음), Web/API는 비동기 일괄 처리에서 해당 대상만 `rejected`로 들어가고 동기/단일 종목은 4xx를 반환합니다. 검색과 리포트는 레지스트리의 중국어 지수 이름을 사용하며 기계 코드를 붙이지 않습니다.

지수와 A주는 거래일 의미를 공유합니다. 거래일 확인을 활성화하면 등록된 지수(`sh`/`sz` 접두사 또는 `.CSI` alias)는 `market=cn`으로 A주 휴장 필터에 참여하므로 A주 휴장일에는 지수도 건너뜁니다. 시장을 여전히 식별할 수 없는 비지수 code는 기존 fail-open 동작을 유지합니다. `--force-run`으로 비거래일에도 강제 실행할 수 있습니다.

지수 실시간 시세는 별도의 고정 체인을 사용합니다: Tencent → Sina(新浪) → Eastmoney 단일 종목 API → TickFlow. SH/SZ 지수는 `sh000016`/`sz399001` 명시적 기호로 요청하며, CSI 지수는 Eastmoney 단일 종목 API만 제공합니다(`2.{code}` secid). 명시적 지수 식별 정보는 처음부터 끝까지 유지되며, 같은 코드의 주식 시세로 퇴화하지 않습니다.

### 지수 Web/API 진입점(Phase 2 PR1)

Web 자동 완성과 검색에서 등록된 지수를 허용합니다. 등록된 중국어 이름(예: `上证50`)이나 명시적 코드(`sh000016`, `930955.CSI`)를 검색하면 해당 지수 항목이 반환되며 분석을 제출할 수 있습니다. 인기 후보는 여전히 주식만 표시하며(`assetType=stock`) 지수는 포함하지 않습니다.

API `/analyze`는 명시적 지수 입력에 대해 구조화된 `AnalysisTarget`을 구성합니다. `sh000016`은 `asset_type=INDEX`, `canonical_id=sh000016`으로 큐에 들어가고, `930955.CSI`/`csi930955`는 `csi930955`로 수렴합니다. 지수와 같은 코드의 개별 종목(예: `sh000016`과 `000016`)은 독립적으로 중복 제거 및 스케줄링되며 서로 합쳐지지 않습니다. 등록되지 않은 CSI 입력(예: `930956.CSI`)은 비동기 단일 종목 또는 동기 모드에서 명확한 4xx를 반환하고, 비동기 일괄 처리에서는 해당 대상만 응답의 `rejected` 목록에 들어가며 같은 배치의 다른 대상은 정상적으로 큐에 들어갑니다. 중국어 이름 입력(예: `贵州茅台`(구이저우마오타이))은 여전히 기존 종목명 해석을 거치며 지수 판별로 들어가지 않습니다.

Bot `/analyze`는 등록된 지수의 명시적 코드(`sh000016`), CSI alias(`930955.CSI`) 및 등록된 중국어 이름(`上证50`)을 지원합니다. 지수는 registry canonical과 구조화된 `AnalysisTarget`으로 CLI/API와 같은 Pipeline에 들어갑니다. 등록되지 않은 CSI, 알 수 없는 이름 또는 모호한 등록 이름은 명확한 오류를 보고하며 작업을 제출하지 않습니다. 일반 A/HK/US 코드와 종목명은 계속 legacy code 경로를 따릅니다.

### 지수 GitHub Actions 진입점(Phase 2 PR3)

GitHub Actions 일일 workflow(`.github/workflows/00-daily-analysis.yml`)는 `STOCK_LIST` 설정의 명시적 지수 token을 개별 종목과 같은 배치로 분석합니다. `GITHUB_ACTIONS=true` 환경에서 `python main.py`를 인자 없이 실행할 때(`full` 및 `stocks-only` 모드; `market-only`는 개별 종목 목록을 거치지 않으므로 이 분류에 참여하지 않음), `STOCK_LIST`는 `--stocks`와 같은 판별 규칙에 따라 구조화된 target으로 분류됩니다. 명시적 지수 token(예: `sh000016`, `930955.CSI`)은 지수 경로로, 개별 종목 token은 기존 경로로 들어가며, 두 번째 Pipeline이나 기능 매트릭스를 새로 만들지 않습니다. 등록되지 않은 `.CSI` 대상이 포함되면 배치 전체에 대해 이번 실행을 거부합니다. 로컬의 인자 없는 기본 경로(`.env`/Docker의 `STOCK_LIST`)와 `--schedule`/`config.schedule_enabled` 예약 모드는 이 분류에 참여하지 않습니다. 로컬 `--stocks`는 분류에 참여하지만, 로컬의 인자 없는 기본 경로와 예약 모드는 `--stocks`를 거쳐 targets를 구성하지 않으므로 `STOCK_LIST`의 다른 실행 환경 의미는 바뀌지 않습니다.

> **Phase 2 경계**: `--schedule`, Bot `/ask`, Bot `/batch`에는 아직 지수 진입점이 열려 있지 않습니다. Web/API, Bot `/analyze`, 일회성 `--stocks` 및 GitHub Actions 일일 workflow는 지수를 지원합니다.

### 지수 관심 종목 설정

`STOCK_LIST`는 두 가지 진입점에서 아래 규칙에 따라 지수 대상을 섞어 넣을 수 있습니다: 일회성 `--stocks`와 GitHub Actions 일일 workflow(`GITHUB_ACTIONS=true`에서 인자 없이 실행하는 full/stocks-only 모드). 로컬 `.env` 또는 Docker의 인자 없는 기본 실행은 지수 분류에 참여하지 않으며 `STOCK_LIST`는 기존 주식 의미를 유지합니다. 로컬 `.env`/Docker에서 지수를 분석하려면 `--stocks`를 명시적으로 추가하거나(일회성 실행) GitHub Actions 진입점을 사용하세요. 분류 판단은 주식 해석보다 먼저 이루어집니다. 등록된 지수의 명시적 형태에 일치하면 `market=cn` 지수 Pipeline으로 실행하고, 일치하지 않으면 계속 주식 경로를 따릅니다(`.CSI` 접두사는 예외이며, 아래 거부 규칙 참고). 판단은 **정규화 이전에** 이루어지므로 반드시 명시적 코드 형태로 써야 하며, 접두사 없는 코드의 "자동 인식"에 의존하지 마세요.

**사용 가능한 등록 지수 코드 형태:**

| 지수 계열 | canonical(등록 식별자) | display / 동등한 명시적 표기 | 예시 |
|----------|----------------------|------------------------|------|
| 상하이(上证/中证 시리즈 SH 상장) | `sh` + 6자리 | `{code}.SH`(계열 간 alias도 있음, 예: `sz399300` → `sh000300`) | `sh000016`, `000016.SH`(上证50, SSE 50) |
| 선전(深证/国证 시리즈) | `sz` + 6자리 | `{code}.SZ` | `sz399006`, `399006.SZ`(创业板指, ChiNext 지수); `sz399365`, `399365.SZ`(国证粮食, 국증 식량) |
| 중증(CSI 코드 구간) | `csi` + 6자리 | `{code}.CSI` | `csi930606`, `930606.CSI`(中证钢铁, CSI 철강); `csi930955`, `930955.CSI`(红利低波100, 배당 저변동 100) |
| 미국 주식 지수 | CN 레지스트리에 들어가지 않음 | 접두사 없는 코드 그대로 | `NDX`(나스닥 100), `SPX`, `DJI` |

> 전체 목록은 `scripts/stock_index_seeds/index_registry.csv`를 기준으로 하며, 빌드 산출물 `apps/dsa-web/public/stocks.index.json`은 이 파일에서 생성됩니다(`python scripts/generate_index_from_csv.py --index-only`). SH/SZ 계열의 동등한 접미사 표기는 canonical과 동등합니다. `csi` 계열의 canonical은 `csi930606`, 동등한 명시적 표기는 `930606.CSI`입니다(둘 다 같은 지수로 수렴).

**규칙과 올바른/잘못된 예시:**

- **반드시 등록된 코드의 명시적 형태로 써야 합니다**(접두사 또는 거래소 접미사). 등록되지 않은 코드 구간은 쓸 수 없습니다(배치 전체가 거부되거나 주식으로 처리됨). 대소문자는 구분하지 않습니다: `930955.csi`, `CSI930955`는 `930955.CSI`와 동등하며, 같은 지수의 canonical과 명시적 alias/display는 동등합니다(`csi930606`과 `930606.CSI`, `sz399365`와 `399365.SZ`는 동등). 거래소 접미사를 잘못 쓰면(예: `399365.SH`) 바로 unsupported를 보고하며(해당 접미사는 그 기본 코드를 받지 않음), 접두사 없는 6자리 코드만 주식 경로로 떨어집니다.
- **등록되지 않은 `.CSI` 대상은 배치 전체 거부(`--stocks`와 GitHub Actions 진입점에 한함)**: 등록되지 않은 `.CSI`(예: `930956.CSI`, `930606.CSI` 이외의 CSI 구간)가 포함된 `--stocks` 또는 GitHub Actions 일일 workflow의 `STOCK_LIST`는 배치 전체에 대해 이번 실행을 거부하며, 어떤 대상도 실행하지 않습니다. 로컬 `.env`/Docker의 인자 없는 기본 경로는 지수 분류에 참여하지 않으므로 이런 배치 전체 거부가 없습니다. Web/API 비동기 일괄 처리는 해당 대상만 거부하고, 동기/단일 종목은 4xx를 반환합니다(아래 Web/API 지수 진입점 절의 rejected 목록 의미 참고). 거래소 접미사를 잘못 쓴 경우(예: `399365.SH`)도 마찬가지로 바로 unsupported를 보고합니다.
- **접두사 없는 코드는 자동으로 지수로 승격되지 않습니다**: 접두사 없는 `399365` / `930606` / `000016` 같은 6자리 코드는 모두 주식 경로로 처리하며(계약은 "접두사 없는 코드는 기본적으로 주식"을 유지), 모호성 안내만 기록합니다. 주의: SZ 계열 지수(예: `sz399365`)는 주식 canonical과 지수 canonical이 모두 `sz{code}` 접두사 형태이므로, 같은 코드의 접두사 없는 주식과 지수가 같은 저장 키 영역을 공유합니다. 섞어서 관심 종목으로 둘 때는 아래 canonical 격리 절의 합치기 의미에 유의하세요.
- **NDX 등 미국 주식 지수는 접두사 없는 코드 그대로 쓰는 것이 올바른 표기입니다**: 이들은 `us_index_mapping`의 미국 주식 지수 전용 라우팅을 타므로, CN 접두사/접미사(예: `NDX.US`, `usNDX`)를 **붙이지 마세요**. 붙이면 오히려 주식 경로로 떨어질 수 있습니다.
- **ETF(예: 159934 금 ETF, XOP)는 지수 레지스트리에 들어가지 않습니다**: ETF 의미는 주식 경로를 따르며, 같은 숫자로 시작하는 지수와는 무관합니다. 접두사 없는 코드를 그대로 쓰면 되며, 지수 접두사는 필요하지도 않고 지원하지도 않습니다.

**설정 예시(`STOCK_LIST`, 쉼표로 구분):**

```text
600519,sh000016,930606.CSI,sz399365,159934,NDX
```

위 예시는 개별 종목(600519 贵州茅台(구이저우마오타이)), 상하이 지수(sh000016), CSI 지수(930606.CSI), SZ 지수(sz399365), A주 ETF(159934, 주식 경로), 미국 주식 지수(NDX, 미국 주식 지수 라우팅)를 섞어 놓은 것입니다. 배치에 등록되지 않은 `.CSI`가 포함되면 배치 전체가 실행되지 않으므로, **각 지수를 레지스트리에서 먼저 확인한 뒤 설정하는 것을 권장합니다**.

### 지수와 개별 종목의 Dashboard canonical 격리(PR #2312)

등록된 지수는 lowercase canonical(`sh000016`/`sz399001`/`csi930955`)로 이력 저장소에 기록됩니다. 이력 필터, 코드별 삭제, 건수 집계와 개별 종목 바(stock-bar) 집계는 모두 parser 판별을 사용하므로, 지수 기록과 같은 코드의 접두사 없는 주식(예: `000016`)은 엄격히 격리되어 서로 합쳐지지 않습니다. 예외: SZ 계열 지수(예: `sz399365`)는 접두사 없는 주식 canonical과 지수 canonical이 모두 `sz{code}` 접두사 형태이므로(접두사 없는 `399365`를 주식으로 해석하면 canonical이 곧 `sz399365`), 둘은 본래 키를 공유합니다. 이 계열의 같은 코드 접두사 없는 주식과 지수 기록은 위 격리 범위에 들지 않으며, 섞어서 관심 종목으로 둘 때 같은 키로 합쳐집니다.

- **이력 후보**: 지수 조회(`sh000016`, `SH000016`, `000016.SH`, `sz399001`, `csi930955`, `930955.CSI` 등 명시적 형태)는 lowercase canonical, uppercase legacy canonical 및 명시적 alias의 기존 기록에 일치하지만, 같은 코드의 접두사 없는 주식 기록에는 **일치하지 않습니다**. 접두사 없는 코드 조회(`000016`/`930955`)도 지수 기록에 일치하지 않습니다. 주식 alias, 홍콩 주식 및 해외 시장의 기존 동등 매칭은 그대로 유지됩니다.
- **삭제와 건수 집계**: `DELETE /api/v1/history/by-code/{code}`와 이력 총건수는 지수 canonical에 대해 모든 명시적 형태를 수렴시킵니다. 기록이 없으면 여전히 `deleted=0`을 반환하며, 파괴적인 404를 도입하지 않습니다.
- **개별 종목 바**: 같은 지수의 `sh000016`/`SH000016`/`000016.SH` 옛 기록은 `/history/stocks`에서 한 행으로 합쳐지고 모든 명시적 형태를 함께 집계하며, 접두사 없는 `000016` 주식 행과는 나란히 존재하고 합쳐지지 않습니다. stock-bar 판별은 영구 저장된 `record.code`에서 오며, display code로부터 역추론하지 않습니다.
- **API `stock_code`는 canonical을 출력**: 이력 목록, 이력 상세 및 stock-bar는 등록된 지수(옛 uppercase/명시적 alias로 영구 저장된 기록, 예: `SZ399300`, `000300.CSI` 포함)에 대해 항상 parser canonical(`sh000300`/`csi930955`)을 출력하므로, 프론트엔드가 별칭에서 canonical을 추측할 필요가 없습니다.
- **작업 / SSE / API 메타데이터**: 작업 목록과 SSE 이벤트는 제출된 `analysis_target`에 대해 선택적 `asset_type`(`stock`/`index`)을 노출하며 다시 추측하지 않습니다. 이력 목록 항목과 stock-bar 항목에도 선택적 `asset_type`을 추가합니다. 이 필드를 모르는 옛 클라이언트는 그냥 무시하며, 선택 필드 추가는 기존 계약을 깨지 않습니다.
- **Web Dashboard 식별 키**: 작업/리포트/이력의 `assetType`을 우선하며, 백엔드가 parser canonical임을 보장한 코드는 **대소문자 접기**만 합니다(`SH000016`→`sh000016`). 접두사/접미사 정규식으로 canonical을 다시 추측하는 것은 **금지**합니다(그렇지 않으면 `000300.CSI`가 `csi000300`으로 잘못 추측되고 `sz399300`이 독립 canonical로 잘못 취급되어, 레지스트리가 유일한 판별 기준이라는 원칙을 어기게 됨). watchlist 원본 문자열에 유형이 없을 때만, 불러온 `stocks.index.json`에서 `assetType=index`인 행의 canonical/display/명시적 alias에 **정확히 일치**하는지로 판별합니다(먼저 normalize한 뒤 매칭하지 않고, 접두사 정규식으로 추측하지도 않음; 불러오는 동안에는 일괄 분석을 비활성화하며, 불러오기에 실패하거나 요청이 10초를 넘으면 기존 주식 의미로 fail-open). 행 선택, active task 및 완료 시 자동 선택은 모두 자산 유형별로 나뉘므로, 지수 행과 같은 코드의 주식 행 상태는 독립적이며, 완료 후에는 올바른 canonical 지수 리포트가 자동 선택됩니다.

### Futu 실제 보유 포지션을 분석 목록으로 사용

표준 소스 설치(`pip install -r requirements.txt`), 공식 Docker 이미지 및 Windows/macOS Desktop backend에는 고정된 `futu-api==10.8.6808`이 기본 포함되어 있습니다. 축소한 사용자 정의 Python 환경을 사용할 때만 [Futu OpenAPI SDK 설치 안내](https://openapi.futunn.com/futu-api-doc/en/intro/intro.html)에 따라 직접 추가 설치하면 됩니다. Futu OpenD를 시작하고 로그인한 뒤 다음을 실행합니다.

```bash
# 축소한 사용자 정의 환경에서만 다음 줄을 실행
pip install "futu-api==10.8.6808"
# 모든 표준 설치에서는 바로 실행 가능
python main.py --portfolio futu
```

`--portfolio futu`는 상태가 명확히 `ACTIVE`인 `REAL` 실제 증권 계좌만 읽으며, 매 분석 시작 전에 `refresh_cache=True`로 보유 포지션을 새로 고칩니다. 상태가 없거나 `N/A`, 알 수 없음 또는 `DISABLED`인 계좌는 모두 거부합니다. `FUTU_ACC_ID`를 설정하지 않으면 사용 가능한 모든 `NORMAL`(일반) 및 `MASTER`(주) 증권 계좌를 합치고 코드 기준으로 중복을 제거합니다. 설정하면 지정한 양의 정수 계좌 ID만 읽습니다. [Futu `get_acc_list` 계좌 역할 정의](https://openapi.futunn.com/futu-api-doc/trade/get-acc-list.html)에 따르면 `MASTER`는 주 계좌를 뜻하며 읽기 전용 속성이 아닙니다. 말레이시아 `IPO` 계좌는 이 기능의 보유 포지션 출처가 아니므로 건너뜁니다. 이 연동의 읽기 전용 경계는 조회 API만 호출한다는 데서 나옵니다.

보유 방향이 명확히 `LONG`이고, Futu 정적 유형이 `STOCK`이며, 수량이 0이 아닌 보통주 보유 포지션만 분석에 들어갑니다. `SHORT`, 방향 미상, 옵션, ETF, 워런트, 선물 등의 보유 포지션은 제외됩니다. Futu 보유 포지션 코드 변환은 상하이/선전 A주, 홍콩 주식, 미국 주식만 지원합니다. 상하이/선전 B주, 일본 주식 및 기타 Futu 시장의 보유 포지션은 로그에 코드를 나열하고 건너뛰며, 이는 수동 종목 목록의 기존 시장 지원 범위를 바꾸지 않습니다. 사용 가능한 계좌 ID가 유효하지 않거나, `LONG` 보유 수량이 유효하지 않거나, 0이 아닌 `LONG` 보유 코드가 유효하지 않거나, 정적 유형이 없거나 알 수 없거나, 확인된 보통주 코드를 현재 분석 형식으로 변환할 수 없으면, 보유 포지션 가져오기 전체가 명확히 실패하며 조용히 잘린 부분 결과를 반환하지 않습니다.

OpenD 기본 주소는 `127.0.0.1:11111`이며, `FUTU_OPEND_HOST` / `FUTU_OPEND_PORT`로 재정의할 수 있습니다. 고정된 `futu-api==10.8.6808`의 네트워크 계층은 IPv4 socket을 사용하므로 `FUTU_OPEND_HOST`에는 IPv4 주소나 IPv4로 해석되는 호스트명을 입력해야 하며, `::1` 같은 IPv6 주소는 지원하지 않습니다. Docker 컨테이너 안에서 `127.0.0.1`은 컨테이너 자신을 가리킵니다. OpenD가 호스트에서 실행 중이라면 macOS / Windows에서는 `FUTU_OPEND_HOST=host.docker.internal`로 설정할 수 있고, Linux에서는 먼저 컨테이너에 `host.docker.internal:host-gateway` 매핑을 추가한 뒤 이 호스트명을 사용해야 합니다. 다른 호스트로 연결하면 실제 계좌와 보유 포지션 정보가 전송됩니다. [Futu 공식 문서는 실거래 연결에 프로토콜 암호화를 설정하도록 권장합니다](https://openapi.futunn.com/futu-api-doc/en/ftapi/protocol.html). 이 기능은 프로세스 수준의 SDK 암호화 설정을 수정하지 않으므로, OpenD와 이 프로그램을 같은 머신에 두거나 신뢰할 수 있는 네트워크 / 로컬 포트 포워딩을 사용하는 것을 우선 권장합니다. `FUTU_SECURITY_FIRM`을 설정하지 않으면 Futu SDK 공식 `SecurityFirm.NONE` 자동 인식을 한 번만 사용하며, 여러 증권사를 열거하거나 일부 탐지가 실패한 뒤 결과를 조용히 이어 붙이지 않습니다. 증권사를 고정해야 한다면 이 변수를 명시적으로 설정하세요.

`--stocks`를 함께 전달하면 Futu 보유 포지션이 우선합니다. 예약 모드는 매 회차 실행 전에 실제 보유 포지션을 다시 읽으며, 시작 시점의 스냅샷을 재사용하지 않습니다. 조건에 맞는 Futu 보유 포지션이 없으면 이번 회차는 개별 종목 분석을 건너뛰며 `STOCK_LIST`로 폴백하지 않습니다. 활성화된 시장 장 마감 리뷰는 원래 설정대로 실행되고, 시장 장 마감 리뷰도 요청되지 않았다면 종목 인덱스를 새로 고치거나 분석 파이프라인을 구성하지 않으며, 활성화된 자동 백테스트는 여전히 독립 단계로 실행됩니다. 단일 CLI 실행은 SDK, OpenD, 계좌 탐색, 보유 포지션 읽기 또는 증권 분류 등 보유 포지션 해석 경계에서 실패했을 때만 0이 아닌 종료 코드를 반환합니다. 보유 포지션 해석에 성공한 뒤의 거래 캘린더, 분석 파이프라인 및 리포트 예외는 기존 분석 흐름의 기록 및 내결함성 의미를 그대로 따릅니다. 이미 시작된 서비스와 예약 스케줄링은 보유 포지션 가져오기 오류를 기록하고 계속 실행됩니다. 이 기능은 계좌와 보유 포지션만 읽으며 주문, 주문 정정, 주문 취소 또는 거래 잠금 해제를 실행하지 않습니다. 기존 분석 로그에는 이번 회차의 종목 코드가 기록되지만 계좌 ID, 보유 수량, 원가 또는 자금은 기록되지 않습니다. 실행 로그를 공유하기 전에는 필요에 따라 마스킹하세요.

---

## 예약 작업 설정

### GitHub Actions 예약 실행

`.github/workflows/00-daily-analysis.yml` 편집:

```yaml
schedule:
  # UTC 시간, 베이징 시간 = UTC + 8
  - cron: '0 10 * * 1-5'   # 월요일~금요일 18:00(베이징 시간)
```

자주 쓰는 시간 대조표:

| 베이징 시간 | UTC cron 표현식 |
|---------|----------------|
| 09:30 | `'30 1 * * 1-5'` |
| 12:00 | `'0 4 * * 1-5'` |
| 15:00 | `'0 7 * * 1-5'` |
| 18:00 | `'0 10 * * 1-5'` |
| 21:00 | `'0 13 * * 1-5'` |

#### GitHub Actions 비거래일 수동 실행(Issue #461 / #466)

`00-daily-analysis.yml`은 두 가지 제어 방식을 지원합니다.

- `TRADING_DAY_CHECK_ENABLED`: 저장소 수준 설정(`Settings → Secrets and variables → Actions`), 기본값 `true`
- `workflow_dispatch.force_run`: 수동 실행 시의 1회성 스위치, 기본값 `false`

권장 우선순위 이해:

| 설정 조합 | 비거래일 동작 |
|---------|-------------|
| `TRADING_DAY_CHECK_ENABLED=true` + `force_run=false` | 실행 건너뜀(기본 동작) |
| `TRADING_DAY_CHECK_ENABLED=true` + `force_run=true` | 이번에만 강제 실행 |
| `TRADING_DAY_CHECK_ENABLED=false` + `force_run=false` | 항상 실행(예약과 수동 모두 거래일을 확인하지 않음) |
| `TRADING_DAY_CHECK_ENABLED=false` + `force_run=true` | 항상 실행 |

수동 실행 절차:

1. `Actions → 每日股票分析 → Run workflow` 열기
2. `mode` 선택(`full` / `market-only` / `stocks-only`)
3. 당일이 비거래일인데도 실행하려면 `force_run`을 `true`로 설정
4. `Run workflow` 클릭

### 로컬 예약 작업

내장 예약 작업 스케줄러는 매일 지정한 시각(기본 18:00)에 분석을 실행하도록 지원합니다.

#### 명령줄 방식

```bash
# 예약 모드 시작(시작 시 즉시 한 번 실행하고, 이후 매일 18:00에 실행)
python main.py --schedule

# 예약 모드 시작(시작 시 실행하지 않고, 다음 예약 실행만 기다림)
python main.py --schedule --no-run-immediately
```

> 참고: 예약 모드는 실행될 때마다 그 직전에 현재 저장된 `STOCK_LIST`를 다시 읽습니다. `--stocks`를 함께 전달해도 이 인자가 이후 예약 실행의 종목 목록을 고정하지는 않습니다. 일시적으로 지정한 종목만 실행해야 한다면 예약이 아닌 1회 실행 명령을 사용하세요.
>
> `python main.py --schedule` 또는 이와 동등한 순수 CLI 스케줄링 모드로 시작한 뒤, WebUI에서 새 `SCHEDULE_TIME` / `SCHEDULE_TIMES`를 저장하면 다음 스케줄링 확인 시점에 daily jobs가 자동으로 다시 바인딩되므로 프로세스를 재시작할 필요가 없으며, 옛 실행 시각은 더 이상 유지되지 않습니다. `python main.py --serve --schedule`은 Web/API runtime scheduler가 예약 작업을 넘겨받으며, WebUI/API/Desktop 장기 실행 프로세스에서 `SCHEDULE_ENABLED`, `SCHEDULE_TIME` 또는 `SCHEDULE_TIMES`를 저장하면 현재 설정에 따라 runtime scheduler를 시작/중지하거나 다시 만듭니다. `python main.py --serve-only` 또는 Desktop을 재시작하면 활성화된 daily jobs는 자동으로 복구되지만, 서비스 시작 자체로 분석이 즉시 실행되지는 않습니다.
>
> Web/API runtime scheduler의 즉시 실행 진입점은 실행 중인 분석 작업이 없을 때만 요청을 받습니다. 이미 분석이 실행 중이면 대기열에 성공적으로 들어간 척하지 않고 사용 중 상태를 반환합니다.

#### 환경 변수 방식

환경 변수로도 예약 동작을 설정할 수 있습니다(Docker 또는 .env에 적합).

| 변수명 | 설명 | 기본값 | 예시 |
|--------|------|:-------:|:-----:|
| `SCHEDULE_ENABLED` | 예약 작업 활성화 여부 | `false` | `true` |
| `SCHEDULE_TIME` | 매일 실행 시각(HH:MM) | `18:00` | `09:30` |
| `SCHEDULE_TIMES` | 여러 개의 매일 실행 시각, 쉼표로 구분; 비어 있으면 `SCHEDULE_TIME` 사용 | 비어 있음 | `09:20,12:30,15:10,18:00` |
| `DSA_RUNTIME_SCHEDULER_TIMEOUT_SECONDS` | Web/API runtime scheduler 1회 분석 하드 타임아웃(초, 최소 60초) | `2700` | `3600` |
| `DSA_TIMEOUT_PARTIAL_NOTIFY` | **기본값 켜짐(동작 변경)**: 하드 타임아웃 후 이미 DB에 저장된 개별 종목의 부분 완료 알림을 푸시할지 여부; 이전에는 타임아웃 시 푸시하지 않았음 | `true` | `false` |
| `SCHEDULE_RUN_IMMEDIATELY` | 예약 모드 시작 시 즉시 한 번 실행할지 여부; 명시적으로 설정하지 않으면 `RUN_IMMEDIATELY`의 런타임 재정의 의미를 따름 | `true` | `false` |
| `SCHEDULE_STARTUP_DEDUP` | 예약 모드 시작 시 즉시 실행의 당일 중복 제거: 당일에 이미 성공했고 현재 분석 대상 목록을 포괄하는 전체 분석 기록이 있으면(날짜 + scope=full + 포괄 범위 부분집합 판정; 표시 파일은 `DATABASE_PATH`가 있는 디렉터리에 있으며 기본값은 `data/analysis_run_state.json`) 이번 시작 시 보충 실행을 건너뜀; 매일 예약 작업과 수동/API/GitHub Actions 실행은 절대 중복 제거하지 않음; 표시가 없거나 손상되었거나 schema를 알 수 없거나 포괄 범위가 부족하면 모두 실행을 허용(fail-open)하며, v1 옛 표시도 업그레이드를 위해 한 번 허용; 종목 목록 지문은 관찰용일 뿐 판정에 참여하지 않음; 시장 장 마감 리뷰 완료 여부는 기록만 하고 판정에 참여하지 않음 | `true` | `false` |
| `RUN_IMMEDIATELY` | 비예약 모드 시작 시 즉시 한 번 실행할지 여부; `SCHEDULE_RUN_IMMEDIATELY`를 명시적으로 설정하지 않았을 때의 legacy 폴백으로도 사용 | `true` | `false` |
| `TRADING_DAY_CHECK_ENABLED` | 거래일 확인: 비거래일에는 실행을 건너뜀; `false`로 설정하면 강제 실행 | `true` | `false` |

> 타임아웃 부분 완료 문제 해결: 알림 채널 이상은 warning(`Partial timeout notification failed`)만 기록하고 푸시를 건너뛰며, **예외를 던지지 않고** `status().running`을 **점유하지도 않습니다**(notify는 분석 잠금이 해제된 뒤 백그라운드 스레드에서 실행). DB 스캔 / `src.storage` 가져오기 실패도 마찬가지로 fail-open입니다. API에서는 여전히 baseline `timed out after Ns`로 보이거나, `completed=0`으로 보강될 수 있습니다(「실제로 DB에 저장된 것이 없음」과 구분할 수 없음). 운영 시에는 `Failed to collect completed analyses after timeout`, `Timeout partial delivery failed open`, `Partial timeout notification failed`를 검색하세요. 병합 후 첫 릴리스에서는 기본 활성화로 인한 알림 과다를 피하도록 알림량을 주시하세요. `DSA_TIMEOUT_PARTIAL_NOTIFY=false`로 설정하면 푸시를 끌 수 있습니다.

예를 들어 Docker에서는 다음과 같이 설정합니다.

```bash
# 시작 시 즉시 분석하지 않도록 설정
docker run -e SCHEDULE_ENABLED=true -e SCHEDULE_RUN_IMMEDIATELY=false ...
```

> 호환성 안내: 런타임에 `RUN_IMMEDIATELY`를 명시적으로 전달했지만 `SCHEDULE_RUN_IMMEDIATELY`를 따로 전달하지 않았다면, 내장 스케줄링 모드는 계속 전자를 상속하여 `.env`에 영구 저장된 `SCHEDULE_RUN_IMMEDIATELY` 옛 값에 역으로 덮어써지는 것을 막습니다.

> 호환성 안내(Issue #1815): `MARKET_REVIEW_REGION=cn|hk|us|jp|kr|tw|both`는 시장 장 마감 리뷰의 입력 집합만 확장합니다. JP/KR/TW는 장 마감 리뷰 컨텍스트에서만 소비되며 Market Light 경보를 열지 않습니다. 대만 주식 장 마감 리뷰는 기존 가권(加权)/장외(柜买) 지수와 뉴스 검색을 재사용합니다. 지수가 없으면 리포트와 공유 이미지에 명확히 공개하며, 이미지에는 모든 "데이터 경계" 장의 제한 사항이 유지되고 과거 리포트와 복합 시장에도 적용됩니다. 시장 폭, 3대 법인 자금 흐름, 거래대금 합계 또는 섹터 순위는 제공하지 않습니다. `both`는 이제 대만 주식을 포함하므로 요청 횟수와 소요 시간이 늘어납니다. 기존 5개 시장을 유지하려면 `cn,hk,us,jp,kr`로 설정하세요. 기존 설정은 자동으로 바뀌지 않으며 기본값은 여전히 `cn`입니다.
> - `src/config.py`, `src/core/config_registry.py`, `src/services/system_config_service.py`의 변경은 설정 의미 확장일 뿐이며, `provider`/`model`/`base_url`의 런타임 라우팅을 바꾸지 않고 provider/model/base URL 마이그레이션이나 정리 로직도 트리거하지 않습니다.
> - 이번에 실제로 제어되는 설정 항목: `MARKET_REVIEW_REGION`, `MARKET_REVIEW_COLOR_SCHEME`; `LITELLM_MODEL`, `AGENT_LITELLM_MODEL`, `LITELLM_FALLBACK_MODELS`, `VISION_MODEL`, `OPENAI_BASE_URL` 등의 옛 값은 원자적 upsert 의미를 유지하며, 다른 필드를 갱신할 때 조용히 비워지거나 덮어써지지 않습니다.
> - 검증 가능한 근거 요약: 공식 provider / Base URL / 모델 명명 출처는 [LLM 설정 가이드](LLM_CONFIG_GUIDE.md#자주-쓰는-공식-문서-출처프리셋-provider--base-url--모델-명명-확인용)를 따르며, 현재 런타임 의존성 범위는 `requirements.txt`의 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`을 따릅니다. 이번에는 설정 마이그레이션 스크립트나 정리 분기를 추가하지 않으며, 저장/가져오기는 여전히 이번에 제출한 키만 기록합니다. `tests/test_system_config_service.py::SystemConfigServiceTestCase::test_update_market_review_region_does_not_trigger_runtime_model_cleanup`은 `MARKET_REVIEW_REGION`만 저장할 때 `LITELLM_CONFIG`, `LLM_CHANNELS`, `LLM_OPENAI_*`, `LITELLM_MODEL`, `AGENT_LITELLM_MODEL`, `LITELLM_FALLBACK_MODELS`, `VISION_MODEL`, `OPENAI_*` 등의 옛 설정을 비우거나 바꾸지 않는지 검증합니다.
> - 옛 값 롤백 전략: 백업해 둔 `MARKET_REVIEW_REGION`과 설정 파일을 먼저 복원하면 이전 경계로 돌아갈 수 있으며, 제출하지 않은 모델/라우팅 키는 원래 값을 유지합니다. 필요하면 PR을 `revert`하고 `.env` 백업으로 롤백을 마무리하세요.
> - 롤백 가능한 경로: 커밋 이전 `.env` / 설정 백업의 `MARKET_REVIEW_REGION`과 관련 런타임 변수를 복원하거나, 이 PR을 바로 revert합니다.

#### 거래일 판단(Issue #373)

기본적으로 관심 종목의 시장(A주 / 홍콩 주식 / 미국 주식 / 일본 주식 / 한국 주식)과 `MARKET_REVIEW_REGION`을 기준으로 거래일인지 판단합니다.
- `exchange-calendars`로 A주 / 홍콩 주식 / 미국 주식 / 일본 주식 / 한국 주식 각각의 거래 캘린더(공휴일 포함)를 구분
- 여러 시장 종목이 섞여 있으면 각 종목은 해당 시장의 개장일에만 분석하고, 휴장인 종목은 당일 건너뜀
- 관련된 모든 시장이 비거래일이면 전체 실행을 건너뜀(pipeline을 시작하지 않고 푸시도 보내지 않음)
- 이어받기와 `--dry-run`의 "데이터 이미 존재" 판단은 같은 "최신 재사용 가능 거래일" 해석 로직을 공유하며, 더 이상 서버의 달력상 날짜를 직접 사용하지 않음
- `최신 재사용 가능 거래일`은 종목이 속한 시장의 현지 시간대로 해석: A주는 `Asia/Shanghai`, 홍콩 주식은 `Asia/Hong_Kong`, 미국 주식은 `America/New_York`, 일본 주식은 `Asia/Tokyo`, 한국 주식은 `Asia/Seoul` 사용
- 비거래일(주말 / 공휴일)에 실행하면 가장 최근 거래일로 거슬러 올라가 로컬 데이터를 확인하며, 해당 거래일 데이터가 이미 있으면 중복 수집을 건너뛰고, 없으면 계속 보충
- 거래일 장중 또는 장 마감 전에 실행하면 직전에 완료된 거래일을 재사용 대상으로 삼고, 거래일 장 마감 후에 실행하면 당일 데이터가 이미 있으면 바로 건너뛰고 없으면 계속 수집
- 재정의 방법: `TRADING_DAY_CHECK_ENABLED=false` 또는 명령줄 `--force-run`

#### 시장 단계 기준선(Issue #1386 P0)

P0는 내부 시장 단계 추론 기준선만 새로 추가하며, 기존 일일 장 마감 리포트, 거래일 건너뛰기, 이어받기, API, Web, Bot, Agent 또는 GitHub Actions의 기본 동작은 바꾸지 않습니다. 단계 추론은 이후 P1+의 컨텍스트 계약 준비에 쓰입니다. `exchange-calendars`가 설치되지 않았거나 캘린더에 이상이 있으면 단계는 `unknown`을 반환하지만, 기존 거래일 판단과 최신 재사용 가능 거래일 로직은 원래의 fail-open 동작을 유지합니다.

단계 열거형은 regular session 의미를 기준으로 합니다.

| 단계 | 의미 |
| --- | --- |
| `premarket` | 정규 거래 시간 개장 전; 장전 연장 시간 시세를 이미 가져왔다는 뜻은 아님 |
| `intraday` | 정규 거래 시간 중이며, 점심 휴장이나 장 마감 임박 윈도우가 아님 |
| `lunch_break` | 시장 캘린더가 제공하는 점심 휴장 윈도우; 점심 휴장이 없는 시장은 이 단계에 들어가지 않음 |
| `closing_auction` | 장 마감 임박 휴리스틱 윈도우: A주 3분, 홍콩 주식 10분, 미국 주식 5분, 대만 주식 5분(13:25–13:30); 거래소의 완전한 동시호가 제도를 뜻하지는 않음 |
| `postmarket` | 정규 거래 시간 장 마감 후; 장후 연장 시간 시세를 이미 가져왔다는 뜻은 아님 |
| `non_trading` | 현재 시장의 현지 날짜가 거래일이 아님 |
| `unknown` | 알 수 없는 시장, 캘린더 사용 불가 또는 캘린더 이상으로 단계를 신뢰성 있게 추론할 수 없음 |

현재 진입점 현황:

- 일반 개별 종목 분석, Agent 분석, Web 수동 분석, Bot `/analyze` / `/ask`, schedule, GitHub Actions는 여전히 기존 분석 경로와 장 마감 후 리뷰 기준을 따르며, P0 단계 기준선 때문에 Prompt나 출력 구조가 자동으로 바뀌지 않습니다.
- 시장 장 마감 리뷰는 여전히 `MARKET_REVIEW_REGION`과 거래일 필터에 따라 실행되며, 시장 단계 라벨을 소비하지 않습니다.
- 여러 시장이 섞인 관심 종목은 각 symbol의 자체 시장 기준으로 단계를 따로 추론해야 합니다. 통합 리포트에서 "여러 시장의 단계 불일치"를 표시하는 것은 P1+로 남겨 둡니다.

알려진 문제 기준선:

- 장중에 실행하면 리포트가 아직 마감되지 않은 당일 시세를 완전한 거래일 리뷰처럼 쓸 수 있습니다.
- 출력이 여전히 "현재 장중 다음 관찰 포인트"보다 "오늘 흐름 리뷰 / 내일 주목 포인트" 쪽으로 치우칠 수 있습니다.
- 실시간 시세 타임스탬프, 데이터 소스, 캐시 및 stale 상태가 아직 단계 컨텍스트에 통일되어 들어가지 않았습니다.
- 점심 휴장, 장 마감 임박, 비거래일 강제 실행 등의 상황은 아직 Prompt와 리포트 구조에서 명시적으로 표현되지 않습니다.

P0에서 하지 않는 것: pipeline / Agent / API / Web / Bot에 연결하지 않고, 리포트 schema를 수정하지 않으며, 경보 technical indicator의 partial bar 판단을 바꾸지 않고, 새 설정 항목도 추가하지 않습니다.

#### 런타임 시장 단계 컨텍스트(Issue #1386 P1a)

P1a는 일반 개별 종목 분석 pipeline, legacy Agent context 및 multi-agent `ctx.meta`에서 내부 `market_phase_context`를 구성해 전달합니다. 이 컨텍스트에는 시장, 단계, 시장 현지 날짜, 최신 재사용 가능 일봉 날짜, 거래일/개장/partial bar 3상태 표시, 개장·마감까지 남은 분의 best-effort 추정치, 그리고 `unknown_market`, `calendar_unavailable`, `calendar_error` 등의 강등 warning code가 포함됩니다.

P1a 자체는 Prompt 문구, API/Web/Bot 파라미터, 리포트 구조, history/task status의 안정 metadata 또는 quote freshness/data quality 의미를 바꾸지 않습니다. 일반 분석 history snapshot과 Agent history snapshot에서는 이 런타임 필드를 제거합니다. 영구 저장 가능한 metadata와 작업 상태 표시 계약은 이후 P1b에서 정의합니다.

#### 시장 단계 저민감 Metadata(Issue #1386 P1b)

P1b는 P1a의 runtime `market_phase_context`를 안정적이고 저민감이며 공개 가능한 `market_phase_summary`로 투영하여 `analysis_history.context_snapshot` 최상위에 기록합니다. 이력 상세, 동기 분석 응답 및 completed `/api/v1/analysis/status/{task_id}`는 모두 `report.meta.market_phase_summary`로 같은 시장 단계 메타 정보를 반환합니다. completed 작업 상태는 `TaskStatus` 최상위 필드를 새로 추가하지 않고, `status.result.report.meta.market_phase_summary`를 통해 간접적으로만 노출합니다.

`market_phase_summary`에는 시장, 단계, 시장 현지 시각, session date, effective daily-bar date, 거래일/개장/partial-bar 표시, 개장·마감까지 남은 분, 실행 출처, 분석 의도와 warning code만 포함됩니다. 전체 `market_phase_context`를 노출하지 않으며, quote freshness, fallback, stale 또는 data_quality scoring 필드도 넣지 않습니다. `report.details.analysis_context_pack_overview`는 여전히 #1389의 입력 데이터 블록 품질 요약을 나타냅니다. API가 반환하는 `details.context_snapshot`에서는 최상위 `market_phase_summary`와 `analysis_context_pack_overview`를 제거하여 raw snapshot이 이 안정적인 공개 필드를 중복 표시하지 않게 합니다. `SAVE_CONTEXT_SNAPSHOT=false`이면 `analysis_history.context_snapshot` 전체를 영구 저장하지 않으며, summary가 없는 옛 이력 기록은 필드가 비어 있어도 리포트는 정상적으로 반환됩니다.

P1b는 Prompt를 바꾸지 않고, `analysis_phase` 요청 파라미터를 추가하지 않으며, Web 단계 라벨이나 페이지 표시를 하지 않고, pending/processing TaskPanel, SSE 진행 중 이벤트, Bot, 알림, `market_review` 또는 P3 장중 데이터 품질 필드도 다루지 않습니다.

#### 시장 단계 Prompt 주입(Issue #1386 P2-min)

P2-min부터 `market_phase_context`를 얻은 분석 경로에서 런타임 시장 단계를 LLM이 읽을 수 있는 Prompt 블록으로 렌더링합니다. 일반 분석, single Agent 및 multi-agent는 Prompt에서 현재 단계, 시장 현지 시각, 최신 재사용 가능 완전 일봉 날짜, 그리고 최소 단계 제약을 보게 됩니다. 장전에는 "오늘 흐름이 이미 발생했다"고 서술해서는 안 되고, 장중 / 점심 휴장 / 장 마감 임박에는 마지막 일봉이 미완성일 수 있음을 밝혀야 하며, 장 마감 후에는 완전한 거래일 리뷰 의미를 유지하고, 비거래일이나 알 수 없는 단계에서는 보수적인 표현을 유지합니다.

P2-min은 여전히 API/Web/Bot 파라미터를 추가하지 않고, history/task status/report metadata에 기록하지 않으며, 리포트 JSON schema를 바꾸지 않고, 완전한 quote freshness, fallback, stale 또는 data_quality 계약도 도입하지 않습니다. Bot/API가 Agent에 직접 연결되어 P1a pipeline을 거쳐 `market_phase_context`를 만들지 않았다면 기존 동작을 유지합니다. 진입점 전달과 가시적 표시는 이후 P4+로 남겨 둡니다.

#### 장중 데이터 패키지와 실시간 품질 관리(Issue #1386 P3)

P3는 일반 분석 주 경로에서 사용하는 실시간 시세 품질 메타데이터를 보완하지만, 여전히 `analysis_phase` 파라미터를 추가하지 않고, API/Web/Bot 단계 진입점을 바꾸지 않으며, 리포트 JSON schema를 바꾸지 않고, #1389 P5의 데이터 품질 점수나 모델 신뢰도 제한도 하지 않습니다. 실시간 quote에는 `fetched_at`, `provider_timestamp`, `is_stale`, `stale_seconds`, `fallback_from`이 붙습니다. 이 중 `fetched_at`은 시스템이 가져온 시각이고, `provider_timestamp`는 provider가 실제로 시세 시각을 제공할 때만 채웁니다. provider 시각이 없으면 fresh로 위조하지 않으며, `stale_seconds`와 `is_stale`은 빈 값으로 둡니다.

소스 전체 fallback의 의미는 다음과 같이 고정됩니다. `source`는 실제로 성공한 데이터 소스 token을 유지하고, `fallback_from`은 이번 회차에 실패한 가장 높은 우선순위의 소스 전체 token을 기록합니다. 최우선 소스가 성공한 뒤 후속 소스에서 필드만 보충한 경우에는 `fallback_from`을 쓰지 않습니다. `AnalysisContextBuilder`는 이런 상위 artifact만 매핑하며, 데이터를 다시 가져오거나 품질 점수를 매기지 않습니다. quote block 상태는 `STALE > FALLBACK > AVAILABLE` 순으로 병합됩니다. 장중 실시간 가격이 `today`를 덮어쓰면 `is_partial_bar`, `is_estimated`, `estimated_fields`, `realtime_source`와 quote 메타데이터를 표시합니다. `daily_bars` block은 여전히 storage의 완전한 일봉 윈도우를 나타내며, partial/estimated는 technical block에만 들어갑니다. freshness scoring, 장중 cache TTL 단계화, Agent 도구 수준 재사용 및 API/Web 표시는 이후 단계로 남겨 둡니다.

장중(점심 휴장, 장 마감 임박 포함)과 장 마감 후에 실시간 시세로 `today`를 덮어쓸 때, 과거 `today`가 현재 거래일보다 이르고 호가에 해석 가능한 시세 거래일이나 provider 타임스탬프가 있어 현재 거래일에 들어섰음을 확인할 수 있으면, 먼저 과거 `today`를 `yesterday`로 복사한 뒤 시가 폴백, 등락률, 거래량 비율과 시세 스냅샷을 계산합니다. 장전, 비거래일, 단계 컨텍스트가 없거나 당일 일봉이 이미 저장된 경우에는 원래의 `yesterday`를 유지합니다. 시세 날짜가 없거나 해석할 수 없는 호가(홍콩 주식 캐시 호가 포함)도 원래 기준을 유지합니다. `fetched_at`은 시스템이 가져온 시각일 뿐이며, 가격, 전일 종가 또는 OHLC의 차이로는 호가가 현재 거래일에 속한다는 것을 증명할 수 없습니다.

시세 날짜는 현재 거래일과 정확히 일치해야 하며, 미래 날짜와 형식이 잘못된 타임스탬프는 기준 이동을 트리거하지 않습니다. Yahoo 일봉의 `quote_date`는 거래일만 나타내며, 만료 시간을 계산하기 위한 `provider_timestamp`로 쓰지 않습니다. 실시간 시세는 수정되지 않은 가격을 사용합니다.

#### 분석 단계 진입점과 작업 큐 전달(Issue #1386 P4a)

P4a는 `analysis_phase=auto|premarket|intraday|postmarket` 요청 파라미터를 새로 추가하며, 기본값은 `auto`이고 API 호출자가 이번 분석 단계를 명시적으로 재정의하는 데 사용합니다. 이 파라미터는 현재 `POST /api/v1/analysis/analyze`, 비동기 작업 큐, `AnalysisService`, 일반 분석 pipeline 및 시장 단계 컨텍스트에 연결되어 있습니다. Web 프론트엔드 타입과 API mapper도 이 필드를 받지만 페이지 selector는 추가하지 않으며, Bot, schedule, GitHub Actions 및 DB migration도 이번 단계의 범위가 아닙니다.

`analysis_phase`는 요청 재정의 값이며, 최종 리포트 단계는 여전히 `report.meta.market_phase_summary.phase`를 기준으로 합니다. 비동기 accepted response, 메모리 내 작업 status, 작업 목록과 SSE payload는 요청 단계를 그대로 되돌려 줍니다. 이력 DB fallback은 영구 저장 필드를 추가하지 않으므로 옛 기록은 여전히 비어 있을 수 있습니다. 같은 종목에 다른 phase로 요청해도 같은 종목 작업으로 중복 제거하여 동시 중복 분석을 막습니다.

내부 단계 컨텍스트 구성은 여전히 옛 파라미터 `analysis_intent`와 호환됩니다. `analysis_phase`가 `auto`로 유지될 때만 `auto`가 아닌 `analysis_intent`가 이번 요청 단계로 정규화됩니다. 외부 호출자는 `analysis_phase`를 우선 사용해야 합니다.

`auto`는 기존 거래 캘린더 추론을 유지합니다. `auto`가 아니면 phase만 재정의하고 `is_trading_day`, `is_market_open_now`, `is_partial_bar`, `minutes_to_open`, `minutes_to_close`를 다시 계산합니다. 재정의는 실제 `market_local_time`이나 `effective_daily_bar_date`를 바꾸지 않습니다. 현재 날짜가 거래일이 아니거나 캘린더가 해당 session을 지원하지 않으면 분 필드는 비어 있을 수 있습니다.

#### Web 단계 라벨 표시(Issue #1386 P4b)

P4b는 Web에서 단계 가시성을 보완하지만 단계 재정의 selector는 추가하지 않습니다. 진행 중인 작업 패널은 P4a가 되돌려 준 요청 단계 `analysis_phase`만 표시하며, 그중 `auto`는 "자동 단계"(自动阶段)로 명확히 표시해 최종 추론 단계로 가장하지 않습니다. 최종 리포트 페이지는 `report.meta.market_phase_summary.phase`로 실제 시장 단계 라벨을 표시하며, `is_partial_bar=true`이면 "일봉 미완성"(日线未完成)을 안내합니다.

데이터 품질 요약은 계속 `report.details.analysis_context_pack_overview.data_quality`와 기존 `AnalysisContextSummary`를 재사용합니다. Web은 같은 리포트 상세 페이지에 단계 라벨을 표시하고 저민감 데이터 품질 요약을 계속 재사용하며, 전체 `AnalysisContextPack`, Prompt summary, raw payload 또는 이미 제거된 snapshot 내부 필드는 노출하지 않습니다. 이력 목록, Bot, schedule, GitHub Actions, Desktop, 알림 요약 및 고급 단계 재정의 진입점은 여전히 후속 작업입니다.

#### AnalysisContextPack Prompt 요약(Issue #1389 P3)

P3는 일반 분석과 Agent 초기 컨텍스트에 `AnalysisContextPack` 저민감 요약을 연결합니다. Pipeline은 이미 가져온 시세, 일봉, 추세, 매물대, 펀더멘털, 뉴스 및 시장 단계 artifacts로 pack을 조립한 뒤 `analysis_context_pack_summary`를 Prompt에 삽입합니다. 새로 추가된 이 pack 요약 블록에서 LLM은 subject, 버전, 각 데이터 블록의 상태/출처/warning/missing reason과 뉴스 결과 수만 보며, 이 블록을 통해 전체 `news.content`, `trend_result`, 매물대 또는 펀더멘털 원본 payload를 보지는 않습니다. 기존 `news_context`, Agent pre-fetched JSON 및 `enhanced_context` 원본 데이터 채널은 P3 이전 동작을 유지하며, 이 요약이 이를 대체하거나 마스킹하지 않습니다.

P3 당시에는 API/Web/Bot 파라미터를 추가하지 않았고, history/task status/report metadata에 기록하지 않았으며, 리포트 JSON schema를 바꾸지 않았고, 전체 pack을 이력, 알림 또는 Web에 노출하지도 않았습니다. Agent 도구 수준의 pack 데이터 재사용과 P5 데이터 품질 점수는 이후 단계로 남겨 둡니다.

#### Multi-Agent 의사결정 의견 차이 요약 입력(Issue #1904 P1 plumbing)

Multi-agent는 `DecisionAgent`에 들어가기 전에 내부 저민감 `agent_disagreement_summary`를 구성합니다. 이는 앞선 Agent opinion의 방향 차이, 위험 override 근거, 위험 override가 현재 `AGENT_RISK_OVERRIDE` 설정으로 활성화되는지 여부, 그리고 비핵심 단계 강등 정보를 알려 주는 데 쓰입니다. 이 요약에는 agent name, signal, confidence, conflict type, decision path hint, 저민감 risk control 상태와 degraded stage marker만 포함되며, reasoning, raw_data, 원본 오류 텍스트, token 또는 비공개 payload는 포함되지 않습니다.

이 기능은 현재 `DecisionAgent`의 내부 Prompt 입력 파이프라인일 뿐입니다. 요약은 런타임 `ctx.meta`에 기록되며, Agent pre-fetched data에 들어가지 않고, public API, Web/Desktop 표시, history/task status/report metadata, dashboard schema 또는 최종 설명 필드를 추가하지 않습니다. `risk_level=high`는 위험 근거로만 쓰이며 단독으로 override를 트리거하지 않습니다. summary와 최종 `_apply_risk_override()`는 같은 override 판단을 재사용하며 `AGENT_RISK_OVERRIDE=false`를 존중합니다. 비핵심 강등 단계는 orchestrator의 `intel`, `risk` 및 specialist/skill agent 강등 계약을 따르므로, 단일 방향 의견을 multi-agent 합의로 잘못 서술하지 않습니다. #1904의 사용자에게 보이는 최종 설명 출력은 여전히 후속 단계에 속합니다.

`AgentResult.runtime_facts`는 내부 선택 필드로, 이번 Orchestrator 실행에서 이미 수집한 기본 Agent 의견, degradation event, Pipeline termination 및 실제 risk application을 저장합니다. degradation event는 `DURING_STAGE`로 stage 자체의 실패를 구분하고, `BEFORE_STAGE`로 해당 stage가 Pipeline deadline 또는 budget guard 때문에 시작되지 않았음을 나타냅니다. stage가 완료된 뒤 deadline check가 트리거되면 해당 stage를 timeout degradation으로 기록하지 않습니다. `pipeline_termination.last_completed_stage`는 `AgentRunStats.stage_results`에서 마지막으로 실제 `COMPLETED`된 결과에서 가져오며, 비어 있을 수도 있습니다.

구조화된 Orchestrator dashboard는 input preparation, 1회 risk application, post-risk finalization 순서로 처리됩니다. post-risk finalization은 top-level decision/operation advice, core signal/position advice, battle-plan position strategy, 그리고 DecisionAgent signal/canonical payload를 갱신합니다. 이번 단계에서는 dashboard의 다른 자유 텍스트에 있는 방향성 표현을 처리하지 않습니다. runtime facts와 post-risk Agent dashboard도 Pipeline-final decision을 뜻하지 않으며, 공개 explanation 필드를 생성하지 않습니다.

Multi-Agent 결과가 `StockAnalysisPipeline`에 들어가면 구조 및 자금 흐름, 시장 단계와 daily-market context 처리를 이어서 완료합니다. 시스템은 공개 동작을 바꿀 수 있는 각 단계 뒤에 DecisionSignal builder와 같은 해석 진입점으로 8상태 action을 새로 고치고, 실행 순서대로 실제 `from_action` / `to_action` 전환을 기록합니다. 조정 체인의 시작점, 각 중간 동작과 최종 동작이 모두 공유 규칙으로 유일하게 해석될 때만, 시스템은 `AgentResult.runtime_facts`를 바탕으로 선택적 `dashboard.agent_disagreement_explanation`을 결정론적으로 생성합니다. 이 필드는 `pipeline_start_action`을 조정 체인의 시작점으로, `final_action`을 유일한 권위 있는 최종 결론으로 삼습니다. `final_action`은 리포트 `action`, 이력 기록 action 및 `DecisionSignal.action`과 일치합니다. 3상태 `decision_type`은 더 이상 explanation의 최종 결론으로 쓰이지 않으며, `risk_control.post_risk_signal`은 Agent 리스크 관리 단계의 통계적 배경 사실로만 유지됩니다.

모델이 반환한 최상위 또는 중첩된 같은 이름의 explanation은 공유 Agent dashboard 해석 경계에서 삭제되며, 최종 필드는 Pipeline만 구성합니다. 유효하지 않은 Agent signal은 기존 전략 의견 유효성 규칙에 따라 runtime facts와 공개 의견 차이 통계에서 제외되며, 조용히 `hold`로 변환되지 않습니다. 자유 텍스트를 8상태 action으로 유일하게 해석할 수 없으면 공유 resolver는 fail-closed를 유지합니다. 리포트와 이력 기록은 `action=None`을 유지하고, explanation을 생성하지 않으며, DecisionSignal도 만들지 않습니다. Pipeline은 `decision_type`으로 임의로 값을 채우지 않습니다. 이 필드는 canonical action이 있을 때 dashboard와 함께 영구 저장되며, DecisionSignal 추출 전에 완성됩니다. 옛 리포트, single Agent/비 Agent 경로 및 `runtime_facts`가 없는 호환 호출에는 이 필드가 필요하지 않습니다. 이번 단계에서는 Web/Desktop 전용 표시, 전체 trace 또는 P2-P4의 가중치 및 감사 기능을 추가하지 않습니다.

##### AGENT_DEBATE_ENABLED

`AGENT_DEBATE_ENABLED`의 기본값은 `false`이며, `true`로 설정해도 `AGENT_ARCH=multi`일 때만 적용됩니다. 앞선 전략 의견에서 매수/매도 의견 차이가 나타나거나, 매수/강력 매수 의견의 신뢰도가 0.75에 도달하면, 의사결정 Agent는 출처 인용이 붙은 매수/매도 근거 대조표를 받습니다. 리스크 관리 의견은 따로 나열됩니다. 트리거되면 `quick`과 `standard`는 의사결정 전에 위험 Agent를 실행하고, `full`과 `specialist`는 기존 위험 단계를 사용합니다. 이 설정을 활성화하면 `specialist`는 전략 평가 이후에 위험 단계를 실행해 전략 의견을 반영합니다. 실행 결과에는 트리거 원인과 리스크 관리 완료 상태가 기록됩니다. 필수 검토 결과는 반드시 `veto_buy`와 `signal_adjustment`를 명확히 제시해야 합니다. 검토가 실패하거나 결과가 불완전하거나 실행 예산 때문에 건너뛰면 매수를 보류하며, 리포트의 포지션 제안과 장중 관찰 조건도 그에 맞게 갱신됩니다. 검토 완료 후의 리스크 관리 거부권은 `AGENT_RISK_OVERRIDE`가 제어하며, 리포트, 종목 질의 답변 및 세션 이력에 모두 적용됩니다.

#### AnalysisContextPack 저민감 가시성(Issue #1389 P4)

P4는 `report.details.analysis_context_pack_overview`를 새로 추가합니다. 이력 상세와 completed `/api/v1/analysis/status/{task_id}`는 영구 저장된 `context_snapshot`에서 같은 저민감 overview를 반환합니다. 동기 분석 응답도 이번에 DB에 저장된 `analysis_history.context_snapshot`을 읽어 overview를 추출하므로, `SAVE_CONTEXT_SNAPSHOT=false`이면 새 기록에서 이 필드가 반환된다고 보장하지 않습니다. Web 리포트 페이지는 "전략 가격대"(策略点位)와 "뉴스"(资讯) 뒤에 기본적으로 접힌 데이터 블록 요약을 표시합니다. 접힌 헤더에는 사용 가능 수, 누락 수, 0이 아닌 기타 상태 건수와 실행 출처를 표시하고, 펼치면 데이터 블록 상태, 출처, warning, missing reason, 상태별 건수와 뉴스 결과 수를 표시합니다. API가 반환하는 `details.context_snapshot`에서는 최상위 `analysis_context_pack_overview`를 제거하여 투명성 패널이 raw snapshot을 중복 표시하지 않게 합니다.

이 overview에는 전체 pack, `analysis_context_pack_summary` Prompt 문자열, `items.value`, 뉴스 본문, `trend_result`, 매물대 또는 펀더멘털 원본 payload가 포함되지 않습니다. `SAVE_CONTEXT_SNAPSHOT=false`이면 `analysis_history.context_snapshot` 전체를 영구 저장하지 않으므로 새 이력 기록에서 overview를 읽지 않습니다. overview가 없는 옛 이력 기록은 필드가 비어 있어도 리포트는 정상적으로 반환됩니다. 이번 단계에서는 pending/processing TaskPanel, SSE 진행 중 이벤트, 알림 요약, Bot/Desktop 전용 표시, `market_review` overview 또는 데이터 품질 점수를 다루지 않습니다.

#### AnalysisContextPack 데이터 품질 점수와 Prompt 데이터 제한(Issue #1389 P5)

P5는 `PACK_VERSION = "1.0"`을 수정하지 않고, 데이터 소스를 추가하지 않으며, 리포트 JSON schema를 바꾸지 않는다는 전제에서 `AnalysisContextPack`에 가벼운 데이터 품질 점수와 모델이 읽을 수 있는 데이터 제한 블록을 추가합니다. `ContextFieldStatus`에는 `fetch_failed`가 새로 추가되며, 이는 필드나 데이터 블록의 이번 수집이 명확히 실패했음만 나타냅니다. 첫 버전에서는 `fundamental_context.status == "failed"`만 `fetch_failed`로 매핑하며, 빈 뉴스, 검색 미설정, 실시간 quote 없음 또는 chip 누락은 여전히 기존 `missing` / `not_supported`로 처리합니다.

`DataQuality`에는 이제 `overall_score`, `level`, `block_scores`, `limitations`가 포함되며, 기존 `warnings` / `metadata`도 유지됩니다. 점수는 `quote`, `daily_bars`, `technical`, `news`, `fundamentals`, `chip` 6개 블록을 고정적으로 포괄하며, 보조 블록이 없다고 해서 재정규화하지 않습니다. 핵심 블록이 강등되면 Prompt의 "데이터 제한" 블록에서 모델에게 높은 신뢰도를 출력하지 말라고 요구하며, 보조 블록 누락은 해당 분석 단락만 제한할 뿐 호재나 악재로 해석되어서는 안 됩니다. 이 Prompt 블록은 `format_analysis_context_pack_prompt_section()`이 일괄 생성하며, 일반 분석, single Agent 및 multi-agent는 같은 저민감 summary를 사용하고 raw payload, 뉴스 본문, 추세 원시 값, secret, token 또는 webhook을 노출하지 않습니다.

이력 상세, 동기 분석 응답 및 completed 작업 상태는 계속 `report.details.analysis_context_pack_overview`를 통해서만 저민감 필드를 노출합니다. P5는 이 overview 아래에 `data_quality`만 새로 추가하며, 여기에는 score, level, block_scores와 limitations가 포함되고 `warnings`는 중복 공개하지 않습니다. Web 리포트 페이지는 여전히 데이터 블록 요약을 기본적으로 접어서 표시하며, 접힌 헤더에 품질 점수/등급이 추가되고 펼치면 제한 설명과 `fetch_failed` 상태가 표시됩니다. `details.context_snapshot`에서는 계속 최상위 `analysis_context_pack_overview`를 제거합니다.

#### AnalysisContextPack 문서, 마이그레이션과 롤백(Issue #1389 P6)

P6는 문서와 설정 가시성 정리만 하며, pack runtime을 추가하지 않고, pack enable/disable feature flag를 추가하지 않으며, `PACK_VERSION = "1.0"`을 수정하지 않고, API 파라미터를 추가하지 않으며, 리포트 JSON schema를 바꾸지 않고, 데이터베이스 마이그레이션도 하지 않습니다. 전체 계약, 필드 상태, 저민감 요약 가시성, 마스킹 경계, 마이그레이션과 롤백 설명은 [AnalysisContextPack 전용 문서](analysis-context-pack.md)를 참고하세요.

`SAVE_CONTEXT_SNAPSHOT`은 기존 환경 변수이며, P6는 이를 `.env.example`, 설정 레지스트리와 Web 설정 도움말에 동기화했을 뿐입니다. 기본값은 `true`입니다. `false`로 설정하거나 CLI에서 `--no-context-snapshot`을 사용하면, 새 이력 기록은 `enhanced_context`, `market_phase_summary`, `analysis_context_pack_overview`, 진단 스냅샷과 raw snapshot 필드를 포함한 `analysis_history.context_snapshot` 전체를 더 이상 영구 저장하지 않습니다. 이 설정은 해당 회차의 `AnalysisContextPack` 구성을 끄지 않고, Prompt의 저민감 `analysis_context_pack_summary`를 제거하지 않으며, 분석 결과 JSON schema나 API 요청 파라미터도 바꾸지 않습니다.

현재 런타임 pack 마스터 스위치는 없습니다. P3-P5의 pack Prompt 요약, overview 또는 데이터 품질 연동을 꺼야 한다면 릴리스 롤백이나 코드 롤백으로만 가능합니다. `analysis_context_pack_overview` / `data_quality`가 없는 옛 이력 기록은 계속 빈 필드를 반환하며, 리포트 읽기는 호환성을 유지합니다.

#### 시장 구조 컨텍스트(Issue #1909)

개별 종목 분석에 이제 저민감 `market_structure_context`가 새로 추가되며, `AnalysisReport.details.market_structure`를 통해 이력 상세, 동기 분석 응답 및 completed 작업 상태에 노출됩니다. 이 필드는 2계층 구조를 사용합니다. `market_theme_context`는 시장 지수/테마 계층으로, A주 업종/개념 순위, 활발한 테마, 상승 주도 업종/개념, 테마 폭과 데이터 품질을 포함합니다. `stock_market_position`은 개별 종목 위치 계층으로, 개별 종목의 소속 섹터, 주요 관련 테마, 테마 단계, 개별 종목 위치, 위험 라벨과 누락된 근거를 포함합니다.

첫 버전의 시장 구조는 네이티브 서비스가 `DataFetcherManager.get_sector_rankings()`, `get_concept_rankings()` 및 `fundamental_context.belong_boards`를 바탕으로 생성하며, 종목 스크리닝 엔진은 호출하지 않습니다. 종목 스크리닝에서 AlphaSift 구현을 참고한 핫이슈 상세, 확산 경로, 구성 종목과 leader stocks는 이후 선택적 데이터 소스로 쓸 수 있지만, 현재 일반 개별 종목 분석에서 암묵적으로 호출되지는 않습니다. 구성 종목이나 leader 근거가 없으면 `stock_role`은 기본적으로 `follower/edge/unknown`을 유지하고, `missing_fields`에 `hotspot_constituents`, `leader_stocks`를 표시하여 일반 관련 종목을 테마 대장주로 잘못 쓰지 않도록 합니다.

호환성 경계: `market_structure_context`의 provider / model 스냅샷 필드(`model_used`, `market_structure_context.*.source.provider` 등 포함)는 이력 추적과 페이지 표시에만 쓰이며, LLM provider 라우팅, `base URL`, `provider/model` 런타임 설정 입력이 되지 않습니다. `.env` 설정 정리, 역기록, 마이그레이션 또는 조용한 변경을 트리거하지 않습니다.

일반 LLM, single Agent 및 multi-agent prompt에는 시장 구조 저민감 요약이 주입됩니다. DecisionSignal 자동 추출은 `primary_theme`, `theme_phase`, `stock_role`, 버전 번호와 위험 라벨을 metadata에 기록하며, 주 필드, 중복 제거 키 또는 라이프사이클 규칙은 바꾸지 않습니다. Web 리포트 페이지는 개요 다음에 "시장 위치"(市场位置) 카드를 표시하며, 시장 지수 테마 계층과 개별 종목 위치 계층을 각각 보여 줍니다. 이 필드가 없는 옛 이력 기록에서는 표시하지 않습니다. A주 이외의 시장은 첫 버전에서 `not_supported`를 반환하며 기존 리포트에는 영향을 주지 않습니다.

#### 장중 의사결정 가드레일과 품질 검증(Issue #1386 P5)

P5는 개별 종목 분석 리포트의 `dashboard.phase_decision`에 단계별 의사결정 필드를 추가합니다: `phase_context`, `action_window`, `immediate_action`, `watch_conditions`, `next_check_time`, `confidence_reason`, `data_limitations`. 이 필드는 리포트 JSON의 하위 호환 확장으로서만 이력 `raw_result`에 들어가며, `analysis_phase` API 파라미터를 추가하지 않고, Web 단계 진입점을 바꾸지 않으며, 설정 항목을 추가하지 않고, 일일 장 마감 리뷰의 기본 동작에도 영향을 주지 않습니다.

일반 분석과 Agent 분석은 이력을 저장하기 전에 해당 회차의 `market_phase_summary`와 `analysis_context_pack_overview.data_quality`를 재사용해 가벼운 가드레일을 실행합니다. 핵심 quote / daily_bars / technical 데이터가 stale, fallback, missing, fetch_failed, partial 또는 estimated이면 높은 신뢰도 결론을 허용하지 않습니다. 장전, 비거래일 또는 알 수 없는 단계에서는 높은 신뢰도의 장중 매수/매도를 출력해서는 안 됩니다. 장중, 점심 휴장 및 장 마감 임박에는 주 결론의 장 마감 후 리뷰 어조를 검사하고, 명백한 "今日收盘后复盘显示"(오늘 장 마감 후 리뷰 결과) "明日重点关注"(내일 중점 주목) 류의 표현을 단계에 안전한 관찰/대기 표현으로 바꿉니다. 가드레일은 저민감 `phase_context`와 데이터 제한만 보완하며, 관찰 조건이나 다음 확인 시각을 지어내지 않습니다. 알림 요약, 경보, 보유 포지션과 백테스트 연동은 이후 P6로 남겨 둡니다.

#### 신호 귀속 분석(Issue #1742)

Issue #1742는 개별 종목 분석 리포트의 `dashboard.signal_attribution`에 신호 귀속 분석 필드를 새로 추가합니다: `technical_indicators`, `news_sentiment`, `fundamentals`, `market_conditions`(4가지 기여도; 0이 아닌 유효 기여도는 합이 100이 되도록 정규화; 모두 0이면 유효 신호 없음), `strongest_bullish_signal`, `strongest_bearish_signal`. 이 필드는 추천 이유의 구성을 설명하여 사용자가 AI 의사결정의 귀속 가중치를 이해하도록 돕습니다.

신호 귀속 분석은 모든 리포트 렌더링 경로에서 함께 표시됩니다.
- `generate_dashboard_report()`(기본 알림 리포트)
- `generate_single_stock_report()`(단일 종목 푸시 리포트)
- `templates/report_markdown.j2`(Jinja2 템플릿)
- `HistoryService._generate_single_stock_markdown()`(Web 이력 서랍)

정규화 함수는 `_parse_response()`와 `parse_dashboard_json()`에서 명시적으로 호출되어 다음을 보장합니다.
- 문자열 백분율을 int로 변환(예: `"35%"` → `35`)
- 음수는 0으로 변환
- 합계≠100이면 합계=100으로 정규화
- 값을 [0, 100] 범위로 자름

`signal_attribution`은 선택적 표시 필드입니다(필수 아님). 없어도 무결성 검사가 실패하지 않으며, `missing` 목록에 기록되거나 보완 prompt를 트리거하지 않습니다. 있으면 정규화되어 지원되는 리포트 경로에 표시됩니다.

#### 경보, 보유 포지션과 이력 연동(Issue #1386 P6)

P6는 기존 `market_phase_summary`와 `analysis_context_pack_overview`를 경보, 보유 포지션, 이력, 백테스트 및 알림 경로에 재사용하며, phase/pack 프로토콜을 추가하지 않고 데이터베이스 마이그레이션도 하지 않습니다. 경보 트리거 기록은 여전히 기존 `diagnostics` 텍스트 필드를 사용합니다. diagnostics를 JSON으로 만들 수 있으면 worker는 `status=triggered` 기록에 `analysis_visibility.market_phase_summary`, `analysis_visibility.analysis_context_pack_overview`, `analysis_visibility.source`를 합쳐서 기록합니다. 옛 순수 텍스트 diagnostics는 원문을 계속 유지하며, Alert API 파생 필드는 비어 있고 `analysis_visibility_source=legacy_text`입니다.

경보 phase 요약은 트리거 시점의 컨텍스트에서 나옵니다. symbol 대상은 종목 시장 기준으로 추론하고, `target_scope=market`은 `cn|hk|us|jp|kr` 시장 지역을 바로 사용하며, 계좌 수준에서 유일하게 특정할 수 없으면 `unknown`으로 둘 수 있습니다. pack overview는 평가기가 이미 가진 overview나 최근 30일 이력 snapshot의 저민감 overview에서만 가져오며, 없으면 `null`을 반환하고 pack을 위조하지 않으며 가벼운 LLM 분석을 자동으로 트리거하지도 않습니다. 공개 source 값은 `alert_trigger_market_context`, `analysis_history_snapshot`, `evaluator_snapshot`, `legacy_text` 또는 `null`입니다.

보유 포지션 페이지에 수동 단일 종목 분석 진입점이 새로 추가되었으며, `POST /api/v1/portfolio/positions/{symbol}/analysis`에 대응합니다. 요청 필드는 `account_id`, `analysis_phase=auto|premarket|intraday|postmarket`, `force`입니다. 현재 보유 포지션 스냅샷에서 수량이 0이 아닌 보유 종목만 제출할 수 있으며, 보유하지 않은 종목은 404를 반환하고, 여러 계좌가 같은 종목을 보유하는데 `account_id`를 전달하지 않으면 `400 ambiguous_position_account`를 반환합니다. 이 진입점은 비동기 작업의 accepted / duplicate 의미를 따르며, `force`는 분석 새로 고침에만 영향을 주고 in-flight duplicate를 우회하지 않습니다. 백엔드는 저민감 `portfolio_context`만 내부 pipeline과 context pack의 선택적 `portfolio` block에 전달합니다. 이 block은 기존 6개 블록 데이터 품질 총점에 참여하지 않으며, 작업 목록이나 SSE payload에도 나타나지 않습니다.

이력 목록, 단일 종목 이력, StockBar와 상세는 `context_snapshot`에서 `market_phase_summary`를 추출합니다. 옛 기록, snapshot 누락 또는 파싱 실패 시에는 `null`을 반환합니다. 백테스트 결과 항목에는 `market_phase`와 `market_phase_summary`가 추가되며, 결과 목록과 performance/summary 조회는 `analysis_phase=premarket|intraday|postmarket|unknown`을 지원합니다. 통계는 `intraday`, `lunch_break`, `closing_auction`을 모두 intraday로, `non_trading`, 누락 및 유효하지 않은 값을 unknown으로 묶습니다. phase 필터가 있는 백테스트 조회는 repository 계층에서 SQL 조건으로 결과와 snapshot을 일괄 읽고, 먼저 bucket으로 나눈 뒤 페이지를 나누며, summary diagnostics에 `phase_breakdown`과 `raw_phase_counts`를 반환합니다.

알림 요약은 통일된 공개 포맷팅 helper를 재사용하며, 단계 라벨, trigger source, partial-bar warning, 데이터 품질 등급과 앞의 두 개 limitations만 출력합니다. raw context pack, Prompt, 뉴스 본문이나 보유 포지션의 민감한 상세 내역은 출력하지 않습니다. Web 경보 이력, 보유 포지션, 이력 목록, StockBar와 백테스트 페이지는 단계 badge, 품질 요약, phase filter와 breakdown을 함께 표시합니다.

#### 문서, 설정과 마이그레이션 안내(Issue #1386 P7)

P7는 장전 / 장중 / 장 마감 후 분석에 대한 사용자 대상 설명만 정리하며, 런타임 기능, 설정 항목, API 파라미터, 데이터베이스 마이그레이션, Web 단계 재정의 selector, Bot phase 파라미터 또는 GitHub Actions 장중 workflow를 추가하지 않습니다. 기본 일일 장 마감 분석, 기본 GitHub Actions 및 기존 schedule 동작은 그대로 유지됩니다.

권장 사용 방식:

| 상황 | 권장 용도 | 설명 |
| --- | --- | --- |
| 장전 | 개장 계획과 관찰 조건 생성 | 아직 일어나지 않은 오늘 흐름을 사실처럼 써서는 안 됩니다. 직전 완전 거래일, 야간 정보와 개장 트리거 조건을 중점적으로 봅니다. |
| 장중 / 점심 휴장 / 장 마감 임박 | 실시간 상태 판단, 위험과 기회 알림 | 현재가, 실시간 시세의 신선도, partial bar, 데이터 제한과 다음 관찰 조건에 주목하며, 장 마감 후의 완전한 리뷰를 대체하지 않습니다. |
| 장 마감 후 | 완전한 리뷰와 다음 날 계획 유지 | 완전한 거래일 의미를 사용하며, 기본 일일 분석에 가장 가까운 상황입니다. |

진입점과 가시성:

| 진입점 | 단계 동작 |
| --- | --- |
| `POST /api/v1/analysis/analyze` | `analysis_phase=auto|premarket|intraday|postmarket` 지원; 전달하지 않으면 기본값 `auto`. |
| Web 주 분석 / 재분석 / 보유 포지션 수동 분석 | 현재 단계 재정의 selector가 없으며, 프론트엔드 호출은 기본적으로 `auto`를 전달합니다. 진행 중 작업 패널은 요청 단계를, 최종 리포트 페이지는 최종 단계 라벨을 표시합니다. |
| Bot / CLI / schedule / 기본 GitHub Actions | `analysis_phase`를 전달하지 않고 계속 `auto` 추론을 사용합니다. 기본 장 마감 분석 동작은 바뀌지 않습니다. |
| 이력 / 백테스트 / 알림 / 경보 | 공개 `market_phase_summary`와 저민감 `analysis_context_pack_overview`만 소비하며, 전체 pack, Prompt summary, 뉴스 본문이나 보유 포지션의 민감한 상세 내역은 공개하지 않습니다. |

`analysis_phase`는 요청 재정의 값이며, 최종 리포트 단계는 여전히 `report.meta.market_phase_summary.phase`를 기준으로 합니다. 옛 호출이 `analysis_phase`를 전달하지 않아도 호환성이 유지됩니다. `market_phase_summary`나 `analysis_context_pack_overview`가 없는 옛 이력은 빈 필드를 반환하며 리포트 읽기에는 영향을 주지 않습니다. 백테스트 조회는 `analysis_phase=premarket|intraday|postmarket|unknown` 필터를 지원하며, P6 규칙에 따라 점심 휴장과 장 마감 임박을 intraday로 묶습니다.

`SAVE_CONTEXT_SNAPSHOT=false` 또는 CLI `--no-context-snapshot`은 새 이력이 `context_snapshot` 전체를 영구 저장하는 것만 중단하므로, 새 이력은 phase summary / pack overview / diagnostics snapshot 등 영구 저장 요약을 더 이상 공개하지 않습니다. 해당 회차의 `AnalysisContextPack` 구성을 끄지 않고, Prompt의 저민감 `analysis_context_pack_summary`를 제거하지 않으며, 리포트 JSON schema도 바꾸지 않습니다. 호출자가 일시적으로 예전의 장 마감 후 기준에 더 가까운 출력으로 돌아가려면 `analysis_phase=postmarket`을 고정으로 전달하면 됩니다. P0-P6 단계/pack runtime 연동을 완전히 제거하려면 릴리스 롤백이나 코드 롤백이 필요합니다.

#### Crontab 사용

상주 프로세스를 쓰고 싶지 않다면 시스템 Cron을 사용할 수도 있습니다.

```bash
crontab -e
# 추가: 0 18 * * 1-5 cd /path/to/project && python main.py
```

---

## 알림 채널 상세 설정

알림 채널 매트릭스, minimal/advanced key 계층, `--check-notify` 진단 기준과 시나리오별 설정 설명은 [알림 전용 문서](notifications.md)를 참고하세요.

### WeCom(企业微信)

1. WeCom 그룹 채팅에서 "그룹 봇" 추가
2. Webhook URL 복사
3. `WECHAT_WEBHOOK_URL` 설정

**WeCom 스마트 봇(대화형 장기 연결, 선택, 기본값 꺼짐):**

위의 그룹 Webhook 단방향 푸시 외에도, 시스템은 WeCom "스마트 봇"을 통한 대화(`/analyze 600519` 등의 명령을 보내고 응답 받기)를 지원합니다. 이 채널은 공식 WebSocket 장기 연결(`wss://openws.work.weixin.qq.com`)을 사용하므로 공인 IP가 필요 없으며, 이 시스템은 콜백 URL 모드를 제공하지 않습니다. 그룹 Webhook 푸시와는 서로 독립적이며 영향을 주지 않습니다.

```env
WECOM_AIBOT_ENABLED=false          # 기본값 꺼짐; 켜기 전에 아래 두 항목을 먼저 완료
WECOM_AIBOT_BOT_ID=                # WeCom 관리 콘솔의 스마트 봇 Bot ID
WECOM_AIBOT_SECRET=                # 장기 연결 전용 Secret(그룹 봇의 Token/EncodingAESKey와는 다른 자격 증명)
WECOM_AIBOT_REPLY_STREAM=false     # 선택: stream 스트리밍 응답 사용(기본값은 한 번에 markdown 응답)
```

`wecom-aibot-python-sdk>=1.0.2`에 의존합니다(`pip install -r requirements.txt`에 포함; 없으면 모듈은 정상적으로 import되지만 기능은 자동으로 꺼지고 설치 명령을 안내함). 제한: 봇 하나당 유효한 장기 연결은 하나뿐입니다(시스템에 상호 배제와 재연결 폭주 방지가 내장됨). 세션당 응답 상한은 분당 30개입니다. 최고 관리자가 아닌 사용자가 만든 봇이 받는 사용자 `userid`는 암호문입니다(공식 프로토콜 제한).

### Feishu(飞书)

Webhook과 App Bot 대화형 카드에는 Web 워크벤치 버튼을 붙일 수 있습니다. `FEISHU_CARD_WEB_URL`을 우선 읽고, 비어 있으면 `DSA_WEB_URL`을 읽습니다. 수신자가 접근할 수 있는 `http://` 또는 `https://` 주소를 입력하며, 두 항목을 모두 비우면 버튼이 비활성화됩니다. `FEISHU_MAX_BYTES`는 페이지당 본문 예산을 제어합니다. 페이지 분할 시 전체 JSON 요청 본문도 검사하며, Webhook은 20,000바이트, App Bot은 30,000바이트로 제한됩니다. 워크벤치 URL이 너무 길어 카드를 페이지로 나눌 수 없으면 발송 시 버튼을 생략합니다. [Feishu 사용자 정의 봇 가이드](https://open.feishu.cn/document/client-docs/bot-v3/add-custom-bot) · [Feishu 메시지 API](https://open.feishu.cn/document/server-docs/im-v1/message/create)

> ⚠️ **핵심 구분**: `FEISHU_WEBHOOK_SECRET`(Webhook 서명 키)과 `FEISHU_APP_SECRET`(Feishu 앱 Secret)은 완전히 다른 두 설정이며 서로 바꿔 쓸 수 없습니다.

**최소 사용 가능 설정(보안 제한 없음):**

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_hook_token
```

**전체 절차:**

1. **Feishu 그룹 채팅에서 사용자 정의 봇 만들기**:
   - 대상 그룹 채팅 열기 → 오른쪽 상단 「그룹 설정」→「그룹 봇」→「봇 추가」→「사용자 정의 봇」
   - 봇 이름을 입력하고 생성된 **Webhook URL**을 복사(형식: `https://open.feishu.cn/open-apis/bot/v2/hook/...`)
2. `FEISHU_WEBHOOK_URL` 설정(이전 단계에서 복사한 URL).
3. 봇의 **보안 설정**을 확인하고, 활성화된 보안 항목에 따라 추가 설정이 필요한지 결정:
   - **추가 보안 설정 없음**: `FEISHU_WEBHOOK_URL`만 입력하면 됩니다.
   - **「서명 검증」을 켠 경우**: Feishu에 표시된 secret을 `FEISHU_WEBHOOK_SECRET`에 입력합니다. 양쪽 모두 활성화하거나 모두 비워 두어야 하며, 그렇지 않으면 Feishu가 서명 검증 실패를 반환합니다.
   - **「키워드」를 켠 경우**: 같은 키워드를 `FEISHU_WEBHOOK_KEYWORD`에 입력합니다. 시스템이 각 메시지 앞에 자동으로 붙이므로 리포트 템플릿을 직접 수정할 필요가 없습니다.
   - **IP 화이트리스트를 켠 경우**: 현재 실행 환경의 출구 IP가 화이트리스트에 있는지 확인하세요(로컬/Docker/GitHub Actions의 출구 IP는 각각 다름).
4. `FEISHU_APP_ID` / `FEISHU_APP_SECRET`은 Feishu 앱 / Stream Bot / 클라우드 문서 모드 전용이며, 그룹 Webhook 푸시를 트리거하지 않으므로 이것만으로 `FEISHU_WEBHOOK_URL`을 대체하지 마세요.
5. `FEISHU_APP_ID` / `FEISHU_APP_SECRET`을 이미 설정했다면 `FEISHU_CHAT_ID`도 설정해 Feishu App Bot으로 지정한 그룹 채팅이나 사용자에게 직접 알림을 푸시할 수 있으며, 그룹 Webhook에 의존하지 않습니다. `FEISHU_RECEIVE_ID_TYPE`의 기본값은 `chat_id`이며, 1:1 채팅에서는 `open_id`로 바꿉니다. 이 방식은 Feishu OpenAPI Bot 세션을 사용하며, 그룹 Webhook과는 별개의 두 경로입니다.
6. App Bot 발송 경로는 `requirements.txt`에 이미 있는 `lark-oapi>=1.0.0`을 재사용합니다. 표준 소스 설치, Docker, GitHub Actions daily workflow 및 데스크톱 빌드 경로는 모두 `pip install -r requirements.txt`로 설치하므로 새 라이브러리를 따로 설치할 필요가 없습니다. 참고: [Feishu message create OpenAPI](https://open.feishu.cn/document/server-docs/im-v1/message/create), [lark-oapi PyPI](https://pypi.org/project/lark-oapi/), [SDK repo](https://github.com/larksuite/oapi-sdk-python).

**흔한 실패 원인:**
- `FEISHU_APP_ID` / `FEISHU_APP_SECRET`만 입력하고, `FEISHU_WEBHOOK_URL`도, App Bot 능동 푸시에 필요한 `FEISHU_CHAT_ID`도 설정하지 않음
- Feishu 봇에서 「서명 검증」을 켰지만 `FEISHU_WEBHOOK_SECRET`을 설정하지 않음(또는 `FEISHU_APP_SECRET`을 잘못 입력)
- Feishu 봇에서 「키워드」를 켰지만 로컬에 `FEISHU_WEBHOOK_KEYWORD`를 함께 설정하지 않음
- 봇이 대상 그룹에 추가되지 않았거나, 그룹 관리자가 봇의 발언을 제한함
- Feishu 측에 IP 화이트리스트를 추가로 설정했지만 현재 실행 환경의 IP가 화이트리스트에 없음
- 메시지 내용이 너무 김: Feishu 단일 메시지에는 길이 제한이 있어 시스템이 자동으로 나누어 보냅니다. 문서 하나에서 전체 내용을 보려면 Feishu 클라우드 문서 기능(`FEISHU_APP_ID` / `FEISHU_APP_SECRET` / `FEISHU_FOLDER_TOKEN`)을 설정하세요

더 자세한 이미지 포함 문제 해결은 [docs/bot/feishu-bot-config.md](bot/feishu-bot-config.md)를 참고하세요.
### Telegram

1. @BotFather와 대화해 Bot 생성
2. Bot Token 받기
3. Chat ID 확인(@userinfobot으로 확인 가능)
4. `TELEGRAM_BOT_TOKEN`과 `TELEGRAM_CHAT_ID` 설정
5. (선택) Topic으로 보내려면 `TELEGRAM_MESSAGE_THREAD_ID` 설정(Topic 링크 끝부분에서 확인)

### 이메일

1. 이메일의 SMTP 서비스 활성화
2. 인증 코드 받기(로그인 비밀번호 아님)
3. `EMAIL_SENDER`, `EMAIL_PASSWORD`, `EMAIL_RECEIVERS` 설정

지원하는 이메일:
- QQ 메일: smtp.qq.com:465
- 163 메일: smtp.163.com:465
- Gmail: smtp.gmail.com:587

**종목 그룹별로 다른 이메일로 발송**(Issue #268, 선택):
`STOCK_GROUP_N`과 `EMAIL_GROUP_N`을 설정하면 종목 그룹별 리포트를 서로 다른 이메일로 보낼 수 있어, 여러 사람이 분석을 공유할 때 서로 방해받지 않습니다. `STOCK_LIST`는 여전히 이번에 실제로 분석할 종목 집합을 결정하며, `STOCK_GROUP_N`은 `STOCK_LIST`의 부분집합으로 써야 합니다. 이는 이메일 수신자에만 영향을 주며, Telegram, WeCom, Webhook 등 다른 채널이 받는 전체 리포트는 바꾸지 않습니다. 시장 장 마감 리뷰는 설정된 모든 이메일로 발송됩니다.

> GitHub Actions 제한: 2026-03-29 기준, 저장소에 포함된 `00-daily-analysis.yml`은 임의 번호의 `STOCK_GROUP_N` / `EMAIL_GROUP_N`을 자동으로 가져오지 않습니다. 따라서 저장소 Secrets / Variables에 이 변수들만 추가하고 workflow에 명시적 매핑을 추가하지 않으면 실행 프로세스에 들어가지 않아 "그룹 설정이 적용되지 않는 것"처럼 보입니다.

```bash
STOCK_LIST=600519,300750,002594,AAPL
STOCK_GROUP_1=600519,300750
EMAIL_GROUP_1=user1@example.com
STOCK_GROUP_2=002594,AAPL
EMAIL_GROUP_2=user2@example.com
```

### 사용자 정의 Webhook

POST JSON을 받는 모든 Webhook을 지원하며, 다음을 포함합니다.
- DingTalk 봇
- Discord Webhook
- Slack Webhook
- Bark(iOS 푸시)
- 자체 구축 서비스

`CUSTOM_WEBHOOK_URLS`를 설정하며, 여러 개는 쉼표로 구분합니다.

AstrBot, NapCat 또는 자체 구축 서비스의 특수 body에 맞추려면 `CUSTOM_WEBHOOK_BODY_TEMPLATE`를 설정할 수 있습니다. 이는 전역 템플릿으로, Bark, Slack, Discord 등의 URL 기반 payload 자동 인식보다 먼저 적용됩니다. 렌더링 결과가 JSON object가 아니면 시스템은 기본 payload로 폴백합니다. 줄바꿈과 따옴표가 JSON을 깨뜨리지 않도록 `$content_json` / `$title_json` 사용을 권장합니다.

```env
CUSTOM_WEBHOOK_BODY_TEMPLATE={"msg_type":"text","content":$content_json}
```

사용 가능한 플레이스홀더: `$content_json`, `$content`, `$title_json`, `$title`. 이 중 `$content` / `$title`은 JSON 이스케이프를 하지 않는 원시 문자열이므로, 본문에 큰따옴표나 줄바꿈이 있으면 fallback이 트리거될 수 있습니다.

Docker Compose 배포에서는 Web 설정 페이지로 저장할 때 이 애플리케이션 플레이스홀더를 `$$content_json` / `$$title_json` 등의 형태로 기록하여, Compose 재배포 시 빈 값으로 확장되는 것을 막습니다. 애플리케이션 런타임에는 단일 `$`로 복원됩니다. Docker가 사용하는 `.env`를 직접 편집한다면 마찬가지로 `$$content_json` 같은 표기를 사용하세요.

Bark에서 전역 템플릿을 사용할 때는 Bark body를 명시적으로 써야 합니다.

```env
CUSTOM_WEBHOOK_BODY_TEMPLATE={"title":$title_json,"body":$content_json,"group":"stock"}
```

Bark는 APNs 4096바이트 payload 상한의 제약을 받으므로, `api.day.app`으로 보내는 본문은 약 3000바이트(중국어 약 1000자)에서 잘립니다. 자세한 내용은 [알림 안내](notifications.md)를 참고하세요.

NapCat / OneBot 예시는 실제 endpoint, `user_id` 또는 `group_id`에 맞게 조정해야 합니다.

```env
CUSTOM_WEBHOOK_BODY_TEMPLATE={"user_id":123456,"message":$content_json}
```

### ntfy / Gotify

ntfy와 Gotify는 모두 1급 알림 채널로, 텍스트 / JSON만 보내며 Markdown 이미지 변환에는 참여하지 않습니다.

ntfy는 전체 topic endpoint를 사용하며, 마지막 path segment가 topic이 됩니다.

```env
NTFY_URL=https://ntfy.sh/my-topic
NTFY_TOKEN=
```

Gotify는 server base URL을 사용하며, 시스템이 고정 `/message` API를 자동으로 붙이고 `X-Gotify-Key` Header로 application token을 보냅니다. `GOTIFY_URL`에는 리버스 프록시 path prefix를 포함할 수 있지만 `/message`는 포함하지 마세요.

```env
GOTIFY_URL=https://gotify.example
GOTIFY_TOKEN=app-token
```

```env
# 실제 요청은 https://example.com/gotify/message로 전송됨
GOTIFY_URL=https://example.com/gotify
GOTIFY_TOKEN=app-token
```

`NTFY_URL`과 `GOTIFY_URL`의 의미가 다른 것은 두 서비스의 API 설계 차이에 따른 의도적인 선택입니다. ntfy는 사용자 topic으로 endpoint를 구성하고, Gotify의 `/message`는 고정된 서비스 API입니다.

### Discord

Discord는 두 가지 푸시 방식을 지원합니다.

긴 리포트는 Discord 단일 content 2000자 상한에 맞춰 자동으로 나누어 보냅니다. 어느 조각이 429 호출 제한에 걸리면 발송기는 Discord가 반환한 `retry_after` 또는 `Retry-After`에 따라 제한된 횟수만큼 재시도하고, 이후 조각도 계속 시도합니다. `DISCORD_MAX_WORDS`로 조각 길이를 낮출 수 있지만, 런타임에서는 2000을 넘는 값을 허용하지 않습니다.

**방식 1: Webhook(권장, 간단)**

1. Discord 채널 설정에서 Webhook 생성
2. Webhook URL 복사
3. 환경 변수 설정:

```bash
DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/xxx/yyy
```

**방식 2: Bot API(더 많은 권한 필요)**

1. [Discord Developer Portal](https://discord.com/developers/applications)에서 애플리케이션 생성
2. Bot을 만들고 Token 받기
3. Bot을 서버에 초대
4. 채널 ID 확인(개발자 모드에서 채널을 우클릭해 복사)
5. 환경 변수 설정:

```bash
DISCORD_BOT_TOKEN=your_bot_token
DISCORD_MAIN_CHANNEL_ID=your_channel_id
```

Discord로 메시지를 푸시하는 것뿐 아니라 Discord Slash Command / Interaction 콜백도 받으려면, Discord Developer Portal의 `General Information -> Public Key`에서 공개 키를 복사해 다음과 같이 설정해야 합니다.

```bash
DISCORD_INTERACTIONS_PUBLIC_KEY=your_public_key
```

이 공개 키를 설정하지 않으면 시스템은 모든 Discord 인바운드 webhook 요청을 거부합니다.

### Slack

Slack은 두 가지 푸시 방식을 지원하며, 둘 다 설정하면 텍스트와 이미지가 같은 채널로 가도록 Bot API를 우선 사용합니다.

**방식 1: Bot API(권장, 이미지 업로드 지원)**

1. Slack App 생성: https://api.slack.com/apps → Create New App
2. Bot Token Scopes 추가: `chat:write`, `files:write`
3. 워크스페이스에 설치하고 Bot Token(xoxb-...) 받기
4. 채널 ID 확인: 채널 상세 → 하단에서 채널 ID 복사
5. 환경 변수 설정:

```bash
SLACK_BOT_TOKEN=xoxb-...
SLACK_CHANNEL_ID=C01234567
```

**방식 2: Incoming Webhook(설정 간단, 텍스트 전용)**

1. Slack App 관리 페이지에서 Incoming Webhook 생성
2. Webhook URL 복사
3. 환경 변수 설정:

```bash
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/T.../B.../xxx
```

### Pushover(iOS/Android 푸시)

[Pushover](https://pushover.net/)는 iOS와 Android를 지원하는 크로스 플랫폼 푸시 서비스입니다.

1. Pushover 계정을 등록하고 앱 다운로드
2. [Pushover Dashboard](https://pushover.net/)에서 User Key 확인
3. Application을 만들어 API Token 받기
4. 환경 변수 설정:

```bash
PUSHOVER_USER_KEY=your_user_key
PUSHOVER_API_TOKEN=your_api_token
```

특징:
- iOS/Android 양 플랫폼 지원
- 알림 우선순위와 소리 설정 지원
- 무료 할당량이 개인 사용에 충분함(월 10,000건)
- 메시지는 7일간 보관 가능

### Markdown 이미지 변환(선택)

`MARKDOWN_TO_IMAGE_CHANNELS`를 설정하면 Markdown을 지원하지 않는 채널(telegram, wechat, custom, email, slack)로 리포트를 이미지 형태로 보낼 수 있습니다.

**의존성 설치**:

1. **imgkit**: `requirements.txt`에 포함되어 있어 `pip install -r requirements.txt` 실행 시 자동으로 설치됩니다
2. **wkhtmltopdf**(기본 엔진): 시스템 수준 의존성으로 직접 설치해야 합니다:
   - **macOS**: `brew install wkhtmltopdf`
   - **Debian/Ubuntu**: `apt install wkhtmltopdf fonts-noto-cjk`(프로젝트가 지원하는 중국어 및 한국어 리포트를 올바르게 렌더링하기 위함)
3. **markdown-to-file**(선택, emoji 지원이 더 좋음): `npm i -g markdown-to-file`을 실행하고 `MD2IMG_ENGINE=markdown-to-file`로 설정
4. **Playwright**(선택, Web 서비스에 적합): `apps/dsa-web`에서 `npm ci`와 `npx playwright install chromium`을 실행하고 `MD2IMG_ENGINE=playwright`로 설정

설치되지 않았거나 설치에 실패하면 자동으로 Markdown 텍스트 발송으로 폴백합니다.

**단일 종목 푸시 + 이미지 발송**(Issue #455):

단일 종목 푸시 모드(`SINGLE_STOCK_NOTIFY=true`)에서 Telegram 등의 채널로 이미지 형태로 푸시하려면 `MARKDOWN_TO_IMAGE_CHANNELS=telegram`을 함께 설정하고 이미지 변환 도구(wkhtmltopdf 또는 markdown-to-file)를 설치해야 합니다. 개별 종목 일일 리포트 요약도 이미지 변환을 지원하며 추가 설정이 필요 없습니다.

**문제 해결**: 로그에 「Markdown 转图片失败，将回退为文本发送」(Markdown 이미지 변환 실패, 텍스트 발송으로 폴백)가 나타나면 `MARKDOWN_TO_IMAGE_CHANNELS` 설정과 이미지 변환 도구가 올바르게 설치되었는지(`which wkhtmltoimage` 또는 `which m2f`) 확인하세요.

---

## 데이터 소스 설정

시스템은 기본적으로 AkShare(무료)를 사용하며, 다른 데이터 소스도 지원합니다.

### AkShare(기본값)
- 무료, 설정 불필요
- 데이터 출처: Eastmoney 크롤러

### Tushare Pro
- 가입 후 Token 발급 필요
- 더 안정적이고 데이터가 더 풍부함
- `TUSHARE_TOKEN` 설정

### Baostock
- 무료, 설정 불필요
- 백업 데이터 소스로 사용

### YFinance
- 무료, 설정 불필요
- 미국 주식/홍콩 주식 데이터 지원
- 미국 주식의 과거 데이터와 실시간 시세는 모두 YFinance로 통일하여, akshare 미국 주식 수정주가 이상으로 인한 기술적 지표 오류를 피함

### Longbridge(长桥)
- 미국 주식/홍콩 주식 데이터 대체 수단으로, YFinance에 없는 거래량 비율, 회전율, PE 등의 필드를 보완
- 새로 연동할 때는 Longbridge 공식 OAuth 2.0 사용을 권장합니다. client_id는 `LONGBRIDGE_OAUTH_CLIENT_ID`를 우선 사용하고, 비워 두고 Legacy Access Token도 없으면 호환용으로 `LONGBRIDGE_APP_KEY`를 사용합니다. 먼저 대화형 환경에서 `python scripts/generate_longbridge_oauth_token.py --client-id <client_id>`를 실행해 SDK token 캐시를 생성하세요
- GitHub Actions / Docker 등 headless 환경은 분석 작업 중에 브라우저 인증을 기다릴 수 없습니다. 로컬의 `~/.longbridge/openapi/tokens/<client_id>` 파일을 base64로 인코딩해 `LONGBRIDGE_OAUTH_TOKEN_CACHE_B64`로 설정할 수 있습니다
- OAuth 런타임은 SDK가 제공하는 `OAuthBuilder` / `Config.from_oauth`에 의존합니다. 현재 Linux/Docker 환경에 옛 버전 SDK만 설치할 수 있다면 로그에 명확히 안내하고 Longbridge를 자동으로 건너뛰며, YFinance / AkShare 대체 경로에는 영향을 주지 않습니다
- Legacy API Key도 여전히 호환됩니다: `LONGBRIDGE_APP_KEY`, `LONGBRIDGE_APP_SECRET`, `LONGBRIDGE_ACCESS_TOKEN`을 설정합니다. 여기서 Access Token은 옛 버전 API Key 자격 증명이며, OAuth access token이 아닙니다
- 선택적으로 `LONGBRIDGE_CONNECTION_COOLDOWN_SECONDS`를 설정해 연결 종료류 예외 후의 쿨다운 시간(초)을 제어할 수 있습니다(기본값 15)
- 접속 지점은 `LONGBRIDGE_HTTP_URL`, `LONGBRIDGE_QUOTE_WS_URL`, `LONGBRIDGE_TRADE_WS_URL`, `LONGBRIDGE_REGION`으로 설정할 수 있습니다
- 그 밖의 선택 파라미터는 공식 [환경 변수 안내](https://open.longbridge.com/zh-CN/docs/getting-started#环境变量)를 참고하세요
- YFinance(미국 주식) 또는 AkShare(홍콩 주식)가 불완전한 데이터를 반환할 때만 자동으로 트리거되며, A주 경로에는 영향을 주지 않습니다
- 자격 증명을 설정하지 않으면 이 선택적 데이터 소스를 인스턴스화하지 않습니다. 런타임에 연결 종료류 예외가 발생하면 쿨다운 기간 동안 Longbridge를 일시적으로 건너뛰어 요청마다 잦은 재연결이 일어나는 것을 막습니다

### Eastmoney API가 자주 실패할 때의 대처

로그에 `RemoteDisconnected`, `push2his.eastmoney.com` 연결 종료 등이 나타나면 대부분 Eastmoney의 호출 제한 때문입니다. 권장 사항:

1. `.env`에서 `ENABLE_EASTMONEY_PATCH=true` 설정
2. `MAX_WORKERS=1`로 동시 실행 수를 낮춤
3. Tushare를 이미 설정했다면 Tushare 데이터 소스를 우선 사용

---

## 고급 기능

### 심층 리서치의 단계별 예산과 타임아웃 진단

`/research`와 `/api/v1/agent/research`는 `AGENT_DEEP_RESEARCH_TIMEOUT`을 전체 리서치 예산으로 사용합니다. 계획 단계의 1회 모델 호출 상한은 여전히 15초, 리포트 합성 상한은 120초이며, 둘 다 남은 전체 예산에 의해 추가로 제한됩니다. 전체 예산을 늘린다고 해서 각 단계가 남은 시간을 전부 쓸 수 있는 것은 아니며, SDK의 네트워크 재시도도 엄격한 벽시계 기준 종료를 보장하지 않습니다.

단계나 provider가 타임아웃되면 단계, 실제 누적 소요 시간, 전체 예산과 원래 원인을 유지하며, 단계 실패를 전체 예산 소진으로 잘못 보고하지 않습니다. `ResearchResult.timed_out`은 계속 단계/provider 또는 전체 deadline 타임아웃을 나타내므로 호출자는 `error`와 함께 판단해야 합니다. HTTP 리서치 응답 구조는 바뀌지 않으며, 실패 시에는 알려진 `token_usage`를 유지하되 이 값에는 실패한 호출이 반환하지 않은 사용량은 포함되지 않습니다. 타임아웃 시에도 여전히 `success=false`를 반환하며, 실패한 자료를 완전한 리포트처럼 꾸미지 않습니다.

### 홍콩 주식 지원

`hk` 접두사로 홍콩 주식 코드를 지정합니다.

```bash
STOCK_LIST=600519,hk00700,hk01810
```

홍콩 주식 일봉은 efinance, pytdx, baostock 등 홍콩 주식 일봉을 지원하지 않는 데이터 소스를 건너뛰어, 홍콩 주식 코드가 홍콩 이외 시장에 잘못 매칭되는 것을 막습니다. 기본적으로 AkShare/Tushare/YFinance/Longbridge 등의 홍콩 주식 경로가 대신 대체 수단 역할을 합니다.

### ETF와 지수 분석

지수 추종형 ETF와 미국 주식 지수(예: VOO, QQQ, SPY, 510050, SPX, DJI, IXIC)에 대해서는 **지수 흐름, 추적 오차, 시장 유동성**에만 집중하며, 펀드 운용사/발행사의 회사 차원 위험(소송, 평판, 경영진 변동 등)은 반영하지 않습니다. 위험 경보와 실적 전망은 모두 지수 구성 종목 전체의 성과를 기준으로 하여, 펀드 회사 뉴스를 대상 자체의 악재로 오판하지 않도록 합니다. 자세한 내용은 Issue #274를 참고하세요.

### 다중 모델 전환

여러 모델을 설정하면 시스템이 자동으로 전환합니다.

```bash
# Gemini(주력)
GEMINI_API_KEY=xxx
GEMINI_MODEL=gemini-3.6-flash

# OpenAI 호환(대체)
OPENAI_API_KEY=xxx
OPENAI_BASE_URL=https://api.deepseek.com
OPENAI_MODEL=deepseek-flash
# deepseek-chat / deepseek-reasoner는 공식 공지에 따라 2026/07/24에 서비스가 중단되었으므로 마이그레이션하세요
```

### 고급 모델 라우팅(내부적으로 LiteLLM 기반)

자세한 내용은 [LLM 설정 가이드](LLM_CONFIG_GUIDE.md)를 참고하세요. 기본 사용 시에는 주 모델, 대체 모델과 모델 채널만 이해하면 됩니다. 이 절로 들어왔다면 내부의 [LiteLLM](https://github.com/BerriAI/litellm) 라우팅 기능을 직접 사용하려는 것이며, Proxy 서비스를 따로 시작할 필요는 없습니다.

**2계층 메커니즘**: 동일 모델 다중 Key 순환(Router)과 모델 간 강등(Fallback)은 계층이 분리되어 서로 간섭하지 않습니다.

**다중 Key + 모델 간 강등 설정 예시**:

```env
# 주 모델: Gemini Key 3개를 순환하며, 어느 하나가 429이면 Router가 자동으로 다음 Key로 전환
GEMINI_API_KEYS=key1,key2,key3
LITELLM_MODEL=gemini/gemini-3.6-flash

# 모델 간 강등: 주 모델의 모든 Key가 실패하면 Claude → GPT 순으로 시도
# 해당 API Key 설정 필요: ANTHROPIC_API_KEY, OPENAI_API_KEY
LITELLM_FALLBACK_MODELS=anthropic/claude-sonnet-4-6,openai/gpt-6.1-terra
```

**예상 동작**: 첫 요청은 `key1`을 사용합니다. 429가 나면 Router는 다음에 `key2`를 사용합니다. Key 3개가 모두 사용할 수 없으면 Claude로 전환하고, 그래도 실패하면 GPT로 전환합니다.

> ⚠️ `LITELLM_MODEL`에는 반드시 provider 접두사(예: `gemini/`, `anthropic/`, `openai/`)가 있어야 합니다.
> 그렇지 않으면 시스템이 어느 API Key 그룹을 써야 할지 식별할 수 없습니다. 옛 형식의 `GEMINI_MODEL`(접두사 없음)은 `LITELLM_MODEL`을 설정하지 않았을 때의 자동 추론에만 사용됩니다.

**의존성 안내**: LiteLLM이 내부적으로 OpenAI SDK를 통일 인터페이스로 사용하기 때문에 `requirements.txt`에 `openai>=1.0.0`을 유지합니다. 명시적으로 유지하면 버전 호환성을 보장할 수 있으며, 사용자가 따로 설정할 필요는 없습니다.

**비전 모델(이미지에서 종목 코드 추출)**: 자세한 내용은 [LLM 설정 가이드 - Vision](LLM_CONFIG_GUIDE.md#확장-기능-이미지-인식-모델-vision-설정)을 참고하세요.

이미지에서 종목 코드 추출(예: `/api/v1/stocks/extract-from-image`)은 통일된 비전 모델 연동을 사용하며, 내부적으로 LiteLLM Vision과 OpenAI `image_url` 형식을 사용하여 Gemini, Claude, OpenAI, DeepSeek 등 Vision-capable 모델을 지원합니다. `items`(code, name, confidence)와 호환용 `codes` 배열을 반환합니다.

> 호환성 안내: `/api/v1/stocks/extract-from-image` 응답에는 기존 `codes`에 더해 `items` 필드가 새로 추가되었습니다. 하위 클라이언트가 엄격한 JSON Schema를 쓰고 알 수 없는 필드를 허용하지 않는다면 schema를 함께 갱신하세요.

**스마트 가져오기**: 이미지 외에도 CSV/Excel 파일과 클립보드 붙여넣기(`/api/v1/stocks/parse-import`)를 지원하며, 코드/종목명 열을 자동으로 파싱합니다. 종목명→코드 해석은 로컬 매핑, 병음 매칭과 AkShare 온라인 fallback을 지원합니다. `pypinyin`(병음 매칭)과 `openpyxl`(Excel 파싱)에 의존하며, 둘 다 `requirements.txt`에 포함되어 있습니다.

- **AkShare 종목명 해석 캐시**: 종목명→코드 해석에 AkShare 온라인 fallback을 사용할 때 결과를 1시간(TTL) 캐시하여 잦은 요청을 피합니다. 처음 호출하거나 캐시가 만료되면 자동으로 새로 고칩니다.
- **CSV/Excel 열 이름**: `code`, `股票代码`, `代码`, `name`, `股票名称`, `名称` 등을 지원합니다(대소문자 구분 없음). 헤더가 없으면 기본적으로 1열을 코드, 2열을 종목명으로 봅니다.
- **텍스트 인코딩**: 업로드한 CSV와 TXT 파일은 UTF-8(BOM 포함 가능), GBK, 그리고 바이트 순서 표시(BOM)가 있는 UTF-16(리틀 엔디언과 빅 엔디언)을 지원합니다.
- **흔한 파싱 실패**: 파일이 2MB를 넘거나, 파일 인코딩이 지원되지 않거나, Excel 파일이 손상되었거나, CSV 열 수가 일치하지 않으면 API가 구체적인 오류 메시지를 반환합니다.

- **모델 우선순위**: `VISION_MODEL` > `LITELLM_MODEL` > 기존 API Key로 추론(`OPENAI_VISION_MODEL`은 폐기되었으므로 `VISION_MODEL`을 사용하세요)
- **Provider 폴백**: 주 모델이 실패하면 `VISION_PROVIDER_PRIORITY`(기본값 `gemini,anthropic,openai`)에 따라 다음으로 사용 가능한 provider로 자동 전환
- **주 모델이 Vision을 지원하지 않을 때**: 주 모델이 DeepSeek 등 비 Vision 모델이라면, 이미지 추출용으로 `VISION_MODEL=openai/gpt-6.1-sol` 또는 `gemini/gemini-3.6-flash`를 명시적으로 설정할 수 있습니다
- **설정 검증**: `VISION_MODEL`을 설정했지만 해당 provider의 API Key를 설정하지 않았다면 시작 시 warning을 출력하며, 이미지 추출 기능은 사용할 수 없습니다

### 디버그 모드

```bash
python main.py --debug
```

로그 파일 위치:
- 일반 로그: `logs/stock_analysis_YYYYMMDD.log`
- 디버그 로그: `logs/stock_analysis_debug_YYYYMMDD.log`

디버그 로그는 기본적으로 프로젝트 자체의 DEBUG 정보를 유지하지만, LiteLLM 내부 로그는 `WARNING`으로 낮춰 스트리밍 생성 시 token 단위로 서드파티 디버그 로그가 대량으로 기록되는 것을 막습니다. LiteLLM 내부 세부 사항을 조사해야 한다면 `.env`에서 일시적으로 `LITELLM_LOG_LEVEL=DEBUG`로 설정할 수 있습니다.

### SQLite 쓰기 안정화 설정

기본 파일형 SQLite는 연결을 맺을 때 `WAL`을 활성화하고 `busy_timeout`을 설정합니다. `save_daily_data()`도 `(code, date)` 기준 일괄 원자적 upsert로 바뀌어, 일괄 갱신과 동시 역기록 시의 잠금 경합을 줄였습니다.

조정이 필요하다면 `.env`에서 다음을 설정할 수 있습니다.

| 변수 | 기본값 | 설명 |
|------|-------|------|
| `SQLITE_WAL_ENABLED` | `true` | 파일형 SQLite에서 `journal_mode=WAL` 활성화 여부 |
| `SQLITE_BUSY_TIMEOUT_MS` | `5000` | SQLite 잠금 대기 타임아웃(밀리초) |
| `SQLITE_WRITE_RETRY_MAX` | `3` | `database is locked` / `database table is locked`를 만났을 때의 최대 재시도 횟수 |
| `SQLITE_WRITE_RETRY_BASE_DELAY` | `0.1` | 쓰기 재시도 기본 백오프 시간(초, 지수 백오프로 증가) |

---

## 분석 결정의 실행 가능성

개별 종목 리포트의 매매 제안은 지지선, 저항선, 거래량/매물대, 주력 자금 흐름과 위험 이벤트를 결합해 보정하여, 하루의 등락이나 점수의 경계선 통과만으로 "매수/매도" 사이를 급격히 오가는 것을 피합니다. 가격이 지지선과 저항선 사이에 있고 자금 흐름이 불명확하면 리포트는 "보유, 횡보 관망, 세력 털기 관찰" 같은 중립적이고 실행 가능한 제안을 우선 제시합니다. 지지선 근처에서 확인되거나 저항선을 유효하게 돌파하고 거래량·가격/자금이 뒷받침될 때만 매수를 제시하며, 핵심 지지선을 이탈하거나 주력 자금이 지속적으로 유출될 때만 매도/비중 축소를 제시합니다.
이 조정은 실행 가능한 결정의 런타임 저장과 프롬프트 제약 경로에 영향을 주지만, LLM 모델, LiteLLM 라우팅, Provider/Key 및 그 호환 경계는 바꾸지 않으며 설정 저장/정리 의미에도 영향을 주지 않습니다.
호환성 검증 결론: 설정 및 모델 측 의미를 제외하면, 이 결정 안정성 경로는 `src/analyzer.py`, `src/core/pipeline.py`, `src/core/backtest_engine.py`, `src/report_language.py` 및 `src/agent` 결정 경로의 런타임 동작을 포괄하므로, 리포트 결정 유형 매핑과 백테스트 진입점 연동을 재확인하는 것을 권장합니다.
검증 경로: 관련 로직은 위 런타임 경로와 해당 테스트(`tests/test_backtest_engine.py`, `tests/test_analyzer_news_prompt.py`, `tests/test_decision_stability.py`, `tests/test_agent_pipeline.py` 등)에서 동작합니다. `src/config.py`, `src/report.py`, 저장/영구화 경로에는 설정 필드나 정리 로직을 추가하지 않았습니다.

### 제안 동작 Taxonomy(#1390 P0)

개별 종목 리포트는 `operation_advice` 자유 텍스트를 유지하면서, Web 이력 목록, 같은 종목 이력, StockBar와 백테스트 결과 행의 구조화 표시 보조 수단으로 선택적 `action` / `action_label` 필드를 새로 추가합니다. `decision_type`은 여전히 기존 `buy|hold|sell` 3상태 통계 기준을 유지하며, `action`이 비어 있어도 기존 `decision_type` 추론 체인을 바꾸지 않습니다.

| `action` | 흔한 원본 텍스트 | `decision_type` 연결 |
| --- | --- | --- |
| `buy` | `strong_buy`, `强烈买入`, `买入`, `布局`, `建仓` | `buy` |
| `add` | `add`, `加仓`, `增持`, `accumulate` | `buy` |
| `hold` | `hold`, `持有`, `持有观察`, `洗盘观察` | `hold` |
| `watch` | `watch`, `观望`, `等待`, `wait` | `hold` |
| `reduce` | `reduce`, `减仓`, `trim` | `sell` |
| `sell` | `sell`, `卖出`, `清仓`, `strong_sell`, `强烈卖出` | `sell` |
| `avoid` | `avoid`, `回避`, `规避`, `不建议买入`, `避免买入`, `do not buy` | `hold` |
| `alert` | `alert`, `风险预警`, `警惕`, `触发告警`, `risk alert` | `hold` |

위 표의 `decision_type` 연결은 8상태 action과 기존 3상태 통계 기준의 호환 관계를 설명할 뿐이며, #1390 P0는 `action`을 기존 `decision_type`에 자동으로 역기록하지 않습니다. 상위에서 명시한 `action`과 `decision_type`이 함께 있지만 의미가 일치하지 않으면, 3상태 통계, 백테스트와 기존 보고서 기준은 여전히 `decision_type` / 기존 추론 체인을 따르며, `action/action_label`은 구조화 표시 보조 역할만 합니다.

알 수 없거나 모호한 제안은 `watch`나 `hold`로 대체하지 않고 빈 `action/action_label`을 반환합니다. Web 이력 카드, StockBar, 같은 종목 이력 서랍과 백테스트 결과 행은 옛 기록에 `action/action_label`이 없으면 `operation_advice`로 표시 수준의 fallback을 합니다. 이 fallback은 프론트엔드 라벨에만 영향을 주며, 안정적인 API action이나 이후의 신호 자산과 동등하지 않습니다. Web 표시 계층은 `action`과 `action_label`을 함께 받으면 현재 화면 언어에 맞춰 `action`에서 라벨을 우선 생성합니다. API의 `action_label`은 여전히 리포트 언어로 생성되며, Web 이외의 클라이언트나 `action`이 없는 호환 표시에 사용됩니다. 시장 장 마감 리뷰와 기타 개별 종목이 아닌 리포트는 거래 `action`을 만들지 않고 `operation_advice` 텍스트만 유지합니다. `dashboard.phase_decision.immediate_action`은 시장 단계 가드레일 리포트 필드로서 #1390 P0의 8상태 action 파생에 참여하지 않으며, 최종 시장 단계는 여전히 `report.meta.market_phase_summary.phase`에서 옵니다.

#1390 P0는 이후의 신호 자산 필드를 기존 summary, 이력 목록, StockBar 또는 백테스트 응답에 평탄하게 펼치지 않습니다. #1390 P1부터 독립된 `DecisionSignal` 리소스로 `horizon`, `plan_quality`, `status` 등 더 세분화된 계획 필드를 받으며, 여전히 기존 리포트 주 계약을 바꾸지 않고, 이력을 소급해 채우지 않으며, 설정 항목도 추가하지 않습니다.

### 결정 신호 자산(#1390 P1/P2/P3/P4/P5)

`DecisionSignal`은 독립된 백엔드 리소스로, AI 제안을 조회, 중복 제거, 상태 갱신이 가능한 신호 자산으로 축적하는 데 쓰입니다. `operation_advice`를 대체하지 않으며 `decision_type=buy|hold|sell`을 확장하지도 않습니다. #1390 P2부터 일반 개별 종목 분석과 Agent 개별 종목 분석은 분석 이력이 성공적으로 저장된 뒤, 최종 `AnalysisResult`에서 `source_type=analysis` 신호 하나를 best-effort로 추출합니다. 명시적 API나 service 호출도 여전히 유지됩니다.

자동 추출은 이미 생성된 리포트의 구조화 필드만 소비하며, Markdown을 다시 파싱하지 않고, 옛 이력을 소급해 채우지 않으며, 설정 항목을 추가하지 않고, 리포트 주 계약도 바꾸지 않습니다. 추출에 실패하거나, 제안 동작을 알 수 없거나 모호하거나, 개별 종목 리포트가 아니거나, 시장을 식별할 수 없으면 기록을 건너뛰며 분석 리포트 저장에는 영향을 주지 않습니다. `source_report_id`는 방금 저장된 `AnalysisHistory.id`를 사용합니다. `trace_id`는 실행 진단 trace를 우선 사용하고, 없으면 pipeline trace나 `query_id`로 강등합니다. `stock_name`은 `AnalysisResult.name`에서, `trigger_source`는 실행 진입점에서 오며 없으면 `system`입니다.

P2 자동 추출의 시장 단계는 저장된 스냅샷의 `market_phase_summary.phase`를 우선 읽고, 그다음 `AnalysisResult.market_phase_summary.phase`를 읽습니다. 데이터 품질은 저장된 스냅샷의 `analysis_context_pack_overview.data_quality`를 우선 읽고, 그다음 `AnalysisResult.analysis_context_pack_overview.data_quality`를 읽습니다. 가격 계획은 이력 저장 시의 저격 포인트 해석 규칙을 재사용하여 `dashboard.battle_plan.sniper_points.ideal_buy/secondary_buy/stop_loss/take_profit`을 `entry_low/entry_high/stop_loss/target_price`로 매핑합니다. `ideal_buy`만 있으면 `entry_low`에, `secondary_buy`만 있으면 `entry_high`에 기록하며, 둘 다 있으면 유효 가격 기준으로 정렬해 `entry_low <= entry_high`가 되도록 합니다. 손절가나 목표가가 없으면 service가 자동 계산하는 `plan_quality`가 낮아질 뿐 필드를 지어내지 않습니다. `watch_conditions`는 `dashboard.phase_decision.watch_conditions`를 우선 읽고, 없을 때만 `dashboard.battle_plan.action_checklist`를 읽습니다. `catalyst_summary`는 `dashboard.intelligence.positive_catalysts`가 있고 리스트일 때만 기록합니다. `confidence`는 리포트 신뢰 등급을 보수적으로 매핑합니다: `高/high=0.8`, `中/medium/mid=0.6`, `低/low=0.4`이며, 원래 신뢰 등급은 `metadata`에 보존됩니다.

P3부터 라이프사이클은 `DecisionSignalService`가 일괄 보완합니다. 명시적으로 전달한 `horizon` / `expires_at`은 항상 우선합니다. `horizon`을 전달하지 않으면 `alert` 또는 `premarket/intraday/lunch_break/closing_auction`은 기본값 `intraday`, `postmarket/non_trading/unknown` 또는 단계 컨텍스트가 없으면 기본값 `3d`입니다. `expires_at`을 전달하지 않으면 `intraday`는 `metadata.market_phase_summary.minutes_to_close/minutes_to_open`을 우선 읽고, 컨텍스트가 없으면 결정론적 TTL fallback(A주 4h, 홍콩 주식 5.5h, 미국 주식 6.5h, 알 수 없음 4h)을 사용합니다. `1d/3d/5d/10d`는 달력상 날짜 기준이며, `swing/long`은 자동으로 만료되지 않습니다. fallback TTL은 거래 캘린더 컨텍스트가 없을 때의 강등 전략일 뿐, 실제 거래소 장 마감 시각과 동등하지 않습니다. 자동 추출은 `market_phase_summary.phase/session_date/minutes_to_open/minutes_to_close`만 저민감 hint로 `metadata.market_phase_summary`에 기록하며, 최종 `horizon/expires_at`은 여전히 service가 계산합니다.

핵심 필드에는 `stock_code`, `stock_name`, `market`, `source_type`, `source_agent`, `source_report_id`, `trace_id`, `decision_profile`, `market_phase`, `trigger_source`, `action`, `action_label`, `confidence`, `score`, `horizon`, `entry_low`, `entry_high`, `stop_loss`, `target_price`, `invalidation`, `watch_conditions`, `reason`, `risk_summary`, `catalyst_summary`, `evidence`, `data_quality_summary`, `plan_quality`, `status`, `expires_at`, `created_at`, `updated_at`, `metadata`가 있습니다. `action`은 8상태 제안 동작을 재사용합니다. `decision_profile`은 `conservative|balanced|aggressive`를 지원하며, 데이터베이스의 `NULL`은 legacy/unknown만 나타냅니다. `market_phase`는 시장 단계 열거형을 재사용합니다. `source_type`은 `analysis|agent|alert|market_review|manual`, `status`는 `active|expired|invalidated|closed|archived`, `horizon`은 `intraday|1d|3d|5d|10d|swing|long`을 지원합니다.

`confidence`는 `0.0-1.0`, `score`는 `0-100`이며, 과거 리포트의 `sentiment_score`와는 분리됩니다. 가격 계획 필드 `entry_low`, `entry_high`, `stop_loss`, `target_price`는 반드시 유한한 양수여야 하며, `entry_low`와 `entry_high`를 함께 전달하면 `entry_low <= entry_high`여야 합니다. `plan_quality`는 `complete|partial|minimal|unknown`을 지원합니다. 호출자가 유효한 값을 명시적으로 전달하면 그대로 저장하고, 전달하지 않으면 service가 계산합니다. 진입 구간(`entry_low` 또는 `entry_high` 중 하나라도 값이 있음)을 1항목으로, `stop_loss`, `target_price`, `invalidation`, `watch_conditions`를 각각 1항목으로 계산하며, 2항목을 충족하면 `partial`, 4항목 이상이면 `complete`, action/reason만 있으면 `minimal`입니다.

새 API:

- `POST /api/v1/decision-signals`: 생성하거나 같은 출처 키로 중복 제거하며, `{ item, created }`를 HTTP 200으로 반환합니다. 새로 기록할 때는 `decision_profile`을 생략할 수 있으며 이때 기본값은 `balanced`이고, 유효한 `conservative|balanced|aggressive`를 전달할 수도 있습니다. 최상위에 명시적 `null`, 빈 값 또는 유효하지 않은 값을 넣으면 거부됩니다. 최상위에 없을 때만 유효한 `metadata.decision_profile`로 fallback하며, 기록 전에 `metadata.decision_profile`을 정식 필드 값으로 동기화합니다. metadata를 생략하거나 명시적 `null`이면 metadata가 없는 것으로 처리하고, object는 얕은 복사하며, object가 아니면 거부합니다. 정확한 중복 제거 키는 `(source_report_id, source_type, market, stock_code, decision_profile, action, horizon, market_phase)`입니다. report는 없지만 `trace_id`가 있으면 `(trace_id, source_type, market, stock_code, decision_profile, action, horizon, market_phase)`를 사용하며, 둘 다 없으면 중복 제거하지 않습니다. 정확한 매칭, relaxed fallback, horizon/phase fill, expired refresh, active invalidation과 stale backfill invalidation은 모두 same-profile 의미를 따릅니다: `NULL`은 `NULL`에만, 비어 있지 않은 profile은 같은 profile에만 일치합니다. expired duplicate refresh는 `decision_profile`을 바꾸지 않습니다. 정확한 매칭에 실패하면 같은 출처 + `source_type/market/stock_code/decision_profile/action` 기준으로 좁은 relaxed fallback을 하여, 옛 기록에서 비어 있는 `horizon/market_phase`만 채웁니다. 또한 `horizon`은 새 값이 service 기본값으로 생성된 경우에만 채울 수 있습니다. 명시적으로 다른 기간, 이미 있는 다른 단계 또는 다른 profile이면 여러 건을 그대로 유지합니다. 같은 출처의 expired 같은 profile 기록에 일치하고, 새 요청이 active이면서 미래의 `expires_at`을 가지고 있으면 해당 기록을 그 자리에서 새로 고치고 `created=false`를 반환하며, 이번 연장은 새로운 active 활성화 이벤트로 처리합니다. active 신규 생성 또는 expired 연장 이후의 bullish 신호(`buy/add`)는 더 이전의 같은 profile active defensive 신호(`reduce/sell/avoid`)를 `invalidated`로 표시하며, 반대 방향도 마찬가지입니다. 서로 다른 비어 있지 않은 profile은 동작이 반대여도 공존할 수 있습니다. active duplicate retry도 같은 profile 무효화 복구를 다시 실행하여, 지난번 생성은 성공했지만 무효화 기록에 실패한 partial create를 복구합니다. 일반적인 옛 duplicate/replay는 새로운 활성화 이벤트로 보지 않습니다. `hold/watch/alert`는 자동 무효화를 트리거하지 않습니다. 새로 고침이든 중복 일치든 외부에는 `created=false`를 반환하며, 이 기능은 동시성 유일성을 보장하지 않습니다.
- `GET /api/v1/decision-signals`: 페이지 단위 조회이며, `market`, `stock_code`, `action`, `market_phase`, `decision_profile`, `source_type`, `source_report_id`, `trace_id`, `trigger_source`, `status`, 시간 범위, `holding_only`, `account_id`를 지원합니다. `decision_profile`을 생략하거나 빈 값으로 전달하면 profile 조건을 걸지 않고 모든 profile을 반환합니다. `decision_profile=unknown`은 legacy `NULL` 행을 조회하며, 유효한 profile은 정확히 일치하는 것만 반환합니다.
- `GET /api/v1/decision-signals/{signal_id}`: 단건 조회, 없으면 404를 반환합니다.
- `PATCH /api/v1/decision-signals/{signal_id}/status`: 유효한 상태와 선택적 `metadata`를 갱신합니다. metadata를 생략하면 원래 값을 유지하고, 명시적 `null`이면 SQL `NULL`로 비우며, object이면 통째로 교체합니다. 정식 `decision_profile`이 `NULL`이 아니면 metadata의 충돌하는 profile을 덮어쓰고, 정식 필드가 legacy `NULL`이면 요청 object의 profile key를 제거하며 정식 필드로 승격하지 않습니다. `expired/invalidated/closed/archived` 등 terminal 상태는 PATCH로 바로 `active`로 되돌릴 수 없으며, expired 연장은 여전히 active + 미래 `expires_at`으로 다시 `POST`해야만 가능합니다.
- `GET /api/v1/decision-signals/latest/{stock_code}`: 종목별 최신 active 신호를 조회하며, 기본값은 `limit=1`입니다.

읽기 진입점은 지연 만료를 적용합니다. 목록, 상세와 latest 조회 전에 `expires_at`에 도달한 active 신호를 expired로 표시합니다. 생성 시 이미 만료된 active 신호는 바로 expired로 저장됩니다. 같은 출처의 expired 신호는 active + 미래 `expires_at`으로 다시 `POST`하는 방식으로만 연장할 수 있으며, `PATCH /status`는 `expires_at`을 받지 않습니다. `expired|invalidated|closed|archived`는 PATCH로 바로 되살아나지 않으며, `closed|invalidated|archived`는 create 경로로도 되살아나지 않습니다. 반대 신호에 의한 자동 무효화는 옛 신호의 `metadata`에 `invalidated_by_signal_id`, `invalidated_reason`, `invalidated_at`, `previous_status`를 합쳐 기록합니다. 정식 profile이 `NULL`이 아니면 metadata profile을 동기화하고, 정식 profile이 legacy `NULL`이면 원래 metadata profile을 유지하며 정식 필드로 승격하지 않습니다. 옛 metadata JSON이 손상되었거나 object가 아니면 무효화 metadata로 교체하고 해당 replacement marker를 기록하며, 새 신호 생성은 막지 않습니다. 시간 필드는 UTC로 정규화하여 시간대 없는 `datetime`으로 저장하고 비교합니다. 시간대가 있는 입력은 먼저 UTC로 변환한 뒤 `tzinfo`를 제거하고, 시간대가 없는 입력은 UTC로 처리하며, API 응답은 계속 시간대 접미사가 없는 ISO 문자열을 반환합니다. 종목 코드의 저장과 조회는 `market`에 따라 결정론적으로 정규화됩니다: A주 `600519`, `SH600519`, `600519.SH` 등 흔한 변형은 같은 코드로 매칭되고, 홍콩 주식 `00700`, `HK00700`, `00700.HK`는 `HK00700`으로 매칭되며, 미국 주식 ticker는 대문자로 통일합니다. `holding_only=true`는 active 계좌 아래 `portfolio_positions`에서 `quantity > 0`인 캐시된 보유 포지션만 읽고, 보유 포지션의 `(market, stock_code)`로 신호를 매칭하며, 선택적으로 active `account_id`를 지정할 수 있습니다. 이 조회는 포트폴리오 snapshot replay를 호출하지 않으므로 캐시가 없으면 빈 결과를 반환하며, 먼저 portfolio snapshot API로 캐시를 새로 고쳐야 합니다.

`source_report_id`는 비어 있을 수 있으며 이력 기록의 존재 여부를 강제로 검증하지 않습니다. 이력 기록을 삭제할 때는 `source_type=analysis`이면서 `source_report_id`가 실제로 삭제된 ID에 일치하는 이력 연결 신호만 명시적으로 정리하며, `manual/agent/alert/market_review` 등 약한 참조 신호는 ID가 우연히 겹쳤다는 이유만으로 삭제되지 않습니다. 목록 API는 `source_report_id`와 `trace_id`로 typed filter를 지원합니다. `task_id`, `alert_trigger_id` 등 이후의 연관 필드는 우선 `metadata`에 넣으며, P1에서는 독립 열을 추가하지 않고 typed filter도 제공하지 않으며, 이후 연동 단계에서 독립 계약으로 승격합니다. JSON 필드, 긴 텍스트 필드와 표시용 짧은 텍스트 필드(`stock_name/source_agent/trigger_source/action_label`)는 기록 전에 신호 전용 마스킹을 거칩니다. 이는 민감한 key, Bearer, Authorization/Cookie header 또는 할당, token 형태 문자열, 기타 민감 할당, webhook URL, URL userinfo 및 민감한 query/fragment 파라미터가 붙은 URL을 포괄합니다. 일반 근거 URL은 출처 추적이 가능하도록 유지되며, 긴 텍스트에는 진단 텍스트의 300자 잘림을 적용하지 않습니다. `trace_id`는 같은 출처 중복 제거용 식별 필드이므로, 마스킹될 민감한 credential이 포함되어 있으면 API는 손상된 redaction 값을 저장하는 대신 요청을 거부합니다.

이 API들은 기존 `/api/v1/*` 관리자 인증을 상속합니다. `ADMIN_AUTH_ENABLED=true`이면 유효한 관리자 세션 Cookie가 반드시 있어야 하며, 이 기능은 별도의 인증 방식을 추가하지 않습니다.

#1390 P4는 Web에서 기존 `DecisionSignal` API를 연결합니다. #1756 이후 사이드바의 "AI 제안"(AI 建议) 진입점 `/decision-signals`는 여전히 구조화된 결정 신호의 중앙 조회 진입점이며, 기본적으로 `status=active` 신호를 표시하고 시장, 종목 코드, 동작, 시장 단계, 출처, 출처 리포트 ID와 상태로 필터링할 수 있습니다. 타임라인 영역에는 profile filter가 새로 추가되어 list API의 server-side `decision_profile` 조회를 재사용하며, `unknown`은 legacy `NULL` 행을 필터링하고 표시하는 데만 쓰입니다. 일반 고급 목록에는 profile filter를 추가하지 않습니다. 페이지에는 종목 코드로 최신 active 신호를 조회하는 진입점도 있습니다. 카드, 상세와 타임라인 표시는 정식 `decision_profile` 필드를 우선 읽고, 필드가 없을 때만 legacy metadata로 fallback합니다. 명시적 `null`, 이력 누락 또는 유효하지 않은 profile은 unknown으로 표시됩니다. 신호 상세에는 동작, 스타일, 신뢰도/점수, horizon, plan_quality, market_phase, 가격 계획, 위험, 관찰 조건, 출처 리포트와 데이터 품질이 표시됩니다. Web에서는 신호를 `closed`, `invalidated` 또는 `archived`로만 표시할 수 있으며, terminal 상태를 active로 되돌리는 기능은 제공하지 않습니다.

#1390 P5는 신호 수준 피드백, 사후 평가와 통계 sidecar를 새로 추가하며, `decision_signals` 주 테이블을 확장하지 않고 `analysis_history_id`에 연결된 `BacktestResult`도 재사용하지 않습니다. `decision_signal_feedback`은 `signal_id`별로 최신 `useful|not_useful` 피드백, 선택적 이유/메모와 출처를 저장합니다. `decision_signal_outcomes`는 `(signal_id, horizon, engine_version)`별로 사후 결과를 멱등적으로 저장하며, 현재 `engine_version=decision-signal-v1`입니다. Outcome은 평가 시점에 `action/market/market_phase/source_type/source_agent/plan_quality/data_quality_level/holding_state` 등의 통계 차원을 고정하므로, 과거 통계는 이후 live join에 의해 바뀌지 않습니다. 과거 리포트를 삭제할 때는 먼저 `source_type=analysis`이면서 삭제된 이력 ID에 연결된 신호를 찾은 뒤, 해당 feedback/outcome 하위 테이블을 정리합니다.

P5 사후 평가는 일봉으로 검증 가능한 `1d/3d/5d/10d`만 지원하며, 윈도우 의미는 anchor 이후 1/3/5/10개의 `StockDaily` 거래 bar입니다. `DecisionSignalService._horizon_days()`의 달력일 기준 만료 의미는 재사용하지 않습니다. `anchor_date`는 `metadata.market_phase_summary.session_date`를 우선 읽고, 없으면 `created_at.date()`를 사용합니다. anchor 당일에는 반드시 `StockDaily.close`가 있어야 하며, 이전 거래일로 거슬러 가지 않습니다. 동작 매핑은 `buy/add -> up`, `hold -> not_down`, `reduce/sell/avoid -> not_up`입니다. `watch/alert`, `intraday/swing/long`, anchor 가격 없음, forward bars 부족 등은 `eval_status=unable`과 명확한 `unable_reason`을 기록합니다. anchor 가격 없음, 유효하지 않은 anchor 가격, forward bars 부족, 윈도우 종가 없음/유효하지 않음은 복구 가능한 unable로, 이후 기본 재실행 시 데이터가 채워지면 다시 평가됩니다. 방향성이 없는 동작, 지원하지 않는 horizon과 anchor date 없음은 종료 상태 unable로, 기본적으로 멱등적으로 건너뜁니다. 자동 추출 런타임은 `portfolio_context.quantity`를 추가로 받을 수 있으며, 저민감 `holding_state=holding|empty|unknown`만 metadata에 기록해 사후 스냅샷에 사용하고, 수량, 계좌 또는 원가는 저장하지 않습니다.

P5는 Web `/decision-signals` 페이지의 필터 영역 아래에 현재 outcome engine의 전체 통계 카드를 표시합니다. 상세 서랍은 필요할 때 해당 신호의 outcomes를 읽고, useful/not useful 피드백을 제출할 수 있습니다. 이 페이지는 새 내비게이션 페이지를 추가하지 않고, BacktestPage에 들어가지 않으며, 백그라운드 예약 작업도 추가하지 않습니다. 사후 계산은 `POST /api/v1/decision-signals/outcomes/run`으로 명시적으로 트리거합니다. 일괄 실행은 기본적으로 outcome이 없는 신호를 먼저 처리한 뒤 복구 가능한 unable을 재시도하므로, 이미 완료되었거나 종료 상태 unable인 최신 신호가 `limit`을 오래 차지하지 않습니다.

#1758은 같은 `GET /api/v1/decision-signals/outcomes/stats` 응답에 `profile_calibration`을 추가하여, decision profile, profile + action, profile + horizon, profile + market phase, profile + frozen data quality와 profile source별로 구조화된 그룹을 반환합니다. 각 그룹은 독립적으로 `completed >= 30`을 요구하며, 부족하면 counts만 유지하고 5개의 기술 지표는 모두 `null`을 반환합니다. Web은 표본 수와 "표본 부족, 관찰용으로만 참고하세요."(样本不足，仅供观察。)만 표시하며, 스타일 순위를 매기거나 추천하지 않습니다. 적중/미적중률의 분모는 `hit + miss`, 평가 불가율의 분모는 total입니다. 최대 불리 변동은 outcome에 이미 저장된 `start_price/min_low/max_high`로만 계산하며 시세 조회를 트리거하지 않습니다. `decision_profile`과 metadata 기반 `profile_source`는 조회 시점에 연결된 신호의 현재 귀속이며, action, horizon, market phase, data quality는 계속 outcome에 고정된 값을 사용합니다. 새 outcome의 data quality는 summary에 명시적 level이 없을 때만 정규화된 metadata level로 fallback하며, 기존 outcome은 조용히 다시 쓰이지 않습니다. Web은 기존 통계 요청과 Card를 재사용하며, 보수/균형/공격 및 동작별/기간별 두 가지 사용자 보기만 제공합니다. 옛 백엔드에 새 필드가 없어도 기존 통계는 여전히 사용할 수 있습니다. 전체 기준은 [DecisionSignal 결정 신호 전용 문서](decision-signals.md)를 참고하세요.

보유 포지션 페이지는 AI 제안을 비차단 보강 요소로 비동기 로딩합니다. 포트폴리오 스냅샷과 위험 모듈이 먼저 기존 로직대로 렌더링된 뒤, 현재 스냅샷의 고유 보유 종목별로 `GET /api/v1/decision-signals/latest/{stock_code}?market=<market>&limit=1`을 호출해 latest active 신호를 조회합니다. 더 이상 `holding_only=true` 범용 목록을 페이지 단위로 스캔하지 않으며, 고정 페이지 수에 의한 잘림도 없습니다. 개별 보유 종목의 latest 조회가 실패하면 페이지는 이미 불러온 다른 신호를 유지하고 눈에 보이는 강등 안내를 표시합니다. 일치하는 신호가 없으면 보유 행에 빈 자리 표시를 보여 줍니다. 매칭 로직은 Web의 종목 코드 동등 규칙을 재사용하며, A주 `600519/SH600519/600519.SH`, 홍콩 주식 `00700/HK00700/00700.HK`와 미국 주식의 대소문자 ticker를 포괄합니다.

#1390 P6는 `DecisionSignal`을 경보, 알림과 포트폴리오 위험에 재사용하며, 테이블, 마이그레이션 또는 설정을 추가하지 않습니다. 실제 종목 수준 경보가 트리거되면 같은 대상의 latest active 신호를 우선 연결하고, 저민감 `decision_signal_summary`를 `alert_triggers.diagnostics`에 기록합니다. active 신호가 없으면 worker는 최소한의 `source_type=alert`, `action=alert` 신호만 만들며, `trace_id=alert-rule-<hash>`는 같은 출처 재시도의 best-effort 멱등 중복 제거에만 쓰이고 active 신호 본체를 덮어쓰지 않습니다. 또한 단계 간 중복을 피하기 위해 `market_phase`를 기록하지 않습니다. 경보 알림과 분석 알림은 요약의 `action/horizon/reason/watch_conditions/risk_summary/source_report_id` 등 공개 필드만 인용하며, 알림이 실패해도 trigger나 신호 기록에는 영향을 주지 않습니다. `GET /api/v1/portfolio/risk`에는 `decision_signal_risk` 집계 블록이 추가되며, 현재 보유 포지션의 active `sell/reduce/alert` 신호만 집계하고 `avoid/buy/add/hold/watch`는 명시적으로 제외합니다. 신호 조회가 실패하면 위험 API는 fail-open으로 동작하고, Web 위험 영역에는 강등 상태가 표시됩니다.

#1390 P7의 정리 문서는 [DecisionSignal 결정 신호 전용 문서](decision-signals.md)를 참고하세요. #1756은 `DECISION_SIGNAL_*` 설정이나 런타임 스위치를 추가하지 않지만, `decision_signals`에 nullable `decision_profile` 필드, API 요청/응답 필드와 profile-aware index를 추가합니다. existing SQLite는 열이 없을 때만 `ALTER TABLE ADD COLUMN`을 실행하며, 테이블을 drop/rebuild하지 않고 옛 index도 삭제하지 않습니다. 마이그레이션은 profile-aware index를 멱등적으로 만들고, `metadata_json`을 row-by-row로 방어적으로 파싱하여 유효한 `metadata.decision_profile`만 소급 기록하며, invalid JSON, object가 아닌 값 또는 유효하지 않은 profile은 `NULL`로 둡니다. 현재 롤백 방법은 해당 코드를 revert하는 것입니다. 롤백하면 신호 추출과 기록은 중단되며, 기존 리포트 저장, 경보 트리거, 알림 발송과 포트폴리오 위험 주 흐름은 신호 풀에 의존하지 않고 계속 동작합니다. 과거 signal, feedback과 outcome 데이터는 자동으로 정리되지 않습니다.

일반 개별 종목 과거 리포트 상세에는 해당 리포트에서 추출한 `source_type=analysis` 신호를 더 이상 내장 표시하지 않으며, 리포트 상세를 연다고 해서 `source_report_id=<recordId>` 신호 조회를 보내지도 않습니다. 구조화된 AI 제안을 보려면 `/decision-signals` 페이지에서 출처 리포트 ID로 필터링하거나, `/decision-signals?sourceReportId=<recordId>` deep link를 열거나, 종목별로 조회하세요. 출처 리포트 ID를 입력하거나 이 URL 파라미터를 사용하면 Web은 `source_type=analysis + source_report_id=<recordId>` 정확 조회를 보내며, 옛 리포트의 best-effort 지연 소급 기록 의미를 유지하기 위해 기본 `status=active` 등 다른 목록 필터는 겹쳐 적용하지 않습니다.

## 백테스트 기능

백테스트 모듈은 과거 AI 분석 기록을 자동으로 사후 검증하여 분석 제안의 정확도를 평가합니다.

### 동작 원리

1. 쿨다운 기간(기본 14일)이 지난 `AnalysisHistory` 기록 선택
2. 분석일 이후의 일봉 데이터(전방 캔들) 조회
3. 매매 제안으로 예상 방향을 추론하고 실제 흐름과 비교
4. 익절/손절 도달 여부를 평가하고 실행 수익을 시뮬레이션
5. 전체와 개별 종목 두 차원의 성과 지표로 집계

### 매매 제안 매핑

| 매매 제안 | 포지션 추론 | 예상 방향 | 성공 조건 |
|---------|---------|---------|---------|
| 买入/加仓/strong buy | long | up | 상승폭 ≥ 중립 구간 |
| 卖出/减仓/strong sell | cash | down | 하락폭 ≥ 중립 구간 |
| 持有/持有观察/震荡观望/洗盘观察/hold/hold and watch/range-bound watch/shakeout watch | long | not_down | 유의미한 하락 없음 |
| 观望/等待/wait | cash | flat | 가격이 중립 구간 안에 있음 |

### 설정

`.env`에서 다음 변수를 설정합니다(모두 기본값이 있으며 선택 사항).

| 변수 | 기본값 | 설명 |
|------|-------|------|
| `BACKTEST_ENABLED` | `true` | 매일 분석 후 백테스트를 자동 실행할지 여부 |
| `BACKTEST_EVAL_WINDOW_DAYS` | `10` | 평가 윈도우(거래일 수) |
| `BACKTEST_MIN_AGE_DAYS` | `14` | N일 이전의 기록만 백테스트하여 데이터 불완전 문제를 피함 |
| `BACKTEST_ENGINE_VERSION` | `v1.1` | 엔진 버전 번호, 로직을 업그레이드할 때 결과를 구분하는 데 사용 |
| `BACKTEST_NEUTRAL_BAND_PCT` | `2.0` | 중립 구간 임계값(%), ±2% 이내는 횡보로 간주 |

### 장중 백테스트 기준

기본값 `BACKTEST_ENGINE_VERSION=v1.1`에서는 `intraday`, `lunch_break`, `closing_auction` 분석이 거래일 T의 종가를 평가 진입 기준점으로 삼고, 다음 거래일부터 전방 캔들을 가져오며, 이미 발생한 T-1 → T 등락은 계산에 넣지 않습니다. 장전 `premarket`은 여전히 T-1 종가를 기준점으로 합니다. 이는 일봉 평가 기준이며, 장중 분석 가격으로 체결했다는 뜻이 아닙니다. `BACKTEST_ENGINE_VERSION=v1`을 명시적으로 설정하면 옛 장중 T-1 시작점으로 돌아갈 수 있으며, 결과는 엔진 버전별로 격리되어 기본 조회에 v1 결과가 섞이지 않습니다.

롱 포지션 계획의 손절가는 반드시 평가 진입가보다 낮아야 하고, 익절가는 반드시 평가 진입가보다 높아야 합니다. 제공된 목표 중 하나라도 유효하지 않으면 원래 가격대와 방향 평가는 유지하되 `simulated_exit_reason=invalid_targets`로 표시하고, 시뮬레이션 청산가, 시뮬레이션 수익과 두 도달 플래그는 모두 비우며, 시뮬레이션 수익 평균이나 익절/손절 트리거율에는 포함하지 않습니다. 이 검증은 명시적 v1에도 적용되며, v1 폴백은 옛 시작점 기준만 복원합니다. 수정 전에 이미 저장된 결과는 자동으로 다시 계산되지 않으며, 백테스트 API의 `force=true`로 다시 평가할 수 있습니다.

Skill 의견 평가도 같은 장중 시작 기준을 사용하며, 새 기록은 `skill-opinion-outcome-v1.1`로 표시되어 옛 버전 결과와 격리됩니다.

### 자동 실행

백테스트는 매일 분석 흐름이 끝난 뒤 자동으로 트리거됩니다(비차단, 실패해도 알림 푸시에는 영향 없음). API로 수동 트리거할 수도 있습니다.

### 평가 지표

| 지표 | 설명 |
|------|------|
| `direction_accuracy_pct` | 방향 예측 정확도(예상 방향과 실제가 일치) |
| `win_rate_pct` | 승률(승 / (승+패), 중립 제외) |
| `avg_stock_return_pct` | 평균 종목 수익률 |
| `avg_simulated_return_pct` | 평균 시뮬레이션 실행 수익률(익절/손절 청산 포함) |
| `stop_loss_trigger_rate` | 손절 트리거율(손절을 설정한 기록만 집계) |
| `take_profit_trigger_rate` | 익절 트리거율(익절을 설정한 기록만 집계) |

---

## 로컬 WebUI 관리 화면

WebUI는 FastAPI API 서비스와 같은 서비스 프로세스를 공유하며, 시작한 뒤 브라우저에서 설정 관리, 수동 분석, 작업 진행 상황 확인, 과거 리포트, 백테스트, 보유 포지션 관리와 스마트 가져오기 등을 할 수 있습니다. 인증, 클라우드 서버 접속과 API 호출 세부 사항은 아래 설명을 참고하세요.

### FastAPI API 서비스

FastAPI는 RESTful API 서비스를 제공하며, 설정 관리와 분석 트리거를 지원합니다.

### 시작 방법

| 명령 | 설명 |
|------|------|
| `python main.py --serve` | API 서비스 시작 + 전체 분석 1회 실행 |
| `python main.py --serve-only` | API 서비스만 시작; 분석을 수동으로 트리거할 수 있고 설정에서 활성화된 예약 작업을 복구하지만, 시작 시 즉시 분석하지는 않음 |

### 기능 특징

- 📝 **설정 관리** - 관심 종목 목록 조회/수정
- 🗂️ **홈 3가지 보기** - 홈에는 「이력 / 관심 / 오늘」(历史 / 自选 / 今日) 작업 영역이 있으며 기본적으로 이력 보기로 들어갑니다. 모바일 서랍 안의 세 목록은 각각의 내부 뷰포트가 세로 터치 스크롤을 받으므로 외부 카드가 제스처를 끊지 않으며, 데스크톱에서는 카드 경계 클리핑을 유지합니다. 관심 종목 행은 마우스나 키보드로 확인된 최신 분석 상세를 열 수 있으며, 안내는 항상 현재의 조회 중, 조회 실패 또는 상세 없음 확인 상태를 따릅니다. 모든 stock-bar 요청과 작업 완료 후의 데이터 새로 고침은 시작 시 확인 대기 상태로 들어가며, 다시 확인하거나 상태를 알 수 없는 동안에는 옛 stock-bar나 fallback 리포트를 열지 않습니다. 관심 페이지 새로 고침은 목록과 상세 상태를 함께 재시도하고, 종목별 상세 보충 조회는 고정 동시성 상한을 사용하며, 새로 고침이나 페이지 상태 전환 시 무효해진 배치를 취소합니다. 전체 또는 "오늘 미분석"(今日未分析) 종목만 일괄 제출할 수 있습니다
- 📌 **작업 패널 접기** - 홈 작업 패널은 접기/펼치기가 가능하며, 접으면 pending/processing 요약을 유지하고 사이드바 공간을 관심 종목 목록에 더 내어 줍니다. 접힘 상태는 현재 페이지 세션 동안 유지됩니다
- 🧭 **화면 언어 전환** - 로그인 상태와 로그아웃 상태 모두에서 화면 언어를 빠르게 전환할 수 있으며(`zh` / `en`), `REPORT_LANGUAGE`와는 독립적으로 정적 UI 문구와 내비게이션 골격에 적용됩니다. 종목 스크리닝 페이지의 컨트롤, 작업 상태, 이력 기록과 금액 단위도 화면 언어에 따라 바뀝니다. 회사명, 사용자 정의 전략과 데이터 소스가 반환한 분석 텍스트는 원문을 유지합니다. 홈 전략 선택기와 종목 질의 페이지의 전략 선택 영역은 내장 전략의 이름과 설명을 영어로 표시합니다. 같은 ID 전략의 이름과 설명은 각각 내장 원문과 여전히 같을 때만 번역하며, 그렇지 않으면 API가 반환한 원문을 유지합니다. 종목 질의 페이지의 빠른 질문은 메시지 원문 그대로 발송되며, 아직 화면 언어에 따라 번역되지 않습니다.
- 🚀 **빠른 분석** - API로 개별 종목 분석을 트리거합니다. 홈에는 "시장 장 마감 리뷰"(大盘复盘) 버튼과 1회용 시장 선택기도 있어, Docker/server 모드에서 서버 기본값 또는 임시로 선택한 하나/여러 시장 기준으로 백그라운드에서 장 마감 리뷰를 트리거할 수 있습니다
- 🎯 **전략 선택** - 홈에서 분석 전략 skill을 명시적으로 선택할 수 있습니다. `skills`를 전달하지 않으면 시스템 기본 전략으로 실행하여 기존 동작과의 호환성을 유지하기 쉽습니다
- 🧪 **오늘 상태/작업 새로 고침 디바운스** - 홈의 「오늘」과 「관심」은 시간대를 인식하는 이력 구간 판단으로 페이지 단위 이력 조회를 보냅니다. 작업 완료 후에는 가장 최근의 stock bar 새로 고침이 성공해야만 실패 상태를 지우므로, 옛 요청이 순서가 뒤바뀌어 새 상태를 덮어써 중복 제출이 일어나는 것을 막습니다
- 🧭 **첫 설정 안내** - 홈은 읽기 전용 설정 상태를 읽어, LLM 주 채널이나 관심 종목 등 기본 항목이 없으면 빠진 항목을 알려 주고 시스템 설정으로 안내합니다
- 📊 **실시간 진행 상황** - 분석 작업 상태가 실시간으로 갱신되며 여러 작업의 병렬 실행을 지원합니다. 일반 분석 경로는 LLM 단계에 들어가면 LiteLLM 스트리밍 생성을 우선 시도하고, 작업 SSE로 더 세분화된 `message/progress`를 되돌려 보냅니다
- 🧪 **종목 스크리닝 작업 복구 가능** - 종목 스크리닝 구현은 AlphaSift를 참고했습니다. 페이지에서 백그라운드 작업을 제출하면 스냅샷, 후보 컨텍스트, LLM 재정렬과 최종 보강 등의 단계를 폴링하며, 다른 페이지로 갔다가 돌아와도 현재 작업 진행 상황이나 최종 결과를 복구합니다. 핫이슈 순위 새로 고침은 종목 스크리닝과 동시에 진행할 수 있고, 상세는 테마를 선택한 뒤 필요할 때 불러옵니다. 구성 종목은 Eastmoney와 Tonghuashun(同花顺)을 병렬로 시도하며, DSA 검색 서비스를 직접 재사용해 최근 소식을 보충할 수도 있습니다. 5분 이내의 반복 종목 스크리닝은 기본적으로 가장 최근에 성공한 스냅샷을 재사용합니다. 매 실행마다 점수 차가 제한된 근접 점수 풀에서 서로 다른 조합을 만들 수 있으며, 뚜렷이 앞선 후보는 여전히 보호되고 하드 필터, 위험 제약과 점수는 영향을 받지 않습니다
- 🗂️ **시장 장 마감 리뷰 작업 가시성** - 홈에서 시장 장 마감 리뷰를 트리거하면 `task_id`를 반환하고 `GET /api/v1/analysis/status/{task_id}`를 폴링하여, 진행 중/완료/실패 상황에서 눈에 보이는 피드백을 주며, 실패하면 오류 내용을 그대로 보여 줍니다
- 🗂️ **시장 장 마감 리뷰 이력 독립 진입점** - 시장 장 마감 리뷰 이력은 전용 진입점을 통해 일반 개별 종목 이력과 분리됩니다. `stock_code=MARKET` + `report_type=market_review`로 시장 장 마감 리뷰 기록을 바로 조회하고 재생하는 것을 권장합니다
- **리포트 표 읽기** - 개별 종목 전체 리포트와 시장 장 마감 리뷰의 Markdown 표는 셀 안에서 긴 텍스트를 줄바꿈해 표시합니다. 열이 많으면 가로로 스크롤해 나머지 열을 볼 수 있습니다.
- **가격대 차트** - Web 또는 데스크톱 앱에서 저장된 개별 종목 리포트를 열고, 「저격 가격대」(狙击点位) 카드 오른쪽 상단의 「가격대 차트」(价格点位图)를 클릭해야만 필요할 때 일봉 시세를 요청합니다. 기본적으로 최근 `60D`를 표시하며(`20D` / `40D` / `60D` / `全部`(전체) 전환 지원, 여기서 `全部`는 이번 일봉 응답이 반환한 모든 거래일), MA5, MA20, 선택적 주 차트 오버레이(MA60, BOLL, 기본 꺼짐), 기본적으로 꺼져 있는 보조 지표 패널(`RSI(14)` / `MACD` / `KDJ`), 정량 진단 배지(손익비, RSI, BOLL 밴드폭/수렴, MACD, MA20 이격도, 연환산 변동성, 최대 낙폭, ATR%), 그리고 해석 가능한 이상적 매수, 2차 매수, 손절, 익절 가격대를 겹쳐 보여 줍니다. 리포트에 저장된 가격과 현재 시세 사이에 뚜렷한 가격 스케일 차이가 있으면, 수정주가 시세와 옛 리포트 가격대가 잘못 겹치는 것을 피하기 위해 차트는 시세 흐름은 유지하되 기준선을 숨기고 안내를 표시합니다. 하위 데이터 소스가 종가로 채운 합성 OHLC(`ohlc_synthesized=true`)나 수정되지 않은 과거 데이터(`price_adjustment=unadjusted`)만 반환하면, 차트는 위조된 시가/고가/저가 구간을 자동으로 숨기거나 일간 파생 통계와 기술 지표 곡선을 일시 중지하고 상태 안내를 표시합니다. 시세가 비어 있거나 불러오기에 실패하면 「다시 불러오기」를 클릭할 수 있습니다. 이 기능은 설정이 필요 없습니다.
- 🧾 **시장 장 마감 리뷰 이력 재사용 가능** - 시장 장 마감 리뷰 작업은 분석 이력에 영구 저장되며 `report_type`은 `market_review`입니다. 이력 목록/상세에서 해당 Markdown이나 상세 페이지를 바로 열 수 있으며, 분석을 다시 트리거해 재계산하지 않습니다
- 🧭 **시장 위치 카드** - A주 일반 분석 리포트는 시장 테마 계층과 개별 종목 위치 계층을 표시하여, 시장 주도 흐름, 주요 관련 테마, 테마 단계, 개별 종목 위치와 누락된 근거를 구분합니다
- 🧩 **입력 데이터 블록 가시화** - 일반 분석 리포트는 이력 상세, 동기 응답과 completed 작업 상태에서 저민감 `AnalysisContextPack` overview를 반환하며, Web 리포트 페이지는 전략 가격대와 뉴스 다음에 데이터 블록 상태, 출처, 누락 원인과 강등 요약을 기본적으로 접어서 표시합니다
- 💬 **종목 질의 주 논의 대상** - 서버는 명확한 코드나 인덱스에서 유일한 이름을 받아들인 뒤 대상을 저장합니다. 일반적인 후속 질문, 새로 고침, 다시 열기와 세션 전환 시 서버에서 복구합니다. 명확히 종목을 바꿀 때만 주 대상을 갱신하며, 비교는 이번 회차의 범위만 넓히고 처음 비교할 때 임의로 하나를 고르지 않습니다. 리포트에서의 이동은 힌트일 뿐 확정 상태를 스스로 만들지 않습니다. 모델이 실패하거나 중지되어도 이미 받아들인 대상은 취소되지 않습니다.
- 🧠 **세션 수준 Skill 선택** - 종목 질의 세션은 현재 Skill 선택을 영구 저장합니다. 새로 고침하거나 세션을 전환하면 각자의 선택을 복구하며, 새 세션은 계속 서버 기본 Skill을 사용합니다
- **세션을 알림 채널로 보내기** - 종목 질의 페이지에서 「발송」을 클릭하면, 하나의 채널이라도 발송에 성공하면 페이지에 성공으로 안내됩니다. 노이즈 감소 규칙으로 발송을 건너뛰면 페이지에 이유가 설명됩니다. 모든 채널이 발송에 실패하면 서비스 로그를 확인한 뒤 다시 시도하세요. 아직 채널을 설정하지 않았다면 설정에서 추가하세요.
- 📈 **백테스트 검증** - 과거 분석의 정확도를 평가하고 방향 승률과 시뮬레이션 수익을 조회합니다
- 🔗 **API 문서** - `/docs`에 접속해 Swagger UI를 확인합니다

### 이번 변경과 관련된 제품 동작

- Web 언어 상태는 2계층 메커니즘을 사용합니다: `dsa.uiLanguage`(브라우저에 영구 저장)와 `REPORT_LANGUAGE`(리포트 및 종목 질의 기본 출력)는 분리되어 있습니다.
  - `dsa.uiLanguage`는 WebUI 문구와 내비게이션 언어(`zh` / `en`)만 결정하며, 값의 우선순위는 로컬 영구 저장 값 -> 브라우저 언어 -> 기본값 `zh`입니다.
  - `REPORT_LANGUAGE`는 리포트 텍스트, 종목 약칭 현지화, 리포트 페이지 고정 문구, 그리고 `context.report_language`를 제공하지 않은 Agent Chat 답변(`zh` / `en` / `ko`)을 제어합니다.
- 페이지 언어 전환은 사용자 경험 개선이며, 회귀 검증 근거 기록 범위에 속하지 않습니다. 스크린샷과 명령은 PR 절차에 따라 PR 설명에 따로 관리하세요.
- 이번 변경은 요청 수준의 리포트 언어 재정의 파라미터만 추가하며, `provider`/`model`/`base_url`의 설정 마이그레이션과 정리 로직은 바꾸지 않습니다.

### API 엔드포인트

| 엔드포인트 | 메서드 | 설명 |
|------|------|------|
| `/api/v1/analysis/analyze` | POST | 종목 분석 트리거 |
| `/api/v1/analysis/market-review` | POST | 백그라운드에서 시장 장 마감 리뷰 트리거; 요청 본문에 `{"send_notification": true, "region": "cn,us"}`를 넣을 수 있음; `region`은 이번 요청에만 적용되며, `main.py --market-review` 및 `bot`과 같은 `GeminiAnalyzer/SearchService/NotificationService` 조립 의미를 재사용 |
| `/api/v1/analysis/tasks` | GET | 작업 목록 조회 |
| `/api/v1/analysis/tasks/stream` | GET (SSE) | 작업 실시간 상태 스트림 구독; `task_progress`는 선택적으로 `flow_event` 증분 실행 흐름 이벤트를 포함 |
| `/api/v1/analysis/tasks/{task_id}/flow` | GET | active task의 실행 흐름 스냅샷 조회 |
| `/api/v1/analysis/status/{task_id}` | GET | 작업 상태 조회 |
| `/api/v1/screening/screen/tasks` | POST | 백그라운드에서 종목 스크리닝 작업 제출(먼저 `SCREENING_ENABLED`를 켜야 함) |
| `/api/v1/screening/screen/tasks/{task_id}` | GET | 종목 스크리닝 작업 상태와 완료 결과 조회 |
| `/api/v1/history` | GET | 분석 이력 조회 |
| `/api/v1/history/{record_id}/share-image` | GET | 브라우저용 과거 리포트 PNG 공유 이미지 생성, 사용 가능한 `MD2IMG_ENGINE` 필요 |
| `/api/v1/history/{record_id}/share-image-html` | GET | Electron 데스크톱 앱 내장 Chromium 캡처용 제한된 공유 이미지 HTML 생성 |
| `/api/v1/history/{record_id}/diagnostics` | GET | 과거 리포트 실행 진단 요약과 마스킹된 복사용 텍스트 조회 |
| `/api/v1/history/{record_id}/flow` | GET | 과거 리포트 실행 흐름 스냅샷 조회, 일반 개별 종목과 `MARKET/market_review` 시장 장 마감 리뷰가 같은 계약을 재사용 |
| `/api/v1/decision-signals` | POST | 결정 신호를 명시적으로 생성하거나 같은 출처 키로 중복 제거, `{ item, created }` 반환 |
| `/api/v1/decision-signals` | GET | 결정 신호 페이지 단위 조회, 종목, 시장, 동작, 단계, 스타일, 출처, 상태, 시간 범위와 cache-only 보유 포지션 필터 지원 |
| `/api/v1/decision-signals/outcomes/run` | POST | 신호 사후 평가를 명시적으로 트리거, 기본적으로 completed/종료 상태 unable은 건너뛰고 복구 가능한 unable은 다시 계산하며, `force=true`이면 다시 계산해 덮어씀 |
| `/api/v1/decision-signals/outcomes` | GET | 신호 사후 결과 페이지 단위 조회 |
| `/api/v1/decision-signals/outcomes/stats` | GET | 현재 사후 평가 엔진 통계 조회, 기본적으로 archived 신호 제외 |
| `/api/v1/decision-signals/{signal_id}/outcomes` | GET | 단일 신호의 현재 사후 평가 엔진 기준 결과 조회 |
| `/api/v1/decision-signals/{signal_id}/feedback` | GET | 단일 신호의 사용자 피드백 조회; 피드백이 없으면 `feedback_value=null` 반환 |
| `/api/v1/decision-signals/{signal_id}/feedback` | PUT | 단일 신호의 `useful|not_useful` 피드백 기록 또는 갱신 |
| `/api/v1/decision-signals/{signal_id}` | GET | 단일 결정 신호 조회, 읽기 전에 지연 만료 실행 |
| `/api/v1/decision-signals/{signal_id}/status` | PATCH | 결정 신호 상태와 선택적 metadata 갱신 |
| `/api/v1/decision-signals/latest/{stock_code}` | GET | 지정 종목의 최신 active 결정 신호 조회 |
| `/api/v1/usage/summary?period=today|month|all` | GET | 호출 유형과 모델 차원별로 LLM 호출 횟수와 Token 사용량 집계 |
| `/api/v1/usage/dashboard?period=today|month|all&limit=50` | GET | Token 사용량 대시보드 데이터 반환: 총량, Prompt/Completion 분리, 모델별 사용량, 호출 유형 분포와 최근 호출 상세; Web 진입점은 왼쪽 내비게이션의 "사용량"(用量) |
| `/api/v1/backtest/run` | POST | 백테스트 트리거 |
| `/api/v1/backtest/results` | GET | 백테스트 결과 조회(페이지 단위) |
| `/api/v1/backtest/performance` | GET | 전체 백테스트 성과 조회 |
| `/api/v1/backtest/performance/{code}` | GET | 개별 종목 백테스트 성과 조회 |
| `/api/v1/stocks/extract-from-image` | POST | 이미지에서 종목 코드 추출(multipart, 타임아웃 60s) |
| `/api/v1/stocks/parse-import` | POST | CSV/Excel/클립보드 파싱(multipart file 또는 JSON `{"text":"..."}`, 파일≤2MB, 텍스트≤100KB) |
| `/api/health` | GET | 헬스 체크 |
| `/docs` | GET | API Swagger 문서 |

> 참고: `POST /api/v1/analysis/analyze`는 `async_mode=false`일 때 단일 종목만 지원합니다. 일괄 `stock_codes`에는 `async_mode=true`를 사용해야 합니다. 비동기 `202` 응답은 단일 종목에 대해 `task_id`를, 일괄 요청에 대해 `accepted` / `duplicates` 집계 구조를 반환합니다.
> 참고: `POST /api/v1/analysis/analyze`는 `skills`로 전략 skill ID 목록을 전달할 수 있으며, 전달하지 않으면 서버 기본 전략으로 실행합니다. 과거 호출과의 호환을 위해 `strategies` 필드도 호환 별칭으로 유지됩니다.
> 참고: `POST /api/v1/analysis/analyze`는 `analysis_phase=auto|premarket|intraday|postmarket`을 지원하며, 기본값은 `auto`입니다. `auto`가 아니면 이번 분석 단계와 파생 단계 표시만 재정의하며, 실제 거래 캘린더 시각은 바꾸지 않습니다. accepted response, 메모리 내 task status, 작업 목록과 SSE는 요청 단계를 되돌려 주며, 최종 리포트 단계는 `report.meta.market_phase_summary.phase`를 기준으로 합니다.
> 참고: `POST /api/v1/analysis/analyze`는 `report_language=zh|en|ko`를 지원하며, `reportLanguage`도 별칭으로 호환합니다. 전달하지 않으면 전역 `REPORT_LANGUAGE`(또는 환경의 `Config.report_language`)로 폴백합니다. 이 필드는 이번 분석의 리포트 텍스트, `report.meta.report_language`와 영구 저장된 표시에만 영향을 주며, 런타임 설정으로 영구 저장되지 않습니다.
> 참고: Web 홈의 전략 드롭다운은 명시적으로 선택 가능한 전략 진입점입니다. 사용자가 직접 선택하지 않으면 `skills`를 포함하지 않아 과거 클라이언트 동작과 일치하며, 전략을 선택하면 이 API로 전달되어 작업 상태와 이력 스냅샷에 유지됩니다.
> 참고: `POST /api/v1/analysis/market-review`는 백엔드와 CLI/Bot이 공유하는 설정 경로(`GeminiAnalyzer(config=...)`와 같은 검색/프롬프트 구성 진입점)를 사용합니다. Provider 호환 라우팅은 `litellm_model`, `llm_model_list`를 우선 식별해 사용하며, 설정되지 않았으면 legacy `GEMINI_*`, `OPENAI_*`, `ANTHROPIC_*`, `DEEPSEEK_*` 키로 폴백합니다. provider, Base URL 또는 LiteLLM 라우팅 의미를 추가/조정하지 않습니다.
> 참고: `POST /api/v1/analysis/market-review`는 추가로 `report_language=zh|en|ko`(별칭 `reportLanguage` 지원)를 지원합니다. 전달하지 않으면 마찬가지로 전역 `REPORT_LANGUAGE`로 폴백합니다. 이 파라미터는 이번 장 마감 리뷰 리포트 텍스트와 구조화 반환 필드의 언어 관련 내용에만 영향을 줍니다. Bot, schedule, CLI 또는 버튼으로 트리거한 `main.py --market-review`는 여전히 전역 설정을 따르며, 요청 수준 재정의 기능은 추가되지 않았습니다.
> 참고: `POST /api/v1/analysis/market-review`는 길이 1–64의 문자열 필드 `region`을 선택적으로 받을 수 있으며, `cn`, `hk`, `us`, `jp`, `kr`, `tw`, `both` 또는 쉼표로 구분한 유효한 비어 있지 않은 부분집합(예: `cn,us`)을 지원합니다. 요청 계층은 대소문자, 공백, 중복 항목과 시장 순서를 정규화합니다. 빈 문자열, 빈 token, 알 수 없는 token, `both`와 다른 시장의 혼용은 전체가 4xx를 반환하며, 부분 실행하거나 폴백하지 않습니다. 필드를 생략하면 계속 전역 `MARKET_REVIEW_REGION`을 읽습니다.
> 참고: 홈의 시장 선택기는 이번 Web 트리거에만 적용되며, 설정 읽기/저장 API를 호출하지 않고 LocalStorage에도 기록하지 않습니다. "서버 기본값"(服务器默认)을 선택하면 요청에서 `region`을 생략하며, UI는 Web Settings의 saved/display 값으로 런타임의 실제 시장을 추측하지 않습니다. 백엔드는 작업 제출 경계에서 유일한 canonical 실제 실행 값을 해석합니다. accepted 응답, pending/processing/completed 상태, 작업 목록, `task_created`/`task_started`/`task_progress`/`task_completed` SSE, 완료 상태 구조화 payload, 그리고 History 목록 항목의 `region`과 `context_snapshot.market_review_region`은 모두 이 값을 재사용합니다. 장기 `MARKET_REVIEW_REGION` 설정은 기존의 느슨한 필터/폴백 의미를 유지하며, CLI, Bot, schedule과 기본 `cn` 의미는 바뀌지 않습니다.
> 참고: `POST /api/v1/analysis/market-review`는 Web / 데스크톱 앱의 수동 트리거 진입점으로, 클릭하면 시장 장 마감 리뷰 작업을 바로 제출하며 `TRADING_DAY_CHECK_ENABLED=true`나 당일 관련 시장 휴장 때문에 단락되어 건너뛰지 않습니다. 예약 작업, GitHub Actions 수동 실행과 CLI 기본 진입점은 여전히 거래일 확인을 따르며, `--force-run` 또는 workflow `force_run`으로 재정의할 수 있습니다.
> 감사 근거: 우선순위와 폴백 의미는 `src/config.py`의 `Config._load_from_env()`를 기준으로 합니다(`LITELLM_CONFIG` > `LLM_CHANNELS` > legacy). 관련 회귀 테스트는 `tests/test_llm_channel_config.py`(설정 소스 해석)와 `tests/test_market_review_runtime.py`(공유 조립 경로)를 참고하세요. 이 API는 현재 단일 프로세스/단일 머신 수준의 중복 방지만 제공하므로, 다중 인스턴스로 배포한다면 외부 작업 큐나 분산 잠금으로 전역 멱등성을 보완해야 합니다.
> 참고: `POST /api/v1/analysis/market-review`를 트리거하면 리포트가 `report_type=market_review`로 이력 DB에 기록됩니다. `/api/v1/history` 또는 `/api/v1/history/{record_id}`를 바로 조회해 과거 Markdown을 가져올 수 있으므로 분석을 다시 트리거해 재계산할 필요가 없습니다.
> 참고: 이력 목록에 `report_type` 조회 파라미터가 새로 추가되었습니다. `stock_code=MARKET&report_type=market_review`로 시장 장 마감 리뷰 이력 집합만 따로 읽을 수 있으며, 일반 개별 종목 이력 로직과 완전히 분리됩니다.
> 참고: `POST /api/v1/analysis/market-review`의 작업 상태와 이력 영구 저장에는 모두 `market_review_payload`가 포함됩니다. 그중 `region`은 이번에 실제 실행된 canonical 시장 문자열이며, `market_scope`, `color_scheme`, `sections`, `sectors`, `concepts`, `news`, `market_light`, `indices` 등의 구조화 필드도 함께 포함됩니다. 여러 시장의 결과는 지역별로 `markets`에 저장됩니다. Web의 Markdown 렌더링, 이력 상세와 공유 이미지는 이 구조화 필드를 재사용하며, 구조화 필드가 비어 있거나 일부만 있으면 필드별로 원본 Markdown으로 폴백합니다.
> 참고: 실행 흐름 스냅샷 API는 `lanes/nodes/edges/events/summary` 통일 계약을 반환합니다. active task에 diagnostics가 없으면 skeleton flow를 반환하며, 작업 SSE가 이미 실제 `flow_event`를 받았다면 스냅샷에 최근 증분 이벤트가 포함됩니다. completed history는 `context_snapshot.diagnostics`와 `analysis_context_pack_overview`를 우선 사용해 전체 토폴로지를 구성합니다. `cancel_requested/cancelled`는 유효한 상태이며 failed로 매핑되지 않습니다.
> 참고: `market_review_payload`의 `breadth`는 시장 폭 데이터가 실제로 사용 가능할 때만 내려갑니다. 미국 주식/홍콩 주식이거나 API를 일시적으로 사용할 수 없으면 이 필드를 내려보내지 않습니다. 프론트엔드 표시 계층은 0을 보여 주는 대신 "필드 누락"에 따라 "데이터 없음"(暂无数据)으로 강등해야 합니다.
> 참고: 이 엔드포인트가 `task_id`를 반환하면 WebUI는 `GET /api/v1/analysis/status/{task_id}`를 폴링해 상태를 표시합니다. 상태가 `completed`이면 완료 안내(리포트가 생성되었고 설정에 따라 푸시됨)를 보여 주고, 상태가 `failed`이면 프론트엔드 오류 영역에 `error` 원인을 표시합니다.
> 참고: `GET /api/v1/history/{record_id}/diagnostics`는 이력 기록 기본 키 ID 또는 `query_id`를 지원하며, `normal/degraded/failed/unknown` 요약, 핵심 경로 구성 요소와 복사 가능한 마스킹된 `copy_text`를 반환합니다. 진단 스냅샷이 없는 옛 리포트는 `unknown`을 반환하며, 리포트 읽기에는 영향을 주지 않습니다.
> 참고: `GET /api/v1/history`의 목록 요약은 `stock_code`로 같은 종목의 이력을 페이지 단위로 조회할 수 있으며, 추세 판단, 분석 요약, 모델명과 분석 시점 가격/등락률 등의 선택 필드를 반환합니다. 스냅샷 필드가 없는 옛 기록은 빈 값을 반환합니다. `created_at`과 `/api/v1/history/stocks`의 `last_analysis_time`은 서버 시간대 오프셋이 붙은 ISO 8601 타임스탬프를 사용하며, 날짜 필터는 여전히 서버 로컬 날짜 기준으로 해석합니다. Web 리포트 페이지의 "이력 추세"(历史趋势) 서랍은 이 API를 재사용해 같은 종목의 이력을 불러옵니다.
> Web 홈과 이력 추세의 최근 30일, 최근 90일 필터는 모두 상하이 기준 당일 날짜에서 달력일 수를 거꾸로 계산합니다.
> 참고: `GET /api/v1/usage/dashboard`는 `llm_usage` 감사 테이블을 재사용하며, 설정 항목이나 데이터베이스 마이그레이션을 추가하지 않습니다. 이 API는 DB에 저장된 호출 횟수, Prompt/Completion/Total Token 집계, 모델별 사용량과 최근 호출 기록만 반환하며, 모델 컨텍스트 윈도우나 provider 메타데이터는 추론하지 않습니다.
> 참고(Issue #1520): 목록의 모델명 표시 필드는 이력 스냅샷의 `model_used`에서만 가져오며 과거 추적 표시에만 쓰입니다. 런타임 모델 라우팅(`litellm_model`, `llm_model_list`), Provider, Base URL과 설정 마이그레이션/정리 의미에는 영향을 주지 않습니다. 되돌리려면 이번 커밋을 롤백하면 되며, 운영 중인 이력 조회/서랍/API 경로의 호환성은 그대로 유지됩니다.
> 참고: 이력 상세, 동기 분석 응답과 completed 작업 상태는 `report.details.analysis_context_pack_overview`에 저민감 입력 데이터 블록 overview를 반환합니다. 그중 동기 분석 응답은 이번에 영구 저장된 `analysis_history.context_snapshot`에 의존하므로, `SAVE_CONTEXT_SNAPSHOT=false`이면 새 기록에서 overview가 반환된다고 보장하지 않습니다. `details.context_snapshot`에서는 이 최상위 필드를 제거하며, 전체 `AnalysisContextPack`이나 Prompt summary는 반환하지 않습니다.
> 종목 질의 상태: `POST /api/v1/agent/chat`, `/chat/stream`은 서버 세션 스냅샷으로 주 대상을 결정하며, `context.stock_code`를 사실로 취급하지 않습니다. 리포트 hint는 완전한 canonical／종목 또는 지수 유형이 일치할 때만 재사용합니다. detail, accepted와 non-stream 응답은 `active_stock_context`(code/name/canonical/type), `session_state_version`, `session_generation`을 제공합니다. 메시지, 명시적 Skill과 종목은 같은 수락 트랜잭션에서 커밋되며, 실행은 이 스냅샷을 소비할 뿐 종목을 역기록하지 않습니다. 명확한 종목 전환은 옛 대상의 부가 데이터를 지우며, 비교는 이번 회차의 명시적 scope만 넓힙니다. 금융 약어／거래소 조각이 종목 파라미터로 잘못 쓰이면 여전히 실제 scope guard가 거부하며, 도구 이름은 여전히 정확히 일치해야 합니다. 대상이 없는 일반 전략 질문은 빈 종목 scope를 사용하며, 모호하거나 확인할 수 없는 종목 전환은 일반적인 확인 질문을 반환합니다. `context.report_language`는 여전히 전역 `REPORT_LANGUAGE`보다 우선합니다. 알려진 generation은 요청과 함께 보낼 수 있으며, 충돌 시 SSE는 `session_state_conflict`를, non-stream은 409를 반환합니다. 새로 고친 뒤 직접 다시 시도하세요. 자동으로 재전송하지 않습니다. 옛 API에서 새 필드가 모두 없으면 Web은 미확인으로 표시하며 텍스트로 추측하지 않습니다. 일부 필드만 없으면 프로토콜 오류입니다. 옛 이력과 비파괴적 업그레이드／롤백은 [LLM 설정 가이드](LLM_CONFIG_GUIDE.md#종목-문답-세션-상태와-업그레이드)를 참고하세요.

> Skill 세션 상태: 최상위 `skills`가 요청 선택의 유일한 출처입니다. 생략／`null`이면 저장된 선택을 그대로 사용하고, 선택이 없으면 런타임 설정 기본값을 사용합니다. 명시적 `[]`는 비움을 저장하고 내장 기본값을 사용하며, 설정의 비어 있지 않은 Skill은 활성화하지 않습니다. 비어 있지 않은 목록은 기존 catalog 기준으로 정리하고 중복을 제거하며, 섞인 항목은 유효한 것만 유지하고, 모두 유효하지 않으면 상속하며 빈 상태를 기록하지 않습니다. `context.skills/strategies`는 제거되었습니다. 수락 트랜잭션은 메시지, 명시적 Skill과 종목을 함께 기록하며, 성공해야만 accepted를 보냅니다. detail의 `session_state.selected_skill_ids`는 여전히 미선택 `null`, 비움 `[]` 또는 저장된 목록을 각각 반환합니다. Web은 저장된 값과 제출 대기 초안을 구분합니다. 조작하지 않은 후속 질문은 선택을 생략하며, 충돌 시 초안을 저장된 값으로 위장하지 않습니다. 세션을 삭제하면 상태도 함께 삭제됩니다.
> 참고: `POST /api/v1/backtest/run`에 과거 분석 날짜로 후보를 필터링하는 `analysis_date_from` / `analysis_date_to`(`YYYY-MM-DD`) 요청 파라미터가 새로 추가되었습니다. `analysis_date_from > analysis_date_to`이면 API는 400 `invalid_params`를 반환합니다.
> 참고: 백테스트 실행은 성공했지만 새로 저장된 결과가 없으면 `BacktestRunResponse.message`는 읽을 수 있는 진단 설명을, `diagnostics`는 문제 해결용 컨텍스트(예: `empty_reason`, `analysis_date_from`, `analysis_date_to`, `eval_window_days`, `min_age_days`, `limit`)를 반환합니다.
> 참고: `GET /api/v1/backtest/results`, `GET /api/v1/backtest/performance`, `GET /api/v1/backtest/performance/{code}`도 함께 `analysis_date_from`, `analysis_date_to`를 지원하며, 전달하지 않으면 기존 동작을 유지합니다.

> 호환성 감사 근거:
> - 공식 출처: LiteLLM OpenAI-compatible provider 문서 <https://docs.litellm.ai/docs/providers/openai_compatible>; OpenAI Chat API 문서 <https://platform.openai.com/docs/api-reference/chat/create>; DeepSeek API 문서 <https://api-docs.deepseek.com/>.
> - 의존성 버전: 프로젝트 제약은 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`(`requirements.txt` 참고)이며, 위 호환 의미 회귀 테스트는 이 버전 범위에서 실행되었습니다.
> - 재확인 가능한 테스트:
>   - `tests/test_llm_channel_config.py`(설정 소스 우선순위와 provider/base url 매핑)
>   - `tests/test_market_review_runtime.py`(`build_market_review_runtime` 공유 조립 경로)
>   - `tests/test_analysis_api_contract.py`(`/api/v1/analysis/market-review` 계약과 작업 상태 경로)
> - 롤백/폴백: 새 경로에 문제가 있으면 먼저 과거 `LITELLM_MODEL`, `LITELLM_FALLBACK_MODELS`와 legacy `GEMINI_*` / `OPENAI_*` / `ANTHROPIC_*` / `DEEPSEEK_*`를 복원하거나, 데스크톱 앱 백업 또는 관리자 인증이 활성화된 Web의 `POST /api/v1/system/config/import`로 롤백한 뒤 재시작하세요. 런타임 수준에서는 `LITELLM_CONFIG` / `LLM_CHANNELS`를 일시적으로 비워 legacy 폴백을 트리거할 수 있습니다.

> 진행 스트림 안내: `GET /api/v1/analysis/tasks/stream`에는 `task_created / task_started / task_completed / task_failed` 외에 `task_progress` 이벤트가 새로 추가되었습니다. 일반 분석 경로는 "시세 준비 / 뉴스 검색 / 컨텍스트 정리 / LLM 생성 / 리포트 저장"(行情准备 / 新闻检索 / 上下文整理 / LLM 生成 / 报告保存) 등의 단계에서 `progress`와 `message`를 계속 갱신합니다. LiteLLM 스트리밍 반환은 서버 측에서 전체 텍스트를 누적하기만 하며, 최종 JSON 파싱에 성공한 뒤에야 과거 리포트를 영구 저장합니다. 첫 chunk 이전에 스트리밍을 사용할 수 없으면 원래의 비스트리밍 호출로 자동 폴백합니다. 일부 chunk가 생성된 뒤 실패하면 시스템은 먼저 같은 모델로 비스트리밍 재시도를 하고, 그래도 실패하면 기존의 주 모델->대체 모델 순서로 계속 시도합니다.  
> 작업 진행 콜백에 이상이 있어도 주 경로는 중단되지 않으며, 시스템은 경보를 warning 수준으로 올리고 서버 로그에 전체 예외를 출력해 SSE 푸시 중단 지점을 찾기 쉽게 합니다.
>  
> 참고: 이 기능은 런타임 SSE와 폴백 경로의 세부 사항이므로 전체 가이드(`full-guide*.md`)에 우선 기록하며, `README.md`에서는 상세한 동작 분기를 다루지 않습니다.

**호출 예시**:
```bash
# 헬스 체크
curl http://127.0.0.1:8000/api/health

# 분석 트리거(A주)
curl -X POST http://127.0.0.1:8000/api/v1/analysis/analyze \
  -H 'Content-Type: application/json' \
  -d '{"stock_code": "600519"}'

# 전략 전달(선택)
curl -X POST http://127.0.0.1:8000/api/v1/analysis/analyze \
  -H 'Content-Type: application/json' \
  -d '{"stock_code": "600519", "skills": ["bull_trend", "growth_quality"]}'

# 작업 상태 조회
curl http://127.0.0.1:8000/api/v1/analysis/status/<task_id>

# 오늘의 LLM 사용량 조회
curl "http://127.0.0.1:8000/api/v1/usage/summary?period=today"

# 오늘의 LLM 사용량 대시보드 조회
curl "http://127.0.0.1:8000/api/v1/usage/dashboard?period=today&limit=50"

# 백테스트 트리거(전체 종목)
curl -X POST http://127.0.0.1:8000/api/v1/backtest/run \
  -H 'Content-Type: application/json' \
  -d '{"force": false}'

# 백테스트 트리거(지정 종목)
curl -X POST http://127.0.0.1:8000/api/v1/backtest/run \
  -H 'Content-Type: application/json' \
  -d '{"code": "600519", "force": false}'

# 백테스트 트리거(분석 날짜 범위 기준)
curl -X POST http://127.0.0.1:8000/api/v1/backtest/run \
  -H 'Content-Type: application/json' \
  -d '{"analysis_date_from": "2026-05-01", "analysis_date_to": "2026-05-31", "limit": 100}'

# 백테스트 트리거(지정 종목 + 날짜 범위 + 강제 재실행)
curl -X POST http://127.0.0.1:8000/api/v1/backtest/run \
  -H 'Content-Type: application/json' \
  -d '{"code": "600519", "force": true, "analysis_date_from": "2026-05-01", "analysis_date_to": "2026-05-31"}'

# 전체 백테스트 성과 조회
curl http://127.0.0.1:8000/api/v1/backtest/performance

# 개별 종목 백테스트 성과 조회
curl http://127.0.0.1:8000/api/v1/backtest/performance/600519

# 백테스트 결과 페이지 단위 조회
curl "http://127.0.0.1:8000/api/v1/backtest/results?page=1&limit=20"
```

### 사용자 정의 설정

기본 포트를 바꾸거나 LAN 접속을 허용하려면:

```bash
python main.py --serve-only --host 0.0.0.0 --port 8888
```

### 지원하는 종목 코드 형식

| 유형 | 형식 | 예시 |
|------|------|------|
| A주 | 6자리 숫자 | `600519`, `000001`, `300750` |
| 베이징증권거래소 | 8/4/92로 시작하는 6자리, `BJ` 접두사 또는 `.BJ` 접미사 지원 | `920748`, `BJ920493`, `920493.BJ` |
| 홍콩 주식 | hk + 5자리 숫자 | `hk00700`, `hk09988` |
| 미국 주식 | 1~5자 영문(선택적 .X 접미사) | `AAPL`, `TSLA`, `BRK.B` |
| 일본 주식 | Yahoo 접미사 `.T` | `7203.T`, `6758.T` |
| 한국 주식 | Yahoo 접미사 `.KS` / `.KQ` | `005930.KS`, `247540.KQ` |
| 미국 주식 지수 | SPX/DJI/IXIC 등 | `SPX`, `DJI`, `NASDAQ`, `VIX` |

### 주의 사항

- 브라우저 접속: `http://127.0.0.1:8000`(또는 설정한 포트)
- 클라우드 서버에 배포한 뒤 브라우저에 어떤 주소를 입력해야 할지 모르겠다면 [클라우드 서버 Web 화면 접속 가이드](deploy-webui-cloud.md)를 참고하세요
- 분석이 끝나면 설정된 채널로 알림을 자동 푸시합니다
- 이 기능은 GitHub Actions 환경에서는 자동으로 비활성화됩니다
- [openclaw Skill 연동 가이드](openclaw-skill-integration.md)도 참고하세요

---

## 자주 묻는 질문

### Q: 푸시 메시지가 잘립니다?
A: WeCom/Feishu에는 메시지 길이 제한이 있어 시스템이 자동으로 나누어 보냅니다. 전체 내용이 필요하면 Feishu 클라우드 문서 기능을 설정하세요.

### Q: 데이터 조회에 실패합니다?
A: AkShare는 크롤러 방식을 사용하므로 일시적으로 호출 제한에 걸릴 수 있습니다. 시스템에는 재시도 메커니즘이 설정되어 있으므로, 보통 몇 분 기다린 뒤 다시 시도하면 됩니다.

### Q: 관심 종목은 어떻게 추가하나요?
A: `STOCK_LIST` 환경 변수를 수정하며, 여러 코드는 영문 쉼표로 구분하는 것을 권장합니다. 시스템은 중국어 쉼표, 모점(、), 세미콜론, 공백과 줄바꿈도 인식하며, Web 설정 페이지에서 저장하거나 관심 종목을 추가/삭제한 뒤 영문 쉼표로 정규화합니다.

관심 종목 API로 마지막 코드를 제거하면 저장되는 `STOCK_LIST=,`는 명시적인 빈 목록을 뜻하며, 모든 API worker가 빈 목록을 읽습니다. 직접 `STOCK_LIST=`로 설정하면 현재 프로세스의 환경 변수로 폴백합니다.

관심 종목 추가/삭제나 `STOCK_LIST`만 저장할 때는 종목 목록만 핫 업데이트하며, 다른 런타임 설정과 컨테이너 환경 재정의는 유지됩니다. 일부 설정 저장은 기존의 무관한 LLM 채널이나 모델 선택 오류 때문에 막히지 않습니다. 모델, 채널, 라우팅 파일이나 관련 자격 증명을 수정할 때는 여전히 전체 모델 의존 관계를 검사합니다. 이번 저장이 Agent 경로를 활성화하는 경우에도 마찬가지로 검사합니다: `AGENT_BACKEND` / `AGENT_GENERATION_BACKEND`를 LiteLLM(`auto` 포함)으로 바꾸거나, `AGENT_MODE=true`로 설정하거나, `all`이 아닌 `AGENT_SKILLS`를 설정하는 경우입니다. 뒤의 두 경우는 일반 분석의 Agent 분기를 타며 자체 `LLMToolAdapter`를 가지므로 `AGENT_BACKEND`의 영향을 받지 않습니다. `AGENT_MODE`를 끄기만 하거나, `AGENT_SKILLS`를 `all` 또는 빈 값으로 설정하거나, 관련 없는 키를 저장하는 경우는 LLM 설정의 영향을 받지 않습니다. 기존의 폐기된 `codex_app_server` 설정은 유지할 수 있으며 무관한 저장을 막지 않지만, 이 폐기된 값을 명시적으로 저장하거나 가져오면 여전히 거부됩니다. 기존 모델 오류는 따로 수정해야 하며, 관심 종목 저장에 성공했다고 해서 모델 설정이 유효하다는 뜻은 아닙니다.

### Q: GitHub Actions가 실행되지 않습니다?
A: Actions가 활성화되어 있는지, cron 표현식이 올바른지 확인하세요(UTC 시간임에 주의).

---

더 많은 문제는 [Issue 제출](https://github.com/ZhuLinsen/daily_stock_analysis/issues)을 이용하세요

## Agent 도구 데이터 캐시와 영구 저장

- `get_daily_history`는 먼저 로컬 `stock_daily` 일봉 캐시 재사용을 시도합니다. 캐시가 최신이고 홈 기본값인 30개 기록 이상을 포함하면 외부 데이터 소스에 다시 요청하지 않습니다.
- Agent가 요청한 일수가 로컬 캐시 기록 수보다 많으면, 도구는 실제로 사용 가능한 기록을 반환하고 `partial_cache=true`, `requested_days`, `actual_records`로 부분 캐시 적중임을 표시합니다.
- 캐시가 없거나 만료되면 도구는 여전히 기존 로직대로 데이터 소스에서 일봉 데이터를 가져오며, 가져오는 데 성공하면 best-effort로 `stock_daily`에 다시 기록합니다. 저장에 실패해도 Agent 응답은 막히지 않습니다.
- `search_stock_news`와 `search_comprehensive_intel`이 성공적으로 반환되면 best-effort로 `news_intel`에 기록하며, 기존 URL / fallback key 중복 제거 로직을 재사용합니다.
- `get_realtime_quote`는 `stock_daily`를 실시간 시세 캐시로 재사용하지 않으며, 장중 실시간 시세를 일봉 테이블에 기록하지도 않습니다. 실시간 시세 캐시가 필요하다면 별도의 실시간 시세 저장소를 설계해야 합니다.

## Agent 이벤트 경보 모니터링

`AGENT_EVENT_MONITOR_ENABLED=true`로 설정하면 schedule 모드는 `AGENT_EVENT_MONITOR_INTERVAL_MINUTES`에 따라 경보 worker를 실행합니다. worker는 매 회차 Alert API로 생성되고 활성화된 영구 규칙을 읽으며, 동시에 `AGENT_EVENT_ALERT_RULES_JSON`의 legacy 규칙도 계속 호환합니다. 트리거되면 여전히 기존 알림 채널로 발송합니다. Alert API / Web 영구 규칙은 실시간 가격, 등락률, 거래량, 일봉 기술적 지표, `watchlist`, `portfolio_holdings`, `portfolio_account`, 그리고 `market` 시장 지수 신호등 대상을 지원하며, legacy JSON은 여전히 3가지 기본 규칙만 지원합니다.

> 호환 및 마이그레이션 안내: 이 절은 현재 이벤트 경보 규칙(`price_change_percent` 포함)의 런타임 동작을 기록하며, 모델명, provider, Base URL, LiteLLM, `OPENAI_*`, `DEEPSEEK_*`, `GEMINI_*` 등 외부 모델/API 설정 의미는 바꾸지 않았습니다. legacy JSON은 자동으로 마이그레이션, 삭제 또는 수정되지 않습니다. 되돌리려면 `AGENT_EVENT_MONITOR_ENABLED`를 삭제하거나 끄면 백그라운드 경보 worker가 중지됩니다.

| `alert_type` | 방향 필드 | 임계값 필드 | 설명 |
| --- | --- | --- | --- |
| `price_cross` | `above` / `below` | `price` | 현재가가 지정 가격을 상향 또는 하향 돌파 |
| `price_change_percent` | `up` / `down` | `change_pct` | 등락률이 지정 백분율에 도달 |
| `volume_spike` | - | `multiplier` | 최신 거래량이 최근 20일 평균 거래량의 지정 배수를 초과 |
| `ma_price_cross` | `above` / `below` | `window` | 일봉 close가 MA(window)를 엣지 기준으로 상향 또는 하향 교차 |
| `rsi_threshold` | `above` / `below` | `period`, `threshold` | RSI가 엣지 기준으로 임계값을 상향 또는 하향 교차 |
| `macd_cross` | `bullish_cross` / `bearish_cross` | `fast_period`, `slow_period`, `signal_period` | DIF/DEA 엣지 기준 골든크로스 또는 데드크로스 |
| `kdj_cross` | `bullish_cross` / `bearish_cross` | `period`, `k_period`, `d_period` | K/D 엣지 기준 골든크로스 또는 데드크로스 |
| `cci_threshold` | `above` / `below` | `period`, `threshold` | CCI가 엣지 기준으로 임계값을 상향 또는 하향 교차 |
| `portfolio_stop_loss` | `mode=near|breach` | - | 계좌 수준 손절 근접 또는 도달 |
| `portfolio_concentration` | - | - | 계좌 수준 symbol 집중도 |
| `portfolio_drawdown` | - | - | 계좌 수준 최대 낙폭 경보 |
| `portfolio_price_stale` | - | - | 보유 포지션 가격이 stale 또는 missing |
| `market_light_status` | - | `statuses` | 현재 시장 지수 신호등 상태가 `red/yellow` 목록에 일치 |
| `market_light_score_drop` | - | `min_drop` | 직전 거래일 대비 Market Light score 하락폭이 임계값에 도달 |

예시:

```env
AGENT_EVENT_MONITOR_ENABLED=true
AGENT_EVENT_MONITOR_INTERVAL_MINUTES=5
AGENT_EVENT_ALERT_RULES_JSON=[{"stock_code":"600519","alert_type":"price_cross","direction":"above","price":1800},{"stock_code":"300750","alert_type":"price_change_percent","direction":"down","change_pct":3.0},{"stock_code":"000858","alert_type":"volume_spike","multiplier":2.5}]
```

worker는 `triggered`, `skipped`, `degraded`, `failed`를 평가 이력으로 `alert_triggers`에 기록하며, 정상적으로 트리거되지 않은 경우에는 이력을 기록하지 않습니다. DB에 영구 저장된 규칙의 `triggered` 이력은 `rule_id + target + data_source + data_timestamp` 기준으로 같은 데이터 포인트에 대해 best-effort 중복 제거를 하며, 중복 일치 시 가장 이른 트리거 기록을 재사용하고 `data_timestamp`가 없으면 중복 제거하지 않습니다. 실제로 트리거되면 각 알림 채널의 attempt를 `alert_notifications`에 기록하고, Alert API로 생성한 영구 규칙에 대해서는 `alert_cooldowns` 비즈니스 쿨다운 상태를 기록합니다. 영구 쿨다운 읽기에 실패하면 worker는 DB 이상 기간 동안 중복 푸시를 막기 위해 프로세스 내 fingerprint를 임시로 사용합니다. legacy `AGENT_EVENT_ALERT_RULES_JSON` 규칙은 계속 프로세스 내 fingerprint로 억제하며 영구 쿨다운을 기록하지 않습니다. 알림 인프라의 `notification_noise.py` 노이즈 감소는 여전히 독립적으로 동작합니다. Web 규칙 목록은 백엔드가 반환한 `cooldown_active`로 쿨다운 상태를 판단하여, 브라우저 로컬 시간대 해석이 표시에 영향을 주지 않도록 합니다.

기술적 지표 규칙은 일봉 close의 엣지 트리거만 사용하며, partial bar 처리는 서버 로컬 시간대 + 16:00 휴리스틱으로 시장 캘린더를 정확히 판정하지는 않습니다. `watchlist`는 매 회차 `STOCK_LIST`를 새로 고친 뒤 전개하고, `portfolio_holdings`는 보유 포지션 스냅샷의 수량이 0이 아닌 보유 종목을 symbol 기준으로 중복 제거해 전개하며, `portfolio_account`는 보유 포지션 위험 서비스를 재사용해 계좌 수준 집계 평가를 합니다. `market` 규칙의 target은 `cn|hk|us|jp|kr`만 지원하며 구조화된 `MarketLightSnapshot`을 사용합니다. `trade_date`는 해당 회차의 market overview에서 오고, `data_quality=unavailable`이면 트리거를 건너뛰며, 비거래일은 거래일 gate에서 건너뛰고, `market_light_score_drop`은 거래일 간 score만 비교합니다. WebUI의 "경보"(告警) 페이지에서는 영구 규칙을 관리하고, 1회성 dry-run 테스트를 실행하며, 트리거 이력, 알림 시도 결과와 읽기 전용 쿨다운 상태를 확인할 수 있습니다. 일괄 규칙의 목록 쿨다운 상태는 상위 규칙 요약이며, 하위 대상의 쿨다운은 트리거 이력을 기준으로 합니다. 자세한 경계는 [실시간 경보 센터](alerts.md)를 참고하세요.

## 보유 포지션 관리 안내

### `/portfolio` 페이지에서 할 수 있는 일

- 전체 보유 포지션을 보거나 단일 계좌 보기로 전환합니다.
- `fifo` / `avg` 두 가지 원가 계산 방식 사이를 전환하며, 스냅샷 KPI, 위험 요약과 Top Positions 집중도 차트를 확인합니다.
- Web 페이지에서 바로 계좌를 추가하거나 잘못 만든 계좌를 삭제하고, 거래, 현금 거래 내역, 기업 행위 등의 이벤트를 입력합니다.
- CSV로 보유 포지션 기록을 가져오며, 먼저 `dry_run`으로 미리 본 뒤 정식으로 기록할지 결정할 수 있습니다.
- 이벤트 목록에서 계좌, 날짜, 방향, 코드 등의 조건으로 필터링하고, 단일 계좌 이벤트를 삭제해 바로잡습니다.

### 관련 API

| 엔드포인트 | 메서드 | 설명 |
|------|------|------|
| `/api/v1/portfolio/snapshot` | GET | 보유 포지션 스냅샷 조회 |
| `/api/v1/portfolio/risk` | GET | 위험 요약 조회 |
| `/api/v1/portfolio/trades` | GET | 거래 기록 페이지 단위 조회 |
| `/api/v1/portfolio/cash-ledger` | GET | 현금 거래 내역 페이지 단위 조회 |
| `/api/v1/portfolio/corporate-actions` | GET | 기업 행위 페이지 단위 조회 |
| `/api/v1/portfolio/imports/csv/brokers` | GET | 내장 CSV 증권사 파서 조회 |
| `/api/v1/portfolio/fx/refresh` | POST | 환율 캐시 수동 새로 고침 |
| `/api/v1/portfolio/accounts/{account_id}` | DELETE | 보유 포지션 계좌 삭제/보관 |
| `/api/v1/portfolio/trades/{trade_id}` | DELETE | 거래 기록 삭제 |
| `/api/v1/portfolio/cash-ledger/{entry_id}` | DELETE | 현금 거래 내역 삭제 |
| `/api/v1/portfolio/corporate-actions/{action_id}` | DELETE | 기업 행위 삭제 |

> 조회류 API는 모두 `account_id`, `date_from`, `date_to`, `page`, `page_size` 등 일반적인 필터 파라미터를 지원하며, 이벤트 목록은 통일된 `items`, `total`, `page`, `page_size` 구조를 반환합니다.

### 사용 동작 안내

- CSV 가져오기에는 `huatai`, `citic`, `cmb` 파서가 내장되어 있으며, 증권사 목록 API가 실패하면 Web은 이 내장 옵션으로 자동 폴백합니다.
- 거래 수량, 가격, 수수료, 세금, 현금 금액, 주당 배당금과 주식 분할/병합 비율은 반드시 유한한 숫자여야 합니다. 수동 이벤트 API는 `NaN`, `Infinity`, `1e309` 등 유한하지 않은 입력에 대해 `422`를 반환합니다. CSV에서 인식된 거래 행에 유한하지 않은 숫자가 있거나 수수료·세금 합계가 오버플로되면, 파싱, `dry_run`과 정식 제출 모두 행 번호/필드가 포함된 `400`을 반환하며 업로드 전체가 기록되지 않습니다. 파일을 수정한 뒤 다시 시도하세요. 비어 있는 선택적 비용은 여전히 기존의 0 값 규칙으로 처리합니다. 이 검증은 과거 원장을 정리하지 않으며, 초과 매도, 중복 제거 또는 사용 중인 행의 처리 방식도 바꾸지 않습니다.
- 가져오기 흐름은 먼저 CSV를 표준화된 기록으로 파싱한 뒤 보유 포지션 원장에 한 건씩 제출합니다. 사용 중인 행을 만나면 `failed_count`에 계산되며, 한 행의 충돌 때문에 전체 배치 요청이 실패하지는 않습니다.
- 계좌 삭제는 소프트 삭제 의미를 사용합니다. 기본 계좌 목록, 스냅샷, 위험, 입력 진입점과 이벤트 목록에는 해당 계좌가 더 이상 표시되지 않지만, 거래, 현금 거래 내역과 기업 행위는 물리적으로 삭제되지 않습니다. 개별 거래 내역을 바로잡아야 한다면 계좌를 보관하기 전에 이벤트 목록의 삭제 수정 진입점을 사용하세요.
- 거래 중복 제거는 계좌 안에서 유일한 `trade_uid`를 우선 사용하며, 없으면 날짜, 코드, 방향, 수량, 가격, 수수료, 세금, 통화를 바탕으로 한 결정론적 해시로 폴백합니다.
- 매도 시에는 먼저 사용 가능한 수량을 검증하며, 초과 매도는 `409 portfolio_oversell`을 반환합니다. 동시 쓰기 충돌 시에는 `409 portfolio_busy`를 반환할 수 있습니다.
- 보유 포지션 스냅샷의 `positions[]`는 `price_source`, `price_date`, `price_stale`, `price_available` 등의 가격 메타 정보를 반환합니다. 당일 스냅샷은 기본적으로 먼저 실시간 시세를 시도하고, 실시간 가격을 쓸 수 없거나 양수가 아니면 `as_of` 당일 또는 그 이전의 가장 가까운 과거 종가로 폴백합니다. `include_realtime=false`를 전달하면 실시간 시세를 건너뛰고 바로 로컬 과거 종가 폴백 경로를 사용합니다. Web 보유 포지션 페이지는 이 모드로 보유 목록을 먼저 렌더링하여, 외부 실시간 시세 소스가 느려질 때 첫 화면이 막히지 않도록 합니다. 과거 `as_of` 스냅샷은 실시간 가격을 가져오지 않으며, 원가를 현재가로 조용히 대신 쓰지도 않습니다. 가격이 없는 보유 종목은 `price_available=false`로 표시되고 시가총액과 미실현 손익 집계에서 제외됩니다.
- 환율 새로 고침은 먼저 온라인 소스를 시도하며, 온라인 조회에 실패하면 가장 최근 캐시로 폴백하고 `is_stale=true`로 표시하여 스냅샷과 위험 페이지 전체를 사용할 수 없게 되는 것을 막습니다.
- `PORTFOLIO_FX_UPDATE_ENABLED=false`이면 수동 새로 고침 API는 "온라인 새로 고침 비활성화됨"(在线刷新已禁用)을 명확히 반환하며, 페이지가 "현재 새로 고칠 환율 쌍 없음"으로 오해를 주지 않습니다.
- 위험 요약에는 집중도, 낙폭, 손절 근접도 등의 정보가 포함됩니다. `sector_concentration`은 섹터별 분류를 우선 시도하고, 실패하면 `UNCLASSIFIED`로 강등하며 위험 결과 반환을 막지 않습니다. 성공적으로 가져온 소속 섹터는 종목 코드별로 프로세스 내에 24시간 캐시되므로, 보유 포지션 페이지를 반복해서 열어도 종목마다 데이터 소스를 다시 요청하지 않습니다. 가져오기에 실패했거나 비어 있는 결과는 캐시하지 않으며, 다음 요청 때 다시 시도합니다.

### Agent의 보유 포지션 읽기

- Agent는 `get_portfolio_snapshot`으로 계좌 중심의 압축된 보유 포지션 요약을 가져올 수 있으며, 기본적으로 간소화된 위험 블록이 포함되어 Token 비용을 통제하기 좋습니다.
- 선택 파라미터로는 `account_id`, `cost_method`, `as_of`, `include_positions`, `include_risk`가 있습니다.
- 위험 블록 생성에 실패해도 스냅샷은 여전히 반환됩니다. 현재 환경에서 보유 포지션 모듈이 활성화되지 않았다면 도구는 구조화된 `not_supported`를 반환합니다.


---

## 읽기 전용 MCP Stdio 서비스(선택)

외부 AI 클라이언트(예: Claude Code, Cursor, Codex, Gemini CLI)는 선택적인 읽기 전용 stdio MCP 서비스를 통해 DSA의 시세, 과거 리포트와 비동기 분석 기능에 접근할 수 있습니다.

1. 선택 의존성 설치(핵심 실행과 Docker 이미지 크기에는 영향 없음):

   ```bash
   pip install "mcp>=1.0.0,<2"
   ```

2. 클라이언트 MCP 설정에서 시작:

   ```bash
   python -m src.mcp_server
   ```

   거시 도구(`fxmacrodata_*`)도 추가로 노출하려면 `--include-macro`를 덧붙이면 됩니다.

기본 보안 경계:
- `ToolSurface`에서 `read_only=True`로 선언된 도구와 `resolve_stock`, `start_stock_analysis`, `get_analysis_status`, `get_latest_report`만 엽니다.
- `get_portfolio_snapshot`과 모든 설정 쓰기 기능은 기본적으로 꺼져 있습니다. `start_stock_analysis`의 기본값은 `notify=False`로, 외부 Agent가 그룹 푸시를 자동으로 트리거하지 않도록 합니다.
- `start_stock_analysis`는 모델 호출 할당량을 소비하고 로컬 분석 리포트를 저장합니다. 일부 시세 및 검색 도구는 로컬 캐시를 갱신할 수 있습니다.
