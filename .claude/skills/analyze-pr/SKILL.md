---
name: analyze-pr
description: daily_stock_analysis 저장소의 GitHub PR을 리뷰하여, 전체 diff를 바탕으로 배경과 결과, 함수 단위 변경, 변경 전후 동작, 14개 차원 영향 범위 체크리스트(환경 변수/설정/API/Web/데스크톱/리포트/알림 등), 설명과 구현의 차이, 문제 목록과 병합 판정을 출력합니다. 사용자가 PR 번호나 링크를 제공하며 분석, 리뷰, 병합 가능 여부 평가를 요청할 때 사용합니다.
---

# Analyze PR

규칙 원본: 저장소 루트 디렉터리 [`AGENTS.md`](../../../AGENTS.md)(기준선 동기화와 차단 기준은 §7 참고, 여기서는 원문을 반복하지 않음).

- 원칙: **검사는 엄격하게, 출력은 간결하게**. 내부적으로는 반드시 파일별·전 차원 검증을 하되, 외부에는 정보 밀도가 높은 사실만 제시하며 빈 표와 상투적 표현을 채워 넣지 않습니다.
- 출력 언어: 간결한 한국어. **기본적으로 대화에 직접 출력**하며, 사용자가 명시적으로 보관을 요청한 경우에만 `.reviews/prs/pr-<number>.md`에 기록합니다.

## 강제 제약

1. **모든 변경 파일을 반드시 다 읽어야 함**: 내부 파일별 확인(읽은 파일 수 == `changedFiles`) 전에는 병합 결론을 내려서는 안 됩니다.
2. **모든 결론에는 증거가 있어야 함**: `path:line`, diff 조각, 명령 출력 또는 CI 링크를 표기합니다. 증거가 없으면 “미확인”으로 적고 무엇이 부족한지 설명합니다.
3. **14개 차원 영향 범위를 모두 검증해야 함**: 출력 시에는 **해당하는** 차원만 펼치고, 해당하지 않는 항목은 한 줄로 합쳐 근거를 설명합니다(검사를 건너뛰어서는 안 됨).
4. **공허한 상투적 표현 금지**: 구체적인 트리거 조건과 대상 없이 「위험이 낮음」「영향은 통제 가능」「충분한 테스트 권장」「호환성 주의」「영향을 줄 수 있음」 같은 표현을 쓰거나, 되돌릴 수 없는 변경이 없는데 「롤백: 본 PR revert」라고 적어서는 안 됩니다.
5. **작업 트리를 오염시키지 않음**: `gh pr checkout`을 실행하지 않고, 현재 브랜치를 전환하지 않으며, 저장소 내부에 worktree를 만들지 않습니다. 전체 맥락을 봐야 하면 `git fetch origin pull/<n>/head:refs/remotes/pr/<n>` + `git show`를 사용합니다.

## 내부 검사 단계(모두 실행해야 하며, 장황한 출력으로 그대로 옮기지 않음)

1. **사실 수집**: `AGENTS.md` §7에 따라 기준선을 동기화한 후 PR 메타데이터, 전체 diff, 일반 코멘트, 인라인 review 스레드, CI 상태 및 연관 Issue를 가져옵니다:
   ```bash
   gh pr view <n> --repo ZhuLinsen/daily_stock_analysis --json number,title,body,author,baseRefName,headRefName,headRefOid,mergeable,isDraft,additions,deletions,changedFiles,closingIssuesReferences,commits
   gh pr diff <n> --repo ZhuLinsen/daily_stock_analysis --name-only
   gh pr diff <n> --repo ZhuLinsen/daily_stock_analysis
   gh pr view <n> --repo ZhuLinsen/daily_stock_analysis --comments
   gh api repos/ZhuLinsen/daily_stock_analysis/pulls/<n>/comments --paginate
   gh pr checks <n> --repo ZhuLinsen/daily_stock_analysis
   ```
   - diff가 너무 길면 파일별로 페이지를 나눠 가져옵니다: `gh api repos/ZhuLinsen/daily_stock_analysis/pulls/<n>/files --paginate`.
   - 실패한 CI가 있으면 먼저 `gh run view <run_id> --log-failed`를 보고, CI에 해당하는 SHA가 현재 `headRefOid`와 같은지 확인합니다.
2. **파일 커버리지 확인**: `changedFiles`의 모든 파일을 다 읽었는지 확인하고(lockfile/스냅샷 등 생성 파일은 “생성 파일”로 표기 가능), **신규 파일**과 **수정된 기존 런타임 파일**을 구분합니다.
3. **14개 차원 영향 범위 검색**(경로와 키워드로 항목별 판정):
   - `환경 변수 / 설정`: `src/config.py`, `config_registry.py`, `config_manager.py`, `.env.example`, `docker-compose*.yml`, `00-daily-analysis.yml` env 섹션, 또는 새로 추가된 `os.getenv`/`os.environ`
   - `Web 설정 페이지`: `settingsHelp.ts`, `components/settings/**`, `systemConfigI18n.ts`
   - `Web UI`: `apps/dsa-web/src/{pages,components}/**`(테스트 제외)
   - `API / Schema`: `api/**`, `src/schemas/**` 및 프론트엔드 `src/api/**`, `src/types/**` 소비자
   - `Desktop`: `apps/dsa-desktop/**`, `scripts/build-*`, `scripts/run-desktop.ps1`
   - `리포트 구조 / 렌더링`: `src/reports/**`, 리포트 템플릿, Markdown/차트 렌더링 컴포넌트
   - `알림`: `src/notification*.py`, `src/notification_sender/**`, `bot/**`
   - `Prompt / LLM`: `src/llm/**`, `src/agent/**`, prompt 상수, `EXTRACT_PROMPT`
   - `데이터 소스 / fallback`: `data_provider/**`
   - `저장소 / 영속화`: `src/storage.py`, `src/repositories/**`, ORM 모델, 마이그레이션 스크립트, 로컬 캐시 형식
   - `CLI / 스케줄링`: `main.py` 인자, `--schedule`
   - `의존성`: `requirements*.txt`, `apps/*/package.json`
   - `CI / Docker / 릴리스`: `.github/**`, `docker/**`, `scripts/**`
   - `문서`: `docs/**`, `README.md`, 중국어/영어 대조 문서
4. **인과 사슬과 동일 의미 조사**: 문제 현상 → 트리거 조건 → 근본 원인(`path:line`)을 검증합니다. 변경된 함수/설정 키/필드에 대해 `git grep`을 수행하여 CLI / API / Bot / Web / Desktop / Scheduler 중 커버되지 않은 동종 진입점을 찾아냅니다.
5. **필요성 및 빼기 평가(제품 취사선택 제안, 강제 차단 아님) + 주장 vs 사실 & 테스트 품질**:
   - `AGENTS.md` §0에 비추어 변경이 핵심 문제점에 집중하는지, 아니면 사용 빈도가 낮은 스위치, 병렬 진입점, 중복 템플릿을 덧붙이는지 평가합니다. 명백한 중복이 있으면 제안 항목에서 메인테이너에게 축소하거나 닫을 수 있음을 알리되, 정상적인 버그 수정과 결합도 낮은 실용적 개선을 잘못 막지 않도록 **주관적인 범위 판단만으로 병합 차단으로 판정하지 않습니다**.
   - PR 설명과 실제 diff를 대조합니다(주장했지만 이행되지 않은 부분 / 설명되지 않은 변경 표시). 테스트가 실제 위험 계층을 겨냥하는지(변경된 모듈을 mock 처리하지 않았는지), 인라인 review에서 제기된 반례를 커버하는지 확인합니다.

## 출력 형식(고정 5단, 간결하고 명확하게)

```markdown
# PR #<number> <title>

## 1. 결론
- **판정**: `병합 가능` / `수정 후 병합` / `병합 비권장` —— <핵심 이유 한 문장>
- **기준선과 CI**: `<base>@<sha7>` ← `<head>@<sha7>`(읽은 파일 N/N) | 충돌: 없음/있음 | CI: 전부 통과/실패(링크 첨부, SHA 일치 확인) | 로컬 동기화: <HEAD 설명>

## 2. 배경, 무엇을 바꿨는가 & 변경 전후
- **배경(어떤 문제를 해결하는가)**: <연관 Issue / 현상 / 트리거 조건 / 근본 원인 `path:line`>
- **신규 파일**: <개요>
- **수정된 기존 런타임 파일**: <함수/필드/설정 키 단위, `path:line` 포함>
- **변경 전 vs 변경 후**:
| 시나리오 / 입력 | 변경 전 동작 | 변경 후 동작 | 누가 체감하는가 |
|---|---|---|---|

## 3. 영향 범위(14개 차원 검증, 해당 항목만 펼침)
- **해당 차원**: 항목별로 구체적인 내용과 증거를 적습니다. 다음 세 유형에 해당하면 대응하는 세부 내역을 첨부해야 합니다:
  - **설정 / 환경 변수**: 키 이름 | 추가/변경/삭제 | 기본값 | 미설정 시 동작 | `.env.example` / docs / Web 설정 페이지 / Actions 동기화 여부
  - **API / Schema / CLI**: 인터페이스 또는 인자 변화 | Web / Desktop 소비자 동기화 여부
  - **UI / 리포트 / 알림의 시각적 변화**: 영향을 받는 페이지 또는 채널 | 스크린샷 또는 대체 시각 증거 상태(현재 Head 화면 확인 완료 / 링크만 있고 미확인 / 누락)
- **해당 없는 차원**: 나머지 N개 차원은 모두 해당 없음(근거: <diff 경로 범위와 키워드 검색 결과 없음>).

## 4. 문제 목록, 설명 차이 & 검증 증거
- **차단 항목 / 제안 항목**: `[차단|제안] path:line` — 트리거 조건 → 결과 → 수정 제안(없으면 “없음”으로 기재)
- **커버되지 않은 동일 의미 진입점 / 설명과 diff 차이**: <없음, 또는 항목별로 나열>
- **검증 증거**: CI 결과, 테스트가 실제 위험 계층을 커버하는지 여부, 로컬 추가 검증(있는 경우)

## 5. 되돌릴 수 없는 변경
- 데이터베이스/영속화 형식 변경, 런타임 설정 자동 재작성/마이그레이션, 외부 상태 기록(관심 종목/장부/알림), 또는 릴리스 정책 변화가 있는 경우에만 기존 데이터/설정 처리와 복구 경로를 펼쳐 설명합니다. 그렇지 않으면 `없음`만 적습니다.
```

> **리뷰 코멘트 초안**: 기본적으로 출력하지 않으며, 사용자가 “코멘트 초안을 달라”고 요청한 경우에만 끝에 첨부합니다.

## 출력 전 자체 점검

- [ ] 읽은 파일 수 == `changedFiles`
- [ ] 14개 차원 영향 범위를 모두 검증함(해당 항목은 세부 내역 있음, 해당 없는 항목은 근거 있음)
- [ ] 모든 문제에 `path:line`과 트리거 조건이 있으며, 전문에 금지된 상투적 표현이 없음
- [ ] CI에 해당하는 SHA == `headRefOid` 확인 완료

## 사용자 확인이 필요한 동작

코멘트 게시, Approve, Request changes, Merge, PR 종료 전에는 반드시 사용자의 확인을 먼저 받아야 합니다.
