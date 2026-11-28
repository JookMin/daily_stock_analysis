# DSA 내부 팩터 계약(#1902 P0)

이 파일은 DSA 내부 팩터 계약의 첫 버전을 정의합니다. 백엔드 schema와 직렬화만 포함하며, 영구 저장, API, Agent/DecisionSignal 및 프런트엔드 변경은 포함하지 않습니다. 계약은 순수하게 새로 추가된 구조이며, 기존 종목 스크리닝, API, 백테스트 및 DecisionSignal 동작에는 영향을 주지 않습니다.

## 버전

- 계약 버전(`FACTOR_CONTRACT_VERSION`): `1.0`. schema 구조가 바뀔 때 올립니다.
- 팩터 세트 버전(`FACTOR_SET_VERSION`): `1.0`. 9개 팩터 목록이나 어느 한 팩터의 계산 방식이 바뀔 때 올립니다.

두 버전은 각각 독립적으로 올리며, 매 스냅샷과 실행에 함께 기록되어 사후 평가가 모르는 사이에 서로 다른 팩터 세트를 섞는 것을 방지합니다.

## 팩터 목록

팩터 정의는 `src/services/screening/factor_mapping.py`의 `factor_definitions()`를, 계산은 `src/services/screening/scorer.py`를 참고하세요. 테스트 `test_factor_definitions_cover_all_scorer_factors`는 목록이 `factor_score_columns()`와 일치함을 보장하며, 팩터 목록이 바뀌면 테스트가 실패하여 계약 버전 업그레이드를 강제합니다.

| `factor_id` | 점수 열 | 분류 | 단위 | 윈도 |
|---|---|---|---|---|
| `value` | `factor_value_score` | valuation | `score_0_100` | — |
| `liquidity` | `factor_liquidity_score` | liquidity | `score_0_100` | — |
| `momentum` | `factor_momentum_score` | technical | `score_0_100` | `60d` |
| `reversal` | `factor_reversal_score` | technical | `score_0_100` | `60d` |
| `activity` | `factor_activity_score` | technical | `score_0_100` | — |
| `stability` | `factor_stability_score` | technical | `score_0_100` | `20d` |
| `size` | `factor_size_score` | liquidity | `score_0_100` | — |
| `theme_heat` | `factor_theme_heat_score` | theme | `score_0_100` | — |
| `topic_alignment` | `factor_topic_alignment_score` | theme | `score_0_100` | — |

모든 점수는 0–100 부동소수점이며, 소수점 4자리까지 유지합니다(`compute_screen_scores`의 `series.round(4)`).

## 타입

구현은 `src/schemas/factor_contract.py`를 참고하세요(Pydantic과 표준 라이브러리만 사용하며, pandas, screening 또는 services에 의존하지 않음).

### `FactorDefinition`

단일 팩터의 식별자와 계산 출처이며, 개별 종목 데이터는 포함하지 않습니다.

| 필드 | 타입 | 설명 |
|---|---|---|
| `factor_id` | 9개 id의 `Literal` | 닫힌 집합이며, 확장하려면 계약 업그레이드가 필요 |
| `name` | `str` | 표시 이름, 예: `Value` |
| `category` | `FactorCategory` | `valuation` / `liquidity` / `technical` / `theme`, 설명용 메타데이터일 뿐 점수에 영향을 주지 않음 |
| `unit` | `str` | 현재 모두 `score_0_100` |
| `definition` | `str` | scorer 구현에서 가져온 한 문장짜리 계산 설명 |
| `version` | `str` | 단일 팩터 정의 버전, 기본값 `"1"` |
| `source` | `str` | `screening.scorer:<점수 열>` |
| `window` | `str \| None` | 룩백 윈도(예: `60d`), 고정 윈도가 없으면 `None` |
| `params` | `dict[str, float]` | 정적 정의의 파라미터 오버라이드. 비어 있으면 오버라이드가 기록되지 않았다는 뜻이며, 실제 전략이 점수 파라미터를 오버라이드하지 않았다는 뜻은 아님(아래 주석 참고) |
| `factor_set_version` | `str` | `FACTOR_SET_VERSION` |

> **주의:** `factor_definitions()`는 현재 정적 정의를 반환하며(`src/services/screening/factor_mapping.py` 참고), `params`의 기본값은 `{}`입니다. `params={}`는 정적 정의에 파라미터 오버라이드가 기록되지 않았다는 의미일 뿐, 실제 전략이 점수 파라미터를 오버라이드하지 않았다는 의미는 아닙니다. 실제 파라미터 추적(이번 실행에서 실제로 적용된 점수 파라미터)은 P1 연결 시 보완해야 합니다.

### `FactorDataQuality`

단일 관측의 데이터 품질입니다.

| 필드 | 타입 | 설명 |
|---|---|---|
| `coverage` | `float \| None` | 0.0–1.0. 알 수 없으면 `None`이며, 절대 꾸며 내지 않음 |
| `missing_rate` | `float \| None` | 0.0–1.0. 알 수 없으면 `None` |
| `status` | `FactorFieldStatus` | `available` / `missing` / `partial` / `fallback` / `stale` |
| `degradation_reason` | `str \| None` | 강등 원인. 문제가 없으면 `None` |
| `limitations` / `warnings` | `list[str]` | 민감도가 낮은 자유 텍스트만 허용 |

### `CandidateFactorScore`

한 번의 실행에서 한 후보 종목의 한 팩터 값으로, `Pick.factor_scores`의 한 항목을 타입화한 대체입니다.

| 필드 | 타입 | 설명 |
|---|---|---|
| `factor_id` | `str` | 자유 문자열. 관측은 scorer 드리프트를 견뎌야 함 |
| `value` | `float` | 0–100 닫힌 구간. 유한하지 않은 값은 거부 |
| `weight` | `float \| None` | `ScreenResult.effective_factor_weights`의 유효 가중치. `None`은 가중되지 않음, `0.0`은 명시적 비활성화를 의미하며 둘은 같지 않음 |
| `quality` | `FactorDataQuality` | 기본적으로 문제 없음. `coverage` / `missing_rate`는 `Pick` 계층에서 항상 `None`(아래 참고) |
| `computed_at` | `datetime` | UTC |

### `FactorSnapshot`

한 번의 실행에서 한 후보 종목의 모든 팩터 점수입니다.

| 필드 | 타입 | 설명 |
|---|---|---|
| `contract_version` | `Literal["1.0"]` | `FACTOR_CONTRACT_VERSION`, 변경 불가 |
| `candidate_pool_run_id` | `str` | `ScreenResult.run_id`, 비어 있으면 안 됨 |
| `code` / `name` | `str` / `str \| None` | `Pick.code` / `Pick.name`. `code`는 비어 있으면 안 됨 |
| `rank` | `int \| None` | 후보 풀 내 후보 종목의 전체 순위로, `Pick.rank`(1부터 시작)에서 가져옴. 알 수 없으면 `None`이며, 절대 0이 아님 |
| `factor_set_version` | `str` | `FACTOR_SET_VERSION` |
| `scores` | `dict[str, CandidateFactorScore]` | `factor_id`로 인덱싱. `Pick.factor_scores`에 존재하는 팩터만 포함. 키는 항목의 `factor_id`와 일치해야 하며, 제자리 쓰기(`scores[key] = ...`)도 키와 `factor_id`가 일치하지 않는 항목을 거부 |
| `screen_score` | `float \| None` | `Pick.screen_score`, 읽기 전용 추적 필드. 유한하지 않은 값은 거부 |
| `quality` | `FactorDataQuality` | 집계 품질: `coverage` = 존재하는 알려진 팩터 수 / 9 |
| `source` | `str` | `screening.pipeline` |
| `computed_at` | `datetime` | UTC |

### `CandidatePoolRun`

실행 봉투: `ScreenResult` 헤더 필드의 타입화된 뷰입니다. P0에서는 영구 저장하지 않으며, 영구 저장은 P1에 속합니다.

필드: `contract_version`, `run_id`(비어 있으면 안 됨), `strategy`, `strategy_version`, `strategy_category`, `market`, `factor_set_version`, `effective_factor_weights`(명시적 `0.0` 포함하여 그대로 복사, 유한하지 않은 값은 거부), `candidate_count`, `snapshot_count`, `after_filter_count`(세 값 모두 `>= 0`), `snapshot_source`, `source_errors`, `degradation`, `ranking_mode`, `created_at`.

## 폐쇄성 약속

- `metadata` 만능 필드를 도입하지 않습니다. 계약은 닫혀 있고 버전이 관리되므로, 새로운 내용은 버전 업그레이드와 함께 추가해야 합니다. 향후 P2/P3에서 정말 필요하다면 하위 호환 minor 업그레이드로 추가할 수 있습니다.
- 알 수 없는 JSON 키는 Pydantic 기본 동작대로 무시하며(`extra="forbid"`를 사용하지 않음), `AnalysisContextPack`과 동일합니다. 같은 `contract_version`에서 새 버전 생산자가 쓴 페이로드를 구버전이 읽을 수 있어 전방 호환성을 보장합니다. 다른 `contract_version`의 페이로드는 버전 리터럴로 거부되며, 이 호환성 설명은 적용되지 않습니다.

## 보류된 필드와 이유

다음 필드는 issue #1902의 P0 초안에 등장했지만, 현재 scorer / 엔진에 해당 데이터가 없거나 의미상 아직 팩터 계약에 속하지 않으므로 보류합니다. 필요할 때 버전 업그레이드와 함께 추가하며, 꾸며 내서는 안 됩니다.

| 필드 | 이유 |
|---|---|
| `FactorDefinition.direction`(팩터 방향) | scorer는 0–100 점수만 산출하며 방향 필드가 없음. 방향은 scorer가 먼저 지원해야 함 |
| `FactorDefinition` 적용 시장 | 팩터 계산은 시장을 구분하지 않음. 시장 귀속은 실행 계층(`CandidatePoolRun.market`)에 있음 |
| `FactorDefinition` 계산 의존성 | 의존성 중 실제로 얻을 수 있는 부분은 이미 `source` / `window` / `params`가 담고 있음. 전체 의존성 그래프는 scorer가 먼저 노출해야 함 |
| `CandidateFactorScore.rank`(단일 팩터 풀 내 순위) | 풀 전체 데이터가 필요하므로 `Pick`별 매핑으로는 계산할 수 없음. 스냅샷 수준의 전체 순위는 `FactorSnapshot.rank` 참고 |
| `FactorSnapshot.final_score` | 생성 시에는 `screen_score`와 같지만, 이후 LLM 혼합, DSA 중첩, 리스크 페널티 등 파이프라인 후처리로 다시 쓰이므로 의미가 호출 지점에 따라 달라지고 더 이상 순수한 팩터 데이터가 아님. 팩터 추적 필드는 `screen_score` |

## 매핑 규칙

구현은 `src/services/screening/factor_mapping.py`를 참고하세요. 순수 함수이며 부작용이 없고, P0에는 호출자가 없습니다.

- `Pick.factor_scores`에 존재하는 항목만 매핑합니다. 점수를 다시 계산하지 않고, DataFrame을 읽지 않으며, scorer를 건드리지 않습니다.
- `Pick.rank`는 그대로 `FactorSnapshot.rank`(전체 순위, 1부터 시작)에 매핑하며, `Pick.final_score`는 매핑하지 않습니다(보류 필드 표 참고).
- 누락된 팩터를 `0.0`이나 `50.0`으로 합성하지 않습니다. 스냅샷 집계 품질은 존재하는 알려진 팩터 수 / 9로 계산하며, 모두 누락되면 `status`는 `missing`, 일부 누락되면 `partial`입니다.
- 알 수 없는 `factor_id`는 그대로 전달하고, `quality.warnings`와 `degradation_reason`에 기록하며, 절대 조용히 버리지 않습니다.
- 유한하지 않은 값(NaN/±Inf)은 매핑 계층에서 `ValueError`로 명시적으로 실패하며 계약에 들어가지 않습니다. 계약 내 모든 부동소수점 필드도 `allow_inf_nan=False`로 유한하지 않은 값을 일괄 거부합니다.
- 입력(`Pick`, `ScreenResult`)은 절대 수정하지 않으며, 출력은 완전히 새로운 Pydantic 모델입니다.
- 커버리지 정직성 제약: `Pick` 계층은 어떤 팩터의 존재 여부만 알 수 있고 그 입력 열의 커버리지는 알 수 없으므로, 개별 `CandidateFactorScore.quality`의 `coverage` / `missing_rate`는 항상 `None`입니다. 스냅샷 집계의 존재 수/9만이 정직한 점수입니다.
- 타임스탬프 의미: `ScreenResult.created_at`은 86cd500 이후 로컬 오프셋이 포함된 ISO 문자열입니다(`datetime.now().astimezone()`이 배포 프로세스 시계에서 생성하며, 배포 기본값은 `TZ=Asia/Shanghai`). 오프셋이 없는 기존 값은 시계를 되돌리는 기간에는 첫 번째 발생으로 매핑하고, `CandidatePoolRun.degradation`과 스냅샷 `quality.warnings`에 모호성을 기록합니다. 매핑 시 시간대가 없는 값은 로컬 시간으로 읽어 UTC로 변환하며, 변환 시 입력 날짜의 로컬 시간대 규칙에 따라 오프셋을 정합니다(서머타임 인식, 서머타임을 넘는 날짜에 실행 당일의 고정 오프셋을 적용하지 않음). 절대 `Z`를 바로 붙이지 않습니다. 오프셋이 있는 값은 UTC로 변환하고, 날짜만 있는 문자열은 해당 날짜의 로컬 자정을 UTC로 변환합니다. 파싱할 수 없으면 매핑 실행 시각(UTC)으로 폴백하고 `CandidatePoolRun.degradation`에 강등 항목 하나를 기록하며, 절대 조용히 폴백하지 않습니다. 계약 내에서는 항상 시간대가 있는 `datetime`을 사용하며, naive/aware를 섞지 않습니다(schema 계층이 세 타임스탬프 필드를 정규화하는 안전장치를 둠). P1에서는 `models.py`가 직접 UTC 타임스탬프를 내보내도록 추진하여 로컬 시계 의존성을 없앨 수 있습니다.

## P1 연결 예시

P0에는 호출자가 없습니다. P1에서는 `pipeline.screen()`이 `ScreenResult`를 반환한 후 매핑 함수를 호출할 것으로 예상합니다(유일한 호출 지점은 P1이 결정하며, `_df_to_picks` 내부에서 연결하지 않음).

```python
from src.services.screening.factor_mapping import (
    screen_result_to_factor_snapshots,
    screen_result_to_pool_run,
)

pool_run = screen_result_to_pool_run(result)
snapshots = screen_result_to_factor_snapshots(result)
```

## 비목표

- 영구 저장/저장소 없음, API 엔드포인트/필드 없음, Agent/DecisionSignal 연결 없음, 프런트엔드 변경 없음, 새로운 설정 항목 및 환경 변수 없음.
- `BacktestService.get_skill_summary`가 `None`을 반환하는 기존 동작을 바꾸지 않으며, 전역 승률을 어떤 팩터 타입에도 복사하지 않습니다.
- `metadata` 만능 필드를 도입하지 않습니다. 계약은 닫혀 있고 버전이 관리되므로, 새로운 내용은 버전 업그레이드와 함께 추가해야 합니다.

## 업그레이드 규칙

- schema 구조 변경(필드 추가/삭제, 타입 변경, 제약 변경) → `FACTOR_CONTRACT_VERSION`을 올리고, `Literal["1.0"]` 필드와 버전 가드를 함께 업데이트합니다.
- 팩터 목록 또는 어느 한 팩터의 계산 변경 → `FACTOR_SET_VERSION`을 올리고, `factor_definitions()`와 이 파일의 팩터 표를 함께 업데이트합니다. `test_factor_definitions_cover_all_scorer_factors`는 팩터 목록의 드리프트(추가/삭제/이름 변경)만 감지하며, 같은 이름 팩터의 계산 공식 변경은 감지하지 못하므로, 공식을 바꿀 때는 테스트 알림을 기다리지 말고 반드시 바로 버전을 올려야 합니다.
- 가중치 의미는 `docs/screening-engine.md`를 참고하세요. 실행 메타데이터는 유한한 음수가 아닌 가중치(`0.0` 포함)를 유지하며, 사유/설명 텍스트는 양수 가중치만 사용합니다.

## 관련 자료

- Issue #1902(P0 단계: DSA 내부 팩터 계약을 먼저 도입).
- 선례: `src/schemas/analysis_context_pack.py`(#1389 P1 계약)와 `tests/test_analysis_context_pack_schema.py`.
