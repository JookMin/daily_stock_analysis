# 데스크톱 앱 패키징 설명 (Electron + React UI)

이 프로젝트는 데스크톱 애플리케이션으로 패키징할 수 있으며, Electron을 데스크톱 셸로, `apps/dsa-web`의 React UI를 인터페이스로 사용합니다.

## 아키텍처 설명

- React UI(Vite 빌드)는 로컬 FastAPI 서비스가 호스팅합니다
- Electron이 시작되면 백엔드 서비스를 자동으로 띄우고, `/api/health`가 준비될 때까지 기다린 뒤 UI를 로드합니다
- Windows 포터블/설치 모드에서는 사용자 설정 파일 `.env`와 데이터베이스가 exe와 같은 디렉터리에 위치합니다. macOS 패키지 버전은 Electron 사용자 데이터 디렉터리에 런타임 설정을 저장합니다
- 데스크톱 앱은 로컬 머신의 `8000-8100`에서 사용 가능한 포트를 자동으로 선택하고, 실제로 선택한 포트를 내장 백엔드에 동기화합니다. 데스크톱 앱은 창 연결 주소를 정할 때 `.env`의 `WEBUI_PORT`에 의존하지 않으므로, 사용자가 포트를 바꾼 뒤 Electron이 이전 포트를 계속 기다리다 시작 시간이 초과되는 일을 방지합니다
- Desktop backend는 기본적으로 `requirements.txt`에 따라 `futu-api==10.8.6808`을 설치하고 프리즈합니다. Windows/macOS 빌드 스크립트는 소스 환경과 PyInstaller 산출물에서 각각 `import futu`를 실행하여, 배포 패키지가 SDK를 설치만 하고 포함하지 않는 일을 방지합니다.
- 매물대(칩 분포)가 의존하는 `py_mini_racer`는 빌드 환경에 실제로 설치된 버전에 따라 Python 모듈, 네이티브 라이브러리 및 런타임 데이터를 완전히 수집합니다. 버전을 넘나들며 DLL, ICU 또는 snapshot 파일을 수동으로 조합하지 않습니다. Windows/macOS는 `mini-racer>=0.13.2`를 명시적으로 요구하여, 이전 버전의 프리즈 로더가 bundle 루트 디렉터리에서 네이티브 라이브러리를 찾아 패키지 디렉터리 수집 레이아웃과 어긋나는 일을 방지합니다. Linux는 AkShare의 기존 의존성을 계속 사용합니다. Windows/macOS 빌드 스크립트는 소스 환경과 프리즈된 백엔드에서 `MiniRacer().eval('1 + 1')`을 실행하며, 네이티브 라이브러리가 없거나 버전이 맞지 않으면 패키징이 중단됩니다. `import py_mini_racer`가 성공하는 것만으로는 수용 기준을 충족하지 않으며, 이 오프라인 검사가 온라인 Eastmoney 인터페이스의 가용성을 보장하지도 않습니다.
- 리포트 "공유" 버튼은 Electron에 내장된 숨겨진 Chromium 창으로 로컬 백엔드가 출력한 제한된 HTML을 렌더링하여 PNG로 저장합니다. 데스크톱 설치 패키지에는 `wkhtmltoimage`, `markdown-to-file` 또는 Playwright 브라우저를 추가로 포함할 필요가 없습니다.

## 로컬 개발

원클릭 시작(개발 모드):

```bash
powershell -ExecutionPolicy Bypass -File scripts\run-desktop.ps1
```

또는 수동으로 실행:

1) React UI 빌드(`static/`으로 출력)

```bash
cd apps/dsa-web
npm install
npm run build
```

2) Electron 앱 시작(백엔드 자동 실행)

```bash
cd apps/dsa-desktop
npm install
npm run dev
```

처음 실행할 때 `.env.example`을 복사하여 `.env`를 자동으로 생성합니다.

## 패키징 (Windows)

### 사전 조건

- Node.js 18+
- Python 3.10+
- Windows 개발자 모드 활성화(electron-builder가 심볼릭 링크를 만들어야 함)
  - 설정 -> 개인 정보 및 보안 -> 개발자용 -> 개발자 모드

### 원클릭 패키징

```bash
powershell -ExecutionPolicy Bypass -File scripts\build-all.ps1
```

이 스크립트는 다음을 순서대로 실행합니다:
1. React UI 빌드
2. Python 의존성 설치
3. PyInstaller로 백엔드 패키징
4. electron-builder로 데스크톱 앱 패키징

현재 Windows 설치 패키지는 NSIS 마법사 방식의 설치 흐름을 사용하며, 현재 사용자 설치만 지원하고 관리자 권한 상승은 비활성화되어 있습니다. 설치 시 대상 디렉터리를 직접 선택할 수 있습니다(예: C 드라이브가 아닌 곳). 설치 프로그램은 NSIS `.onVerifyInstDir` 콜백으로 설치 프로그램 수준에서 `Program Files`, `Windows` 등 시스템 보호 디렉터리의 선택을 막으며, 이러한 경로를 선택하면 "다음" 버튼이 자동으로 비활성화됩니다. 설치가 완료되면 데스크톱 앱은 기존 로직에 따라 설치 디렉터리 옆에 `.env`, `data/stock_analysis.db`(`data/stock_analysis.db-wal` / `data/stock_analysis.db-shm` 포함) 및 `logs/desktop.log`를 생성/읽습니다. 기본 per-user 설치 디렉터리 사용을 권장합니다. 설치를 원하지 않으면 `win-unpacked` 무설치 패키지를 계속 배포할 수도 있습니다.

## GitHub CI 자동 패키징 및 Release 배포

저장소는 GitHub Actions로 데스크톱 앱을 자동 빌드하여 GitHub Releases에 업로드하는 것을 지원합니다:

- 워크플로: `.github/workflows/desktop-release.yml`
- 트리거 방식:
  - 시맨틱 버전 tag(예: `v3.2.12`)를 push하면 자동으로 트리거
  - Actions 페이지에서 수동으로 트리거하고 `release_tag`를 지정
- 산출물:
  - Windows 설치 패키지: Release 첨부 파일과 로컬 `apps/dsa-desktop/dist/` 모두 `daily-stock-analysis-windows-installer-<tag>.exe`로 통일
  - Windows 자동 업데이트 메타데이터: Release 첨부 파일에는 `latest.yml`과 `*.blockmap`이 추가로 유지되어, 설치형 데스크톱 앱이 백그라운드에서 업데이트를 다운로드하고 검증하는 데 사용됩니다. 일반 사용자는 이 메타데이터를 수동으로 다운로드할 필요가 없습니다. 다운로드 완료 후 사용자가 "재시작하여 설치"를 확인하면, 데스크톱 앱은 먼저 내장 백엔드를 중지하고 런타임 파일을 백업한 뒤 무음 모드로 설치 프로그램을 실행합니다.
  - Windows 무설치 패키지: `daily-stock-analysis-windows-noinstall-<tag>.zip`
  - macOS Intel: `daily-stock-analysis-macos-x64-<tag>.dmg`
  - macOS Apple Silicon: `daily-stock-analysis-macos-arm64-<tag>.dmg`

### macOS에서 “앱이 손상되어 열 수 없습니다”가 표시되는 경우

현재 macOS DMG는 아직 Apple Developer 인증서로 서명 및 공증되지 않았습니다. 빌드 설정은 unsigned 앱을 명시적으로 생성하며, PyInstaller 산출물을 처음 실행하기 전에 불완전한 서명을 정리하고, electron-builder `afterPack` hook으로 DMG 생성 전에 전체 `.app`을 다시 정리합니다. CI는 Electron 원본 `.app`과 DMG 마운트 후의 `.app`도 검사하여, `code has no resources but signature indicates they must be present` 등 손상된 서명이 있는 산출물이 다시 배포되지 않도록 막습니다. 이 처리는 v3.27.0의 불완전 서명 결함을 완화할 뿐이며, **앱이 Apple의 신뢰를 얻게 해 주지는 않습니다**. 브라우저로 다운로드한 경우 macOS Gatekeeper가 여전히 "개발자를 확인할 수 없음"을 표시하거나, 실행을 막거나, 사용자의 수동 확인을 요구할 수 있습니다.

다음 순서로 점검하세요:

1. 프로젝트의 [GitHub Releases](https://github.com/ZhuLinsen/daily_stock_analysis/releases)에서만 첨부 파일을 다운로드하고, 설치 패키지 아키텍처가 Mac과 일치하는지 확인합니다: Apple 칩(M1/M2/M3/M4 등)은 `daily-stock-analysis-macos-arm64-<tag>.dmg`를, Intel 칩은 `daily-stock-analysis-macos-x64-<tag>.dmg`를 사용합니다. 서드파티가 재배포했거나 출처가 불분명한 설치 패키지에 대해서는 Gatekeeper를 우회하지 마세요.
2. DMG를 열고 `Daily Stock Analysis`를 "응용 프로그램"으로 드래그한 뒤 한 번 실행해 봅니다. 차단되면 "시스템 설정 -> 개인정보 보호 및 보안"으로 이동하여 보안 안내에서 앱 이름을 확인한 뒤 "그래도 열기"를 클릭하고, 시스템 안내에 따라 다시 확인합니다. 이전 macOS의 해당 위치는 "시스템 환경설정 -> 보안 및 개인 정보 보호 -> 일반"입니다.
3. 설치 패키지가 위의 공식 Release에서 온 것이 확인되었고 "그래도 열기"로도 허용되지 않을 때만, "터미널"을 열어 해당 앱의 다운로드 격리 속성을 제거한 뒤 다시 실행합니다:

```bash
xattr -dr com.apple.quarantine "/Applications/Daily Stock Analysis.app"
open "/Applications/Daily Stock Analysis.app"
```

앱이 `/Applications`에 없다면 명령의 경로를 실제 `.app` 경로로 바꾸세요. "응용 프로그램" 디렉터리 전체에 `xattr`를 실행하지 말고, 출처가 불분명한 앱에도 이 명령을 실행하지 마세요. macOS 버전에 따라 여전히 unsigned 앱을 거부할 수 있으며, quarantine을 제거한다고 해서 허용이 보장되지는 않습니다. 이 경고를 장기적으로 완전히 없애려면 배포 흐름에 Apple Developer 서명과 notarization(공증)을 연결해야 하며, 이는 위의 임시 허용 단계에 속하지 않습니다.

유지 관리자는 다음 명령으로 "예상된 unsigned 거부"와 "배포할 수 없는 불완전 서명"을 구분할 수 있습니다:

```bash
codesign -d "/Applications/Daily Stock Analysis.app"
spctl --assess --type execute --verbose=4 "/Applications/Daily Stock Analysis.app"
```

현재 unsigned 산출물의 `codesign -d`는 `code object is not signed at all`을 포함할 것으로 예상되며, `spctl`은 거부할 것으로 예상됩니다. `code has no resources but signature indicates they must be present` 또는 기타 서명 손상 정보가 출력되면 배포 차단 사유로 간주해야 합니다.

권장 배포 흐름:

1. 코드를 `main`에 병합
2. 자동 tag 워크플로가 버전을 생성(또는 수동으로 tag 생성)
3. `desktop-release` 워크플로가 자동으로 빌드하여 두 플랫폼의 설치 패키지를 해당 GitHub Release에 첨부

## 릴리스 전 재현 가능한 검증 (데스크톱 업데이트 경로)

데스크톱 자동 업데이트 경로는 Windows NSIS 설치 산출물, `latest.yml` 및 `*.blockmap` 메타데이터에 의존합니다. 현재 데스크톱 CI는 `desktop-release` 패키징 산출물의 배포 가능 경로를 커버하지 않으므로, 제출 전에 다음 로컬 검증을 보완하는 것을 권장합니다:

설명: 이 체크리스트는 Windows NSIS 설치 버전과 `electron-updater` 배포 메타데이터에 초점을 맞춥니다. 현재 Linux 환경에서는 Windows 설치 패키지와 updater 메타데이터(`latest.yml` / `*.blockmap`)를 직접 생성할 수 없으므로, 이러한 경로는 Windows 배포 실행기 또는 Windows 로컬 환경에서 재검증해야 합니다.

Windows가 아닌 환경에서 위 검증을 완료할 수 없다면, PR 수용 설명에 Windows 배포 경로 재검증 담당자, 재검증 시간 창 및 `desktop-release` 산출물 검사 결과(release/tag와 `daily-stock-analysis-windows-installer-<tag>.exe`, `latest.yml`, `*.blockmap`의 버전 일관성 및 다운로드 가능 여부)를 명확히 보완해 주세요.

1. 먼저 Web 정적 산출물을 빌드합니다(데스크톱 앱 메인 창과 설정 페이지 진입점이 의존)

```bash
cd apps/dsa-web
npm ci
npm run lint
npm run build
```

2. 데스크톱 앱으로 돌아가 의존성을 보완하고, preload 단위 테스트를 실행한 뒤 Electron 패키징을 실행합니다

```bash
cd ../dsa-desktop
npm ci
npm test
npm run build
```

Windows 배포 재검증 환경에서는 추가로 다음을 실행할 수 있습니다:

```powershell
./scripts/verify-desktop-updater-artifacts.ps1 -ReleaseTag v$(node -p "require('./apps/dsa-desktop/package.json').version")
```

> 현재 실행 환경이 Windows NSIS 설치 프로그램 생성을 지원하지 않을 것으로 예상되면, 전달 설명에 플랫폼 제한을 명확히 기재하고 지정된 Windows 배포 경로 재검증 담당자가 이 항목의 검증을 보완하도록 요청하세요.

3. 업데이트 메타데이터가 생성되었는지 확인합니다

```bash
ls -1 dist | sort
ls -1 dist/*.yml dist/*.blockmap 2>/dev/null || true
```

4. 버전과 배포 첨부 파일을 강제로 맞춥니다(Windows 환경 또는 NSIS 산출물을 생성할 수 있는 실행기에서 재검증 가능)

```bash
RELEASE_TAG="v$(node -p \"require('./package.json').version\")"
REPO="ZhuLinsen/daily_stock_analysis"

for f in dist/*latest.yml dist/*.blockmap dist/daily-stock-analysis-windows-installer-*.exe; do
  [ -f \"$f\" ] && echo \"[FOUND] $f\"
done

if [ -f dist/latest.yml ]; then
  echo \"---- latest.yml 버전 조각 ----\"
  grep -E \"^version:|^files:|^sha512:\" dist/latest.yml
fi

echo \"---- Release 목록(수동 대조) ----\"
echo \"Release Tag: $RELEASE_TAG\"
echo \"Release 주소: https://github.com/$REPO/releases/tag/$RELEASE_TAG\"
echo \"첨부 파일에 다음이 포함되어 있는지 확인:\"
echo \"- daily-stock-analysis-windows-installer-*.exe\"
echo \"- latest.yml\"
echo \"- *.blockmap\"
echo \"그리고 latest.yml의 version이 tag의 시맨틱 버전과 일치하고, path/url이 설치 패키지 첨부 파일 이름과 일치하는지 확인\"
```

5a. PR 설명에 기록할 것을 권장하는 "재검증 가능한 출력"(Windows):

```bash
echo "release-tag=${RELEASE_TAG}"
echo "latest.yml version:"
grep -E "^version:" dist/latest.yml
echo "latest.yml files:"
sed -n '1,80p' dist/latest.yml
echo "packaging artifacts:"
ls -1 dist/*.yml dist/*.blockmap dist/*installer*.exe 2>/dev/null | sort
```

Windows 배포 경로 재검증 체크리스트(PR 이후 배포 팀/유지 관리자가 실행):

- release/tag와 `daily-stock-analysis-windows-installer-<tag>.exe`의 버전 번호가 일치함;
- `latest.yml`, `daily-stock-analysis-windows-installer-<tag>.exe`, `*.blockmap`이 같은 tag에 함께 나타나며 다운로드 가능함;
- `latest.yml`의 `version`이 Release tag와 의미상 일치하며(`v` 접두사를 제거한 뒤 비교), `path` / `files.url`이 설치 패키지 첨부 파일 이름과 일치함;
- 위 파일이 없거나 `release-tag`가 일치하지 않으면 차단으로 표시하고 `desktop-release` 패키징 흐름을 보완해야 함.

5. Windows/NSIS 산출물과 배포 첨부 파일의 일관성은 Windows 환경에서 수동으로 검증하고(배포 흐름을 수동으로 트리거할 수 있음), 업그레이드 후 런타임 파일 보존 여부를 대조하세요:

   1. 설치 전후에 각각 설치 디렉터리의 `.env`, `data/stock_analysis.db`, `data/stock_analysis.db-wal`, `data/stock_analysis.db-shm`, `logs/desktop.log`의 SHA256을 기록합니다;
   2. 데스크톱 앱을 다음에 시작한 뒤에도 위 파일이 여전히 존재하며 설치 전 기록과 일치하는지 확인합니다;
   3. 일치하지 않으면 앱 종료 후 사용자 데이터 디렉터리의 `.dsa-desktop-update-backup`이 완전히 정리되었는지 확인하고, 최신 로그와 연결하여 점검합니다.

Windows 플랫폼에서는 PowerShell로 실행하는 것을 권장합니다:

```bash
Get-FileHash .env,data\\stock_analysis.db,data\\stock_analysis.db-wal,data\\stock_analysis.db-shm,logs\\desktop.log -Algorithm SHA256
```

설명: 앱은 Windows NSIS 설치 버전의 "재시작하여 설치" 전에 내장 백엔드를 중지하고, 설치 디렉터리 옆의 위 런타임 파일을 백업하며, 무음 모드로 업데이트 설치 프로그램을 실행합니다. 이는 설치 마법사가 아직 실행 중인 데스크톱 앱 프로세스를 먼저 덮어쓰는 것을 방지하고, 업데이트 과정에서 파일이 손실될 위험을 낮추기 위함입니다. 복원에 실패하면 데스크톱 앱은 업데이트 설치 오류를 표시하고, 폴백 처리를 위해 수동 다운로드 경로를 남겨 둡니다. 이번 수정은 Windows 업데이트 설치 경로와 내장 백엔드 프로세스 생명 주기 처리만 변경하며, 설정 저장 의미, 모델 런타임 정리 전략 또는 설정 마이그레이션 동작과는 관련이 없습니다.

### 단계별 패키징

1) React UI 빌드

```bash
cd apps/dsa-web
npm install
npm run build
```

2) 기존 스크립트로 Python 백엔드 패키징(스크립트가 DSA 종목 스크리닝 엔진, Futu SDK 및 AkShare 데이터 파일을 수집)

- Windows:

```bash
powershell -ExecutionPolicy Bypass -File scripts\build-backend.ps1
```

- macOS:

```bash
bash scripts/build-backend-macos.sh
```

macOS 백엔드 패키징은 `src/services/screening/strategies` YAML 리소스 디렉터리를 명시적으로 추가합니다. PyInstaller 파라미터 배열 회귀 테스트는 실제 Bash로 숨겨진 import와 독립된 `main.py` 진입점을 검증합니다.

이 스크립트는 의존성 설치 후 `--collect-all src.services.screening`, `--collect-all futu` 및 `--collect-data akshare`를 실행합니다. 빌드가 완료되면 프리즈된 실행 파일로 `src.services.screening.pipeline`, `futu`, `orjson`을 모두 import할 수 있는지 검증하고, 종목 스크리닝 전략 수를 대조하며, AkShare의 `file_fold/calendar.json`이 프리즈 산출물에 들어갔는지 확인하여, 배포 패키지가 종목 스크리닝, 핫 테마, Futu 보유 포지션 가져오기 또는 일봉 강화 경로에서 모듈/package data 누락으로 강등되는 것을 방지합니다. 종목 스크리닝 구현은 AlphaSift를 참고합니다. PR 메인 CI는 `requirements.txt`, Futu broker, Desktop 패키징 진입점 또는 관련 workflow가 변경되면 `desktop-futu-package-windows`와 `desktop-futu-package-macos` 차단 검사를 각각 실행합니다.

3) Electron 데스크톱 앱 패키징

```bash
cd apps/dsa-desktop
npm install
npm run build
```

패키징 산출물은 `apps/dsa-desktop/dist/`에 있습니다. Windows 설치 프로그램은 `daily-stock-analysis-windows-installer-<tag>.exe`를 생성하며, 설치 마법사에서 설치 디렉터리를 선택할 수 있습니다.

## 디렉터리 구조

Windows 설치 패키지 모드에서 설치 프로그램은 현재 사용자 설치만 지원하고 관리자 권한 상승은 비활성화되어 있으며, 사용자는 설치 마법사에서 설치 디렉터리를 선택할 수 있습니다. 설치 프로그램은 설치 프로그램 수준에서 `Program Files`, `Windows` 등 시스템 보호 디렉터리의 선택을 막습니다(선택 시 "다음" 버튼이 자동으로 비활성화됨). 설치가 완료되면 앱은 설치 디렉터리 옆에 `.env`, `data/stock_analysis.db`(`data/stock_analysis.db-wal` / `data/stock_analysis.db-shm` 포함) 및 `logs/desktop.log`를 생성/읽습니다. 기본 per-user 설치 위치를 유지하거나 다른 사용자 쓰기 가능 디렉터리를 선택하세요.

`win-unpacked` 무설치 모드의 디렉터리 구조는 다음과 같습니다:

```
win-unpacked/
  Daily Stock Analysis.exe    <- 더블 클릭하여 실행
  .env                        <- 사용자 설정 파일(첫 실행 시 자동 생성)
  data/
    stock_analysis.db         <- 데이터베이스 주 파일
    stock_analysis.db-wal     <- WAL 로그 파일(업데이트 백업/복원)
    stock_analysis.db-shm     <- WAL 공유 메타 파일(업데이트 백업/복원)
  logs/
    desktop.log               <- 실행 로그
  resources/
    .env.example              <- 설정 템플릿
    backend/
      stock_analysis.exe      <- 백엔드 서비스
```

## 설정 파일 설명

- Windows 데스크톱 앱의 `.env`는 exe와 같은 디렉터리에 있습니다
- macOS 패키지 버전의 `.env`, `data/` 및 `logs/`는 Electron 사용자 데이터 디렉터리에 있어, `.app`을 교체할 때 손실되지 않습니다
- 첫 실행 시 `.env.example`을 복사하여 자동 생성합니다
- 이전 버전에서 업그레이드할 때 이전 `.app` 패키지 내부의 `.env`, `data/stock_analysis.db` 또는 로그 파일에 아직 접근할 수 있으면, 새 버전은 대상 파일이 없을 때 사용자 데이터 디렉터리로 자동 마이그레이션합니다. 이미 있는 대상 파일은 덮어쓰지 않습니다
- 사용자는 `.env`를 편집하여 다음 내용을 설정해야 합니다:
  - `GEMINI_API_KEY` 또는 `OPENAI_API_KEY`: AI 분석에 필수
  - `STOCK_LIST`: 관심 종목 목록(쉼표로 구분)
  - 기타 선택 설정은 `.env.example`을 참고

### 설정 백업 / 복원 `.env`

- WebUI와 데스크톱 앱 모두 `系统设置 -> 配置备份`(시스템 설정 -> 설정 백업)에서 `导出 .env`(.env 내보내기)와 `导入 .env`(.env 가져오기) 버튼을 볼 수 있습니다
- 데스크톱이 아닌 WebUI 런타임에서는 먼저 관리자 인증을 켜고 로그인해야 합니다. 인증이 켜져 있지 않으면 버튼이 비활성화되고 API는 `403`을 반환합니다
- `导出 .env`는 현재 **저장된** `.env` 백업 파일을 내보냅니다. 페이지에서 아직 "설정 저장"을 클릭하지 않은 로컬 초안은 내보내지지 않습니다
- `导入 .env`는 백업 파일의 키-값을 읽어 현재 설정에 병합하며, 가져온 직후 설정 재로드를 트리거합니다
- 가져오기는 파일 전체 교체가 아니라 "키 단위 덮어쓰기"입니다: 백업 파일에 나타난 키는 현재 값을 덮어쓰고, 나타나지 않은 키는 그대로 유지됩니다
- 현재 페이지에 저장되지 않은 초안이 있으면, 가져오기 전에 먼저 확인을 요청하여 로컬 초안과 저장된 설정이 섞이지 않도록 합니다
- Web 측 기본값 `ADMIN_AUTH_ENABLED=false`일 때 설정 페이지는 버튼을 비활성 상태로 표시하고 먼저 관리자 인증을 활성화하라고 안내합니다. 데스크톱 앱은 이 설정의 영향을 받지 않으며, 설정 백업/복원 기능을 바로 사용할 수 있습니다.

> 권장: 이전 버전에서 업그레이드하는 macOS 사용자는 업그레이드 전에 `导出 .env`를 한 번 실행해 두는 것이 안전합니다. 이전 `.app`이 이미 통째로 교체되었다면 패키지 내부의 이전 파일은 되살릴 수 없으며, 백업 가져오기로만 복원할 수 있습니다.

### 설정 페이지 버전 정보

- `系统设置 -> 版本信息`(시스템 설정 -> 버전 정보)의 "데스크톱 앱 버전"은 Electron 메인 프로세스의 `app.getVersion()`이 제공하며, preload bridge를 통해 프런트엔드에 노출됩니다
- 개발 모드 `npm run dev`와 패키지 모드 `npm run build` / 설치 패키지 모두 같은 버전 주입 경로를 재사용하며, 더 이상 `preload.js`에 별도의 하드코딩된 버전 번호를 관리하지 않습니다
- `README.md`는 설치 및 실행 진입 설명을 계속 유지합니다. 이러한 데스크톱 앱 런타임 세부 사항은 이 주제 문서에서 일괄 관리하여 입문 문서가 비대해지지 않도록 합니다

### LAN에서 Windows 데스크톱 앱 WebUI에 접근하기

- 데스크톱 앱은 기본적으로 여전히 `WEBUI_HOST=127.0.0.1`로 로컬 머신 접근만 허용하여, 설치 후 의도치 않게 백엔드 서비스가 노출되지 않도록 합니다
- 같은 LAN의 다른 기기에서 접근해야 한다면 데스크톱 앱 `.env` 또는 `系统设置 -> WebUI 监听地址`(시스템 설정 -> WebUI 수신 주소)에서 `WEBUI_HOST=0.0.0.0`을 설정하고 저장한 뒤 데스크톱 앱을 재시작합니다
- 데스크톱 앱은 `8000-8100` 중 사용 가능한 포트를 자동으로 선택하여 백엔드에 전달합니다. 일반적으로는 여전히 `8000`이며, 포트가 사용 중이면 `logs/desktop.log`에서 `Using port ...`와 `Backend launch command=...`를 확인할 수 있습니다
- Windows 방화벽이나 서버 보안 그룹에서도 실제 수신 포트를 허용해야 합니다. 외부에 노출하기 전에 `ADMIN_AUTH_ENABLED`도 함께 활성화하는 것을 권장합니다
- 백엔드가 `0.0.0.0`에 바인딩되어 있어도 데스크톱 창 자체는 로컬 머신에서 접근 가능한 주소로 헬스 체크와 페이지 로드를 수행합니다

### 데스크톱 앱 업데이트 알림

- 앱은 메인 화면 로드가 완료된 뒤 백그라운드에서 GitHub Releases의 최신 정식 버전을 확인하고, 현재 `app.getVersion()`과 시맨틱 버전 비교를 수행합니다
- Windows NSIS 설치 버전은 내장 GitHub 업데이트 소스로 새 버전을 자동 다운로드하며, 다운로드가 완료되면 일회성 알림을 띄우고 사용자가 확인하면 무음으로 재시작하여 설치합니다
- 자동 업데이트 무음 설치는 현재 설치 디렉터리를 재사용합니다. 사용자가 설치 시 기본값이 아닌 디렉터리나 공백이 포함된 디렉터리를 선택했더라도, 이후 자동 업데이트는 같은 디렉터리를 덮어씁니다
- 데스크톱 런타임은 전역 우측 상단에 업데이트 진입점을 표시하며, 상태 확인, 수동 검사, Release 페이지 열기 또는 업데이트 다운로드 후 "재시작하여 설치"를 실행할 수 있습니다. 일반 브라우저 WebUI에는 이 진입점이 표시되지 않습니다
- `系统设置 -> 版本信息`의 "데스크톱 앱 업데이트" 영역은 여전히 상세 진입점이자 폴백으로 사용할 수 있습니다. 전역 진입점과 설정 페이지는 같은 업데이트 상태를 공유하며, 검사 중, 다운로드 중 또는 설치 중에는 양쪽 진입점이 모두 비활성화되어 수동 검사를 중복으로 시작하지 않습니다
- 메인 프로세스의 수동 검사 경로에도 in-flight 중복 방지가 있어 GitHub Releases에 대한 동시 요청을 방지합니다
- Windows 무설치 패키지, 개발 모드 및 macOS DMG는 여전히 "알림 + 다운로드 페이지로 이동" 호환 경로를 유지하며, 네트워크 실패로 데스크톱 앱 시작이 막히지 않습니다
- 버전 검사 실패, GitHub API 시간 초과, 업데이트 메타데이터 누락 또는 다운로드/설치 예외는 `logs/desktop.log`에 기록되며, 설정 페이지나 우측 상단 진입점에서 수동 검사할 때 오류 상태가 표시됩니다

## 자주 묻는 질문

### 시작 후 계속 "Preparing backend..."가 표시됨

1. `logs/desktop.log`에서 오류 정보를 확인합니다
2. `.env` 파일이 존재하고 설정이 올바른지 확인합니다
3. 포트 8000-8100이 사용 중이지 않은지 확인합니다. 데스크톱 앱은 그중 사용 가능한 포트를 자동으로 선택하므로, `.env`에서 `WEBUI_PORT`를 수동으로 바꿀 필요가 없습니다
4. 로그에 Electron이 기다리는 포트와 백엔드가 실제로 수신하는 포트가 다르게 표시되면, 데스크톱 앱 포트 동기화 수정이 포함된 버전으로 우선 업그레이드하세요

### 백엔드 시작 시 ModuleNotFoundError 발생

PyInstaller 패키징 시 모듈이 누락된 것이므로, Windows와 macOS 백엔드 빌드 스크립트에 `--hidden-import`를 함께 추가하고 프리즈 산출물에 대해 런타임 import 검증을 실행해야 합니다. 현재 스크립트는 LiteLLM 실행 경로에 필요한 `orjson`을 명시적으로 설치, 프리즈 및 탐지합니다. 로그에 `No module named 'orjson'`이 있으면 수정 버전으로 업그레이드하고 다시 빌드하세요. 이미 배포된 디렉터리에 의존성만 수동으로 설치해서는 안 됩니다.

로그에 `akshare/file_fold/calendar.json` 누락이 표시되면, 백엔드 프리즈 산출물이 AkShare package data를 완전히 수집하지 못한 것입니다. 저장소의 현재 `scripts/build-backend.ps1` 또는 `scripts/build-backend-macos.sh`로 다시 빌드하세요. 스크립트는 데스크톱 패키지를 생성하기 전에 이 파일을 검사하며, 없으면 빌드를 즉시 중단합니다.

### UI가 빈 화면으로 로드됨

`static/index.html`이 존재하는지 확인하고, 없으면 React UI를 다시 빌드해야 합니다.

### macOS 업그레이드 후 설정 마이그레이션

이전 버전은 런타임 `.env`, 데이터베이스 및 로그를 `.app` 패키지 내부에 썼습니다. 새 버전은 Electron 사용자 데이터 디렉터리를 사용하도록 바뀌었으며, 이전 `.app` 패키지 내부 파일에 아직 접근할 수 있으면 일회성 마이그레이션을 수행합니다. 마이그레이션 규칙은 "대상이 없을 때만 복사"이며, 사용자가 새 버전에서 이미 저장한 설정을 덮어쓰지 않도록 합니다.

이전 `.app`이 이미 통째로 교체되었다면, 이전 패키지 내부의 `.env`는 새 버전이 자동으로 복원할 수 없습니다. 이 경우 업그레이드 전에 내보낸 `.env`를 `系统设置 -> 配置备份`에서 수동으로 가져올 수 있습니다. 한 번 마이그레이션하거나 다시 설정하고 나면, 이후 버전은 사용자 데이터 디렉터리를 계속 재사용하며 `.app` 교체로 손실되지 않습니다.

## 사용자에게 배포하기

Windows 배포에는 현재 두 가지 방식이 있습니다:

1. 설치 패키지: `apps/dsa-desktop/dist/` 아래의 `daily-stock-analysis-windows-installer-<tag>.exe`를 배포하며, 사용자는 설치 시 대상 디렉터리를 직접 선택할 수 있습니다
2. 무설치 패키지: `apps/dsa-desktop/dist/win-unpacked/` 폴더 전체를 압축하여 사용자에게 보냅니다

`win-unpacked` 무설치 패키지를 사용할 때 사용자는 다음만 하면 됩니다:

1. 폴더 압축 해제
2. `.env`를 편집하여 API Key와 종목 목록 설정
3. `Daily Stock Analysis.exe`를 더블 클릭하여 실행
