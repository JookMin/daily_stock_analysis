# Grok Bot Skill 예시

2026-08-11 [Grok Bot](https://x.ai/bot)용 최소 Skill 패키지입니다. DSA의 기존 REST만 호출하며, 새로운 API, 환경 변수 또는 MCP server를 도입하지 않습니다.

[`SKILL.md`](SKILL.md)를 Bot의 Skills 디렉터리에 복사하고 `DSA_BASE_URL`(예: `http://127.0.0.1:8000`)을 설정한 다음, 먼저 DSA를 `python main.py --serve-only` 또는 Docker로 상시 실행해 두십시오.

전체 경계, DecisionSignal Routine, 인증 제한은 [Grok Bot 연동](../../grok-bot-integration.md)을 참고하십시오. openclaw 사용자는 [openclaw Skill](../../openclaw-skill-integration.md)을 참고하십시오. 계약은 동일합니다.
