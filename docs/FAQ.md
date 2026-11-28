# ❓ 자주 묻는 질문 (FAQ)

이 문서는 사용자가 사용 중에 겪는 흔한 문제와 해결 방법을 정리한 것입니다.

---

## 🖥️ 소스 설치

### Windows 의존성 설치 경로가 너무 긴 경우

`pip install -r requirements.txt`가 `.venv\Lib\site-packages\litellm\` 안의 파일을 쓰는 중에 `OSError: [Errno 2]`를 보고하고 Windows 긴 경로 지원을 안내한다면, 전체 설치 경로가 Windows의 경로 길이 제한을 초과했을 수 있습니다.

소스를 더 짧고 쓰기 권한이 있는 디렉터리(예: `C:\dsa`)에 다시 clone하거나 압축을 푼 뒤, 해당 디렉터리에서 PowerShell로 새 가상 환경을 만들고 다시 설치하세요.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Windows 긴 경로 지원의 적용 조건은 [Microsoft Learn](https://learn.microsoft.com/windows/win32/fileio/maximum-file-path-limitation)을 참고하세요.

---

## 📊 데이터 관련

### Q1: 미국 주식 코드(예: AMD, AAPL) 분석 시 가격이 올바르게 표시되지 않나요?

**현상**: 미국 주식 코드를 입력한 뒤 표시되는 가격이 명백히 틀리거나(예: AMD가 7.33위안으로 표시) A주로 잘못 인식됩니다.

**원인**: 초기 버전의 코드 매칭 로직이 중국 본토 A주 규칙을 먼저 시도하여 코드 충돌이 발생했습니다.

**해결 방법**:
1. v2.3.0에서 수정되었으며, 현재 시스템은 미국 주식 코드를 자동으로 인식합니다
2. 여전히 문제가 있다면 `.env`에서 다음을 설정할 수 있습니다:
   ```bash
   YFINANCE_PRIORITY=0
   ```
   이렇게 하면 미국 주식 데이터를 가져올 때 Yahoo Finance 데이터 소스를 우선 사용합니다

> 📌 관련 Issue: [#153](https://github.com/ZhuLinsen/daily_stock_analysis/issues/153)

---

### Q2: 리포트의 "거래량 비율(量比)" 필드가 비어 있거나 N/A로 표시되나요?

**현상**: 분석 리포트에 거래량 비율 데이터가 없어 AI가 거래량 증감을 판단하는 데 영향을 줍니다.

**원인**: 기본 실시간 시세 소스 일부(예: Sina 인터페이스)는 거래량 비율 필드를 제공하지 않습니다.

**해결 방법**:
1. v2.3.0에서 수정되었으며, Tencent 인터페이스가 이제 거래량 비율 파싱을 지원합니다
2. 실시간 시세 소스 우선순위를 다음과 같이 설정하는 것을 권장합니다:
   ```bash
   REALTIME_SOURCE_PRIORITY=tencent,akshare_sina,efinance,akshare_em
   ```
3. 시스템에 5일 평균 거래량 계산이 폴백 로직으로 내장되어 있습니다

> 📌 관련 Issue: [#155](https://github.com/ZhuLinsen/daily_stock_analysis/issues/155)

---

### Q3: Tushare 데이터 가져오기에 실패하며 Token이 틀렸다고 나오나요?

**현상**: 로그에 `Tushare 获取数据失败: 您的token不对，请确认`(Tushare 데이터 가져오기 실패: token이 올바르지 않으니 확인하세요)가 표시됩니다

**해결 방법**:
1. **Tushare 계정이 없는 경우**: `TUSHARE_TOKEN`을 설정할 필요가 없으며, 시스템이 자동으로 무료 데이터 소스(AkShare, Efinance)를 사용합니다
2. **Tushare 계정이 있는 경우**: Token이 올바른지 확인하세요. [Tushare Pro](https://tushare.pro/weborder/#/login?reg=834638 ) 개인 센터에서 확인할 수 있습니다
3. 이 프로젝트의 모든 핵심 기능은 Tushare 없이도 정상적으로 동작합니다

---

### Q4: 데이터 가져오기가 속도 제한에 걸리거나 빈 값이 반환되나요?

**현상**: 로그에 `熔断器触发`(서킷 브레이커 트리거)가 표시되거나 데이터가 `None`으로 반환되며, 또는 `RemoteDisconnected`, `push2his.eastmoney.com` 연결이 닫힘 등이 나타납니다

**원인**: 무료 데이터 소스(Eastmoney, Sina 등)에는 크롤링 방지 메커니즘이 있어, 짧은 시간에 대량으로 요청하면 속도 제한에 걸립니다.

**해결 방법**:
1. 시스템에 다중 데이터 소스 자동 전환과 서킷 브레이크 보호가 내장되어 있습니다
2. 관심 종목 수를 줄이거나 요청 간격을 늘립니다
3. 분석을 자주 수동으로 트리거하지 않습니다
4. Eastmoney 인터페이스가 자주 실패하면 `ENABLE_EASTMONEY_PATCH=true`를 설정하여 Eastmoney 패치를 활성화할 수 있습니다(NID 토큰과 무작위 User-Agent를 주입하여 속도 제한에 걸릴 확률을 낮춤)
5. `MAX_WORKERS=1`로 바꿔 직렬로 가져오면 Eastmoney에 대한 동시 부하를 줄일 수 있습니다

---

## ⚙️ 설정 관련

### Q5: GitHub Actions 실행이 실패하며 환경 변수를 찾을 수 없다고 나오나요?

**현상**: Actions 로그에 `GEMINI_API_KEY` 또는 `STOCK_LIST`가 정의되지 않았다고 표시됩니다

**원인**: GitHub는 `Secrets`(암호화)와 `Variables`(일반 변수)를 구분하며, 설정 위치가 잘못되면 읽기에 실패합니다.

**해결 방법**:
1. 저장소의 `Settings` → `Secrets and variables` → `Actions`로 이동합니다
2. **Secrets**(`New repository secret` 클릭): 민감한 정보를 저장합니다
   - `GEMINI_API_KEY`
   - `OPENAI_API_KEY`
   - `TELEGRAM_BOT_TOKEN`
   - 각종 Webhook URL
3. **Variables**(`Variables` 탭 클릭): 민감하지 않은 설정을 저장합니다
   - `STOCK_LIST`
   - `GEMINI_MODEL`
   - `REPORT_TYPE`

> 호환 설명: 일일 분석 workflow는 `STOCK_LIST`라는 이름의 Environment에도 바인딩되므로, 실수로 `STOCK_LIST`를 해당 Environment variables에 넣어도 읽힙니다. 하지만 권장 위치는 여전히 Repository variables입니다. 일일 작업이 수동 승인을 기다리길 원하지 않는다면, 해당 Environment에 required reviewers, wait timer 또는 배포 브랜치 제한을 설정하지 마세요.

---

### Q6: .env 파일을 수정한 뒤 설정이 적용되지 않나요?

**해결 방법**:
1. `.env` 파일이 프로젝트 루트 디렉터리에 있는지 확인합니다
2. **Docker 배포 / WebUI 시스템 설정**:
   - `--env-file .env` / Compose `env_file`은 호스트의 `.env`를 시작 환경 변수로 컨테이너에 주입할 뿐이며, 컨테이너 내부의 `/app/.env`를 자동으로 생성하거나 다시 쓰지 않습니다
   - WebUI 설정 페이지는 현재 활성 `.env` 파일에 일부 키가 없을 때 시작 시 주입된 같은 이름의 환경 변수를 폴백으로 표시합니다. 하지만 "`.env` 내보내기"는 여전히 현재 활성 설정 파일의 내용만 내보냅니다
   - WebUI에서 저장한 `STOCK_LIST`, `SCHEDULE_ENABLED`, `SCHEDULE_TIME`, `SCHEDULE_TIMES`, `SCHEDULE_RUN_IMMEDIATELY`, `RUN_IMMEDIATELY`는 컨테이너 내부의 `.env`에 다시 쓰입니다
   - WebUI에서 저장하면 현재 프로세스의 설정 재로드가 트리거됩니다. 실행 중인 읽기 경로는 새로 기록된 `.env`를 즉시 사용하며, 예를 들어 예약 작업은 저장 후의 `STOCK_LIST`를 계속 핫 리로드합니다
   - 컨테이너 시작 명령에 이러한 같은 이름의 환경 변수를 전달했다면(예: `--env-file .env`, `docker run -e ...` 또는 Compose `environment:`), 이후 재시작 시 여전히 시작 환경 변수가 우선할 수 있습니다. WebUI 저장 값이 우선하게 하려면 이러한 같은 이름의 override를 함께 업데이트하거나 제거하세요
   - WebUI에서 저장한 설정을 영속화하려면 `ENV_FILE`을 `/app/data/runtime.env` 등 쓰기 가능한 데이터 볼륨 파일로 지정하고, 호스트의 `.env`를 단일 파일로 `/app/.env`에 마운트하지 마세요
   - `SCHEDULE_ENABLED`, `SCHEDULE_TIME`, `SCHEDULE_TIMES`를 저장하면 WebUI/API/Desktop 장기 실행 프로세스가 새 설정에 따라 runtime scheduler를 시작/중지하거나 재구성합니다. `--serve-only` 또는 Desktop 프로세스를 재시작하면 활성화된 daily jobs가 복원되지만, 시작 시 즉시 분석을 실행하지는 않습니다
   - `SCHEDULE_RUN_IMMEDIATELY`와 `RUN_IMMEDIATELY`는 여전히 시작 시점/일회성 실행 설정이므로, 저장해도 즉시 분석이 한 번 트리거되지 않습니다
   - `SCHEDULE_STARTUP_DEDUP`은 순수 CLI 예약 모드에서 시작 시 즉시 실행의 당일 중복 제거를 제어하며(당일 이미 성공한 전체 분석이 있으면 시작 시 보충 실행을 건너뜀. 자세한 내용은 `docs/full-guide.md` 설정 표 참고), 마찬가지로 시작 시점 설정에 속합니다
3. **Docker에서 `.env`를 수동으로 수정한 경우**: 수정 후에는 여전히 컨테이너를 재시작하는 것을 권장합니다
   ```bash
   docker-compose down && docker-compose up -d
   ```
4. **GitHub Actions**: `.env` 파일은 적용되지 않으며, 반드시 Secrets/Variables에 설정해야 합니다
5. 여러 `.env` 파일(예: `.env.local`)이 있어 덮어쓰이고 있지 않은지 확인합니다

---

### Q7: 프록시를 통해 Gemini/OpenAI API에 접근하도록 설정하려면?

**해결 방법**:

`.env`에서 다음을 설정합니다:
```bash
USE_PROXY=true
PROXY_HOST=127.0.0.1
PROXY_PORT=10809
```

> ⚠️ 주의: 프록시 설정은 로컬 실행에서만 적용되며, GitHub Actions 환경에서는 프록시를 설정할 필요가 없습니다.

---

### LLM 설정 관련 자주 묻는 질문

> 전체 설명은 [LLM 설정 가이드](LLM_CONFIG_GUIDE.md)를 참고하세요.

**Q: GEMINI_API_KEY와 LLM_CHANNELS를 모두 설정했는데, 왜 채널만 사용하나요?**

시스템은 우선순위에 따라 한 가지만 사용합니다: 고급 모델 라우팅 YAML(`LITELLM_CONFIG`) > `LLM_CHANNELS` > legacy keys. 단, YAML은 파일을 정상적으로 파싱할 수 있고 유효한 `model_list`를 생성한 경우에만 적용됩니다. YAML 경로가 유효하지 않거나 내용이 비어 있으면 시스템은 자동으로 `LLM_CHANNELS` 또는 legacy keys로 폴백합니다. 어느 한 계층이 실제로 적용되면 더 낮은 우선순위의 설정은 해석에 참여하지 않습니다.

**Q: check_env가 "未配置可用 AI 模型"(사용 가능한 AI 모델이 설정되지 않음)을 출력하면 어떻게 하나요?**

기본적으로 먼저 서비스 제공자 하나를 골라 해당 API Key를 입력하세요. 주 모델을 고정해야 한다면 `LITELLM_MODEL=provider/model`을 추가하고, 여러 모델을 전환하려면 `LLM_CHANNELS` 또는 고급 모델 라우팅 YAML을 설정합니다. `python scripts/check_env.py --config`로 설정을 검증하고, `python scripts/check_env.py --llm`으로 실제로 API를 호출하여 테스트합니다.

**Q: 여러 모델(예: AIHubmix + DeepSeek + Gemini)을 동시에 사용하려면?**

채널 모드를 사용합니다: `LLM_CHANNELS=aihubmix,deepseek,gemini`를 설정하고, 각 채널의 `LLM_{NAME}_BASE_URL`, `LLM_{NAME}_API_KEY`, `LLM_{NAME}_MODELS`를 설정합니다. Web 설정 페이지 → AI 모델 → AI 모델 연결에서 시각적으로 설정할 수도 있습니다.

**Q: 종목 질의(问股)/Agent가 사용 가능한 LLM이 설정되지 않았다고 하는데, 이전의 `GEMINI_*` / `OPENAI_*` / `ANTHROPIC_*` 설정만 있다면 어떻게 하나요?**

먼저 현재 `LITELLM_CONFIG` 또는 `LLM_CHANNELS`가 활성화되어 있는지 확인하세요. 활성화되어 있다면 상위 계층 설정이 legacy keys를 덮어씁니다. 이 두 계층을 활성화하지 않았고 `AGENT_LITELLM_MODEL`이 비어 있다면, 종목 질의 Agent는 여전히 legacy provider 모델을 자동으로 상속합니다: `GEMINI_MODEL`, `OPENAI_MODEL`, `ANTHROPIC_MODEL`이 각각 해당 provider 접두사의 LiteLLM 모델명으로 매핑됩니다. 이번 수정은 이전 설정을 조용히 마이그레이션하거나 비우지 않으며, "실제 누락 원인"을 프런트엔드에 바로 반환하여 key가 없는지, 모델명이 없는지, 아니면 상위 설정에 의해 덮어쓰였는지 판단하기 쉽게 할 뿐입니다. 전체 호환 의미는 [LLM 설정 가이드](LLM_CONFIG_GUIDE.md)의 "问股 Agent / LiteLLM 配置兼容说明"(종목 질의 Agent / LiteLLM 설정 호환 설명)을 참고하세요.

---

## 📱 푸시 관련

### Q8: 봇 푸시가 실패하며 메시지가 너무 길다고 나오나요?

**현상**: 분석은 성공했지만 푸시를 받지 못했고, 로그에 400 오류 또는 `Message too long`이 표시됩니다

**원인**: 플랫폼마다 메시지 길이 제한이 다릅니다:
- WeCom: 4KB
- Feishu: 20KB
- DingTalk: 20KB

**해결 방법**:
1. **자동 분할**: 최신 버전에서는 긴 메시지 자동 분할이 구현되어 있습니다
2. **개별 종목 푸시 모드**: `SINGLE_STOCK_NOTIFY=true`를 설정하면 종목 하나의 분석이 끝날 때마다 즉시 푸시합니다
3. **간략 리포트**: `REPORT_TYPE=simple`을 설정하여 간략 형식을 사용합니다
4. **로컬 리포트만 저장**: 알림 채널을 하나도 설정하지 않았더라도 `SINGLE_STOCK_NOTIFY=true`는 개별 종목 리포트를 `reports/report_YYYYMMDD_<종목 코드>.md`에 저장합니다

---

### Q8.1: 분석은 끝났는데 `reports/`에 리포트 파일이 생성되지 않았나요?

**흔한 원인**:
1. `STOCK_LIST`가 비어 있고, 이번 실행에서 시장 지수 장 마감 리뷰도 활성화되지 않았습니다
2. 종목 목록은 비어 있지 않지만 개별 종목 분석이 모두 실패하여 최종적으로 성공한 결과가 없습니다
3. 개별 종목 결과는 생성되었지만 `reports/`에 쓰는 과정에서 실패했습니다(예: 디렉터리 권한 또는 마운트 문제)

**현재 동작**:
1. CLI로 분석을 시작하면 위 시나리오의 실패 원인을 명시적으로 기록합니다
2. `--serve`가 아닌 독립 실행 모드는 0이 아닌 종료 코드를 반환하여, 워크플로가 "리포트 미생성"을 성공으로 오판하지 않도록 합니다
3. 개별 종목 푸시 모드이고 알림이 설정되지 않은 경우에도 트러블슈팅을 위해 로컬 Markdown 리포트를 계속 저장합니다

### Q9: Telegram 푸시 메시지를 받지 못하나요?

**해결 방법**:
1. `TELEGRAM_BOT_TOKEN`과 `TELEGRAM_CHAT_ID`가 모두 설정되어 있는지 확인합니다
2. Chat ID 얻는 방법:
   - Bot에게 아무 메시지나 보냅니다
   - `https://api.telegram.org/bot<TOKEN>/getUpdates`에 접속합니다
   - 반환된 JSON에서 `chat.id`를 찾습니다
3. Bot이 대상 그룹에 추가되어 있는지 확인합니다(그룹 채팅인 경우)
4. 로컬 실행 시 Telegram API에 접근할 수 있어야 합니다(프록시가 필요할 수 있음)

---

### Q10: WeCom Markdown 형식이 제대로 표시되지 않나요?

**해결 방법**:
1. WeCom은 Markdown 지원이 제한적이므로 다음 설정을 시도해 볼 수 있습니다:
   ```bash
   WECHAT_MSG_TYPE=text
   ```
2. 이렇게 하면 일반 텍스트 형식의 메시지를 보냅니다

---

## 🤖 AI 모델 관련

### Q11: Gemini API가 429 오류(요청 과다)를 반환하나요?

**현상**: 로그에 `Resource has been exhausted` 또는 `429 Too Many Requests`가 표시됩니다

**해결 방법**:
1. Gemini 무료 버전에는 속도 제한(약 15 RPM)이 있습니다
2. 동시에 분석하는 종목 수를 줄입니다
3. 요청 지연을 늘립니다:
   ```bash
   GEMINI_REQUEST_DELAY=5
   ANALYSIS_DELAY=10
   ```
4. 또는 OpenAI 호환 API를 대안으로 전환합니다

---

### Q12: DeepSeek 등 중국산 모델을 사용하려면?

**설정 방법**:

```bash
# GEMINI_API_KEY는 설정할 필요가 없습니다
OPENAI_API_KEY=sk-xxxxxxxx
OPENAI_BASE_URL=https://api.deepseek.com
OPENAI_MODEL=deepseek-flash
# deepseek-chat / deepseek-reasoner는 여전히 호환되지만, 공식적으로 2026/07/24 이후 폐기로 표시되었습니다. 이전 별칭 deepseek-v4-flash는 임시 호환만 제공합니다
```

지원되는 모델 서비스:
- DeepSeek: `https://api.deepseek.com`
- Qwen(通义千问): `https://dashscope.aliyuncs.com/compatible-mode/v1`
- Moonshot: `https://api.moonshot.cn/v1`

---

### Q12b: Ollama 로컬 모델을 사용하려면?

**설정 방법**: `OLLAMA_API_BASE` + `LITELLM_MODEL`을 사용하거나, 채널 모드(`LLM_CHANNELS=ollama` + `LLM_OLLAMA_BASE_URL` + `LLM_OLLAMA_MODELS`)를 사용합니다.

**주의할 점**: `OPENAI_BASE_URL`로 Ollama를 설정하지 마세요. 그렇지 않으면 시스템이 URL을 잘못 조합합니다(예: 404, `api/generate/api/show`). 자세한 내용은 [LLM 설정 가이드](LLM_CONFIG_GUIDE.md)의 예시 4와 채널 예시를 참고하세요.

---

### Q12c: 실행 시 `OllamaException / APIConnectionError`(All LLM models failed)가 발생하면?

**증상**: 로그에 `litellm.APIConnectionError: OllamaException` 또는 `Analysis failed: All LLM models failed (tried 1 model(s))`가 나타납니다.

다음 5가지 확인 사항을 하나씩 점검하세요:

1. **Ollama 서비스가 시작되었는지**
   ```bash
   # 프로세스 확인
   pgrep -a ollama
   # 출력이 없으면 먼저 시작
   ollama serve
   ```
   서비스가 수신 중인지 확인합니다: `curl http://localhost:11434`는 `Ollama is running`을 반환해야 합니다.

2. **`OLLAMA_API_BASE`가 올바르게 설정되었는지**
   - ✅ 올바름: `OLLAMA_API_BASE=http://localhost:11434`
   - ❌ 잘못됨: Ollama 주소를 `OPENAI_BASE_URL`에 입력하면 URL 경로가 잘못 조합됩니다(예: `…/api/generate/api/show`).

3. **모델명에 `ollama/` 접두사를 붙였는지**
   - ✅ 올바름: `LITELLM_MODEL=ollama/qwen3:8b`
   - ❌ 잘못됨: `LITELLM_MODEL=qwen3:8b`(접두사가 없어 litellm이 Ollama로 라우팅할 수 없음)

4. **모델이 로컬에 다운로드되었는지**
   ```bash
   ollama list          # 보유한 모델 확인
   ollama pull qwen3:8b # 없으면 먼저 가져오기
   ```

5. **원격 배포 / Docker 시의 네트워크와 방화벽**
   - Ollama와 프로그램이 같은 호스트에 있지 않다면 `OLLAMA_API_BASE`를 실제 IP로 바꿔야 합니다. 예: `http://192.168.1.100:11434`.
   - 방화벽에서 11434 포트를 허용했는지, 그리고 Ollama 시작 시 올바른 주소에 바인딩했는지(`OLLAMA_HOST=0.0.0.0:11434`) 확인합니다.

> 전체 설정 예시는 [LLM 설정 가이드 → 예시 4(Ollama)](LLM_CONFIG_GUIDE.md#예시-4-ollama-로컬-모델-사용)를 참고하세요.

---

## 🐳 Docker 관련

### Q13: Docker 컨테이너가 시작 직후 바로 종료되나요?

**해결 방법**:
1. 컨테이너 로그를 확인합니다:
   ```bash
   docker logs <container_id>
   ```
2. 흔한 원인:
   - 환경 변수가 올바르게 설정되지 않음
   - `.env` 파일 형식 오류(예: 불필요한 공백)
   - 의존성 패키지 버전 충돌

---

### Q14: Docker에서 API 서비스에 접근할 수 없나요?

**해결 방법**:
1. 시작 명령에 `--host 0.0.0.0`이 포함되어 있는지 확인합니다(127.0.0.1이면 안 됨)
2. 포트 매핑이 올바른지 확인합니다:
   ```yaml
   ports:
     - "8000:8000"
   ```

---

### Q14.1: Docker에서 네트워크/DNS 해석에 실패하나요(예: api.tushare.pro, searchapi.eastmoney.com을 해석할 수 없음)?

**현상**: 로그에 `Temporary failure in name resolution` 또는 `NameResolutionError`가 표시되며, 주식 데이터 API와 대형 모델 API 모두에 접근할 수 없습니다.

**원인**: 사용자 정의 bridge 네트워크에서는 컨테이너가 Docker 내장 DNS를 사용하며, 사이드 라우터나 특정 네트워크 환경에서는 해석에 실패할 수 있습니다.

**해결 방법**(우선순위 순으로 시도):

1. **DNS를 명시적으로 설정**: `docker/docker-compose.yml`의 `x-common` 아래에 다음을 추가합니다:
   ```yaml
   dns:
     - 223.5.5.5
     - 119.29.29.29
     - 8.8.8.8
   ```
   그런 다음 `docker-compose down`과 `docker-compose up -d --force-recreate`를 실행하여 컨테이너를 다시 생성합니다.

2. **host 네트워크 모드로 전환**: 위 방법으로도 해결되지 않으면 `server` 서비스 아래에 `network_mode: host`를 추가하고 `ports` 매핑을 제거합니다. host 모드에서는 `ports`가 무효하며, **포트는 `command`의 `--port`로 지정합니다**. 호스트의 기본 포트가 이미 사용 중이면 다른 포트로 바꿀 수 있으며(예: `.env`에서 `API_PORT=8080` 설정), 해당 `http://localhost:8080`으로 접속합니다.

> 📌 관련 Issue: [#372](https://github.com/ZhuLinsen/daily_stock_analysis/issues/372)

---

### Q14.2: Docker 설치 시 소프트웨어 버전 번호는 어느 파일에 적혀 있나요?

**결론**: Docker 사용자에게 **가장 권위 있는 버전은 특정 Python 소스 파일의 상수가 아니라 실제로 사용 중인 이미지 tag입니다**.

**이유**:
1. 저장소의 Docker 배포는 `.github/workflows/docker-publish.yml`에 의해 트리거되며, `v*.*.*` 형식의 Git tag(예: `v3.12.0`)를 push할 때만 해당 배포 이미지가 생성됩니다.
2. 즉 Docker 이미지 버전은 본질적으로 **GitHub Release / Git tag**를 따르며, `main.py`, `server.py` 또는 기타 백엔드 소스에 하드코딩되어 있지 않습니다.
3. `apps/dsa-web/package.json`의 `version`은 현재 플레이스홀더 값 `0.0.0`이며, WebUI "버전 정보" 카드는 정적 리소스가 다시 빌드되었는지 확인하는 용도에 더 적합하고 Docker 배포 버전으로 간주해서는 안 됩니다.
4. 데스크톱 앱 버전은 별도로 관리되며 `apps/dsa-desktop/package.json`의 `version` 필드에 적혀 있습니다. 이는 Electron 데스크톱 앱만을 나타내며 Docker 이미지 버전을 나타내지 않습니다.

**현재 Docker 버전 확인 방법**:
1. **먼저 배포 명령이나 Compose 파일의 이미지 tag를 확인합니다**: 예를 들어 `ghcr.io/zhulinsen/daily_stock_analysis:v3.12.0`에서 `v3.12.0`이 현재 배포 버전입니다.
2. **`latest`를 pull했다면**: 당시의 `docker pull` / `docker-compose.yml` / 배포 스크립트를 다시 확인하거나, [GitHub Releases](https://github.com/ZhuLinsen/daily_stock_analysis/releases)와 대조하여 해당 배포 기록을 확인하세요.
3. **프런트엔드가 새 빌드로 업데이트되었는지만 확인하고 싶다면**: WebUI의 "시스템 설정" 페이지를 열어 `构建标识`(빌드 식별자) / `构建时间`(빌드 시간)을 확인할 수 있습니다. 이는 정적 리소스가 새로 고쳐졌는지 확인하는 데 도움이 되지만, Docker 이미지 배포 버전과 같지는 않습니다.

**권장 사항**: 중복 업데이트를 피하려면 배포 시 가능한 한 명확한 버전 tag(예: `v3.12.0`)를 고정하여 사용하고, 장기적으로 `latest`에 의존하지 마세요.

---

## 🖥️ 데스크톱 앱 관련

### Q15: macOS에서 "앱이 손상됨"이 표시되거나 데스크톱 앱을 열 수 없나요?

**원인**: 현재 macOS DMG는 아직 Apple Developer 인증서로 서명 및 공증되지 않았습니다. 브라우저로 다운로드하면 macOS Gatekeeper가 앱에 quarantine(다운로드 격리) 속성을 추가하고 실행을 막을 수 있습니다.

**해결 방법**:

1. 프로젝트의 [GitHub Releases](https://github.com/ZhuLinsen/daily_stock_analysis/releases)에서만 첨부 파일을 다운로드하고, 설치 패키지 아키텍처가 Mac과 일치하는지 확인합니다. 서드파티가 재배포했거나 출처가 불분명한 앱에 대해서는 Gatekeeper를 우회하지 마세요.
2. `Daily Stock Analysis`를 "응용 프로그램"으로 드래그하고, 먼저 "시스템 설정 → 개인정보 보호 및 보안"에서 "그래도 열기"를 시도합니다.
3. 여전히 실행되지 않고 파일이 프로젝트 공식 Release에서 온 것이 확인되었다면, 터미널에서 해당 앱에 대해서만 quarantine 속성을 제거하고 실행할 수 있습니다:

   ```bash
   xattr -dr com.apple.quarantine "/Applications/Daily Stock Analysis.app"
   open "/Applications/Daily Stock Analysis.app"
   ```

앱이 `/Applications`에 없다면 실제 `.app` 경로로 바꾸세요. `/Applications` 디렉터리 전체에 `xattr`를 실행하지 마세요. 이 명령은 신뢰할 수 있는 unsigned 앱을 임시로 허용할 뿐이며, 서명이나 공증과 같지 않습니다. 전체 점검 설명은 [데스크톱 앱 패키징 및 배포](desktop-package.md#macos에서-앱이-손상되어-열-수-없습니다가-표시되는-경우)를 참고하세요.

> 📌 관련 Issue: [#2113](https://github.com/ZhuLinsen/daily_stock_analysis/issues/2113)

---

## 🔧 기타 문제

### Q16: 개별 종목은 분석하지 않고 시장 지수 장 마감 리뷰만 실행하려면?

**방법**:
```bash
# 로컬 실행
python main.py --market-only

# GitHub Actions
# 수동 트리거 시 mode: market-only 선택
```

---

### Q17: 분석 결과의 매수/관망/매도 수량 통계가 맞지 않나요?

**원인**: 초기 버전은 정규식 매칭으로 통계를 냈기 때문에 실제 제안과 일치하지 않을 수 있었습니다.

**해결 방법**: 최신 버전에서 수정되었으며, AI 모델이 이제 정확한 통계를 위해 `decision_type` 필드를 직접 출력합니다.

---

### Q18: 주말에 GitHub Actions를 수동으로 트리거해도 왜 "비거래일 건너뜀"이 표시되나요?

**현상**: `TRADING_DAY_CHECK_ENABLED`를 이미 설정했거나 수동 실행을 원하는데도, 로그에 여전히 "今日所有相关市场均为非交易日，跳过执行"(오늘 관련된 모든 시장이 비거래일이므로 실행을 건너뜀)이 표시됩니다.

**해결 방법**:
1. `Actions → 每日股票分析 → Run workflow`(Actions → 일일 주식 분석 → Run workflow)를 엽니다
2. 수동 트리거 시 `force_run`을 `true`로 설정합니다(일회성 강제 실행)
3. 거래일 검사를 장기적으로 끄려면 `Settings → Secrets and variables → Actions`에서 다음을 설정합니다:
   ```bash
   TRADING_DAY_CHECK_ENABLED=false
   ```

**규칙 설명**:
- `TRADING_DAY_CHECK_ENABLED=true`이고 `force_run=false`: 비거래일은 건너뜀(기본값)
- `force_run=true`: 이번에는 비거래일이어도 실행
- `TRADING_DAY_CHECK_ENABLED=false`: 예약 실행과 수동 실행 모두 거래일 검사를 하지 않음

---

### Q19: Fork한 저장소에서 GitHub Actions가 왜 제때 자동 실행되지 않나요? 업데이트 동기화와 자체 점검은 어떻게 하나요?

**흔한 원인**:
1. GitHub는 Fork 저장소에서 기본적으로 예약 Workflows를 비활성화하므로, Fork의 `Actions` 탭에 들어가 직접 활성화를 클릭해야 합니다.
2. GitHub 플랫폼 규정상 저장소에 연속 **60일 동안 저장소 활동이 없으면** `schedule` 예약 작업이 자동으로 일시 중지됩니다.
3. 업스트림 저장소의 최신 수정을 동기화하지 않았거나, 로컬에서 `.github/workflows/*.yml`을 수정하여 `Sync fork` 충돌이 발생했습니다.

**해결 방법**:
1. Fork한 저장소 홈에서 `Sync fork` → `Update branch`를 클릭하여 최신 코드를 동기화합니다(workflow 파일을 직접 수정하지 말고, 모든 설정은 `Settings → Secrets and variables → Actions`로 전달하는 것을 권장).
2. GitHub가 이미 예약 작업을 자동으로 일시 중지했다면, `Actions → 每日股票分析`에 들어가 `Enable workflow`를 클릭하여 다시 활성화합니다.
3. 로컬 실행에서는 `python main.py --doctor`로 마스킹된 설정/모델/알림/저장소 진단 정보를 한 번에 출력하여 이상을 빠르게 찾을 수 있습니다.

---

## 💬 아직 문제가 있나요?

위 내용으로 문제가 해결되지 않았다면 다음을 이용해 주세요:
1. [전체 설정 가이드](full-guide.md) 확인
2. [GitHub Issue](https://github.com/ZhuLinsen/daily_stock_analysis/issues) 검색 또는 제출
3. [변경 로그](CHANGELOG.md)에서 최신 수정 사항 확인

---

*최종 업데이트: 2026-08-03*
