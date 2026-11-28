# Tushare 종목 목록 수집 도구 사용 안내

## 기능 개요

Tushare Pro에서 A주, 홍콩 주식, 미국 주식 목록 정보를 가져와 로컬에 CSV 파일로 저장합니다.

## 빠른 시작

### 1. Token 설정

프로젝트 루트 디렉터리의 `.env` 파일에 Tushare Token을 추가합니다.

```bash
TUSHARE_TOKEN=발급받은_tushare_token
```

> Token 발급: [Tushare Pro](https://tushare.pro/weborder/#/login)에 접속하여 가입 후 발급받으세요

### 2. 스크립트 실행

```bash
python3 scripts/fetch_tushare_stock_list.py
```

A주 종목명 상태를 보정하려면 `--a-rk`를 추가할 수 있습니다. 스크립트는 `stock_basic`을 기본 출처로 유지하면서, `rt_k`로 `XD`, `XR`, `DR`, `N`, `C` 접두사가 붙은 종목명을 보충하고, 결과를 `data/stock_list_a.csv`에 덮어씁니다.

```bash
python3 scripts/fetch_tushare_stock_list.py --a-rk
```

### 3. 출력 확인

데이터는 `data/` 디렉터리에 저장됩니다.

```
data/
├── stock_list_a.csv       # A주 목록(--a-rk 사용 시 보정된 종목명)
├── stock_list_hk.csv      # 홍콩 주식 목록
├── stock_list_us.csv      # 미국 주식 목록
└── README_stock_list.md   # 데이터 설명 문서
```

## 기능 특징

✅ **자동 페이지 나누기**: 미국 주식 데이터를 자동으로 페이지 단위로 읽음(페이지당 5000건)
✅ **스마트 속도 제한**: 요청 사이마다 5-10초 무작위 대기
✅ **오류 처리**: 한 시장이 실패해도 다른 시장에 영향 없음
✅ **진행 상황 표시**: 읽기 진행률을 실시간으로 표시
✅ **자동 문서화**: 상세한 데이터 설명 문서 생성

## 시장 안내

| 시장 | 인터페이스 | 포인트 요구 | 데이터 양 |
|------|------|----------|--------|
| A주 | stock_basic | 2000포인트 | ~5000종목 |
| 홍콩 주식 | hk_basic | 2000포인트 | ~2000종목 |
| 미국 주식 | us_basic | 120 체험/5000 정식 | ~10000종목 |

## 출력 파일 형식

### A주(stock_list_a.csv)

`--a-rk`를 실행하면 이 파일에 보정된 A주 종목명이 기록됩니다.

```csv
ts_code,symbol,name,area,industry,market,exchange,list_date,...
000001.SZ,000001,平安银行,深圳,银行,主板,SZSE,19910403,...
600519.SH,600519,贵州茅台,贵州,白酒,主板,SSE,20010827,...
```

### 홍콩 주식(stock_list_hk.csv)

```csv
ts_code,name,fullname,market,list_date,trade_unit,curr_type,...
00700.HK,腾讯控股,腾讯控股有限公司,主板,20040616,100,HKD,...
00005.HK,汇丰控股,汇丰控股有限公司,主板,19750401,100,HKD,...
```

### 미국 주식(stock_list_us.csv)

```csv
ts_code,name,enname,classify,list_date,...
AAPL,苹果,Apple Inc.,EQT,19801212,...
TSLA,特斯拉,Tesla Inc.,EQT,20100629,...
BABA,阿里巴巴,Alibaba Group,ADR,20140919,...
```

## 사용 예시

### Python으로 데이터 읽기

```python
import pandas as pd

# A주 읽기
a_stocks = pd.read_csv('data/stock_list_a.csv')
print(f"A주 종목 수: {len(a_stocks)}")

# 메인보드 종목 필터링(데이터 값 '主板' = 메인보드)
main_board = a_stocks[a_stocks['market'] == '主板']
print(f"메인보드 종목 수: {len(main_board)}")

# 특정 종목 찾기
stock = a_stocks[a_stocks['ts_code'] == '600519.SH']
print(stock[['name', 'industry', 'list_date']])
```

### 종목 자동 완성 인덱스 새로고침

원클릭 새로고침 스크립트를 바로 사용하는 것을 권장합니다. 이 스크립트는 기본적으로 A주를 수집할 때 `--a-rk`를 사용한 다음, 자동 완성 인덱스를 생성하고 동기화합니다.

```bash
pip install -r requirements.txt
python3 scripts/refresh_stock_index.py
```

자동 완성 인덱스 생성은 중국어 종목의 전체 병음과 병음 이니셜 필드를 기록하기 위해 `pypinyin`에 의존합니다. 이 의존성이 없으면 병음 검색을 지원하지 못하는 강등된 인덱스가 생성되는 것을 피하기 위해 스크립트가 바로 실패합니다.

CSV만 따로 업데이트하려면 먼저 데이터를 수집합니다.

```bash
python3 scripts/fetch_tushare_stock_list.py --a-rk
```

이미 새 CSV가 있고 인덱스만 다시 생성하려면:

```bash
python3 scripts/generate_index_from_csv.py --test  # 먼저 테스트
python3 scripts/generate_index_from_csv.py         # 확인 후 생성
```

### 로컬 클라이언트의 최신 인덱스 자동 수신

새 버전 클라이언트는 기본적으로 프로젝트 GitHub `main` 브랜치에서 최신 `apps/dsa-web/public/stocks.index.json`을 읽어 로컬 `data/cache/stocks.index.json`에 캐시합니다. 프런트엔드는 여전히 로컬 `/stocks.index.json`에 접근하므로, GitHub에 직접 교차 출처 요청을 보낼 필요가 없습니다.

원격 인덱스 주소, 확인 빈도 및 네트워크 타임아웃은 시스템 내장 값이며 사용자 설정 항목을 제공하지 않습니다. 사용자는 활성화 여부만 결정하면 됩니다.

```bash
STOCK_INDEX_REMOTE_UPDATE_ENABLED=true
```

기본적으로 켜져 있을 때 시스템은 최대 48시간마다 한 번 업데이트를 확인합니다. 실행 환경에서 GitHub raw에 접근할 수 없거나, 요청이 타임아웃되거나, 반환 내용이 유효한 종목 인덱스가 아니면 애플리케이션은 기존 캐시를 유지합니다. 원격 캐시가 없으면 애플리케이션과 함께 패키징된 내장 인덱스를 계속 사용합니다. 원격 업데이트 실패는 WebUI 시작, 종목 자동 완성 또는 분석 흐름을 막지 않습니다. 연속 실패가 시스템 내장 임곗값에 도달하면 다음 48시간 윈도까지 이 프로세스 내에서 재시도를 일시 중지합니다.

## 주의 사항

1. **포인트 요구**: 계정 포인트가 충분한지 확인하세요(A주/홍콩 주식 2000, 미국 주식 120 체험)
2. **요청 제한**: API의 분당 요청 횟수 제한에 주의하세요
3. **데이터 업데이트**: 유지 관리자는 3일마다 한 번 새로고침하여 저장소에 커밋하는 것을 권장합니다. 로컬 클라이언트는 기본적으로 최대 48시간마다 한 번 GitHub `main`의 인덱스 업데이트를 확인합니다. 이후 GitHub Actions workflow로 새로고침과 PR 제출을 자동화할 수 있습니다
4. **네트워크 연결**: 안정적인 네트워크 연결이 필요합니다

## 자주 묻는 질문

### Q: "未找到 TUSHARE_TOKEN"(TUSHARE_TOKEN을 찾을 수 없음) 메시지가 표시되나요?
**A**: `.env` 파일에 `TUSHARE_TOKEN=발급받은_token`을 설정하세요

### Q: "账号积分不足"(계정 포인트 부족) 메시지가 표시되나요?
**A**:
- A주/홍콩 주식은 2000포인트가 필요합니다
- 미국 주식은 120포인트로 체험, 5000포인트로 정식 권한을 얻습니다
- https://tushare.pro 에 접속하여 포인트 획득 방법을 확인하세요

### Q: 읽기에 실패하면 어떻게 하나요?
**A**:
1. 네트워크 연결을 확인하세요
2. Token이 올바른지 확인하세요
3. 계정 포인트가 충분한지 확인하세요
4. 현재 스크립트는 자동으로 재시도하지 않습니다. 한 번의 요청이 실패하면 오류를 출력하고 종료하므로, 원인을 확인한 후 다시 실행하세요

### Q: 데이터 업데이트 빈도는?
**A**: 유지 관리자의 로컬 CSV와 저장소 인덱스는 3일마다 한 번 업데이트하여 저장소에 커밋하는 것을 권장합니다. ST 해제/종목명 변경 등 영향이 큰 이벤트가 있으면 임시로 새로고침할 수 있습니다. 향후 GitHub Actions workflow로 새로고침과 PR 제출을 자동화할 수 있습니다. 일반 로컬 클라이언트의 경우 시스템은 기본적으로 최대 48시간마다 한 번 GitHub `main`에서 최신 인덱스를 확인합니다.

### Q: GitHub raw에 접근할 수 없으면 사용에 영향이 있나요?
**A**: 없습니다. 원격 인덱스 업데이트는 best-effort입니다. 실패하면 기존 원격 캐시 또는 애플리케이션과 함께 패키징된 내장 인덱스를 계속 사용합니다. 인덱스를 전혀 사용할 수 없으면 Web 자동 완성은 기존 fallback으로 전환되며, 종목 코드는 여전히 수동으로 입력할 수 있습니다.

## 관련 링크

- [Tushare 공식 사이트](https://tushare.pro)
- [Tushare 문서](https://tushare.pro/document/2)
- [포인트 획득 방법](https://tushare.pro/document/1)
- [API 데이터 디버깅](https://tushare.pro/document/2)
