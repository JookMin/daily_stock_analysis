# 클라우드 서버 Web 인터페이스 접속 가이드

프로젝트를 이미 클라우드 서버에 배포했지만 브라우저에 어떤 주소를 입력해야 Web 관리 화면이 열리는지 모르겠다면, 이 튜토리얼이 바로 그런 분을 위한 것입니다.

> 사실 두 단계뿐입니다. 서비스가 외부 네트워크에서 수신하도록 하고, 브라우저에 주소를 입력하면 됩니다.

---

## 목차

- [방식 1: 직접 배포(pip + python)](#방식-1-직접-배포pip--python)
- [방식 2: Docker Compose](#방식-2-docker-compose)
- [브라우저에서 화면을 여는 방법](#브라우저에서-화면을-여는-방법)
- [Docker 재빌드가 적용되었는지 확인하는 방법](#docker-재빌드가-적용되었는지-확인하는-방법)
- [접속이 안 되나요? 먼저 다음 항목을 확인하세요](#접속이-안-되나요-먼저-다음-항목을-확인하세요)
- [선택: Nginx 리버스 프록시(도메인 연결 / 80 포트)](#선택-nginx-리버스-프록시도메인-연결--80-포트)
- [보안 권장 사항](#보안-권장-사항)

---

## 방식 1: 직접 배포(pip + python)

### 1단계: .env의 수신 주소 수정

편집기로 `.env`(프로젝트 루트 디렉터리, 즉 `main.py`가 있는 디렉터리)를 열고 다음 줄을 찾습니다.

```env
WEBUI_HOST=127.0.0.1
```

`127.0.0.1`을 `0.0.0.0`으로 바꿉니다.

```env
WEBUI_HOST=0.0.0.0
```

> `127.0.0.1`은 로컬 머신에서만 접근할 수 있다는 뜻이고, `0.0.0.0`은 모든 출처에서의 접근을 허용한다는 뜻입니다. 클라우드 서버에서는 `.env`의 `WEBUI_HOST`를 `0.0.0.0`으로 바꾸거나, 시작 명령에 `--host 0.0.0.0`을 명시적으로 전달해야 외부 네트워크에서 화면을 열 수 있습니다.

### 2단계: 서비스 시작

프로젝트 루트 디렉터리에서 실행합니다.

```bash
# Web 화면만 시작(분석을 자동 실행하지 않음)
python main.py --webui-only

# 또는: Web 화면 시작(시작 시 분석을 한 번 실행. 매일 정기 분석이 필요하면 --schedule을 추가하거나 SCHEDULE_ENABLED=true로 설정)
python main.py --webui
```

시작에 성공하면 터미널에 다음과 비슷한 내용이 출력됩니다.

```
FastAPI 服务已启动: http://0.0.0.0:8000
```

터미널을 종료한 후에도 서비스를 계속 실행하려면 `nohup`을 사용할 수 있습니다.

```bash
nohup python main.py --webui-only > /dev/null 2>&1 &
```

> 로그 파일은 프로그램이 자동으로 `logs/` 디렉터리에 기록하며, `tail -f logs/stock_analysis_*.log`로 확인할 수 있습니다.

### 포트 변경(선택)

기본 포트는 8000입니다. 다른 포트를 사용하려면 `.env`에 다음과 같이 설정합니다.

```env
WEBUI_PORT=8888
```

그런 다음 서비스를 재시작합니다.

---

## 방식 2: Docker Compose

### 1단계: .env 설정이 있는지 확인

프로젝트의 `docker/docker-compose.yml`은 컨테이너 내부에서 이미 `WEBUI_HOST=0.0.0.0`을 자동으로 설정하므로, `.env`에서 수신 주소를 다시 바꿀 필요가 없으며 Docker가 자동으로 처리합니다.

Docker Compose의 `env_file: ../.env`는 `.env`를 **시작 환경 변수**로만 컨테이너에 주입하며, 컨테이너 안에 `/app/.env`를 만들지 않고, WebUI가 설정을 저장할 때 호스트의 `.env`에 다시 쓰지도 않습니다. 새 버전 WebUI는 활성 `.env` 파일에 일부 키가 없을 때 시작 시 주입된 같은 이름의 환경 변수를 대체 값으로 표시하므로, 페이지에서 Docker 시작 시 주입된 설정을 볼 수 있습니다. 하지만 "`.env` 내보내기"는 여전히 현재 활성 설정 파일의 내용만 내보냅니다.

WebUI에서 저장한 설정이 컨테이너 삭제, 재빌드 또는 업그레이드 후에도 유지되게 하려면, 활성 설정 파일을 마운트된 데이터 볼륨에 두세요. 예를 들어 Compose의 `environment`에 다음을 추가합니다.

```yaml
- ENV_FILE=/app/data/runtime.env
```

동시에 `../data:/app/data` 마운트를 유지하세요. 주의: 시작 시의 `../.env`, `docker run -e` 또는 Compose `environment:`에 같은 이름의 이전 값이 남아 있으면, 컨테이너 재시작 후 이러한 시작 환경 변수가 런타임 파일에 저장된 값을 여전히 덮어쓸 수 있습니다. WebUI 저장 값이 우선하도록 하려면 시작 환경의 같은 이름 설정을 함께 업데이트하거나 제거하세요.

### 2단계: 서비스 시작

프로젝트 루트 디렉터리에서 실행합니다.

```bash
# 정기 분석 + Web 화면을 함께 시작(권장)
docker-compose -f ./docker/docker-compose.yml up -d

# 또는 Web 화면 서비스만 시작
docker-compose -f ./docker/docker-compose.yml up -d server
```

시작 후 상태를 확인합니다.

```bash
docker-compose -f ./docker/docker-compose.yml ps
```

`server` 서비스 상태가 `running`이면 Web 화면이 이미 실행 중이라는 뜻입니다.

### 포트 변경(선택)

기본 포트는 8000입니다. 다른 포트를 사용하려면 `.env`에 다음과 같이 설정합니다.

```env
API_PORT=8888
```

그런 다음 컨테이너를 다시 시작합니다.

```bash
docker-compose -f ./docker/docker-compose.yml down
docker-compose -f ./docker/docker-compose.yml up -d
```

---

## 브라우저에서 화면을 여는 방법

서비스가 시작되면 브라우저 주소 표시줄에 다음을 입력합니다.

```
http://서버의_공인IP:8000
```

예를 들어 서버 IP가 `1.2.3.4`라면 다음을 입력합니다.

```
http://1.2.3.4:8000
```

도메인이 이미 이 서버로 연결되어 있다면 도메인으로 바로 접속할 수도 있습니다.

```
http://your-domain.com:8000
```

> **공인 IP는 어디서 확인하나요?** 클라우드 서버 콘솔(Alibaba Cloud/Tencent Cloud/AWS 등)에 로그인하면 인스턴스 목록에서 「공인 IP」 또는 「탄력적 IP」를 볼 수 있습니다.

---

## Docker 재빌드가 적용되었는지 확인하는 방법

먼저 두 가지를 구분하세요.

1. **Docker 이미지 릴리스 버전**: 배포 시 사용한 이미지 tag를 확인합니다. 예: `ghcr.io/zhulinsen/daily_stock_analysis:v3.12.0`. 저장소의 Docker 릴리스는 `.github/workflows/docker-publish.yml`이 `v*.*.*` Git tag에 따라 트리거하므로, Docker 버전은 이미지 tag / GitHub Releases를 기준으로 해야 합니다.
2. **현재 페이지가 로드한 프런트엔드 빌드**: WebUI "시스템 설정" 페이지의 버전 정보 카드를 확인하여, 브라우저가 받은 정적 리소스가 업데이트되었는지 확인합니다.

즉, **"시스템 설정"의 버전 정보는 프런트엔드 재빌드 성공 여부를 판단하는 데 더 적합하며, Docker 이미지 릴리스 버전과 같지 않습니다**.

WebUI는 이제 "시스템 설정" 페이지에 읽기 전용 "버전 정보" 카드를 표시하며, 다음을 포함합니다.

- `WebUI 版本`(WebUI 버전)
- `代码版本`(코드 버전)
- `构建时间`(빌드 시각)

정식 Docker / Desktop 릴리스는 release tag를 `WebUI 版本`으로 주입하고, 해당 commit을
`代码版本`으로 표시합니다. Git clone에서 직접 빌드하는 경우 WebUI는 `git describe`와 현재
commit을 사용합니다. 빌드 환경에 릴리스 정보도 Git 메타데이터도 없으면 버전은 명확히
`development`로 표시되며, 더 이상 빌드 시각으로 릴리스 버전을 대신하지 않습니다.

`docker-compose -f ./docker/docker-compose.yml up -d --build`를 다시 실행하거나 프런트엔드 `npm run build`를 따로 다시 실행한 후, 브라우저를 새로고침하고 "시스템 설정"으로 이동하여 "코드 버전"과 "빌드 시각"이 바뀌었는지 확인할 수 있습니다. 두 값으로 브라우저가 현재 로드한 정적 리소스가 어느 코드와 빌드에서 왔는지 함께 확인할 수 있습니다.

"지금 실제로 배포한 정식 버전이 무엇인지" 확인하려면 다음 방법을 우선 사용하세요.

```yaml
# 방법 1: docker-compose / 배포 스크립트의 image tag 확인
image: ghcr.io/zhulinsen/daily_stock_analysis:v3.12.0
```

```bash
# 방법 2: 사용한 pull 명령 다시 확인
docker pull ghcr.io/zhulinsen/daily_stock_analysis:v3.12.0
```

계속 `latest`를 사용해 왔다면 명시적인 버전 tag로 바꾸는 것을 권장합니다. 그렇지 않으면 컨테이너 내 페이지 정보만으로 같은 버전으로 반복 업데이트했는지 판단하기 어렵습니다.

로컬 프런트엔드 패키징 체인을 확인할 때는 다음 명령을 최소 검증 루프로 실행하는 것을 권장합니다.

```bash
cd apps/dsa-web
npm ci
npm run lint
npm run build
```

`build`가 성공하면 `static` 아래에 생성되는 `index.html`/JS/CSS 리소스에 이번 버전,
commit, 빌드 시각이 포함되며 `build-info.json`도 생성됩니다. 시작 시 이 파일의 소스 요약을 비교하므로,
`rsync -a`가 이전 타임스탬프를 유지하더라도 소스와 정적 산출물의 불일치를 감지하여 다시 빌드할 수 있습니다.
새로고침 후 "버전 정보" 카드에서 변화를 확인할 수 있어야 합니다.

---

## 접속이 안 되나요? 먼저 다음 항목을 확인하세요

### 1. 보안 그룹 / 방화벽에서 포트를 열지 않음

가장 흔한 원인입니다. 클라우드 서버는 기본적으로 22(SSH) 포트만 열려 있으므로, 8000(또는 변경한 포트)을 수동으로 열어야 합니다.

**작업 방법**(Alibaba Cloud 기준):
1. Alibaba Cloud 콘솔에 로그인 → 클라우드 서버 ECS → 인스턴스 찾기
2. 「보안 그룹」→「규칙 구성」→「보안 그룹 규칙 추가」 클릭
3. 방향은 「인바운드」를 선택하고, 포트 범위에 `8000/8000`, 허용 대상에 `0.0.0.0/0`을 입력한 뒤 「확인」 클릭

Tencent Cloud, AWS 등 다른 클라우드 업체도 비슷합니다. 「보안 그룹」 또는 「방화벽 규칙」을 찾아 TCP 8000 포트를 허용하는 인바운드 규칙을 하나 추가하면 됩니다.

### 2. 서버 시스템 방화벽이 차단함

시스템에서 `ufw` 또는 `firewalld`를 활성화했다면 포트도 열어야 합니다.

```bash
# Ubuntu / Debian(ufw)
sudo ufw allow 8000

# CentOS / RHEL(firewalld)
sudo firewall-cmd --permanent --add-port=8000/tcp
sudo firewall-cmd --reload
```

### 3. 직접 배포 시 .env의 WEBUI_HOST를 바꾸지 않음

두 번째로 흔한 원인입니다. `.env`의 기본값은 `WEBUI_HOST=127.0.0.1`이므로 서비스가 로컬에서만 수신하며, 외부 네트워크에서는 아예 연결할 수 없습니다.

해결 방법: `.env`를 열어 `WEBUI_HOST=127.0.0.1`을 `WEBUI_HOST=0.0.0.0`으로 바꾼 뒤 서비스를 재시작합니다. 시작 명령에 `--host 0.0.0.0`을 명시적으로 추가해도 됩니다.

> Docker 방식은 이것을 바꿀 필요가 없으므로 건너뛰어도 됩니다.

### 4. 포트 번호가 맞지 않음

접속 주소의 포트가 `.env` / 시작 명령에 설정한 포트와 같은지 확인하세요.

- 직접 배포: 기본값 8000, `WEBUI_PORT=xxxx`로 변경 가능
- Docker: 기본값 8000, `API_PORT=xxxx`로 변경 가능

### 5. 페이지는 열리지만 UI 요소가 비정상적으로 크거나 레이아웃이 깨짐

**증상**: 브라우저에서 8000 포트에 접속할 수 있고 페이지에 내용도 있지만, 글자, 버튼, 카드 크기가 비정상적으로 크고 정상적인 레이아웃과 색상이 없습니다.

**근본 원인**: `static/index.html`은 있지만 CSS/JS 리소스가 없습니다(`static/assets/`가 비어 있거나 존재하지 않음). 브라우저가 HTML 골격은 로드했지만 스타일과 스크립트를 가져오지 못해 순수 HTML 렌더링으로 퇴화한 것입니다.

먼저 브라우저 개발자 도구(F12 → Network 탭)로 `/assets/index-*.js`, `/assets/index-*.css`에 **404** 오류가 있는지 확인하세요. 있다면 다음과 같이 해결합니다.

**Docker 사용자**:

```bash
docker-compose -f ./docker/docker-compose.yml down
docker-compose -f ./docker/docker-compose.yml build --no-cache
docker-compose -f ./docker/docker-compose.yml up -d
```

재빌드가 완료되면 `Ctrl+Shift+R`로 브라우저 캐시를 강제 새로고침한 뒤 페이지에 다시 접속합니다.

**직접 배포 사용자**: 먼저 Node.js 18+(20+ 권장)가 설치되어 있는지 확인한 다음, 프런트엔드를 수동으로 빌드합니다.

```bash
cd apps/dsa-web
npm ci
npm run build
cd ../..
python main.py --webui-only
```

---

## 선택: Nginx 리버스 프록시(도메인 연결 / 80 포트)

도메인이 있거나 주소에 `:8000`을 붙이고 싶지 않다면, Nginx로 리버스 프록시를 구성하여 80/443 포트 트래픽을 백엔드 서비스로 전달할 수 있습니다.

### Nginx 설치

```bash
# Ubuntu / Debian
sudo apt update && sudo apt install -y nginx

# CentOS
sudo yum install -y nginx
```

### 설정 파일 예시

`/etc/nginx/conf.d/stock-analyzer.conf` 파일을 새로 만들고 다음 내용을 입력합니다(`your-domain.com`을 본인의 도메인 또는 IP로 바꾸세요).

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # WebSocket 지원(Agent 대화 페이지에 필요)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### 설정 활성화 및 Nginx 재시작

```bash
sudo nginx -t            # 설정에 문법 오류가 있는지 확인
sudo systemctl reload nginx
```

설정에 성공하면 포트 번호 없이 `http://your-domain.com`으로 바로 접속할 수 있습니다.

> **Nginx 사용 시 주의 사항**:
> - Web 로그인 인증(`ADMIN_AUTH_ENABLED=true`)을 활성화했다면 `.env`에서 `TRUST_X_FORWARDED_FOR=true`도 함께 켜는 것을 권장합니다. 그렇지 않으면 시스템이 실제 IP를 올바르게 식별하지 못할 수 있습니다. 이 옵션은 **단일 계층의 신뢰할 수 있는 리버스 프록시**(Nginx → App) 배포에 적합합니다. 다단계 프록시나 CDN(CDN → Nginx → App)을 사용하는 경우 로그인 속도 제한의 key가 실제 클라이언트 IP가 아닌 엣지 프록시 IP로 퇴화할 수 있으므로, 실제 토폴로지에 맞게 평가해야 합니다.
> - HTTPS가 필요하면 [Certbot](https://certbot.eff.org/)으로 무료 Let's Encrypt 인증서를 자동으로 발급받을 수 있습니다.

---

## 보안 권장 사항

Web 화면을 공용 인터넷에 노출하기 전에 로그인 비밀번호 보호를 켜는 것을 강력히 권장합니다.

`.env`에 다음을 설정합니다.

```env
ADMIN_AUTH_ENABLED=true
```

서비스를 재시작한 후 처음 웹 페이지에 접속하면 초기 비밀번호 설정을 요구합니다. 설정이 끝나면 설정 페이지를 열 때마다 비밀번호를 입력해야 하므로, API Key 등 민감한 설정이 다른 사람에게 노출되는 것을 막을 수 있습니다.

> 비밀번호를 잊었다면 서버에서 다음을 실행하세요: `python -m src.auth reset_password`

---

다른 문제가 있나요? [Issue 제출](https://github.com/ZhuLinsen/daily_stock_analysis/issues)을 환영합니다.
