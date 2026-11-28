# AnalysisContextPack: P0 현황 점검, P1/P2 계약, P3 Runtime Consumption, P4 가시성, P5 데이터 품질, #1386 P6 연동 및 #1389 P6 마이그레이션·롤백

이 페이지는 Issue #1389의 주제별 문서로, 현재 DSA 분석 컨텍스트의 실제 출처, 소비 경로, 필드 상태 경계와 함께 `AnalysisContextPack` 내부 계약, builder, 런타임 소비, 저민감도 가시성, 데이터 품질 스코어링, 알림/보유 포지션/이력/백테스트 연동, 마이그레이션 및 롤백 경계를 기록합니다. P0는 현황 점검과 계약 경계를 담당합니다. P1은 내부 schema/envelope, block catalog, 타입 규약 및 마스킹 직렬화만 추가합니다. P2는 pipeline에 이미 있는 artifacts로 pack을 조립하기만 합니다. P3는 저민감도 요약을 일반 분석과 Agent 초기 Prompt에 연결하기만 합니다. P4는 저민감도 overview를 이력 상세, 동기 분석 응답, completed task status 및 Web 리포트 페이지에 연결하기만 합니다. P5는 같은 `PACK_VERSION = "1.0"` 안에서 데이터 품질 스코어링, `fetch_failed` 상태, Prompt 데이터 제한 및 overview 저민감도 표시를 보완합니다. #1386 P6는 같은 공개 overview를 재사용해 알림, 보유 포지션, 이력, 백테스트 및 통지 연동을 수행하고, 수동 보유 포지션 분석 시 선택적 보조 `portfolio` block을 추가합니다. #1389 P6는 문서, 설정 가시성, 마이그레이션 및 롤백 설명만 보완하며, pack runtime, pack feature flag, DB migration 또는 schema 버전을 추가하지 않습니다.

## 용어와 경계

현재 저장소에는 context / snapshot이라는 이름의 데이터 면이 여러 개 있으므로, P0는 먼저 이를 구분하여 기존 런타임 구조를 향후 pack으로 잘못 기술하지 않도록 해야 합니다.

| 용어 | 현재 의미 | 현재 주요 소비자 | P0 경계 |
| --- | --- | --- | --- |
| `storage.get_analysis_context()` | `src/storage.py`에서 데이터베이스의 최근 이틀 OHLCV로 생성하는 기술적 간이 컨텍스트로, `today`, `yesterday`, `volume_change_ratio`, `price_change_ratio`, `ma_status` 등을 포함합니다. 현재 구현은 `target_date`를 받지만 실제로는 여전히 최신 이틀 데이터를 가져옵니다. | 일반 분석 주 경로, Agent 도구 `get_analysis_context` | 과거 기술적 입력 출처로 기록하며, 이를 향후 pack과 직접 동일시하지 않습니다. |
| `enhanced_context` | 일반 분석에서 `src/core/pipeline.py`가 DB 간이 컨텍스트, 실시간 시세, 매물대(칩 분포), 추세, 펀더멘털 및 언어 정보를 바탕으로 보강한 prompt 컨텍스트. | `src/analyzer.py` prompt 렌더링, `_build_context_snapshot()` | 현재 prompt 입력 면으로 기록합니다. P0는 필드명이나 구조를 바꾸지 않습니다. |
| `analysis_history.context_snapshot` | 분석 완료 후 이력 테이블에 기록되는 영속 스냅샷. 일반 분석은 보통 `enhanced_context`, `news_content`, `realtime_quote_raw`, `chip_distribution_raw`를 포함하고, Agent 경로는 `initial_context`를 저장합니다. | 이력 상세, 동기 analysis/status 응답, 백테스트, 일부 펀더멘털 fallback 표시 | 영속 소비 면으로 기록합니다. `context_snapshot.enhanced_context.date` 호환성을 반드시 유지해야 합니다. |
| Agent executor message context | `AgentExecutor._build_user_message()`가 첫 턴 사용자 메시지에 주입하는 컨텍스트로, `AGENT_ARCH=single` 경로에 적용되며 현재 종목 코드, 리포트 유형, 출력 언어, `realtime_quote`, `chip_distribution`, `news_context`를 포함합니다. | 단일 Agent 첫 턴 LLM 메시지 | 현재 첫 턴에서 보이는 필드를 기록합니다. P0는 runtime 주입을 보완하지 않습니다. |
| Agent orchestrator `AgentContext` | `AgentOrchestrator._build_context()`가 기록하는 멀티 Agent 공유 컨텍스트로, `AGENT_ARCH=multi` 경로에 적용되며 `realtime_quote`, `daily_history`, `chip_distribution`, `trend_result`, `news_context`를 미리 주입할 수 있습니다. | Technical / Intel / Risk / Decision 멀티 Agent 체인 | orchestrator 내부 공유 데이터 면으로 기록합니다. `fundamental_context`는 미리 주입하지 않으며, `trend_result`의 존재 여부는 caller가 전달하는지에 따라 달라집니다. |

## P0 범위와 비목표

P0의 목표는 이후 P1/P2/P3가 런타임을 미리 개조하는 대신 실제 저장소 경계를 바탕으로 `AnalysisContextPack`을 설계할 수 있도록 하는 것입니다.

- P0는 일반 분석, Agent, 알림, 보유 포지션, 백테스트, 이력, 통지의 일곱 경로에 대한 컨텍스트 현황 점검을 다룹니다.
- P0는 필드 품질 상태 용어를 고정합니다. P1에서 `AnalysisContextPack` 내부 schema가 추가되었지만, 여전히 builder를 추가하지 않고 runtime에 연결하지 않으며 전체 pack을 공개하지 않습니다.
- P0는 builder, 설정 항목, 데이터베이스 필드를 추가하지 않으며, API, 리포트, 이력 또는 통지 payload를 바꾸지 않습니다.
- P0는 runtime에 연결하지 않으며, `src/`의 분석, Agent, 알림, 보유 포지션, 백테스트 또는 통지 로직을 수정하지 않습니다.
- P0는 `market_review`, `market_light` 또는 시장 지수 신호등 주제 스냅샷을 pack화하지 않습니다. 이들은 이력 스냅샷의 다른 `report_kind` / 주제 소비 경계로만 기록됩니다.
- P0 당시에는 `fetch_failed`를 필드 품질 상태 용어에 넣지 않았습니다. P5에서 같은 1.0 umbrella 안에 이 상태를 추가하여 "지원하지 않음"과 "이번 수집 실패"를 명확히 구분합니다.
- P0는 README에 구현 세부 사항을 확장해 쓰지 않습니다. 이 페이지는 주제별 문서로서 `docs/INDEX.md` / `docs/INDEX_EN.md` 진입점에서 찾을 수 있습니다.

## P1 내부 계약

P1은 `src/schemas/analysis_context_pack.py`를 도입하며, P2 builder와 P3 runtime 소비 시 같은 구조를 재사용할 수 있도록 내부 schema/envelope만 정의합니다. P1은 런타임 데이터를 채우지 않고, fetcher를 추가하지 않으며, Prompt를 바꾸지 않고, history/task/report metadata에 기록하지 않으며, 전체 pack을 API, Web, Bot, Desktop 또는 통지에 노출하지도 않습니다.

P1 schema에는 다음이 포함됩니다:

- `PACK_VERSION = "1.0"`이며, `AnalysisContextPack.pack_version`으로 계약 버전을 표시합니다.
- `ContextFieldStatus`: P1 초판은 `available`, `missing`, `not_supported`, `fallback`, `stale`, `estimated`, `partial`만 허용합니다. P5에서 `fetch_failed`가 추가되었으며, 이는 필드 또는 데이터 블록의 이번 수집이 명확히 실패했음을 나타낼 뿐 전체 분석 실패를 의미하지 않습니다.
- `AnalysisSubject`: 최상위 식별 슬롯으로 `code`, `stock_name`, `market`만 포함합니다. `exchange`, `currency`, `industry`는 이후 확장으로 남겨 두며, P2 builder는 P1 schema를 확장하지 않고 `identity` block을 중복 추가하지도 않습니다.
- `AnalysisContextItem`: 필드 단위 입력 항목으로 `status`, `value`, `source`, `timestamp`, `fallback_from`, `missing_reason`, `warnings`, `metadata`를 포함합니다.
- `AnalysisContextBlock`: 데이터 블록 단위 그룹으로 `status`, `items`, `source`, `timestamp`, `warnings`, `metadata`를 포함하며, `items`는 `Dict[str, AnalysisContextItem]`입니다.
- `DataQuality`: P1은 `warnings`와 `metadata` 컨테이너만 유지합니다. P5에서 `overall_score`, `level`, `block_scores`, `limitations`가 추가되었으며, 여전히 저민감도를 유지하고 raw payload를 담지 않습니다.
- `AnalysisContextPack`: 최상위 envelope로 `pack_version`, `subject`, `phase`, `blocks`, `data_quality`, `metadata`, `created_at`를 포함합니다.

시간 필드 규약:

- `AnalysisContextPack.created_at`은 `datetime`을 사용하며, `model_dump(mode="json")`로 ISO 8601 문자열을 출력합니다.
- `AnalysisContextItem.timestamp`와 `AnalysisContextBlock.timestamp`는 `Optional[str]`을 사용하며 ISO 8601 datetime 문자열로 규정합니다. P1 schema는 생성 시 이 형식을 검증하며, date-only, 자연어 시각 또는 슬래시로 구분된 날짜는 거부됩니다. P2 builder는 기존 artifact 타임스탬프를 재사용할 때 강제 재변환을 하지 않습니다.

상태 의미:

- `block.status`는 블록 전체의 사용 가능성을 나타냅니다.
- `item.status`는 필드 단위 품질을 나타냅니다.
- P1은 `item.status`에서 `block.status`로의 자동 집계 추론을 구현하지 않습니다.

P1 Block Catalog:

| block key | P1 의미 | P1 경계 |
| --- | --- | --- |
| `quote` | 실시간 시세 및 호가 관련 입력 | 표현 가능한 위치만 정의하며 데이터를 수집하거나 채우지 않습니다. |
| `daily_bars` | 완전한 일봉 구간과 최근 완전 일봉 날짜 | P1은 partial bar를 판단하지 않습니다. |
| `technical` | 기술 지표, 거래량·가격 구조 및 패턴 | P1은 지표를 생성하지 않습니다. |
| `fundamentals` | 밸류에이션, 성장성, 수익성, 재무제표 및 주주 환원 | P1은 펀더멘털 fetcher를 추가하지 않습니다. |
| `news` | 뉴스, 공시, 여론 및 촉매 이벤트 입력 | P1은 뉴스 검색을 바꾸지 않습니다. |
| `portfolio` | 보유 여부, 계좌 요약, 원가, 수량, 비중 및 stale 요약 | P1은 거래 내역, 현금 내역 또는 전체 계좌 개인정보 데이터를 포함하지 않습니다. |
| `chip` / `capital_flow` | 매물대(칩 분포), 자금 흐름 및 주력 행동 | 이후 확장 키이며, P1은 계약 표현만 허용합니다. |
| `events` / `market_context` | 리스크 이벤트, 시장 폭, 지수, 섹터 및 핫이슈 환경 | 이후 확장 키이며, `market_review` / `market_light`를 초판 단일 종목 pack으로 삼지 않습니다. |

`phase` 필드는 #1386 `MarketPhaseContext.to_dict()` 산출물만 받으며, `Dict[str, Any]`를 유지하고 phase enum이나 phase 하위 모델을 다시 정의하지 않습니다.

마스킹 경계:

- `AnalysisContextPack.to_safe_dict()`는 먼저 `model_dump(mode="json")`를 실행한 뒤 `redact_sensitive_mapping()`을 호출합니다.
- `redact_sensitive_mapping()`은 dict/list에 대한 key 기반 재귀 마스킹만 수행하며, `api_key`, `access_token`, `refresh_token`, `authorization_header`, `webhook_url`, `password`, `cookie`, `secret`, `token`, `sendkey`, `license_key` 등의 민감 키나 문구에 걸리면 값을 `[REDACTED]`로 바꿉니다.
- P1은 일반 문자열 값을 스캔하지 않고, URL 정규식 마스킹을 하지 않으며, `data_api`나 단독 `api` / `key`를 민감 키로 판정하지 않아 이 계약이 범용 secrets engine으로 확장되지 않도록 합니다.

## P2 Builder 계약

P2는 `AnalysisContextBuilder`를 추가하지만, 초판은 assembler 역할만 합니다. 즉, 일반 분석 pipeline이 이미 가져온 artifacts로 내부 `AnalysisContextPack`을 조립합니다. Issue 수용 항목의 "기존 데이터 소스 재사용"은 이 slice에서 pipeline이 이미 fetch한 `realtime_quote`, `base_context`, `enhanced_context`, `trend_result`, `chip_data`, `fundamental_context`, `news_context` 등의 artifacts를 재사용하는 것으로 해석합니다. builder 자체는 zero-fetch이며 DB, fetcher, SearchService, Agent 도구 또는 특정 provider를 호출하지 않습니다.

P2 입력 계약은 `PipelineAnalysisArtifacts`를 사용합니다: `code`, `stock_name`, `market`, `phase`, `base_context`, `enhanced_context`, `realtime_quote`, `trend_result`, `chip_data`, `fundamental_context`, `news_context`, `news_result_count`, `metadata`. 단일 종목 `build()`와 일괄 `build_batch()`가 같은 구조를 재사용하므로 P3 runtime 연결 시 시그니처를 다시 바꿀 필요가 없습니다.

P2 block 조립 경계:

- `subject`는 여전히 `code`, `stock_name`, `market` 세 필드만 기록하며 `AnalysisSubject`를 확장하지 않습니다.
- `phase`는 전달된 `MarketPhaseContext.to_dict()` 산출물만 받으며, `enhanced_context`에서 역추론하지 않습니다.
- `quote`는 `realtime_quote`로 조립합니다. 없으면 `missing`입니다. `source=fallback` 또는 명시적 `fallback_from`은 `fallback`으로 매핑되지만, `source`는 실제 성공한 소스를 유지합니다. `fallback_from`은 artifact/metadata에서 명시적으로 제공할 때만 채우며, 그렇지 않으면 안정적인 warning code만 기록하고 provider 체인을 위조하지 않습니다.
- `quote`는 #1386 P3의 `fetched_at`, `provider_timestamp`, `is_stale`, `stale_seconds`, `fallback_from`을 그대로 전달합니다. 상태 우선순위는 `STALE > FALLBACK > AVAILABLE`로 고정됩니다. `is_stale=True`, `price_stale`, `quote_stale`, `quote_stale_seconds` 등의 명시적 marker는 `stale`로 표시합니다. `stale_seconds`가 있고 `is_stale=False`인 경우는 메타데이터일 뿐이며 단독으로 stale을 추론하지 않습니다. builder는 업스트림 artifact를 매핑만 하며 품질 스코어링을 하지 않습니다.
- `daily_bars`는 완전한 일봉 구간만 표현하며, `base_context.today`, `base_context.yesterday`, `base_context.date`, `base_context.data_missing`을 우선 읽습니다. date-only 값은 `value` 또는 `metadata`에 넣고 `timestamp`에는 기록하지 않습니다.
- `enhanced_context.today`의 `is_partial_bar`, `is_estimated`, `estimated_fields`는 우선 `technical`에 들어갑니다. 없을 때는 `enhanced_context.today.data_source`가 `realtime:*`인 기존 heuristic과도 호환됩니다. partial/estimated는 `technical`에만 들어가며 `daily_bars`는 partial/estimated를 담지 않고, warning은 `intraday_realtime_overlay`를 사용합니다.
- `technical`은 `trend_result.to_dict()`를 우선 재사용하며, trend artifact가 없으면 `missing`입니다.
- `chip`은 `chip_data.to_dict()`를 재사용합니다. chip artifact가 없으면 기본적으로 `missing`이며, 입력 metadata/artifact가 명시적으로 not_supported일 때만 `not_supported`로 표시합니다.
- `fundamentals`는 `fundamental_context` 인자만 읽습니다. `ok`는 `available`로, `not_supported`는 `not_supported`로, `partial`은 `partial`로 매핑되며, P5 이후 `failed`는 `fetch_failed` + 안정적인 reason code `fundamental_pipeline_failed`로 매핑됩니다. `errors[]` 원문은 기록하지 않습니다.
- `news`는 공백이 아닌 문자열이면 `available`, 공백이거나 없으면 `missing`입니다. `news_result_count`는 pack metadata에 기록됩니다.

P2는 `portfolio`, `events`, `market_context`를 조립하지 않으며, `capital_flow`를 독립 block으로 분리하지도 않습니다. 초판은 이를 fundamentals의 coverage/source chain metadata에만 남겨 둡니다. P2 당시에는 Prompt를 바꾸지 않고, 일반 분석이나 Agent runtime이 pack을 소비하게 하지 않으며, history/task/report metadata에 기록하지 않고, 전체 pack을 API/Web/Bot/Desktop/통지에 노출하지 않았습니다. P5는 기존 builder 위에 저민감도 스코어링, `fetch_failed` 세분화 및 Prompt 제한만 추가하며 fetcher를 추가하지 않습니다.

## P3 Runtime Consumption

P3는 P2 `AnalysisContextBuilder` 이후 런타임 소비를 연결하지만, 소비 면은 저민감도 `analysis_context_pack_summary`로 한정됩니다. `StockAnalysisPipeline`이 summary의 유일한 생산자입니다. 일반 분석 경로와 Agent 경로 안에서 `PipelineAnalysisArtifacts` -> `AnalysisContextBuilder.build()` -> `format_analysis_context_pack_prompt_section()`을 완료하며, 하위의 analyzer, single-agent, multi-agent는 summary 문자열만 받고 전체 pack을 직접 구성하지 않으며 `AnalysisContextPack.to_safe_dict()`의 block item 원시 값도 읽지 않습니다.

일반 분석 Prompt의 순서는 기본 정보 -> #1386 `market_phase_context` 렌더링 블록 -> `analysis_context_pack_summary` -> 기술적 분석, 실시간 시세, 뉴스 등 기존 블록으로 고정됩니다. `analysis_context_pack_summary`는 subject, `pack_version`, block `status` / `source` / `warnings` / `missing_reason`, `metadata.news_result_count`, `data_quality.warnings` 및 P5 저민감도 데이터 제한만 포함하며, `news.content`, `trend_result`, `chip`, `fundamental_context` 등의 원시 payload를 출력해서는 안 됩니다.

Agent 경로도 summary만 전달합니다. `AgentExecutor._build_user_message()`는 market phase 단락 뒤, pre-fetched JSON 앞에 summary를 삽입합니다. `AgentOrchestrator._build_context()`는 summary를 `ctx.meta["analysis_context_pack_summary"]`에만 넣으며 `ctx.data`에 기록하는 것은 금지됩니다. `BaseAgent._build_messages()`는 market phase user message 뒤, `_inject_cached_data()` 앞에 summary를 삽입합니다. Agent 경로는 `_ensure_agent_history()` 프리페치 후 `storage.get_analysis_context()`를 한 번 읽어 `daily_bars`의 저민감도 상태 출처로 사용하며, 읽기에 실패하거나 사용 가능한 컨텍스트가 없을 때만 `daily_bars_missing`으로 표시합니다. 이 읽기는 fail-open이며 일봉 원시 payload를 Agent runtime context에 기록하지 않습니다. Agent 첫 턴은 일반 분석의 뉴스 검색을 재사용하지 않으므로, `news` block이 `missing`인 것은 현재 P3의 예상 상태입니다.

P3 당시에는 전체 pack을 영속화하지 않고, API/Web/Bot/Desktop 필드를 추가하지 않으며, 리포트 JSON schema를 바꾸지 않고, summary를 `analysis_history.context_snapshot`, task status 또는 report metadata에 기록하지 않았습니다. history snapshot과 diagnostic snapshot은 `market_phase_context`, `analysis_context_pack`, `analysis_context_pack_summary` 등의 runtime prompt key를 제거합니다. P4는 이를 바탕으로 저민감도 overview를 추가하며, 가시성은 이력 상세, 동기 분석 응답, completed task status 및 Web 리포트 페이지만 다룹니다. P5는 summary 소비 경로를 계속 재사용하며 LLM 출력 JSON schema를 바꾸지 않습니다. Agent 도구 수준의 pack cache 재사용은 여전히 이후 작업입니다.

## #1381 Daily Market Context

#1381은 `market_review` / `market_light`를 직접 pack화하지 않도록 AnalysisContextPack 외부에 소형 일일 시장 환경 요약 채널을 추가합니다. `DAILY_MARKET_CONTEXT_ENABLED`는 기본적으로 활성화되어 있습니다. `MARKET_REVIEW_ENABLED=true`이고 `DAILY_MARKET_CONTEXT_ENABLED=true`이면 `StockAnalysisPipeline`은 개별 종목의 시장(`cn` / `hk` / `us`)에 따라 당일 시장 컨텍스트를 불러옵니다. `analysis_history(code=MARKET, report_type=market_review)`에서 같은 날 같은 시장의 레코드를 우선 재사용하며, 같은 날 레코드가 없을 때만 `run_market_review(..., return_structured=True, send_notification=False)`를 호출해 이번 컨텍스트를 생성합니다. 프로세스 내 cache로 같은 Pipeline에서의 중복 생성을 막고, CLI/정기 작업 동시 실행 경로에서는 market review lock으로 생성을 직렬화합니다. `DAILY_MARKET_CONTEXT_ENABLED=false`는 개별 종목 분석의 저민감도 요약 주입과 보수적 가드레일만 끄며, 시장 장 마감 리뷰 자체는 끄지 않습니다.

**Background:**`#1381`은 단일 종목 분석에서의 당일 시장 컨텍스트 재사용과 폴백 제어에 집중하며, 기존 장중 단계, 일일 리포트 또는 상태 모델링 아키텍처를 바꾸지 않습니다. 이 단락은 `docs/CHANGELOG.md` [Unreleased]의 #1381 항목과 일치하며, 이번 변경 설명의 수렴 경계로 사용할 수 있습니다.
**Scope(이번 구현 범위):**`#1381`은 백엔드 runtime의 시장 컨텍스트 주입, 당일/대상 거래일 재사용 제어 및 보수적 가드레일만 다룹니다. 독립 API, Web 단계 결과 독립 표시, 4단계 일일 리포트 구조화 영속화 또는 새 일일 리포트 상태 테이블은 포함하지 않습니다. 관련 주요 진입점은 `main.py`(스케줄링 및 `--no-market-review`), `src/core/pipeline.py`, `src/core/market_review.py`, `src/services/daily_market_context.py`, `src/analyzer.py`, `src/analysis_context_pack_overview.py`, `src/agent/executor.py`, `src/agent/orchestrator.py`, `src/agent/agents/base_agent.py`, `src/daily_market_context_guardrail.py`입니다. Web 측은 `DAILY_MARKET_CONTEXT_ENABLED` 설정 항목 문구/도움말만 동기화하며 단계 결과 표시를 추가하지 않습니다.
**수용 완료 경계:**이 PR은 `#1381`의 runtime 연결 및 가드레일 하위 목표에만 해당합니다. 독립 API, Web 단계 표시, 4단계 일일 리포트 영속화 및 일일 리포트 상태 테이블이 이후 변경에서 구현되고 검증되지 않는 한, Issue #1381을 완전히 수용 통과로 표시해서는 안 됩니다.
**Acceptance Criteria(수용 경계):**이번에는 runtime과 설정 진입점 기준으로만 수용하며, PR 과정 중의 API/Web UI 독립 단계 표시 수용은 포함하지 않습니다. 현재 수용 경로는 `tests/test_main_schedule_mode.py`, `tests/test_pipeline_daily_market_context.py`, `tests/test_daily_market_context.py`, `tests/test_daily_market_context_guardrail.py`, `tests/test_agent_executor.py`, `tests/test_config_env_compat.py`, `tests/test_config_registry.py` 및 `apps/dsa-web/tests/system_config_i18n.test.ts`로 제한됩니다. 중점 커버 항목은 다음과 같습니다: `--no-market-review`가 시장 장 마감 리뷰 생성을 금지, `DAILY_MARKET_CONTEXT_ENABLED=false`가 개별 종목 컨텍스트 주입을 끄되 시장 장 마감 리뷰는 유지, 단일 schedule에서 같은 `target_date` 재사용, 다중 시장 컨텍스트 로딩(`cn,us`), `daily_market_context`가 같은 분석 주 경로에서 한 번만 주입, 일반 분석과 Agent 경로에 가드레일이 적용되고 원시 `market_review_payload`가 유출되지 않음.
**Compatibility/Risk(호환성과 리스크):**`#1381`은 `provider/model/base_url`, 기본 모델 또는 설정 정리/소급 채움/마이그레이션 의미를 바꾸지 않으며, 데이터베이스나 런타임 설정 테이블 변경을 추가하지 않습니다. `main.py::_bootstrap_environment`, `src/core/pipeline.py`, `src/analyzer.py`, `src/agent/executor.py`, `src/agent/orchestrator.py`, `src/agent/agents/base_agent.py`, `src/services/daily_market_context.py`, `src/daily_market_context_guardrail.py`는 기존 읽기 경로에서만 LLM과 시장 장 마감 리뷰 컨텍스트를 소비하며, `SystemConfig` 저장이나 역기록 분기를 추가하지 않습니다. 공식 호환성 근거는 `LiteLLM OpenAI-compatible`과 `OpenAI Chat Completion`을 그대로 따릅니다(뒤의 "호환성 증거와 검증 경계" 참고). 롤백 방식은 일반적인 릴리스 롤백(관련 커밋 되돌리기)이며, 필요하면 재시작과 함께 `env_file` / `--env-file` / 프로세스 수준의 동명 환경 변수 덮어쓰기 항목을 정리해 사용자의 과거 영속 설정을 복원할 수 있습니다.
**호환성 증거와 검증 경계:**이번에는 기존 LLM 설정 경로를 재사용해 설정을 읽기만 하며, `.env` 쓰기 분기나 설정 마이그레이션/정리/역기록 진입점을 추가하지 않습니다. 공식 근거는 다음을 따릅니다: `LiteLLM OpenAI-compatible` <https://docs.litellm.ai/docs/providers/openai_compatible>, `OpenAI Chat Completion` <https://platform.openai.com/docs/api-reference/chat/create>. 버전 제약은 `requirements.txt`(`litellm`, `openai`)의 현재 범위를 따릅니다. 추적 가능한 코드 경로: `main.py::_bootstrap_environment`, `src/analyzer.py::_init_litellm`, `src/agent/agents/base_agent.py::_get_analyzer_config`(읽기 전용), `src/agent/executor.py`, `src/agent/orchestrator.py`, `src/core/pipeline.py`, `src/services/daily_market_context.py`, `src/daily_market_context_guardrail.py`. 회귀 검증 지점은 `tests/test_config_env_compat.py`, `tests/test_config_registry.py`, `tests/test_system_config_service.py`, `tests/test_system_config_api.py`, `tests/test_llm_channel_config.py`, `tests/test_market_review_runtime.py`입니다.

일반 분석과 Agent 분석은 저민감도 필드만 받습니다: `daily_market_context`(region, trade_date, summary, risk_tags, source, 선택적 position_cap)와 `daily_market_context_summary` Prompt 단락이며, 전체 `market_review_payload`, 원시 뉴스, 키 또는 통지 설정은 전달하지 않습니다. 일반 분석 Prompt는 시장 단계 단락 뒤, 기술적 데이터 앞에 시장 요약을 삽입합니다. Agent 단일 및 멀티 Agent 경로는 market phase 뒤, pre-fetched 데이터 앞에 같은 요약을 삽입합니다. Agent 자유 채팅은 호출자가 이미 `daily_market_context` / `daily_market_context_summary`를 제공한 경우에만 주입하며, 채팅마다 시장 장 마감 리뷰를 자동으로 트리거하지 않습니다.

결과 후처리에 보수적 시장 환경 가드레일이 추가되었습니다. 요약이나 태그에 `high_risk`, `market_cooling`, `conservative`, `low_position_cap`이 나타나고 보수적/고위험 맥락에 있을 때, 모델이 `buy` 결정("즉시 매수/추격 매수/공격적 추가 매수" 등 매수 계열 제안 포함)을 내리면 관망 또는 소량 진입 후 확인 대기로 완화되고, 높은 신뢰도는 중간으로 낮춰집니다. 이 가드레일은 해당 회차의 `AnalysisResult`와 dashboard의 저민감도 제한 설명만 수정하며, 데이터베이스 테이블이나 API 필드를 추가하지 않습니다. 롤백 방식은 #1381 관련 서비스, Prompt 주입 및 guardrail 코드를 되돌리는 것이며, 기존 시장 장 마감 리뷰 이력 레코드는 호환성을 유지합니다.

## #1910 Cross-Asset Context(1단계)

#1910은 `daily_market_context`와 별도로 병렬의 교차 자산 컨텍스트 채널을 추가하여 "외부 환경이 이번 결론을 뒷받침하는가"에 답합니다. 메인테이너 경계: **교차 자산 신호는 위험 선호도(risk_appetite)와 신뢰도 보정에만 사용하며, 직접 매매 규칙이 되지 않습니다**. 설정 스위치 `CROSS_ASSET_CONTEXT_ENABLED`는 **기본적으로 꺼져 있습니다(opt-in)**. 설정하지 않으면 파이프라인 동작에 변화가 전혀 없습니다. 데이터를 수집하지 않고 prompt에 주입하지 않습니다(`_load_cross_asset_context`가 단락되어 None을 반환하며, "동작 차이 없음"을 고정하는 대조 테스트가 있습니다). 고급 튜닝 항목 `CROSS_ASSET_CONTEXT_TIMEOUT_SECONDS`(단일 조립 전체 예산의 소프트 상한, 기본 8s)와 `CROSS_ASSET_CONTEXT_STALE_DAYS`(종가 데이터 stale 판정 일수, 기본 2)는 env 전용 설정입니다.

**계약(cross-asset-v1):**`src/schemas/cross_asset_context.py`는 `CrossAssetContext`(pydantic v2)를 정의합니다: `schema_version="cross-asset-v1"`, `market`(cn/hk/us/jp/kr/tw), `trade_date`, `risk_appetite`(`risk_on|neutral|risk_off|unknown`), 6개 자산 그룹 `indices/fx/rates/commodities/crypto/volatility`, `sector_links`, `impact_summary`, `risk_tags`, `data_quality`. 각 자산 항목은 `source/as_of/stale/error` 품질 4요소를 반드시 포함하며, 누락/실패 데이터가 조용히 유효 데이터로 위장되어서는 안 됩니다. `to_safe_dict()`는 prompt/스냅샷에 들어갈 수 있는 유일한 형태입니다(화이트리스트 저민감도: value/change_pct + 4요소 + data_quality만 포함하며, name과 원시 payload는 포함하지 않음).

**1단계 범위(단일 provider):**데이터 리더 `data_provider/cross_asset_fetcher.py`는 yfinance만 사용합니다. hk=`^HSI`/`HSTECH.HK`/`^HSCE`, us=`^GSPC`/`^IXIC`/`^DJI`, jp/kr/tw 각 1개 지수, cn=FTSE China A50(`CHA50CFD`, 최선 노력 방식이며 탐지 실패 시 `not_supported`로 기록)이고, 모든 시장이 `^VIX`(volatility)와 미국 국채 10년물 `^TNX`(rates, Yahoo Close가 이미 백분율 기준이므로 추가 스케일링하지 않음)를 공유합니다. 리더는 `DataFetcherManager` 라우팅 체인과 독립적이므로 기존 서킷 브레이커 의미를 오염시키지 않습니다. `src/services/cross_asset_context_service.py`는 (market, trade_date) 단위로 프로세스 내 캐시를 하며, `risk_appetite`는 결정론적 투표 규칙으로 생성됩니다(유효 표 <3 → unknown, 순표 ≤-2 → risk_off, ≥+2 → risk_on; 임계값 상수는 단위 테스트에 고정됨). LLM은 관여하지 않습니다. **후속 PR 로드맵**: akshare A주 지수 일괄 조회, FX(포트폴리오 FX 캐시 재사용), 원자재, 암호화폐 provider; sector_links("이 종목이 왜 이 외부 자산을 봐야 하는가", 업종 연동 포함); risk-off 신뢰도 보정 guardrail; Agent/chat 체인 주입 및 전환 정리; API meta 전달과 DecisionSignal 키 위치; Web 표시.

**주입 경로(1단계=일반 분석 경로, daily_market_context와 동형):**`StockAnalysisPipeline`은 일반 경로에서 `enhanced_context`의 `cross_asset_context`(safe dict)와 `cross_asset_context_summary`(렌더링된 prompt 단락, 비어 있지 않을 때만)를 기록합니다. analyzer prompt는 시장 요약 단락 뒤에 `## 外围环境与跨资产`(en/ko는 `## Cross-Asset Context`)를 이어 붙입니다. 렌더러 `src/cross_asset_context_prompt.py`는 UNTRUSTED 블록 안의 모든 동적 텍스트에 센티널 이스케이프를 적용합니다. 클라이언트가 임의의 dict를 전달하면 `resolve_stock_scope`를 거쳐 chat context에 들어갈 수 있으므로, 렌더링 함수는 임의 입력에 대해 안전합니다. `value/change_pct`가 숫자가 아니면(bool, 401자리 큰 정수, inf/nan 포함) 해당 항목을 건너뛰고 예외를 던지지 않으며(오버플로 가드), `risk_appetite/market/trade_date`는 먼저 화이트리스트/날짜 검증을 거친 뒤 머리 줄에 들어가고, 제어 문자는 접어서 줄 구조 위조를 막으며, 블록 안에 유효한 내용이 없으면 단락 전체가 빈 값으로 반환되고, 줄 수 예산은 블록 본문만 잘라내며 END 센티널은 항상 유지됩니다. 스위치 게이팅은 pipeline의 키 기록 측에만 있으며, 렌더링 측은 임의 입력에 대해 반드시 안전해야 합니다(chat 전달은 스위치를 거치지 않음).

**4단계 강등 의미(모두 fail-open):**1) 스위치 꺼짐 → 데이터 수집도 주입도 하지 않음. 2) service 예외/타임아웃 → `risk_appetite="unknown"` 최소 컨텍스트, 강등 문구로 렌더링. 3) 단일 자산 그룹 실패 → 해당 그룹의 `data_quality.error` + `limitations`에 등록하고 나머지 그룹은 정상 진행. 4) 단일 ticker 실패 → 해당 항목 `status="not_supported"`, 같은 그룹의 다른 항목은 막지 않음.

**제한 사항:**risk_off 판정은 종가/지연 데이터에 기반합니다(`as_of`/`stale`로 명시 표시). 무료 소스의 A50은 최선 노력 방식입니다. 1단계 단일 provider에서 `cn`/`jp`/`kr`/`tw`는 최대 2표(단일 지수 + VIX)만 나오므로 3표 임계값에 따라 `risk_appetite`는 `unknown`으로 유지됩니다. `yfinance`는 최근 5일 구간을 고정으로 가져오므로, 그보다 이전의 과거 대상 날짜는 데이터 없음으로 강등됩니다. `CROSS_ASSET_CONTEXT_TIMEOUT_SECONDS`는 항목/그룹 사이의 협조적 소프트 상한이며(단일 yfinance 요청에는 하드 타임아웃이 없음), `timeout`/`stale` 조정은 캐시 미스 시에 적용됩니다. 1단계는 risk-off 사후 신뢰도 보정(prompt 내 제약 문구가 먼저 적용됨), Agent 체인 주입, Web/API 표시를 포함하지 않습니다. 롤백 방식은 `CROSS_ASSET_CONTEXT_ENABLED`를 끄거나(전체 경로 단락) 이 절과 관련된 커밋을 되돌리는 것입니다.

## P4 이력 레코드, 작업 상태 및 Web 가시성

P4는 P3에서 구축한 `AnalysisContextPack`을 공개 저민감도 `analysis_context_pack_overview`로 투영합니다. 이 overview는 전용 renderer가 생성하며, 공개 API는 `AnalysisContextPack.to_safe_dict()`나 전체 pack dump를 직접 반환할 수 없습니다. renderer는 화이트리스트 필드만 출력합니다: `pack_version`, `created_at`, `subject.code` / `stock_name` / `market`, 데이터 블록 `key` / `label` / `status` / `source` / `warnings` / `missing_reasons`, block status별 개수 `counts`, 최상위 `data_quality.warnings` 및 `metadata.trigger_source` / `metadata.news_result_count`. P5는 같은 overview에 `data_quality` 저민감도 객체를 추가하며, 최상위 `warnings`를 중복하지 않습니다.

overview는 `blocks.*.items`, `items.value`, `news.content`, `trend_result`, `chip`, `fundamental_context` 원시 payload를 출력하지 않으며, `api_key`, `token`, `cookie`, `webhook_url`, `password`, `secret`, `authorization`, `sendkey`, `license_key` 등의 민감한 키나 값도 출력하지 않습니다.

P4 영속화 면은 `analysis_history.context_snapshot` 최상위에 `analysis_context_pack_overview`만 기록합니다. 런타임 prompt 필드는 여전히 `enhanced_context`와 history snapshot에서 제거됩니다: `market_phase_context`, `analysis_context_pack`, `analysis_context_pack_summary`는 공개 이력 상세나 작업 상태에 들어가지 않습니다. `SAVE_CONTEXT_SNAPSHOT=false`이면 `analysis_history.context_snapshot` 전체를 영속화하지 않으므로 overview, `market_phase_summary`, `enhanced_context` 또는 raw snapshot 필드도 저장되지 않습니다. 이전 레코드나 overview가 없는 레코드는 계속 빈 필드를 반환하며 이력 상세 읽기에 영향을 주지 않습니다.

공개 overview block에는 `timestamp`, `provider_timestamp`, `fetched_at`을 추가할 수 있습니다. 파싱 가능한 ISO 8601 datetime만 그대로 전달하며, 시간대와 원래 값을 유지합니다. 임의의 item에서 block 전체의 시각을 추측하지 않고, 다른 metadata는 노출하지 않습니다. `timestamp`는 수집 시각에서 왔을 수 있으므로 관측 시각이나 최신성 증명으로 간주할 수 없습니다. `provider_timestamp`와 `fetched_at`은 각각 출처 관측 시각과 수집 시각을 유지합니다. 필드가 없는 이전 overview도 계속 읽을 수 있습니다.

공개 API 필드는 `report.details.analysis_context_pack_overview`로 고정되며, Web 측은 깊은 camelCase 변환 후 `analysisContextPackOverview`를 읽습니다. 연결 면은 다음과 같습니다:

- `GET /api/v1/history/{record_id}` 이력 상세.
- 동기 `POST /api/v1/analysis/analyze`가 반환하는 `AnalysisResultResponse.report.details`. 단, overview는 영속화된 `analysis_history.context_snapshot`에 의존하므로 `SAVE_CONTEXT_SNAPSHOT=false`이면 새 레코드에서 overview 반환이 보장되지 않습니다.
- completed `GET /api/v1/analysis/status/{task_id}`. 메모리 큐 enrichment와 DB completed fallback을 포함합니다.

API가 Web에 반환하는 `details.context_snapshot`은 `sanitize_context_snapshot_for_api()`를 통해 최상위 `analysis_context_pack_overview`를 제거하여, raw snapshot 패널에서 중복 표시되거나 전체 컨텍스트로 내보내지는 것을 방지합니다. overview는 `extract_analysis_context_pack_overview()`로만 별도로 추출합니다. Agent 경로와 일반 분석 경로는 같은 overview 형태를 기록하며, Agent에 뉴스 개수가 없으면 `metadata.news_result_count`는 비어 있을 수 있습니다.

P4 Web 표시는 리포트 상세 페이지에서만 `AnalysisContextSummary`를 렌더링하며, 위치는 전략 가격 포인트와 뉴스 뒤, 실행 진단 앞입니다. 이 영역은 기본적으로 접혀 있으며, 접힌 헤더에는 사용 가능 수, 누락 수, 0이 아닌 기타 상태 개수 및 트리거 출처가 표시되고, 펼친 후 각 데이터 블록에는 상태, 출처, 경고 및 설명만 표시됩니다. 출처가 비어 있으면 "입력 출처 기록 없음"을 표시합니다. 설명 줄은 알려진 누락 원인을 원인, 이번 분석에 대한 영향 및 간단한 조치 제안으로 풀어 쓰고 괄호 안에 진단 코드를 남기며, 알 수 없는 원인은 block 상태에 따라 일반적인 제안을 제공합니다. `fallback`, `stale`, `estimated`, `partial` 등 누락 원인이 없는 강등 상태도 같은 설명 줄에서 설명하며, 처리, 범위 또는 증거 필드는 추가하지 않습니다. 리포트 페이지의 관련 뉴스는 독립된 인터페이스에서 불러오므로, 그 유무를 overview의 `metadata.news_result_count`로 추론할 수 없습니다. 뉴스 영역은 자신이 리포트 페이지의 보충 뉴스라는 점만 설명하고, 입력 데이터 블록은 뉴스가 이번 LLM 분석에 들어갔는지만 설명하여 두 데이터 범위가 같은 결과 집합으로 혼동되지 않도록 합니다. 펼친 영역에는 여전히 상태 개수와 뉴스 결과 수가 표시됩니다. P5 이후 접힌 헤더에는 품질 점수/등급도 표시되며, 펼친 후에는 `limitations`와 `fetch_failed` 상태가 표시됩니다. overview가 없으면 자리표시를 렌더링하지 않습니다. #1386 P4b에서 Web은 같은 리포트 상세 페이지에 `report.meta.market_phase_summary` 단계 라벨을 표시하고, 이 저민감도 데이터 품질 요약을 계속 재사용합니다. 전체 pack, Prompt summary, raw payload 또는 snapshot 내부 필드의 공개 범위는 넓히지 않습니다. P4/P5는 pending/processing TaskPanel의 AnalysisContextPack 데이터 품질 요약이나 SSE 진행 중 overview 가시성을 다루지 않으며, 통지 요약, Bot/Desktop 전용 표시 또는 `market_review` overview를 바꾸지 않습니다.

## P5 데이터 품질 스코어링과 Prompt 데이터 제한

P5는 `PACK_VERSION`을 올리지 않고, fetcher를 추가하지 않으며, 설정 항목을 추가하지 않고, 이력 마이그레이션을 하지 않는다는 전제에서 세 가지를 보완합니다: 내부 저민감도 데이터 품질 스코어링, 모델 공통 Prompt 데이터 제한 블록, 그리고 기존 `analysis_context_pack_overview`의 저민감도 가시성 확장입니다. #1389 P5는 여전히 LLM 출력 JSON schema를 바꾸지 않으며, 후처리로 강제로 고쳐 쓰지도 않습니다. #1386 P5는 여기의 저민감도 입력 품질을 소비하여 리포트 `dashboard.phase_decision`에 장중 행동 필드와 품질 가드레일 결과를 출력합니다.

상태 계약에 `fetch_failed`가 추가되며, "현재 필드 또는 데이터 블록의 이번 수집이 명확히 실패함"에 사용됩니다. 초판은 `fundamental_context.status == "failed"`처럼 기존 artifact가 명확히 실패한 경우에만 사용합니다. 빈 뉴스, 검색 미설정, 실시간 quote artifact 없음 또는 chip 누락은 기존 `missing` / `not_supported` 의미를 유지하여, 활성화되지 않은 기능을 수집 실패로 잘못 보고하지 않도록 합니다. `fetch_failed`는 전체 분석 실패를 의미하지 않습니다.

`DataQuality`에는 다음 저민감도 필드가 추가되며, 기존 `warnings` / `metadata`는 유지됩니다:

- `overall_score: Optional[int]`: 0-100 총점.
- `level: Optional["good"|"usable"|"limited"|"poor"]`: `>=85 good`, `>=70 usable`, `>=55 limited`, 그 외는 `poor`.
- `block_scores: Dict[str, int]`: 고정된 6개 블록의 상태 점수.
- `limitations: List[str]`: 최대 5개의 안정적인 제한 설명으로, `block: status` 형식을 사용합니다.

스코어링은 고정된 6개 블록만 계산하며, 보조 블록 누락에 따라 재정규화하지 않고, 향후 추가되는 block은 총점에 자동으로 영향을 주지 않습니다. 가중치는 `quote=25`, `daily_bars=25`, `technical=25`, `news=10`, `fundamentals=10`, `chip=5`로 고정되며, 상태 점수는 `available=100`, `partial=75`, `estimated=75`, `not_supported=70`, `fallback=65`, `stale=50`, `missing=35`, `fetch_failed=25`로 고정됩니다. 총점 공식은 `round(sum(block_score * weight) / 100)`입니다.

`limitations`는 핵심 블록 `quote` / `daily_bars` / `technical`의 `stale`, `fallback`, `missing`, `fetch_failed`, `partial`, `estimated`를 우선 나열하고, 그다음 보조 블록 `news` / `fundamentals` / `chip`의 `fetch_failed`, `fallback`, `stale`를 나열합니다. 보조 블록의 단순 누락은 제한 목록에 들어가지 않으므로, 뉴스 누락, 검색 미설정 또는 미지원 기능이 호재/악재로 해석되지 않습니다.

Prompt 데이터 제한은 `format_analysis_context_pack_prompt_section()` 안에서만 렌더링되며 pack summary 바로 뒤에 오므로, 일반 분석, single Agent, multi-agent가 같은 소비 경로를 재사용합니다. 중국어 출력은 `数据限制`, 영어 출력은 `Data Limitations`이며, 실제 score가 있을 때만 점수 줄을 출력합니다. `quote`, `daily_bars` 또는 `technical`이 degraded 상태이면, Prompt는 최종 JSON의 `confidence_level`이 `高` / `High`가 되어서는 안 된다고 명시적으로 요구합니다. Prompt는 계속 status/source/warnings/missing_reason/저민감도 점수만 사용하며, raw payload, 뉴스 본문, 추세 원시 값, secret, token 또는 webhook을 출력하지 않습니다.

#1386 P2-full은 P5 score/limitations 뒤, confidence/safety 앞에 최소한의 `phase × degraded data` 교차 제약을 추가합니다. `AnalysisContextPack.phase`가 합법적인 `MarketPhaseContext`에서 왔고 `quote`, `daily_bars` 또는 `technical`에 degraded 상태가 있으면, Prompt는 현재 단계에서 데이터 품질이 장중 판단, 개장 계획 또는 보수적 분석을 어떻게 제한하는지만 보충합니다. 이는 P5의 confidence/safety 규칙을 대체하지 않으며, `market_phase_context`의 phase 전용 문구를 반복하지도 않습니다. `pack.phase`가 없거나, dict가 아니거나, 잘못된 phase를 포함하면 fail-open이며 P5의 일반 데이터 제한만 유지합니다.

overview는 기존 공개 면만 확장합니다: `analysis_context_pack_overview.data_quality` 화이트리스트는 `overall_score`, `level`, `block_scores`, `limitations`를 포함하며, `warnings`를 중복 공개하지 않습니다. `render_analysis_context_pack_overview()`와 `extract_analysis_context_pack_overview()` / persisted sanitizer가 모두 이 객체를 정제합니다. `data_quality`가 없는 이전 overview도 정상적으로 읽힙니다. `details.context_snapshot`은 계속 최상위 `analysis_context_pack_overview`를 제거하며 전체 pack을 공개하지 않습니다.

## P6 알림, 보유 포지션, 이력 및 백테스트 연동

#1386 P6는 pack 버전을 추가하지 않으며, 전체 pack을 더 많은 공개 면에 노출하지도 않습니다. P4/P5에서 정의한 `analysis_context_pack_overview`와 #1386에서 정의한 `market_phase_summary`만 재사용합니다:

- 알림 트리거 레코드는 여전히 기존 `alert_triggers.diagnostics` 텍스트 필드에 기록됩니다. diagnostics를 JSON화할 수 있으면 worker는 `analysis_visibility.analysis_context_pack_overview`를 병합하며, 출처는 evaluator가 이미 가진 overview 또는 최근 30일 이력 snapshot으로만 허용됩니다. 이전 순수 텍스트 diagnostics는 덮어쓰지 않으며, API 파생 필드는 비어 있고 source는 `legacy_text`입니다.
- 보유 포지션 수동 분석은 API를 통해 저민감도 `portfolio_context`를 구성해 pipeline에 전달합니다. builder는 pack에 선택적 `portfolio` block을 추가합니다. 이 block은 계좌 ID/name, symbol, market, currency, quantity, avg cost, total cost, unrealized PnL, price source/provider/date/stale/available 및 cost method만 포함하며, 거래 내역, 현금 내역, 뉴스 본문, Prompt, 키 또는 webhook은 포함하지 않습니다.
- `portfolio` block은 보조 블록으로 `metadata={"auxiliary": true, "quality_weighted": false}`이며, P5의 고정된 6개 블록 `quote`, `daily_bars`, `technical`, `news`, `fundamentals`, `chip`의 가중치, 총점 또는 limitations 기준을 바꾸지 않습니다.
- `portfolio_context`는 작업 실행 내부에서만 전달됩니다. `TaskInfo.to_dict()`, 작업 목록, SSE `task_created/task_started/task_completed/task_failed/task_progress` payload에는 이 객체가 노출되지 않습니다.
- 이력 목록, 단일 종목 이력, StockBar 및 백테스트 결과는 `context_snapshot` 최상위의 공개 `market_phase_summary`만 읽습니다. 이전 레코드, `SAVE_CONTEXT_SNAPSHOT=false` 또는 파싱 실패 시 `null` / `unknown`을 반환하며 실패하지 않습니다.
- 백테스트 phase filter는 공개 summary를 기준으로만 bucket을 나눕니다: `premarket`은 premarket 유지, `intraday|lunch_break|closing_auction`은 intraday로 분류, `postmarket`은 postmarket 유지, `non_trading|missing|invalid`는 unknown으로 분류합니다. phase 필터가 있으면 repository가 먼저 SQL 조건으로 결과와 snapshot을 일괄로 읽고, 서비스 계층에서 bucket을 나눈 후 페이지 나누기와 통계를 수행하여, API 계층에서 페이지 나누기 후 임시로 필터링하는 것을 피합니다.
- 통지 요약은 `market_phase_summary`와 `analysis_context_pack_overview.data_quality`만 소비하며, 단계, trigger source, partial-bar warning, 품질 등급 및 앞의 두 개 limitations를 출력합니다. raw pack, `analysis_context_pack_summary` Prompt 문자열, 뉴스 본문 또는 보유 포지션 민감 세부 정보는 출력하지 않습니다.

## P6 문서, 마이그레이션 및 롤백

P6는 P1-P5의 런타임 동작을 바꾸지 않으며, 이미 구현된 계약, 가시성, 설정, 마이그레이션 및 롤백 경계를 안정적인 문서로 정리할 뿐입니다. pack enable/disable feature flag를 추가하지 않고, `PACK_VERSION = "1.0"`을 올리지 않으며, API 파라미터를 추가하지 않고, 리포트 JSON schema를 바꾸지 않으며, 데이터베이스 마이그레이션도 하지 않습니다.

네 가지 데이터 면은 반드시 구분해서 이해해야 합니다:

| 데이터 면 | 위치 | 가시성 | P6 경계 |
| --- | --- | --- | --- |
| 내부 전체 pack | `AnalysisContextPack` / `AnalysisContextBuilder` 산출물 | 내부 런타임에서만 사용 | 공개 API로 쓰지 않고, 이력에 기록하지 않으며, 외부에 안정적인 wire contract를 약속하지 않습니다. |
| LLM 저민감도 요약 | `analysis_context_pack_summary` | 일반 분석, single Agent, multi-agent Prompt | subject, pack version, block status/source/warnings/missing reason, 뉴스 결과 수 및 데이터 제한만 포함합니다. `items.value`, 뉴스 본문, 추세/매물대/펀더멘털 raw payload, secret, token 또는 webhook은 포함하지 않습니다. |
| 공개 저민감도 overview | `report.details.analysis_context_pack_overview` | 이력 상세, 동기 분석 응답, completed task status, Web 리포트 페이지 | 화이트리스트 필드와 `data_quality` 저민감도 점수만 출력합니다. 전체 pack, Prompt summary 또는 raw payload는 출력하지 않습니다. |
| 이력 컨텍스트 스냅샷 | `analysis_history.context_snapshot` | 영속화 후 이력/API/Web/진단에서 읽음 | `details.context_snapshot`은 `sanitize_context_snapshot_for_api()`를 거쳐 `analysis_context_pack_overview`와 `market_phase_summary`를 제거하여, raw 패널이 안정적인 요약을 중복 공개하지 않도록 합니다. |

요약 가시성 매트릭스:

| 소비 면 | 노출 내용 | 노출하지 않는 내용 |
| --- | --- | --- |
| LLM Prompt | `analysis_context_pack_summary` 저민감도 상태 요약과 데이터 제한 | 전체 pack, `items.value`, 뉴스 본문, 추세/매물대/펀더멘털 raw payload, secret/token/webhook |
| `GET /api/v1/history/{record_id}` | `report.details.analysis_context_pack_overview` | 전체 pack, Prompt summary, raw `analysis_context_pack_overview` duplicate |
| 동기 `POST /api/v1/analysis/analyze` | `report.details.analysis_context_pack_overview`, 단 이번 이력이 `analysis_history.context_snapshot`을 영속화한 경우에 한함 | 전체 pack, Prompt summary |
| completed `GET /api/v1/analysis/status/{task_id}` | `status.result.report.details.analysis_context_pack_overview` | 전체 pack, Prompt summary |
| Web 리포트 페이지 | 기본적으로 접힌 `AnalysisContextSummary`. block 상태, 출처, 경고, 영향/제안/진단 코드를 포함한 설명, 품질 점수 및 제한을 표시 | 전체 pack, raw payload, Prompt summary, 리포트 페이지에서 독립적으로 불러오는 뉴스 결과 상태 |
| raw `details.context_snapshot` | 제거 처리된 이력 스냅샷 | 최상위 `analysis_context_pack_overview`, `market_phase_summary` |
| 통지, Bot, Desktop 전용 표시 | P6는 전용 표시를 추가하지 않음 | 전체 pack, Prompt summary, raw payload |

필드 품질 상태 전체 집합은 `available`, `missing`, `not_supported`, `fallback`, `stale`, `estimated`, `partial`, `fetch_failed`로 유지됩니다. 이 상태들은 입력 데이터 품질을 설명할 뿐, 분석 작업, 알림, 백테스트 또는 통지 전송 자체의 성공이나 실패를 나타내지 않습니다.

마스킹 경계:

- 전체 `AnalysisContextPack`은 공개 API, Web, 통지, Bot 또는 Desktop 전용 표시에 들어가지 않습니다.
- `AnalysisContextPack.to_safe_dict()`는 내부 안전 직렬화 helper로만 사용합니다. 공개 overview는 여전히 반드시 `render_analysis_context_pack_overview()`를 통해 투영해야 합니다.
- `analysis_context_pack_summary`와 overview 모두 `items.value`, 뉴스 본문, `trend_result`, `chip`, `fundamental_context` 원시 payload, API key, token, cookie, 전체 webhook URL, 이메일 비밀번호, secret, authorization, sendkey 또는 license key를 출력해서는 안 됩니다.
- 영속화된 overview를 다시 읽을 때는 반드시 `extract_analysis_context_pack_overview()` / persisted sanitizer를 거쳐야 하며, API 투명성 패널은 계속 `sanitize_context_snapshot_for_api()`를 통해 최상위 안정 요약을 제거해야 합니다.

마이그레이션 경계:

- P6는 DB migration을 하지 않습니다. 이전 이력 레코드에 `analysis_context_pack_overview`나 `data_quality`가 없으면 빈 필드를 반환하며, 리포트는 여전히 정상적으로 읽힙니다.
- `SAVE_CONTEXT_SNAPSHOT=true`가 기본 동작이며, `analysis_history.context_snapshot`을 이력 투명성과 진단의 출처로 계속 영속화합니다.
- `SAVE_CONTEXT_SNAPSHOT=false` 또는 CLI `--no-context-snapshot`은 `analysis_history.context_snapshot` 전체의 영속화를 중지합니다. 즉, 새 이력은 `enhanced_context`, `market_phase_summary`, `analysis_context_pack_overview`, `diagnostics`, `realtime_quote_raw` 및 기타 raw snapshot 필드를 포함한 `analysis_history.context_snapshot` 전체를 영속화하지 않습니다.
- 영속화를 꺼도 해당 회차의 `AnalysisContextPack` 구축, `analysis_context_pack_summary`의 Prompt 주입, 메모리 내 `result.diagnostic_context_snapshot`에는 영향을 주지 않습니다.

롤백 방식:

| 수단 | 효과 | 할 수 없는 것 |
| --- | --- | --- |
| P3-P5 관련 변경의 릴리스 또는 코드 롤백 | pack prompt summary, overview 및 데이터 품질 연결 제거 | - |
| `SAVE_CONTEXT_SNAPSHOT=false` 또는 `--no-context-snapshot` | 새 이력 `context_snapshot` 저장을 중지하여, 새 이력에서 overview / phase summary / raw snapshot을 더 이상 공개하지 않음 | 해당 회차의 pack 구축이나 LLM Prompt 내 저민감도 summary를 끌 수 없음 |
| 런타임 pack 전체 스위치 | 현재 존재하지 않음 | env로 P3-P5 pack 연결을 한 번에 끌 수 없으며, 코드 롤백이나 이후 별도 설계가 필요함 |

## 필드 품질 상태

향후 pack의 필드 품질 상태는 P0에서 먼저 일곱 개 용어로 고정되었고, P5에서 같은 1.0 umbrella 안에 `fetch_failed`가 추가되었습니다. 이 상태들은 필드나 데이터 블록의 품질을 설명할 뿐, 비즈니스 프로세스의 성공 여부를 설명하지 않습니다.

| 상태 | 의미 | 예시 경계 |
| --- | --- | --- |
| `available` | 필드가 존재하고 출처와 타임스탬프를 설명할 수 있으며, 현재 경로에서 정상적으로 사용할 수 있습니다. | 실시간 시세가 가격과 출처를 반환함. 과거 봉 구간이 계산 요구를 충족함. |
| `missing` | 현재 경로에 이 필드가 필요하지만 실제로 가져오지 못했거나 비어 있습니다. | DB에 최근 일봉이 없어 일반 분석이 `data_missing` 결과로 진입. |
| `not_supported` | 현재 시장, 데이터 소스 또는 경로가 이 필드를 지원하지 않으며, 오류로 잘못 보고해서는 안 됩니다. | 일부 시장에는 매물대(칩 분포)나 자금 흐름이 없음. |
| `fallback` | 우선 출처를 사용할 수 없어 백업 출처나 기존 경로를 사용했습니다. | 보유 포지션 가격이 실시간 시세에서 과거 종가로 fallback. |
| `stale` | 필드는 존재하지만 시간상 최신성이 부족합니다. | 보유 포지션 평가의 `price_stale` / `fx_stale`. |
| `estimated` | 필드가 추정값이므로 완전한 사실로 간주해서는 안 됩니다. | 장중에 실시간 가격으로 당일 bar를 보충한 뒤 생성한 기술적 추정. |
| `partial` | 데이터 블록의 일부는 사용 가능하고 일부는 누락되었습니다. | 시장 지수 신호등 `data_quality=partial` 또는 도구가 `partial_cache` 반환. |
| `fetch_failed` | 현재 경로에서 수집을 시도했음이 확인되었지만 이번 수집이 실패했습니다. | `fundamental_context.status == "failed"`가 펀더멘털 block 수집 실패로 매핑됨. |

## 기존 상태 매핑

현재 저장소에는 이미 상태 용어가 꽤 많습니다. P0는 매핑 또는 비매핑 관계만 정해, 이후 비즈니스 결과 상태가 필드 품질 열거형에 섞이지 않도록 합니다.

| 기존 용어 또는 필드 | 현재 위치 | 권장 관계 | 설명 |
| --- | --- | --- | --- |
| `data_missing` | 일반 분석의 과거 데이터 누락 결과 | `missing`으로 매핑 가능 | 핵심 입력 누락이며, 비즈니스 성공 상태가 아닙니다. |
| `cache_hit` / `partial_cache` | Agent 과거 데이터 도구 | `partial_cache`는 `partial`로 매핑 가능 | `cache_hit`은 출처/캐시 메타데이터이며, 품질 상태가 아닙니다. |
| `source` / `data_source` / `realtime_source` | 데이터 소스, 알림, 컨텍스트 스냅샷 | 매핑하지 않음 | 출처 메타데이터이므로 필드 품질 상태와 나란히 저장해야 합니다. |
| `price_source=missing` | 보유 포지션 스냅샷 | `missing`으로 매핑 가능 | 평가 가격을 사용할 수 없음을 나타냅니다. |
| `price_stale` / `fx_stale` | 보유 포지션 스냅샷 | `stale`로 매핑 가능 | 원래 필드는 비즈니스 메타데이터로 유지합니다. |
| `triggered` / `skipped` / `degraded` / `failed` | 알림 평가 및 기록 | 매핑하지 않음 | 규칙 평가 또는 기록 결과이며, 필드 단위 품질 상태가 아닙니다. |
| `insufficient_data` / `completed` / `error` | 백테스트 서비스 | 매핑하지 않음 | 백테스트 실행 상태이며, pack 요약에서 트리거 원인을 설명할 수 있습니다. |
| `sent` / `no_channel` / `partial_failed` / `all_failed` | 통지 발송 | 매핑하지 않음 | 통지 전송 결과이므로 분석 입력 품질을 역추론할 수 없습니다. |
| `data_quality=ok/partial/unavailable` | 시장 지수 신호등 | `partial`은 매핑 가능, `unavailable`은 필드 상황에 따라 `missing` 또는 `not_supported`로 매핑 | P0는 시장 지수 신호등을 초판 단일 종목 pack에 포함하지 않습니다. |
| `fetch_failed` | 데이터 품질 세분화 | P5에서 `fetch_failed`로 매핑 | 기존 artifact가 명확히 실패한 경우에만 사용하며, 전체 분석 실패를 의미하지 않습니다. |

## 일곱 경로 점검

### 일반 분석

일반 분석 주 경로는 `src/core/pipeline.py`에서 입력을 조립합니다. 먼저 `storage.get_analysis_context()`를 읽고, 사용 가능 여부에 따라 실시간 시세, 매물대(칩 분포), 추세 분석, 뉴스, 펀더멘털 및 리포트 언어를 보충한 뒤, 마지막으로 `src/analyzer.py`에 넘겨 prompt를 렌더링합니다. 현재 중복 지점은 주로 실시간 필드가 `enhanced_context.realtime`, `realtime_quote_raw`, 리포트 meta에 동시에 존재한다는 점이며, 명명 측면에서도 `source`, `data_source`, `realtime_source` 등 여러 출처 필드가 있습니다.

초판 pack은 일반 분석 경로에서 단일 종목의 핵심 식별 정보, 시세, 일봉, 기술적 분석, 뉴스, 펀더멘털 및 데이터 품질 요약을 추출할 수 있습니다. P0는 `_enhance_context()`, `_build_context_snapshot()` 또는 analyzer prompt를 바꾸지 않습니다.

### Agent

Agent에는 따로 기록해야 할 세 계층의 데이터 면이 있습니다. `src/core/pipeline.py`의 Agent 경로는 `initial_context`를 구성하며, 여기에는 `fundamental_context`가 고정으로 포함되고 사용 가능할 때 `trend_result`가 추가되며, 최종적으로 Agent 경로의 `context_snapshot`으로 영속화됩니다. `AgentExecutor._build_user_message()`는 `AGENT_ARCH=single`에만 적용되며, 첫 턴 메시지에는 `realtime_quote`, `chip_distribution`, `news_context` 등 이미 가져온 컨텍스트만 명시적으로 주입하고, `fundamental_context`나 `trend_result`는 명시적으로 주입하지 않습니다. `AgentOrchestrator._build_context()`는 `AGENT_ARCH=multi`에 적용되며 `realtime_quote`, `daily_history`, `chip_distribution`, `trend_result`, `news_context`를 미리 주입할 수 있고, `AgentContext`에 들어간 이 필드들은 pre-fetched data로 stage agent 메시지에 주입됩니다. 그러나 orchestrator는 `fundamental_context`를 미리 주입하지 않습니다. `trend_result`는 항상 존재하는 것이 아니며, caller가 전달하는지에 따라 달라집니다.

Agent 도구는 `get_realtime_quote`, `get_daily_history`, `get_chip_distribution`, `get_analysis_context`, `get_stock_info` 등의 도구도 독립적으로 호출하므로, 일반 분석의 사전 수집과 중복 요청이 발생하기 쉽습니다. 현재 pack 생성은 Agent 이력 프리페치 후 `storage.get_analysis_context()`의 일봉 사용 가능 상태만 재사용하며, 전체 도구 수준 pack cache를 재사용하거나 노출하지 않습니다. 더 깊은 데이터 품질 스코어링과 도구 캐시 재사용 여부는 P5에서 다시 결정합니다.

### 알림

알림 경로는 `src/services/alert_worker.py`에서 규칙을 평가하고 트리거 이력을 기록하며 통지를 배포합니다. 구체적인 필드 의미는 [실시간 알림 센터](alerts.md)를 참고하세요. `triggered`, `skipped`, `degraded`, `failed` 등의 알림 상태는 규칙 평가 또는 기록 상태이므로 필드 품질 열거형에 직접 기록할 수 없습니다.

초판 pack은 알림 규칙 평가를 입력 데이터 블록으로 삼지 않습니다. 알림은 이후 pack의 필드 품질 요약만 소비합니다. 예를 들어 핵심 시세가 fallback인지, stale인지, partial인지 등입니다.

### 보유 포지션

보유 포지션 스냅샷은 `src/services/portfolio_service.py`에서 계좌, 포지션, 원가, 가격, 환율 및 리스크 입력을 집계하며, API 출력 구조는 `api/v1/schemas/portfolio.py`에 있습니다. 현재 `price_source`, `price_provider`, `price_date`, `price_stale`, `price_available`, `fx_stale` 등의 필드가 이미 있습니다.

초판 pack은 "보유 여부, 계좌 요약, 원가, 수량, 비중, 평가 손익, 가격/환율 stale 요약"을 기록할 수 있지만, 거래 내역, 현금 내역, 기업 행위 또는 전체 계좌 개인정보 데이터는 포함하지 않습니다.

### 백테스트

백테스트 서비스는 `src/services/backtest_service.py`와 `src/repositories/backtest_repo.py`에서 과거 분석 레코드와 일봉 데이터를 소비합니다. 기존 `parse_analysis_date_from_snapshot()`은 `analysis_history.context_snapshot.enhanced_context.date`에 의존해 분석 날짜를 파싱합니다.

P0는 `enhanced_context.date`를 호환성 경계로 표시해야 합니다. 이후 pack은 더 명확한 날짜 필드를 추가할 수 있지만, 마이그레이션 없이 현재 이력 스냅샷의 날짜 위치를 삭제하거나 이름을 바꿀 수는 없습니다.

### 이력

이력 상세는 `src/services/history_service.py`, `api/v1/endpoints/history.py`, `api/v1/schemas/history.py`에서 `raw_result`, `news_content`, `context_snapshot` 등의 필드를 반환합니다. 동기 analysis/status 응답도 `api/v1/endpoints/analysis.py`에서 `context_snapshot.enhanced_context`, `realtime_quote_raw` 및 펀더멘털 fallback을 읽습니다.

P0는 이력 소비 면만 기록합니다. 전체 pack은 기본적으로 이력 상세나 공개 API에 공개되어서는 안 됩니다. 이후 P4에서 표시가 필요하면 요약, 출처 및 강등 설명을 우선 노출해야 합니다.

### 통지

통지 경로는 `src/notification.py`에서 `AnalysisResult`, dashboard, market snapshot, data_sources 등의 출력을 소비하고, `sent`, `no_channel`, `partial_failed`, `all_failed` 등의 전송 상태를 기록합니다. 채널 설정과 경계는 [통지 기능 기준선](notifications.md)을 참고하세요.

통지는 사실 데이터 계층이 아니므로, 전송 실패를 입력 품질 실패로 잘못 기록해서는 안 됩니다. 이후 필요한 경우에만 "실시간 시세가 강등됨", "펀더멘털 누락", "뉴스 소스 부족" 같은 pack 요약을 소비해야 합니다.

## 소스 코드 앵커

| 도메인 | 앵커 |
| --- | --- |
| 일반 분석 | `src/core/pipeline.py`, `src/storage.py`, `src/analyzer.py` |
| Agent | `src/agent/orchestrator.py`, `src/agent/executor.py`, `src/agent/tools/data_tools.py` |
| 알림 | `src/services/alert_worker.py`, `docs/alerts.md` |
| 보유 포지션 | `src/services/portfolio_service.py`, `api/v1/schemas/portfolio.py` |
| 백테스트 | `src/services/backtest_service.py`, `src/repositories/backtest_repo.py` |
| 이력 | `src/services/history_service.py`, `api/v1/endpoints/history.py`, `api/v1/endpoints/analysis.py`, `api/v1/schemas/history.py` |
| 교차 자산 컨텍스트(1단계) | `src/schemas/cross_asset_context.py`, `data_provider/cross_asset_fetcher.py`, `src/services/cross_asset_context_service.py`, `src/cross_asset_context_prompt.py` |
| 통지 | `src/notification.py`, `docs/notifications.md` |

## 호환성과 보안 경계

- `analysis_history.context_snapshot.enhanced_context.date`는 현재 백테스트 날짜 파싱의 호환 지점이므로, P1/P2는 마이그레이션 없이 이를 깨뜨릴 수 없습니다.
- 전체 pack은 기본적으로 이력, API, Web 또는 통지에 공개되지 않습니다. P4/P5는 `analysis_context_pack_overview` 저민감도 요약, 출처, fallback, stale, missing reason, block status count 및 `data_quality` 저민감도 점수만 공개합니다.
- pack, 로그, 이력 스냅샷 및 API 응답에는 API key, token, cookie, 전체 webhook URL, 이메일 비밀번호, 비공개 환경 변수 또는 기타 키를 기록해서는 안 됩니다.
- `source`, `timestamp`, `fallback`, `stale`, `partial` 등의 품질 메타데이터는 입력 제한을 설명하는 데만 사용하며 분석을 차단하는 데 사용하지 않습니다. 단, 기존 핵심 경로가 원래 fail-fast인 경우는 예외입니다.
- #1386의 장 시작 전 / 장중 phase 인식은 이후 `phase` / `data_quality` 필드의 중요한 배경입니다. P0는 관계만 기록하며 runtime에 연결하지 않습니다.

## 실시간 시세와 펀더멘털 수집 재사용

일반 분석 주 흐름은 이번 회차의 실시간 시세를 `get_fundamental_context(realtime_quote=...)`에 전달하며, A주와 해외 밸류에이션 블록은 이를 직접 재사용하므로 시세를 다시 가져오거나 펀더멘털 및 자금 흐름 단계의 예산을 차지하지 않습니다. 명시적으로 `None`을 전달하면 이번 회차의 수집이 이미 실패했거나 실시간 시세가 비활성화되었음을 의미하며, 재시도하지 않습니다. 이 인자를 전달하지 않는 독립 호출은 여전히 기존 타임아웃과 재시도 정책에 따라 밸류에이션 시세를 가져옵니다. 자금 흐름이 누락되었을 때의 의사결정 보호 규칙은 그대로이므로, 이 수정이 제안을 관망에서 매수로 바꾼다고 보장하지는 않습니다.
