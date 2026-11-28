---
name: "stock_analyzer"
description: "주식과 시장을 분석합니다. 사용자가 단일 또는 여러 종목을 분석하거나 시장 장 마감 리뷰를 원할 때 호출합니다."
---

# 주식 분석기

이 스킬은 **이미 배포 및 설정이 완료된** [daily_stock_analysis (DSA)](https://github.com/ZhuLinsen/daily_stock_analysis) 체크아웃 또는 실행 중인 DSA 서비스를 구동합니다. 스킬 자체에는 `src/` 런타임이 **포함되어 있지 않습니다**. 마켓플레이스에서 설치한 플러그인 캐시에는 보통 `./plugin`만 있으므로, 일반 프로젝트 디렉터리에서 바로 `import src...`를 하면 `ModuleNotFoundError`가 발생합니다.

## 실행 전제 조건(호출 전 필수)

1. **사용 가능한 DSA 환경이 있는지 확인**합니다(전체 저장소 체크아웃이 있고 가이드에 따라 `.env`를 설정했거나, 사용자가 이미 호출 가능한 DSA API 서비스를 가지고 있음).
2. **체크아웃 경로를 찾습니다**(다음 중 하나):
   - 사용자에게 로컬 DSA 저장소 경로를 묻습니다.
   - 환경 변수 `DSA_REPO_ROOT`를 읽습니다(`src/`와 `.env`가 있는 저장소 루트 디렉터리를 가리킴).
   - 현재 작업 디렉터리가 이미 DSA 루트 디렉터리라면 그대로 사용할 수 있습니다.
3. **그다음 예제 코드를 실행합니다**: 반드시 먼저 `os.chdir(repo_root)`(또는 이에 상응하게 해당 루트 디렉터리에서 프로세스 시작)를 한 뒤, 해당 루트 디렉터리를 `sys.path` / `PYTHONPATH`에 추가해야 합니다. `sys.path`만 바꾸는 것으로는 부족합니다. 기본 상대 경로 `DATABASE_PATH`와 시장 지수 장 마감 리뷰 잠금은 **프로세스 작업 디렉터리** 기준으로 해석되므로, `chdir`하지 않으면 플러그인과 Web이 서로 다른 파일을 잠그고 서로 다른 SQLite에 기록하게 됩니다.
4. **대화 내 시장 지수 장 마감 리뷰(푸시 없음)**: 체크아웃이 `perform_market_review(..., send_notification=...)`를 지원해야 합니다(본 저장소의 비교적 최근 커밋; 예를 들어 v3.35.0은 아직 지원하지 않음). 지원하지 않는다면 먼저 체크아웃을 업데이트하고, 해당 인자가 없는 호출로 **되돌아가지 마십시오**(이전 시그니처는 기본적으로 푸시함).
5. **위치를 찾을 수 없거나 배포되지 않은 경우**: 분석을 중단하고, 이 스킬은 기존 DSA 설치만 구동한다는 점을 사용자에게 설명한 뒤 배포 가이드를 안내합니다:
   - 중국어: [전체 설정 및 배포 가이드](https://github.com/ZhuLinsen/daily_stock_analysis/blob/main/docs/full-guide.md)
   - English: [Full Guide](https://github.com/ZhuLinsen/daily_stock_analysis/blob/main/docs/full-guide_EN.md)
6. **선택 사항 HTTP**: 사용자가 이미 API를 시작했다면(예: `python main.py --serve-only`), [OpenClaw / HTTP 연동](https://github.com/ZhuLinsen/daily_stock_analysis/blob/main/docs/openclaw-skill-integration.md)과 [Grok Bot 연동](https://github.com/ZhuLinsen/daily_stock_analysis/blob/main/docs/grok-bot-integration.md)에 따라 `DSA_BASE_URL`로 REST를 호출할 수도 있습니다. 대화 내에서 **푸시하지 않으려면**: 개별 종목 `POST /api/v1/analysis/analyze`는 `"notify": false`를 명시적으로 전달해야 하며(이 인터페이스의 기본값은 `notify: true`), 시장 지수 장 마감 리뷰 `POST /api/v1/analysis/market-review`는 `"send_notification": false`를 명시적으로 전달해야 합니다(이 인터페이스는 `send_notification`을 읽으며 기본값은 `true`이고, `notify`는 **무시**함). 해당 필드를 생략하면 설정된 채널로 푸시됩니다.

이 스킬은 `src/services/analyzer_service.py`의 로직을 기반으로 개별 종목과 전체 시장을 분석하는 기능을 제공합니다.

## 출력 구조 (`AnalysisResult`)

분석 함수는 풍부한 구조를 가진 `AnalysisResult` 객체(또는 그 리스트)를 반환합니다. 다음은 주요 구성 요소의 간략한 개요와 실제 출력 예시입니다:

`dashboard` 속성에는 핵심 분석이 담겨 있으며, 네 가지 주요 부분으로 나뉩니다:
1.  **`core_conclusion`**: 한 문장 요약, 신호 유형, 포지션 제안.
2.  **`data_perspective`**: 추세 상태, 가격 위치, 거래량 분석, 매물대(칩 분포) 구조를 포함한 기술적 데이터.
3.  **`intelligence`**: 뉴스, 위험 경보, 긍정적 촉매 등 정성적 정보.
4.  **`battle_plan`**: 저격 포인트(매수/매도 목표), 포지션 전략, 리스크 관리 체크리스트를 포함한 실행 가능한 전략.

## 설정 (`Config`)

모든 분석 함수는 선택적인 `config` 객체를 받을 수 있습니다. 이 객체에는 API 키, 알림 설정, 분석 파라미터 등 애플리케이션의 모든 설정이 포함됩니다.

`config` 객체를 제공하지 않으면 함수는 `.env` 파일에서 로드한 전역 싱글턴 인스턴스를 자동으로 사용합니다.

**참고:** [`Config`](https://github.com/ZhuLinsen/daily_stock_analysis/blob/main/src/config.py)

## 함수

### 1. 단일 종목 분석

**설명:** 단일 종목을 분석하고 분석 결과를 반환합니다.

**사용 시점:** 사용자가 특정 종목의 분석을 요청할 때.

**입력:**
- `stock_code` (str): 분석할 종목 코드.
- `config` (Config, 선택): 설정 객체. 기본값은 `None`.
- `full_report` (bool, 선택): 전체 리포트 생성 여부. 기본값은 `False`.
- `notifier` (NotificationService, 선택): 알림 서비스 객체. 기본값은 `None`(대화 시나리오에서는 외부 푸시를 피하기 위해 전달하지 마십시오).

**출력:** `Optional[AnalysisResult]`
분석 결과를 담은 `AnalysisResult` 객체이며, 분석에 실패하면 `None`입니다.

**예시:**

```python
import os
import sys

# 먼저 설정이 완료된 DSA 체크아웃을 찾아 해당 루트 디렉터리로 전환합니다(「실행 전제 조건」 참고)
repo_root = os.path.abspath(os.environ.get("DSA_REPO_ROOT") or os.getcwd())
os.chdir(repo_root)
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from src.services.analyzer_service import analyze_stock

# 단일 종목 분석(기본적으로 외부 알림 채널로 푸시하지 않음)
result = analyze_stock("600989")
if result:
    print(f"股票: {result.name} ({result.code})")
    print(f"情绪得分: {result.sentiment_score}")
    print(f"操作建议: {result.operation_advice}")
```

**참고:** [`analyze_stock`](https://github.com/ZhuLinsen/daily_stock_analysis/blob/main/src/services/analyzer_service.py)

### 2. 여러 종목 분석

**설명:** 종목 리스트를 분석하고 분석 결과 리스트를 반환합니다.

**사용 시점:** 사용자가 여러 종목을 한 번에 분석하고 싶을 때.

**입력:**
- `stock_codes` (List[str]): 분석할 종목 코드 리스트.
- `config` (Config, 선택): 설정 객체. 기본값은 `None`.
- `full_report` (bool, 선택): 각 종목에 대해 전체 리포트를 생성할지 여부. 기본값은 `False`.
- `notifier` (NotificationService, 선택): 알림 서비스 객체. 기본값은 `None`(대화 시나리오에서는 외부 푸시를 피하기 위해 전달하지 마십시오).

**출력:** `List[AnalysisResult]`
`AnalysisResult` 객체 리스트.

**예시:**

```python
import os
import sys

repo_root = os.path.abspath(os.environ.get("DSA_REPO_ROOT") or os.getcwd())
os.chdir(repo_root)
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from src.services.analyzer_service import analyze_stocks

results = analyze_stocks(["600989", "000001"])
for result in results:
    print(f"股票: {result.name}, 操作建议: {result.operation_advice}")
```

**참고:** [`analyze_stocks`](https://github.com/ZhuLinsen/daily_stock_analysis/blob/main/src/services/analyzer_service.py)

### 3. 시장 지수 장 마감 리뷰 실행

**설명:** 전체 시장에 대한 장 마감 리뷰를 수행하고 리포트를 반환합니다. 서비스 계층은 Web/API/CLI/Bot과 동일한 동일 머신 중복 방지 잠금을 획득합니다. 장 마감 리뷰가 이미 실행 중이면 함수는 `None`을 반환하며, 이 경우 사용자에게 「시장 지수 장 마감 리뷰가 실행 중이니 잠시 후 다시 시도해 주세요」라고 알려야 하고, 재시도로 앞질러 실행하지 마십시오.

**사용 시점:** 사용자가 시장 개요, 요약 또는 장 마감 리뷰를 요청할 때.

**입력:**
- `config` (Config, 선택): 설정 객체. 기본값은 `None`.
- `notifier` (NotificationService, 선택): 알림 서비스 객체. 기본값은 `None`.
- `send_notification` (bool, 선택): 설정된 외부 알림 채널로 푸시할지 여부. **대화 시나리오에서는 기본적으로 `False`를 전달**하며, 사용자가 「푸시 / 알림 채널로 전송」을 명시적으로 요청한 경우에만 `True`로 설정합니다. 이전 체크아웃에 이 인자가 없다면 먼저 업그레이드해야 하며, 푸시가 발생하는 이전 호출로 조용히 되돌아가서는 안 됩니다.

**출력:** `Optional[str]`
시장 장 마감 리뷰 리포트를 담은 문자열이며, 실패했거나 동일 머신에서 이미 장 마감 리뷰가 실행 중이면 `None`입니다.

**예시:**

```python
import inspect
import os
import sys

repo_root = os.path.abspath(os.environ.get("DSA_REPO_ROOT") or os.getcwd())
os.chdir(repo_root)
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from src.services.analyzer_service import perform_market_review

# 대화 내에서 장 마감 리뷰 확인: 외부 푸시 비활성화; 푸시가 필요할 때만 send_notification=True 전달
review_kwargs = {}
if "send_notification" in inspect.signature(perform_market_review).parameters:
    review_kwargs["send_notification"] = False
else:
    raise RuntimeError(
        "当前 DSA 检出的 perform_market_review 不支持 send_notification；"
        "请先更新检出后再在对话中复盘，避免意外推送到外部渠道。"
    )

report = perform_market_review(**review_kwargs)
if report:
    print(report)
else:
    print("大盘复盘未返回结果（可能正在执行中或分析失败），请稍后再试或查看 DSA 日志。")
```

**참고:** [`perform_market_review`](https://github.com/ZhuLinsen/daily_stock_analysis/blob/main/src/services/analyzer_service.py)

## 모델과 외부 Bot

- **xAI Grok**을 DSA 분석 모델로 사용하는 경우: `XAI_API_KEY` + `LITELLM_MODEL=xai/<공식 모델 ID>`를 설정하고(LiteLLM 직접 연결, 관리형 채널 아님), `python scripts/check_env.py --llm`으로 검증합니다. 예시는 [`docs/LLM_CONFIG_GUIDE.md`](https://github.com/ZhuLinsen/daily_stock_analysis/blob/main/docs/LLM_CONFIG_GUIDE.md)를 참고하십시오.
- 2026-08-11에 출시된 **[Grok Bot](https://x.ai/bot)**은 별개의 경로입니다. Skills / Routines / MCP / computer use를 갖춘 AI teammate로, Bot 자체를 LiteLLM provider로 설정하는 것이 아니라 HTTP를 통해 본 저장소의 `analyze_stock` / REST API를 호출해야 합니다. 연동 설명은 [`docs/grok-bot-integration.md`](https://github.com/ZhuLinsen/daily_stock_analysis/blob/main/docs/grok-bot-integration.md)를 참고하십시오.
