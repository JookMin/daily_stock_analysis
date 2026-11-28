# Feishu(飞书) 알림 설정 가이드

이 문서는 두 가지 흔한 요구만 다룹니다.

1. 분석 결과를 Feishu 그룹으로 푸시하기
2. Feishu 애플리케이션 모드, App Bot 능동 푸시와 그룹 봇 Webhook 모드를 섞어 쓰지 않기

## 먼저 두 가지 모드를 구분하세요

### 모드 1: 그룹 봇 Webhook 푸시

적용 시나리오:
- 분석 리포트를 Feishu 그룹으로 푸시하기만 하면 되는 경우
- Feishu 메시지 콜백을 처리할 필요가 없는 경우
- Stream Bot이 필요 없는 경우

이 방식은 이 프로젝트에서 가장 권장하며 가장 쉽게 적용할 수 있는 Feishu 알림 방식입니다.

설정해야 하는 변수:

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_hook_token
# 필요에 따라 입력
FEISHU_WEBHOOK_SECRET=your_sign_secret
FEISHU_WEBHOOK_KEYWORD=股票日报
```

### 모드 2: Feishu 애플리케이션 / App Bot / Stream Bot / 클라우드 문서

적용 시나리오:
- Feishu App Bot으로 지정한 그룹이나 사용자에게 능동적으로 알림을 푸시하려는 경우
- Feishu 애플리케이션 봇 상호작용을 구현하려는 경우
- Stream 모드를 활성화하려는 경우
- Feishu 클라우드 문서 기능을 사용하려는 경우

관련 변수:

```env
FEISHU_APP_ID=cli_xxx
FEISHU_APP_SECRET=xxx
# App Bot 능동 푸시 시 필수
FEISHU_CHAT_ID=oc_xxx
# 개인 채팅이면 open_id로 설정, 그룹 채팅은 기본값 chat_id
FEISHU_RECEIVE_ID_TYPE=chat_id
# 이벤트 구독 / Stream Bot을 사용할 때만 활성화
FEISHU_STREAM_ENABLED=true
# Lark 국제판은 반드시 lark로 설정, Feishu 중국 국내판은 feishu 유지
FEISHU_DOMAIN=feishu
```

주의:
- `FEISHU_APP_ID` / `FEISHU_APP_SECRET`은 그룹 Webhook 푸시를 직접 활성화하지 않습니다
- 간단한 그룹 알림은 `FEISHU_WEBHOOK_URL`을 우선 설정하세요
- Webhook을 사용하지 않을 때 App Bot 능동 푸시에는 `FEISHU_APP_ID`, `FEISHU_APP_SECRET`, `FEISHU_CHAT_ID`를 모두 설정해야 합니다
- `FEISHU_STREAM_ENABLED`는 이벤트 구독 / Stream Bot만을 의미하며, 능동 알림 설정 완료 여부 판단에는 참여하지 않습니다
- `FEISHU_DOMAIN=lark`로 설정하면 App Bot 능동 발송, Stream 장기 연결 및 메시지 응답이 모두 `open.larksuite.com`을 사용합니다. Feishu 중국 국내판은 기본값 `feishu`를 사용합니다
- 애플리케이션 봇 / Stream Bot을 구성하는 경우, 문서 끝에 남겨 둔 기존 절차 스크린샷을 바로 참고하세요
- App Bot 발송 경로는 `requirements.txt`에 이미 있는 `lark-oapi>=1.0.0`을 재사용하며, 표준 설치는 `pip install -r requirements.txt`를 사용합니다. [Feishu message create OpenAPI](https://open.feishu.cn/document/server-docs/im-v1/message/create), [lark-oapi PyPI](https://pypi.org/project/lark-oapi/) 및 [SDK repo](https://github.com/larksuite/oapi-sdk-python)를 참고하세요

Webhook 및 App Bot이 푸시하는 인터랙티브 카드에는 워크벤치 버튼을 붙일 수 있으며, 설정은 [Feishu 전체 가이드](../full-guide.md#feishu飞书)를 참고하세요.

### 파일 발송 모드(FEISHU_SEND_AS_FILE)

활성화하면 Feishu App Bot은 리포트를 텍스트/카드 메시지 대신 `.md` 파일 형태로 보냅니다.

```bash
FEISHU_SEND_AS_FILE=true
```

- **필요한 애플리케이션 권한**: `im:message`(메시지 발송) + `im:file`(파일 업로드)
- **의존성 버전**: `lark-oapi>=1.0.0`에 `im.v1.file.create` API(파일 업로드 클래스)가 포함되어 있어야 합니다
- **Webhook 모드**: 파일 내용 텍스트 발송으로 폴백합니다(Webhook은 파일 업로드를 지원하지 않음)
- **적용 범위**: `route_type="report"`인 리포트 푸시에만 적용되며, 알림, 시스템 공지 등은 영향을 받지 않습니다
- **GitHub Actions 정기 작업**: 이미 `.github/workflows/00-daily-analysis.yml`로 매핑되어 있으므로, repo Settings → Secrets and variables → Actions에 같은 이름의 변수 또는 secret을 추가하면 활성화됩니다
- **설정 방법**: `.env` 파일, GitHub Actions Secret/Variable 또는 Web/데스크톱 설정 페이지에서 설정할 수 있습니다

## Webhook 푸시의 올바른 설정 단계

### 1. Feishu 그룹에서 사용자 정의 봇 만들기

경로는 보통 다음과 같습니다.
- 그룹 채팅
- 그룹 설정
- 그룹 봇
- 봇 추가
- 사용자 정의 봇

완료한 후 봇이 제공하는 Webhook URL을 복사합니다.

예시:

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

### 2. 봇 보안 설정 확인

Feishu 그룹 봇에는 흔히 세 가지 보안 제한이 있습니다.

1. 보안 설정 없음
2. "키워드" 활성화
3. "서명 검증" 활성화

봇에서 추가 보안 항목을 활성화했다면 프로젝트 측에서도 함께 설정해야 하며, 그렇지 않으면 Feishu가 요청을 거부합니다.

#### 키워드를 활성화한 경우

Feishu에서 설정한 것과 같은 키워드를 다음에 입력합니다.

```env
FEISHU_WEBHOOK_KEYWORD=股票日报
```

프로젝트가 모든 Feishu 메시지 앞에 이 키워드를 자동으로 붙이므로, 리포트 템플릿을 수동으로 수정할 필요가 없습니다. (위 `股票日报`(주식 일일 리포트)는 예시 값이며, Feishu에 설정한 키워드와 정확히 같아야 합니다.)

#### 서명 검증을 활성화한 경우

Feishu에 표시된 secret을 다음에 입력합니다.

```env
FEISHU_WEBHOOK_SECRET=your_sign_secret
```

프로젝트가 Feishu 요구 사항에 따라 모든 메시지에 `timestamp`와 `sign`을 자동으로 추가합니다.

### 3. 시작 및 검증

`FEISHU_WEBHOOK_URL`만 설정하면 알림 발송은 Webhook 채널을 사용합니다.

다음 항목을 함께 입력했더라도:

```env
FEISHU_APP_ID=...
FEISHU_APP_SECRET=...
```

Webhook 푸시에는 영향을 주지 않습니다. 다만 이 값들 자체로는 `FEISHU_WEBHOOK_URL`을 대체할 수 없습니다.

Webhook을 설정하지 않았다면 App Bot 능동 푸시를 사용할 수도 있습니다.

```env
FEISHU_APP_ID=cli_xxx
FEISHU_APP_SECRET=xxx
FEISHU_CHAT_ID=oc_xxx
FEISHU_RECEIVE_ID_TYPE=chat_id
```

이 경우 `FEISHU_STREAM_ENABLED`는 활성화할 필요가 없으며, 이벤트 구독 / Stream Bot에만 사용됩니다.

### 4. Feishu 자동화에서 Webhook 트리거 설정

Feishu 자동화 흐름에서 이 프로젝트가 푸시하는 카드 메시지를 사용하려면 다음과 같이 설정하세요.

1. Webhook 트리거를 만들 때 **파라미터**에 아래 JSON을 입력합니다(`content`는 필요에 따라 자리 표시자를 유지해도 됨).

```json
{
  "msg_type": "interactive",
  "card": {
    "config": { "wide_screen_mode": true },
    "elements": [
      {
        "tag": "div",
        "text": {
          "tag": "lark_md",
          "content": "..."
        }
      }
    ],
    "header": {
      "title": {
        "tag": "plain_text",
        "content": "A股智能分析报告"
      }
    }
  }
}
```

2. **동작/메시지 내용** 부분에서는 일반 텍스트를 직접 입력하지 말고, 더하기 버튼을 클릭해 **Webhook 트리거**를 선택한 뒤 다음에 매핑합니다.

`card.elements[0].text.content`

![img_11.png](img_11.png)

## 가장 흔한 실패 원인

### 1. `FEISHU_APP_ID` / `FEISHU_APP_SECRET`만 입력한 경우

증상:
- "Feishu 설정을 마쳤다"고 생각함
- 실제로는 그룹 알림을 전혀 받지 못함

원인:
- 이 두 변수는 애플리케이션 자격 증명일 뿐입니다. 능동 푸시에는 `FEISHU_CHAT_ID`도 필요하고, 그룹 Webhook 푸시에는 `FEISHU_WEBHOOK_URL`이 필요합니다

올바른 방법:
- 간단한 그룹 푸시: `FEISHU_WEBHOOK_URL`을 추가합니다
- App Bot 능동 푸시: `FEISHU_CHAT_ID`를 추가하고, 애플리케이션에 메시지 발송 권한이 있으며 봇이 대상 그룹에 있는지 확인합니다

### 2. Feishu 봇에서 키워드를 활성화했지만 로컬에 `FEISHU_WEBHOOK_KEYWORD`를 설정하지 않은 경우

증상:
- 다른 App은 메시지를 보낼 수 있음
- 이 프로젝트는 메시지를 보내지 못하거나, Feishu가 바로 검증 실패를 반환함

올바른 방법:
- Feishu 봇 보안 설정의 키워드를 그대로 `FEISHU_WEBHOOK_KEYWORD`에 입력합니다

### 3. Feishu 봇에서 서명 검증을 활성화했지만 로컬에 `FEISHU_WEBHOOK_SECRET`을 설정하지 않은 경우

증상:
- Webhook URL은 문제없어 보임
- 하지만 Feishu가 서명 관련 오류를 반환함

올바른 방법:
- 봇 secret을 `FEISHU_WEBHOOK_SECRET`에 입력합니다

### 4. 봇이 대상 그룹에 없거나 발언 권한이 없는 경우

확인 사항:
- 봇이 실제로 대상 그룹에 추가되었는지
- 그룹 관리자가 봇의 메시지 발송을 제한했는지

### 5. Feishu 측에 IP 화이트리스트를 설정한 경우

클라우드 서버, Docker, GitHub Actions에서 실행하는 경우 출구 IP가 로컬과 다를 수 있습니다.

확인 사항:
- Feishu 봇에서 IP 화이트리스트를 활성화했는지
- 현재 실행 환경의 출구 IP가 화이트리스트에 있는지

## 권장 최소 사용 가능 설정

### 추가 보안 제한 없음

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_hook_token
```

### 키워드 활성화

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_hook_token
FEISHU_WEBHOOK_KEYWORD=股票日报
```

### 서명 검증 활성화

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_hook_token
FEISHU_WEBHOOK_SECRET=your_sign_secret
```

### 키워드와 서명 동시 활성화

```env
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_hook_token
FEISHU_WEBHOOK_SECRET=your_sign_secret
FEISHU_WEBHOOK_KEYWORD=股票日报
```

## 권장 문제 해결 순서

1. 먼저 원하는 것이 "그룹 Webhook 푸시"인지 "애플리케이션 / Stream Bot"인지 확인합니다
2. 간단한 그룹 푸시만 한다면 먼저 `FEISHU_WEBHOOK_URL`이 설정되어 있는지 확인합니다
3. Webhook 대신 App Bot 능동 푸시를 사용한다면 `FEISHU_APP_ID` / `FEISHU_APP_SECRET` / `FEISHU_CHAT_ID` 세 항목이 모두 있는지 확인합니다
4. Feishu 봇 보안 설정으로 돌아가 키워드나 서명이 활성화되어 있는지 확인합니다
5. 활성화되어 있다면 `FEISHU_WEBHOOK_KEYWORD` / `FEISHU_WEBHOOK_SECRET`을 채웁니다
6. 마지막으로 봇이 그룹에 있는지, 권한이 있는지, IP 화이트리스트에 걸리는지 확인합니다

## 부록: 애플리케이션 / Stream Bot 기존 절차 스크린샷 참고

단순한 그룹 Webhook 푸시가 아니라 Feishu 애플리케이션, 장기 연결 봇 또는 클라우드 문서를 계속 설정하려면 아래의 기존 스크린샷을 참고할 수 있습니다.

### 1. 애플리케이션 생성

https://open.feishu.cn/document/develop-an-echo-bot/introduction

![img_6.png](img_6.png)

![img_8.png](img_8.png)

### 2. 키 가져오기

![img_7.png](img_7.png)

### 3. 애플리케이션 게시

![img_5.png](img_5.png)

### 4. Feishu에서 애플리케이션 열기

![img_9.png](img_9.png)

### 5. 메시지 상호작용

![img_10.png](img_10.png)
