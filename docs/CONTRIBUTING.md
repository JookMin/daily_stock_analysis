# 기여 가이드

이 프로젝트에 관심을 가져 주셔서 감사합니다! 어떤 형태의 기여든 환영합니다.

## 🐛 Bug 보고

1. 먼저 [Issues](https://github.com/ZhuLinsen/daily_stock_analysis/issues)를 검색하여 문제가 이미 보고되지 않았는지 확인합니다
2. Bug Report 템플릿을 사용하여 새 Issue를 생성합니다
3. 자세한 재현 단계와 환경 정보를 제공합니다

## 💡 기능 제안

1. 먼저 Issues를 검색하여 제안이 이미 제기되지 않았는지 확인합니다
2. Feature Request 템플릿을 사용하여 새 Issue를 생성합니다
3. 사용 시나리오와 기대하는 기능을 자세히 설명합니다

## 🔧 코드 제출

### 개발 환경

```bash
# 저장소 클론
git clone https://github.com/ZhuLinsen/daily_stock_analysis.git
cd daily_stock_analysis

# 가상 환경 생성
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 의존성 설치
pip install -r requirements.txt

# 환경 변수 설정
cp .env.example .env
```

### 제출 절차

1. 이 저장소를 Fork합니다
2. 기능 브랜치 생성: `git checkout -b feature/your-feature`
3. 변경 사항 커밋: `git commit -m 'feat: add some feature'`
4. 브랜치 푸시: `git push origin feature/your-feature`
5. Pull Request를 생성합니다

PR 제목에는 병합 후 달라지는 점을 설명하고, 본문에는 누가 혜택을 받는지, 어떤 진입점이 영향을 받는지, 어떻게 검증하는지를 명확히 작성합니다. Web, 데스크톱 또는 리포트에 표시 변화가 있으면 해당 페이지나 리포트의 스크린샷을 첨부합니다. 릴리스 노트는 병합된 PR의 제목과 라벨에 따라 자동으로 취합되며, 메인테이너가 분류를 확인하고 보관하므로 기여자는 `docs/CHANGELOG.md`를 직접 작성할 필요가 없습니다.

### Commit 규칙

[Conventional Commits](https://www.conventionalcommits.org/) 규칙을 사용합니다:

```
feat: 새 기능
fix: Bug 수정
docs: 문서 업데이트
style: 코드 형식(기능에 영향 없음)
refactor: 리팩터링
perf: 성능 최적화
test: 테스트 관련
chore: 빌드/도구 관련
```

예시:
```
feat: DingTalk 봇 지원 추가
fix: 429 속도 제한 재시도 로직 수정
docs: README 배포 설명 업데이트
```

### 코드 규칙

- Python 코드는 PEP 8을 따릅니다
- 실행 로그(`logger.*` / `logging.*`)는 간결한 영어로 통일하며, 사용자에게 보이는 리포트, 푸시 알림, 봇 응답은 다국어 설정을 유지합니다
- 함수와 클래스에는 docstring을 추가해야 합니다
- 중요한 로직에는 주석을 추가합니다
- 새 기능은 관련 문서를 업데이트해야 합니다

### CI 자동 검사

PR을 제출하면 CI가 다음 검사를 자동으로 실행합니다:

일반 `docs/**`, 거버넌스 관련이 아닌 Markdown 또는 `LICENSE`만 수정한 경우 CI는 경량 변경 감지, 거버넌스 검사, 게이트 집계는 유지하되 3개의 백엔드 테스트 shard, Docker, Web, 데스크톱 패키징은 건너뜁니다. 오프라인 테스트가 직접 읽는 계약 문서, 정적 API 명세, Markdown fixture는 여전히 백엔드 테스트를 트리거합니다. `AGENTS.md`, `.github/instructions/**`, `.agents/skills/**` 등 거버넌스 자산은 여전히 `ai-governance`로 검사되며, 설정, 의존성, 워크플로 등 실행에 영향을 주는 텍스트 파일은 여전히 해당하는 전체 검사를 실행합니다.

| 검사 항목 | 설명 | 필수 통과 |
|--------|------|:--------:|
| backend-gate | `scripts/ci_gate.sh`(py_compile + flake8 심각 오류 + 로컬 핵심 스크립트 + offline pytest) | ✅ |
| docker-build | Docker 이미지 빌드와 핵심 모듈 import smoke | ✅ |
| web-gate | 경로에 따라 프론트엔드 lint, 빌드, 테스트, Playwright 스크린샷을 실행하며, 산출물 이름은 `web-ui-evidence-<head SHA>` | ✅(트리거 시) |
| pr-review | PR 자동 트리거를 중지하고, 메인테이너가 `workflow_dispatch`로 PR 번호를 지정해 수동 실행하는 방식만 유지; GitHub API로 PR 메타데이터와 diff를 읽으며, fork PR 코드를 체크아웃하거나 실행하지 않음 | ❌(보조 항목) |
| network-smoke | 정기/수동으로 `pytest -m network` + `scripts/test.sh quick` 실행(비차단) | ❌(관찰 항목) |

**로컬에서 검사 실행:**

```bash
# backend gate(권장)
python -m pip install -r .github/requirements-ci.txt
./scripts/ci_gate.sh

# 런타임 로그가 영어인지 단독으로 검사
python scripts/check_english_logs.py

# 프론트엔드 gate(apps/dsa-web을 수정한 경우)
cd apps/dsa-web
npm ci
npm run lint
npm run build
```

## 📋 제품 발전 원칙과 우선 기여 방향

프로젝트는 이미 완전한 핵심 주요 흐름을 갖추고 있으며, 앞으로 **「빼기, 핵심 중시, 단순하게」** 원칙을 고수합니다: 핵심 기능을 안정적이고 깊이 있게 만드는 것을 우선하고, 지엽적인 기능, 중복 템플릿, 병렬 진입점, 사용 빈도가 낮은 스위치의 추가를 자제합니다. **비교적 큰 새 기능을 개발하기 전에는 먼저 Issue를 열어 필요성을 맞추는 것을 권장합니다(헛수고 방지). 일반적인 Bug 수정, 사용성 개선, 작은 개선은 바로 PR을 제출해도 됩니다.**

우선적으로 환영하는 기여 방향(우선순위 순, 핵심 진입점은 [README](../README.md) 참고):

- 🐛 **핵심 흐름 Bug 수정과 안정성 향상**(데이터 수집, 분석 정확도, 장애 허용 및 타임아웃, 푸시 신뢰성)
- ✨ **빼기와 사용성 단순화**(복잡한 설정 간소화, 중복 코드와 상호작용 노이즈 수렴, 장애 대응 효율 향상)
- ⚡ **성능 최적화와 테스트 보강**(실제 위험 경로를 커버하는 결정적 테스트)
- 📖 **문서 바로잡기와 간소화**(실제 코드와 일치 유지, 중복 설명을 쌓지 않음)
- 🧩 **Issue로 합의된 고가치 핵심 기능**(빈도 높은 핵심 요구를 명확히 해결하면서 기존의 단순함을 해치지 않음)

## ❓ 질문과 답변

질문이 있으시면 언제든지:
- Issue를 생성하여 논의하세요
- 기존 Issue와 Discussion을 확인하세요

기여해 주셔서 다시 한번 감사합니다! 🎉
