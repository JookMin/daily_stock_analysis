<!--
For Korean contributors: 한국어로 바로 작성해 주세요.
For English contributors: please fill in English.
-->

## PR Type

- [ ] fix
- [ ] feat
- [ ] refactor
- [ ] docs
- [ ] chore
- [ ] test
- [ ] ci

## Background And Problem

현재 문제 현상, 트리거 조건, 연관 Issue(`Fixes #xxx` / `Refs #xxx`; Issue가 없으면 동기와 수용 기준을 작성)와 근본 원인 위치(`path:line`)를 설명해 주세요. 설정, 스위치 또는 독립 진입점을 새로 추가하는 경우 기존 기능을 그대로 재사용하거나 간소화할 수 없는 이유를 설명해 주세요.

## Scope Of Change

실제 `git diff`에 따라 변경 사항을 나열해 주세요(설명과 실제 diff가 불일치하지 않도록 **신규 파일**과 **수정된 기존 런타임 파일**을 구분):

- 전체 파일 수 / 변경 줄 수:
- 신규 파일:
- 수정된 기존 런타임 파일:
- 문서 업데이트(`docs/*`):

## Behavior Changes (Before vs After)

| 시나리오 / 입력 | 변경 전 동작 | 변경 후 동작 | 누가 체감하는가(설정/채널/페이지) |
|---|---|---|---|
|  |  |  |  |

## Config / API / UI Impact

- **환경 변수 / `.env` 설정 변경**(없으면 `없음`으로 작성; 있으면 키 이름, 기본값, 미설정 시 동작을 항목별로 나열하고 `.env.example` / docs / Web 설정 페이지 / Actions 동기화 상황을 확인):
- **API / Schema / CLI 변경**(없으면 `없음`으로 작성; 있으면 필드/인자 변화와 Web/Desktop 호환 상황을 작성):
- **서드파티 모델 / API 호환성 변경**(해당하는 경우 공식 출처 링크, 고정된 의존성 호환 범위, 기존 설정 재작성 여부를 첨부; 그렇지 않으면 `해당 없음`으로 작성):

## Verification Commands And Results

실제로 실행한 명령과 주요 결과를 붙여 넣고, 현재 Head CI와 일치하도록 유지해 주세요:

- 현재 Head CI: `ai-governance: pass/fail` | `backend-gate: pass/fail` | `docker-build: pass/fail/skipped` | `web-gate: pass/fail/skipped`(링크 첨부)
- 로컬 검증 명령과 결과(환경 차이가 있으면 명시):

## Visual Evidence (if applicable)

리포트 형식, 리포트 렌더링, 알림 카드 또는 Web/Desktop UI 화면을 수정한 경우 영향을 받는 페이지/리포트 스크린샷을 첨부해 주세요(변경 전후 차이가 있으면 전후 비교를 우선 첨부; 일회성 스크린샷을 저장소 파일로 커밋하지 마세요). 스크린샷이 불가능하면 이유와 재현 가능한 대체 증거(예: Playwright 명령과 Actions artifact 링크)를 작성해 주세요.

- 스크린샷 / 산출물 링크:

## Irreversible Changes And Recovery (if applicable)

**데이터베이스/영속화 형식 변경, 런타임 설정 자동 재작성/마이그레이션, 외부 시스템 상태 기록(관심 종목/장부/알림), 또는 릴리스 정책 변화**가 관련된 경우에만 기존 데이터/기존 설정의 처리 방법과 복구 방법을 작성해 주세요. 순수 코드 변경이면 바로 `없음`으로 작성합니다.

- 

## EXTRACT_PROMPT Change (if applicable)

`src/services/image_stock_extractor.py`의 `EXTRACT_PROMPT`를 수정한 경우 최신 prompt 전문을 붙여 넣어 주세요:

<details>
<summary>펼치기 / Expand: Full EXTRACT_PROMPT</summary>

```
(paste full prompt here)
```

</details>

## Checklist

- [ ] PR 설명이 실제 `git diff`와 완전히 일치함
- [ ] 동작 변화와 설정/API/UI/리포트/알림 영향 범위를 설명함
- [ ] 재현 가능한 검증 명령과 현재 Head CI 결과를 제공함
- [ ] 리포트/알림/Web UI를 수정한 경우 스크린샷 또는 재현 가능한 대체 시각 증거를 첨부했으며, 임시 스크린샷을 저장소에 커밋하지 않음
- [ ] 사용자에게 보이는 변경이 관련된 경우 관련 `docs/*.md`를 동기화함
