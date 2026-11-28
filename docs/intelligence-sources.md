# 뉴스 / 인텔리전스 소스 MVP

Issue #1707의 첫 버전 기능은 "규정을 준수하는 뉴스 소스 수집, 로컬 축적, 조회 가능한 근거"에 집중하며, RSS/Atom을 온디맨드 검색 의미에 섞지 않고 기본적으로 독립 여론 페이지도 추가하지 않습니다.

## 기능 범위

- RSS / Atom HTTP(S) 뉴스 소스 설정을 지원합니다.
- NewsNow HTTP JSON 소스를 지원하며, 차이롄서(财联社) 인기, 쉐추(雪球) 인기 종목, 월스트리트견문(华尔街见闻) 속보, 진스데이터(金十数据), 거룽후이(格隆汇) 이벤트 등 주요 금융 소스가 기본 내장되어 있습니다.
- 내장 RSS/Atom/NewsNow 템플릿 조회를 지원하며, 템플릿에서 테스트 가능하고 활성화/비활성화할 수 있는 뉴스 소스를 생성할 수 있습니다. 내장 기본 소스 전체를 원클릭으로 생성할 수도 있습니다.
- 뉴스 소스 설정, 활성화 상태, 범위 및 최근 수집 상태를 저장합니다.
- 수집된 항목은 `intelligence_items`에 저장되며, 제목, 요약, URL, 출처, 발행 시각, 수집 시각, 시장 및 범위를 보관합니다.
- URL로 중복을 제거하며, URL이 없는 항목은 `no-url:intel:<hash>` 대체 키를 사용합니다.
- `symbol` / `market` / `sector` 범위와 `cn` / `hk` / `us` / `jp` / `kr` / `tw` / `global` 시장 표시를 지원합니다.
- 수집 배치 처리는 fail-open 방식을 사용하여, 단일 소스 실패가 다른 소스나 주 분석 체인을 막지 않습니다.
- retention 정리를 지원하여 뉴스 풀이 무한히 커지는 것을 방지합니다.

## 보안 경계

사용자 정의 URL은 기본 검증을 거칩니다.

- 절대 `http` / `https` URL만 허용합니다.
- URL에 username/password를 포함하는 것을 금지합니다.
- `localhost`, `.local`, 루프백 주소, 내부망 주소, 링크 로컬 주소, 예약 주소, 공유 주소 대역 및 멀티캐스트 주소를 금지합니다.
- 해석 및 수집 단계에서는 환경 프록시(예: `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`)를 명시적으로 비활성화하여 환경 프록시를 통해 검증 경계를 우회하는 것을 방지합니다.
- 실제 연결 단계에서 대상 호스트의 DNS 해석 결과를 다시 검증하여, 검증 후 해석이 제한된 주소로 바뀌는 것을 방지합니다.
- 리디렉션 후 최종 URL도 다시 검증합니다.
- 오류 메시지에서 일반적인 `token` / `key` / `secret` 쿼리 파라미터를 마스킹합니다.

명시적 비목표: 크롤링 방지 우회, 로그인 모의, Cookie 수집 또는 비인가 포털 직접 수집은 하지 않습니다.

## 설정 항목

```env
NEWS_INTEL_RETENTION_DAYS=30
NEWS_INTEL_FETCH_TIMEOUT_SEC=8
NEWS_INTEL_MAX_ITEMS_PER_SOURCE=50
NEWS_INTEL_AUTO_FETCH_ENABLED=false
NEWSNOW_BASE_URL=https://newsnow.busiyi.world
```

`NEWSNOW_BASE_URL`은 `GET {NEWSNOW_BASE_URL}/api/s?id=<source_id>`를 조합하는 데 사용됩니다.

`NEWS_INTEL_AUTO_FETCH_ENABLED`는 기본적으로 꺼져 있습니다. `true`로 설정하면 개별 종목 분석, Agent 분석 및 시장 지수 장 마감 리뷰가 로컬 뉴스 풀을 읽기 전에 fail-open 자동 새로고침을 한 번 실행합니다. 내장 뉴스 소스가 없으면 기본 소스를 자동으로 생성하고 활성화하며, 이미 있지만 비활성화된 내장 기본 소스는 다시 활성화한 다음, 활성화된 모든 소스를 수집하여 `intelligence_items`에 기록합니다. 종목마다 외부 사이트에 반복 요청하는 것을 피하기 위해 실행 프로세스 내에서 60분 쿨다운이 있으며, 쿨다운 동안에는 로컬 DB 데이터를 재사용합니다.

**외부 의존성 호환성 안내:**

- **공식 프로젝트 및 배포 가이드**: https://github.com/qqhann/newsnow
- **현재 기본값** `https://newsnow.busiyi.world`는 공개 예시 인스턴스이며 **공식 배포가 아니므로** 다음과 같은 위험이 있습니다.
  - 공식 유지보수, 속도 제한 또는 서비스 중단으로 사용할 수 없게 될 수 있습니다
  - 안정성, 신뢰성 또는 데이터 정확성을 보장하지 않으며, 데모 및 테스트 용도로만 사용됩니다
  - 모든 사용자가 같은 공개 인스턴스를 가리키므로 속도 제한에 걸릴 수 있습니다
- **프로덕션 환경에서는 강력히 권장**: 안정성과 데이터 신뢰성을 확보하기 위해 NewsNow 인스턴스를 자체 구축하거나, 통제 가능함이 확인된 사설/기업 배포에 연결하세요

**API 계약 호환성 검증(배포 전 필수):**

- 기본 접근 가능성과 반환 형식 검증:
  ```bash
  curl -sS "${NEWSNOW_BASE_URL}/api/s?id=cls-hot" | python -c "import sys, json; data=json.load(sys.stdin); assert isinstance(data, dict) and isinstance(data.get('items'), list); print('OK')"
  ```
- 세부 필드 호환성은 자동화 테스트 `test_newsnow_source_fetches_json_items`를 참고하세요. `status`, `id`, `items[].title`, `items[].url`/`mobileUrl`, `items[].pubDate`/`items[].extra.date` 등의 필드를 다룹니다
- **배포 인스턴스는 자동화 출시 보장 범위에 포함되지 않습니다**. 공개 예시 인스턴스에 의존한다면 배포 전에 반드시 실제 프로덕션 환경에서 위 검증을 실행하세요

## API

모든 인터페이스는 `/api/v1/intelligence` 아래에 있습니다.

- `POST /sources`: 뉴스 소스 생성.
- `GET /sources`: 뉴스 소스 조회.
- `GET /sources/templates?market=hk`: 내장 뉴스 소스 템플릿 조회.
- `POST /sources/templates/{template_id}`: 내장 템플릿에서 뉴스 소스를 생성하며, 이름, 활성화 상태, 범위 및 설명을 덮어쓸 수 있습니다.
- `POST /sources/defaults`: 내장 기본 소스 전체를 원클릭으로 생성합니다. 인터페이스는 멱등적이며, 같은 이름의 소스가 이미 있으면 `created=false`를 반환하고 중복 삽입하지 않습니다. `enabled`를 전달하지 않으면 기본적으로 `false`로 생성되며, 기본 활성화가 필요하면 `{ "enabled": true }`를 전달할 수 있습니다.
- `POST /sources/test`: payload를 테스트하며, DB에 저장하지 않습니다.
- `POST /sources/{source_id}/fetch?dry_run=false`: 단일 소스 수집.
- `POST /sources/fetch-enabled`: 활성화된 모든 소스를 fail-open으로 수집.
- `GET /items?scope_type=market&market=cn&days=7`: 뉴스 항목 조회.

로컬 `.env`, Docker 또는 환경 변수를 명시적으로 전달하는 다른 실행 환경에서 "소스 생성 -> 수집 -> 저장 -> 분석 사용"을 자동으로 완료하려면 다음을 설정하세요.

```env
NEWS_INTEL_AUTO_FETCH_ENABLED=true
```

이 스위치는 사용자가 런타임에 설정된 외부 RSS/Atom/NewsNow HTTP 소스에 접근하는 것에 명시적으로 동의함을 의미합니다. 기본적으로 꺼져 있는 이유는 확인되지 않은 외부 요청, 공개 NewsNow 예시 인스턴스의 부하 및 분석 prompt 입력 변화를 피하기 위해서입니다.

> 안내: 이 스위치는 실제 실행 프로세스의 환경 변수에서 보일 때만 적용됩니다. 저장소에 기본 포함된 `00-daily-analysis.yml`은 `env`에 allowlist 매핑 전략을 사용하므로, 매핑에 명시적으로 포함되지 않으면 저장소 Variables/Secrets에 같은 이름의 변수를 설정해도 실행 환경에 주입되지 않습니다. 따라서 기본 workflow에서는 이 스위치를 자동으로 받지 않습니다. 저장소에 포함된 일일 분석 작업에서 이 기능을 켜려면 workflow에 이 변수 전달을 명시적으로 추가하거나, 로컬/Docker에서 환경 변수를 직접 설정하여 실행하세요.

## NewsNow 기본 소스

NewsNow는 RSS가 아니라 핫이슈 집계 플랫폼입니다. DSA는 HTTP API로 그 JSON 응답을 직접 읽으며, MCP가 필요하지 않습니다.

```text
GET {NEWSNOW_BASE_URL}/api/s?id=cls-hot
```

이 PR은 먼저 다음 금융 관련 기본 소스를 연동하여 "소스 설정 -> 수집 -> 저장 -> 분석 읽기" 흐름이 끝까지 동작하도록 합니다.

- `cls-hot`: 차이롄서(财联社) 인기, A주 및 테마 이슈 중심.
- `xueqiu-hotstock`: 쉐추(雪球) 인기 종목, 개별 종목 관심도 중심.
- `wallstreetcn-quick`: 월스트리트견문(华尔街见闻) 속보, 거시경제, 원자재 및 시장 이벤트 중심.
- `jin10`: 진스데이터(金十数据), 글로벌 거시경제 및 해외 시장 이벤트 중심.
- `gelonghui`: 거룽후이(格隆汇) 이벤트, 홍콩 주식 및 중국 해외 상장주 맥락 중심.

더 많은 중국 국내 플랫폼이 필요하면 `POST /sources`로 NewsNow 소스를 계속 수동 추가할 수 있습니다. `source_type=newsnow`, `url`에는 `https://<your-newsnow>/api/s?id=<source_id>`를 입력합니다. RSS를 더 선호한다면 RSSHub 등 규정을 준수하는 RSS 소스를 `source_type=rss`로 계속 연동할 수도 있습니다.

## 향후 연동 제안

첫 버전 기준 위에서 분석 체인은 로컬 뉴스 풀을 best-effort로 읽습니다.

- 개별 종목 전통 분석은 `symbol=<종목 코드>`의 뉴스를 우선 읽고, 같은 시장의 `market` 수준 뉴스를 보충합니다. 내용은 기존 `news_context`에 추가되며, AnalysisContextPack 요약 및 과거 `news_content`와 함께 저장됩니다.
- Agent 분석도 마찬가지로 `news_context`를 통해 로컬 뉴스 근거를 주입하여, Agent가 이미 축적된 뉴스를 보기 위해 다시 검색해야 하는 일을 피합니다.
- 시장 지수 장 마감 리뷰는 같은 시장의 `market` 수준 뉴스를 시장 뉴스 목록에 병합하며, Prompt, 구조화 payload 및 리포트 news 필드 모두에서 출처 링크를 볼 수 있습니다.
- `NEWS_INTEL_AUTO_FETCH_ENABLED=true`이면 위 진입점은 먼저 fail-open으로 로컬 뉴스 풀을 자동 새로고침하며, 새로고침 실패가 분석을 막지 않습니다.
- 이번 기능은 로컬 뉴스 사용 경로만 추가하며, 모델명, provider/base URL, 기본 모델 전략, 폴백 전략, `save_context_snapshot` 이전 정리 로직 또는 런타임 설정 의미를 변경하지 않습니다. 기존 배포 설정과 호환되며, 롤백 방법은 로컬 뉴스 연동 진입점을 제거하거나 로컬 뉴스 소스 설정/데이터를 삭제하는 것입니다.

이후 PR에서 NewsNow HTTP provider, 리포트 evidence 표시 및 Web 설정/리포트 조회 진입점을 계속 개선할 수 있습니다.

## 호환성 및 롤백 안내(Issue #1707)

- 이 기능은 서드파티 LLM provider 의미를 변경하지 않으며, provider/model/base URL/기본 모델 전략/런타임 라우팅 또는 설정 마이그레이션 분기를 추가하지 않습니다.
- 구조화 검사 안내에서 언급된 모델/API 호환 위험은 이번 변경에 해당하지 않습니다. `news_context` 주입 체인은 기존 LLM 분석 입력 구성 흐름(`src/core/pipeline.py`, `src/market_analyzer.py`, `src/analyzer.py`)만 재사용하며, `.env` 쓰기, 저장 전 정리, 비우기/되채우기 로직을 추가하지 않습니다.
- 롤백 방법: 이 PR을 `revert`합니다. 설정만 강등하려면 로컬 뉴스 소스 설정(`sources` 테이블과 기존 `intelligence_items` 데이터 포함)을 비활성화하고 제거하면 되며, 기존 모델, provider 또는 기타 과거 분석 체인에는 영향이 없습니다.

## PR 설명에 재사용 가능한 내용(Issue #1707)

- Refs: `#1707`
- 호환성 결론: 이번에는 로컬 뉴스 사용 체인만 추가하며, 모델명/provider/base URL/기본 모델 전략/폴백 전략/저장 전 정리 로직/런타임 설정 마이그레이션을 변경하지 않습니다. `news_context`와 `market_review_payload`의 확장은 best-effort 추가이며, 기존 계약과 호환성 경계에 영향을 주지 않습니다.
- 롤백 방안: 최소 롤백 경로는 `revert this PR`입니다. 연동만 강등하려면 런타임에 로컬 뉴스 소스(`sources`와 `intelligence_items`)를 비활성화하고 정리하면 됩니다.
