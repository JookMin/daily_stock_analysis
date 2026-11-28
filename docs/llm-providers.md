# LLM 서비스 제공자 설정 가이드

이 문서는 처음 설정하는 사용자를 대상으로, LLM 설정 방식을 고르는 법, Web 설정 페이지의 「AI 모델 설정」 프리셋을 `.env` / GitHub Actions에 대응시키는 법, 그리고 흔한 검사 오류를 처리하는 법을 설명합니다.

> 이 페이지는 새로운 외부 provider, 모델명 또는 Base URL 호환 동작을 도입하지 않으며, 설정 참고 자료와 공식 출처만 정리합니다. 실제 호환성은 여전히 저장소의 현재 런타임 의존성과 테스트 결론을 기준으로 합니다.

> - 런타임 기반: `requirements.txt`는 현재 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`으로 고정되어 있으며, 호환 의미는 이 버전 제약에서의 구현을 기준으로 합니다.
> - 검증 루프: 시스템 설정 경로 회귀는 `tests/test_system_config_service.py`와 `tests/test_system_config_api.py`를, `Web` 측 설정 페이지 상호작용 회귀는 기존 컴포넌트 테스트 케이스를 참고하세요.
> - 롤백 경로: 이전 변수는 자동 마이그레이션 없이 유지됩니다. Web/데스크톱에서 백업을 내보낸 뒤 `POST /api/v1/system/config/import`로 롤백하거나, 이전 `LLM_*` / `LITELLM_*` / `AGENT_*` / `VISION_MODEL` 설정을 수동으로 복원할 수 있습니다.

실제 사용 가능한 모델, 할당량, 지역 제한 및 가격은 각 서비스 제공자 콘솔을 기준으로 합니다. 모델 목록 가져오기에 실패하면 Web에서 모델명을 직접 입력할 수 있습니다. Web 설정 페이지에 표시되는 provider 기능 태그, 공식 출처 링크 및 설정 주의 사항은 정적 provider template에서 나오며, 설정 참고용일 뿐 런타임 기능이 검증되었음을 의미하지 않습니다.

## 먼저 설정 방식 고르기

| 방식 | 적합한 사용자 | 주요 변수 | 설명 |
| --- | --- | --- | --- |
| 최소 legacy | 모델 하나만 빠르게 실행해 보고 싶은 사용자 | `LITELLM_MODEL` + 해당 provider key | 변수가 가장 적어 로컬 빠른 시작에 적합합니다. 복잡한 fallback에는 적합하지 않습니다. |
| Channels | 여러 provider, 여러 key 또는 fallback이 필요한 사용자 | `LLM_CHANNELS` + `LLM_<CHANNEL>_*` | 권장 기본 경로입니다. Web 설정 페이지가 저장하는 것도 이 계층의 설정입니다. |
| YAML | LiteLLM 라우팅, 로드 밸런싱 및 기업 게이트웨이에 익숙한 사용자 | `LITELLM_CONFIG` / `LITELLM_CONFIG_YAML` | 우선순위가 가장 높습니다. 유효하게 적용되면 Channels와 legacy는 해당 요청에 더 이상 관여하지 않습니다. |

우선순위는 변하지 않습니다: `LITELLM_CONFIG` / `LITELLM_CONFIG_YAML` > `LLM_CHANNELS` > legacy provider keys. P4는 문서만 보완하며, 이전 설정을 마이그레이션하거나 비우거나 조용히 다시 쓰지 않습니다.

Generation backend 설정은 더 바깥쪽의 런타임 선택 계약입니다. Phase 4는 `GENERATION_BACKEND=litellm|codex_cli|claude_code_cli|opencode_cli`를 지원하지만, 로컬 CLI backend는 LiteLLM provider가 아닙니다. `LITELLM_MODEL=codex_cli/...`, `LITELLM_MODEL=claude_code_cli/...` 또는 `LITELLM_MODEL=opencode_cli/...`로 설정하지 마세요. `codex_cli` preset은 `codex --ask-for-approval never exec --sandbox read-only --output-last-message <temp-file> -`를 사용하여 무인 승인 정책을 고정하고 읽기 전용 경계를 유지합니다. `claude_code_cli` preset은 `claude --safe-mode --tools "" --disallowedTools "mcp__*" --strict-mcp-config --no-session-persistence --output-format json -p <static instruction>`을 사용하며, 전체 DSA prompt는 stdin으로 전달하고 JSON envelope의 `result/success` 필드에서만 최종 텍스트를 추출합니다. 파라미터 근거는 [Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference)를 참고하세요. `opencode_cli` preset은 `opencode --pure run --format json [--model <OPENCODE_CLI_MODEL>] <static instruction> --file <temp prompt file>`을 사용하며, `OPENCODE_CLI_MODEL`을 명시적으로 설정한 경우에만 `--model`을 추가합니다. 전체 DSA prompt는 권한이 제어된 임시 파일로 전달하고, 도구 이벤트가 없는 JSON event text 출력에서만 최종 텍스트를 추출합니다. 파라미터 근거는 [OpenCode CLI reference](https://opencode.ai/docs/cli)를, 설정 병합 의미는 [OpenCode config reference](https://opencode.ai/docs/config)를 참고하세요. 진단 stdout/stderr와 최종 응답은 함께 `GENERATION_BACKEND_MAX_OUTPUT_BYTES` 총 상한의 제약을 받으며, 초과 시 구조화된 `output_too_large`를 반환합니다. `GENERATION_FALLBACK_BACKEND=`를 빈 값으로 두면 로컬 `.env`에서 backend 수준 fallback이 비활성화되며, 설정하지 않으면 기본적으로 `litellm`으로 폴백합니다. 기본 GitHub Actions workflow는 이 변수가 설정되지 않은 경우 명시적으로 `litellm`을 사용하며, fallback을 비활성화하려면 primary backend로 설정하여 self no-op이 되게 할 수 있습니다. Agent 도구 호출은 여전히 LiteLLM을 사용합니다. Web 설정 페이지는 `AGENT_GENERATION_BACKEND=auto|litellm`만 노출하며, `codex_cli|claude_code_cli|opencode_cli`를 직접 입력해도 text-only Agent mode는 활성화되지 않고 명확한 unsupported tool-calling 진단만 반환됩니다.

생성 백엔드 상태 인터페이스와 Web 패널은 경량 검사와 스모크 테스트를 구분하여 표시합니다: 빠른 검사는 저장된 `.env`, 런타임 폴백 값 및 현재 초안만 읽으며, 설정을 쓰거나 런타임을 다시 로드하지 않고 실제 모델 요청도 보내지 않습니다. JSON 스모크 테스트만 고정된 JSON 프롬프트와 schema로 실제 요청을 보냅니다. `health_status`와 `last_error_code/message`는 이번 계산 결과이며, 이력상의 마지막 오류를 의미하지 않습니다. 로컬 CLI preset의 `supports_tools=false`는 DSA Agent 도구 호출 경로를 지원하지 않는다는 뜻일 뿐, 일반 텍스트 생성을 사용할 수 없다는 뜻이 아닙니다.

Phase 6a Tool Surface는 공유 내부 도구 경계를 유지합니다: 통일된 DSA 도구 schema, public descriptor, MCP-compatible descriptor, scope guard, 구조화된 오류, 감사 요약 및 마스킹된 진단. stock-scoped 도구 호출에는 `ToolAccessContext.stock_scope`를 명시적으로 전달해야 하며, `stock_code` 파라미터가 있지만 stock scope를 선언하지 않은 도구는 fail-closed 처리됩니다. 이 공유 경계는 유지되며, `codex_cli` generation backend, MCP server, SDK 또는 최종 텍스트 fallback은 Agent 도구 성공으로 간주하지 않습니다.

## Codex App Server 종목 질의 백엔드 폐기

Codex App Server 종목 질의(问股) 백엔드는 제거되었습니다. `AGENT_BACKEND`는 `auto`(권장, 기본 LiteLLM 유지) 또는 `litellm`만 지원합니다. 이전의 `codex_app_server` 값은 로드, 표시 및 내보내기가 가능하지만, 실행 요청은 준비 및 제출 수락 전에 `backend_removed`를 반환하며 모델, 계정 또는 provider를 자동으로 전환하지 않습니다. 「설정 → Agent 설정 → 종목 질의 생성 방식」에서 유효한 값을 직접 선택하여 저장하세요. 기존의 이전 값은 관련 없는 설정의 저장을 막지 않지만, 이전 값을 명시적으로 저장하거나 가져오면 거부되며 일부만 쓰이지도 않습니다. 상태 및 초안 미리 보기는 설정만 검사하며, Codex 명령이나 schema/version 프로브를 시작하지 않고 모델도 호출하지 않습니다. 이력 대화, 종목 식별, Skill, 단일/다중 Agent 및 provider trace는 기존 계약을 유지합니다. 독립적인 `GENERATION_BACKEND=codex_cli` 일반 리포트 및 기타 generation-only 기능은 이번 제거의 영향을 받지 않으며, 여전히 각자의 CLI와 기존 의존성이 필요합니다.

## Web 설정 페이지 경로

Channels 설정은 Web 설정 페이지에서 완료하는 것을 우선 권장합니다:

1. 설정 페이지의 「AI 모델 설정」을 엽니다.
2. 「채널 빠른 추가」에서 서비스 제공자 프리셋을 선택합니다.
3. API Key를 입력하고, 필요하면 「모델 가져오기」를 클릭합니다.
4. 주 모델, Agent 주 모델, 대체 모델 및 Vision 모델을 선택한 뒤 저장합니다.
5. 「연결 테스트」를 클릭하여 인증, 모델명, 할당량 및 응답 형식이 정상인지 확인합니다.
6. JSON / tools / stream / vision 기능을 확인해야 한다면 「런타임 기능 검사」를 수동으로 체크한 뒤 실행합니다. 이 검사는 실제 LLM 요청을 발생시키며, 결과는 현재 계정, 모델 및 endpoint에 대한 일회성 best-effort 검사만을 의미합니다. `.env`에 다시 쓰지 않으며 저장을 막지도 않습니다.

## Channels 예시

### Modelflare

[Modelflare 가입](https://modelflare.dev/sign-up?utm_source=github&utm_campaign=daily_stock_analysis) 후 API Key를 만들고 OpenAI-compatible 채널을 사용합니다:

```env
MODELFLARE_KEY=sk-xxx
```

`MODELFLARE_KEY`만 입력하면 백엔드가 자동으로 Modelflare를 활성화합니다. 기본 주소는 `https://modelflare.dev/v1`, 모델은 `openai/gpt-6.1-sol`이며, 채널명, 주소 또는 모델을 입력할 필요가 없습니다. 명시적 YAML 또는 `LLM_CHANNELS`가 우선하며, Modelflare 명시적 채널 Key가 이 약식 설정보다 우선합니다. Key를 비우거나 채널을 비활성화하면 중지됩니다. 이 추론은 저장된 설정을 다시 쓰지 않습니다.

`modelflare` 채널 하나만 선언하고 채널 모델 목록을 입력하지 않은 경우, 주 모델이 설정되지 않았다면 기본적으로 `openai/gpt-6.1-sol`을 사용합니다. 주 모델을 설정하면 백엔드는 `LITELLM_MODEL`과 `openai/` 접두사가 붙은 대체 모델을 재사용하며, 주 모델은 `openai/<모델명>`을 사용합니다. 명시적 `LLM_MODELFLARE_MODELS`가 우선하며, 다중 채널에서는 여전히 각각 모델을 선언해야 합니다. 이 추론은 저장된 설정이나 모델 선택을 다시 쓰지 않습니다.

채널명이 `modelflare`인 경우, 입력하지 않았거나 비워 둔 접속 주소는 자동으로 `https://modelflare.dev/v1`을 사용하며, 명시적 `LLM_MODELFLARE_BASE_URL`이 우선합니다. 이 주소는 기본적으로 `openai` 프로토콜로 인식되고 인터페이스는 기본 `chat_completions`입니다. `LITELLM_MODEL`이 설정되지 않으면 첫 번째 채널 모델을 사용합니다. 기본 모델도 계정에 접근 권한이 있어야 하며, API Key를 자동으로 채우지 않습니다.

`gpt-6.1-sol`은 이 프로젝트의 Modelflare 기본 모델입니다. 실제 모델 목록과 가용성은 계정 권한, 콘솔 및 Web 설정 페이지의 「연결 테스트」 결과를 기준으로 합니다. 채널 템플릿은 새 설정의 초기값만 결정하며, 저장된 채널, 주 모델 또는 fallback을 다시 쓰지 않습니다.

### x6.ai 통합 플랫폼

[x6.ai 전용 가입](https://console.x6pro.io/register?code=zJ2qSdns) · [API 문서](https://x6.ai/zh/docs) · [모델 목록](https://x6.ai/zh/models)

WebUI 「설정 → AI 모델 설정 → 채널 빠른 추가」에서 `x6.ai`를 선택하고, 드롭다운 옆의 「x6.ai 가입」을 클릭하여 계정을 만들 수 있습니다. 본인의 API Key를 입력하고 「모델 가져오기」로 현재 계정에서 사용 가능한 모델을 선택한 뒤 연결을 테스트합니다. 기본 Base URL은 `https://api.x6.ai/v1`이며, 인터페이스는 서비스 제공자가 제공하는 OpenAI-compatible Chat Completions 문서에 따라 설정합니다. 이 프리셋은 기존 사용자 채널을 다시 쓰지 않습니다.

로컬 또는 Docker에서도 설정할 수 있습니다:

```env
LLM_CHANNELS=x6ai
LLM_X6AI_PROTOCOL=openai
LLM_X6AI_BASE_URL=https://api.x6.ai/v1
LLM_X6AI_API_KEY=sk-your-own-key
LLM_X6AI_MODELS=openai/anthropic/claude-haiku-5-5-discount
```

모델은 예시일 뿐이며, 계정 모델 목록에서 가져와 연결을 테스트해야 합니다. x6.ai의 `vendor/model` ID는 반드시 유지해야 합니다: WebUI 「모델 가져오기」는 `openai/` 라우팅 계층을 한 번 추가합니다. 예를 들어 `anthropic/…`은 `openai/anthropic/…`으로, `openai/…`는 `openai/openai/…`로 저장됩니다. 수동 설정 시에는 모델 가져오기 후의 전체 값을 복사하는 것을 권장하며, 기존 설정은 자동으로 다시 쓰이지 않습니다.

GitHub Actions에서는 `LLM_CHANNELS=x6ai`, 프로토콜, 주소 및 모델을 Variables로, `LLM_X6AI_API_KEY` 또는 `LLM_X6AI_API_KEYS`를 Secrets로 설정합니다. 일일 분석 워크플로는 이 채널의 모든 필드를 이미 전달합니다. Docker / Desktop은 동일한 설정과 WebUI를 재사용합니다. 모델 목록은 현재 Key가 모든 모델에 대한 호출 권한을 가진다고 보장하지 않으므로 연결 테스트 결과를 기준으로 하며, 실패하면 검증된 모델로 바꿔 사용할 수 있습니다. 테스트용 Key는 저장소에 커밋해서는 안 됩니다.

### DeepSeek 공식 채널

```env
LLM_CHANNELS=deepseek
LLM_DEEPSEEK_PROTOCOL=deepseek
LLM_DEEPSEEK_BASE_URL=https://api.deepseek.com
LLM_DEEPSEEK_API_KEY=sk-xxx
LLM_DEEPSEEK_MODELS=deepseek-flash,deepseek-v4-pro
LITELLM_MODEL=deepseek/deepseek-flash
```

### OpenAI-compatible 통합 플랫폼 또는 사용자 정의 게이트웨이

```env
LLM_CHANNELS=my_proxy
LLM_MY_PROXY_PROTOCOL=openai
LLM_MY_PROXY_API_SURFACE=chat_completions
LLM_MY_PROXY_BASE_URL=https://your-proxy.example.com/v1
LLM_MY_PROXY_API_KEY=sk-xxx
LLM_MY_PROXY_MODELS=gpt-6.1-sol,claude-sonnet-4-6
```

OpenAI-compatible Base URL은 서비스 제공자의 호환 진입점까지만 입력하며, `/chat/completions`를 추가로 붙이지 않습니다. 로컬 `.env`, Docker 및 셀프 호스팅 스크립트에서는 사용자 정의 channel을 바로 사용할 수 있으며, GitHub Actions에서는 workflow가 같은 이름의 `LLM_MY_PROXY_*` 변수를 명시적으로 전달해야 합니다.
Xiaomi MiMo 예시도 마찬가지입니다: 로컬 `.env`, Docker 또는 셀프 호스팅 스크립트에 적용되며, GitHub Actions에서 `LLM_CHANNELS=mimo`를 사용하려면 workflow에 `LLM_MIMO_*` 매핑을 수동으로 보완해야 적용됩니다.

### Anspire Responses API (GPT-5.6 이름은 관측 샘플)

Anspire 공식 접속 페이지에 `https://open-gateway.anspire.cn/v6/responses` 호출 방식이 공개되어 있습니다: <https://open.anspire.cn/model?link=sample&tab=models>. 실시간 `/models`, 서비스 제공자 설명 및 연결 테스트로 대상 모델이 Responses를 사용함이 확인되면, 모델을 같은 채널에 두고 API Surface를 명시적으로 `responses`로 설정할 수 있습니다. 아래의 `gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-5.6-luna`는 현재 게이트웨이의 관측 샘플이며, 장기적인 모델 목록을 약속하는 것이 아닙니다:

```env
LLM_CHANNELS=anspire
LLM_ANSPIRE_PROTOCOL=openai
LLM_ANSPIRE_API_SURFACE=responses
LLM_ANSPIRE_BASE_URL=https://open-gateway.anspire.cn/v6
LLM_ANSPIRE_API_KEY=sk-xxx
LLM_ANSPIRE_MODELS=gpt-5.6-sol,gpt-5.6-terra,gpt-5.6-luna
LITELLM_MODEL=openai/gpt-5.6-sol
LITELLM_FALLBACK_MODELS=openai/gpt-5.6-terra,openai/gpt-5.6-luna
```

이 기능은 `gpt-5.6-*` 이름에 의존하지 않습니다: 서비스 제공자가 Responses-only로 명시한 모델이라면 모두 같은 설정 방식을 사용할 수 있습니다. 모델 목록과 계정 권한은 바뀔 수 있으므로 서비스 제공자의 `/models` 응답, 공식 설명 및 실제 연결 테스트를 기준으로 해야 합니다. 하나의 채널은 하나의 API Surface만 사용할 수 있습니다. Anspire의 Chat Completions 모델도 함께 사용하려면 그 모델들을 위한 별도의 OpenAI-compatible 채널을 만들고, 두 종류의 모델을 같은 채널에 섞지 마세요. Web 설정 페이지의 「연결 테스트」는 현재 선택된 Surface를 사용하며, 런타임은 실패 후 다른 endpoint로 조용히 전환하지 않습니다.

## 자주 쓰는 서비스 제공자 프리셋

| 서비스 제공자 | 채널명 | 프로토콜 | Base URL | 모델 예시 |
| --- | --- | --- | --- | --- |
| Modelflare | `modelflare` | `openai` | `https://modelflare.dev/v1` | `gpt-6.1-sol`(계정에서 사용 가능한 모델 기준) |
| OpenAI | `openai` | `openai` | `https://api.openai.com/v1` | `gpt-6.1-sol,gpt-6.1-terra` |
| DeepSeek | `deepseek` | `deepseek` | `https://api.deepseek.com` | `deepseek-flash,deepseek-v4-pro` |
| Gemini | `gemini` | `gemini` | 비워 둠 | `gemini-3.6-flash,gemini-3.5-flash-lite` |
| Anthropic Claude | `anthropic` | `anthropic` | 비워 둠 | `claude-sonnet-4-6,claude-opus-4-7` |
| Kimi / Moonshot | `moonshot` | `openai` | `https://api.moonshot.cn/v1` | `kimi-k2.6,kimi-k2.5` |
| Qwen(通义千问) / DashScope | `dashscope` | `openai` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen3.6-plus,qwen3.6-flash` |
| Zhipu(智谱) GLM | `zhipu` | `openai` | `https://open.bigmodel.cn/api/paas/v4` | `glm-5.1,glm-4.7-flash` |
| MiniMax | `minimax` | `openai` | `https://api.minimax.io/v1` | `MiniMax-M3.1-Flash,MiniMax-M3` |
| Xiaomi MiMo | `mimo` | `openai` | 공식 콘솔에서 제공(Actions 기본 매핑 없음) | 공식 문서/콘솔 기준 |
| Volcengine Ark(火山方舟) / Doubao(豆包) | `volcengine` | `openai` | `https://ark.cn-beijing.volces.com/api/v3` | `doubao-seed-1-6-251015,doubao-seed-1-6-thinking-251015` |
| SiliconFlow(硅基流动) | `siliconflow` | `openai` | `https://api.siliconflow.cn/v1` | `deepseek-ai/DeepSeek-V3.2,Qwen/Qwen3-235B-A22B-Thinking-2507` |
| OpenRouter | `openrouter` | `openai` | `https://openrouter.ai/api/v1` | `~anthropic/claude-sonnet-latest,~openai/gpt-latest` |
| Requesty | `requesty` | `openai` | `https://router.requesty.ai/v1`(EU: `https://router.eu.requesty.ai/v1`) | `claude-sonnet-4-6,gpt-6.1-sol` |
| AIHubmix | `aihubmix` | `openai` | `https://aihubmix.com/v1` | `gpt-6.1-sol,claude-sonnet-4-6,gemini-3.6-flash` |
| Anspire Open | `anspire` | `openai` | `https://open-gateway.anspire.cn/v6`(예시) | `Doubao-Seed-2.0-lite,Doubao-Seed-2.0-pro,qwen3.5-flash`(예시) |
| Ollama | `ollama` | `ollama` | `http://127.0.0.1:11434` | `llama3.2,qwen2.5` |

## 공식 출처와 호환성

| 서비스 제공자 | 공식 출처 | 호환 설명 |
| --- | --- | --- |
| Modelflare | [빠른 시작](https://docs.modelflare.dev/quickstart/), [접속 엔드포인트](https://docs.modelflare.dev/guides/endpoints/), [모델과 그룹](https://docs.modelflare.dev/guides/models-and-groups/) | OpenAI-compatible Base URL `https://modelflare.dev/v1`과 표준 `LLM_MODELFLARE_*` 채널 설정을 사용합니다. 이 프로젝트의 기본 모델은 `gpt-6.1-sol`이며, 모델 목록은 계정 권한과 콘솔을 기준으로 합니다. |
| OpenAI | [모델 목록](https://platform.openai.com/docs/models) | 공식 모델 페이지는 `gpt-6.1-sol`부터 시작할 것을 권장하며, 저지연/저비용 시나리오에는 `gpt-6.1-terra`를 사용합니다. |
| DeepSeek | [빠른 시작](https://api-docs.deepseek.com/) | 공식 OpenAI Base URL은 `https://api.deepseek.com`입니다. `deepseek-chat` / `deepseek-reasoner`는 2026-07-24에 폐기되었으며, 현재 템플릿은 `deepseek-flash` / `deepseek-v4-pro`를 사용합니다(이전 별칭 `deepseek-v4-flash`는 임시 호환만 제공). |
| Gemini | [모델 목록](https://ai.google.dev/gemini-api/docs/models) | Gemini 3.1 Pro / Gemini 3 Flash는 아직 preview입니다. 프로덕션 안정성이 필요하면 콘솔에서 2.5 안정 모델로 되돌릴 수 있습니다. |
| Anthropic Claude | [모델 개요](https://docs.anthropic.com/en/docs/about-claude/models/all-models) | Claude의 현재 API ID에는 `claude-sonnet-4-6`, `claude-opus-4-7`이 포함됩니다. Sonnet이 기본 가성비 진입점으로 더 적합합니다. |
| Kimi / Moonshot | [Kimi K2.6 빠른 시작](https://platform.kimi.com/docs/guide/kimi-k2-6-quickstart), [모델 목록](https://platform.kimi.com/docs/models) | 공식 권장은 `kimi-k2.6`입니다. `kimi-k2` 시리즈는 2026-05-25에 서비스가 종료되며, 이전 `moonshot-v1-*`는 안정적인 기존 워크로드용 선택지로만 남아 있습니다. |
| Qwen(通义千问) / DashScope | [텍스트 생성](https://help.aliyun.com/zh/model-studio/text-generation-model/) | Bailian(百炼)은 `qwen3.6-plus`를 권장하며, 효과를 확인한 뒤 `qwen3.6-flash`로 비용을 낮출 수 있습니다. |
| Zhipu(智谱) GLM | [모델 개요](https://docs.bigmodel.cn/cn/guide/start/model-overview), [GLM-5.1](https://docs.bigmodel.cn/cn/guide/models/text/glm-5.1) | `glm-5.1`이 현재 플래그십이며, `glm-4.7-flash`는 경량/무료 모델 예시입니다. |
| MiniMax | [Chat API](https://platform.minimax.io/docs/api-reference/text-chat), [Models](https://platform.minimax.io/docs/guides/models-intro), [Pricing](https://platform.minimax.io/docs/guides/pricing-paygo) | New channels recommend `MiniMax-M3.1-Flash` first, then `MiniMax-M3`, using `https://api.minimax.io/v1`. Discovery hides older MiniMax text recommendations without rewriting saved or manual IDs. Flash supports image input, 1,000,000 context tokens and 524,288 output tokens; standard input/output/cache-read prices are $0.15/$0.60/$0.015 per million tokens. Flash uses adaptive thinking by default: do not disable thinking or request effort `none`; supported effort values are `low`, `medium`, `high`, `xhigh`, `max` (default). M3 fallback estimates use the standard <=512K rate ($0.30/$1.20/$0.06); longer prompts and priority requests cost more and are not tiered by this fallback estimator. Legacy pricing remains for saved configurations. Subscription and regional access must be checked with the provider. |
| Xiaomi MiMo | 공식 문서 / 콘솔 | 현재 OpenAI-compatible 방식으로 접속하며, Base URL, 모델명 및 권한은 MiMo 공식 문서/콘솔을 기준으로 합니다. `mimo` 채널은 저장소 기본 workflow에 명시적으로 매핑되어 있지 않으므로, Actions에서 사용하려면 이 문서의 "GitHub Actions 설정"에 따라 사용자 정의 매핑을 보완하세요. |
| Volcengine Ark(火山方舟) / Doubao(豆包) | [온라인 추론(일반)](https://www.volcengine.com/docs/82379/2121998), [모델 목록](https://www.volcengine.com/docs/82379/1949118) | 공식 예시는 `https://ark.cn-beijing.volces.com/api/v3`와 `doubao-seed-1-6-251015`를 사용합니다. Coding Plan을 사용하는 경우 전용 Base URL과 모델명으로 바꾸고, 이 표의 온라인 추론 템플릿을 그대로 쓰지 마세요. |
| SiliconFlow | [모델 목록](https://docs.siliconflow.cn/quickstart/models), [모델 목록 조회 API](https://docs.siliconflow.cn/cn/api-reference/models/get-model-list) | 플랫폼 모델은 실시간으로 갱신되며 `/models`에는 API Key가 필요합니다. 템플릿은 흔히 쓰는 최신 모델 예시만 제공하므로, 저장 전에 Web 설정 페이지에서 「모델 가져오기」를 클릭하여 계정 가시성을 확인하는 것을 권장합니다. |
| OpenRouter | [Models API](https://openrouter.ai/docs/api/api-reference/models/get-models) | OpenRouter는 `~anthropic/claude-sonnet-latest`, `~openai/gpt-latest` 등 latest router alias를 지원합니다. 2026-05-03의 수동 live smoke에서는 Claude Sonnet latest를 기본 예시로 하여 통과했으며, GPT latest는 계정 권한에 따라 전환할 수 있는 대안으로 남겨 둡니다. |
| Requesty | [Models API](https://docs.requesty.ai/api-reference/endpoint/models-list), [EU Routing](https://docs.requesty.ai/features/eu-routing) | 템플릿 예시는 슬래시가 없는 managed 모델 ID이며, 런타임은 `openai/<model>`로 라우팅합니다. Base URL이 `requesty.ai` 도메인이면 Web 「모델 가져오기」가 반환하는 vendor/model ID는 `openai/<vendor>/<model>`로 저장되며(예: `openai/openai/gpt-4o-mini`, `openai/anthropic/claude-sonnet-4-6`), 수동으로 입력한 `anthropic/...`, `vertex/...`에도 자동으로 `openai/` 게이트웨이 라우팅이 붙고 전체 ID가 그대로 Requesty에 전송됩니다. `openai/`로 시작하는 ID만 LiteLLM 라우팅 접두사와 이름이 겹치므로, 수동 입력 시 `openai/openai/gpt-4o-mini`로 작성해야 합니다. 같은 API Key를 EU 엔드포인트 `https://router.eu.requesty.ai/v1`에서도 사용할 수 있습니다. |
| Anspire Open(호환) | [Anspire Open](https://open.anspire.cn/dsa?share_code=QFBC0FYC) | `ANSPIRE_API_KEYS`는 더 높은 우선순위의 OpenAI-compatible 출처가 설정되지 않은 경우 대형 모델 게이트웨이와 검색에 사용할 수 있습니다. 호환 예시는 `openai/Doubao-Seed-2.0-lite` + `https://open-gateway.anspire.cn/v6`이며, 사용 가능 여부는 콘솔과 모델 권한을 기준으로 합니다. |
| LiteLLM | [OpenAI-Compatible Endpoints](https://docs.litellm.ai/docs/providers/openai_compatible) | OpenAI-compatible 엔드포인트는 런타임 모델을 `openai/<model>`로 작성해야 하며, Base URL은 서비스 제공자 호환 진입점까지만 입력하고 `/chat/completions`를 추가로 붙이지 않습니다. |

이 페이지의 프리셋은 설정 형태가 현재 의존성의 OpenAI-compatible 라우팅 규칙과 일치함만 보장합니다. 실제 연결성은 여전히 서비스 제공자의 계정 권한, 지역, 할당량 및 모델 활성화 상태에 달려 있습니다. 현재 LiteLLM 버전 제약은 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`(`requirements.txt` 참고)이며, 기존 최소 버전을 유지하고 PyPI 사고 버전을 명시적으로 제외하며, 상한을 검증된 `<1.99.0`으로 좁혀 향후 메이저 버전이 자동으로 들어오지 않도록 합니다.

## OpenAI-compatible 및 LiteLLM 규칙

- OpenAI-compatible provider의 channel `protocol`은 보통 `openai`입니다.
- `LLM_<CHANNEL>_API_SURFACE`의 기본값은 `chat_completions`이며, Responses-only 모델은 명시적으로 `responses`로 설정합니다. Responses 채널은 프로토콜과 각 모델의 실제 LiteLLM provider가 모두 `openai`여야 합니다. 직접 연결 provider는 현재 설치된 LiteLLM registry에서 가져오며, 시스템 설정 API가 이를 Web 편집기에 반환하여 공통 기준으로 삼습니다. 따라서 명시적인 `anthropic/`, `gemini/`, `xai/` 및 향후 추가될 충돌 접두사는 모든 설정 진입점에서 일관되게 인식되며, 게이트웨이 자체의 `deepseek-ai/...`, `Qwen/...` 등 슬래시가 포함된 모델 ID는 `openai/<model>`로 정규화됩니다. 같은 정규화된 공개 alias를 채널 간에 Chat과 Responses로 섞어 쓰면 안 되며, 이는 Router가 서로 다른 Surface deployment 사이에서 로드 밸런싱하는 것을 방지하기 위함입니다. 런타임은 공개 모델 별칭 `openai/<model>`을 유지하고, LiteLLM의 `openai/responses/<model>` 브리지를 통해 `/responses`를 호출합니다.
- 이 설계는 주요 프로젝트의 명시적 라우팅 방식과 일치합니다: [LiteLLM](https://github.com/BerriAI/litellm/blob/main/litellm/responses/main.py)은 Chat-to-Responses bridge를 제공하고, [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/models/)는 독립된 Responses/Chat 모델 클래스를 사용하며, [LangChain](https://docs.langchain.com/oss/python/integrations/chat/openai)은 `use_responses_api`로 명시적으로 선택하고 알려진 조건에서만 자동 라우팅합니다. DSA는 요청 실패 후 endpoint를 추측하지 않으며, 이를 통해 이중 요청, 중복 과금 및 실제 서버 오류의 은폐를 방지합니다.
- 런타임 모델명은 보통 `openai/<model>`로 작성합니다. 예를 들어 사용자 정의 게이트웨이의 `gpt-6.1-sol`은 `openai/gpt-6.1-sol`로 LiteLLM에 의해 라우팅될 수 있습니다.
- `Qwen/...`, `deepseek-ai/...` 같은 것은 서비스 제공자나 모델 저장소의 조직명 접두사이며, LiteLLM provider prefix와 같지 않습니다. 슬래시가 포함되어 있다는 이유로 `provider/model` 라우팅으로 오인하지 마세요.
- Base URL은 공식 또는 게이트웨이가 제공한 호환 진입점만 입력하며, 보통 `/v1`, `/api/v3` 또는 벤더 문서가 지정한 경로까지입니다. `/chat/completions`를 수동으로 덧붙이지 마세요.
- YAML 모드를 사용하는 경우 LiteLLM `model_list` / `litellm_params`의 고유 의미에 따라 설정합니다. YAML이 유효하면 Channels보다 우선순위가 높습니다.

## GitHub Actions 설정

저장소에 포함된 `.github/workflows/00-daily-analysis.yml`은 workflow에 명시적으로 나열된 환경 변수만 전달합니다. Modelflare 단일 Key 접속은 Secrets에 `MODELFLARE_KEY`만 설정하면 됩니다. 명시적 채널 모드를 사용할 때는 먼저 Repository Variables 또는 Secrets에 `LLM_CHANNELS`를 설정한 뒤, 채널명에 따라 해당 `LLM_<CHANNEL>_*`를 보완합니다.

| 필드 | 권장 위치 | 설명 |
| --- | --- | --- |
| `MODELFLARE_KEY` | Secrets | Modelflare 단일 Key 접속. 기본 주소와 모델을 자동으로 채웁니다. |
| `LLM_CHANNELS` | Variables 또는 Secrets | 쉼표로 구분된 채널명. 예: `deepseek,minimax,volcengine`. |
| `LLM_<CHANNEL>_PROTOCOL` | Variables 또는 Secrets | 민감하지 않음. 보통 `openai`, `deepseek`, `gemini`, `anthropic` 또는 `ollama`. |
| `LLM_<CHANNEL>_API_SURFACE` | Variables 또는 Secrets | 선택 사항. `chat_completions`(기본값) 또는 `responses`. Responses는 현재 `openai` 프로토콜만 지원합니다. |
| `LLM_<CHANNEL>_BASE_URL` | Variables 또는 Secrets | 민감하지 않으면 Variables에 두는 것을 우선합니다. 비공개 게이트웨이 주소는 Secrets에 둘 수 있습니다. |
| `LLM_<CHANNEL>_MODELS` | Variables 또는 Secrets | 민감하지 않은 모델 목록, 쉼표로 구분. |
| `LLM_<CHANNEL>_ENABLED` | Variables 또는 Secrets | 선택 사항. 설정하지 않으면 기본적으로 활성화되며, `false`로 설정하면 해당 채널을 건너뜁니다. |
| `LLM_<CHANNEL>_API_KEY` / `LLM_<CHANNEL>_API_KEYS` | Secrets | 키 필드는 반드시 Repository Secrets에 두어야 합니다. 같은 이름의 Variables는 workflow가 읽지 않습니다. |
| `LLM_<CHANNEL>_EXTRA_HEADERS` | Secrets 또는 Variables | JSON 문자열. 인증, 테넌트, 조직 또는 비공개 게이트웨이 정보가 포함되면 Secrets에 두어야 합니다. |
| `LITELLM_CONFIG` | Variables 또는 Secrets | YAML 파일 경로. `LITELLM_CONFIG_YAML`과 함께 사용하면 workflow가 해당 경로에 씁니다. |
| `LITELLM_CONFIG_YAML` | Secrets 우선 | YAML 내용 자체에 비공개 게이트웨이나 header가 포함될 수 있으므로 Secrets에 두는 것을 권장합니다. |
| `LLM_USAGE_HMAC_SECRET` | Secrets | 선택 사항. 배포 간에 usage message HMAC을 비교해야 할 때만 동일한 고엔트로피 무작위 키를 설정합니다(예: `openssl rand -hex 32`). Variables에 두거나 버전 관리에 커밋하지 마세요. |
| `LLM_USAGE_HMAC_KEY_VERSION` | Variables 또는 Secrets | 선택 사항. `LLM_USAGE_HMAC_SECRET`을 교체할 때 버전 태그도 함께 갱신하여, 서로 다른 키로 생성된 HMAC을 잘못 비교하지 않도록 합니다. |

기본 workflow는 `modelflare`, `primary`, `secondary`, `aihubmix`, `anspire`, `deepseek`, `dashscope`, `zhipu`, `moonshot`, `minimax`, `volcengine`, `siliconflow`, `openrouter`, `requesty`, `gemini`, `anthropic`, `openai`, `ollama`, `hermes`를 명시적으로 매핑하며, `mimo`는 기본 workflow에 매핑되어 있지 않습니다. `mimo`(또는 목록에 없는 채널명)를 사용하는 경우 Variables/Secrets에 같은 이름의 `LLM_<CHANNEL>_*`를 설정하는 것 외에도 workflow에 해당 env 매핑을 함께 보완해야 합니다. 로컬 `.env`, Docker 및 셀프 호스팅 스크립트는 이 제한을 받지 않습니다.

HMAC 텔레메트리의 명시적 설정을 롤백할 때는 `LLM_USAGE_HMAC_SECRET`을 제거하고 `LLM_USAGE_HMAC_KEY_VERSION`을 복원하거나 삭제할 수 있습니다. 비워 두면 시스템은 로컬에서 `.llm_usage_hmac_secret`을 생성하는 기본 동작으로 돌아갑니다.

Ollama 기본 Base URL `http://127.0.0.1:11434`는 주로 로컬, Docker 또는 해당 서비스에 접근 가능한 self-hosted runner를 대상으로 합니다. GitHub-hosted runner에는 보통 로컬 Ollama 서비스가 없으므로, `LLM_CHANNELS=ollama`를 그대로 설정하면 연결에 실패할 가능성이 큽니다.

### Hermes 로컬 HTTP generation (Phase 3)

Hermes는 reserved 로컬 HTTP generation preset이며, `LLM_CHANNELS=hermes`로만 활성화됩니다. 기본 프로토콜은 `openai`, 기본 주소는 `http://127.0.0.1:8642/v1`, 기본 모델은 `hermes-agent`입니다:

```env
LLM_CHANNELS=hermes
LLM_HERMES_PROTOCOL=openai
LLM_HERMES_BASE_URL=http://127.0.0.1:8642/v1
LLM_HERMES_API_KEY=sk-local-hermes
LLM_HERMES_MODELS=hermes-agent
LITELLM_MODEL=openai/hermes-agent
```

Phase 3는 일반 분석 / JSON generation만 지원하며, stream/SSE, tools, Vision, Agent tools, remote Hermes 또는 프로세스 생명 주기 관리는 지원하지 않습니다. `LLM_HERMES_API_KEY`는 로컬 `.env`, 런타임 설정 또는 GitHub Secrets에서 가져와야 하며 저장소에 써서는 안 됩니다. Hermes는 loopback `/v1` endpoint만 허용하며, `localhost`는 `127.0.0.1`로 정규화되고, `LLM_HERMES_API_KEYS`와 `LLM_HERMES_EXTRA_HEADERS`는 지원되지 않습니다. Web 설정 페이지에서 reserved Hermes 채널을 저장하면 이 두 이전 필드를 비우고 warning을 표시합니다. 이전 값을 복원하려면 `.env` 백업, Git 이력 또는 데스크톱 앱에서 내보낸 백업을 사용하세요. 단, 비어 있지 않은 다중 Key / Extra Headers는 여전히 백엔드에서 거부됩니다.

GitHub Actions에서 GitHub-hosted runner의 `127.0.0.1`은 runner 자신이지 사용자의 컴퓨터가 아닙니다. self-hosted runner 또는 같은 머신의 서비스만 로컬 Hermes에 접근할 수 있으며, 그렇지 않으면 연결에 실패합니다.

## 흔한 오류와 처리 권장 사항

| `details.reason` / 현상 | 흔한 원인 | 권장 처리 |
| --- | --- | --- |
| `missing_api_key` | API Key가 비어 있거나, `API_KEYS`를 쉼표로 나눈 뒤 비어 있지 않은 항목이 하나도 없습니다. | 유효한 key를 하나 이상 입력합니다. 로컬 Ollama 또는 localhost 호환 서비스는 예외입니다. |
| `api_key_rejected` | 서비스 제공자가 401 / 403을 반환했습니다. key가 유효하지 않거나 권한이 부족하거나 프로젝트가 활성화되지 않았습니다. | key를 다시 복사하고 계정 프로젝트, 조직, 지역 및 모델 권한을 확인합니다. |
| `insufficient_balance` | 잔액 부족, 결제 미활성화 또는 요금제 할당량 소진. | 서비스 제공자 콘솔에서 잔액, 결제 상태 및 모델 요금제를 확인합니다. |
| `quota_exceeded` | 계정 또는 조직 할당량 소진. | 요금제, 프로젝트 할당량, 조직 할당량 및 서비스 제공자 결제 페이지를 확인합니다. |
| `rate_limit` | RPM / TPM / 동시성 제한에 걸렸습니다. | 동시성을 낮추거나 경량 모델로 바꾸거나 콘솔에서 한도를 올립니다. |
| `timeout` | 요청 시간 초과. 네트워크가 느리거나 서비스 제공자 응답이 느리거나 로컬 서비스가 응답하지 않을 수 있습니다. | 프록시, 방화벽, Base URL, 모델 콜드 스타트 및 timeout 설정을 확인합니다. |
| `dns_error` | 도메인을 해석할 수 없습니다. | Base URL 철자, DNS, 프록시 및 실행 환경 네트워크를 확인합니다. |
| `tls_error` | TLS 인증서, 프록시 또는 중간자 인증서 이상. | HTTPS 인증서 체인, 회사 프록시, 자체 서명 인증서 및 시스템 시간을 확인합니다. |
| `connection_refused` | 대상 포트에 서비스가 없거나 로컬 서비스가 시작되지 않았습니다. | Base URL, 포트, 방화벽을 확인합니다. Ollama는 로컬 머신이나 runner에서 서비스에 접근 가능한지 확인합니다. |
| `endpoint_not_found` | `/models` 또는 chat endpoint 경로가 존재하지 않습니다. | Base URL이 호환 진입점까지 입력되었는지 확인하고, 벤더가 요구하는 경로를 더 붙이거나 빠뜨리지 마세요. |
| `invalid_url` | base_url에 지원되지 않는 형태(공백/제어 문자, 백슬래시, `userinfo@host` 등)가 포함되었거나 해석 의미가 안전하지 않습니다. | `LLM_<CHANNEL>_BASE_URL`을 정리하고(먼저 비우거나 해당 변수를 삭제하는 것을 권장), provider 기본 진입점을 유지합니다. 게이트웨이를 고정해야 한다면 먼저 공식 호환 예시에 따라 입력합니다. |
| `model_access_denied` | 관측된 provider 문구에 기반한 best-effort 모델 가용성 분류: 모델이 비활성화되었거나, 활성화되지 않았거나, 계정에서 보이지 않거나, 현재 key에 접근 권한이 없을 수 있습니다. | 먼저 테스트 결과의 "이번 테스트 모델"을 확인하고, 서비스 제공자 콘솔에서 해당 모델이 활성화되었는지 확인합니다. 필요하면 모델 순서를 조정하거나 사용할 수 없는 모델을 제거하거나, 「모델 가져오기」를 클릭하여 계정에서 보이는 모델을 대조합니다. |
| `provider_blocked` | 서비스 제공자 또는 중계 게이트웨이가 이번 요청을 명확히 차단했습니다. 계정 위험 관리, 지역, 요청 출처, 모델 권한, 대리점 정책 또는 콘텐츠 안전 정책에서 비롯될 수 있습니다. | 먼저 테스트 결과의 "이번 테스트 모델"과 서비스 제공자 콘솔 로그를 확인합니다. Base URL, TLS 또는 로컬 네트워크를 우선 점검하기보다 계정/프로젝트 상태, 지역 또는 출처 제한, 게이트웨이 정책 및 콘텐츠 안전 규칙을 확인합니다. |
| `provider_prefix_mismatch` | LiteLLM provider prefix가 채널 프로토콜과 일치하지 않습니다. | OpenAI-compatible 채널은 보통 `openai/<model>`을 사용합니다. `Qwen/...`, `deepseek-ai/...`를 provider prefix로 오인하지 마세요. |
| `non_json` | 서비스 제공자가 JSON이 아닌 응답을 반환했거나 프록시가 HTML / 텍스트 오류 페이지를 반환했습니다. | Base URL, 게이트웨이 경로, 프록시 오류 페이지 및 Chat Completions 호환 진입점을 확인합니다. |
| `null_response` | LiteLLM이 파싱 가능한 응답 객체를 반환하지 않았습니다. | provider가 Chat Completions와 호환되는지 확인하고, 필요하면 모델이나 endpoint를 바꿔 다시 시도합니다. |
| `null_content` | Chat completion은 성공을 반환했지만 `content`가 비어 있습니다. | 텍스트 출력과 호환되는 모델로 바꾸거나, tool / vision 응답이 강제되었는지 확인합니다. |
| `malformed_choices` | 응답에 호환되는 `choices` 구조가 없습니다. | endpoint가 Chat Completions 호환 인터페이스이며, Embeddings, Responses 또는 다른 프로토콜 진입점이 아닌지 확인합니다. |
| `capability_unsupported` | JSON / tools / stream / vision smoke 파라미터를 현재 모델이나 endpoint가 지원하지 않습니다. | 해당 기능을 지원하는 모델로 바꾸거나, 결과를 현재 계정, 모델 및 endpoint에 대한 일회성 기능 진단으로 간주하세요. provider 전체가 지원하지 않는다는 뜻은 아닙니다. |
| `unknown_error` | 서비스 제공자나 클라이언트가 세분화되지 않은 예외를 던졌습니다. | 먼저 `details.message` / 로그의 원본 오류를 확인한 뒤, 네트워크, 인증, 모델명 및 할당량 순으로 하나씩 점검합니다. |

전체 분류 로직은 `src/services/system_config_service.py`의 오류 분류 구현을 기준으로 합니다.

`model_access_denied`는 provider 간 공통의 공식 오류 코드 매핑이 아닙니다. 이 분류의 검증 가능한 근거는 다음과 같습니다:

- SiliconFlow 공식 오류 처리 문서는 인터페이스 오류를 점검할 때 HTTP 오류 코드와 `message`를 기록하도록 요구하며, 403은 잔액 부족 또는 권한 부족을 의미하고 그 외의 경우는 오류 `message`를 참고하라고 설명하고, 다른 모델로 바꿔 문제가 여전히 존재하는지 확인할 것을 권장합니다(중국어: <https://docs.siliconflow.cn/cn/faqs/error-code>; 영어: <https://docs.siliconflow.cn/en/faqs/error-code>).
- Issue #1208의 실제 마스킹된 샘플은 SiliconFlow / OpenAI Compatible 채널 테스트에서 나왔으며, LiteLLM을 거쳐 `litellm.APIError: APIError: OpenAIException - Model disabled.`를 반환했습니다.
- 온라인 재검증 기록(2026-05-06T16:21:21Z): `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0` 제약하에서 로컬 검증 환경은 Python `3.13.12`, LiteLLM `1.82.3`, Base URL `https://api.siliconflow.cn/v1`, 모델 `Qwen/Qwen3-235B-A22B-Thinking-2507`이었습니다. SiliconFlow Chat Completions에 직접 연결하면 HTTP `403`과 응답 본문 `{"code":30003,"message":"Model disabled.","data":null}`을 반환했고, 같은 모델을 LiteLLM `completion(model="openai/Qwen/Qwen3-235B-A22B-Thinking-2507")`로 호출하면 `APIError: OpenAIException - Model disabled.`를 반환했습니다.

따라서 현재 런타임은 이 관측된 provider `message`를 best-effort 모델 가용성 진단으로 사용하며, 이를 provider 간 공통의 공식 오류 코드로 선언하지 않습니다. 구현은 오류 텍스트에 `model`과 명확한 권한, 비활성화 또는 사용 불가 신호가 동시에 포함된 경우에만 이 진단으로 들어가며, 커버되지 않았거나 의미가 다른 provider 문구는 기존 폴백 진단으로 계속 처리됩니다. `provider_blocked`도 마찬가지로 명확한 차단 문구에 기반한 best-effort 진단이며, 서비스 제공자/게이트웨이 정책 차단을 로컬 네트워크, TLS 또는 모델 사용 불가 문제와 구분하는 데 사용됩니다.

## 런타임 기능 검사 경계

- JSON / tools / stream / vision smoke는 반드시 Web에서 명시적으로 실행해야 합니다.
- 검사는 실제 LLM 요청을 발생시키며, token / 이미지 입력 비용, RPM/TPM 속도 제한, 잔액 부족 또는 시간 초과가 생길 수 있습니다.
- 검사 결과는 현재 계정, 모델 및 endpoint에 대한 일회성 best-effort 런타임 결과만을 의미합니다.
- 검사 결과는 `.env`에 다시 쓰지 않으며, 설정 저장을 막지도 않습니다.
- 기능 검사 실패가 provider 전체의 미지원을 의미하지는 않습니다. 실패는 계정 권한, 모델 미활성화, endpoint 지역, 잔액, 서비스 제공자 호환 계층 또는 LiteLLM 변환 경로에서 비롯될 수 있습니다.
- 현재 구현은 모든 실제 provider에 대해 온라인 smoke를 수행하지 않았습니다. 호환 근거는 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`(`requirements.txt` 참고), [LiteLLM Python SDK / OpenAI I/O format](https://docs.litellm.ai/), [LiteLLM OpenAI-compatible 라우팅](https://docs.litellm.ai/docs/providers/openai_compatible), 그리고 OpenAI Chat Completions의 [JSON mode](https://platform.openai.com/docs/guides/structured-outputs?api-mode=chat), [tool calling](https://platform.openai.com/docs/guides/function-calling?api-mode=chat), [streaming](https://platform.openai.com/docs/guides/streaming-responses?api-mode=chat) 및 [vision input](https://platform.openai.com/docs/guides/images-vision?api-mode=chat) 요청 형태입니다.

## 롤백 방법

- Web 설정 페이지: 해당 channel을 삭제하거나 비활성화하고, 이전 주 모델 / Agent 모델 / fallback을 다시 선택합니다.
- `.env`: 백업의 `LLM_*`, `LITELLM_MODEL`, `AGENT_LITELLM_MODEL`, `VISION_MODEL`, `LITELLM_FALLBACK_MODELS`를 복원합니다.
- Channels에서 legacy로 돌아가기: `LLM_CHANNELS`를 삭제하거나 비우고, legacy provider key와 `LITELLM_MODEL`은 유지합니다.
- YAML에서 Channels / legacy로 돌아가기: `LITELLM_CONFIG` / `LITELLM_CONFIG_YAML`을 제거하면 재시작 후 하위 계층 설정이 다시 적용됩니다.
- WebUI / 데스크톱 앱: 시스템 설정에서 내보낸 설정 백업으로 복원합니다.
- PR 롤백: 해당 docs PR을 revert합니다. P4는 설정, 데이터 또는 코드 마이그레이션을 포함하지 않습니다.
