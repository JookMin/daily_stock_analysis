# -*- coding: utf-8 -*-
"""Contract checks for the alert-center documentation."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOC_PATH = PROJECT_ROOT / "docs" / "alerts.md"


def _read_doc() -> str:
    return DOC_PATH.read_text(encoding="utf-8")


def test_alerts_doc_exists_and_links_p0_scope() -> None:
    doc = _read_doc()

    assert "Issue #1202" in doc
    assert "AGENT_EVENT_ALERT_RULES_JSON" in doc
    assert "EventMonitor" in doc
    assert "P1 Alert API MVP" in doc
    assert "P0에서 하지 않는 것" in doc


def test_alerts_doc_covers_legacy_runtime_rules() -> None:
    doc = _read_doc()

    for token in ("price_cross", "price_change_percent", "volume_spike"):
        assert token in doc
    for token in ("sentiment_shift", "risk_flag", "custom"):
        assert token in doc


def test_alerts_doc_defines_required_contract_entities() -> None:
    doc = _read_doc()

    required_sections = (
        "### `alert_rule`",
        "### `alert_trigger`",
        "### `alert_notification`",
        "### `alert_cooldown`",
    )
    for section in required_sections:
        assert section in doc

    required_fields = (
        "target_scope",
        "parameters",
        "cooldown_policy",
        "notification_policy",
        "observed_value",
        "data_timestamp",
        "trigger_id",
        "latency_ms",
        "cooldown_until",
    )
    for field_name in required_fields:
        assert field_name in doc


def test_alerts_doc_covers_storage_evaluation_and_rollback() -> None:
    doc = _read_doc()

    assert (PROJECT_ROOT / "src" / "storage.py").is_file()

    for token in (
        "## 저장 방안 평가",
        "src/storage.py",
        "src/repositories/",
        "src/services/",
        "data/stock_analysis.db",
        "멱등 초기화",
        "롤백 설명",
    ):
        assert token in doc


def test_alerts_doc_keeps_p0_non_goals_explicit() -> None:
    doc = _read_doc()

    for token in (
        "P0 단계에서는 `api/v1/schemas/alerts.py`나 Alert API를 추가하지 않습니다",
        "P0 단계에서는 Web 알림 센터 페이지",
        "P0 단계에서는 데이터베이스 테이블",
        "P0 단계에서는 트리거 이력",
        "P0 단계에서는 `AGENT_EVENT_ALERT_RULES_JSON`을 자동으로 마이그레이션, 삭제 또는 덮어쓰지 않습니다",
        "P0 단계에서는 `NotificationService`나 통지 라우팅 프레임워크를 다시 작성하지 않습니다",
    ):
        assert token in doc


def test_alerts_doc_defines_p1_api_mvp_scope() -> None:
    doc = _read_doc()

    for token in (
        "api/v1/endpoints/alerts.py",
        "api/v1/schemas/alerts.py",
        "GET /api/v1/alerts/rules",
        "POST /api/v1/alerts/rules",
        "GET /api/v1/alerts/rules/{rule_id}",
        "PATCH /api/v1/alerts/rules/{rule_id}",
        "DELETE /api/v1/alerts/rules/{rule_id}",
        "POST /api/v1/alerts/rules/{rule_id}/enable",
        "POST /api/v1/alerts/rules/{rule_id}/disable",
        "POST /api/v1/alerts/rules/{rule_id}/test",
        "GET /api/v1/alerts/triggers",
        "GET /api/v1/alerts/notifications",
        "price_cross",
        "price_change_percent",
        "volume_spike",
        "unsupported",
        "마스킹",
        "예약 필드",
        "쿨다운이나 사용자 정의 통지 의미를 실행하지 않습니다",
    ):
        assert token in doc


def test_alerts_doc_keeps_p1_non_goals_explicit() -> None:
    doc = _read_doc()

    for token in (
        "Web 알림 센터 페이지, 라우트 또는 사이드바 진입점을 추가하지 않습니다",
        "schedule worker가 영속 active rules를 불러오게 하지 않으며",
        "실제 `alert_trigger` / `alert_notification` 기록을 구현하지 않습니다",
        "`alert_cooldown` 실행 의미를 구현하지 않습니다",
        "MACD, KDJ, CCI, RSI, 보유 포지션 리스크 또는 Market Light 알림 규칙을 구현하지 않습니다",
        "legacy 설정을 자동으로 마이그레이션, 삭제, 덮어쓰기 또는 수정하지 않습니다",
    ):
        assert token in doc


def test_alerts_doc_defines_p2_worker_scope() -> None:
    doc = _read_doc()

    for token in (
        "## P2 알림 평가 Worker",
        "src/services/alert_worker.py",
        "agent_event_monitor",
        "영속화된 active rules",
        "legacy JSON",
        "`triggered`, `skipped`, `degraded`, `failed`",
        "`alert_notifications`를 기록하지 않으며",
        "`cooldown_policy`를 실행하지 않습니다",
    ):
        assert token in doc


def test_alerts_doc_describes_p1_rollback_for_created_tables() -> None:
    doc = _read_doc()

    for token in (
        "P1은 Alert API 코드",
        "`alert_rules` / `alert_triggers` / `alert_notifications` SQLite 테이블",
        "Base.metadata.create_all()",
        "SQLite 테이블과 데이터는 자동으로 삭제되지 않습니다",
        "관련 테이블을 수동으로 삭제",
    ):
        assert token in doc


def test_alerts_doc_defines_p4_notification_and_cooldown_scope() -> None:
    doc = _read_doc()

    for token in (
        "## P4 통지 결과와 영속 쿨다운",
        "`alert_cooldowns`",
        "`alert_notifications`",
        "`rule_id + target + data_source + data_timestamp`",
        "같은 데이터 포인트를 중복 제거",
        "`data_timestamp`가 없으면 같은 출처임을 증명할 수 없는 데이터 포인트를 잘못 병합하지 않도록 중복 제거를 하지 않습니다",
        "`__cooldown__`",
        "`__cooldown_read_failed__`",
        "`__noise_suppressed__`",
        "notification_noise.py",
        "DB 영속 규칙의 정상 경로는 `alert_cooldowns`를 알림 비즈니스 쿨다운으로 사용",
        "영속 쿨다운 상태 읽기에 실패",
        "legacy `AGENT_EVENT_ALERT_RULES_JSON` 규칙은 계속 worker 프로세스 내 fingerprint를 사용",
        "`alert_cooldowns`를 기록하거나 연장하지 않습니다",
        "최소 롤백 방식은 P4 PR을 revert하는 것입니다",
    ):
        assert token in doc


def test_alerts_doc_defines_p5_indicator_scope() -> None:
    doc = _read_doc()

    for token in (
        "## P5 기술 지표 규칙",
        "ma_price_cross",
        "rsi_threshold",
        "macd_cross",
        "kdj_cross",
        "cci_threshold",
        "compute_required_bars",
        "requested_days",
        "required_bars > 365",
        "가장 최근의 마감된 일봉 두 개",
        "prev <= threshold < current",
        "Wilder",
        "SMMA",
        "alpha=1/period",
        "EMA(fast_period)",
        "alpha=1/k_period",
        "0.015 * mean_deviation",
        "서버 로컬 시간대 휴리스틱",
        "16:00",
        "날짜를 판정할 수 없는 경우 모두 보수적으로 버립니다",
        "legacy JSON 경로",
        "`src/agent/events.py`의 legacy `AlertType`이나 `_RUNTIME_SUPPORTED_ALERT_TYPES`를 확장하지 않습니다",
        "HTTP 400 + `validation_error`",
        "HTTP 400 + `unsupported_alert_type`",
        "MACD 히스토그램 확대/축소를 지원하지 않습니다",
        "KDJ 과매수/과매도 구간 규칙을 지원하지 않습니다",
        "MA와 MA의 이중 이동평균선 교차를 지원하지 않습니다",
        "분봉, 시장 캘린더 정밀 판정 또는 다중 시장 시간대의 정밀 partial bar를 지원하지 않습니다",
        "P5 PR을 revert",
        "unsupported `alert_type`을 skip",
    ):
        assert token in doc


def test_alerts_doc_defines_p6_portfolio_and_watchlist_scope() -> None:
    doc = _read_doc()

    for token in (
        "## P6 보유 포지션 및 관심 종목 연동",
        "P6 scope/type 매트릭스",
        "`watchlist`",
        "`portfolio_holdings`",
        "`portfolio_account`",
        "`portfolio_stop_loss`",
        "`portfolio_concentration`",
        "`portfolio_drawdown`",
        "`portfolio_price_stale`",
        "Target Identity Contract",
        "`effective_target`",
        "`RuntimeAlertRule.key`",
        "`{parent_key}|{effective_target}`",
        "dry-run",
        "`degraded_count`",
        "soft cap",
        "cooldown_active",
        "상위 규칙 요약",
        "legacy `AGENT_EVENT_ALERT_RULES_JSON`은 watchlist, portfolio 또는 기술 지표 확장을 지원하지 않으며",
        "sector 수준 집중도",
        "P6 PR",
    ):
        assert token in doc


def test_alerts_doc_defines_p7_market_light_scope() -> None:
    doc = _read_doc()

    for token in (
        "## P7 시장 지수 신호등 구조화 알림",
        "MarketLightSnapshot",
        "`target_scope=market`",
        "`market_light_status`",
        "`market_light_score_drop`",
        "`statuses=[\"red\",\"yellow\"]`",
        "`min_drop > 0`",
        "`cn` / `hk` / `us`",
        "양방향 제약",
        "`context_snapshot.market_light_snapshots`",
        "`data_quality=unavailable`",
        "`partial_comparison=true`",
        "`missing_dimensions`",
        "canonical scorer",
        "thin wrapper",
        "`load_previous_snapshot(region, before_trade_date)`",
        "최대 `snapshot.trade_date`",
        "이전 거래일 backfill",
        "`TRADING_DAY_CHECK_ENABLED`",
        "`data_source=market_light`",
        "legacy `AGENT_EVENT_ALERT_RULES_JSON`은 market 규칙을 지원하지 않습니다",
        "P7 PR을 revert",
    ):
        assert token in doc


def test_alerts_doc_covers_issue_1386_p7_user_visibility_boundary() -> None:
    doc = _read_doc()
    p7_section = doc.split("#1386 P7의 사용자 경계:", 1)[1].split(
        "\n\n이 연동을 롤백하려면",
        1,
    )[0]

    for token in (
        "트리거 시점에 이미 공개 가능한 단계 및 데이터 품질 요약",
        "경량 LLM 장중 분석을 자동으로 시작하지 않고",
        "알림 테이블, 규칙 유형, 환경 변수 또는 migration도 추가하지 않습니다",
        "분석 API / Web 수동 분석 진입점",
        "알림 통지는 단계 라벨, trigger source, partial-bar warning, 데이터 품질 등급 및 앞의 두 개 limitations만 유지합니다",
    ):
        assert token in p7_section


def test_alerts_doc_defines_p8_user_and_deployment_boundaries() -> None:
    doc = _read_doc()

    for token in (
        "## P8 사용자 설정과 배포 경계",
        "`AGENT_EVENT_MONITOR_ENABLED`",
        "`AGENT_EVENT_MONITOR_INTERVAL_MINUTES`",
        "`NOTIFICATION_ALERT_CHANNELS`",
        "`route_type=alert`",
        "Alert API / Web 알림 센터 영속 규칙",
        "legacy `AGENT_EVENT_ALERT_RULES_JSON`",
        "`single_symbol`의 `price_cross`, `price_change_percent`, `volume_spike` 세 종류 기본 규칙만 호환합니다",
        "P5 기술 지표, P6 watchlist/portfolio 또는 P7 market light",
        "docker/Dockerfile",
        "`python main.py --schedule`",
        "`data/` 데이터베이스 볼륨을 유지",
        ".github/workflows/00-daily-analysis.yml",
        "일회성 분석 workflow",
        "`--schedule` 백그라운드 alert worker를 실행하지 않고",
        "`AGENT_EVENT_*` 변수도 매핑하지 않습니다",
        "`/alerts`",
        "Desktop은 네이티브 알림 관리 화면을 추가하지 않습니다",
        "`triggered`, `skipped`, `degraded`, `failed`",
        "`rule_id + target + data_source + data_timestamp`",
        "P8 롤백은 문서, 설정 설명 및 Web 문구 변경만 revert하면 됩니다",
    ):
        assert token in doc


def test_changelog_mentions_alert_p6_release_note() -> None:
    changelog = (PROJECT_ROOT / "docs" / "CHANGELOG.md").read_text(encoding="utf-8")

    assert "P6" in changelog
    assert "관심 종목" in changelog
    assert "보유 포지션" in changelog
    assert "계좌 연동 규칙" in changelog


def test_changelog_mentions_alert_p8_docs_closeout() -> None:
    changelog = (PROJECT_ROOT / "docs" / "CHANGELOG.md").read_text(encoding="utf-8")

    assert "경고 센터 P8 문서와 설정 정리 설명을 보완" in changelog
    assert "GitHub Actions 및 Desktop 경계" in changelog


def test_changelog_unreleased_keeps_flat_entries() -> None:
    changelog = (PROJECT_ROOT / "docs" / "CHANGELOG.md").read_text(encoding="utf-8")
    unreleased = changelog.split("## [Unreleased]", 1)[1].split("\n## [", 1)[0]

    assert "\n### " not in unreleased
