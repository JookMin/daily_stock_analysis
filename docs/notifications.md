# 알림 기능 기준선

이 문서는 알림 기능 P0-P7의 최종 상태를 기록합니다: 채널, 설정 key, GitHub Actions 매핑, Web 설정 메타데이터, CLI 진단 기준, Web 원클릭 테스트, 사용자 정의 Webhook Body 템플릿 의미, 알림 라우팅 전략, 노이즈 감소 메커니즘, 통합 리포트 실패 격리, ntfy / Gotify 정식 채널, WebPush / Apprise 평가, 그리고 로컬 / Docker / GitHub Actions / Desktop 시나리오별 설정 설명. P0는 기준선과 읽기 전용 진단만 다루고, P1은 Web 단일 채널 실제 테스트를 추가하며, P2는 기존 Body 템플릿을 제품화하고, P3는 report / alert / system_error 라우팅을 추가하며, P4는 프로세스 내 노이즈 감소를 추가하고, P5는 테스트 진단과 통합 리포트의 채널별 실패 격리를 강화하며, P6-A는 ntfy를, P6-C는 Gotify를 추가하고, P6-D는 WebPush / Apprise만 평가하며, P7은 문서와 Actions env 대조표 자동화를 마무리합니다. 새로운 런타임 의존성, 설정 진입점, per-URL 템플릿, 프로세스 간 영속화, 실제 일일 요약 또는 재시도 루프는 추가하지 않습니다.

## 채널 기준선

| 채널 | 유형 | Minimal key | Advanced key | 설명 |
| --- | --- | --- | --- | --- |
| DingTalk Webhook | 정적 설정 | `DINGTALK_WEBHOOK_URL` | `DINGTALK_SECRET` | 서명 보안 방식을 지원하며, Web UI 설정 페이지와 단일 채널 테스트에 연결되어 있습니다. |
| WeCom | 정적 설정 | `WECHAT_WEBHOOK_URL` | `WECHAT_MSG_TYPE` | 설정하면 일괄 알림 발송에 참여합니다 |
| Feishu(飞书) Webhook / App Bot | 정적 설정 | `FEISHU_WEBHOOK_URL` 또는 `FEISHU_APP_ID` + `FEISHU_APP_SECRET` + `FEISHU_CHAT_ID` | `FEISHU_WEBHOOK_SECRET`, `FEISHU_WEBHOOK_KEYWORD`, `FEISHU_RECEIVE_ID_TYPE`, `FEISHU_DOMAIN` | Webhook URL이 우선합니다. Webhook이 설정되지 않은 경우 App Bot 3종 설정으로 지정된 그룹/사용자에게 능동적으로 푸시할 수 있습니다. `FEISHU_STREAM_ENABLED`는 이벤트 구독 / Stream Bot만 의미하며, 능동 알림 설정 완료 판단에는 관여하지 않습니다 |
| Telegram | 정적 설정 | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | `TELEGRAM_MESSAGE_THREAD_ID` | token과 chat id가 반드시 함께 있어야 합니다 |
| 이메일 | 정적 설정 | `EMAIL_SENDER`, `EMAIL_PASSWORD` | `EMAIL_RECEIVERS`, `EMAIL_SENDER_NAME` | `EMAIL_RECEIVERS`를 비워 두면 자신에게 발송합니다 |
| Pushover | 정적 설정 | `PUSHOVER_USER_KEY`, `PUSHOVER_API_TOKEN` | - | 두 key가 반드시 함께 있어야 합니다 |
| ntfy | 정적 설정 | `NTFY_URL` | `NTFY_TOKEN`, `WEBHOOK_VERIFY_SSL` | `NTFY_URL`에는 topic path가 포함되어야 합니다. 예: `https://ntfy.sh/my-topic` |
| Gotify | 정적 설정 | `GOTIFY_URL`, `GOTIFY_TOKEN` | `WEBHOOK_VERIFY_SSL` | `GOTIFY_URL`은 server base URL이며 `/message`를 포함하지 않습니다. token은 `X-Gotify-Key` Header로 전송됩니다 |
| PushPlus | 정적 설정 | `PUSHPLUS_TOKEN` | `PUSHPLUS_TOPIC` | `PUSHPLUS_TOPIC`은 token이 있을 때만 적용됩니다 |
| ServerChan(Server酱)3 | 정적 설정 | `SERVERCHAN3_SENDKEY` | - | 모바일 앱 푸시 |
| 사용자 정의 Webhook | 정적 설정 | `CUSTOM_WEBHOOK_URLS` | `CUSTOM_WEBHOOK_BEARER_TOKEN`, `CUSTOM_WEBHOOK_BODY_TEMPLATE`, `WEBHOOK_VERIFY_SSL` | 여러 URL을 쉼표로 구분하여 지원합니다 |
| Discord | 정적 설정 | `DISCORD_WEBHOOK_URL` 또는 `DISCORD_BOT_TOKEN` + `DISCORD_MAIN_CHANNEL_ID` | `DISCORD_INTERACTIONS_PUBLIC_KEY` | Webhook과 Bot 모두 발송에 사용할 수 있습니다 |
| Slack | 정적 설정 | `SLACK_WEBHOOK_URL` 또는 `SLACK_BOT_TOKEN` + `SLACK_CHANNEL_ID` | - | 텍스트와 이미지를 같은 채널로 보낼 때 Bot이 우선 사용됩니다 |
| AstrBot | 정적 설정 | `ASTRBOT_URL` | `ASTRBOT_TOKEN`, `WEBHOOK_VERIFY_SSL` | `ASTRBOT_TOKEN`은 선택 사항입니다 |
| `UNKNOWN` | 폴백 열거형 | - | - | 알 수 없는 채널의 폴백 전용이며, 정적 환경 변수로 활성화되지 않습니다 |
| DingTalk 대화 | 런타임 컨텍스트 | - | - | 출처 메시지 컨텍스트에서 추출되며, `.env`만으로는 정적으로 판단할 수 없습니다 |
| Feishu 대화 | 런타임 컨텍스트 | - | - | 출처 메시지 컨텍스트에서 추출되며, 대화형 명령 결과는 출처 대화로만 돌아갑니다 |
| Telegram 대화 | 런타임 컨텍스트 | - | - | 출처 메시지 컨텍스트에서 추출되며, 대화형 명령 결과는 출처 대화로만 돌아갑니다 |

Discord 긴 리포트 발송은 기존 분할 경로를 재사용합니다: 런타임에서 단일 `content`는 Discord의 2000자 제한을 넘지 않으며, Webhook과 Bot API 모두 조각별로 발송하고 조각 사이에 잠시 대기합니다. 429를 만나면 Discord가 반환한 `retry_after` 또는 `Retry-After`에 따라 제한된 재시도를 수행하여, 도중에 속도 제한이 걸려 리포트 앞부분만 받는 상황을 방지합니다.

Telegram 텍스트 메시지가 HTTP 429를 만나면 [Bot API의 `parameters.retry_after`](https://core.telegram.org/bots/api#responseparameters)에 따라 우선 대기합니다. 이 필드를 사용할 수 없으면 `Retry-After` 응답 헤더를 사용하고, 그다음 지수 백오프로 폴백합니다. 각 메시지는 여전히 최대 3회 시도하며, 마지막 실패 후에는 더 이상 대기하거나 재시도하지 않습니다.

## Minimal / Advanced 계층

- Minimal key: 알림 채널 하나를 활성화하기에 충분한 최소 설정.
- Advanced key: 인증, 보안, 형식, 스레드, 그룹, 인증서 검증 또는 표시 동작에만 영향을 주며, 단독으로 채널을 활성화할 수 없습니다.
- P3의 `NOTIFICATION_*_CHANNELS`는 Advanced key에 속합니다: 이미 활성화된 채널을 좁히기만 하며, 단독으로 채널을 활성화하지 않습니다.
- P4의 `NOTIFICATION_DEDUP_TTL_SECONDS`, `NOTIFICATION_COOLDOWN_SECONDS`, `NOTIFICATION_QUIET_HOURS`, `NOTIFICATION_TIMEZONE`, `NOTIFICATION_MIN_SEVERITY`, `NOTIFICATION_DAILY_DIGEST_ENABLED`는 Advanced key에 속합니다: 이미 활성화된 정적 채널의 발송 전략에만 영향을 주며, 단독으로 채널을 활성화하지 않습니다.
- `REPORT_SHOW_LLM_MODEL`은 리포트 표시 스위치입니다: 기본값 `true`이면 알림 리포트 하단에 이번 분석에 사용된 LLM 모델을 표시하고, `false`로 설정하면 숨깁니다. 이 파라미터는 리포트 렌더링에만 영향을 주며, 런타임의 provider/model/Base URL, LiteLLM 라우팅, 모델 저장, 마이그레이션 또는 정리 로직을 바꾸지 않습니다. 되돌리려면 `true`로 다시 바꾸거나 이 변수를 삭제합니다.
- `WEBHOOK_VERIFY_SSL`은 이 설정을 읽는 webhook-style HTTPS 알림 요청이 공용으로 사용하는 인증서 검증 스위치입니다.
- WebPush, Apprise, 더 세분화된 라우팅, 프로세스 간 노이즈 감소 및 실제 일일 요약은 아직 런타임 구현에 포함되지 않습니다. 관련 설정을 향후 도입한다면 먼저 이 문서, `.env.example`, Web 메타데이터 및 회귀 테스트를 업데이트해야 합니다.
- Bark는 custom webhook 기준선을 유지하며, `BARK_*` 정식 설정을 추가하지 않습니다.
- Feishu App Bot 발송 경로는 `requirements.txt`에 이미 있는 `lark-oapi>=1.0.0`을 재사용하며, 새로 추가된 의존성이 아닙니다. 표준 소스 설치, Docker, GitHub Actions daily workflow 및 데스크톱 빌드 경로는 모두 `pip install -r requirements.txt`로 설치합니다. 공식 근거: [Feishu message create OpenAPI](https://open.feishu.cn/document/server-docs/im-v1/message/create), [lark-oapi PyPI](https://pypi.org/project/lark-oapi/), [SDK repo](https://github.com/larksuite/oapi-sdk-python). App Bot 파일 업로드는 같은 SDK의 `im.v1.file.create` API에 의존하며, 공식 문서는 [Feishu file create OpenAPI](https://open.feishu.cn/document/server-docs/im-v1/file/create)입니다.

## 리포트 렌더링과 분할

현재 기본 푸시 리포트의 진입점, 콘텐츠 출처 및 전체 레이아웃은 그대로 유지됩니다. 이번 단계에서는 알림 렌더링의 기술 노선만 정리합니다: 채널 기능 프로필, 발송 전 메시지 구조, 구조 인식 분할 기능을 정립하여, 이후 채널별로 확장할 때 각 sender에 병렬 로직을 계속 쌓지 않도록 합니다.

기본 발송 경로는 기존 Markdown 호환 변환을 그대로 사용하며, WeCom과 Slack은 기존 분할 로직을 계속 사용합니다. Feishu Webhook과 App Bot은 리포트에서 카드 제목, 신호 색상 및 독립된 위험 경보 패널을 추출하고, 전체 JSON 요청 본문의 바이트 수에 따라 페이지를 나눕니다. 워크벤치 버튼 설정은 [Feishu 전체 가이드](full-guide.md#feishu飞书)를 참고하세요. 채널 기능 프로필, PreparedMessage, renderer preset 및 구조 인식 분할은 이후 채널 전용 renderer 연결에 사용할 수 있습니다.

호환성 제외 설명:
- `send_feishu_file()`은 App Bot으로 파일을 업로드하며, Webhook 모드에서는 파일 내용 텍스트 발송으로 폴백합니다.
- `model_used`는 리포트 렌더링 끝부분에만 표시되며, provider/model/base_url의 runtime 선택, 저장, 정리 또는 마이그레이션에 관여하지 않습니다. 어떤 CI 스캔에서 "provider/API 호환 마이그레이션" 유형의 키워드가 감지되면, 감지 범위는 우선 테스트 픽스처의 `model_used` 예시와 리포트 스냅샷 fixture(`tests/fixtures/notification_reports/*.md`), 그리고 `src/notification.py`의 `report_show_llm_model` 표시 전용 스위치 로직으로 돌려 확인해야 합니다.
- `REPORT_SHOW_LLM_MODEL`과 `report_renderer_enabled`는 모두 표시/강등 전략 스위치입니다: 끄면 리포트의 가시적 구조에만 영향을 주며, 설정 마이그레이션이나 런타임 파라미터 폴백을 트리거하지 않습니다. 되돌리려면 `true`로 복원(또는 해당 항목 제거)하거나 기본 설정을 복원합니다.

관련 섹터 렌더링은 리포트 본문 생성 단계에서 처리됩니다: 업종/테마 등락 순위 신호가 없으면 푸시 리포트는 기존 한 줄 스타일을 그대로 사용합니다. 예: `通信线缆及配套 / 通信设备 / 通信 / 江苏板块 / 科技风格`. 이때 "유형" 열은 추가로 표시하지 않습니다. `fundamental_context.boards.data` / `sector_rankings` 또는 `fundamental_context.concept_boards.data` / `concept_rankings`의 상승 주도/하락 주도 신호에 적중한 경우에만 "板块 / 类型 / 板块表现 / 板块涨跌幅"(섹터 / 유형 / 섹터 성과 / 섹터 등락률) 표로 표시하며, 여기서 "유형" 열은 "行业板块"(업종 섹터) 또는 "概念板块"(테마 섹터)를 표시하는 데 사용됩니다. 이 로직은 리포트 표시에만 영향을 주며, provider/model/Base URL, LiteLLM 라우팅, 모델 저장, 마이그레이션 또는 정리 로직을 바꾸지 않습니다.

## GitHub Actions 매핑

저장소에 포함된 `.github/workflows/00-daily-analysis.yml`은 고정된 변수명만 명시적으로 가져옵니다. P0/P3/P4/P6에서 Body 템플릿, 보안 항목, PushPlus topic, 라우팅, 노이즈 감소, ntfy 및 Gotify 등의 알림 key를 기본 workflow에 포함했습니다. 아래 표는 `scripts/generate_notification_actions_env_table.py`가 workflow `env:`와 알림 진단 메타데이터로부터 생성하며, 손으로 쓴 대조표와 실제 Actions 매핑이 계속 어긋나는 것을 방지합니다.

<!-- notification-actions-env-table:start -->

| Key | Tier | Channel / feature | Actions source | Default |
| --- | --- | --- | --- | --- |
| `WECHAT_WEBHOOK_URL` | minimal | wechat | Secret | - |
| `WECHAT_MSG_TYPE` | advanced | wechat | Variable or Secret | `markdown` |
| `FEISHU_WEBHOOK_URL` | minimal | feishu | Secret | - |
| `FEISHU_WEBHOOK_SECRET` | advanced | feishu | Secret | - |
| `FEISHU_WEBHOOK_KEYWORD` | advanced | feishu | Variable or Secret | - |
| `DINGTALK_WEBHOOK_URL` | minimal | dingtalk | Secret | - |
| `DINGTALK_SECRET` | advanced | dingtalk | Secret | - |
| `TELEGRAM_BOT_TOKEN` | minimal | telegram | Secret | - |
| `TELEGRAM_CHAT_ID` | minimal | telegram | Secret | - |
| `TELEGRAM_MESSAGE_THREAD_ID` | advanced | telegram | Secret | - |
| `EMAIL_SENDER` | minimal | email | Variable or Secret | - |
| `EMAIL_PASSWORD` | minimal | email | Secret | - |
| `EMAIL_RECEIVERS` | advanced | email | Variable or Secret | - |
| `EMAIL_SENDER_NAME` | advanced | email | Variable or Secret | `daily_stock_analysis股票分析助手` |
| `PUSHOVER_USER_KEY` | minimal | pushover | Secret | - |
| `PUSHOVER_API_TOKEN` | minimal | pushover | Secret | - |
| `NTFY_URL` | minimal | ntfy | Secret | - |
| `NTFY_TOKEN` | advanced | ntfy | Secret | - |
| `GOTIFY_URL` | minimal | gotify | Secret | - |
| `GOTIFY_TOKEN` | minimal | gotify | Secret | - |
| `PUSHPLUS_TOKEN` | minimal | pushplus | Secret | - |
| `PUSHPLUS_TOPIC` | advanced | pushplus | Variable or Secret | - |
| `CUSTOM_WEBHOOK_URLS` | minimal | custom | Secret | - |
| `CUSTOM_WEBHOOK_BEARER_TOKEN` | advanced | custom | Secret | - |
| `CUSTOM_WEBHOOK_BODY_TEMPLATE` | advanced | custom | Variable or Secret | - |
| `WEBHOOK_VERIFY_SSL` | advanced | ntfy, gotify, custom, astrbot | Variable or Secret | `true` |
| `DISCORD_WEBHOOK_URL` | minimal | discord | Secret | - |
| `DISCORD_BOT_TOKEN` | minimal | discord | Secret | - |
| `DISCORD_MAIN_CHANNEL_ID` | minimal | discord | Secret | - |
| `FEISHU_APP_ID` | minimal | feishu | Secret | - |
| `FEISHU_APP_SECRET` | minimal | feishu | Secret | - |
| `FEISHU_CHAT_ID` | minimal | feishu | Variable or Secret | - |
| `FEISHU_RECEIVE_ID_TYPE` | advanced | feishu | Variable or Secret | - |
| `FEISHU_DOMAIN` | advanced | feishu | Variable or Secret | - |
| `FEISHU_SEND_AS_FILE` | advanced | feishu | Variable or Secret | - |
| `ASTRBOT_URL` | minimal | astrbot | Secret | - |
| `ASTRBOT_TOKEN` | advanced | astrbot | Secret | - |
| `SERVERCHAN3_SENDKEY` | minimal | serverchan3 | Secret | - |
| `SLACK_WEBHOOK_URL` | minimal | slack | Secret | - |
| `SLACK_BOT_TOKEN` | minimal | slack | Secret | - |
| `SLACK_CHANNEL_ID` | minimal | slack | Secret | - |
| `NOTIFICATION_REPORT_CHANNELS` | advanced | routing | Variable or Secret | - |
| `NOTIFICATION_ALERT_CHANNELS` | advanced | routing | Variable or Secret | - |
| `NOTIFICATION_SYSTEM_ERROR_CHANNELS` | advanced | routing | Variable or Secret | - |
| `NOTIFICATION_DEDUP_TTL_SECONDS` | advanced | noise | Variable or Secret | `0` |
| `NOTIFICATION_COOLDOWN_SECONDS` | advanced | noise | Variable or Secret | `0` |
| `NOTIFICATION_QUIET_HOURS` | advanced | noise | Variable or Secret | - |
| `NOTIFICATION_TIMEZONE` | advanced | noise | Variable or Secret | - |
| `NOTIFICATION_MIN_SEVERITY` | advanced | noise | Variable or Secret | - |
| `NOTIFICATION_DAILY_DIGEST_ENABLED` | advanced | noise | Variable or Secret | `false` |

<!-- notification-actions-env-table:end -->

기본 workflow는 여전히 `MARKDOWN_TO_IMAGE_CHANNELS`와 `MERGE_EMAIL_NOTIFICATION`을 매핑하지 않습니다. 이들은 발송 형태 또는 통합 동작 스위치이며 채널 자격 증명이 아닙니다. Actions에서 같은 이름의 Secret/Variable을 자동으로 읽기 시작하면 추가적인 동작 변화가 생깁니다.

## 이미지 리포트 공유 템플릿

`MARKDOWN_TO_IMAGE_CHANNELS`를 설정하면 개별 종목 분석, 통합 리포트 및 시장 지수 장 마감 리뷰가 기존 알림 라우팅을 그대로 따르며, 이미지 변환 단계에서 1080px 너비의 브랜드 공유 템플릿을 적용합니다. 단일 종목은 "결론—가격대—기술—위험—보유 포지션" 순서로 의사결정 카드를 생성하고, 시장 지수는 "신호—지수—시장 폭—강세/약세 섹터—자금 관찰—중점 추적—전략—위험" 순서로 리뷰 카드를 생성하며, 다종목 리포트는 통합 레이아웃을 유지합니다. 하단에는 GitHub 저장소 주소, 선택적인 Xiaohongshu(小红书) 계정 영역, 그리고 "仅供研究交流，不构成投资建议"(연구 및 교류 목적으로만 제공되며 투자 조언이 아님)라는 위험 고지가 표시됩니다.

- Xiaohongshu URL, 닉네임 및 QR 코드 경로는 `SHARE_IMAGE_XIAOHONGSHU_*` 설정으로 덮어쓸 수 있습니다. QR 코드 아래에는 닉네임만 표시되며 숫자 ID는 표시되지 않습니다. 모두 비워 두면 내장 QR 코드와 닉네임 `@霸天土小豆`가 표시됩니다. QR 코드는 이미지 변환 시 HTML에 포함되며, 외부 이미지 서비스나 런타임 네트워크에 의존하지 않습니다.
- 템플릿은 리포트에 이미 있는 0–100 점수, 8가지 상태의 액션 및 `battle_plan.sniper_points` 가격대만 표시합니다. 이상적/차선 매수 지점, 손절가 및 목표가는 전용 고대비 거래 카드로 표시되며, 추가 점수나 매수/매도 비중은 생성하지 않습니다.
- 구조화 필드, 누락 값 동작, 개별 종목/시장 지수 매핑 및 로컬 미리 보기 예시는 [공유 이미지 템플릿과 데이터 채우기](share-images.md)를 참고하세요.
- `wkhtmltoimage`, `markdown-to-file` 및 `playwright`는 같은 포스터 HTML을 사용합니다. 기존 `MD2IMG_ENGINE`, `MARKDOWN_TO_IMAGE_MAX_CHARS` 및 변환 실패 후 텍스트로 폴백하는 동작은 그대로입니다. Playwright 모드에서는 먼저 Web 의존성을 설치하고 `npx playwright install chromium`을 실행해야 합니다.
- 템플릿은 본문 길이에 따라 긴 이미지를 생성하며, 고정 화면 비율에 맞추기 위해 리포트를 잘라내지 않습니다. 내용이 `MARKDOWN_TO_IMAGE_MAX_CHARS`를 초과하면 여전히 이미지 변환을 건너뜁니다.
- GitHub Actions는 기본적으로 여전히 `MARKDOWN_TO_IMAGE_CHANNELS`를 매핑하지 않습니다. fork의 워크플로에서 활성화하려면 환경 변수 매핑을 명시적으로 추가하고 선택한 이미지 변환 도구를 설치해야 합니다.

## CLI 진단

```bash
python main.py --check-notify
```

이 명령은 설정을 읽기만 하며, 알림을 보내지 않고 `.env`에 쓰지도 않습니다. 설정 로드와 로그 초기화 직후 실행되고, 완료 후 바로 종료되며, Web, 스케줄링, 시장 지수 장 마감 리뷰 또는 기본 분석 흐름으로 들어가지 않습니다.

- 종료 코드 `0`: error 수준 진단이 없습니다.
- 종료 코드 `1`: error가 있습니다. 예를 들어 설정된 정적 알림 채널이 0개이거나, 쌍을 이루는 key가 절반만 설정된 경우입니다.

## Web 원클릭 테스트

Web 설정 페이지의 "알림 채널" 분류에서 단일 채널 테스트 진입점을 제공합니다. 테스트는 현재 페이지의 초안 값으로 임시 설정을 합성하여 실제 테스트 알림을 한 건 보내지만, `.env`를 저장하지 않으며 런타임 전역 설정도 수정하지 않습니다.

- 테스트 범위: 14개 정적 알림 채널. `UNKNOWN`과 런타임 컨텍스트 채널은 포함하지 않습니다.
- 일반 채널: 단일 발송 결과, 소요 시간 및 공통 오류 코드를 반환합니다.
- 사용자 정의 Webhook: URL 순서대로 attempts를 반환하며, 각 URL의 성공/실패, HTTP 상태, 소요 시간 및 오류 코드를 표시합니다. 여러 URL 중 일부만 성공하면 최상위 message에 성공 수 / 전체 수가 표시됩니다.
- 반환 결과에서는 token, secret, password, Bearer, 전체 webhook query 및 token으로 의심되는 path가 마스킹됩니다.
- 설정 누락이나 발송 실패 시 `success=false`를 반환하며, 저장된 설정과 기본 분석 흐름에는 영향을 주지 않습니다.

## 사용자 정의 Webhook Body 템플릿

`CUSTOM_WEBHOOK_BODY_TEMPLATE`은 사용자 정의 Webhook의 전역 JSON body 템플릿입니다. 설정하면 URL 자동 인식보다 먼저 적용되므로 Bark, Slack, Discord, DingTalk 등의 자동 payload를 덮어씁니다. 설정하지 않으면 기존 URL 자동 인식을 그대로 사용합니다. 렌더링 결과가 유효한 JSON object가 아니면 오류를 기록하고 기본 payload로 폴백하며, 주 알림 흐름을 중단하지 않습니다.

사용 가능한 플레이스홀더:

- `$content_json`: JSON 이스케이프된 알림 본문. 기본 사용을 권장합니다.
- `$title_json`: JSON 이스케이프된 알림 제목. 기본 사용을 권장합니다.
- `$content` / `$title`: 원본 문자열이며 JSON 이스케이프를 하지 않습니다. 본문에 큰따옴표, 백슬래시 또는 줄바꿈이 있으면 JSON이 유효하지 않게 되어 fallback이 트리거될 수 있습니다.

Docker Compose 배포에서는 Web 설정 페이지가 이 템플릿을 `.env`에 저장할 때 애플리케이션 플레이스홀더를 자동으로 `$$content_json`, `$$title_json`, `$$content`, `$$title`로 기록하여, Compose가 이를 호스트 환경 변수로 간주해 빈 값으로 전개하지 않도록 합니다. 애플리케이션 런타임에서는 단일 `$` 플레이스홀더로 복원됩니다. Docker가 사용하는 `.env`를 직접 편집하는 경우에도 `$$content_json` 형식으로 저장하세요.

이 기능은 알림 본문 렌더링에만 영향을 주며, LLM `provider` / `model` / `base URL` / LiteLLM 라우팅의 저장, 마이그레이션 또는 정리 의미와는 관련이 없습니다. 어떤 구조화 스캔에서 provider/API 호환 의미가 감지되면, 감지 범위는 이번 webhook 수정 경로 자체가 아니라 이 파일의 리포트 모델 표시와 알림 설정 분리 설명으로 돌려 확인해야 합니다.

일반 webhook 예시:

```env
CUSTOM_WEBHOOK_BODY_TEMPLATE={"title":$title_json,"content":$content_json}
```

Bark를 custom webhook으로 사용할 때는 Bark endpoint를 `CUSTOM_WEBHOOK_URLS`에 바로 넣으면 되며, 추가 `BARK_*` 설정은 필요하지 않습니다. 전역 템플릿을 설정하지 않으면 시스템이 `api.day.app`에 맞춰 `title` / `body` / `group`을 자동으로 생성합니다. 전역 템플릿을 설정했다면 Bark body를 직접 작성해야 합니다:

```env
CUSTOM_WEBHOOK_URLS=https://api.day.app/YOUR_BARK_KEY
```

```env
CUSTOM_WEBHOOK_BODY_TEMPLATE={"title":$title_json,"body":$content_json,"group":"stock"}
```

Bark는 APNs를 통해 전달되며, 단일 알림의 전체 payload 상한은 4096바이트입니다. 초과하면 Bark 서버가 HTTP 500을 반환하고 휴대폰에서 메시지를 받지 못합니다. 따라서 호스트명이 `api.day.app`인 Webhook의 최종 payload(전역 템플릿 렌더링 결과 포함)에서 `body` 필드는 JSON 인코딩 기준 약 3000바이트에서 잘리고 `...`로 끝나며, 중국어 리포트는 약 1000자가 유지됩니다. 전체 리포트는 Web 페이지나 다른 채널에서 확인하세요. 자체 구축한 Bark 서비스 URL은 자동으로 인식되지 않으므로 본문 길이를 직접 관리해야 합니다.

AstrBot은 이미 정식 알림 채널이며, `ASTRBOT_URL`과 선택적인 `ASTRBOT_TOKEN`을 우선 사용합니다. AstrBot 호환 엔드포인트를 `CUSTOM_WEBHOOK_URLS`에 넣어야 할 때만 custom webhook 템플릿을 사용합니다. 예:

```env
CUSTOM_WEBHOOK_BODY_TEMPLATE={"content":$content_json}
```

ntfy는 이미 정식 알림 채널이며, `NTFY_URL`과 선택적인 `NTFY_TOKEN`을 우선 사용합니다. `NTFY_URL`은 전체 topic endpoint를 의미합니다. 예: `https://ntfy.sh/my-topic` 또는 `https://self-hosted:port/my-topic`. 시스템은 마지막 path segment를 topic으로 해석하고, server root로 JSON publish를 보냅니다:

```env
NTFY_URL=https://ntfy.sh/my-topic
NTFY_TOKEN=
```

ntfy 서버의 기본 `message-size-limit`는 4096바이트입니다: 상한을 넘는 메시지는 더 이상 본문으로 표시되지 않으며, JSON 요청 본문이 상한의 2배(8192바이트)를 넘으면 HTTP 413으로 바로 거부됩니다. 따라서 매우 긴 리포트는 장 경계에 따라 여러 메시지로 나뉘어 순차 발송되며, 각 본문은 3900바이트를 넘지 않고 제목에 `(1/N)` 페이지 표시가 붙으며, 요청 본문은 UTF-8 JSON을 사용합니다. 어느 한 건이라도 발송에 실패하면 해당 채널 전체가 실패로 기록되지만, 나머지 페이지는 계속 발송됩니다. 짧은 메시지는 여전히 한 건만 발송되며 제목도 바뀌지 않습니다.

Gotify는 이미 정식 알림 채널이며, `GOTIFY_URL`과 `GOTIFY_TOKEN`을 우선 사용합니다. `GOTIFY_URL`은 Gotify server base URL을 의미하며, 리버스 프록시 path prefix를 포함할 수 있지만 `/message`는 포함하지 않습니다. 시스템은 발송 시 고정된 `/message` API를 붙이고, `X-Gotify-Key` Header로 application token을 전송합니다. `NTFY_URL`은 전체 topic endpoint인 반면 `GOTIFY_URL`은 server base URL인데, 이는 두 서비스의 API 설계 차이로 인한 의도적인 선택입니다:

```env
GOTIFY_URL=https://gotify.example
GOTIFY_TOKEN=app-token
```

```env
# 리버스 프록시 path prefix 예시. 실제 요청은 https://example.com/gotify/message 로 전송됩니다
GOTIFY_URL=https://example.com/gotify
GOTIFY_TOKEN=app-token
```

NapCat / OneBot HTTP API는 실제 endpoint와 대상 유형에 맞게 조정해야 합니다. 아래는 흔한 body 형태 예시일 뿐이며, `user_id`, `group_id`, URL 경로 및 인증 방식은 모두 사용자의 NapCat 설정을 기준으로 해야 합니다:

```env
# 개인 채팅: CUSTOM_WEBHOOK_URLS=http://127.0.0.1:3000/send_private_msg
CUSTOM_WEBHOOK_BODY_TEMPLATE={"user_id":123456,"message":$content_json}
```

```env
# 그룹 채팅: CUSTOM_WEBHOOK_URLS=http://127.0.0.1:3000/send_group_msg
CUSTOM_WEBHOOK_BODY_TEMPLATE={"group_id":123456789,"message":$content_json}
```

## 알림 라우팅 전략

P3는 세 가지 알림 라우팅 설정을 추가합니다:

| 라우팅 유형 | 설정 key | 현재 생산자 |
| --- | --- | --- |
| `report` | `NOTIFICATION_REPORT_CHANNELS` | 개별 종목 푸시, 통합 일일 리포트, 시장 지수 장 마감 리뷰, 병합 푸시, Feishu 문서 성공 링크 |
| `alert` | `NOTIFICATION_ALERT_CHANNELS` | EventMonitor 트리거 알림 |
| `system_error` | `NOTIFICATION_SYSTEM_ERROR_CHANNELS` | 예약된 기능. 현재 자동 시스템 오류 생산자는 추가하지 않습니다 |

설정 값은 쉼표로 구분된 채널 열거형입니다: `wechat,dingtalk,feishu,telegram,email,pushover,ntfy,gotify,pushplus,serverchan3,custom,discord,slack,astrbot`.

- 비워 두거나 설정하지 않음: 이전 동작을 유지하여 설정된 모든 정적 채널로 발송합니다.
- 비어 있지 않음: 라우팅 목록과 설정된 채널의 교집합으로만 발송합니다. 교집합이 비어 있으면 전체 채널로 fallback하지 않습니다.
- `send_to_context()`는 라우팅 제한을 받지 않으며, 봇 대화 컨텍스트는 여전히 작업을 트리거한 응답을 받습니다.
- 대화형 명령(DingTalk 대화, Feishu 대화, Telegram)에 출처 컨텍스트가 있으면 `FEISHU_WEBHOOK_URL` 등 정적 알림 채널을 건너뜁니다. `SCHEDULE`, CLI, API 또는 출처 컨텍스트가 없는 작업은 여전히 report 라우팅에 따라 발송됩니다.
- 라우팅 필터링은 Markdown을 이미지로 변환하기 전에 일어나며, `MARKDOWN_TO_IMAGE_CHANNELS`는 라우팅 후의 채널 부분 집합에만 적용됩니다.
- `MERGE_EMAIL_NOTIFICATION`은 추가 설정이 필요하지 않습니다. `email`이 report 라우팅 후의 채널에 남아 있는 한, 기존 병합 이메일 동작은 그대로 유지됩니다.
- `--check-notify`는 알 수 없는 채널 값을 error로, 유효하지만 활성화되지 않은 라우팅 대상을 warning으로 보고합니다.

## 통합 리포트 실패 격리

P5는 통합 리포트 알림 경로의 실패 경계를 강화합니다: `_send_notifications()`는 report 라우팅 필터링 후 각 정적 알림 채널에 개별적으로 발송합니다. 어떤 채널에서 예외가 발생하면 로그를 기록하고 해당 채널의 실패로 간주하지만, 이후 채널을 건너뛰지 않으며 분석 주 흐름도 중단하지 않습니다.

- 이메일은 receiver group별로 개별 격리됩니다. 어떤 수신자 그룹이 실패해도 이후 그룹은 계속 발송됩니다.
- 정적 채널 중 하나라도 발송에 성공하면 P4 노이즈 감소 reservation이 정식 기록으로 기록되며, 모든 정적 채널이 실패하거나 예외를 던지면 reservation이 해제됩니다.
- `send_to_context()`는 여전히 정적 채널 route 및 노이즈 감소 기록과 독립적이며, 작업을 트리거한 Bot 대화 컨텍스트에 응답하는 데 사용됩니다.

#1390 P6의 의사결정 신호 요약은 동일한 실패 격리 경계를 따릅니다: 분석 리포트 알림과 경보 알림에는 저민감도 `decision_signal_summary` 요약(액션, 기간, 근거, 관찰 조건, 위험 및 출처 리포트)만 추가되며, signal `metadata`, `evidence`, raw diagnostics 또는 webhook/token은 출력하지 않습니다. 경보 알림 발송 실패는 알림 시도 또는 dispatch fallback만 기록하며, 이미 기록된 trigger나 DecisionSignal을 롤백하지 않습니다.

DecisionSignal 알림 요약 필드, 민감 정보 경계, 마이그레이션 및 롤백 설명은 [DecisionSignal 의사결정 신호 주제 문서](decision-signals.md)를 참고하세요.

## 알림 노이즈 감소 메커니즘

P4는 프로세스 내 노이즈 감소를 추가하며, 정적 설정 채널에만 영향을 주고 `send_to_context()`의 봇 트리거 대화 응답에는 영향을 주지 않습니다. 기본적으로 모든 설정은 꺼져 있으며, 설정하지 않으면 이전 동작을 유지합니다.

| 설정 key | 기본값 | 설명 |
| --- | --- | --- |
| `NOTIFICATION_DEDUP_TTL_SECONDS` | `0` | 동일한 안정적 중복 제거 key는 TTL 내에 한 번만 발송합니다. `0`이면 꺼짐 |
| `NOTIFICATION_COOLDOWN_SECONDS` | `0` | 동일한 쿨다운 key는 창 내에서 빈도를 제한합니다. `0`이면 꺼짐 |
| `NOTIFICATION_QUIET_HOURS` | 비어 있음 | 무음 시간대. 형식 `HH:MM-HH:MM`, 자정을 넘는 구간 지원 |
| `NOTIFICATION_TIMEZONE` | 비어 있음 | 무음 시간대의 시간대. 예: `Asia/Shanghai`. 비워 두면 Python 런타임의 로컬 시간대를 사용합니다(보통 프로세스 `TZ` 또는 시스템 시간대로 결정) |
| `NOTIFICATION_MIN_SEVERITY` | 비어 있음 | `info`, `warning`, `error`, `critical`. 비워 두면 필터링하지 않습니다 |
| `NOTIFICATION_DAILY_DIGEST_ENABLED` | `false` | 예약된 설정. 현재 일일 요약을 발송하거나 요약 내용을 영속화하지 않습니다 |

심각도 기본값:

- `report`: `info`
- `alert`: `warning`
- `system_error`: `error`
- 알 수 없거나 설정되지 않은 라우팅: `info`

구현 경계:

- 중복 제거 / 쿨다운 상태는 현재 Python 프로세스 내 dict이며, `main.py` 단일 프로세스와 `--serve` 단일 worker에 적합합니다.
- `uvicorn --workers N`, 다중 컨테이너 또는 여러 머신 환경에서는 상태가 공유되지 않으며, 노이즈 감소는 per-worker 단위로 근사적으로 적용됩니다.
- pipeline 개별 종목 및 통합 리포트 경로는 안정적인 key를 사용하여 리포트 내 생성 시간 변화로 중복 제거가 무력화되지 않도록 합니다. `dedup_key`를 명시적으로 전달하지 않은 기타 report 알림은 내용 hash로 중복 제거합니다.
- `cooldown_key`를 명시적으로 전달하지 않은 호출은 라우팅과 심각도별로 기본 쿨다운 슬롯을 공유합니다. 예를 들어 report / info의 일반 알림은 같은 슬롯을 공유합니다.
- 같은 프로세스 내에서 같은 key의 동시 발송은 먼저 짧은 수명의 in-flight 슬롯을 점유하여 갑작스러운 중복 발송을 방지합니다. 정적 채널이 모두 실패하면 해당 슬롯을 해제하며, 정식 중복 제거 / 쿨다운 상태에 기록하지 않습니다.
- 노이즈 감소 판단에서 예외가 발생하면 fail-open: 로그를 기록하고 정적 채널 발송을 계속합니다.
- `NOTIFICATION_TIMEZONE`을 비워 두면 `datetime.now().astimezone()`이 해석한 런타임 로컬 시간대를 사용합니다. Actions / Docker 환경에서는 시간대 모호성을 피하기 위해 `NOTIFICATION_TIMEZONE`을 명시적으로 설정하는 것을 권장합니다.

## WebPush / Apprise 평가

P6-D는 설계 평가만 수행하며, 의존성, `.env` 설정 또는 런타임 알림 경로를 추가하지 않습니다. 결론은 둘 다 이번 라운드에 채널 구현 PR로 바로 섞어 넣기에는 적합하지 않다는 것입니다.

WebPush를 이후 구현하려면 먼저 구독 생명 주기와 보안 경계를 별도로 설계해야 합니다:

- Web 프런트엔드에서 Service Worker를 등록해야 합니다. Service Worker / `PushManager.subscribe()`는 secure context에 의존하므로, 프로덕션 환경에서는 보통 반드시 HTTPS를 사용해야 하며 로컬 개발에서는 localhost를 사용할 수 있습니다.
- VAPID 공개/비공개 키가 필요합니다. 구독 시 public key를 내려 주어야 하고, 서버는 발송 시 private key를 보유하며 키 교체 전략을 잘 보호해야 합니다.
- 브라우저 권한 상호작용이 필요하며, 구독은 반드시 사용자 제스처로 트리거되어야 하고 백그라운드에서 조용히 켤 수 없습니다.
- `PushSubscription`에는 endpoint와 암호화 key가 포함되며, endpoint는 capability URL에 해당하므로 secret으로 취급하고 마스킹하여 표시해야 합니다.
- 구독을 영속화하고, 구독 만료와 기기 연결 해제를 처리해야 합니다. 현재 `.env` / 단일 프로세스 설정 모델은 여러 사용자/기기 구독을 직접 담기에 적합하지 않습니다.
- 구독을 제출, 삭제, 업데이트하는 API에는 인증과 CSRF 보호가 있어야 하며, 프런트엔드에서 진입점을 숨기는 것만으로는 안 됩니다.

Apprise를 이후 도입하려면 기본 의존성이 아니라 먼저 선택적 의존성으로 평가해야 합니다:

- Apprise는 범용 알림 라이브러리로 커버 범위가 넓지만, 현재 이미 있는 WeChat, Telegram, Discord, Slack, ntfy, Gotify, Pushover 등의 정식 채널과 겹칩니다.
- 의존성 크기, 설치 실패 경로, Docker 이미지 비대화, GitHub Actions 의존성 캐시 및 선택적 extras 전략을 평가해야 합니다.
- secret 전달 시 전체 Apprise URL을 그대로 노출해서는 안 되며, 통일된 마스킹, Web 테스트 대상 가림 및 오류 로그 필터링이 필요합니다.
- 발송 실패는 Apprise 채널 내부로 격리되어야 하며, 기존 채널의 실패 격리 의미에 영향을 주어서는 안 됩니다.
- Apprise를 채택한다면 먼저 별도의 experimental channel이나 CLI-only spike를 추가한 뒤, Web 설정 페이지와 Actions env에 포함할지 결정하는 것을 권장합니다.

## 로컬 설정

로컬 실행에서는 프로젝트 루트 디렉터리의 `.env`를 우선 사용합니다. `.env.example`을 복사한 뒤 minimal key를 하나 이상 입력하면 해당 정적 알림 채널이 활성화됩니다. advanced key는 인증, 보안, 형식, 라우팅 또는 노이즈 감소 동작만 바꾸며, 단독으로 채널을 활성화하지 않습니다.

```bash
python main.py --check-notify
```

`--check-notify`는 읽기 전용 진단입니다: 알림을 보내지 않고, `.env`에 쓰지 않으며, 분석 흐름에 들어가지 않습니다. WebUI를 설정한 후에는 시스템 설정 페이지에서 단일 채널 테스트로 실제 테스트 메시지를 보낼 수도 있습니다. 이 테스트는 페이지 초안의 임시 설정만 사용하며 `.env`를 저장하지 않습니다.

## Docker

Docker 환경에서는 `--env-file .env` / Compose `env_file`로 알림 관련 환경 변수를 주입할 수 있습니다. 호스트의 `.env`를 단일 파일 bind mount로 컨테이너 내 `/app/.env`에 덮어씌우지 마세요. 그렇지 않으면 Web 설정 페이지에서 설정을 저장할 때 Docker mount point 제한으로 원자적 교체나 권한 문제가 발생할 수 있습니다. 새 버전의 Web 설정 페이지는 활성 `.env`에 일부 키가 없을 때 시작 시 주입된 같은 이름의 환경 변수를 폴백으로 표시합니다. WebUI에서 저장한 알림 설정을 컨테이너 재생성 후에도 유지하려면 `ENV_FILE`을 `/app/data/runtime.env` 등 쓰기 가능한 데이터 볼륨 파일로 지정하고, 시작 환경의 같은 이름 이전 값도 함께 업데이트하거나 제거하여 재시작 후 덮어써지지 않도록 하세요.

노이즈 감소 무음 시간대에는 `NOTIFICATION_TIMEZONE`을 명시적으로 설정하여 컨테이너 기본 시간대가 예상과 다르지 않도록 하는 것을 권장합니다. 자체 서명된 내부망 webhook에서는 임시로 `WEBHOOK_VERIFY_SSL=false`를 사용할 수 있지만, 공용 네트워크 경로에서는 인증서 검증을 끄지 마세요.

## GitHub Actions

기본 `00-daily-analysis.yml`은 표에 명시적으로 매핑된 Secret / Variable만 읽습니다. repository Secret이나 Variable을 새로 추가해도 변수명이 이미 workflow `env:`에 나타나 있어야 실행 프로세스에 들어갑니다. `STOCK_GROUP_N` / `EMAIL_GROUP_N` 같은 임의 번호 변수는 자동으로 가져오지 않습니다.

Secret은 token, password, webhook URL 등 민감한 항목에 적합하고, Variable은 `WECHAT_MSG_TYPE`, `EMAIL_SENDER_NAME`, 라우팅, 노이즈 감소 창 및 시간대 같은 민감하지 않은 동작 설정에 적합합니다. `MARKDOWN_TO_IMAGE_CHANNELS`와 `MERGE_EMAIL_NOTIFICATION`은 기본적으로 매핑되지 않으므로, 자신의 fork에서 사용하려면 workflow를 명시적으로 수정하고 해당 테스트를 보완해야 합니다.

## Desktop

데스크톱 앱은 Web 설정 페이지의 알림 설정과 단일 채널 테스트 진입점을 재사용합니다. 알림 테스트는 실제 테스트 메시지를 보내지만 현재 페이지의 초안 값만 사용하며 자동으로 저장하지 않습니다. 영속화가 필요하면 여전히 설정 저장을 클릭해야 합니다.

데스크톱 앱은 설정 내보내기 / 가져오기로 `.env`를 복원할 수 있습니다. 특정 알림 채널을 롤백하려면 해당 채널의 minimal key를 비우고 저장하면 됩니다. advanced key가 남아 있어도 단독으로 채널을 활성화하지는 않지만, 이후 트러블슈팅 노이즈를 줄이기 위해 함께 정리하는 것을 권장합니다.

## 롤백 방법

- 로컬 / Docker: 이전 `.env`를 복원하거나, 해당 채널의 minimal key를 삭제한 뒤 프로세스를 재시작합니다.
- GitHub Actions: 해당 Secret / Variable을 비우거나 삭제합니다. 매핑되지 않은 key는 workflow 실행 프로세스에 들어가지 않습니다.
- Desktop: 설정 백업으로 이전 `.env`를 가져오거나, 설정 페이지에서 해당 채널 설정을 비우고 저장합니다.
- 버전 롤백: P6/P7에서 추가된 `NTFY_*`, `GOTIFY_*`, 라우팅 및 노이즈 감소 key는 이전 버전에서 무시됩니다. 혼동을 피하려면 `.env`나 Actions 설정에서도 함께 제거해야 합니다.
