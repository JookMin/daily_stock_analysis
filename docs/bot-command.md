

## 1. 전체 설계

```mermaid
flowchart TB
    subgraph Platforms [외부 플랫폼]
        FS[Feishu]
        DT[DingTalk]
        WC[WeCom（개발 중）]
        TG[Telegram（개발 중）]
        More[기타 플랫폼...]
    end

    subgraph BotModule [bot/ 모듈]
        WH[Webhook Server]
        Adapters[플랫폼 어댑터]
        Dispatcher[명령 디스패처]
        Commands[명령 핸들러]
    end

    subgraph Core [기존 핵심 모듈]
        AS[AnalysisService]
        MA[MarketAnalyzer]
        NS[NotificationService]
    end

    FS -->|POST /bot/feishu| WH
    DT -->|POST /bot/dingtalk| WH
    WC -->|POST /bot/wecom| WH
    TG -->|POST /bot/telegram| WH

    WH --> Adapters
    Adapters -->|통일된 메시지 형식| Dispatcher
    Dispatcher --> Commands
    Commands --> AS
    Commands --> MA
    Commands --> NS
```



## 2. 디렉터리 구조

프로젝트 루트 디렉터리에 `bot/` 디렉터리를 새로 만듭니다.

```
bot/
├── __init__.py             # 모듈 진입점, 주요 클래스 export
├── models.py               # 통일된 메시지/응답 모델
├── dispatcher.py           # 명령 디스패처(핵심)
├── commands/               # 명령 핸들러
│   ├── __init__.py
│   ├── base.py             # 명령 추상 기본 클래스
│   ├── analyze.py          # /analyze 종목/지수 분석
│   ├── market.py           # /market 시장 지수 장 마감 리뷰
│   ├── help.py             # /help 도움말 정보
│   └── status.py           # /status 시스템 상태
└── platforms/              # 플랫폼 어댑터
    ├── __init__.py
    ├── base.py             # 플랫폼 추상 기본 클래스
    ├── feishu.py           # Feishu(飞书) 봇
    ├── dingtalk.py         # DingTalk 봇
    ├── dingtalk_stream.py  # DingTalk 봇 Stream
    ├── wecom.py            # WeCom 봇 (개발 중)
    └── telegram.py         # Telegram 봇 (개발 중)
```

## 3. 핵심 추상 설계

### 3.1 통일 메시지 모델 (`bot/models.py`)

```python
@dataclass
class BotMessage:
    """통일된 봇 메시지 모델"""
    platform: str           # 플랫폼 식별자: feishu/dingtalk/wecom/telegram
    user_id: str            # 발신자 ID
    user_name: str          # 발신자 이름
    chat_id: str            # 대화 ID(그룹 채팅 또는 개인 채팅)
    chat_type: str          # 대화 유형: group/private
    content: str            # 메시지 텍스트 내용
    raw_data: Dict          # 원본 요청 데이터(플랫폼별)
    timestamp: datetime     # 메시지 시각
    mentioned: bool = False # 봇을 @멘션했는지 여부

@dataclass
class BotResponse:
    """통일된 봇 응답 모델"""
    text: str               # 응답 텍스트
    markdown: bool = False  # Markdown 여부
    at_user: bool = True    # 발신자를 @멘션할지 여부
```

### 3.2 플랫폼 어댑터 기본 클래스 (`bot/platforms/base.py`)

```python
class BotPlatform(ABC):
    """플랫폼 어댑터 추상 기본 클래스"""
    
    @property
    @abstractmethod
    def platform_name(self) -> str:
        """플랫폼 식별 이름"""
        pass
    
    @abstractmethod
    def verify_request(self, headers: Dict, body: bytes) -> bool:
        """요청 서명 검증(보안 검사)"""
        pass
    
    @abstractmethod
    def parse_message(self, data: Dict) -> Optional[BotMessage]:
        """플랫폼 메시지를 통일 형식으로 파싱"""
        pass
    
    @abstractmethod
    def format_response(self, response: BotResponse) -> Dict:
        """통일 응답을 플랫폼 형식으로 변환"""
        pass
```

### 3.3 명령 기본 클래스 (`bot/commands/base.py`)

```python
class BotCommand(ABC):
    """명령 핸들러 추상 기본 클래스"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """명령 이름 (예: 'analyze')"""
        pass
    
    @property
    @abstractmethod
    def aliases(self) -> List[str]:
        """명령 별칭 (예: ['a', '分析'])"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """명령 설명"""
        pass
    
    @property
    @abstractmethod
    def usage(self) -> str:
        """사용 방법"""
        pass
    
    @abstractmethod
    async def execute(self, message: BotMessage, args: List[str]) -> BotResponse:
        """명령 실행"""
        pass
```

### 3.4 명령 디스패처 (`bot/dispatcher.py`)

```python
class CommandDispatcher:
    """명령 디스패처 - 싱글턴 패턴"""
    
    def __init__(self):
        self._commands: Dict[str, BotCommand] = {}
        self._aliases: Dict[str, str] = {}
    
    def register(self, command: BotCommand) -> None:
        """명령 등록"""
        self._commands[command.name] = command
        for alias in command.aliases:
            self._aliases[alias] = command.name
    
    def dispatch(self, message: BotMessage) -> BotResponse:
        """메시지를 해당 명령으로 분배"""
        # 1. 명령과 파라미터 파싱
        # 2. 명령 핸들러 조회
        # 3. 실행 후 응답 반환
```

## 4. 지원되는 명령

아래 별칭 중 중국어 별칭(`分析`, `大盘`, `批量`, `帮助`, `状态`)은 봇이 그대로 파싱하는 리터럴이므로 원문 그대로 입력해야 합니다. 각각 "분석", "시장 지수", "일괄", "도움말", "상태"를 뜻합니다.

| 명령 | 별칭 | 설명 | 예시 |

|------|------|------|------|

| /analyze | /a, 分析 | 지정한 종목 또는 등록된 지수 분석 | `/analyze 600519`, `/analyze sh000016`, `/analyze 上证50` |

| /market | /m, 大盘 | 시장 지수 장 마감 리뷰 | `/market` |

| /batch | /b, 批量 | 관심 종목 일괄 분석 | `/batch` |

| /help | /h, 帮助 | 도움말 정보 표시 | `/help` |

| /status | /s, 状态 | 시스템 상태 | `/status` |

### `/analyze` 지원 경계

- 종목: A주 6자리 숫자(`600519`), 홍콩 주식 `HK+5자리 숫자`(`hk00700`), 미국 주식 1-5개 알파벳(`AAPL`, `usfd`→`USFD`). 종목명(`贵州茅台`(구이저우마오타이))은 이번에 Bot 진입점에서 새로 노출됩니다. 기존 이름 해석기(`resolve_name_to_code`)를 재사용하여 해석한 후 legacy code로 제출하며, 구조화된 target은 포함하지 않습니다.
- 등록된 지수: 명시적 코드(`sh000016`), CSI alias(`930955.CSI`는 `csi930955`로 수렴), 등록된 중국어 이름(`上证50`(상하이50)) 모두 제출할 수 있습니다. 지수는 구조화된 `AnalysisTarget`으로 분석 Pipeline 전체에 전달되며, `sh000016`이 `SH000016`으로 바뀌지 않습니다.
- 등록되지 않은 CSI(예: `930956.CSI`), 기존 게이트에서 거부하던 코드 형태(예: `12345`, 접두사 없는 `00700`, `600519.SH`, 등록되지 않은 `sh999999`) 또는 인식할 수 없는 이름: 명확한 오류를 반환하며 작업을 제출하지 않습니다.
- 레지스트리 안에 동등한 이름의 모호성이 있을 때: 명시적 코드를 사용하도록 요구하며, 추측하거나 종목명 대체 처리로 들어가지 않습니다.

### Bot 지수 진입점 온라인 E2E smoke(`scripts/smoke_bot_index_entry.py`)

실제 `CommandDispatcher.dispatch_async -> AnalyzeCommand -> TaskService -> StockAnalysisPipeline`을 통해 단일 종목 분석을 온라인으로 끝까지 실행하는 데 사용되며, `SH.000016` / `上证50` / `930955.CSI` 세 가지 매트릭스 시나리오를 다룹니다. 어떤 webhook transport도 거치지 않습니다(온라인 의존성을 mock하지 않고 dry-run도 하지 않음).

실행(단일 target 인자, `--timeout` 기본값 900초):

```powershell
.venv\Scripts\python.exe scripts/smoke_bot_index_entry.py "SH.000016"
.venv\Scripts\python.exe scripts/smoke_bot_index_entry.py "上证50"
.venv\Scripts\python.exe scripts/smoke_bot_index_entry.py "930955.CSI"
```

프로세스 역할: worker는 독립 자식 프로세스에서 제출과 폴링을 수행하며(같은 프로세스의 `TaskService`), 한 줄짜리 `E2E_EVENT {json}` 이벤트를 출력합니다(`phase=submitted|completed|failed|timeout`, `target` 포함, 단계에 따라 `task_id`/`stock_code`/`result`/`error` 추가). 부모 프로세스는 deadline, 프로세스 트리 정리 및 종료 코드(0=성공 / 1=실패 / 124=타임아웃)만 담당합니다.

실패 의미: 작업 실패, completed이지만 결과가 불완전한 경우(canonical code 또는 등록 이름이 매트릭스 기대와 다르거나, `analysis_summary`/`operation_advice`/`trend_prediction` 중 하나라도 비어 있거나 공백뿐인 경우)에는 `failed` 이벤트를 출력하고 0이 아닌 코드로 종료합니다. 타임아웃 시 프로세스 트리를 정리하며(Windows `taskkill /T /F`, POSIX는 프로세스 그룹 종료), 정리에 성공하면 `timeout` 이벤트를 출력하고 124로 종료합니다. 정리에 실패하면 정리 오류가 포함된 `failed` 이벤트를 출력하고 1로 종료하며, DB / 리포트 / 알림 등 이미 발생한 부작용은 롤백하지 않습니다. 사용자가 Ctrl-C로 중단하면 부모 프로세스도 먼저 프로세스 트리를 정리합니다. 정리에 성공하면 중단을 그대로 전달하고, 실패하면 정리 오류가 포함된 `failed` 이벤트를 출력하고 1로 종료하며, 정리 실패를 절대 조용히 삼키지 않습니다. worker의 기대 code/name은 스크립트에 내장된 매트릭스 권위 매핑(`SH.000016`/`上证50` → `sh000016`/`上证50`, `930955.CSI` → `csi930955`/`红利低波100`)에서 가져오며, 응답이나 작업 결과가 스스로 보고한 식별자를 신뢰하지 않습니다. 제출 응답의 `stock_code`가 기대와 다르면 기대값과 실제값이 포함된 명시적 mismatch 오류를 출력합니다(failed 이벤트에 구조화된 `stock_code` 실제값도 함께 포함). 매트릭스 외의 target과 양수가 아닌 `--timeout`은 제출 및 자식 프로세스 spawn 전에 거부됩니다(파라미터/입력 오류, 종료 코드 2). worker의 예기치 않은 예외(dispatch/폴링/이벤트 직렬화)는 `failed` 이벤트를 출력하고 1로 종료하며(예외 근거는 stderr에 보존), `KeyboardInterrupt`는 일반 실패로 처리하지 않습니다. 부모 프로세스는 worker의 그 밖의 모든 종료 코드를 1로 정규화하므로, 런타임 계약은 0 / 1 / 124만 노출합니다. 부모 프로세스는 내부 `--worker` flag로 자식 프로세스를 명시적으로 실행하며, 환경 변수에 의존하지 않습니다.

사전 조건: 네트워크와 데이터 소스/AI 자격 증명 설정이 모두 갖춰져 있어야 합니다(온라인 경로). 이 스크립트는 오프라인 gate에 속하지 않으며 CI에 들어가지 않습니다.

## 5. `/status`와 모델 설정 진단 안내

### 설정 가능한 계층과 가용성 판단 근거

- `/status`가 표시하는 LLM 가용성은 시스템의 통일된 런타임 우선순위를 따릅니다.
  - `LITELLM_CONFIG`(LiteLLM YAML)
  - `LLM_CHANNELS`
  - legacy provider 키(`GEMINI_API_KEY` / `OPENAI_API_KEY` / `ANTHROPIC_API_KEY` / `DEEPSEEK_API_KEY`)
- 기본 모델(`LITELLM_MODEL` 또는 `AGENT_LITELLM_MODEL`)이 현재 활성 계층에 사용 가능한 출처가 없으면 "AI 服务未配置"(AI 서비스 미설정)를 표시하며, 사용자에게 보이는 원인 행을 유지합니다.
- 이 저장소의 `requirements.txt` 런타임 의존성 제약은 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`이며, 이 제약 범위 내에서 이 경로는 기존 호환 동작을 기준으로 합니다.
- 이 진단 규칙은 `GET /api/v1/system/config/setup/status`의 LLM 검사와 일치합니다. `LITELLM_CONFIG`/`LLM_CHANNELS`가 높은 우선순위이며, 모드를 전환할 때 조용한 마이그레이션은 하지 않습니다. 이전 모드로 돌아가려면 사용자가 명시적으로 과거 값을 복원하거나 롤백해야 합니다.

### 폴백 및 마이그레이션 경계

- `LITELLM_CONFIG`와 `LLM_CHANNELS` 중 하나라도 적용되면, 하위 legacy 설정은 해당 계층에서 무시됩니다(이번 호출의 출처로 계속 사용되지 않음).
- 진단 강화는 silent migration을 하지 않습니다. `GEMINI_*`, `OPENAI_*`, `ANTHROPIC_*`, `LITELLM_*`의 과거 값을 능동적으로 비우거나 삭제하지 않으며, 가용성 진단에서 안내만 합니다.

### 공식 호환 출처(문제 해결 확인용)

- LiteLLM 공식 사이트: <https://docs.litellm.ai/>
- LiteLLM OpenAI Compatible 안내: <https://docs.litellm.ai/docs/providers/openai_compatible>
- OpenAI Chat API: <https://platform.openai.com/docs/api-reference/chat>
- DeepSeek API 문서: <https://api-docs.deepseek.com/>
- Kimi Moonshot 호환 안내: <https://platform.moonshot.ai/docs/guide/compatibility>
- Gemini OpenAI 호환 안내: <https://ai.google.dev/gemini-api/docs/openai>
- Ollama API 문서: <https://github.com/ollama/ollama/blob/main/docs/api.md>

## 6. Webhook 라우팅

[api/v1/router.py](../api/v1/router.py)에서 라우트를 등록합니다.

```python
# Webhook 라우트
/bot/feishu      # POST - Feishu(飞书) 이벤트 콜백
/bot/dingtalk    # POST - DingTalk 이벤트 콜백
/bot/wecom       # POST - WeCom 이벤트 콜백 (개발 중)
/bot/telegram    # POST - Telegram 업데이트 콜백 (개발 중)
```

## 설정

[config.py](../src/config.py)에 봇 설정을 새로 추가합니다.

```python
# === 봇 설정 ===
bot_enabled: bool = False              # 봇 활성화 여부
bot_command_prefix: str = "/"          # 명령 접두사

# Feishu(飞书) 봇(이벤트 구독)
feishu_app_id: str                     # 기존
feishu_app_secret: str                 # 기존
feishu_verification_token: str         # 신규: 이벤트 검증 Token
feishu_encrypt_key: str                # 신규: 암호화 키

# DingTalk 봇(애플리케이션)
dingtalk_app_key: str                  # 신규
dingtalk_app_secret: str               # 신규

# WeCom 봇(개발 중)
wecom_token: str                       # 신규: 콜백 Token
wecom_encoding_aes_key: str            # 신규: EncodingAESKey

# Telegram 봇(개발 중)
telegram_bot_token: str                # 기존
telegram_webhook_secret: str           # 신규: Webhook 키
```

## 확장 안내
### 알림 플랫폼을 새로 추가하는 방법

1. `bot/platforms/`에 새 파일을 만듭니다
2. `BotPlatform` 기본 클래스를 상속합니다
3. `verify_request`, `parse_message`, `format_response`를 구현합니다
4. 라우트에 Webhook 엔드포인트를 등록합니다

### 명령을 새로 추가하는 방법

1. `bot/commands/`에 새 파일을 만듭니다
2. `BotCommand` 기본 클래스를 상속합니다
3. `execute` 메서드를 구현합니다
4. 디스패처에 명령을 등록합니다

## 보안 관련 설정

- 명령 빈도 제한 지원(남용 방지)
- 민감한 작업(예: 일괄 분석)에는 권한 화이트리스트를 설정할 수 있습니다

[config.py](../src/config.py)에 봇 보안 설정을 새로 추가합니다.

```python
    bot_rate_limit_requests: int = 10     # 빈도 제한: 윈도 내 최대 요청 수
    bot_rate_limit_window: int = 60       # 빈도 제한: 윈도 시간(초)
    bot_admin_users: List[str] = field(default_factory=list)  # 관리자 사용자 ID 목록, 민감한 작업 제한
```
