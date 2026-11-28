# DingTalk 기업 봇 설정

## DingTalk 봇
DingTalk 봇이 메시지를 수신하려면 기업 봇 기능을 사용해야 합니다
https://open.dingtalk.com/document/dingstart/configure-the-robot-application

메시지 수신은 `Http모드`(공인 주소 설정 필요)와 `Stream모드` 두 가지가 있으며, `Stream모드` 사용을 권장합니다

애플리케이션 생성 단계: https://open.dingtalk.com/document/dingstart/create-application

애플리케이션 개발 > 기업 내부 애플리케이션 > DingTalk 애플리케이션 > 애플리케이션 생성 > 애플리케이션 기능 추가 > 봇 (콘솔 원문: 应用开发 > 企业内部应用 > 钉钉应用 > 创建应用 > 添加应用能力 > 机器人)

### 봇 추가

![img.png](add-dingding-bot.png)

### 봇이 Stream모드를 사용하도록 설정

![configbot.png](configbot.png)

### 애플리케이션 자격 증명 가져오기
![img.png](appkey.png)

### DingTalk 자격 증명 설정
DingTalk 애플리케이션 자격 증명을 설정 파일에 입력합니다
![img.png](envconfig.png)

### 애플리케이션 게시
![img.png](img.png)

![img.png](group.png)

![img.png](add-group-bot.png)

### 아래로 스크롤하면 추가된 기업 봇이 보입니다
![img_1.png](img_1.png)

### 봇 명령 테스트
![img_3.png](img_3.png)