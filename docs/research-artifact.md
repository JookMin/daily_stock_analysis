# ResearchArtifact 구조화 리서치 산출물

`ResearchArtifact`는 리포트의 구조화 버전으로, 이후 Dashboard, 개별 종목 리서치 페이지, 모니터링 센터, 관심 종목 및 Copilot이 같은 리서치 결론을 재사용하기 위한 것입니다.

## 목표

첫 버전은 세 가지 문제를 해결합니다.

- 리포트 결론을 Markdown에만 의존하지 않고 `thesis`로 축적합니다.
- 모든 구조화 리포트는 `invalidation_conditions`를 반드시 포함하여 언제 결론을 뒤집거나 재평가해야 하는지 명확히 합니다.
- 근거 항목은 일괄적으로 `freshness`와 `quality_level`을 포함하여, 페이지에서 데이터의 신선도와 신뢰도를 표시할 수 있게 합니다.

## 필드

최상위 구조:

- `schema_version`: `research-artifact-v1`로 고정.
- `artifact_id`: 안정적인 산출물 id. `report:<source_report_id>`를 우선 사용하며, 아직 저장되지 않았을 때는 일괄 분석에서 여러 종목이 query id를 공유해 충돌하는 것을 피하기 위해 `report:<stock_code>:<query_id>`를 사용합니다. query id가 없으면 `report:<stock_code>`로 폴백합니다.
- `source_report_id`: 과거 리포트의 기본 키.
- `source_query_id`: 분석 작업의 query id.
- `created_at`: 리포트 생성 시각.
- `subject`: 대상 종목.
- `thesis`: 구조화된 관점.
- `evidence`: 근거 목록.
- `invalidation_conditions`: 무효화 조건, 최소 1개.
- `next_actions`: 다음 단계 동작.
- `data_quality`: 입력 품질 요약.
- `metadata`: 민감도가 낮은 확장 필드.

## Thesis

`thesis`에는 다음이 포함됩니다.

- `direction`: `bullish` / `bearish` / `neutral` / `unknown`.
- `summary`: 핵심 관점.
- `confidence`: 심리 점수에서 환산한 신뢰도.
- `score`: 원본 심리 점수.
- `action` / `action_label`: 구조화된 권장 동작.
- `reasons`: 근거 이유.
- `risks`: 주요 리스크.

## Evidence

`evidence`에는 다음이 포함됩니다.

- `source_type`: 예: `analysis_context`, `news`, `fundamental`, `market_structure`.
- `freshness`: `fresh` / `stale` / `unknown`.
- `quality_level`: `good` / `usable` / `limited` / `poor` / `unknown`.
- `source`, `as_of`, `url`, `metadata` 등 민감도가 낮은 확장 필드.

시간 및 신선도 경계:

- `as_of`는 명시적인 `provider_timestamp`에서만 가져오며 상위 시간대를 유지합니다. 리포트 생성 시각이나 수집 시각으로 시세 관측 시각을 대체하지 않습니다.
- `metadata.context_timestamp`는 context block의 원래 시간 의미를 유지하고, `metadata.fetched_at`은 수집 시각을 별도로 기록합니다. 둘 다 데이터가 최신임을 증명하지는 않습니다.
- 상위에서 `stale`을 명시하면 `stale`을 유지합니다. `available`, `fallback`, `partial`, `estimated` 또는 `ok`만 있을 때는 freshness가 `unknown`이며, 품질 상태는 기존 로직대로 계산합니다. 통일된 TTL은 없으며, 주식 거래일 규칙을 24/7 시장에 적용하지도 않습니다.
- 시간 필드가 없는 기존 리포트와도 계속 호환됩니다. 현재 어댑터는 읽는 시점의 시계를 기준으로 과거 근거를 다시 판단하지 않으며, 전체 근거 스냅샷을 고정하지도 않습니다.

첫 버전 어댑터는 `analysis_context_pack_overview.blocks`, 뉴스 요약, 재무제표, 배당 및 시장 구조에서 근거를 추출합니다.

## Invalidation

모든 `ResearchArtifact`는 최소 1개의 `invalidation_conditions`를 포함해야 합니다.

첫 버전의 기본 출처:

- `strategy.stop_loss`에서 가격 무효화 조건을 생성합니다.
- `strategy.take_profit`에서 익절 재검토 조건을 생성합니다.
- 데이터 품질 제한에서 `data_quality` 무효화 조건을 생성합니다.
- 뉴스 누락 공시에서 `evidence` 무효화 조건을 생성합니다.
- 명시적인 조건이 없으면 `manual:thesis_reassessment` 대체 재검토 조건을 생성합니다.

## 호환 경계

`AnalysisReport`에 선택적 필드가 추가되었습니다.

```text
structured_report?: ResearchArtifact | null
```

기존 리포트는 이 필드를 계속 반환하지 않아도 됩니다. Web 타입과 백엔드 schema 모두 선택적 필드로 처리합니다.

현재 Stock Profile API는 과거 상세에서 이 산출물을 동적으로 구성합니다. 리포트 생성 시 전체 `structured_report`를 고정하고 저장하는 것은 여전히 이후 범위입니다.

## 구현 진입점

백엔드:

- Schema: `api/v1/schemas/research_artifact.py`
- Helper: `src/services/research_artifact_service.py`
- 테스트: `tests/test_research_artifact_service.py`

Web:

- 타입: `apps/dsa-web/src/types/researchArtifact.ts`
- `AnalysisReport.structuredReport`: 선택적 사용 진입점

## 이후 연동

1. 리포트 생성 체인이 저장 시 `structured_report`를 기록합니다.
2. 개별 종목 리서치 페이지가 `thesis`, `evidence` 및 `invalidation_conditions`를 직접 읽습니다.
3. 모니터링 센터가 무효화 조건을 편집 가능한 규칙으로 변환합니다.
4. Dashboard의 What Changed가 두 `ResearchArtifact`의 thesis와 evidence 차이를 비교할 수 있습니다.
