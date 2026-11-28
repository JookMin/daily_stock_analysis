# -*- coding: utf-8 -*-
"""Contract checks for the AnalysisContextPack P0/P1 contract doc."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOC_PATH = PROJECT_ROOT / "docs" / "analysis-context-pack.md"
FULL_GUIDE_PATH = PROJECT_ROOT / "docs" / "full-guide.md"
FULL_GUIDE_EN_PATH = PROJECT_ROOT / "docs" / "full-guide_EN.md"


def _read_doc() -> str:
    return DOC_PATH.read_text(encoding="utf-8")


def _section(doc: str, heading: str) -> str:
    marker = f"## {heading}"
    assert marker in doc
    return doc.split(marker, 1)[1].split("\n## ", 1)[0]


def test_analysis_context_pack_doc_has_required_sections() -> None:
    doc = _read_doc()

    for heading in (
        "## 용어와 경계",
        "## P0 범위와 비목표",
        "## P1 내부 계약",
        "## P2 Builder 계약",
        "## P3 Runtime Consumption",
        "## P4 이력 레코드, 작업 상태 및 Web 가시성",
        "## P5 데이터 품질 스코어링과 Prompt 데이터 제한",
        "## P6 문서, 마이그레이션 및 롤백",
        "## 필드 품질 상태",
        "## 기존 상태 매핑",
        "## 일곱 경로 점검",
        "## 소스 코드 앵커",
        "## 호환성과 보안 경계",
    ):
        assert heading in doc


def test_analysis_context_pack_doc_disambiguates_context_surfaces() -> None:
    section = _section(_read_doc(), "용어와 경계")

    for token in (
        "`storage.get_analysis_context()`",
        "`enhanced_context`",
        "`analysis_history.context_snapshot`",
        "Agent executor message context",
        "Agent orchestrator `AgentContext`",
        "`AGENT_ARCH=single`",
        "`AGENT_ARCH=multi`",
    ):
        assert token in section


def test_analysis_context_pack_doc_defines_p0_quality_states() -> None:
    section = _section(_read_doc(), "필드 품질 상태")

    for state in (
        "`available`",
        "`missing`",
        "`not_supported`",
        "`fallback`",
        "`stale`",
        "`estimated`",
        "`partial`",
        "`fetch_failed`",
    ):
        assert state in section
    assert "P0에서 먼저 일곱 개 용어로 고정" in section
    assert "P5에서 같은 1.0 umbrella 안에 `fetch_failed`가 추가" in section


def test_analysis_context_pack_doc_covers_seven_paths() -> None:
    section = _section(_read_doc(), "일곱 경로 점검")

    for heading in (
        "### 일반 분석",
        "### Agent",
        "### 알림",
        "### 보유 포지션",
        "### 백테스트",
        "### 이력",
        "### 통지",
    ):
        assert heading in section


def test_analysis_context_pack_doc_records_agent_context_visibility() -> None:
    section = _section(_read_doc(), "일곱 경로 점검")

    for token in (
        "`initial_context`",
        "`fundamental_context`",
        "`fundamental_context`나 `trend_result`는 명시적으로 주입하지 않습니다",
        "pre-fetched data",
        "`fundamental_context`를 미리 주입하지 않습니다",
    ):
        assert token in section


def test_analysis_context_pack_doc_records_non_goals_and_safety_boundaries() -> None:
    doc = _read_doc()

    for token in (
        "P1에서 `AnalysisContextPack` 내부 schema가 추가되었지만",
        "builder를 추가하지 않",
        "runtime에 연결하지 않",
        "전체 pack을 공개하지 않",
        "`market_review`, `market_light` 또는 시장 지수 신호등 주제 스냅샷을 pack화하지 않습니다",
        "`market_light`",
        "P5에서 같은 1.0 umbrella 안에 이 상태를 추가",
        "`analysis_history.context_snapshot.enhanced_context.date`",
        "전체 pack은 기본적으로 이력, API, Web 또는 통지에 공개되지 않습니다",
        "API key",
        "token",
        "cookie",
        "전체 webhook URL",
        "이메일 비밀번호",
    ):
        assert token in doc


def test_analysis_context_pack_doc_defines_p1_schema_contract() -> None:
    section = _section(_read_doc(), "P1 내부 계약")

    for token in (
        "`src/schemas/analysis_context_pack.py`",
        "`PACK_VERSION = \"1.0\"`",
        "`ContextFieldStatus`",
        "`AnalysisSubject`",
        "`AnalysisContextItem`",
        "`AnalysisContextBlock`",
        "`DataQuality`",
        "`AnalysisContextPack`",
        "`MarketPhaseContext.to_dict()`",
    ):
        assert token in section


def test_analysis_context_pack_doc_records_p1_block_catalog() -> None:
    section = _section(_read_doc(), "P1 내부 계약")

    for token in (
        "P1 Block Catalog",
        "`quote`",
        "`daily_bars`",
        "`technical`",
        "`fundamentals`",
        "`news`",
        "`portfolio`",
        "`chip` / `capital_flow`",
        "`events` / `market_context`",
        "`identity` block을 중복 추가하지도 않습니다",
    ):
        assert token in section


def test_analysis_context_pack_doc_records_p1_time_and_status_semantics() -> None:
    section = _section(_read_doc(), "P1 내부 계약")

    for token in (
        "`AnalysisContextPack.created_at`은 `datetime`을 사용",
        "`model_dump(mode=\"json\")`로 ISO 8601 문자열을 출력",
        "`AnalysisContextItem.timestamp`",
        "`AnalysisContextBlock.timestamp`",
        "Optional[str]",
        "생성 시 이 형식을 검증",
        "date-only",
        "`block.status`는 블록 전체의 사용 가능성을 나타냅니다",
        "`item.status`는 필드 단위 품질을 나타냅니다",
        "`item.status`에서 `block.status`로의 자동 집계 추론을 구현하지 않습니다",
    ):
        assert token in section


def test_analysis_context_pack_doc_records_p1_redaction_contract() -> None:
    section = _section(_read_doc(), "P1 내부 계약")

    for token in (
        "`AnalysisContextPack.to_safe_dict()`",
        "`redact_sensitive_mapping()`",
        "`api_key`",
        "`access_token`",
        "`authorization_header`",
        "`webhook_url`",
        "`license_key`",
        "[REDACTED]",
        "`data_api`",
        "일반 문자열 값을 스캔하지 않",
        "URL 정규식 마스킹을 하지 않",
    ):
        assert token in section


def test_analysis_context_pack_doc_keeps_later_phases_out_of_p1() -> None:
    section = _section(_read_doc(), "P1 내부 계약")

    for token in (
        "런타임 데이터를 채우지 않",
        "fetcher를 추가하지 않",
        "Prompt를 바꾸지 않고",
        "history/task/report metadata에 기록하지 않",
        "전체 pack을 API, Web, Bot, Desktop 또는 통지에 노출하지도 않습니다",
        "P2 builder",
        "P3 runtime",
    ):
        assert token in section


def test_analysis_context_pack_doc_defines_p2_builder_boundaries() -> None:
    section = _section(_read_doc(), "P2 Builder 계약")

    for token in (
        "`AnalysisContextBuilder`",
        "assembler",
        "pipeline이 이미 fetch한",
        "zero-fetch",
        "`PipelineAnalysisArtifacts`",
        "`code`, `stock_name`, `market`",
        "`price_stale`",
        "`quote_stale`",
        "`intraday_realtime_overlay`",
        "`fetch_failed`",
        "P3 runtime",
        "Prompt를 바꾸지 않고",
        "history/task/report metadata에 기록하지 않",
    ):
        assert token in section


def test_analysis_context_pack_docs_record_issue_1386_p3_quality_boundaries() -> None:
    section = _section(_read_doc(), "P2 Builder 계약")

    for token in (
        "`fetched_at`",
        "`provider_timestamp`",
        "`is_stale`",
        "`stale_seconds`",
        "`fallback_from`",
        "`STALE > FALLBACK > AVAILABLE`",
        "builder는 업스트림 artifact를 매핑만 하며 품질 스코어링을 하지 않습니다",
        "`is_partial_bar`, `is_estimated`, `estimated_fields`",
        "`daily_bars`는 partial/estimated를 담지 않",
    ):
        assert token in section

    full_guide = FULL_GUIDE_PATH.read_text(encoding="utf-8")
    full_guide_en = FULL_GUIDE_EN_PATH.read_text(encoding="utf-8")
    assert "장중 데이터 패키지와 실시간 품질 관리(Issue #1386 P3)" in full_guide
    assert "source`는 실제로 성공한 데이터 소스 token을 유지" in full_guide
    assert "`AnalysisContextBuilder`는 이런 상위 artifact만 매핑" in full_guide
    assert "daily_bars` block은 여전히 storage의 완전한 일봉 윈도우를 나타내며" in full_guide
    assert "Intraday Data Packet and Realtime Quality Control (Issue #1386 P3)" in full_guide_en
    assert "source` keeps the actual successful provider token" in full_guide_en


def test_analysis_context_pack_doc_defines_p3_runtime_consumption_boundaries() -> None:
    section = _section(_read_doc(), "P3 Runtime Consumption")

    for token in (
        "`StockAnalysisPipeline`이 summary의 유일한 생산자",
        "`PipelineAnalysisArtifacts` -> `AnalysisContextBuilder.build()`",
        "`format_analysis_context_pack_prompt_section()`",
        "`analysis_context_pack_summary`",
        "기본 정보 -> #1386 `market_phase_context` 렌더링 블록 -> `analysis_context_pack_summary`",
        "`news.content`, `trend_result`, `chip`, `fundamental_context` 등의 원시 payload",
        "`AgentExecutor._build_user_message()`",
        "`AgentOrchestrator._build_context()`",
        "`ctx.meta[\"analysis_context_pack_summary\"]`",
        "`ctx.data`에 기록하는 것은 금지",
        "`BaseAgent._build_messages()`",
        "`_inject_cached_data()`",
        "`news` block이 `missing`인 것은 현재 P3의 예상 상태",
        "`analysis_history.context_snapshot`",
        "`analysis_context_pack`",
        "`analysis_context_pack_summary`",
        "Agent 도구 수준의 pack cache 재사용",
        "P4는 이를 바탕으로 저민감도 overview를 추가",
        "P5는 summary 소비 경로를 계속 재사용",
    ):
        assert token in section

    assert "P3-min" not in section


def test_analysis_context_pack_doc_defines_p4_visibility_contract() -> None:
    section = _section(_read_doc(), "P4 이력 레코드, 작업 상태 및 Web 가시성")

    for token in (
        "`analysis_context_pack_overview`",
        "전용 renderer",
        "`AnalysisContextPack.to_safe_dict()`",
        "`report.details.analysis_context_pack_overview`",
        "`analysisContextPackOverview`",
        "`GET /api/v1/history/{record_id}`",
        "동기 `POST /api/v1/analysis/analyze`",
        "overview는 영속화된 `analysis_history.context_snapshot`에 의존",
        "completed `GET /api/v1/analysis/status/{task_id}`",
        "`sanitize_context_snapshot_for_api()`",
        "`extract_analysis_context_pack_overview()`",
        "`items.value`",
        "`trend_result`",
        "`fundamental_context`",
        "`SAVE_CONTEXT_SNAPSHOT=false`",
        "`analysis_history.context_snapshot` 전체를 영속화하지 않",
        "`market_phase_summary`",
        "`enhanced_context`",
        "`AnalysisContextSummary`",
        "위치는 전략 가격 포인트와 뉴스 뒤, 실행 진단 앞입니다",
        "기본적으로 접혀",
        "0이 아닌 기타 상태 개수",
        "pending/processing TaskPanel의 AnalysisContextPack 데이터 품질 요약이나 SSE 진행 중 overview 가시성을 다루지 않으며",
        "통지 요약, Bot/Desktop 전용 표시 또는 `market_review` overview를 바꾸지 않습니다",
        "품질 점수/등급",
        "`fetch_failed` 상태",
    ):
        assert token in section

    assert "실행 진단 뒤, 전략 가격 포인트와 뉴스 앞" not in section


def test_analysis_context_pack_doc_defines_p5_data_quality_contract() -> None:
    section = _section(_read_doc(), "P5 데이터 품질 스코어링과 Prompt 데이터 제한")

    for token in (
        "`PACK_VERSION`",
        "`fetch_failed`",
        "`fundamental_context.status == \"failed\"`",
        "`overall_score`",
        "`level`",
        "`block_scores`",
        "`limitations`",
        "`quote=25`",
        "`fetch_failed=25`",
        "`Data Limitations`",
        "`confidence_level`이 `高` / `High`가 되어서는 안 된다",
        "`phase × degraded data`",
        "fail-open",
        "P5의 confidence/safety 규칙을 대체하지 않으며",
        "`analysis_context_pack_overview.data_quality`",
        "`details.context_snapshot`",
        "fetcher를 추가하지 않",
        "LLM 출력 JSON schema를 바꾸지 않으며",
        "`dashboard.phase_decision`",
    ):
        assert token in section


def test_analysis_context_pack_doc_defines_p6_migration_and_rollback_contract() -> None:
    section = _section(_read_doc(), "P6 문서, 마이그레이션 및 롤백")

    for token in (
        "네 가지 데이터 면",
        "내부 전체 pack",
        "`analysis_context_pack_summary`",
        "`analysis_context_pack_overview`",
        "`analysis_history.context_snapshot`",
        "요약 가시성 매트릭스",
        "`SAVE_CONTEXT_SNAPSHOT=true`",
        "`SAVE_CONTEXT_SNAPSHOT=false`",
        "`--no-context-snapshot`",
        "`analysis_history.context_snapshot` 전체를 영속화하지 않",
        "이번 이력이 `analysis_history.context_snapshot`을 영속화한",
        "`enhanced_context`",
        "`market_phase_summary`",
        "`diagnostics`",
        "`realtime_quote_raw`",
        "영속화를 꺼도 해당 회차의 `AnalysisContextPack` 구축",
        "메모리 내 `result.diagnostic_context_snapshot`에는 영향을 주지 않습니다",
        "현재 존재하지 않음",
        "런타임 pack 전체 스위치",
        "릴리스 또는 코드 롤백",
        "secret",
        "token",
        "webhook",
    ):
        assert token in section


def test_analysis_context_pack_doc_maps_existing_status_terms() -> None:
    section = _section(_read_doc(), "기존 상태 매핑")

    for token in (
        "`degraded`",
        "`insufficient_data`",
        "`partial_failed`",
        "`data_missing`",
        "`price_stale`",
        "`data_quality=ok/partial/unavailable`",
        "매핑하지 않음",
    ):
        assert token in section


def test_analysis_context_pack_doc_lists_source_anchors() -> None:
    section = _section(_read_doc(), "소스 코드 앵커")

    for path in (
        "src/core/pipeline.py",
        "src/storage.py",
        "src/analyzer.py",
        "src/agent/orchestrator.py",
        "src/agent/executor.py",
        "src/agent/tools/data_tools.py",
        "src/services/alert_worker.py",
        "src/services/portfolio_service.py",
        "src/services/backtest_service.py",
        "src/repositories/backtest_repo.py",
        "src/services/history_service.py",
        "api/v1/endpoints/history.py",
        "api/v1/endpoints/analysis.py",
        "api/v1/schemas/history.py",
        "api/v1/schemas/portfolio.py",
        "src/notification.py",
        "docs/alerts.md",
        "docs/notifications.md",
    ):
        assert path in section


def test_analysis_context_pack_doc_updates_indexes_and_changelog() -> None:
    index = (PROJECT_ROOT / "docs" / "INDEX.md").read_text(encoding="utf-8")
    index_en = (PROJECT_ROOT / "docs" / "INDEX_EN.md").read_text(encoding="utf-8")
    changelog = (PROJECT_ROOT / "docs" / "CHANGELOG.md").read_text(encoding="utf-8")

    assert "[분석 컨텍스트 팩 계약, 런타임 소비 및 가시성](analysis-context-pack.md)" in index
    assert "P1/P2 내부 계약, P3 Prompt 요약 소비, P4 이력/API/Web 저민감도 가시성, P5 데이터 품질 점수, P6 마이그레이션 롤백" in index
    assert "#1386 단계 인식 분석, 마이그레이션 및 롤백 진입점" in index
    assert (
        "[Analysis Context Pack Contract, Runtime Consumption, And Visibility](analysis-context-pack.md) "
        "<sub><sub>![P6 Badge](https://img.shields.io/badge/P6-orange?style=flat)</sub></sub> "
        "(Chinese-only)"
    ) in index_en
    assert "P1/P2 internal contracts, P3 prompt-summary consumption, P4 history/API/Web low-sensitivity visibility, P5 data-quality scoring, and P6 migration/rollback notes" in index_en
    assert "#1386 market-phase analysis, migration, and rollback entry points" in index_en
    assert "AnalysisContextPack P0 컨텍스트 점검을 추가" in changelog
    assert "AnalysisContextPack P1 내부 계약과 마스킹 직렬화 테스트를 추가" in changelog
    assert "AnalysisContextPack P2 builder를 추가" in changelog
    assert "일반 분석과 Agent 런타임 Prompt에 AnalysisContextPack 저민감도 요약을 연결" in changelog
    assert "AnalysisContextPack P4 저민감도 overview를 히스토리 상세" in changelog
    assert "AnalysisContextPack P5에 데이터 품질 점수" in changelog
    assert "AnalysisContextPack P6 문서, 마이그레이션 및 롤백 경계를 명확히" in changelog
    assert "#1386 P7 장 시작 전/장중/장 마감 후 분석의 진입점, 마이그레이션, 롤백 및 사용자에게 보이는 설명" in changelog
    assert "#1386 P5에서 개별 종목 분석 리포트에 `dashboard.phase_decision`" in changelog
    assert "Web 리포트 상세 페이지의 정보 계층을 최적화" in changelog


def test_full_guides_cover_issue_1386_p7_user_migration_closeout() -> None:
    guide = (PROJECT_ROOT / "docs" / "full-guide.md").read_text(encoding="utf-8")
    guide_en = (PROJECT_ROOT / "docs" / "full-guide_EN.md").read_text(encoding="utf-8")

    for token in (
        "문서, 설정과 마이그레이션 안내(Issue #1386 P7)",
        "장전 / 장중 / 장 마감 후 분석",
        "개장 계획과 관찰 조건 생성",
        "장중 / 점심 휴장 / 장 마감 임박",
        "실시간 상태 판단, 위험과 기회 알림",
        "`analysis_phase=auto|premarket|intraday|postmarket`",
        "최종 리포트 단계는 여전히 `report.meta.market_phase_summary.phase`를 기준으로",
        "Web 주 분석 / 재분석 / 보유 포지션 수동 분석",
        "현재 단계 재정의 selector가 없으며",
        "진행 중 작업 패널은 요청 단계를",
        "최종 리포트 페이지는 최종 단계 라벨을 표시",
        "Bot / CLI / schedule / 기본 GitHub Actions",
        "공개 `market_phase_summary`와 저민감 `analysis_context_pack_overview`만 소비",
        "전체 pack, Prompt summary, 뉴스 본문이나 보유 포지션의 민감한 상세 내역은 공개하지 않습니다",
        "옛 호출이 `analysis_phase`를 전달하지 않아도 호환성이 유지",
        "백테스트 조회는 `analysis_phase=premarket|intraday|postmarket|unknown` 필터를 지원",
        "`SAVE_CONTEXT_SNAPSHOT=false`",
        "해당 회차의 `AnalysisContextPack` 구성을 끄지 않",
        "저민감 `analysis_context_pack_summary`",
        "`analysis_phase=postmarket`",
        "릴리스 롤백이나 코드 롤백이 필요",
    ):
        assert token in guide

    for token in (
        "Documentation, Configuration, And Migration Notes (Issue #1386 P7)",
        "pre-market / intraday / post-market analysis",
        "opening plan and watch conditions",
        "Intraday / lunch break / near close",
        "live state, risk, and opportunity alerts",
        "`analysis_phase=auto|premarket|intraday|postmarket`",
        "final report phase remains `report.meta.market_phase_summary.phase`",
        "Web main analysis / re-analysis / portfolio manual analysis",
        "no phase override selector",
        "the in-progress task panel shows the requested phase",
        "the final report page shows the final phase label",
        "Bot / CLI / schedule / default GitHub Actions",
        "Only consume public `market_phase_summary` and low-sensitivity `analysis_context_pack_overview`",
        "do not expose the full pack, prompt summary, news body text, or sensitive portfolio details",
        "Older callers that omit `analysis_phase` remain compatible",
        "Backtest queries support `analysis_phase=premarket|intraday|postmarket|unknown`",
        "`SAVE_CONTEXT_SNAPSHOT=false`",
        "does not disable current-run `AnalysisContextPack` construction",
        "low-sensitivity `analysis_context_pack_summary`",
        "`analysis_phase=postmarket`",
        "requires a release rollback or code rollback",
    ):
        assert token in guide_en


def test_full_guides_clarify_pack_summary_does_not_replace_legacy_payload_channels() -> None:
    guide = (PROJECT_ROOT / "docs" / "full-guide.md").read_text(encoding="utf-8")
    guide_en = (PROJECT_ROOT / "docs" / "full-guide_EN.md").read_text(encoding="utf-8")

    assert "새로 추가된 이 pack 요약 블록에서" in guide
    assert "이 블록을 통해 전체 `news.content`" in guide
    assert "기존 `news_context`, Agent pre-fetched JSON 및 `enhanced_context` 원본 데이터 채널은 P3 이전 동작을 유지" in guide
    assert "`report.details.analysis_context_pack_overview`" in guide
    assert "completed `/api/v1/analysis/status/{task_id}`" in guide
    assert 'Web 리포트 페이지는 "전략 가격대"(策略点位)와 "뉴스"(资讯) 뒤에 기본적으로 접힌 데이터 블록 요약을 표시' in guide
    assert "접힌 헤더에는 사용 가능 수, 누락 수, 0이 아닌 기타 상태 건수와 실행 출처를 표시" in guide
    assert "Web 리포트 페이지는 전략 가격대와 뉴스 다음에 데이터 블록 상태" in guide
    assert "`details.context_snapshot`에서는 최상위 `analysis_context_pack_overview`를 제거" in guide
    assert "동기 분석 응답도 이번에 DB에 저장된 `analysis_history.context_snapshot`을 읽어 overview를 추출" in guide
    assert "`SAVE_CONTEXT_SNAPSHOT=false`이면 새 기록에서 이 필드가 반환된다고 보장하지 않습니다" in guide
    assert "AnalysisContextPack 데이터 품질 점수와 Prompt 데이터 제한(Issue #1389 P5)" in guide
    assert "장중 의사결정 가드레일과 품질 검증(Issue #1386 P5)" in guide
    assert "`dashboard.phase_decision`" in guide
    assert "`fetch_failed`" in guide
    assert "접힌 헤더에 품질 점수/등급이 추가" in guide
    assert "`report.meta.market_phase_summary`" in guide
    assert "`details.context_snapshot`에서는 최상위 `market_phase_summary`" in guide
    assert "AnalysisContextPack 문서, 마이그레이션과 롤백(Issue #1389 P6)" in guide
    assert "`SAVE_CONTEXT_SNAPSHOT`은 기존 환경 변수" in guide
    assert "`analysis_history.context_snapshot` 전체를 영구 저장하지 않" in guide
    assert "해당 회차의 `AnalysisContextPack` 구성을 끄지 않" in guide
    assert "현재 런타임 pack 마스터 스위치는 없습니다" in guide

    assert "in this new pack-summary section" in guide_en
    assert "not full `news.content`" in guide_en
    assert "Existing `news_context`, Agent pre-fetched JSON, and `enhanced_context` raw-payload channels keep their pre-P3 behavior" in guide_en
    assert "`report.details.analysis_context_pack_overview`" in guide_en
    assert "completed `/api/v1/analysis/status/{task_id}`" in guide_en
    assert "The Web report page renders a collapsed data-block summary after Strategy and News" in guide_en
    assert "available/missing counts, non-zero other status counts, and trigger source" in guide_en
    assert "the Web report page shows the data-block summary collapsed after Strategy and News" in guide_en
    assert "API `details.context_snapshot` strips the top-level `analysis_context_pack_overview`" in guide_en
    assert "sync analysis responses also extract the overview from the just-persisted `analysis_history.context_snapshot`" in guide_en
    assert "new records do not guarantee this field when `SAVE_CONTEXT_SNAPSHOT=false`" in guide_en
    assert "AnalysisContextPack Data Quality Scoring and Prompt Limitations (Issue #1389 P5)" in guide_en
    assert "Intraday Decision Guardrails and Quality Checks (Issue #1386 P5)" in guide_en
    assert "`dashboard.phase_decision`" in guide_en
    assert "`fetch_failed`" in guide_en
    assert "adds quality score/level to the header" in guide_en
    assert "`report.meta.market_phase_summary`" in guide_en
    assert "API `details.context_snapshot` strips the top-level `market_phase_summary`" in guide_en
    assert "AnalysisContextPack Documentation, Migration, and Rollback (Issue #1389 P6)" in guide_en
    assert "`SAVE_CONTEXT_SNAPSHOT` is an existing environment variable" in guide_en
    assert "the full `analysis_history.context_snapshot` is not persisted" in guide_en
    assert "does not disable current-run `AnalysisContextPack` construction" in guide_en
    assert "There is no runtime pack master switch" in guide_en
