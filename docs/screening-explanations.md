# 종목 스크리닝 설명 계약

종목 스크리닝 후보는 `why_selected`, `why_now` 및 `explanation_quality`를 함께 반환합니다. 설명은 후보 정규화와 DSA 데이터 보강이 완료된 후 백엔드에서 생성되며, Web은 text, source 및 quality를 항목별로 표시합니다. 그룹 종합 품질은 요약으로만 사용하며 항목의 출처를 대체하지 않습니다. Web은 더 이상 `change_pct`, `amount` 또는 LLM 필드를 근거로 자체 추측하지 않습니다.

## 필드

각 explanation item에는 다음이 포함됩니다.

- `code`: 안정적인 사유 코드. 예: `selection_reason`, `top_factors`, `news`, `quote_change_pct`, `awaiting_evidence`.
- `text`: 사용자에게 보이는 설명.
- `source`: `screening`, `realtime_quote`, 뉴스 출처, 이벤트 출처 또는 `llm`.
- `quality`: `observed`, `inferred` 또는 `unknown`.
- `value`: 선택적 수치. 실제 `0`은 반드시 그대로 유지해야 합니다.

`explanation_quality.why_selected/why_now`는 `ok`, `partial` 또는 `unknown`으로 요약됩니다.

## Why Selected

결정적 로컬 설명은 screening reason과 현재 전략에서 실제로 점수 계산에 참여한 팩터를 우선 사용합니다. 가중치가 0이거나 설정되지 않은 팩터는 기본 `selection_reason`에 들어가지 않으며 "핵심 팩터"로 기록되지도 않습니다. 두 곳의 표시 순서는 모두 "팩터 점수 × 전략 가중치"의 실제 기여도에 따라 정렬됩니다. `risk_summary` / `risk_level`은 항상 독립된 리스크 표시에 유지되며, reason이 없을 때 `selection_reason`으로 승격되지 않습니다. 업종 태그도 단독으로 선정 근거를 대신하지 않습니다. reason과 검증 가능한 가중 팩터가 없으면 "현재 종목 스크리닝 후보 결과에 포함됨"(已进入当前选股候选结果)만 확인하며, LLM 정렬, 포트폴리오 제약 또는 후처리로 조정되었을 수 있는 최종 순위를 "결정적 스크리닝 순위"로 잘못 기록하지 않습니다. `post_analysis_summaries`에서 온 DSA/외부 analyzer 요약은 `post_analyzer:<name>` 출처를 유지하고 inferred로 표시되며, 로컬 observed로 위장하지 않습니다. 후보에 이미 명시적인 `reason` / `ranking_reason`이 있더라도 후분석 요약은 `post_analysis_summary`로 함께 반환됩니다. 중복 제거 식별자는 `(text, source, quality)`입니다. 같은 출처와 품질의 동일 문구는 한 번만 유지하고, 출처나 품질이 다르면 문구가 같아도 각각 유지합니다. 명시적 reason이 후분석 요약의 별칭일 뿐이라면 screening/observed 출처를 임의로 추가하지 않습니다. 순수 로컬 결정적 `scorecard` 요약은 observed를 유지하지만, scorecard가 `llm_confidence`, `llm_catalysts` 또는 `llm_risks`를 사용했다면 그 설명 품질은 inferred로 유지됩니다. LLM ranking의 `reason`과 `thesis`는 모두 정당한 독립 설명 진입점이며, thesis만 반환되더라도 llm/inferred로 유지됩니다. 두 내용이 다르면 모두 유지하고, 같으면 위의 식별자로 중복을 제거합니다. raw 래퍼 객체를 정규화할 때는 응답 필드를 먼저 병합한 뒤 scorecard가 외부 LLM 입력을 사용했는지 판단합니다. LLM이 설정되지 않았거나, 타임아웃되었거나, 유효하지 않은 구조를 반환하더라도 후보는 최소한 선정 결과 설명을 반환하며, LLM은 로컬 설명의 전제 조건이 아닙니다.

후분석기가 요약을 생략하거나 `null` 또는 공백 요약을 반환할 때, `post_analysis_status`가 `completed`이고 `post_analysis_score_deltas`가 유한한 0이 아닌 수치라면 Why Selected는 `post_analysis_score_delta` 항목을 반환하여 분석기가 완료되었다는 점, 점수 조정값 및 요약이 제공되지 않았다는 점을 설명합니다. `value`는 부호가 있는 점수 차이를 유지하고, 출처는 여전히 `post_analyzer:<name>`이며, 품질은 해당 분석기 요약의 규칙을 따릅니다. 이 항목은 점수 영향만 설명하며 점수 조정 근거를 추측하지 않습니다. 요약이 있으면 요약 항목을 그대로 사용하고 점수 조정 설명을 중복 추가하지 않습니다. 실패, 건너뜀, 점수 차이 0 또는 유효한 점수 차이가 없는 경우에는 이런 항목을 생성하지 않습니다. 정규화, 서비스 응답 및 이력 저장은 상태, 점수 차이 및 생성된 설명을 유지하며, 원래의 점수 계산과 재정렬 동작은 변경하지 않습니다.

## Why Now

시점 설명은 출처가 있는 근거만 사용합니다. DSA 뉴스, 이벤트, 그리고 `dsa_context.quote`에 명확히 존재하는 실시간 시세 필드입니다. 뉴스와 이벤트는 모두 파싱 가능한 `published_date`를 가져야 하며, 발행 시각이 최근 30일 이내여야 합니다. 파싱은 SearchService가 이미 지원하는 ISO, RFC 2822, 중국어 날짜, Unix timestamp 및 상대 날짜 형식을 재사용합니다. 날짜가 없거나 만료된 뉴스/이벤트는 observed로 표시되지 않으며, 이미 보강된 후보 컨텍스트를 재사용하고 다시 검색하지 않는 경로도 마찬가지입니다. 후보 최상위의 `change_pct=0` 또는 `amount=0`만으로는 데이터가 실제로 존재한다는 것을 증명할 수 없습니다. 구 데이터 소스는 0으로 누락을 나타낼 수 있기 때문입니다. quote provenance가 없으면 `awaiting_evidence`를 반환하며, "현재 등락률 0%"로 기록하지 않습니다.

`dsa_context.quote.change_pct`가 명확히 존재하고 `0`이면 정당한 보합 데이터이므로 `value=0`과 `quality=observed`를 반환합니다. LLM catalyst는 `inferred` 보충으로 사용할 수 있지만 관측된 사실로 위장할 수는 없습니다.
quote에 `is_stale`/`price_stale`이 표시되어 있거나 품질이 partial/unavailable/stale/missing/fetch_failed이면, 그 수치는 Why Now observed에 포함되지 않습니다. 다른 신선한 근거가 없으면 `awaiting_evidence`를 반환합니다.

## 현재 단계 경계

이 단계에서는 API explanation과 Web 표시만 완료합니다. Issue #2282의 전략 metadata 확충, 결과 행 action, run history diff, export/backtest 등은 여전히 이후 범위입니다.

## 롤백

explanation 생성, Web 필드/카드 및 해당 테스트를 제거하면 롤백됩니다. 기존 후보 필드와 screening 정렬 흐름은 호환성을 유지합니다.

## 브라우저 인수 테스트

`cd apps/dsa-web && npx playwright test --config playwright.fixture.config.ts`는 고정 API fixture를 사용해 실제 페이지를 렌더링하며, 백엔드 서비스나 키에 의존하지 않습니다. CI의 `web-gate`는 Chromium을 설치하고 인수 테스트를 실행한 뒤 스크린샷을 `web-ui-evidence-<head SHA>` artifact(30일 보관)로 업로드하며, 스크린샷은 저장소에 커밋하지 않습니다. 이 인수 테스트는 페이지 상호작용과 표시를 검증할 뿐, 실시간 provider/LLM 가용성을 의미하지는 않습니다.

## 구버전 이력 호환

구버전에서 저장된 실행 기록을 열거나 자동 복원할 때, 후보에 `why_selected`가 없지만 `reason`, `llm_thesis` 또는 후분석 요약이 남아 있으면 Web은 설명 카드에 서로 다른 "과거 요약(출처 미기록)"(历史摘要（来源未记录）)을 모두 유지하며, 출처는 `legacy_result`, 품질은 `unknown`입니다. 현재 전략 가중치로 과거 팩터를 다시 해석하지 않으며, 과거 시세나 최상위 자리 표시 0을 현재 observed 근거로 취급하지 않습니다. 기존 explanation 배열이 있으면 우선 사용하며, 호환 표시는 데이터베이스에 다시 쓰거나 이력 레코드를 수정하지 않습니다.

## 인수 매트릭스

- 수락되는 ranker 응답: reason-only, thesis-only, reason+thesis, 동일 문구 reason/thesis, risk-only.
- 정규화: plain Pick, raw 래퍼 필드, 반복 정규화 후에도 provenance가 일관됨.
- 후분석: 명시적 reason과 각 analyzer가 공존합니다. 실제 scorecard, DSA 및 external_http가 점수를 조정하고 재정렬한 후에도 순위 사유와 완료된 analyzer 요약이 각각 유지됩니다. external_http가 요약 없이 양/음의 점수 조정 및 재정렬을 한 경우 일반 출처 설명을 유지하며, 서비스 응답과 이력 레코드가 일치합니다. 동일 문구라도 출처가 다르면 inferred가 손실되지 않습니다. 로컬 scorecard와 LLM 입력을 사용한 scorecard는 각각 분류됩니다.
- 전송/저장: 동기 screen, 비동기 task, history의 프런트엔드 매핑이 항목을 유지합니다. screen 저장과 history_detail 읽기가 항목별로 일치합니다.
- 페이지: 혼합 출처는 항목별로 표시되며, 종합 partial이 개별 observed/inferred를 덮어쓰지 않습니다. 과거 이력의 출처는 unknown이며, 실제 0과 결측값은 구분됩니다.

### 사전 보강 근거 새로고침

순위 이후 보강과 Why Now는 동일한 가용성 판단을 사용합니다. 뉴스와 이벤트는 출처와 비어 있지 않은 제목/요약이 있어야 하며, 발행 시각이 30일 윈도 안에 있어야 합니다. 두 종류의 캐시가 모두 사용 가능할 때만 보강을 건너뜁니다. 만료되었거나, 날짜가 없거나, 출처/본문이 없는 한 종류만 별도로 새로고침하며, 다른 종류의 유효한 캐시와 기존 시세/펀더멘털은 계속 재사용합니다. 새로고침이 실패하면 강등 경고를 유지하며 과거 뉴스를 observed로 승격하지 않습니다. 후보 수 상한과 기존 검색 타임아웃은 변경되지 않습니다.

제목과 요약은 각각 앞뒤 공백을 제거한 뒤 값을 취하며, 제목이 없거나 공백만 있으면 유효한 요약을 사용합니다. 캐시 판단과 Why Now 표시는 같은 본문 값을 재사용하여, 공백 제목이 요약을 가려 불필요한 새로고침을 트리거하는 것을 방지합니다.

회귀 검증은 실제 `screen()` 진입점, 검색 응답 정규화 및 `history_detail()` 읽기를 다룹니다. 최상위 또는 컨텍스트에 있는 만료/무날짜 뉴스와 이벤트는 해당 종류만 새로고침을 트리거하며, 새 근거는 observed로 응답과 이력에 기록됩니다. 두 종류의 캐시가 모두 유효하면 보강을 건너뛰고 기존 경고를 유지합니다.

### 사유 없는 모델 정렬

성공적으로 수락된 LLM 정렬 결과가 reason/thesis를 생략하더라도(risk만 있거나 code만 있는 정당한 응답 포함), llm/inferred로 "모델이 정렬에 참여함(선정 사유 미제공)"(模型已参与排序（未提供入选理由）)을 표시하며, 전체 Why Selected는 partial입니다. 실제 0점도 모델 입력으로 간주합니다. 리스크 텍스트는 리스크 영역에만 유지되며, 실패 후 폴백한 순수 팩터 결과에는 모델 참여 항목을 추가하지 않습니다.

회귀 검증은 두 후보의 실제 재정렬을 사용하여 기본 점수, 0점 및 risk-only 응답을 다룹니다. 재정렬 후 각 후보의 로컬 가중 팩터는 observed를 유지하고, 모델 참여 항목은 inferred를 유지하며, 반복 정규화 후에도 종합 품질은 partial입니다.

### 브라우저 테스트 진입점 격리

`npm run test:smoke`는 기본 `playwright.config.ts`를 사용하며 `e2e/fixtures/`를 명시적으로 제외합니다. `DSA_WEB_SMOKE_PASSWORD`가 설정되지 않으면 로그인이 필요한 smoke를 계속 건너뛰며, 백엔드/Web 서비스를 시작하지 않습니다. 종목 스크리닝의 5개 API mock fixture는 `npx playwright test --config playwright.fixture.config.ts`로만 실행되며, 이 설정은 Web 서비스를 독립적으로 시작하고 비밀번호나 백엔드가 필요하지 않습니다. CI는 비밀번호 없는 기본 진입점과 전용 fixture 진입점을 모두 실행하여, 전용 설정만 통과해 기본 진입점의 회귀가 가려지는 일을 방지합니다.
