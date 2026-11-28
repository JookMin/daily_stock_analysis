# 데이터 센터

Web 데이터 센터는 `/data`에 위치하며, 데이터 소스 기능, 데이터셋 품질 및 런타임 우선순위를 읽기 전용으로 확인하는 데 사용됩니다. 페이지는 `GET /api/v1/data/overview`만 사용하며, 시스템 설정 원본 값을 읽거나 screening, provider 또는 설정 프로브를 자체적으로 조합하지 않습니다.

## 페이지 내용

- Provider 기능: 카드에 실행 상태와 `dataset_markets`가 제공하는 정확한 데이터셋/시장 지원 관계를 표시합니다. 페이지 상단에는 설정된 Provider 수를 요약하며, 카드에 enabled/configured 플래그를 따로 표시하지 않습니다.
- 데이터셋 품질: `ok`, `degraded`, `partial`, `unconfigured`, `unavailable`, `unknown`, `stale` 및 현재 출처, 최근 성공 시각과 마스킹된 진단 정보.
- 라우팅 우선순위: 각 실행 시나리오의 provider 순서와 그 설정 출처.
- Overview warnings: 인터페이스가 주의가 필요하다고 판단하지만 다른 블록의 표시를 막아서는 안 되는 경고 코드.

## 상태 경계

- 페이지는 "알려진 provider 이름"을 근거로 콜드 스타트 상태를 `ok`로 추론하지 않으며, 백엔드가 `unknown`을 반환하면 그대로 표시합니다.
- 페이지는 Provider의 `markets`와 `datasets`의 데카르트 곱을 계산하지 않으며, 정확한 지원 범위는 `dataset_markets`를 기준으로 합니다.
- 다중 시장 데이터셋이 서로 다른 provider를 사용할 경우 최상위 `source`가 비어 있는 것은 정상입니다. 페이지는 `coverage.markets`를 읽어 시장별 실제 출처를 표시하며, `--`로 표시하지 않습니다.
- Overview 요청이 실패하면 페이지 전체에 재시도 가능한 오류를 표시하며, 인터페이스는 성공했지만 provider/dataset가 모두 비어 있으면 empty 상태를 표시합니다.
- 개별 provider 또는 dataset의 `partial`, `unknown`, `stale`, `unavailable`은 해당 항목에만 영향을 주며, 나머지 항목은 계속 표시됩니다.

## 보안 경계

이 페이지는 `/api/v1/system/config`를 호출하지 않으며, API Key, Token, Cookie 또는 원본 환경 변수를 표시하지 않습니다. 설정을 수정해야 할 때는 Settings로만 이동하며, 기존 설정 마스킹 및 권한 경계가 처리를 담당합니다.

## 검증 및 롤백

프런트엔드 테스트는 `DataCapabilityOverviewResponse`와 동일한 형태의 payload를 사용하여 success, cold-start unknown, warning, empty, error 및 retry를 다룹니다. 페이지를 롤백할 때는 `/data` 라우트, 내비게이션, API/type, 페이지 및 문서를 제거하면 되며, 백엔드 capability 계약에는 영향이 없습니다.

## 브라우저 인수 테스트

`cd apps/dsa-web && npx playwright test --config playwright.fixture.config.ts`는 고정 API fixture를 사용해 실제 페이지를 렌더링하며, 백엔드 서비스나 키에 의존하지 않습니다. CI의 `web-gate`는 Chromium을 설치하고 인수 테스트를 실행한 뒤 스크린샷을 `web-ui-evidence-<head SHA>` artifact(30일 보관)로 업로드하며, 스크린샷은 저장소에 커밋하지 않습니다. 이 인수 테스트는 페이지 상호작용과 표시를 검증할 뿐, 실시간 provider/LLM 가용성을 의미하지는 않습니다.

데스크톱 내비게이션은 짧은 창에서 링크 목록만 스크롤되며, 테마, 언어 및 로그아웃 컨트롤은 보이는 영역에 유지됩니다. 테마 메뉴는 스크롤 클리핑 컨테이너에 들어가지 않습니다. 브라우저 인수 테스트에는 1280×720, 인증과 종목 스크리닝이 모두 활성화된 상태에서의 설정/로그아웃 접근성, 테마 메뉴 및 로그아웃 취소가 포함됩니다.
