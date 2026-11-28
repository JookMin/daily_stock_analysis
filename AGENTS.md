# AGENTS.md

이 파일은 본 저장소 AI 협업 규칙의 유일한 원본(single source of truth)이며, 재작업을 줄이고 변경 사항이 프로젝트 계약과 일관되도록 유지하는 것을 목표로 합니다. 이 파일과 실행 가능한 코드/스크립트/워크플로가 일치하지 않으면 실제 실행 가능한 내용을 기준으로 하며, 관련 변경에서 문서도 함께 수정합니다.

## 0. 제품 발전 원칙(빼기 우선, 핵심 가치 중시)

- **더하기보다 빼기 우선**: 제품의 주요 흐름은 이미 완성되어 있으므로, 이후 반복 개발은 **수렴, 간소화, 핵심 경험 심화**를 중심으로 하며, 지엽적인 기능, 병렬 진입점, 중복 템플릿, 사용 빈도가 낮은 호환 스위치를 쌓아 올리지 않습니다.
- **필요하고 가치 높은 변경에 집중**: 새로운 기능은 명확한 사용자 가치가 있어야 합니다. 기존 기능의 재사용이나 간소화로 해결할 수 있다면 기본적으로 새 스위치, 진입점, 독립 템플릿을 추가하지 않습니다.
- **핵심 기능을 단순하고 신뢰할 수 있게**: 분석 품질, 데이터 및 스케줄링 안정성, 상호작용의 간결함, 장애 대응 효율 향상을 우선합니다. 설정 항목, CLI 인자, 페이지 진입점, 문서 파일을 하나 추가할 때마다 정말 필요한지, 기존 것을 삭제하고 대체할 수 있는지 검토해야 합니다.
- **취사선택의 경계(과잉 교정 방지)**: 요구사항 기획, Issue 평가, PR 리뷰(`analyze-issue` / `analyze-pr`)에는 「필요성 및 빼기 평가」를 첨부해야 하지만, 이 평가는 **제품 취사선택 제안(메인테이너가 결정)**에 해당하며 **AI 자동 리뷰의 강제 병합 차단 조건으로 사용하지 않습니다**(강제 차단은 여전히 §7 목록을 기준으로 함). 정상적인 버그 수정, 안정성 향상, 문서 바로잡기, 명확하고 결합도가 낮은 실용적 개선은 기계적으로 막아서는 안 됩니다.

## 1. 강제 규칙

- 디렉터리 경계를 준수합니다: 백엔드 `src/`, `data_provider/`, `api/`, `bot/`; Web `apps/dsa-web/`; 데스크톱 `apps/dsa-desktop/`; 배포 및 파이프라인 `scripts/`, `.github/workflows/`, `docker/`.
- 명시적 확인 없이 `git commit`, `git tag`, `git push`를 실행하지 않습니다. commit message는 영어로 작성하며 `Co-Authored-By`를 추가하지 않습니다.
- 키, 계정, 경로, 모델명, 포트 또는 환경별 분기 로직을 하드코딩하지 않습니다. 기존 모듈, 설정 진입점, 스크립트, 테스트를 우선 재사용하고 병렬 구현을 새로 만들지 않습니다.
- 기본적으로 안정성을 우선하며, 현재 작업과 무관한 리팩터링은 자제합니다. 저장소 작업 트리 내부에 `git worktree`를 생성하는 것을 금지합니다(임시 worktree는 저장소 외부 디렉터리에 둠).
- 설정 항목/환경 변수를 추가하거나 변경할 때는 반드시 `.env.example`과 관련 문서를 동기화하고, 로컬, Docker, GitHub Actions, API, Web, Desktop에 대한 영향을 평가해야 합니다.
- 사용자에게 보이는 기능, CLI/API 동작, 배포 방식, 알림 방식, 리포트 구조가 바뀌는 경우 관련 `docs/*.md`를 반드시 함께 업데이트해야 합니다(`docs/CHANGELOG.md`는 릴리스 프로세스에서 취합·보관하므로 일반 PR에서는 직접 작성할 필요가 없음).
  - `README.md`는 홈페이지 수준의 정보(포지셔닝, 핵심 기능 개요, 빠른 시작, 주요 진입점, 후원/협력)만 담고, 세부 내용은 `docs/*.md`에 작성합니다.
  - 중국어/영어 이중 언어 문서 중 하나를 수정할 때는 다른 하나도 동기화할지 평가하고, 동기화하지 않은 경우 전달 설명에 이유를 명시해야 합니다.
- 리포트 형식, 리포트 렌더링 또는 Web UI 화면을 수정하는 경우 PR 설명에 영향을 받는 리포트/페이지 스크린샷을 첨부해야 하며(변경 전후 차이가 있으면 전후 비교를 우선 첨부), 스크린샷이 불가능하면 이유와 재현 가능한 대체 증거를 명시합니다. 일회성 검수용 스크린샷은 저장소 파일로 병합해서는 안 됩니다.
- 실행 로그(`logger.*` / `logging.*`)는 간결한 영어로 통일합니다(`scripts/check_english_logs.py`로 검사). 사용자에게 보이는 분석 리포트, 푸시 알림, 봇 응답, Web UI는 계속 다국어 설정(예: `REPORT_LANGUAGE`)을 유지합니다. 주석과 docstring은 명확하고 정확한 것을 기준으로 하며 파일의 맥락과 일관되게 유지합니다.

### 1.1 PR 제목 규칙(비차단 권장 사항)

- `<타입>: <변경 내용>`(`fix`/`feat`/`refactor`/`docs`/`chore`/`test`/`ci`) 형식을 권장하며, `[codex]`, `codex`, `autocode`, `copilot` 등 도구 접두사를 붙이지 않습니다. 협업 참고용일 뿐이며 병합 차단 항목은 아닙니다.

### 1.2 기여 품질 하한선과 Review 피드백 수렴

- 기여 품질은 명확한 문제 해결, 영향 범위 최소화, 계약 일관성 유지, 실제 위험 경로 커버를 기준으로 하며, 패치 덧대기, broad fallback/조용한 성능 저하(silent degradation), 실제 위험 계층을 mock 처리한 테스트는 받아들이지 않습니다.
- review 피드백을 받은 후 코멘트가 달린 줄에만 국소 patch를 하는 것을 금지합니다. 원래 문제와 근본 원인을 항목별로 나열하고, 동일한 비즈니스 의미와 관련된 모든 진입점(runtime, API/Web, CLI, docs, workflow, tests)을 조사하여 계약 전체를 수정하고 회귀 테스트를 보강하며, PR 설명이 실제 diff와 일치하도록 유지해야 합니다. CI 통과가 사람의 의미적 수렴을 대체할 수는 없습니다.

## 2. AI 협업 자산 거버넌스

- 규칙 원본: 루트 디렉터리 `AGENTS.md`.
- Claude 호환 진입점: 루트 디렉터리 `CLAUDE.md`(`AGENTS.md`를 가리키는 심볼릭 링크)와 `.claude/skills`(`.agents/skills/`와 동기화된 호환 사본 포함; 심볼릭 링크를 지원하는 플랫폼에서는 `../.agents/skills`를 가리키는 심볼릭 링크를 사용해도 됨). Windows에서 `core.symlinks=false`를 사용하는 경우 심볼릭 링크 생성에 의존하지 않고 `.claude/skills/` 사본을 직접 읽습니다.
- 저장소 협업 skill 원본: `.agents/skills/`(`analyze-pr`, `analyze-issue`, `fix-issue` 포함; YAML frontmatter가 있어야 하며 `AGENTS.md`를 참조해야 함).
- Copilot 진입점: `.github/copilot-instructions.md`와 `.github/instructions/*.instructions.md`. 이 파일과 충돌하는 경우 `AGENTS.md`를 기준으로 합니다.
- 로컬 리뷰/분석 산출물: **기본적으로 대화에 직접 출력하고 파일로 저장하지 않습니다**. 사용자가 명시적으로 보관을 요청한 경우에만 `.reviews/`(`.gitignore`에 추가됨)에 기록합니다.
- 루트 디렉터리 `SKILL.md`와 `docs/openclaw-skill-integration.md`는 제품의 외부 연동 설명이며, 저장소 협업 거버넌스의 원본이 아닙니다.
- AI 협업 거버넌스 자산을 수정한 후에는 반드시 `python scripts/check_ai_assets.py`를 실행해야 합니다.

## 3. 저장소 개요와 자주 쓰는 명령

- 포지셔닝: A주, 홍콩 주식, 미국 주식, 일본 주식, 한국 주식, 대만 주식을 다루는 주식 지능형 분석 시스템(데이터 수집 -> 기술적/뉴스 분석 -> LLM 분석 -> 리포트 -> 푸시).
- 진입점: `main.py`(분석/CLI), `server.py`(FastAPI), `apps/dsa-web/`(Web), `apps/dsa-desktop/`(Electron).

```bash
# 실행
python main.py [--debug | --dry-run | --stocks 600519,hk00700,AAPL | --market-review | --schedule | --serve | --serve-only | --doctor]
uvicorn server:app --reload --host 0.0.0.0 --port 8000

# 검증(Windows에서 ci_gate.sh를 실행하려면 Git Bash / WSL 필요)
./scripts/ci_gate.sh
python -m pytest -m "not network"
python -m py_compile <changed_python_files>
cd apps/dsa-web && npm ci && npm run lint && npm run build
cd apps/dsa-desktop && npm install && npm run build
python scripts/check_ai_assets.py
```

## 4. 기본 워크플로

1. 작업 유형과 변경 경계(백엔드 / API / Web / Desktop / Workflow / Docs / AI 거버넌스)를 판단하고, 고위험 영역(설정 의미, API/Schema, 데이터 소스 fallback, 리포트 구조, 인증, 스케줄링, 릴리스, 데스크톱 시작 흐름)을 식별합니다.
2. 먼저 기존 구현, 설정, 테스트, 워크플로, 문서를 읽은 뒤 최소한의 변경을 합니다. 문서와 실제 코드가 충돌하면 실행 가능한 코드를 우선 신뢰합니다.
3. §5 검증 매트릭스에 따라 확인하고, §8 전달 구조에 따라 결과를 출력합니다.

## 5. 검증 매트릭스

| CI 작업명 | 출처 | 설명 | 차단 |
| --- | --- | --- | --- |
| `🔎 Change Detection` | `.github/workflows/ci.yml` | 경로 변경 감지 | 예 |
| `ai-governance` | `.github/workflows/ci.yml` | `python scripts/check_ai_assets.py` | 예 |
| `backend-tests (1/3)`..`(3/3)` | `.github/workflows/ci.yml` | 문법, flake8, 결정적 검사와 3분할 오프라인 pytest | 예(트리거 시) |
| `docs-contract-tests` | `.github/workflows/ci.yml` | PR이 문서/fixture 계약 자산만 변경할 때 docs/fixtures를 참조하는 테스트 파일 실행(3분할 백엔드 전체 테스트 대체) | 예(트리거 시) |
| `backend-gate` | `.github/workflows/ci.yml` | 사전 단계, 백엔드 분할 테스트, 문서 계약 테스트 게이트 집계 | 예 |
| `docker-build` | `.github/workflows/ci.yml` | Docker 빌드와 핵심 모듈 import smoke | 예(트리거 시) |
| `web-gate` | `.github/workflows/ci.yml` | `npm run lint` + `npm test` (Vitest) + `npm run build` + Playwright smoke(브라우저 캐시 포함) | 예(트리거 시) |
| `desktop-tests` | `.github/workflows/ci.yml` | `apps/dsa-desktop` 단위 테스트(`npm test`) | 예(트리거 시) |
| `site-gate` | `.github/workflows/ci.yml` | `apps/dsa-site` 문서 사이트 빌드와 계약 테스트 | 예(트리거 시) |
| `desktop-futu-package-windows` / `desktop-futu-package-macos` | `.github/workflows/ci.yml` | 데스크톱 Futu 패키징 검증 | 예(트리거 시) |
| `ci-gate` | `.github/workflows/ci.yml` | PR / `merge_group` / `main` 전체 흐름 게이트 결과 통합 집계 | 예 |
| `release` | `.github/workflows/release.yml` | 통합 원자적 릴리스 오케스트레이션(사전 Gate -> 네이티브 amd64/arm64 Docker manifest 병합 및 출처 증명 -> Windows/macOS 패키징 -> Release) | tag/수동 |
| `network-smoke` | `.github/workflows/network-smoke.yml` | `pytest -m network` + `scripts/test.sh quick` | 아니요 |
| `pr-review` | `.github/workflows/pr-review.yml` | 수동 트리거 읽기 전용 정적 검사 + AI 리뷰 | 아니요 |

변경 범위에 따라 로컬 검사를 실행합니다:
- Python 백엔드: `./scripts/ci_gate.sh`를 우선하며, 최소한 `python -m py_compile` + 가장 가까운 결정적 테스트를 실행합니다.
- Web / Desktop: Web은 `npm run lint && npm run build`를 실행합니다. Desktop은 먼저 Web을 빌드한 뒤 Electron을 빌드하며, 플랫폼 제약으로 검증하지 못한 항목은 명확히 적어야 합니다.
- API / Schema / 인증: 백엔드 검증 + 영향을 받는 클라이언트 빌드를 수행하고, 필드/세션 호환성 영향을 명확히 적습니다.
- AI 거버넌스와 문서: 거버넌스 자산 변경 시 `python scripts/check_ai_assets.py`를 실행해야 합니다. 순수 문서 변경은 명령과 파일명이 저장소와 일치하는지 확인해야 합니다.
- 네트워크 또는 서드파티 의존성: 먼저 오프라인/결정적 검사를 실행하고 timeout, retry, fallback 및 성능 저하 경로를 확인하며, 온라인 검증을 하지 않았다면 이유를 설명해야 합니다.

## 6. 안정성 가드레일

- 설정: 새 설정은 “설정하지 않아도 실행 가능하고, 설정하면 기능이 강화되는” 방식을 우선하며, 상호 배타적인 스위치를 겹쳐 쌓지 않습니다.
- 데이터 소스와 알림: 단일 데이터 소스나 단일 알림 채널의 실패가 전체 분석 주 흐름을 무너뜨려서는 안 됩니다(명시적으로 fail-fast를 요구한 경우 제외).
- 클라이언트 호환성: API / Schema / 인증 / 리포트 페이로드를 변경할 때는 필드 추가, 기존 필드 유지 또는 호환 계층 제공을 우선하며, Web과 Desktop을 함께 평가합니다.
- `EXTRACT_PROMPT`: `src/services/image_stock_extractor.py`의 `EXTRACT_PROMPT`를 수정하는 경우 PR 설명에 최신 prompt 전문을 첨부해야 합니다.
- 릴리스: 자동 tag는 기본적으로 opt-in입니다(commit title에 `#patch` / `#minor` / `#major`가 포함된 경우에만 트리거). 수동 tag는 반드시 annotated tag를 사용해야 합니다.

## 7. Issue / PR / Skill 워크플로

- 저장소 내장 skill: `.agents/skills/analyze-pr/SKILL.md`, `.agents/skills/analyze-issue/SKILL.md`, `.agents/skills/fix-issue/SKILL.md`. `.claude/skills/`에는 Claude Code 호환을 위해 동기화된 사본을 유지합니다.
- PR 생성/업데이트, PR 리뷰 또는 Issue 분석 전에는 반드시 먼저 기준선을 갱신해야 합니다: `git status --short`를 확인하고 `git fetch --all --prune`을 실행합니다. 작업 공간이 깨끗하고 현재 브랜치가 fast-forward 가능한 **경우에만** `git pull --ff-only`를 실행합니다. 그렇지 않으면 브랜치를 강제로 전환하거나 stash, reset, 로컬 상태 덮어쓰기를 해서는 안 되며, 이미 fetch한 원격 refs/PR head를 사용해 분석하고 로컬 HEAD와 원격 기준선을 기록합니다.
- 위의 안전한 fast-forward 동기화를 제외하고, 확인 없이 `git pull`, `git push`, `git tag`, `gh pr create/merge/close`를 실행해서는 안 됩니다.
- PR 리뷰는 `.agents/skills/analyze-pr/SKILL.md`를 따릅니다(파일 커버리지 장부 + 14개 차원 영향 범위 체크리스트 + 인과 사슬 + 설명과 diff 대조).
- **병합 차단 조건**(다음 경우로 한정; §0의 제품 빼기/필요성 평가는 메인테이너의 취사선택 제안이며 단독으로 강제 차단 사유가 되지 않음):
  - 정확성 또는 보안 문제
  - 차단형 CI 미통과
  - PR 설명과 실제 diff 사이에 실질적인 모순 존재
  - 되돌릴 수 없는 변경(영속화/설정 자동 재작성/외부 상태 기록/릴리스 정책)이 있으나 복구 경로를 설명하지 않음
  - 수렴되지 않은 계약 드리프트, 패치 덧대기 또는 검증 증거 왜곡이 반복적으로 발생

## 8. 기본 전달 구조

전달 결과는 사실과 영향에 직접 집중하며, 공허한 상투적 표현을 금지합니다:
- `무엇을 바꿨는가`(신규 파일 vs 수정된 기존 런타임 파일, `path:line` 포함)
- `동작 변화`(변경 전 vs 변경 후, 누가 체감하는가)
- `영향 범위`(설정/환경 변수, API/CLI, UI/Web/Desktop, 리포트/알림, CI/Docker 관련 여부)
- `검증 상황과 미검증 항목`
- `되돌릴 수 없는 변경`(영속화/설정 마이그레이션/외부 상태 기록이 있는 경우에만 복구 경로를 상세히 기술; 그렇지 않으면 “없음”으로 기재)
