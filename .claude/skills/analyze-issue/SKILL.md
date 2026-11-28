---
name: analyze-issue
description: daily_stock_analysis 저장소의 GitHub Issue를 분석하여 버전 기준선, 진위 여부, 근본 원인 위치, 영향 범위, 저장소 책임 경계를 확인하고 우선순위와 처리 제안을 제시합니다. 사용자가 Issue 번호나 링크를 제공하며 분석을 요청할 때 사용합니다.
---

# Analyze Issue

규칙 원본: 저장소 루트 디렉터리 [`AGENTS.md`](../../../AGENTS.md)(기준선 동기화 규칙은 §7 참고).

- 출력 언어: 간결한 한국어.
- 산출물 정책: **기본적으로 대화에 직접 출력**합니다. 사용자가 명시적으로 보관을 요청한 경우에만 `.reviews/issues/issue-<number>.md`에 기록합니다.

## Step 1: 기준선 동기화 및 Issue 가져오기

`AGENTS.md` §7에 따라 원격 기준선을 동기화하고 로컬 HEAD와 원격 기준선을 기록한 다음, 다음을 실행합니다:

```bash
gh issue view <number> --repo ZhuLinsen/daily_stock_analysis
gh issue view <number> --repo ZhuLinsen/daily_stock_analysis --comments
```

bug인 경우 버전/commit hash, 실행 환경, 재현 단계, 오류 로그가 제공되었는지 확인합니다.

## Step 2: 코드 증거 검증

- 관련 소스 코드, 설정, 테스트, 워크플로, 문서를 읽어야 하며, issue 설명만으로 바로 결론을 내리지 않습니다.
- 4가지 핵심 질문에 답합니다: 버전이 명확한가, 문제가 실제로 검증 가능한가, 저장소 책임 경계에 속하는가, 즉시 처리할 가치가 있는가.
- 구분합니다: 실제 코드 bug / 설정 또는 환경 문제 / 사용 방식 문제 / 외부 데이터 소스 또는 서드파티 의존성 문제 / 메인 브랜치에서 이미 수정됨.
- 영향을 받는 모듈과 실행 경로(로컬 CLI / Docker / GitHub Actions / API / Web / Desktop)를 명확히 조사합니다.

## Step 3: 출력 형식

```markdown
# Issue #<number> Analysis

## 1. 결론 요약
- 버전 기준선: 최신 / 최신 아님 / 미제공
- 결론: 성립 / 부분 성립 / 불성립
- 분류: bug / feature / docs / question / external
- 우선순위: P0 / P1 / P2 / P3 | 난이도: easy / medium / hard
- 제안 조치: 즉시 수정 / 일정 잡아 수정 / 문서 명확화 / 종료

## 2. 증거와 근본 원인
- 코드 동기화 기준선:
- 핵심 Issue 정보:
- 소스 코드 / 설정 / 워크플로 증거(`path:line`):
- 근본 원인 또는 주요 판단 근거:

## 3. 영향 범위
- 영향을 받는 모듈과 기존 런타임 파일:
- 영향을 받는 실행 경로(로컬 / Docker / GitHub Actions / API / Web / Desktop):
- 설정/환경 변수, UI/Web, 리포트 구조, 알림 또는 영속화 변경 관련 여부:

## 4. 처리 제안
- 수정 방안 / 명확화 요점 / 종료 사유:
- 이후 PR을 제출한다면 제목은 `AGENTS.md` §1.1(`<type>: <변경 내용>`, 도구 접두사 없음)을 따를 것을 권장합니다.

## 5. 되돌릴 수 없는 변경(수정 계획이 있는 경우)
- 수정이 데이터베이스/설정 마이그레이션/외부 상태 기록과 관련될 때만 설명합니다. 그렇지 않으면 “없음”으로 기재합니다.

## 6. 제안 답변 초안
<Issue에 바로 답글로 달 수 있는 간결한 한국어 내용>
```

## 사용자 확인이 필요한 동작

라벨 추가/수정, 코멘트 작성, Issue 종료, 코드 수정 작성 시작 전에는 반드시 사용자에게 먼저 물어봐야 합니다.
