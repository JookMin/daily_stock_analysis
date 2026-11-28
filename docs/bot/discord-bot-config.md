# Discord 봇 설정

## Discord 봇
Discord 봇이 메시지를 수신하려면 Discord Developer Portal에서 봇 애플리케이션을 생성해야 합니다
https://discord.com/developers/applications

Discord 봇은 두 가지 메시지 전송 방식을 지원합니다.
1. **Webhook 모드**: 설정이 간단하고 권한이 낮아, 메시지 전송만 필요한 경우에 적합합니다
2. **Bot API 모드**: 권한이 높고 명령 수신을 지원하며, Bot Token과 채널 ID를 설정해야 합니다

## Discord 봇 생성

### 1. Discord Developer Portal 로그인
https://discord.com/developers/applications 에 접속하여 본인의 Discord 계정으로 로그인합니다

### 2. 애플리케이션 생성
"New Application" 버튼을 클릭하고 애플리케이션 이름(예: A주 스마트 분석 봇)을 입력한 뒤 "Create"를 클릭합니다

### 3. 봇 설정
왼쪽 내비게이션 바에서 "Bot"을 클릭한 다음 "Add Bot" 버튼을 클릭하고 추가를 확인합니다

### 4. Bot Token 가져오기
Bot 페이지에서 "Reset Token" 버튼을 클릭한 다음 생성된 Token을 복사합니다(이것이 `DISCORD_BOT_TOKEN`입니다)

### 5. 권한 설정
Bot 페이지의 "Privileged Gateway Intents" 섹션에서 다음 옵션을 켭니다.
- Presence Intent
- Server Members Intent
- Message Content Intent

### 6. 서버에 추가
1. 왼쪽 내비게이션 바에서 "OAuth2" > "URL Generator"를 클릭합니다
2. "Scopes"에서 다음을 선택합니다.
   - `bot`
   - `applications.commands`
3. "Bot Permissions"에서 다음을 선택합니다.
   - Send Messages
   - Embed Links
   - Attach Files
   - Read Message History
   - Use Slash Commands
4. 생성된 URL을 복사하여 브라우저에서 열고, 봇을 추가할 서버를 선택합니다

### 7. 채널 ID 가져오기
1. Discord 클라이언트에서 개발자 모드를 켭니다: 설정 > 고급 > 개발자 모드
2. 봇이 메시지를 보낼 채널을 마우스 오른쪽 버튼으로 클릭하고 "Copy ID"를 선택합니다(이것이 `DISCORD_MAIN_CHANNEL_ID`입니다)

## 환경 변수 설정

다음 설정을 `.env` 파일에 추가합니다.

```env
# Discord 봇 설정
DISCORD_BOT_TOKEN=your-discord-bot-token
DISCORD_MAIN_CHANNEL_ID=your-channel-id
DISCORD_WEBHOOK_URL=your-webhook-url (선택)
DISCORD_INTERACTIONS_PUBLIC_KEY=your-public-key (인바운드 Interaction/Webhook 콜백을 수신할 때만 필요)
DISCORD_BOT_STATUS=A주 스마트 분석 | /help
```

Discord Interaction / Webhook 인바운드 콜백을 설정했다면, 반드시 Discord Developer Portal의 `General Information -> Public Key`에서 공개 키를 복사하여 `DISCORD_INTERACTIONS_PUBLIC_KEY`에 입력하세요. 시스템은 이 공개 키로 각 인바운드 요청의 Ed25519 서명을 검증하며, 서명 검증에 실패하면 요청을 바로 거부합니다.

## Webhook 모드 설정(선택)

Bot Token 없이 Webhook 모드로만 메시지를 보내려면 다음 단계에 따라 설정할 수 있습니다.

1. 채널을 마우스 오른쪽 버튼으로 클릭하고 "채널 편집"을 선택합니다
2. "연동" > "Webhooks" > "새 Webhook"을 클릭합니다
3. Webhook 이름과 아바타를 설정합니다
4. Webhook URL을 복사합니다(이것이 `DISCORD_WEBHOOK_URL`입니다)

## 지원 명령

Discord 봇은 다음 Slash 명령을 지원합니다.

1. `/analyze <target> [full_report]` - 지정한 종목, 등록된 지수 또는 종목명을 분석합니다
   - `target`: 분석 대상. 종목 코드(예: `600519`), 등록된 지수(예: `sh000016`, `930955.CSI`, `上证50`(상하이50)) 또는 종목명(예: `贵州茅台`(구이저우마오타이))을 사용할 수 있습니다
   - `full_report`: 선택. 전체 리포트(시장 지수 포함) 생성 여부

2. `/market_review` - 시장 지수 장 마감 리뷰 리포트를 가져옵니다

3. `/help` - 도움말 정보를 확인합니다

> 경계: `/analyze`는 등록된 지수 진입점과 종목명 입력을 지원합니다(종목명은 기존 이름 해석기를 재사용하여 legacy code로 제출). `/ask`와 `/batch`는 당분간 지수 입력을 지원하지 않습니다.

## 봇 테스트

1. 봇이 서버에 성공적으로 추가되었는지 확인합니다
2. 채널에 `/help`를 입력하면 봇이 도움말 정보를 반환합니다
3. `/analyze 600519`를 입력하여 종목 분석 기능을 테스트합니다(등록된 지수 `/analyze sh000016`, 종목명 `/analyze 贵州茅台`도 동일하게 사용 가능)
4. `/market_review`를 입력하여 시장 지수 장 마감 리뷰 기능을 테스트합니다

## 주의 사항

1. 봇이 채널에서 메시지를 보내고 Slash 명령을 사용할 수 있는 충분한 권한을 가지고 있는지 확인하세요
2. 보안을 위해 Bot Token을 정기적으로 갱신하세요
3. Bot Token을 누구와도 공유하지 마세요
4. 봇이 응답하지 않으면 다음을 확인하세요.
   - Bot Token이 올바른지
   - 채널 ID가 올바른지
   - 봇이 온라인 상태인지
   - 봇에 메시지 전송 권한이 있는지

## 문제 해결

- **봇이 명령에 응답하지 않음**: Bot Token과 채널 ID가 올바른지 확인하고, 봇이 서버에 추가되었는지 확인하세요
- **Slash 명령이 표시되지 않음**: 잠시 기다리거나(Discord가 명령을 동기화해야 함) 봇을 다시 추가하세요
- **메시지 전송 실패**: 채널 권한을 확인하고, 봇에 메시지 전송 권한이 있는지 확인하세요

## 관련 링크

- [Discord Developer Portal](https://discord.com/developers/applications)
- [Discord Bot Documentation](https://discordpy.readthedocs.io/en/stable/)
- [Discord Slash Commands](https://discord.com/developers/docs/interactions/application-commands)
