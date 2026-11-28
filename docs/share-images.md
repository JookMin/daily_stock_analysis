# 공유 이미지 템플릿과 데이터 채우기

공유 이미지는 개별 종목 분석과 시장 장 마감 리뷰를 소셜 플랫폼에서 퍼뜨리기 좋은 1080px 롱 이미지로 변환하는 데 사용됩니다. 개별 종목과 시장 지수는 서로 독립된 두 가지 정보 구조를 사용하지만, DSA 브랜드, 저장소 식별자 `ZhuLinsen/daily_stock_analysis` 및 리스크 고지는 공유합니다. GitHub 영역에는 QR 코드를 두지 않습니다. Web과 데스크톱의 공유 이미지는 기본적으로 저장소에 내장된 샤오훙수(小红书) QR 코드와 닉네임 `@霸天土小豆`를 표시하며, 배포 설정으로 QR 코드와 계정 정보를 바꿀 수 있습니다.

## 런타임에 채워지는 방식

기존 알림 체인에서는 이미지 데이터를 수동으로 조립할 필요가 없습니다.

```text
개별 종목 AnalysisResult
  -> AnalysisResult.to_dict() 구조화 JSON + 안정적인 Markdown
  -> share_image가 JSON을 우선 읽고, Markdown은 호환 폴백
  -> 개별 종목 의사결정 카드 HTML
  -> wkhtmltoimage / markdown-to-file / Playwright로 PNG 출력

시장 지수 MarketOverview + market_light + LLM 장 마감 리뷰
  -> MarketAnalyzer가 market_review_payload + 안정적인 Markdown 생성
  -> share_image가 payload를 우선 읽고, Markdown은 호환 폴백
  -> 시장 장 마감 리뷰 카드 HTML
  -> wkhtmltoimage / markdown-to-file / Playwright로 PNG 출력
```

`MARKDOWN_TO_IMAGE_CHANNELS`, `MD2IMG_ENGINE`, `MARKDOWN_TO_IMAGE_MAX_CHARS`는 계속해서 어떤 알림 채널을 이미지로 변환할지, 어떤 엔진을 사용할지, 최대 입력 길이를 얼마로 할지 제어합니다. 변환에 실패하면 여전히 텍스트 알림으로 폴백합니다.

공유 이미지는 실행 환경에 해당 언어 글꼴이 있어야 합니다. 공식 Docker 이미지에는 Noto CJK 글꼴이 내장되어 있습니다. Debian/Ubuntu 소스 배포에서 기본 `wkhtmltoimage` 엔진을 사용하는 경우 `wkhtmltopdf fonts-noto-cjk`를 설치해야 합니다. 이미지 변환 도구만 설치하고 CJK 글꼴이 없으면 중국어나 한국어가 PNG에서 사라지고 숫자, 영어 및 테두리만 남을 수 있습니다.
`fonts-noto-cjk`는 Debian 글꼴 패키지 이름일 뿐, 일본어 리포트 언어가 새로 추가되었다는 의미가 아닙니다. 프로젝트의 리포트 출력은 여전히 `REPORT_LANGUAGE=zh|en|ko`만 지원합니다. 일본 개별 종목과 일본 시장 장 마감 리뷰의 일본어 원어 이름은 범용 Noto CJK fallback으로 처리되며, 페이지 언어는 선택한 리포트 언어를 그대로 따르고, `7203.T`나 `region=jp`에 따라 지원하지 않는 `ja` 출력으로 바뀌지 않습니다.

샤오훙수 브랜드에는 다음 선택적 설정을 사용합니다. 모두 비워 두면 저장소에 내장된 QR 코드와 닉네임 `@霸天土小豆`를 표시합니다. 사용자 정의 값을 하나라도 설정하면 이 사용자 정의 브랜드 정보 세트만 사용하여, 사용자 정의 계정과 기본 QR 코드가 섞이지 않도록 합니다.

```dotenv
SHARE_IMAGE_XIAOHONGSHU_URL=https://example.com/my-xiaohongshu
SHARE_IMAGE_XIAOHONGSHU_HANDLE=@내_계정
SHARE_IMAGE_XIAOHONGSHU_QR_PATH=assets/my-xiaohongshu-qr.png
```

QR 코드 경로는 절대 경로 또는 프로젝트 루트 기준 상대 경로를 지원하며, 고정(frozen) 데스크톱 백엔드도 PyInstaller 리소스 디렉터리에서 상대 경로를 해석합니다. 계정 URL은 `http://` 또는 `https://`만 허용합니다. QR 코드는 이미지 변환 시 내장 Data URI로 렌더링되므로 런타임 네트워크에 의존하지 않습니다. `SHARE_IMAGE_XIAOHONGSHU_QR_PATH`를 설정하지 않으면 소스 코드 및 데스크톱 패키지와 함께 배포되는 `src/assets/share_image/xiaohongshu_qr.jpg`로 일괄 폴백하므로, Web PNG와 데스크톱 Electron PNG 모두 QR 코드를 유지합니다. QR 코드 아래에는 샤오훙수 닉네임이 고정 표시되며(예: `小红书@霸天土小豆`), 과거 설정의 숫자 ID는 공유 이미지 렌더링에 사용되지 않습니다.

## Web 원클릭 공유

브라우저 버전의 과거 개별 종목 리포트, 시장 장 마감 리뷰 및 전체 리포트 서랍 오른쪽 위에는 모두 "공유" 버튼이 표시됩니다. 페이지가 리포트를 로드할 때는 이미지를 생성하지 않으며, 사용자가 "공유"를 클릭한 후에만 페이지가 `GET /api/v1/history/{record_id}/share-image`를 호출하여 필요에 따라 PNG를 생성하거나 캐시에서 읽습니다. 파일 공유를 지원하는 브라우저는 이미지가 준비되면 "다시 클릭하여 공유"를 안내하고, 두 번째 클릭으로 시스템 공유 패널을 동기적으로 열어 비동기 생성 과정 때문에 브라우저의 사용자 활성화 상태가 만료되는 것을 방지합니다. 다른 브라우저는 첫 생성이 완료되면 바로 PNG를 다운로드합니다. 시스템 공유 패널을 여는 데 실패하면, 사용자가 직접 취소한 경우를 제외하고 이미 생성된 PNG 다운로드로 자동 폴백합니다.

Electron 데스크톱에도 "공유" 버튼이 표시되지만, `wkhtmltoimage`, `markdown-to-file` 또는 Playwright를 추가로 배포하는 데 의존하지 않습니다. 사용자가 클릭하면 데스크톱 preload가 제한된 IPC를 통해 메인 프로세스가 로컬 `GET /api/v1/history/{record_id}/share-image-html`을 열게 하고, Electron에 내장된 숨겨진 Chromium 창으로 전체 페이지 높이만큼 PNG 스크린샷을 찍은 뒤 브라우저와 동일한 다운로드 폴백을 따릅니다. IPC는 양의 정수 레코드 ID만 허용하며, 메인 프로세스는 현재 데스크톱 창이 이번 실행 시 정해진 백엔드 origin(명시적으로 설정한 LAN `WEBUI_HOST` 포함)에만 요청하도록 허용합니다. HTML 응답은 CSP로 스크립트, 외부 리소스 및 네트워크 로드를 금지합니다.

Web 수동 생성은 `MARKDOWN_TO_IMAGE_CHANNELS`의 제한을 받지 않지만, 서버에는 여전히 사용 가능한 `MD2IMG_ENGINE`이 설정되어 있어야 합니다. 데스크톱 수동 생성은 Electron을 재사용하며 `MD2IMG_ENGINE`을 읽지 않습니다. Web에서 Playwright를 사용할 때는 먼저 다음을 실행합니다.

```bash
cd apps/dsa-web
npm ci
npx playwright install chromium
```

구조화 데이터는 이름, 동작, 점수, 가격, 시장 폭 및 섹터 등의 필드를 정확히 채우는 데 사용되며, Markdown은 여전히 기존 호출 호환과 계획, 리스크 등 텍스트 섹션을 담당합니다. 일부 과거 JSON은 실제로 존재하는 필드만 덮어쓰며, Markdown에 이미 있는 시세, 기술 참고 또는 실행 가격대를 비우지 않습니다. 템플릿은 점수로 동작을 스스로 추론하지 않으며, 가격이나 지표를 지어내지도 않습니다. 필드가 `N/A`, `-`, 빈 값이거나 해당 모듈이 없으면 관련 카드는 자동으로 숨겨집니다.

## 개별 종목 카드 필드 매핑

| 이미지 영역 | 프로젝트 필드 / 생성 출처 | 채우기 규칙 |
| --- | --- | --- |
| 종목명, 코드 | `AnalysisResult.name`, `AnalysisResult.code` | 구조화 필드를 직접 읽으며, Markdown 제목은 폴백으로만 사용 |
| 동작, 점수, 추세 | `action_label` / `operation_advice`, `sentiment_score`, `trend_prediction`, `confidence_level` | 최종 보정 결과를 사용하며, 점수 범위는 0–100이고 결론 신뢰도를 표시 |
| 핵심 결론 | `dashboard.core_conclusion.one_sentence` | 없으면 숨김 |
| 시장 스냅샷 | `market_snapshot` | 현재가/종가, 등락률, 거래량 비율, 회전율을 사용 가능한 필드에 따라 표시하며, 데이터 소스는 하단 고지에 포함 |
| 실행 계획 | `dashboard.battle_plan.sniper_points` | 이상적/확인 매수, 손절 및 첫 번째 목표 가격만 표시하며, 복잡한 트리거 조건은 전체 리포트에 유지 |
| 기술 참고 | `dashboard.data_perspective` | 이동평균선 상태, 추세 점수, MA5 이격도, 지지 및 저항을 표시. 구조화된 거래량 비율/회전율이 이미 스냅샷에 들어갔다면 장황한 거래량 설명을 중복 표시하지 않으며, 과거 기록에 구조화된 거래량 정보가 없으면 Markdown 대체를 유지 |
| 다음 관찰 사항 | `dashboard.phase_decision` | 행동 윈도, 다음 점검 시각 및 최대 2개의 관찰 조건을 표시 |
| 촉매와 리스크 | `dashboard.intelligence` | `positive_catalysts`와 `risk_alerts`를 각각 최대 2개의 짧은 요약으로 표시 |
| 보유 포지션 권고 | `core_conclusion.position_advice` | 미보유와 보유만 구분하며, 비중, 포지션 구축, 리스크 관리의 긴 글은 전체 리포트에 유지 |

템플릿은 프로젝트의 현재 중국어, 영어 및 한국어 리포트 레이블을 지원하며, 포스터 섹션, 지표 레이블 및 하단 고지는 리포트 언어를 따릅니다. 하나의 "의사결정 대시보드"에 종목이 하나만 있으면 자동으로 개별 종목 카드를 사용하고, 여러 종목이 포함되면 다종목 리포트 레이아웃을 유지하여 첫 번째 종목을 전체 리포트로 잘못 취급하지 않도록 합니다. `强烈买入`, `Strong Buy` 등 복합 동작은 전체 동작 레이블을 유지합니다.

## 시장 지수 카드 필드 매핑

| 이미지 영역 | 프로젝트 필드 / 생성 출처 | 채우기 규칙 |
| --- | --- | --- |
| 날짜, 시장 범위 | `MarketOverview.date`, 장 마감 리뷰 지역 | A주/미국 주식/홍콩 주식/일본 주식/한국 주식 시장 장 마감 리뷰 제목을 생성. 다중 시장 리포트는 `market_review_payload.markets`와 섹션별로 매칭 |
| 시장 신호 | `market_light.score`, `temperature_label`, `label`, `guidance` | 결정적인 시장 신호등 결과를 사용하며, 템플릿이 다시 점수를 매기지 않음 |
| 지수 성과 | `MarketOverview.indices`, `color_scheme` | 최대 4개 주요 지수의 최신 값과 등락률을 표시. 구조화 payload는 생성 시의 `green_up` / `red_up` 색상 의미를 저장 |
| 시장 폭 | `up_count`, `down_count`, `limit_up_count`, `limit_down_count`, `total_amount` | 데이터 소스가 지원하고 리포트에 구조화 데이터가 포함된 경우에만 표시 |
| 신호 분해 | `market_light.dimensions` | `available != false`인 결정적 점수만 표시하며, 지원하지 않는 차원의 자리 표시 점수 50을 실제 데이터로 취급하지 않음 |
| 강세/약세 섹터 | `sectors.top`, `sectors.bottom` | 상승 주도, 하락 주도를 각각 Top 3로 표시하며, 섹터 순위가 없는 시장은 자동으로 숨김 |
| 자금 관찰 | 장 마감 리뷰 "资金与情绪"(자금과 심리) 섹션 | 상승/하락 비율, 증분 거래대금 및 자금 스타일을 추려 내며, 거래대금이나 뉴스 추론을 순유입으로 위장하지 않음 |
| 중점 추적 | 장 마감 리뷰 "明日交易计划"(내일 거래 계획)의 관심/회피 방향 | 섹터 또는 테마를 각각 최대 2개 표시. 현재 payload에는 `leader_stocks`가 없으므로 중점 개별 종목을 지어내지 않음 |
| 내일 전략 | 장 마감 리뷰 "明日交易计划"(내일 거래 계획) 섹션 | 결론, 비중 범위 및 무효화 조건을 표시하며, 중점 추적과 중복하지 않음 |
| 리스크 안내 | 장 마감 리뷰 "风险提示"(리스크 안내) 섹션 | 최대 2개를 표시하며, 중복된 면책 문구는 걸러 냄 |

## 수동 채우기 또는 로컬 미리보기

템플릿은 여전히 프로젝트가 생성한 Markdown을 받으며, 새 체인은 `AnalysisResult.to_dict()` 또는 `market_review_payload`를 추가로 전달합니다. 호환 폴백만 디버깅하려면 최소한의 개별 종목 리포트를 준비할 수 있습니다(아래 Markdown의 중국어 제목과 레이블은 폴백 파서가 인식하는 리터럴이므로 원문을 유지합니다).

```markdown
## 🟢 贵州茅台 (600519)

> 2026-07-31 15:00 | 评分: **72** | 看多

### 📌 核心结论

**买入**: 趋势偏强，等待回踩支撑后分批执行。

| 持仓情况 | 操作建议 |
| --- | --- |
| 空仓者 | 等待回踩确认，不追高。 |
| 持仓者 | 继续持有，跌破止损位退出。 |

### 🎯 作战计划

| 点位类型 | 价格 |
| --- | --- |
| 理想买入点 | 1420-1450 |
| 次优买入点 | 1380-1400 |
| 止损位 | 1350 |
| 目标位 | 1580 |
```

HTML 미리보기 생성:

```python
from pathlib import Path
from src.share_image import ShareImageBranding, build_share_image_html

markdown_text = Path("reports/example.md").read_text(encoding="utf-8")
branding = ShareImageBranding(
    xiaohongshu_url="https://example.com/my-xiaohongshu",
    xiaohongshu_handle="@내_계정",
    xiaohongshu_qr_path="assets/my-xiaohongshu-qr.png",
)
html = build_share_image_html(markdown_text, branding=branding)
Path("share-preview.html").write_text(html, encoding="utf-8")
```

실제 실행 데이터로 미리 보려면 구조화 결과를 전달합니다.

```python
html = build_share_image_html(
    markdown_text,
    structured_payload=analysis_result.to_dict(),
)
```

실제 알림을 PNG로 변환할 때는 여전히 다음을 호출합니다.

```python
from src.md2img import markdown_to_image

png_bytes = markdown_to_image(
    markdown_text,
    structured_payload=analysis_result.to_dict(),
)
```

시장 지수 리포트는 `MarketAnalyzer`가 생성한 "盘面信号、指数结构、板块主线、消息催化、明日交易计划、风险提示"(시장 신호, 지수 구조, 섹터 주도 테마, 뉴스 촉매, 내일 거래 계획, 리스크 안내) 섹션을 그대로 사용해야 합니다. 외부에서 별도의 필드 이름 체계를 만들지 않는 것이 좋으며, 그렇게 하면 템플릿은 필드가 누락된 것으로 처리합니다.

## 시각 및 내용 경계

- 등락 색상은 구조화 payload에 저장된 `color_scheme`을 우선 사용하며, 과거 기록은 최종 리포트의 색상 표시에서 복원합니다. 템플릿은 시장 지역별로 등락 색상을 하드코딩하지 않습니다.
- 공유 이미지의 매수, 손절 및 목표는 훑어볼 수 있는 가격이나 "안정화 대기"만 유지하며, 전체 조건은 항상 원본 리포트에 유지됩니다.
- 실제 가격 시계열이 없으면 가짜 K선을 그리지 않으며, 상단에는 데이터가 아닌 브랜드 광택 효과만 남깁니다.
- 샤오훙수 URL, 닉네임 및 QR 코드 경로는 런타임 설정으로 덮어쓸 수 있습니다. QR 코드 아래에는 닉네임만 표시하며 숫자 ID는 표시하지 않습니다. 모두 비워 두면 내장 닉네임 `@霸天土小豆`와 저장소 내장 QR 코드를 사용합니다. GitHub에는 저장소 식별자 `ZhuLinsen/daily_stock_analysis`를 고정 표시하며 QR 코드를 생성하지 않습니다.
- 시장 지수 리포트는 핵심 모듈이 성공적으로 추출되면 전체 Markdown을 중복으로 덧붙이지 않습니다. 추가 상세 섹션은 원본 리포트에 유지되며, 공유 이미지는 구조화된 요약만 보여 줍니다.
- 이미지 하단에는 "AI 生成，仅供研究交流，不构成投资建议"(AI 생성, 연구·교류 목적으로만 제공되며 투자 권유가 아님)라는 문구가 고정 표시됩니다(중국어 리포트 기준, 리포트 언어에 따라 해당 언어로 표시).
