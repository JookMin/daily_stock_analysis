# TickPlus 연동(A주 / ETF 최우선 추천)

[TickPlus 가입](http://www.tickplus.org/register?reg=5433cf922395) 후 콘솔에서 본인의 API Key를 발급받으세요.
이 링크는 프로젝트 제휴 홍보 링크이며, 가입 귀속 및 리베이트 규칙은 플랫폼의 확인을 기준으로 합니다.

```dotenv
TICKPLUS_API_KEY=your_tickplus_key
TICKPLUS_PRIORITY=0
```

로컬 / Docker에서는 환경 변수 또는 `.env`로 설정하며, Web 설정 관리에서도 TickPlus API Key를 입력할 수 있습니다.
GitHub Actions에서는 같은 이름의 Secret `TICKPLUS_API_KEY`를 사용하며, 우선순위는 같은 이름의 Variable `TICKPLUS_PRIORITY`로 지정할 수 있습니다. `REALTIME_SOURCE_PRIORITY` Variable을 설정하지 않으면 워크플로는 빈 값을 유지하고 런타임이 자동으로 TickPlus를 최우선으로 사용합니다. 명시적으로 설정하면 사용자가 지정한 순서를 유지합니다.
테스트 Key나 개인 Key를 코드, README, 로그 또는 공개 설정에 기록하지 마세요.

- 일반 A주 / ETF 일봉: 설정 후 기본적으로 TickPlus를 우선 시도하며(우선순위 0, 같은 값이면 내장 소스보다 앞섬), 실패하면 기존 체인을 따라 폴백합니다.
- ETF 로테이션: `dividend=2` 전방 수정주가(前复权) 인스턴스를 별도로 생성하여, 일반 주식 / ETF 분석은 수정하지 않은 가격을 유지하며 공유 데이터 소스는 변경하지 않습니다.
- 일괄 실시간 사전 조회: 주식 / ETF로 그룹을 나누어 배치당 최대 100개, 현재 관심 종목만 요청하며 30초간 캐시하고 반환 시 복사하여 분석 간 오염을 방지합니다.
- 실시간 시세: `REALTIME_SOURCE_PRIORITY`를 명시적으로 설정하지 않은 경우 Key를 설정하면 `tickplus`를 자동으로 맨 앞에 둡니다. 명시적으로 설정하면 사용자 순서를 유지합니다. 최우선으로 사용하려면 `REALTIME_SOURCE_PRIORITY=tickplus,tencent,akshare_sina,efinance,akshare_em`으로 설정할 수 있습니다.
- 일봉은 Basic `daykline`, `period=1d`, `dividend=1`(수정하지 않음)을 사용합니다. 실시간은 `fullfactor`(시세 지표)를 우선 사용하고 실패하면 `fullquotes`를 사용하며, 종목명은 `list`를 사용하고 캐시합니다.
- 거래량은 수(手) 단위에서 주 단위로 변환하고, 거래대금은 위안 단위를 유지하며, 등락률은 전일 종가를 기준으로 계산합니다. `fullfactor`는 거래량 비율, 회전율, 진폭, 시가총액 및 A주 PE / PB를 제공하며, 이 백분율 값은 이미 퍼센트이므로 100을 다시 곱하지 않습니다. ETF의 PE / PB 센티널 0 값은 결측으로 유지하며 주식 밸류에이션으로 취급하지 않습니다.
- 현재 연동 범위는 상하이·선전·베이징 A주 및 ETF입니다. 접두사 없는 `000001` / `000016` 등 지수와 코드가 같은 종목은 주식으로 처리하며, 명시적인 지수 식별자가 있을 때만 기존 지수 체인으로 들어갑니다. 등록된 지수는 기존 고정 라우팅을 사용하며, 홍콩·미국 주식 및 기타 해외 시장은 기존 소스를 계속 사용합니다. WebSocket, 틱 단위 체결 및 재무 인터페이스는 연동하지 않았습니다.
- 요청 타임아웃은 15초이며, 네트워크 / HTTP / 권한 응답 오류 후에는 인터페이스별로 60초간 쿨다운하여 일괄 작업이 요청을 반복 소모하지 않도록 합니다. 오류 메시지에 token이 포함된 URL은 출력하지 않습니다.
- 베이징증권거래소는 현재의 `92xxxx` 신규 코드 사용을 권장합니다. 샘플 테스트한 구 코드 `834185` / `830799` / `430047`의 지표 인터페이스는 시세를 반환하지 않았으며, 연동 시 신구 코드 매핑을 자동으로 추측하지 않습니다. 거래 정지 / 유효한 현재가가 없을 때 0 가격이나 전일 종가를 실시간 시세로 위장하지 않습니다.
- 요금제 한도, 빈도 제한 및 Key 유효 기간은 플랫폼이 결정하며, 이 프로젝트는 무제한 한도를 전제로 하지 않습니다.

공식 인터페이스 참고: [TickPlus 튜토리얼](http://www.tickplus.org/tutorial). [공식 SDK의 BasicApi](https://github.com/tickplusx/TickPlusSkill/blob/main/tickplus/scripts/api/BasicApi.py)와 실측으로 지표 인터페이스가 `fullfactor`임을 확인했습니다. 온라인 튜토리얼의 `fullmetric`은 현재 존재하지 않는다는 응답을 반환하므로 연동 시 해당 경로를 사용하지 않았습니다. 공식 문서는 현재 HTTP API를 사용하므로, 플랫폼의 실제 지원 상황에 맞게 배포하세요.

## English

Register through the project link above and configure your own `TICKPLUS_API_KEY`.
Ordinary daily bars use unadjusted prices; ETF rotation uses an isolated forward-adjusted instance. Volume is converted from lots to shares. TickPlus
is tried first for ordinary mainland stocks and ETFs at the default priority. Explicit
realtime priority overrides are respected. Registered indices and overseas routes
are unchanged. Failed requests fall back to existing providers; HTTP/network errors
trigger a per-endpoint 60-second cooldown. Realtime uses `fullfactor` with `fullquotes` fallback; batches separate stocks and ETFs (up to 100 symbols) and cache for 30 seconds. Never publish a test or personal API key.
