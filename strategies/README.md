# 매매 전략 디렉터리 / Trading Strategies

이 디렉터리에는 **자연어 매매 전략 파일**(YAML 형식)이 저장됩니다. 시스템이 시작될 때 이 디렉터리의 모든 `.yaml` 파일을 자동으로 로드합니다.

사용자와 문서에서는 이 기능들을 계속 “전략”이라고 부르지만, 코드, 설정, API 필드에서는 `skill`로 통일하여 명명합니다. “재사용 가능한 전략 기능 패키지”로 이해하면 됩니다.

## 맞춤 전략(Strategy Skill) 작성 방법

`.yaml` 파일 하나를 만들고 중국어(또는 어떤 언어로든) 매매 전략을 설명하기만 하면 되며, **코드를 전혀 작성할 필요가 없습니다**.

### 최소 템플릿

```yaml
name: my_strategy          # 고유 식별자(영문, 밑줄로 연결)
display_name: 내 전략      # 표시 이름
description: 전략 용도에 대한 간단한 설명

instructions: |
  전략 설명...
  판단 기준, 진입 조건, 청산 조건 등을 자연어로 작성합니다.
  도구 이름(예: get_daily_history, analyze_trend)을 참조하여 AI가 어떤 데이터를 사용할지 안내할 수 있습니다.
```

### 전체 템플릿

```yaml
name: my_strategy
display_name: 내 전략
description: 전략이 적용되는 시장 시나리오에 대한 간단한 설명

# 전략 분류: trend(추세), pattern(패턴), reversal(반전), framework(프레임워크), quant(퀀트 팩터)
category: trend

# 연관된 핵심 매매 원칙 번호(1-7), 선택 사항
core_rules: [1, 2]

# 전략에서 사용할 도구 목록, 선택 사항
# 사용 가능한 도구: get_daily_history, analyze_trend, calculate_quant_factors, get_realtime_quote,
#           get_sector_rankings, search_stock_news, get_stock_info
required_tools:
  - get_daily_history
  - analyze_trend

# 선택적 별칭(/ask 등 자연어 스킬 선택에 사용)
aliases: [내 매매법, 내 모델]

# 아래 메타데이터는 기본 동작을 구동하는 데 사용됨(선택 사항)
# default_active: 기본 활성화 스킬 세트에 속하는지 여부
# default_router: 라우팅 fallback 스킬 세트에 속하는지 여부
# default_priority: 기본 표시/정렬 우선순위, 값이 작을수록 앞에 위치
# market_regimes: 이 스킬이 우선 적합한 시장 상태 태그
default_active: true
default_router: false
default_priority: 100
market_regimes: [trending_up]

# 전략 상세 설명(자연어, Markdown 형식 지원)
instructions: |
  **내 전략 이름**

  판단 기준:

  1. **조건 1**:
     - `analyze_trend`를 사용해 이동평균선 배열을 확인합니다.
     - 기대하는 추세 특징을 설명합니다...

  2. **조건 2**:
     - 거래량 요구 사항을 설명합니다...

  점수 조정:
  - 조건 충족 시 권장하는 sentiment_score 조정
  - `buy_reason`에 전략 이름을 명시
```

### 핵심 매매 원칙 참고

| 번호 | 원칙 |
|------|------|
| 1 | 엄격한 진입 전략: 이격도 < 5%일 때만 진입 고려 |
| 2 | 추세 매매: MA5 > MA10 > MA20 정배열 |
| 3 | 효율 우선: 거래량으로 추세의 유효성 확인 |
| 4 | 매수 시점 선호: 이동평균선 지지 되돌림 우선 |
| 5 | 리스크 점검: 악재 뉴스는 즉시 거부(원 보트 비토) |
| 6 | 거래량·가격 동조: 거래량으로 가격 움직임 검증 |
| 7 | 강세 추세주 완화: 주도주는 기준을 적절히 완화 가능 |

## 맞춤 전략 디렉터리

이 디렉터리(내장 전략) 외에도 환경 변수로 추가 맞춤 전략 디렉터리를 지정할 수 있습니다:

```env
AGENT_SKILL_DIR=./my_skills
```

시스템은 내장 전략과 맞춤 전략을 함께 로드합니다. 이름이 충돌하면 맞춤 전략이 내장 전략을 덮어씁니다.

환경 변수 이름은 여전히 `AGENT_SKILL_DIR`이며, 이는 내부적으로 통일된 명명에 따른 설정 진입점입니다. 제품 의미상으로는 여전히 “맞춤 전략 디렉터리”를 뜻합니다.
