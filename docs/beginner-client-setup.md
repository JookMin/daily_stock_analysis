# 초보자용 클라이언트 설치 및 설정 가이드

이 문서는 코드를 모르고 클라이언트를 내려받아 바로 사용하고 싶은 사용자를 위한 것입니다. 목표는 간단합니다. 클라이언트를 내려받고, 모델 서비스 키(Key) 하나를 입력하고, 종목 코드를 입력한 뒤 첫 번째 분석 리포트를 생성하는 것입니다.

> 이 프로젝트가 생성하는 것은 보조 분석 리포트이며 투자 권유가 아닙니다. 실제 거래의 리스크는 직접 판단하세요.

## 사전 준비

1. Windows 또는 macOS 컴퓨터.
2. 모델 서비스 키(Key) 하나. 필요에 따라 서비스 제공자를 선택할 수 있습니다.
   - [Modelflare](https://modelflare.dev/sign-up?utm_source=github&utm_campaign=daily_stock_analysis) / [x6.ai](https://console.x6pro.io/register?code=zJ2qSdns): 집계 플랫폼으로, 한 플랫폼에서 여러 글로벌 주요 모델을 전환하며 쓰기에 적합합니다.
   - DeepSeek, Gemini, OpenAI, Anthropic, AIHubMix, Anspire Open 등 모델 서비스도 지원하므로 필요에 따라 선택하면 됩니다.
3. 분석하려는 종목 코드. 예: `600519,hk00700,AAPL`.

## 1. 클라이언트 다운로드

릴리스 페이지를 엽니다.

<https://github.com/ZhuLinsen/daily_stock_analysis/releases/latest>

페이지 아래쪽 `Assets`(첨부 파일)에서 다운로드합니다.

| 컴퓨터 | 다운로드할 파일 |
| --- | --- |
| Windows | `daily-stock-analysis-windows-installer-<버전 번호>.exe` |
| Windows, 설치 없이 사용 | `daily-stock-analysis-windows-noinstall-<버전 번호>.zip` |
| macOS Apple 칩 | `daily-stock-analysis-macos-arm64-<버전 번호>.dmg` |
| macOS Intel 칩 | `daily-stock-analysis-macos-x64-<버전 번호>.dmg` |

`latest.yml`, `*.blockmap`은 클라이언트 설치 패키지가 아니므로 다운로드할 필요가 없습니다.

Mac의 칩 종류를 모른다면: 왼쪽 위 Apple 아이콘 -> 이 Mac에 관하여를 클릭하고, M1/M2/M3/M4가 보이면 `arm64`를, Intel이 보이면 `x64`를 선택하세요.

## 2. 설치 및 실행

- Windows 설치 패키지: `.exe`를 더블 클릭하고 안내에 따라 설치합니다. 설치 디렉터리는 기본 위치를 사용하면 됩니다.
- Windows 무설치 패키지: `.zip`의 압축을 풀고 `Daily Stock Analysis.exe`를 더블 클릭합니다.
- macOS: `.dmg`를 더블 클릭하고 애플리케이션을 `Applications`로 드래그합니다. 현재 DMG는 Apple Developer 서명 및 공증을 거치지 않았으므로 Gatekeeper가 여전히 실행을 막을 수 있습니다. GitHub Releases 공식 첨부 파일에 한해 "개인정보 보호 및 보안"에서 열기를 허용해 보세요. 전체 제한 사항과 문제 해결 방법은 `docs/desktop-package.md`를 참고하세요.

macOS 사용자는 업그레이드하기 전에 클라이언트 설정에서 설정 백업을 한 번 내보내 두는 것을 권장합니다.

## 3. AI 모델 설정

클라이언트를 열고 다음으로 이동합니다.

`系统设置 -> AI 模型` (시스템 설정 -> AI 모델)

아래 방안 중 하나만 선택하면 됩니다.

> 중요: 설정을 변경할 때마다 페이지의 저장 버튼을 클릭해야 합니다. 저장 성공 안내가 보인 후에 페이지를 전환하거나 홈으로 돌아가세요.

### 방안 A: Modelflare(또는 x6.ai 등 집계 플랫폼)

1. 선택한 플랫폼(예: [Modelflare](https://modelflare.dev/sign-up?utm_source=github&utm_campaign=daily_stock_analysis) 또는 [x6.ai](https://console.x6pro.io/register?code=zJ2qSdns))에 가입 / 로그인한 후 API Key를 생성합니다.
2. 클라이언트로 돌아와 빠른 채널 추가에서 해당 템플릿을 선택합니다(예: `Modelflare（聚合平台）` 또는 `x6.ai（聚合平台）`, "聚合平台"은 집계 플랫폼이라는 뜻).
3. API Key를 붙여 넣습니다.
4. 모델명은 콘솔에서 이미 활성화된 모델을 선택합니다(또는 「获取模型」(모델 가져오기)을 클릭하여 선택). 잘 모르겠다면 먼저 콘솔의 추천 모델을 선택하세요.
5. 저장을 클릭하고, 저장 성공이 보이면 연결 테스트를 클릭합니다.

### 선택 방안: AIHubMix / Anspire Open

1. [AIHubMix](https://inferera.com/?aff=CfMq): 빠른 채널 추가에서 `AIHubmix（聚合平台）`를 선택하고, API Key를 붙여 넣은 뒤 계정에서 활성화된 모델을 선택하고, 저장 후 연결 테스트를 클릭합니다.
2. [Anspire Open](https://open.anspire.cn/dsa?share_code=QFBC0FYC): 빠른 채널 추가에서 `Anspire Open`을 선택하고, API Key를 붙여 넣은 뒤 계정에서 활성화된 모델을 선택하고, 저장 후 연결 테스트를 클릭합니다.

테스트 성공이 보이면 다음 단계로 진행합니다.

## 4. 관심 종목 입력

다음으로 이동합니다.

`系统设置 -> 基础设置` (시스템 설정 -> 기본 설정)

`自选股列表`(관심 종목 목록)을 찾아 다음과 같이 입력합니다.

`600519,hk00700,AAPL`

여러 종목은 영문 쉼표로 구분합니다. 일반적인 작성법:

- A주: `600519`, `300750`, `000001`
- 홍콩 주식: `hk00700`, `hk09988`
- 미국 주식: `AAPL`, `TSLA`, `NVDA`

입력한 후 저장을 클릭하고, 저장 성공이 보이면 홈으로 돌아갑니다.

## 5. 뉴스 소스 설정 권장

뉴스 소스는 필수는 아니지만 설정을 권장합니다. 최근 뉴스, 공시, 이벤트 드리븐, 핫이슈 테마 및 리스크 안내에 영향을 줍니다.

다음으로 이동합니다.

`系统设置 -> 数据源` (시스템 설정 -> 데이터 소스)

사용하는 모델 서비스에 따라 선택합니다.

1. 일반 모델 서비스: [SerpAPI](https://serpapi.com/github-daily-stock-analysis) 또는 [Tavily](https://tavily.com/)의 Key를 추가로 신청하여 `SerpAPI API Keys` 또는 `Tavily API Keys`에 입력하고 저장에 성공하면 됩니다.
2. Anspire를 사용하는 경우: `Anspire API Keys`를 검색 소스 중 하나로 입력할 수도 있습니다.

먼저 체험해 보고 싶다면 뉴스 소스를 건너뛰어도 되며, 클라이언트는 여전히 기본 분석을 생성할 수 있습니다.

## 6. 분석 시작

홈으로 돌아가서:

1. 종목 코드를 입력합니다. 예: `600519`.
2. 분석을 클릭합니다.
3. 작업이 대기 중, 분석 중에서 분석 완료로 바뀔 때까지 기다립니다.
4. 기록에서 리포트를 확인합니다.

## 자주 묻는 질문

### 다운로드 페이지에 파일이 많은데 어떤 것을 받아야 하나요?

일반 Windows 사용자는 `.exe` 설치 패키지를 다운로드하세요. `latest.yml`이나 `*.blockmap`은 다운로드하지 마세요.

### API Key를 입력했는데도 사용할 수 없나요?

다음 항목을 확인하세요.

1. Key를 빠짐없이 복사했는지, 불필요한 공백이 없는지.
2. 플랫폼 계정에 잔액이나 한도가 있는지.
3. 현재 모델이 활성화되어 있는지.
4. 연결 테스트에서 모델이 존재하지 않음, 권한 부족 또는 잔액 부족 안내가 표시되는지.

### 설정이 엉망이 되면 어떻게 하나요?

클라이언트 설정에서 설정 백업을 내보내 두세요. 문제가 생기면 이전 백업을 가져오거나, AI 모델, 관심 종목, 뉴스 소스 세 가지만 남기고 다시 설정할 수 있습니다.
