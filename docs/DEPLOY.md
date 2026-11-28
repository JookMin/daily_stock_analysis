# 🚀 배포 가이드

이 문서는 A주 관심 종목 지능형 분석 시스템을 서버에 배포하는 방법을 소개합니다.

## 📋 배포 방안 비교

| 방안 | 장점 | 단점 | 권장 시나리오 |
|------|------|------|----------|
| **Docker Compose** ⭐ | 원클릭 배포, 환경 격리, 이전 용이, 업그레이드 용이 | Docker 설치 필요 | **권장**: 대부분의 시나리오 |
| **직접 배포** | 간단하고 직접적, 추가 의존성 없음 | 환경 의존성, 이전이 번거로움 | 임시 테스트 |
| **Systemd 서비스** | 시스템 수준 관리, 부팅 시 자동 시작 | 설정이 번거로움 | 장기 안정 운영 |
| **Supervisor** | 프로세스 관리, 자동 재시작 | 추가 설치 필요 | 다중 프로세스 관리 |

**결론: Docker Compose 사용을 권장합니다. 이전이 가장 빠르고 편리합니다!**

---

## 🐳 방안 1: Docker Compose 배포(권장)

### 1. Docker 설치

```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# CentOS
sudo yum install -y docker docker-compose
sudo systemctl start docker
sudo systemctl enable docker
```

### 2. 설정 파일 준비

```bash
# 코드 clone(또는 코드를 서버에 업로드)
git clone <your-repo-url> /opt/stock-analyzer
cd /opt/stock-analyzer

# 설정 파일 복사 및 편집
cp .env.example .env
vim .env  # 실제 API Key 등 설정 입력
```

### 3. 원클릭 시작

```bash
# 빌드 및 시작(예약 분석과 Web 인터페이스 서비스 모두 포함)
docker-compose -f ./docker/docker-compose.yml up -d

# 로그 확인
docker-compose -f ./docker/docker-compose.yml logs -f

# 실행 상태 확인
docker-compose -f ./docker/docker-compose.yml ps
```

시작에 성공하면 브라우저에 `http://서버공인IP:8000`을 입력하여 Web 관리 화면을 열 수 있습니다. 열리지 않으면 먼저 클라우드 서버 콘솔의 「보안 그룹」에서 8000 포트를 허용했는지 확인하세요.

> 접속 방법을 모르겠다면? → [클라우드 서버 Web 화면 접속 가이드](deploy-webui-cloud.md)

### 3.1 리소스 권장 사항

기본 `docker/docker-compose.yml`은 각 서비스에 `limits.memory: 1G`, `reservations.memory: 512M`을 설정하며, 이는 전체 분석 시나리오의 권장 출발점입니다.

- 최소 시도 가능: `512M`. 경량 Web/API, 단일 종목, 낮은 동시성 시나리오에만 적합하며, `MAX_WORKERS=1` 설정을 권장합니다.
- 권장: `1G`. `server` 또는 `analyzer`를 단독으로 실행하는 일반 분석에 적합합니다.
- 고부하: `2G+`. `server + analyzer` 동시 실행, 다종목, 기본 `MAX_WORKERS=3`, 시장 지수 장 마감 리뷰, 뉴스 확장, 이미지 리포트 또는 종목 스크리닝에 적합합니다.

`512M`만 사용할 수 있다면 `server`와 `analyzer`를 동시에 시작하지 말고, 필수가 아닌 시장 지수 장 마감 리뷰, 뉴스 확장 및 이미지 리포트 기능을 끄세요.

### 3.2 중복 예약 푸시 방지

자동 스케줄링 진입점은 하나만 유지하는 것을 권장합니다: 독립 `analyzer`, 또는 `SCHEDULE_ENABLED=true`를 켠 `server`. NAS에 남아 있는 `--schedule` 컨테이너와 중복 배포를 점검하세요. 두 인스턴스가 독립된 데이터베이스를 사용하면 중복 제거가 불가능합니다.

CLI와 Web/API의 일일 예약 작업은 `DATABASE_PATH`가 가리키는 같은 SQLite 파일에서 이번 계획 시간을 원자적으로 점유(claim)합니다. 같은 만기 시각, 관심 종목/보유 포지션 출처, 분석/푸시 옵션 및 리포트 기준은 두 번째 프로세스가 첫 번째가 끝난 뒤에 트리거되더라도 한 번만 자동 디스패치됩니다. 다른 시간대, 다른 관심 종목 또는 다른 분석/푸시 옵션은 여전히 독립적으로 실행됩니다. 만기 시간은 스케줄러가 있는 프로세스의 시간대에 따라 UTC로 환산되므로, 같은 배포에서는 `TZ`를 일치시켜야 합니다. 공식 Compose의 두 서비스는 기본적으로 `data/`를 공유하므로 점유 기록도 공유합니다.

이는 "자동 디스패치 최대 1회"이며, 실패 시 자동 재시도나 알림 전달을 보장하지 않습니다. 점유 후 프로세스 종료, 시간 초과, 분석 실패(일부 알림이 이미 발송되었을 수 있음)가 발생해도 다른 타이머가 전체 작업을 반복하지 않습니다. 결과를 확인한 뒤 Web의 "즉시 실행"으로 수동 보충 실행할 수 있습니다. 점유는 실제 실행 경계에서 일어나며 관심 종목 스냅샷을 고정하여, 설정 저장과 비동기 시작 사이의 경쟁 상태를 방지합니다. 바빠서 시작되지 않은 Web 작업은 점유하지 않습니다. 시작 시 즉시 실행, 수동 CLI/API 분석 및 "즉시 실행"은 이 중복 제거에 참여하지 않으며, 이에 의해 차단되지도 않습니다. 기록은 약 7일간 자동 보존되며, 데이터베이스에 쓸 수 없거나 잠금 시간이 초과되면 오류를 기록하고 이번 라운드를 건너뛰며, Web 스케줄링 상태에 점유 오류가 표시됩니다.

이 메커니즘은 공유 SQLite 파일의 신뢰할 수 있는 파일 잠금에 의존하며, 같은 호스트의 프로세스와 같은 로컬 bind mount를 사용하는 컨테이너만 커버합니다. 독립 데이터베이스, NFS 또는 호스트 간 배포에 대한 분산 중복 제거는 보장하지 않습니다. 새로운 설정을 추가하거나 기존 분석 데이터를 수정할 필요는 없습니다.

### 4. 자주 쓰는 관리 명령

```bash
# 서비스 중지
docker-compose -f ./docker/docker-compose.yml down

# 서비스 재시작
docker-compose -f ./docker/docker-compose.yml restart

# 코드 업데이트 후 재배포
git pull
docker-compose -f ./docker/docker-compose.yml build --no-cache
docker-compose -f ./docker/docker-compose.yml up -d

# 컨테이너에 들어가 디버깅
docker-compose -f ./docker/docker-compose.yml exec -u dsa stock-analyzer bash

# 분석을 수동으로 한 번 실행
docker-compose -f ./docker/docker-compose.yml exec -u dsa stock-analyzer python main.py --no-notify
```

### 5. 데이터 영속화

데이터는 호스트 디렉터리에 자동으로 저장됩니다:
- `./data/` - 데이터베이스 파일
- `./logs/` - 로그 파일
- `./reports/` - 분석 리포트

### 6. 권한 설명

Docker 이미지의 시작 진입점은 `./data`, `./logs`, `./reports`에 해당하는 마운트 디렉터리를 자동으로 생성하고 권한을 수정한 뒤, 비 root 사용자(`dsa`, UID 1000)로 권한을 낮춰 애플리케이션을 실행합니다. 일반 배포에서는 수동으로 `chown` / `chmod`할 필요가 없습니다.

`--user` / Compose `user:`를 명시적으로 지정했거나, 읽기 전용 마운트, rootless Docker, NFS 등 컨테이너가 소유자를 수정할 수 없는 환경을 사용한다면, 실제 실행 사용자가 이 디렉터리들에 쓰기 권한을 가지고 있는지 확인하세요.

---

## 🖥️ 방안 2: 직접 배포

### 1. Python 환경 설치

```bash
# Python 3.10+ 설치
sudo apt update
sudo apt install -y python3.10 python3.10-venv python3-pip

# 가상 환경 생성
python3.10 -m venv /opt/stock-analyzer/venv
source /opt/stock-analyzer/venv/bin/activate
```

### 2. 의존성 설치

```bash
cd /opt/stock-analyzer
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 3. 환경 변수 설정

```bash
cp .env.example .env
vim .env  # 설정 입력
```

### 4. 실행

```bash
# 단일 실행
python main.py

# 예약 작업 모드(포그라운드 실행)
python main.py --schedule

# 백그라운드 실행(nohup 사용)
nohup python main.py --schedule > /dev/null 2>&1 &

# Web 관리 화면 시작(클라우드 서버는 먼저 .env에서 WEBUI_HOST=0.0.0.0 설정 필요)
python main.py --webui-only

# Web 화면 시작(시작 시 분석을 한 번 실행. 매일 예약 실행이 필요하면 --schedule을 추가하거나 SCHEDULE_ENABLED=true 설정)
python main.py --webui
```

> 접속 방법을 모르겠다면? → [클라우드 서버 Web 화면 접속 가이드](deploy-webui-cloud.md)

---

## 🔧 방안 3: Systemd 서비스

systemd 서비스 파일을 만들어 부팅 시 자동 시작과 자동 재시작을 구현합니다:

### 1. 서비스 파일 생성

```bash
sudo vim /etc/systemd/system/stock-analyzer.service
```

내용:
```ini
[Unit]
Description=A주 관심 종목 지능형 분석 시스템
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/stock-analyzer
Environment="PATH=/opt/stock-analyzer/venv/bin"
ExecStart=/opt/stock-analyzer/venv/bin/python main.py --schedule
Restart=always
RestartSec=30

[Install]
WantedBy=multi-user.target
```

### 2. 서비스 시작

```bash
# 설정 다시 로드
sudo systemctl daemon-reload

# 서비스 시작
sudo systemctl start stock-analyzer

# 부팅 시 자동 시작
sudo systemctl enable stock-analyzer

# 상태 확인
sudo systemctl status stock-analyzer

# 로그 확인
journalctl -u stock-analyzer -f
```

---

## ⚙️ 설정 설명

### 필수 설정 항목

| 설정 항목 | 설명 | 획득 방법 |
|--------|------|----------|
| `MODELFLARE_KEY` / `GEMINI_API_KEY` / `ANTHROPIC_API_KEY` / `OPENAI_API_KEY` / `AIHUBMIX_KEY` / `ANSPIRE_API_KEYS` | AI 모델을 최소 하나 설정. 필요에 따라 서비스 제공자 선택 | 해당 서비스 제공자 콘솔 |
| `STOCK_LIST` | 관심 종목 목록 | 쉼표로 구분된 종목 코드. 등록된 지수의 명시적 형태(예: `sh000016`, `930606.CSI`, `sz399365`)는 일회성 `--stocks` 또는 GitHub Actions 진입점에서 지원됩니다(로컬 `.env`/Docker의 파라미터 없는 기본 실행은 종목 의미를 유지하므로, 지수는 `--stocks`로 설정해야 함). 규칙은 [지수 관심 종목 설정](full-guide.md#지수-관심-종목-설정)을 참고하세요 |
| 알림 채널 | 최소 하나 설정. 예: WeCom, Feishu, Telegram 또는 이메일 | 해당 알림 플랫폼 |

### 선택 설정 항목

| 설정 항목 | 기본값 | 설명 |
|--------|--------|------|
| `SCHEDULE_ENABLED` | `false` | 예약 작업 활성화 여부 |
| `SCHEDULE_TIME` | `18:00` | 매일 실행 시간 |
| `MARKET_REVIEW_ENABLED` | `true` | 시장 지수 장 마감 리뷰 활성화 여부 |
| `SERPAPI_API_KEYS` | - | SerpAPI 실시간 금융 뉴스 검색(권장) |
| `AIHUBMIX_KEY` | - | AIHubMix API Key(선택) |
| `ANSPIRE_API_KEYS` | - | [Anspire](https://open.anspire.cn/dsa?share_code=QFBC0FYC) API Key(선택, 모델과 검색에 공용. 사용 가능 여부는 계정 권한 기준) |
| `TAVILY_API_KEYS` | - | Tavily 뉴스 검색(선택) |
| `MINIMAX_API_KEYS` | - | MiniMax 검색(선택) |

---

## 🌐 프록시 설정

서버가 중국 본토에 있으면 Gemini API에 접근하려면 프록시가 필요합니다:

### Docker 방식

`docker-compose.yml` 편집:
```yaml
environment:
  - http_proxy=http://your-proxy:port
  - https_proxy=http://your-proxy:port
```

### 직접 배포 방식

`main.py` 상단 편집:
```python
os.environ["http_proxy"] = "http://your-proxy:port"
os.environ["https_proxy"] = "http://your-proxy:port"
```

---

## 📊 모니터링과 유지 관리

### 로그 확인

```bash
# Docker 방식
docker-compose -f ./docker/docker-compose.yml logs -f --tail=100

# 직접 배포
tail -f /opt/stock-analyzer/logs/stock_analysis_*.log
```

### 헬스 체크

```bash
# 프로세스 확인
ps aux | grep main.py

# 최근 리포트 확인
ls -la /opt/stock-analyzer/reports/
```

### 정기 유지 관리

```bash
# 오래된 로그 정리(7일 보존)
find /opt/stock-analyzer/logs -mtime +7 -delete

# 오래된 리포트 정리(30일 보존)
find /opt/stock-analyzer/reports -mtime +30 -delete
```

---

## ❓ 자주 묻는 질문

### 1. Docker 빌드 실패

```bash
# 캐시를 정리하고 다시 빌드
docker-compose -f ./docker/docker-compose.yml build --no-cache
```

### 2. API 접근 시간 초과

프록시 설정을 확인하고, 서버가 Gemini API에 접근할 수 있는지 확인하세요.

### 3. 데이터베이스 잠김

```bash
# 서비스를 중지한 뒤 lock 파일 삭제
rm /opt/stock-analyzer/data/*.lock
```

### 4. 메모리 부족

기본 Compose는 이미 `1G`를 권장합니다. 여전히 OOM이 발생하거나 플랫폼이 컨테이너를 종료한다면 `docker-compose.yml`의 메모리 제한을 높이세요. `server + analyzer`, 다종목, 시장 지수 장 마감 리뷰, 이미지 리포트 또는 종목 스크리닝을 동시에 실행할 때는 `2G+`를 권장합니다:
```yaml
deploy:
  resources:
    limits:
      memory: 1G
    reservations:
      memory: 512M
```

저사양 환경에서 `512M`만 사용할 수 있다면 `MAX_WORKERS=1`을 설정하고, `server` 또는 `analyzer` 중 하나의 서비스만 시작하며, 필수가 아닌 시장 지수 장 마감 리뷰, 뉴스 확장 및 이미지 리포트 작업을 줄이는 것을 권장합니다.

### 5. WebUI를 열면 UI 요소가 비정상적으로 커지거나 레이아웃이 깨짐

**증상**: 8000 포트에는 접속되지만, 페이지의 글자, 버튼, 카드가 비정상적으로 확대되고 정상적인 레이아웃이 없습니다.

**근본 원인**: `static/index.html`은 존재하지만 CSS/JS 리소스 파일이 누락되어(`static/assets/`가 비어 있거나 존재하지 않음), 브라우저가 스타일과 스크립트를 로드하지 못하고 맨 HTML로 렌더링됩니다.

**해결 방법**:

- **Docker 배포**: 다음 명령을 실행하여 이미지를 다시 빌드합니다(프런트엔드가 이미지에 올바르게 패키징되었는지 확인):
  ```bash
  docker-compose -f ./docker/docker-compose.yml down
  docker-compose -f ./docker/docker-compose.yml build --no-cache
  docker-compose -f ./docker/docker-compose.yml up -d
  ```
  빌드가 완료되면 브라우저 캐시를 새로 고친(`Ctrl+Shift+R`) 뒤 접속합니다.

- **직접 배포(pip + python)**: 먼저 프런트엔드를 빌드한 뒤 서비스를 시작합니다:
  ```bash
  # Node.js 18+ 설치(20+ 권장, 아직 설치하지 않은 경우)
  # 프런트엔드 빌드
  cd apps/dsa-web
  npm ci
  npm run build
  cd ../..
  # 서비스 시작
  python main.py --webui-only
  ```

**검증**: 브라우저 개발자 도구(F12 → Network)로 `/assets/index-*.js`와 `/assets/index-*.css`의 404 오류가 있는지 확인합니다. 있다면 리소스가 누락된 것이므로 위 단계에 따라 다시 빌드하면 됩니다.

### 6. Apple Silicon / ARM64 Linux 가상 머신에서 `Exited (132)` 또는 `Illegal instruction` 발생

**증상**: Apple Silicon(예: M4) 호스트의 새 커널 Linux 가상 머신(`aarch64`, 예: Ubuntu 26.04 VM)에서 컨테이너가 실행 즉시 `Exited (132)`로 종료되거나, 로컬 `docker build`가 Python 스모크 단계에서 `Illegal instruction (core dumped)`를 보고합니다.

**근본 원인**: 일부 새 커널 ARM64 가상 머신은 게스트에 `HWCAP2_SME`를 노출하며, 이로 인해 NumPy에 내장된 OpenBLAS가 현재 비 streaming 모드에서 지원되지 않는 SME 명령어 세트로 디스패치됩니다.

**해결 방법**:

- **Docker 배포**: 새 버전의 `Dockerfile`과 시작 진입점은 `aarch64`/`arm64`에서 기본적으로 `OPENBLAS_CORETYPE=ARMV8`을 주입합니다(`x86_64`에는 영향 없음). 이전 이미지를 사용하거나 `docker-compose exec`로 명령을 직접 실행한다면 `.env`에 `OPENBLAS_CORETYPE=ARMV8`을 명시적으로 추가할 수 있습니다(일회성 `docker run`에는 `-e OPENBLAS_CORETYPE=ARMV8` 추가).
- **직접 배포(pip + python)**: 비교적 새로운 Linux 배포판(예: 기본으로 Python 3.14를 포함한 Ubuntu 26.04)에서는 **Python 3.11 또는 3.12**로 가상 환경을 만들어 `requirements.txt`에 고정된 버전의 `aarch64` 사전 컴파일 wheel을 바로 사용하고 소스 컴파일 실패를 피하는 것을 권장합니다. 실행 시 여전히 `Illegal instruction`이 발생하면 시작 전에 `export OPENBLAS_CORETYPE=ARMV8`을 설정하세요.

---

## 🔄 빠른 이전

한 서버에서 다른 서버로 이전하기:

```bash
# 원본 서버: 압축
cd /opt/stock-analyzer
tar -czvf stock-analyzer-backup.tar.gz .env data/ logs/ reports/

# 대상 서버: 배포
mkdir -p /opt/stock-analyzer
cd /opt/stock-analyzer
git clone <your-repo-url> .
tar -xzvf stock-analyzer-backup.tar.gz
docker-compose -f ./docker/docker-compose.yml up -d
```

---

## ☁️ 방안 4: GitHub Actions 배포(서버 불필요)

**가장 간단한 방안!** 서버 없이 GitHub의 무료 컴퓨팅 리소스를 활용합니다.

### 장점
- ✅ **완전 무료**(월 2000분)
- ✅ **서버 불필요**
- ✅ **자동 예약 실행**
- ✅ **유지 관리 비용 제로**

### 제한
- ⚠️ 무상태(매 실행이 새 환경)
- ⚠️ 예약 실행에 몇 분의 지연이 있을 수 있음
- ⚠️ HTTP API를 제공할 수 없음

### 배포 단계

#### 1. GitHub 저장소 만들기

```bash
# git 초기화(아직 하지 않았다면)
cd /path/to/daily_stock_analysis
git init
git add .
git commit -m "Initial commit"

# GitHub 저장소를 만들고 push
# GitHub 웹 페이지에서 새 저장소를 만든 뒤:
git remote add origin https://github.com/사용자명/daily_stock_analysis.git
git branch -M main
git push -u origin main
```

#### 2. Secrets 설정(중요!)

저장소 페이지 열기 → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**

다음 Secrets를 추가합니다:

| Secret 이름 | 설명 | 필수 |
|------------|------|------|
| `ANTHROPIC_API_KEY` | Anthropic API Key | 선택 |
| `GEMINI_API_KEY` | Gemini AI API Key | 선택 |
| `OPENAI_API_KEY` | OpenAI 호환 API Key | 선택 |
| `AIHUBMIX_KEY` | AIHubMix API Key | 선택 |
| `WECHAT_WEBHOOK_URL` | WeCom 봇 Webhook | 선택* |
| `FEISHU_WEBHOOK_URL` | Feishu 봇 Webhook | 선택* |
| `TELEGRAM_BOT_TOKEN` | Telegram Bot Token | 선택* |
| `TELEGRAM_CHAT_ID` | Telegram Chat ID | 선택* |
| `TELEGRAM_MESSAGE_THREAD_ID` | Telegram Topic ID | 선택* |
| `EMAIL_SENDER` | 발신자 이메일 | 선택* |
| `EMAIL_PASSWORD` | 이메일 인증 코드 | 선택* |
| `SERVERCHAN3_SENDKEY` | ServerChan(Server酱)³ Sendkey | 선택* |
| `CUSTOM_WEBHOOK_URLS` | 사용자 정의 Webhook(여러 개는 쉼표로 구분) | 선택* |
| `STOCK_LIST` | 관심 종목 목록, 예: `600519,300750` | ✅ |
| `SERPAPI_API_KEYS` | SerpAPI Key | 권장 |
| `ANSPIRE_API_KEYS` | [Anspire](https://open.anspire.cn/dsa?share_code=QFBC0FYC) API Key(선택, 모델과 검색에 공용. 사용 가능 여부는 계정 권한 기준) | 선택 |
| `TAVILY_API_KEYS` | Tavily 검색 API Key | 선택 |
| `BOCHA_API_KEYS` | Bocha(博查) 검색 API Key | 선택 |
| `BRAVE_API_KEYS` | Brave Search API Key | 선택 |
| `MINIMAX_API_KEYS` | MiniMax Coding Plan Web Search | 선택 |
| `SEARXNG_BASE_URLS` | SearXNG 자체 구축 인스턴스(할당량 없는 폴백, settings.yml에서 format: json 활성화 필요). 비워 두면 공개 인스턴스 탐색을 명시적으로 활성화한 경우에만 `searx.space` 사용 | 선택 |
| `SEARXNG_PUBLIC_INSTANCES_ENABLED` | `SEARXNG_BASE_URLS`가 비어 있을 때 `searx.space`에서 공개 인스턴스를 자동으로 가져올지 여부(기본값 `false`) | 선택 |
| `TUSHARE_TOKEN` | Tushare Token | 선택 |
| `GEMINI_MODEL` | 모델 이름(기본값 gemini-3.6-flash) | 선택 |

> *주: 알림 채널은 최소 하나를 설정해야 하며, 여러 채널 동시 푸시를 지원합니다

#### 3. Workflow 파일 확인

`.github/workflows/00-daily-analysis.yml` 파일이 존재하고 커밋되었는지 확인합니다:

```bash
git add .github/workflows/00-daily-analysis.yml
git commit -m "Add GitHub Actions workflow"
git push
```

#### 4. 수동 테스트 실행

1. 저장소 페이지 열기 → **Actions** 탭
2. **"每日股票分析"**(일일 주식 분석) workflow 선택
3. **"Run workflow"** 버튼 클릭
4. 실행 모드 선택:
   - `full` - 전체 분석(종목 + 시장 지수)
   - `market-only` - 시장 지수 장 마감 리뷰만
   - `stocks-only` - 종목 분석만
5. 녹색 **"Run workflow"** 버튼 클릭

#### 5. 실행 로그 확인

- Actions 페이지에서 실행 이력을 볼 수 있습니다
- 구체적인 실행 기록을 클릭하여 상세 로그를 확인합니다
- 분석 리포트는 Artifact로 30일간 저장됩니다

### 예약 실행 설명

기본 설정: **월요일~금요일, 베이징 시간 18:00**에 자동 실행

시간 변경: `.github/workflows/00-daily-analysis.yml`의 cron 표현식을 편집합니다:

```yaml
schedule:
  - cron: '0 10 * * 1-5'  # UTC 시간, +8 = 베이징 시간
```

자주 쓰는 cron 예시:
| 표현식 | 설명 |
|--------|------|
| `'0 10 * * 1-5'` | 월요일~금요일 18:00(베이징 시간) |
| `'30 7 * * 1-5'` | 월요일~금요일 15:30(베이징 시간) |
| `'0 10 * * *'` | 매일 18:00(베이징 시간) |
| `'0 2 * * 1-5'` | 월요일~금요일 10:00(베이징 시간) |

### 관심 종목 수정

방법 1: 저장소 Secret `STOCK_LIST` 수정

방법 2: 코드를 직접 수정한 뒤 push:
```bash
# .env.example을 수정하거나 코드에서 기본값 설정
git commit -am "Update stock list"
git push
```

### 자주 묻는 질문

**Q: 예약 작업이 왜 실행되지 않았나요?**
A: GitHub Actions 예약 작업은 5-15분 지연될 수 있으며, 저장소에 활동이 있을 때만 트리거됩니다. 오랫동안 commit이 없으면 workflow가 비활성화될 수 있습니다.

**Q: 이전 리포트는 어떻게 확인하나요?**
A: Actions → 실행 기록 선택 → Artifacts → `analysis-reports-xxx` 다운로드

**Q: 무료 할당량으로 충분한가요?**
A: 1회 실행은 약 2-5분이며, 한 달 22 영업일 = 44-110분으로 2000분 제한보다 훨씬 적습니다.

---

## 🌐 클라우드 서버에 배포했는데 브라우저로 접속하는 방법을 모르겠다면?

자세한 내용 → [클라우드 서버 Web 화면 접속 가이드](deploy-webui-cloud.md)

포함 내용: 직접 배포와 Docker 두 가지 방식의 시작 및 접속, 보안 그룹/방화벽 설정, 흔한 문제 점검, Nginx 리버스 프록시(선택).

---

**배포가 순조롭기를 바랍니다! 🎉**
