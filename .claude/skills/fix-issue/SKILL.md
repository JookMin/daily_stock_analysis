---
name: fix-issue
description: Issue 분석 결론을 바탕으로 최소한의 수정을 구현하고, AGENTS.md 검증 매트릭스에 따라 검증을 수행한 뒤 동작 변화, 영향 범위, 검증 증거를 출력합니다. 사용자가 특정 Issue의 수정을 명시적으로 요청할 때 사용합니다.
---

# Fix Issue

규칙 원본: 저장소 루트 디렉터리 [`AGENTS.md`](../../../AGENTS.md)(강제 규칙은 §1, 검증 매트릭스는 §5, 기준선 동기화는 §7 참고).

## Step 1: 분석 기준선 확인 및 코드 동기화

1. 대화 맥락이나 `.reviews/issues/issue-<number>.md`에 이미 분석 결론이 있으면 재사용합니다. 없으면 먼저 `analyze-issue`에 따라 최소한의 근본 원인 및 영향 범위 분석을 보완합니다.
2. `AGENTS.md` §7에 따라 원격 기준선을 동기화합니다. 임의로 `stash`, `reset`을 하거나 사용자의 현재 브랜치를 전환하지 않으며, 브랜치 생성이 필요하면 먼저 확인합니다.

## Step 2: 최소 수정 구현

- 기존 모듈, 설정 진입점, 스크립트, 테스트를 우선 재사용하고 병렬 구현을 새로 만들지 않습니다.
- 기본 동작의 하위 호환성을 유지하고, fallback / fail-open을 깨뜨리지 않도록 합니다.
- 동일한 의미와 관련된 모든 진입점(CLI / API / Bot / Web / Desktop / Docs / Tests)을 확인하며, 국소 패치를 하지 않습니다.
- 사용자에게 보이는 기능, 설정 항목, CLI/API, 알림 또는 리포트 변경이 관련되면 `AGENTS.md` §1에 따라 `.env.example`과 관련 `docs/*.md`를 동기화합니다.

## Step 3: 변경 범위에 따른 검증

`AGENTS.md` §5 검증 매트릭스에 따라 해당 검사를 실행합니다:
- 백엔드: `./scripts/ci_gate.sh`를 우선하며(Windows는 Git Bash/WSL에서 실행 가능), 최소 요구 사항은 `python -m py_compile` + 가장 가까운 결정적 pytest입니다.
- Web: `cd apps/dsa-web && npm ci && npm run lint && npm run build`.
- Desktop: 먼저 Web을 빌드한 뒤 `apps/dsa-desktop`을 빌드합니다.
- 거버넌스 자산: `python scripts/check_ai_assets.py`.

실행할 수 없는 검사는 이유와 공백을 반드시 명확히 설명해야 합니다.

## Step 4: 전달 출력

`AGENTS.md` §8에 따라 전달 설명을 출력합니다(기본적으로 대화에 직접 출력; `.reviews/issues/issue-<number>.md`가 있으면 필요에 따라 추가 기록 가능):
- 무엇을 바꿨는가(수정한 기존 파일 `path:line` 포함)
- 동작 변화(변경 전 vs 변경 후)
- 영향 범위(설정/환경 변수, API/CLI, UI/Web/Desktop, 리포트/알림, 되돌릴 수 없는 변경)
- 검증 상황과 미검증 항목

## 사용자 확인이 필요한 동작

브랜치 전환/생성, `git commit`, `git push`, PR 생성, Issue에 답글 작성 또는 Issue 종료 전에는 반드시 사용자의 확인을 먼저 받아야 합니다.
