# FXMacroData 거시경제 데이터 도구

주식 분석 및 채팅 Agent의 도구 레지스트리에 FXMacroData가 연동되어 있습니다. USD 데이터 카탈로그, 최근 90일간의 지표 이력과 발표 캘린더는 키, 계정, 신용카드 없이 무료로 사용할 수 있습니다.

선택 사항인 인증 데이터가 필요하면 애플리케이션을 실행하는 환경에 `FXMACRODATA_API_KEY`를 설정하세요. GitHub Actions로 정기 분석을 실행하는 경우 이를 저장소 Secret `FXMACRODATA_API_KEY`로 저장하면 `00-daily-analysis.yml`이 분석 단계 환경으로 매핑합니다. 키는 도구 파라미터, 모델 컨텍스트 또는 응답에 포함되지 않습니다. Agent 모드를 활성화하면 `fxmacrodata_data_catalogue`(`currency=USD`), `fxmacrodata_indicator_history`(`currency=USD, indicator=policy_rate`) 및 `fxmacrodata_release_calendar`를 조회할 수 있습니다.

멀티 Agent 모드에서는 정보(인텔리전스) Agent의 네이티브 도구 허용 목록이 고정 클라이언트 v0.1.0 스냅샷의 72개 작업 전체를 제공하며, 리스크 및 포트폴리오 Agent는 발표, 거시경제 및 교차 시장 리스크와 관련된 작업을 제공합니다. 각 전문 Agent는 여전히 기존의 도구 접근 제한을 따릅니다. Codex App Server 채팅 백엔드는 제거되었으며, FXMacroData는 기본 채팅 백엔드와 리포트 Agent를 통해 계속 사용됩니다.

연동은 공개 API의 원본 데이터, 발표 시각, 출처 및 추정 시각 표시를 그대로 유지합니다. `records`는 표시용 부가 뷰입니다. 시장 컨센서스, 공식 전망과 FXMacroData가 생성한 예측은 서로 구분하여 유지합니다. 데이터를 사용할 수 없을 때는 명확한 상태를 반환하며, 모의 데이터를 채워 넣지 않습니다.

고정 클라이언트 v0.1.0 내장 스냅샷의 23개 REST 작업 및 49개 MCP 도구에 대한 작업 표, 파라미터, 설치 및 테스트 안내는 [English guide](FXMACRODATA_EN.md)를 참고하세요. 두 문서는 동일한 기능을 함께 설명하며, 전체 작업 이름은 영어로 유지합니다.

[FXMacroData](https://fxmacrodata.com/?utm_source=github&utm_medium=referral&utm_campaign=open_source_integrations&utm_content=daily_stock_analysis_readme) · [API 문서](https://fxmacrodata.com/documentation/reference?utm_source=github&utm_medium=referral&utm_campaign=open_source_integrations&utm_content=daily_stock_analysis_docs)
