# 문서 센터

프로젝트 문서의 진입점입니다. README는 프로젝트 개요와 빠른 시작을 담당하며, 더 완전한 설정, 배포, 기능 설명, 문제 해결 내용은 여기에서 시작합니다.

## 시나리오별 선택

| 하고 싶은 것 | 먼저 볼 문서 | 이어서 볼 문서 |
| --- | --- | --- |
| 프로젝트로 무엇을 할 수 있는지 빠르게 알아보기 | [README](../README.md) | [전체 설정 및 배포 가이드](full-guide.md) |
| 프로젝트를 처음 실행해 보기 | [초보자용 클라이언트 설치 및 설정](beginner-client-setup.md) | [전체 설정 및 배포 가이드](full-guide.md) |
| 대형 모델 채널 설정 | [LLM 설정 가이드](LLM_CONFIG_GUIDE.md) | [LLM 서비스 제공자 설정 가이드](llm-providers.md)(xAI Grok 직접 연결 포함) |
| 푸시 알림 설정 | [알림 기능 기준](notifications.md) | [전체 설정 및 배포 가이드](full-guide.md) |
| 서버 또는 클라우드 플랫폼에 배포 | [배포 가이드](DEPLOY.md) | [클라우드 WebUI 배포](deploy-webui-cloud.md), [Zeabur 배포](docker/zeabur-deployment.md) |
| Bot / IM 연동 사용 | [Bot 명령과 연동](bot-command.md) | [Bot 플랫폼 설정](bot/), [Grok Bot 연동](grok-bot-integration.md) |
| 실행 문제 해결 | [FAQ](FAQ.md) | [변경 로그](CHANGELOG.md) |
| 데이터 소스 실패 또는 성능 저하 처리 | [데이터 소스 안정성 및 장애 처리 도해](data-source-stability.md) | [FAQ](FAQ.md) |
| 특정 시장에서 어떤 데이터를 지원하는지 확인 | [시장 지원과 범위](market-support.md) | [데이터 센터](data-center-diagnostics.md) |
| 개발 참여 또는 PR 제출 | [기여 가이드](CONTRIBUTING.md) | [API 명세](architecture/api_spec.json) |

## 빠른 시작

| 문서 | 내용 |
| --- | --- |
| [README](../README.md) | 프로젝트 포지셔닝, 핵심 기능, 빠른 시작, 푸시 예시 |
| [초보자용 클라이언트 설치 및 설정](beginner-client-setup.md) | 코딩을 모르는 사용자를 위한 클라이언트 다운로드, 모델 설정, 뉴스 소스 설정 및 자주 묻는 질문 |
| [전체 설정 및 배포 가이드](full-guide.md) | 환경 준비, 실행 방식, 설정 설명, 배포 경로 및 자주 묻는 질문 |
| [FAQ](FAQ.md) | 자주 발생하는 설정, 모델, 알림, 배포 및 실행 문제 |
| [데이터 소스 안정성 및 장애 처리 도해](data-source-stability.md) | TickPlus(A주 / ETF 최우선), Tushare, TickFlow, AkShare, Efinance, YFinance, Longbridge 등 연동된 소스의 사용 시나리오, fallback 체인 및 권장 설정 |
| [데이터 센터](data-center-diagnostics.md) | 읽기 전용 Provider 기능, 데이터셋 품질, 정확한 시장 지원 및 런타임 우선순위 |
| [시장 지원과 범위](market-support.md) | A주/홍콩 주식/미국 주식/일본 주식/한국 주식/대만 주식의 사용 가능한 데이터, suffix 규칙, 성능 저하 범위 및 보장하지 않는 항목 |
| [변경 로그](CHANGELOG.md) | 버전 변화, 기능 조정 및 마이그레이션 안내 |

## 설정

| 문서 | 내용 |
| --- | --- |
| [LLM 설정 가이드](LLM_CONFIG_GUIDE.md) | 대형 모델 채널, 3계층 설정, Web 설정 페이지 및 일반적인 모델 설정 |
| [LLM 서비스 제공자 설정 가이드](llm-providers.md) | Provider 프리셋, Actions 매핑, 오류 분류 및 진단 제안 |
| [LiteLLM YAML 예시](examples/litellm_config.example.yaml) | LiteLLM 다중 채널 설정 예시 |
| [Grok Bot Skill 예시](examples/grok_bot/README.md) | Grok Bot에 붙여 넣는 최소 Skill, 기존 REST 호출 |
| [알림 기능 기준](notifications.md) | WeCom, Feishu(飞书), Telegram, Discord, Slack, 이메일 등 알림 채널 설정 |
| [Tushare 종목 목록 가이드](TUSHARE_STOCK_LIST_GUIDE.md) | Tushare 종목 목록 관련 설정 및 사용 설명 |

## 사용 주제

| 문서 | 내용 |
| --- | --- |
| [관심 종목 변화 상태와 다음 단계](watchlist-next-action.md) | 홈 관심 종목 목록의 변화, 상태, 다음 단계 3단 신호, 매핑 규칙 및 향후 확장 범위 |
| [Bot 명령과 연동](bot-command.md) | Bot 명령, Webhook, 플랫폼 연동 및 콜백 설명 |
| [Bot 플랫폼 설정](bot/) | Feishu(飞书), DingTalk, Discord 등 Bot 설정 스크린샷 및 보충 설명 |
| [실시간 알림 센터](alerts.md) | EventMonitor 기준, Web 규칙 관리, 알림 결과, 쿨다운 상태 및 Phase 범위 |
| [개별 종목 리서치 집계 API](stock-profile-api.md) | 단일 stock-profile 계약, 블록별 품질 상태, 코드 정규화 및 향후 Web 범위 |
| [DecisionSignal 의사결정 신호 주제](decision-signals.md) | AI 제안 풀 필드 의미, API, Web 표시, 알림/통지/포트폴리오 리스크 연동, 사후 평가, 비식별화, 마이그레이션 및 롤백 |
| [ETF 로테이션](etf-rotation.md) | `--etf-rotation` 규칙 기반 듀얼 모멘텀 로테이션: 규칙, 설정, 리포트 섹션, 파라미터 고원 해석 및 데이터 경고 범위 |
| [ResearchArtifact 구조화 리서치 산출물](research-artifact.md) | structured_report 필드, Thesis / Evidence / Invalidation / Next Action / Data Quality 계약 및 이전 리포트 호환 범위 |
| [포트폴리오 리스크와 익스포저 대시보드](portfolio-risk-exposure-dashboard.md) | 보유 포지션 페이지의 리스크 플래그, 시장 익스포저, 통화 익스포저 및 가격 품질 집계 표시 |
| [종목 스크리닝 설명 계약](screening-explanations.md) | Why Selected / Why Now의 백엔드 결정적 설명, 출처, 품질 상태 및 결측값 범위 |
| [뉴스 / 정보 소스](intelligence-sources.md) | RSS/Atom 규정 준수 뉴스 소스 설정, 테스트, 수집, 중복 제거, 저장, 조회 및 보안 범위 |
| [분석 컨텍스트 팩 계약, 런타임 소비 및 가시성](analysis-context-pack.md) | AnalysisContextPack 초판 범위, 필드 품질 상태, P1/P2 내부 계약, P3 Prompt 요약 소비, P4 이력/API/Web 저민감도 가시성, P5 데이터 품질 점수, P6 마이그레이션 롤백 및 소스 코드 앵커; 전체 가이드에서 #1386 단계 인식 분석, 마이그레이션 및 롤백 진입점 보충 |
| [이미지 인식 Prompt](image-extract-prompt.md) | 이미지에서 종목 정보를 인식하는 Prompt와 사용 범위 |
| [OpenClaw Skill 연동](openclaw-skill-integration.md) | OpenClaw / Skill 외부 연동 설명 |
| [Grok Bot 연동](grok-bot-integration.md) | 2026-08-11 Grok Bot(AI teammate)과 DSA REST / DecisionSignal / Skill의 연동 범위 |

## 배포와 패키징

| 문서 | 내용 |
| --- | --- |
| [배포 가이드](DEPLOY.md) | 서버 배포, Docker, systemd, Supervisor 등 배포 방식 |
| [클라우드 WebUI 배포](deploy-webui-cloud.md) | 클라우드 서버에서 WebUI에 접근하기 위한 배포 설명 |
| [Zeabur 배포](docker/zeabur-deployment.md) | Zeabur 플랫폼 배포 설명 |
| [데스크톱 패키징 설명](desktop-package.md) | Electron 데스크톱과 Web 빌드 산출물 패키징 설명 |

## 참고와 개발

| 문서 | 내용 |
| --- | --- |
| [API 명세](architecture/api_spec.json) | FastAPI OpenAPI 명세 산출물 |
| [기여 가이드](CONTRIBUTING.md) | Issue, PR, 테스트, 문서 동기화 및 협업 요구 사항 |

## 다국어

| 문서 | 내용 |
| --- | --- |
| [영문 문서 색인](INDEX_EN.md) | English documentation index |
| [영문 README](README_EN.md) | English project overview and quick start |
| [번체 중국어 README](README_CHT.md) | 번체 중국어 프로젝트 개요 및 빠른 시작 |
