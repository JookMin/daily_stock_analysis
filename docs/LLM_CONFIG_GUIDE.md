# LLM(대형 모델) 설정 가이드

> **플랫폼 경계(2026-11-08):** Gemini API와 Vertex AI의 모델 수명 주기는 서로 다릅니다. Vertex AI의 `gemini-3.6-flash` 자리표시 값은 입력 예시일 뿐입니다. [Google Cloud 문서](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/3-6-flash)에 따르면 이 플랫폼에서의 지원 종료일은 2026-11-19입니다. 모델이 사용자의 프로젝트와 리전에서 사용 가능한지 확인하세요. Gemini API에서 검증을 통과했다고 해서 Vertex AI에서도 검증된 것은 아닙니다. DeepSeek Key만 설정하면 `deepseek/deepseek-flash`를 사용하는 것으로 추론합니다(이전 별칭 `deepseek-v4-flash`는 임시 호환용으로만 유지). 명시적 모델과 더 높은 우선순위의 설정이 여전히 우선합니다.

환영합니다! AI를 처음 접하는 초보자든 각종 API에 능숙한 숙련자든, 이 가이드가 대형 모델(LLM)을 빠르게 실행할 수 있도록 도와드립니다.

이 프로젝트는 통합된 AI 모델 연동 경험을 제공하며, 주요 공식 API, OpenAI 호환 플랫폼 및 로컬 모델을 지원합니다. 내부적으로는 [LiteLLM](https://docs.litellm.ai/)으로 구동되지만, 대부분의 사용자는 "서비스 제공자 선택, API Key 입력, 주 모델/채널 선택"이라는 기본 경로만 이해하면 됩니다. 단계별로 다른 사용자를 배려해 "3단계 우선순위" 설정을 설계했으니, 필요에 따라 가장 적합한 방식을 선택하세요.

구체적인 서비스 제공자를 선택하거나, GitHub Actions Secrets / Variables를 설정하거나, `details.reason` 오류를 조사하거나, 설정 롤백을 준비하고 있다면 [LLM 서비스 제공자 설정 가이드](./llm-providers.md)를 먼저 확인하세요. 해당 문서는 provider 프리셋, Actions 변수 대조표, 런타임 기능 감지 경계 및 일반적인 오류 처리 제안을 한곳에서 관리합니다.

> 이 페이지의 provider/model/Base URL 설명은 이번에 새로운 외부 호환 의미를 추가하지 않았으며, 현재 운영 규약을 동기화하기 위한 것일 뿐입니다. 실제 호환성 판단은 여전히 현재 저장소에 고정된 의존성과 런타임 구현을 따릅니다:
> - 의존성 경계: `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`(`requirements.txt`와 일치).
> - 호환성 검증 진입점: `tests/test_system_config_service.py`, `tests/test_system_config_api.py` 및 기존 프런트엔드 모델 설정 페이지 회귀 테스트 케이스.
> - 폴백 경로: `.env` 설정 백업 + `POST /api/v1/system/config/import`로 복원하는 것을 우선합니다. 재시작 전에 이전 `LITELLM_MODEL` / `LLM_*` / `AGENT_LITELLM_MODEL` / `VISION_MODEL` / `LLM_TEMPERATURE` / `LLM_USAGE_HMAC_*`를 수동으로 되돌려 채울 수도 있습니다.

> **설명**: 이 페이지의 provider/model/base URL 설명은 현재 의존성 제약과 기존 규약을 그대로 따르며, 문서 보충일 뿐 새로운 런타임 provider, 모델 또는 Base URL 동작 변경을 도입하지 않습니다.

---

## 빠른 내비게이션: 어느 절을 봐야 할까요?

1. **【초보자】** "일단 시스템을 빨리 돌려보고 싶어요. 간단할수록 좋아요!" -> [【방식 1: 초간단 단일 모델 설정】으로 이동](#방식-1-초간단-단일-모델-설정초보자용)
2. **【중급 사용자】** "Key가 여러 개 있어서 백업 모델을 설정하고, 사용자 정의 주소(Base URL)도 바꾸고 싶어요." -> [【방식 2: 채널(Channels) 모드 설정】으로 이동](#방식-2-채널channels-모드-설정중급다중-모델용)
3. **【숙련자】** "복잡한 로드 밸런싱, 요청 라우팅, 심지어 이기종 다중 플랫폼 고가용성까지 하고 싶어요!" -> [【방식 3: YAML 고급 설정】으로 이동](#방식-3-yaml-고급-설정숙련자-사용자-정의용)
4. **【로컬 모델】** "Ollama 로컬 모델을 쓰고 싶어요!" -> [【예시 4: Ollama 로컬 모델 사용】으로 이동](#예시-4-ollama-로컬-모델-사용)
5. **【비전 모델】** "이미지로 종목 코드를 인식하고 싶어요!" -> [【확장 기능: 이미지 인식 모델(Vision) 설정】으로 이동](#확장-기능-이미지-인식-모델-vision-설정)

---

## Generation Backend(Phase 4)

Generation backend는 일반 분석, 시장 장 마감 리뷰 및 `generate_text()`의 외부 런타임 선택입니다. 기본값은 여전히 `litellm`이며, 무설정 경로는 기존 동작과 동일하게 유지됩니다. `codex_cli` / `claude_code_cli` / `opencode_cli`는 명시적으로 opt-in하는 로컬 CLI backend이며, 현재 **experimental/limited**로 표시됩니다.

```env
GENERATION_BACKEND=litellm
GENERATION_FALLBACK_BACKEND=litellm
GENERATION_BACKEND_TIMEOUT_SECONDS=300
GENERATION_BACKEND_MAX_OUTPUT_BYTES=1048576
GENERATION_BACKEND_MAX_CONCURRENCY=1
LOCAL_CLI_BACKEND_MAX_CONCURRENCY=1
# 선택 사항: 비워 두면 로컬 OpenCode 기본 모델을 사용하며, 설정하면 --model 덮어쓰기 값으로 OpenCode에 전달됩니다.
# OPENCODE_CLI_MODEL=provider/model
AGENT_BACKEND=auto
AGENT_GENERATION_BACKEND=auto
```

- `GENERATION_BACKEND=litellm|codex_cli|claude_code_cli|opencode_cli`. 로컬 CLI backend는 generation backend이지 LiteLLM provider가 아닙니다. `LITELLM_MODEL=codex_cli/...`, `LITELLM_MODEL=claude_code_cli/...` 또는 `LITELLM_MODEL=opencode_cli/...`처럼 쓰지 마세요.
- `GENERATION_BACKEND=opencode_cli`일 때는 기본적으로 `--model`을 전달하지 않으며, 로컬 OpenCode가 자체 기본 모델 설정을 사용합니다. `OPENCODE_CLI_MODEL`은 선택적 덮어쓰기 값일 뿐이며, 설정했을 때만 단일 `--model` 인자로 OpenCode에 전달됩니다. provider 인증, 계정 및 모델 가용성은 로컬 OpenCode 자체 설정이 담당하며, DSA는 이 설정들을 대신 관리하지 않습니다.
- `GENERATION_FALLBACK_BACKEND`를 설정하지 않으면 기본값은 `litellm`입니다. 로컬 `.env`에 명시적으로 빈 값 `GENERATION_FALLBACK_BACKEND=`를 쓰면 backend 수준 fallback을 비활성화합니다. primary와 fallback이 같으면 no-op으로 해석됩니다. 저장소에 포함된 GitHub Actions workflow는 이 변수를 설정하지 않으면 명시적으로 `litellm`을 내보내므로, Actions에서 backend fallback을 비활성화하려면 fallback을 primary backend로 설정하세요. 예: `GENERATION_BACKEND=codex_cli` + `GENERATION_FALLBACK_BACKEND=codex_cli`.
- `GENERATION_BACKEND=codex_cli|claude_code_cli`이고 Gemini/OpenAI/Anthropic/DeepSeek API Key가 없더라도, 일반 분석과 시장 장 마감 리뷰는 여전히 로컬 CLI backend를 시도합니다. 해당 executable이 없으면 구조화된 `command_not_found`를 반환하며, "API Key 미설정" 오류를 내지 않습니다.
- 현재 `codex_cli` preset은 `codex --ask-for-approval never exec --sandbox read-only --output-last-message <temp-file> -`를 사용합니다. 일반 분석은 무인 생성 작업이므로 `never`로 고정하여 비대화형 실행이 수동 승인 요청에서 멈추는 것을 방지하면서, `read-only`로 읽기 전용 경계를 유지합니다. DSA는 임시 파일에서 최종 응답을 읽습니다. Codex CLI가 stdout에 동시에 출력하는 중복 내용은 진단 미리보기와 출력 크기 집계에서 제외되며, 주 분석 JSON 파싱에 참여하지 않습니다. 공식 근거는 [Codex non-interactive mode](https://developers.openai.com/codex/noninteractive)와 [Codex CLI command line options](https://developers.openai.com/codex/cli/reference)를 참고하세요. 이 저장소는 현재 `codex-cli 0.144.3`을 실제로 검증했으며, 더 넓은 최소 버전을 선언하지 않습니다. CLI 버전이 preset 인자를 지원하지 않으면 DSA는 구조화된 `capability_unsupported` / `cli_contract_unsupported` 진단을 반환하며, backend fallback이 설정된 경우 `litellm`으로 폴백합니다.
- 현재 `claude_code_cli` preset은 `claude --safe-mode --tools "" --disallowedTools "mcp__*" --strict-mcp-config --no-session-persistence --output-format json -p <static instruction>`를 사용하며, 전체 DSA prompt는 stdin으로 전달됩니다. DSA는 Claude JSON envelope의 `result/success` 최종 필드에서만 텍스트를 추출합니다. 이후 `--json-schema`를 활성화하면 schema mode는 반드시 `structured_output`을 추출해야 하며, 여전히 DSA의 기존 JSON validator, minimal parser contract, `_parse_response()`, integrity retry, placeholder fill 및 usage telemetry를 거칩니다. 인자 근거는 [Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference)를 참고하세요. 이 PR의 smoke 검증 버전은 `claude 2.1.177 (Claude Code)`이며, 더 넓은 최소 버전을 선언하지 않습니다.
- 현재 `opencode_cli` preset은 `opencode --pure run --format json [--model <OPENCODE_CLI_MODEL>] <static instruction> --file <temp prompt file>`를 사용합니다. `OPENCODE_CLI_MODEL`을 명시적으로 설정한 경우에만 `--model`을 추가하며, 전체 DSA prompt는 권한이 통제된 임시 파일에 기록되고 argv에 들어가지 않습니다. DSA는 OpenCode JSON event 출력 중 도구 이벤트가 없는 `text` 내용만 파싱하고, 정상적인 `step_finish`를 요구합니다. `tool_use`, `error`, `question`, `permission` 등의 이벤트가 나타나면 구조화된 실패로 처리합니다. 인자 근거는 [OpenCode CLI reference](https://opencode.ai/docs/cli)를, 프로젝트 설정 병합 의미는 [OpenCode config reference](https://opencode.ai/docs/config)를 참고하세요. 이 PR의 smoke 검증 버전은 `opencode 1.17.11`이며, 더 넓은 최소 버전을 선언하지 않습니다.
- 로컬 CLI backend는 streaming을 지원하지 않습니다. stream을 요청하면 자동으로 non-stream으로 강등되며, 이로 인해 `capability_unsupported`를 반환하지 않습니다.
- 로컬 CLI usage는 보통 사용할 수 없으며, 시스템은 가짜 0 token, 가짜 cost 또는 가짜 cache telemetry를 기록하지 않습니다.
- 로컬 CLI 실행 상한에는 하드 경계가 있습니다: `GENERATION_BACKEND_TIMEOUT_SECONDS` 최대 `3600`, `GENERATION_BACKEND_MAX_OUTPUT_BYTES` 최대 `33554432`, `GENERATION_BACKEND_MAX_CONCURRENCY` 최대 `16`, `LOCAL_CLI_BACKEND_MAX_CONCURRENCY` 최대 `4`. 진단 stdout/stderr와 최종 응답의 합계가 출력 상한을 넘으면 구조화된 `output_too_large`를 반환합니다. `--output-last-message` preset의 경우 stdout에 중복 출력된 최종 응답은 중복 집계되지 않으며, `stdout_preview`로도 노출되지 않습니다.
- 로컬 CLI의 `stdout_preview` / `stderr_preview`는 구조화된 diagnostics에 기록되기 전에 값 길이에 의존하지 않고 짧은 자격 증명 할당도 마스킹합니다. 대문자 환경 변수 할당은 child-env의 fail-closed 민감 이름 판정을 따르고, JSON과 YAML / 일반 로그의 스칼라 할당은 더 좁은 자격 증명 필드 allowlist를 사용하며, URL은 계속 별도의 userinfo / webhook / 민감 파라미터 규칙을 사용합니다. `token_budget`, `session_id`, `sort_key` 등 일반적인 문제 해결 필드는 `token`, `session` 또는 `key` 부분 문자열을 포함한다는 이유만으로 삭제되지 않습니다. 단, 따옴표로 감싸지 않은 YAML 민감 스칼라는 같은 줄 안의 신뢰할 수 있는 경계가 없으므로, 그 값부터 줄 끝까지 fail-closed로 마스킹되며 같은 줄의 후속 필드도 유지되지 않습니다.
- 로컬 CLI의 기본 동시성은 1입니다. 유효 동시성은 `min(LOCAL_CLI_BACKEND_MAX_CONCURRENCY, GENERATION_BACKEND_MAX_CONCURRENCY)`이며, `MAX_WORKERS`를 상속하지 않습니다.
- `AGENT_GENERATION_BACKEND=auto`는 `GENERATION_BACKEND`의 local CLI 값을 상속하지 않으며, Agent 도구 호출은 계속 LiteLLM을 사용합니다. Web 설정 페이지는 `auto|litellm`만 노출합니다. 직접 `AGENT_GENERATION_BACKEND=codex_cli|claude_code_cli|opencode_cli`를 작성해도 text-only Agent mode는 구현되지 않으며, 명확한 unsupported tool-calling 진단을 반환합니다.
- Phase 6a의 DSA Tool Surface는 도구 schema, 권한 메타데이터, scope guard, 구조화된 오류 및 감사/마스킹 기능을 유지합니다. 기본 LiteLLM은 기존 registry/runner를 계속 사용하며, runtime 제거로 인해 도구 진입점을 개조하지 않습니다. `codex_cli` / `claude_code_cli` / `opencode_cli`는 여전히 generation-only이며, Agent tool fallback으로 사용할 수 없습니다.
- Web 설정 페이지의 생성 백엔드 빠른 점검은 저장된 `.env`, 런타임 대체 값 및 저장되지 않은 초안만 읽습니다. 설정을 쓰거나 런타임을 다시 불러오거나 실제 모델 요청을 보내지 않습니다. `available`은 현재 설정이 실행을 시도할 조건을 갖췄다는 의미일 뿐입니다. JSON 스모크 테스트는 별도의 명시적 작업으로, 서버에 고정된 JSON 프롬프트와 schema를 사용해 실제 생성 백엔드 요청을 한 번 보내며, 추출기, JSON 계약, 타임아웃, 출력 제한 및 usage-unavailable 의미를 검증합니다.
- `GET /api/v1/system/config/generation-backends/status`는 저장된 설정만 읽습니다. 저장되지 않은 초안은 `POST /api/v1/system/config/generation-backends/status/preview` 또는 `POST /api/v1/system/config/generation-backends/smoke-test`를 호출해야 합니다. 마스킹된 키 필드는 저장된 값을 계속 사용합니다. `health_status`와 `last_error_code/message`는 이번 계산 결과만 나타내며, 과거의 영속적인 상태가 아닙니다.

### 종목 문답 세션 상태와 업그레이드

서버가 주 토론 대상과 세션 Skill을 통합 저장하며, LiteLLM single / 기존 multi는 같은 수락 스냅샷을 소비합니다. Skill을 생략하거나 `null`로 보내면 저장된 선택을 그대로 사용합니다(선택이 없으면 설정 기본값 사용). 명시적 `[]`는 선택 해제를 저장하고 내장 기본값을 사용하며, 설정의 비어 있지 않은 Skill을 활성화하지 않습니다. 이름은 서버 인덱스에서 유일하게 일치할 때만 확정됩니다. 비교는 종목을 전환하지 않으며, 모델 실패/중지가 수락된 상태를 취소하지 않습니다. 동시성 또는 세션 인스턴스 충돌이 발생하면 수동으로 새로 고친 뒤 다시 시도하세요. 페이지는 입력과 제출 대기 중인 선택을 유지하며 자동으로 재전송하지 않습니다.

이전 세션은 명확한 코드만 복원하며, 과거 이름으로 새 사실을 만들어내지 않습니다. "分析600519 → 改看宁德时代 → 风险呢"(600519 분석 → 宁德时代(닝더스다이)로 변경 → 리스크는?)는 재확인이 필요하며, 600519를 계속 사용할 수 없습니다. 업그레이드는 상태 열을 자동으로 추가하며, 메시지/Skill/리포트를 삭제하지 않습니다. 업그레이드 또는 롤백 전에 백엔드를 중지하고 SQLite backup 또는 서비스 중지 후 전체 백업을 사용하세요(WAL이 활성 상태일 때 주 파일만 복사해서는 안 됩니다). 원래 설정, 데이터베이스 위치 및 데이터 디렉터리를 유지하고, 짝이 맞는 백엔드/Web을 업데이트한 뒤 재시작하며, 테이블이나 열을 수동으로 삭제하지 마세요. 롤백 시 새로 추가된 열은 유지되며, 이전 코드도 메시지와 Skill을 계속 기록할 수 있습니다. 다시 업그레이드할 때 롤백 기간에 새로 추가된 사용자 메시지가 발견되면 먼저 미확인으로 표시하고, 사용자가 대상을 명시적으로 확인하도록 합니다. 이전/새 쓰기 프로세스를 섞어 실행하는 것은 지원하지 않습니다. 분리 배포에서는 업그레이드 시 백엔드를 먼저, Web을 나중에, 롤백 시 Web을 먼저, 백엔드를 나중에 처리합니다.

코드와 이름을 섞어 쓰면 비교 범위에 둘 다 포함됩니다. 바로 인접한 명확한 코드는 같은 이름의 상장 시장 모호성을 해소할 수 있습니다(예: `688981中芯国际`). `从600519改看300750` / `把600519换成300750`(600519에서 300750으로 변경)은 동작어에 연결된 목적지에 따라 300750을 확정하며, 현재 이미 300750이거나 중복 전송했다는 이유로 600519로 되돌아가지 않습니다. 매번 수락할 때마다 메시지를 저장하고 버전을 증가시킵니다. 명확한 종목 전환은 새 대상의 도구 범위만 열고, 일치하지 않는 이전 리포트 힌트를 제거합니다. 목적지에 여러 후보가 있으면 명확히 해야 하며, 마지막 것을 임의로 고르거나 현재 대상을 제외한 뒤 추측해서 고를 수 없습니다.

이미 주 대상이 있을 때 `看看近期走势` / `分析一下财务状况` / `分析风险`(최근 흐름 보기 / 재무 상태 분석 / 리스크 분석)은 정상적으로 분석을 이어가며, 원래 확인 출처와 시각을 유지합니다. `分析300750` 또는 유일하게 일치하는 이름은 여전히 새 대상을 확정할 수 있습니다. 단독 "分析／看看"(분석/보기) 뒤에 이어지는 텍스트는 종목 전환을 증명하지 않습니다. 명확하지만 확정할 수 없는 "改看…"(…로 변경)는 명확화가 필요하며 분석을 시작하지 않습니다. 이전 이력도 같은 방향 및 동작 판정을 따르지만, 유효한 명확한 코드로만 사실을 세웁니다. 일반 후속 질문은 후보를 유지하고, 확정할 수 없는 새 전환은 이전 후보를 무효화하며, 이후 후속 질문이 이를 되살릴 수 없습니다. 이후의 명확한 코드로 다시 세울 수 있습니다. 과거 이름은 대상 변경의 증거로만 쓰이며 확인 사실을 보충해 만들지 않습니다. 복원 결과를 읽어도 종목을 역기록하거나 버전을 증가시키지 않습니다.

부정, 질문, 조건 또는 인용 속의 전환은 긍정 확인으로 간주하지 않습니다. `不要改看300750，继续分析600519`(300750으로 바꾸지 말고 600519 계속 분석)는 600519를 유지합니다. `是否改看300750？`(300750으로 바꿀까?)는 대상을 유지하고 명확화하며, 300750을 열지 않습니다. 코드와 이름은 실제 등장 위치에 따라 해석됩니다. 이전 이력에서는 목적지 위치의 유효한 코드만 확정할 수 있으며, 문장의 다른 곳에 있는 같은 코드가 과거 이름을 대신해 사실을 만들 수 없습니다. 처음에 유효한 코드 / 유일한 이름만 단독으로 입력하면 여전히 확정할 수 있지만, 임의의 텍스트 속 유일한 언급은 자동으로 확정되지 않습니다.

`如果600519下跌，就改看300750`(600519가 하락하면 300750으로 변경)처럼 인접한 조건절과 귀결절은 쉼표로 구분되어 있더라도 질문만 저장하고 명확화하며, 즉시 종목을 전환하거나 분석을 시작하지 않습니다. 이전 이력 복원도 이를 새 확인으로 간주하지 않습니다. 부정된 강/약/선택 비교는 참여 대상을 제공하지 않습니다. 예를 들어 `不要研究600519和300750的区别，继续分析600519`(600519와 300750의 차이는 연구하지 말고 600519 계속 분석)는 여전히 600519를 정상 분석하며, 도구 범위는 600519뿐입니다. 독립된 절의 긍정 요청은 메시지 전체의 조건/부정에 의해 가려지지 않습니다.

종목 문답 개별 종목 백테스트 도구의 요약, 상세, 총계 및 페이지 나누기는 guard가 검증한 시장 식별 정보를 공통으로 사용합니다. 합법적인 접두사/접미사와 기존 CN 기록기의 숫자 저장 키 모두 읽을 수 있으며, 순수 코드 인덱스로 다른 시장을 다시 선택하지 않습니다. 숫자 키는 검증된 SH / SZ / BJ 대상에 대해서만 원래 기록 규칙에 따라 생성됩니다. 상세는 같은 대상의 분석 출처와 연결되어야 하며, 출처에 명시된 다른 시장은 인수하지 않습니다. 숫자 요약은 같은 백테스트 구간/엔진의 같은 대상 상세 근거가 있어야 하며, 충돌하는 숫자 출처가 있으면 해당 요약을 인수하지 않습니다. 귀속을 증명할 수 있는 데이터가 없으면 정상적으로 데이터 없음을 반환합니다. 시장 필드가 없는 정상적인 이전 CN 분석은 기존 순수 코드 저장 규약을 따르며, 숫자 키를 일괄 제외하지 않습니다. 엄격한 대상을 제공하지 않는 기존 service / repository 진입점은 legacy 동작을 유지하며, 이력 데이터를 마이그레이션하거나 다시 쓰지 않습니다. 이 내부 대상 파라미터는 기존 도구의 요약/상세 읽기에만 사용되며, 날짜/phase 동적 집계는 지원하지 않습니다. 지원하지 않는 조합을 명시적으로 요청하면 오류를 보고하며, 식별 제약을 버리지 않습니다.

일반 후속 질문 속의 부수적 언급은 도구 범위를 확장하지 않습니다. 엄격 Chat의 기존 종목 도구는 식별, scope 및 적용 가능성 검사를 공유하며, 이번 도구 호출에서 검증된 대상으로 캐시를 읽고 데이터 소스를 선택합니다. 일봉, 기술적 분석 및 실시간 시세는 주식/지수 구분을 유지하며, 캐시가 없을 때 같은 코드의 주식으로 바꿔 조회하지 않습니다. 실행 전 필수 식별 정보가 무효화되면 영향을 받는 대상만 거부하며, 여전히 확인 가능한 다른 scope 구성원은 함께 비활성화되지 않습니다. 검증 후 같은 호출 안에서는 레지스트리를 다시 읽어 재분류하지 않습니다. 매물대(칩 분포), 회사 자료, 자금 흐름 및 개별 종목 백테스트는 지수를 지원하지 않으며 지원하지 않음을 명확히 반환합니다. 원래 시장 및 ETF 조건은 유지됩니다. 엄격한 사용자 정의 도구가 적용 유형을 선언하지 않으면 해당 호출만 거부합니다. 뉴스 대상은 확인된 식별 정보/이름으로 결정되며, 모델이 추측한 다른 종목 이름을 채택하지 않습니다.

같은 이름 세션의 현재 Bot과 Web은 번갈아 질문할 수 있습니다. Web에서 대상이 확인된 후 Bot의 일반 후속 질문은 해당 대상의 엄격한 도구 범위를 사용하며, 합법적인 비교는 이번 턴에만 비교 대상을 추가합니다. 둘 다 Web 주 대상과 그 확인 출처/시각을 유지하며, 종목 상태 버전을 증가시키지 않습니다. Bot은 새 주 대상을 독립적으로 영속화하지 않습니다. 명확한 종목 전환이 있거나 이전 대상을 안전하게 유지할 수 없으면 Web 상태는 재확인 대기 상태가 되며, 이전 대상이 신뢰할 수 있다고 계속 주장할 수 없습니다. 실제 이전 코드 / 롤백 기간 중의 알 수 없는 사용자 쓰기는 여전히 재확인을 요구하며, 현재 상태로 Bot에 인식될 수 없습니다. 현재 Bot 제출은 준비 스냅샷의 인스턴스, 버전 및 최신 사용자 메시지 앵커를 검증하며, 그사이 새로운 수락이 있었다면 이전 제출을 거부하고 이전 질문을 추가하거나 모델을 자동 재시도하지 않습니다. 응답, provider trace 및 요약은 여전히 해당 회차에 읽은 세션 인스턴스와 실제 메시지 출처에 묶이며, 삭제 후 재생성하면 이전 인스턴스의 늦은 쓰기를 받지 않습니다. Web의 늦게 도착한 초기 목록은 목록 표시를 갱신할 수 있지만, 새 요청/새 수락 인스턴스를 비우거나 그 stream을 취소할 수 없습니다. 정상적인 세션 없음 복원, 전환 및 새로 만들기는 여전히 기존 로직을 사용합니다.

세션 상태 계약은 모델 라우팅이나 Phase 2 generation-only 기능을 바꾸지 않습니다. Codex App Server 종목 문답 백엔드는 제거되었으며, Gate 잠금 해제를 기다리는 실행 진입점은 더 이상 제공되지 않습니다. 과거 Gate 0B의 BLOCKED 기록은 이로 인해 통과로 바뀌지 않으며, 통제된 실행 측의 상태 검증도 실제 런타임 계층이나 모든 플랫폼 업그레이드가 통과했음을 증명할 수 없습니다.

### Codex App Server 종목 문답 퇴역

Codex App Server 종목 문답 백엔드는 제거되었습니다. `AGENT_BACKEND`는 `auto`(권장, 기본 LiteLLM 유지) 또는 `litellm`만 지원합니다. 이전 `codex_app_server` 값은 불러오기, 표시, 내보내기는 가능하지만 실행 요청은 준비 및 수락 제출 전에 `backend_removed`를 반환하며, 모델, 계정 또는 provider를 자동으로 전환하지 않습니다. 「설정 → Agent 설정 → 종목 문답 생성 방식」에서 합법적인 값을 직접 선택해 저장하세요. 기존의 이전 값이 무관한 설정 저장을 막지는 않지만, 이전 값을 명시적으로 저장하거나 가져오면 거부되며 일부만 기록되지 않습니다. 상태 및 초안 미리보기는 설정만 검사하며, Codex 명령이나 schema/version 프로브를 시작하지 않고 모델도 호출하지 않습니다. 이력 세션, 종목 식별, Skill, 단일/멀티 Agent 및 provider trace는 기존 계약을 유지합니다. 독립된 `GENERATION_BACKEND=codex_cli` 일반 리포트 및 기타 generation-only는 이번 제거의 영향을 받지 않으며, 여전히 각자의 CLI와 기존 의존성이 필요합니다.

### Local CLI 로컬 backend 개인정보와 경계

- 로컬 CLI Backend는 오프라인 모델과 같지 않습니다. Codex / Claude Code / OpenCode 뒤의 서비스가 종목 코드, 뉴스, 보유 포지션 컨텍스트, 분석 prompt, 리포트 초안 등의 내용을 처리할 수 있습니다.
- Docker, 클라우드 서버, CI는 사용자 로컬 머신의 CLI 로그인 상태를 기본적으로 갖고 있지 않습니다.
- GitHub Actions는 설정 값을 전달할 뿐, 로컬 CLI를 설치하거나 로그인하지 않습니다. Actions에서 local CLI backend를 opt-in했는데 runner에 실행 파일이나 로그인 상태가 없으면 구조화된 실패가 표시되어야 합니다.
- DSA는 Codex/Claude/OpenCode credential 파일을 읽지 않지만, 하위 프로세스는 CLI 자체의 로그인 상태를 읽을 수 있습니다.
- macOS에서 Finder/Dock으로 데스크톱 앱을 실행하면 shell PATH를 상속하지 않습니다. 패키징된 데스크톱 앱은 백엔드를 시작할 때 일반적인 Homebrew 경로(예: `/opt/homebrew/bin`, `/usr/local/bin`)를 보충합니다. 설정 점검에서 여전히 CLI 실행 파일을 찾을 수 없다고 나오면 DSA를 완전히 종료한 뒤 다시 여세요. CLI 대화형 창을 여는 것은 이미 실행 중인 백엔드의 PATH를 바꾸지 않습니다.
- DSA는 기본적으로 최소한의 실행 환경만 상속하며, `CLAUDE_*`, `ANTHROPIC_*`, `OPENCODE_*`, `OPENAI_*`, `GOOGLE_*`, `GEMINI_*`, `AWS_*`, `AZURE_*`, `VERTEX_*`, `*_API_KEY`, `*_AUTH_TOKEN`, `*_ACCESS_TOKEN`, `*_SECRET`, `*_PASSWORD`의 와일드카드 상속을 거부하여 DSA API keys, provider tokens 및 webhook tokens의 유출 위험을 줄입니다. `CODEX_HOME`은 기존 Codex CLI 로그인 디렉터리와의 호환을 위해 남겨 둔 정확한 예외이며, `CODEX_CLI_*` 와일드카드는 복원되지 않습니다.
- `opencode_cli`는 임시 cwd에 최소 프로젝트 `opencode.json`을 기록하여 공유, 자동 업데이트, 스냅샷 및 일반적인 도구 권한을 끄지만, OpenCode resolved config에는 여전히 사용자 로컬의 전역 설정이 포함될 수 있습니다. 런타임 보안 경계는 `--pure`, env denylist, prompt file 권한 및 event extractor fail-closed에 함께 의존합니다.
- Web 설정 페이지는 안전한 preset만 노출하며, 임의의 command / argv / shell string 제출을 허용하지 않습니다.
- `codex_cli` / `claude_code_cli` / `opencode_cli`는 여전히 experimental/limited로 표시됩니다. CLI 버전이 이 저장소에서 검증한 비대화형 출력 계약을 지원하지 않으면 DSA는 구조화된 `capability_unsupported`, `cli_contract_unsupported`, `invalid_json`, `schema_validation_failed` 또는 해당 backend error를 반환하며, backend fallback이 설정된 경우 `litellm`으로 폴백합니다. 이러한 버전 드리프트 위험을 감수할 수 없다면 `GENERATION_BACKEND=litellm`을 유지하세요.
- `opencode_cli`는 OpenCode serve / web / ACP / MCP / attach / `--dangerously-skip-permissions`를 지원하지 않습니다. DSA는 OpenCode final text를 Agent tool success로 간주하지 않습니다.

## 방식 1: 초간단 단일 모델 설정(초보자용)

**목표:** API Key와 해당 모델명만 입력하면 바로 사용할 수 있습니다. 복잡한 개념을 다룰 필요가 없습니다.

한 가지 모델만 사용할 계획이라면 이것이 가장 빠른 방법입니다. 프로젝트 루트 디렉터리의 `.env` 파일을 여세요(없으면 `.env.example`을 복사해 `.env`로 이름을 바꾸세요).

Modelflare는 표준 Channels 설정을 사용합니다. 아래의 [Modelflare 예시](#예시-modelflare)를 참고하세요. 이 절은 단일 모델 legacy 설정을 유지하며, 기존 설정은 마이그레이션할 필요가 없습니다.

### 예시 1: 범용 서드파티 플랫폼 사용(OpenAI 형식 호환, 권장)

현재 시중의 서드파티 통합 플랫폼 대부분(예: SiliconFlow(硅基流动), AIHubmix, Alibaba Bailian(阿里百炼), Zhipu(智谱) 등)은 OpenAI의 인터페이스 형식과 호환됩니다. 플랫폼이 API Key와 Base URL을 제공한다면 아래 형식대로 그대로 설정하면 됩니다:

```env
# 플랫폼에서 발급받은 API Key를 입력
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
# 플랫폼의 인터페이스 주소를 입력(매우 중요: 끝에 보통 /v1이 반드시 붙어야 함)
OPENAI_BASE_URL=https://api.siliconflow.cn/v1
# 해당 플랫폼의 구체적인 모델명을 입력(매우 중요: 시스템이 인식할 수 있도록 앞에 반드시 openai/ 접두사를 붙여야 함)
LITELLM_MODEL=openai/deepseek-ai/DeepSeek-V3
```

### 예시 2: DeepSeek 공식 인터페이스 사용
```env
# DeepSeek 공식 플랫폼에서 발급받은 API Key를 입력
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
```
*이 한 줄만 입력하면 시스템은 기본적으로 `deepseek/deepseek-flash`를 사용합니다(이전 별칭 `deepseek/deepseek-v4-flash`는 임시 호환용).*
`deepseek-chat` / `deepseek-reasoner`는 DeepSeek 공식 공지에 따라 2026/07/24에 중단되었으므로 이전 설정은 마이그레이션하세요. 새 설정은 Web 빠른 채널 또는 명시적 `LITELLM_MODEL=deepseek/deepseek-flash`를 통해 `deepseek-flash` / `deepseek-v4-pro`로 마이그레이션할 것을 권장합니다.

### 예시 3: Gemini 무료 API 사용
```env
# 발급받은 Google Gemini Key를 입력
GEMINI_API_KEY=AIzac...
```

### 예시 4: Ollama 로컬 모델 사용
```env
# Ollama는 API Key가 필요 없으며, 로컬에서 ollama serve를 실행한 뒤 바로 사용 가능
OLLAMA_API_BASE=http://localhost:11434
LITELLM_MODEL=ollama/qwen3:8b
```

> **중요**: Ollama는 반드시 `OLLAMA_API_BASE`로 설정해야 하며, `OPENAI_BASE_URL`은 **사용하지 마세요**. 그렇지 않으면 시스템이 URL을 잘못 조합합니다(예: 404, `api/generate/api/show`). 원격 Ollama를 사용할 때는 `OLLAMA_API_BASE`를 실제 주소(예: `http://192.168.1.100:11434`)로 설정하세요. 현재 의존성 제약은 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`입니다(requirements.txt와 일치).

### Anspire Open legacy 호환 예시

기존의 Anspire 검색과 LLM이 Key를 공유하는 호환 경로는 계속 유지됩니다. 아래는 설정 예시이며, 모델과 게이트웨이 가용성은 계정 권한과 Anspire 콘솔을 기준으로 합니다. Web 설정 페이지에서 "연결 테스트"를 클릭해 확인할 수 있습니다.

```env
# Anspire Open API Keys(여러 개 지원, 쉼표로 구분)
# 발급: https://open.anspire.cn/dsa?share_code=QFBC0FYC
# 기본 우선순위 조건을 충족하면 시스템이 이 Key를 검색과 LLM 처리에 재사용합니다(예시용 대체 경로에 한함).
# 예시 모델: Doubao-Seed-2.0-lite; 예시 게이트웨이: https://open-gateway.anspire.cn/v6
ANSPIRE_API_KEYS=sk-xxxxxxxxxxxxxxxx
# 선택 사항: 콘솔 가용성에 따라 모델 또는 게이트웨이 전환
# ANSPIRE_LLM_MODEL=Doubao-Seed-2.0-pro
# ANSPIRE_LLM_BASE_URL=https://open-gateway.anspire.ai/v6
```

> **축하합니다! 초보자라면 여기까지 읽고 바로 프로그램을 실행하면 됩니다!**
> 연결이 되는지 테스트해 보고 싶다면, 루트 디렉터리에서 명령줄을 열고 `python scripts/check_env.py --llm`을 입력하세요.

---

## 방식 2: 채널(Channels) 모드 설정(중급/다중 모델용)

**목표:** 여러 플랫폼의 Key를 섞어 쓰고 싶고, 주 모델이 멈추거나 네트워크가 끊기면 자동으로 백업 모델로 전환되기를 원합니다.

**웹에서 바로 설정 가능:** 프로그램을 실행한 뒤 **Web UI의 "시스템 설정 -> AI 모델 -> AI 모델 연동"**에서 매우 직관적으로 시각적 설정을 할 수 있습니다!

> **새 편집 경험 보충**: DeepSeek, Alibaba Bailian(DashScope) 및 OpenAI `/v1/models`와 호환되는 기타 채널의 경우, 설정 페이지에서 이제 "모델 가져오기"를 바로 클릭해 `{base_url}/models`에서 사용 가능한 모델을 불러와 여러 개를 선택할 수 있습니다. 내부적으로는 여전히 기존의 `LLM_{CHANNEL}_MODELS=model1,model2` 쉼표 형식으로 저장됩니다. 채널이 해당 인터페이스를 지원하지 않거나, 인증에 실패하거나, 일시적으로 연결할 수 없더라도 모델 목록을 계속 수동으로 입력할 수 있으며 저장에는 영향이 없습니다.

### 첫 시작 설정 상태

백엔드는 읽기 전용 상태 인터페이스 `GET /api/v1/system/config/setup/status`를 제공하여, 첫 시작 흐름에서 가장 기본적인 몇 가지 설정이 준비되었는지 판단합니다: LLM 주 채널, Agent 채널, 관심 종목, 통지 채널 및 로컬 저장소. 이 인터페이스는 저장된 `.env`와 현재 프로세스 환경 변수만 읽으며, 런타임 설정을 다시 불러오거나 `.env`에 쓰거나 실제 모델을 테스트하거나 데이터베이스 파일을 생성하지 않습니다. 프런트엔드 마법사와 이후 smoke run은 이 인터페이스를 바탕으로 단계적으로 연결할 수 있습니다.

### Web 채널 편집기의 호환성 / 마이그레이션 / 폴백 규칙

- 프리셋의 provider / API Surface / Base URL / 예시 모델은 **폼 초기화**에만 사용됩니다. 실제로 저장되는 것은 여전히 사용자가 현재 입력한 `LLM_{CHANNEL}_PROTOCOL`, `LLM_{CHANNEL}_API_SURFACE`, `LLM_{CHANNEL}_BASE_URL`, `LLM_{CHANNEL}_MODELS`, `LLM_{CHANNEL}_API_KEY(S)`이며, 백그라운드에서 몰래 다른 provider 이름, Surface 또는 URL로 바꾸지 않습니다.
- `LLM_{CHANNEL}_API_SURFACE`는 `chat_completions`(기본값) 또는 `responses`를 선택할 수 있습니다. Responses는 현재 OpenAI-compatible 프로토콜만 지원하며, 채널 내 각 모델의 실제 LiteLLM provider가 모두 `openai`여야 합니다. 시스템은 현재 설치된 LiteLLM provider registry에서 직접 연결 접두사를 식별하고, `GET /api/v1/system/config`의 `llm_model_providers`를 통해 Web 편집기에 반환합니다. 프런트엔드와 백엔드는 더 이상 각자 provider 표를 유지하지 않습니다. 따라서 `anthropic/claude-*`, `xai/grok-*` 및 향후 LiteLLM에 새로 추가되는 직접 연결 provider가 로컬 화이트리스트 지연 때문에 OpenAI route로 잘못 감싸지지 않으며, 충돌하는 설정은 저장, 시작, 상태 진단 및 필터 진입점에서 일관되게 거부되고 `anthropic/responses/...`가 생성되지 않습니다. `deepseek-ai/DeepSeek-V3`, `Qwen/...`처럼 registry에 없는 게이트웨이 자체 모델 ID는 `openai/<게이트웨이 모델 ID>`로 정규화됩니다. 같은 채널의 모델은 반드시 같은 Surface를 사용해야 하며, 같은 정규화 route alias를 채널 간에 Chat과 Responses로 섞어 쓸 수 없습니다. 그렇지 않으면 Router가 같은 공개 alias 호출을 잘못된 endpoint로 스케줄링할 수 있습니다. 두 가지 Surface가 모두 필요하면 서로 다른 별칭을 사용해야 합니다. 설정 페이지의 "모델 가져오기"는 여전히 `{base_url}/models`만 호출합니다. "연결 테스트"는 선택된 Surface로 모델 목록의 첫 항목에 최소 요청을 한 번 보내고 `resolved_model`과 `resolved_api_surface`를 표시하며, 실패 후 다른 endpoint로 조용히 재시도하지 않습니다. `details.reason=model_access_denied`가 반환되면(예: Issue #1208에서 관측된 SiliconFlow / OpenAI Compatible이 LiteLLM을 거쳐 `Model disabled`를 반환한 경우), 이를 provider 문구에 기반한 best-effort 모델 가용성 진단으로 간주하고, 해당 모델이 현재 계정/key에서 활성화되어 있는지 먼저 확인하세요. 필요하면 모델 순서를 조정하거나 사용할 수 없는 모델을 제거한 뒤 다시 시도하세요. 다루지 않았거나 의미가 다른 provider 문구는 계속 대체 진단 경로를 탑니다. 선택적인 "런타임 기능 감지"는 사용자가 명시적으로 선택한 후에만 트리거되며, JSON / tools / stream / vision smoke 요청을 추가로 보냅니다. 결과는 현재 계정, 모델 및 endpoint에 대한 한 번의 best-effort 감지만을 나타냅니다. 위 감지가 반환하는 구조화된 진단 필드는 `.env`에 **다시 기록되지 않으며**, 저장을 막지도 않습니다.
- `details.reason=provider_blocked`가 반환되면, 서비스 제공자 또는 중계 게이트웨이가 이번 요청을 명시적으로 차단했음을 의미합니다. 이는 로컬 네트워크 / TLS 예외 및 `model_access_denied`와 구별되며, 계정 리스크 관리, 지역 또는 요청 출처 제한, 모델 권한, 대리점 게이트웨이 정책 및 콘텐츠 보안 정책을 먼저 확인해야 합니다.
- 런타임 기능 감지는 실제 LLM 요청을 발생시키므로 token / 이미지 입력 비용, RPM/TPM 속도 제한, 잔액 부족 또는 타임아웃이 발생할 수 있습니다. 감지 실패는 계정 권한, 모델 미활성화, endpoint 리전, 잔액, 서비스 제공자 호환 계층 또는 LiteLLM 변환 경로에서 비롯될 수 있으며, 해당 provider가 전역적으로 그 기능을 지원하지 않는다는 의미가 아닙니다. P3는 모든 실제 provider에 대해 온라인 smoke를 수행하지 않았습니다. 호환성 근거는 현재 의존성 제약 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`에서의 LiteLLM `completion()` / OpenAI I/O format / streaming / exception mapping, 그리고 OpenAI Chat Completions의 JSON mode, tool calling, streaming 및 vision input 형태입니다.
- 관련 외부 출처: LiteLLM Python SDK / OpenAI I/O format / streaming / exception mapping: <https://docs.litellm.ai/>; LiteLLM OpenAI-compatible 라우팅: <https://docs.litellm.ai/docs/providers/openai_compatible>; OpenAI Chat Completions: <https://platform.openai.com/docs/api-reference/chat/create>; JSON mode: <https://platform.openai.com/docs/guides/structured-outputs?api-mode=chat>; tool calling: <https://platform.openai.com/docs/guides/function-calling?api-mode=chat>; streaming: <https://platform.openai.com/docs/guides/streaming-responses?api-mode=chat>; vision input: <https://platform.openai.com/docs/guides/images-vision?api-mode=chat>.
- 채널을 저장할 때는 이번에 제출한 key만 업데이트하며, 채널 모드 전환 때문에 이전 설정 전체를 조용히 마이그레이션하지 않습니다. 유일하게 **함께 정리**되는 것은 런타임 모델 참조입니다. `LITELLM_MODEL`, `AGENT_LITELLM_MODEL`, `VISION_MODEL` 또는 `LITELLM_FALLBACK_MODELS`가 현재 활성화된 채널에 더 이상 존재하지 않는 모델을 가리키면, 설정 페이지가 저장 전에 이 무효 참조를 비우거나 제거하여 런타임이 계속 무효 모델을 가리키지 않도록 합니다. 현재 활성화된 채널에 선택 가능한 모델이 하나도 없더라도, legacy Key 뒷받침이 없는 관리형 provider의 이전 값은 정리됩니다. `cohere/*`, `google/*`, `xai/*` 같은 직접 연결 모델은 과거 `direct-env` 호환 유지 의미를 설명하기 위한 것일 뿐 가용성을 약속하지 않으며, 실제 사용 가능 여부는 각 업체의 공식 모델/API 문서에 따라 직접 검증하세요.
- 백엔드 일관성 근거: 설정 검증 경로는 `SystemConfigService._validate_llm_runtime_selection`(`src/services/system_config_service.py`)에서 `_uses_direct_env_provider`(`src/config.py`)를 통해 런타임 출처를 판단합니다. 현재 `gemini`, `vertex_ai`, `anthropic`, `openai`, `deepseek`만 관리형 key provider에 속하며, `cohere`, `google`, `xai`는 이 화이트리스트에 없으므로 직접 연결 모델로 유지됩니다.
- 폴백 방식도 최소한으로 유지됩니다. 해당 채널의 모델 목록을 되돌린 뒤 주 모델 / fallback을 다시 선택하거나, 데스크톱 앱에서 내보낸 백업 / 수동 `.env`로 이전의 `LLM_*`, `LITELLM_MODEL`, `AGENT_LITELLM_MODEL`, `VISION_MODEL`, `LLM_TEMPERATURE`, `LLM_USAGE_HMAC_*`를 복원하면 되며, 추가 마이그레이션 스크립트를 실행할 필요가 없습니다. Web에서 설정을 복원하려면 관리자 인증(`ADMIN_AUTH_ENABLED=true`)을 활성화한 뒤 `POST /api/v1/system/config/import`로 롤백할 수도 있습니다.
- 현재 저장소에서 이 경로의 의존성 제약은 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`입니다(`requirements.txt` 참고). 회귀 커버리지에는 `tests/test_system_config_service.py`, `tests/test_system_config_api.py` 및 `apps/dsa-web/src/components/settings/__tests__/LLMChannelEditor.test.tsx`가 포함됩니다.

> **외부 provider 예시 모델 설명**: `cohere/*`, `google/*`, `xai/*` 등의 provider 접두사 값은 현재 저장 시 정리 의미를 설명하기 위한 것일 뿐이며, **해당 의존성 제약 내에서의 모델별 가용성 보장을 의미하지 않습니다**. 문서나 테스트에 나오는 구체적인 모델명은 모두 설정 유지 동작의 예시일 뿐 운영 환경 권장 사항이 아닙니다. 실제 가용성은 해당 공식 모델 문서를 기준으로 하고, 저장소 의존성 제약 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`과 함께 재확인하세요.

### 폴백과 호환성 증거

- 의존성 제약과 조용한 정리 범위: `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`에서 저장 시 무효화된 runtime 모델 참조(`LITELLM_MODEL`, `AGENT_LITELLM_MODEL`, `VISION_MODEL`, `LITELLM_FALLBACK_MODELS`)만 정리하며, `cohere/*`, `google/*`, `xai/*` 등 채널이 아닌 직접 연결 모델은 유지됩니다.
- 폴백 방식: 데스크톱 앱에서 내보낸 백업을 `POST /api/v1/system/config/import`로 바로 복원할 수 있습니다. `.env`의 과거 `LITELLM_* / AGENT_LITELLM_MODEL / VISION_MODEL / LLM_TEMPERATURE / LLM_USAGE_HMAC_*`를 수동으로 되돌려 채운 뒤 재시작해도 적용됩니다. Web에서 가져오기를 실행하기 전에 관리자 인증(`ADMIN_AUTH_ENABLED=true`)을 먼저 켜세요.
- 폴백 회귀 증거: `tests/test_system_config_service.py::test_import_desktop_env_restores_runtime_models_after_cleanup`이 "정리 후 데스크톱 내보내기 백업으로 runtime 참조 복원"을 커버합니다.
- 직접 연결 provider 회귀 증거: `tests/test_system_config_service.py::SystemConfigServiceTestCase::test_validate_accepts_minimax_model_as_direct_env_provider`, `test_validate_accepts_cohere_model_as_direct_env_provider`, `test_validate_accepts_google_model_as_direct_env_provider`, `test_validate_accepts_xai_model_as_direct_env_provider`가 직접 연결 provider 유지 의미를 커버합니다.
- 프런트엔드 회귀 명령: `cd apps/dsa-web && npm run lint && npm run build && npm run test -- src/components/settings/__tests__/LLMChannelEditor.test.tsx`.
- 권장 폴백 작업 순서(설정 페이지 새로 고침 포함): 먼저 데스크톱 백업을 내보내고, `POST /api/v1/system/config/import`로 가져온 뒤, `GET /api/v1/system/config`로 페이지 설정을 새로 고치고, `LITELLM_MODEL / AGENT_LITELLM_MODEL / VISION_MODEL / LLM_TEMPERATURE / LLM_USAGE_HMAC_*`가 모델 목록과 일치하는지 확인한 후 계속 사용하세요.

### 자주 쓰는 공식 문서 출처(프리셋 provider / Base URL / 모델 명명 확인용)

- Modelflare: [빠른 시작](https://docs.modelflare.dev/quickstart/), [연결 엔드포인트](https://docs.modelflare.dev/guides/endpoints/), [모델과 그룹](https://docs.modelflare.dev/guides/models-and-groups/)
- OpenAI Compatible 규격(LiteLLM): <https://docs.litellm.ai/docs/providers/openai_compatible>
- OpenAI 공식: <https://platform.openai.com/docs/api-reference/chat>
- DeepSeek 공식: <https://api-docs.deepseek.com/>
- Anspire Open: <https://open.anspire.cn/dsa?share_code=QFBC0FYC>
- Alibaba Bailian DashScope 호환 모드: <https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope>
- Moonshot / Kimi 공식: <https://platform.moonshot.ai/docs/guide/compatibility>
- Anthropic 공식: <https://docs.anthropic.com/en/api/messages>
- Gemini 공식: <https://ai.google.dev/gemini-api/docs/openai>
- Cohere 공식: <https://docs.cohere.com/>
- Cohere API 참고: <https://docs.cohere.com/reference/>
- Cohere LiteLLM Provider: <https://docs.litellm.ai/docs/providers/cohere>
- Google Gemini API와 모델: <https://ai.google.dev/gemini-api/docs/openai>, <https://ai.google.dev/gemini-api/docs/models>
- Google LiteLLM Provider: <https://docs.litellm.ai/docs/providers/gemini>
- xAI 공식: <https://docs.x.ai/docs>
- xAI LiteLLM Provider: <https://docs.litellm.ai/docs/providers/xai>
- Ollama 공식: <https://github.com/ollama/ollama/blob/main/docs/api.md>

웹 버전을 쓰기 불편하다면 `.env` 파일에서 설정하는 것도 매우 편리하며, 여러 서드파티 플랫폼을 동시에 관리할 수 있습니다. 규칙은 다음과 같습니다:

1. **먼저 채널이 몇 개인지 선언합니다**: `LLM_CHANNELS=채널명1,채널명2`
2. **각 채널마다 설정을 따로 입력합니다**(모두 대문자 주의): `LLM_{채널명}_XXX`

### 예시: Modelflare

[Modelflare 가입](https://modelflare.dev/sign-up?utm_source=github&utm_campaign=daily_stock_analysis) 후 콘솔에서 API Key를 생성하고 다음과 같이 설정합니다:

```env
MODELFLARE_KEY=sk-xxx
```

`MODELFLARE_KEY`만 입력하면 백엔드가 Modelflare를 자동으로 활성화하며, 기본 주소는 `https://modelflare.dev/v1`, 모델은 `openai/gpt-6.1-sol`이므로 채널명, 주소 또는 모델을 입력할 필요가 없습니다. 명시적 YAML 또는 `LLM_CHANNELS`가 우선하며, Modelflare 명시적 채널 Key가 이 축약 설정보다 우선합니다. Key를 비우거나 채널을 비활성화하면 중지됩니다. 추론은 저장된 설정을 다시 쓰지 않습니다.

`modelflare` 채널 하나만 선언하고 채널 모델 목록을 입력하지 않았다면, 주 모델이 설정되지 않은 경우 기본적으로 `openai/gpt-6.1-sol`을 사용합니다. 주 모델을 설정하면 백엔드는 `LITELLM_MODEL`과 `openai/` 접두사가 붙은 백업 모델을 재사용하며, 주 모델은 `openai/<모델명>`을 사용합니다. 명시적 `LLM_MODELFLARE_MODELS`가 우선하며, 다중 채널에서는 여전히 각각 모델을 선언해야 합니다. 추론은 저장된 설정이나 모델 선택을 다시 쓰지 않습니다.

채널명이 `modelflare`이면 입력하지 않았거나 비워 둔 연결 주소는 자동으로 `https://modelflare.dev/v1`을 사용합니다. 명시적 `LLM_MODELFLARE_BASE_URL`이 우선합니다. 이 주소는 기본적으로 `openai` 프로토콜로 인식되고 인터페이스 기본값은 `chat_completions`이며, `LITELLM_MODEL`이 설정되지 않았으면 첫 번째 채널 모델을 사용합니다. 기본 모델도 계정에 접근 권한이 있어야 하며, API Key를 자동으로 보충하지 않습니다.

`gpt-6.1-sol`은 이 프로젝트의 Modelflare 기본 모델입니다. 계정 권한에 따라 실제로 사용 가능한 모델을 선택하고, Web의 「모델 가져오기」와 「연결 테스트」로 확인하세요. Base URL에 `/chat/completions`를 붙이지 마세요. Modelflare는 새 채널의 우선 템플릿이며, 저장된 채널과 주 모델은 템플릿 순서 조정으로 바뀌지 않습니다. Anspire Search는 여전히 `ANSPIRE_API_KEYS`로 독립적으로 설정합니다.

클라이언트의 빠른 추가 버튼과 채널 설명의 「Modelflare 전용 가입」은 모두 app UTM을 사용하며, README는 github UTM을 사용합니다. 새 채널에 아직 Key를 입력하지 않았거나 주 모델/백업 모델이 현재 활성화된 채널에 속하지 않으면, 상태 미리보기에 「설정 조정 필요」가 표시되고 구체적인 필드가 나열됩니다. Key를 보충하거나, 사용 가능한 모델을 선택하거나, 무효한 백업 모델을 비운 뒤 다시 시도하세요. 미리보기는 저장된 설정을 자동으로 다시 쓰지 않습니다.

### 예시: x6.ai

Web 설정 페이지에서 x6.ai를 선택하고 Key를 입력한 뒤 모델을 가져와 연결을 테스트하세요. 환경 변수와 GitHub Actions는 [x6.ai 채널 설정](llm-providers.md#x6ai-통합-플랫폼)을 참고하세요. 명시적 채널은 채널명, 프로토콜, 주소 및 모델을 함께 설정해야 합니다.

### 호환 예시: Anspire Responses API(GPT-5.6 이름은 관측 샘플)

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

Anspire 공식 연동 페이지는 `https://open-gateway.anspire.cn/v6/responses` 호출 방식을 공개하고 있습니다: <https://open.anspire.cn/model?link=sample&tab=models>. Responses 라우팅은 모델명으로 하드코딩하지 않습니다. 위의 GPT-5.6 이름은 현재 게이트웨이에서 관측된 샘플일 뿐이며, 장기적인 모델 목록으로 약속하지 않습니다. 모델, Surface 및 계정 권한은 채널의 실시간 `/models` 응답, 서비스 제공자 설명 및 연결 테스트를 기준으로 하세요.

### 예시: DeepSeek와 특정 중계 플랫폼을 함께 설정하고 백업 전환 설정
```env
# 1. 채널 모드를 켜고, 두 개의 채널 deepseek와 aihubmix를 선언
LLM_CHANNELS=deepseek,aihubmix

# 2. 채널 1: DeepSeek 공식 설정
LLM_DEEPSEEK_BASE_URL=https://api.deepseek.com
LLM_DEEPSEEK_API_KEY=sk-1111111111111
LLM_DEEPSEEK_MODELS=deepseek-flash,deepseek-v4-pro

# 3. 채널 2: 자주 쓰는 통합 중계 API 설정
LLM_AIHUBMIX_BASE_URL=https://api.aihubmix.com/v1
LLM_AIHUBMIX_API_KEY=sk-2222222222222
LLM_AIHUBMIX_MODELS=gpt-6.1-sol,claude-sonnet-4-6

# 4. 【핵심】주 모델과 백업 모델 목록 지정
# 평소에는 deepseek의 이 모델을 우선 사용:
LITELLM_MODEL=deepseek/deepseek-flash
# 선택 사항: Agent 종목 문답용 주 모델을 별도로 지정(비워 두면 주 모델을 상속)
AGENT_LITELLM_MODEL=deepseek/deepseek-v4-pro
# 주 모델이 실패하면 즉시 아래 두 백업 모델을 차례로 시도:
LITELLM_FALLBACK_MODELS=openai/gpt-6.1-terra,anthropic/claude-sonnet-4-6
```

### 예시: Ollama 채널 모드(로컬 모델, API Key 불필요)
```env
# 1. 채널 모드를 켜고 ollama 채널을 선언
LLM_CHANNELS=ollama

# 2. Ollama 주소 설정(로컬 기본 포트 11434)
LLM_OLLAMA_BASE_URL=http://localhost:11434
LLM_OLLAMA_MODELS=qwen3:8b,llama3.2

# 3. 주 모델 지정
LITELLM_MODEL=ollama/qwen3:8b
```

### 예시: Hermes 로컬 HTTP Generation(Phase 3)
```env
LLM_CHANNELS=hermes
LLM_HERMES_PROTOCOL=openai
LLM_HERMES_BASE_URL=http://127.0.0.1:8642/v1
LLM_HERMES_API_KEY=sk-local-hermes
LLM_HERMES_MODELS=hermes-agent
LITELLM_MODEL=openai/hermes-agent
```

Hermes는 예약된 채널명으로, 로컬 loopback `/v1` OpenAI-compatible generation만 지원합니다. Phase 3는 일반 분석과 JSON 출력만 검증하며, Stream/SSE, Tools, Vision, Agent tools, 원격 Hermes 또는 프로세스 수명 주기 관리는 지원하지 않습니다. Hermes API Key는 단일 `LLM_HERMES_API_KEY`만 사용할 수 있으며, `LLM_HERMES_API_KEYS`나 `LLM_HERMES_EXTRA_HEADERS`를 설정하지 마세요. Hermes 설정이 잘못되면 시스템은 legacy provider silent fallback을 막아 외부 모델로 잘못 전환되지 않도록 합니다. Web 설정 페이지에서 예약된 Hermes 채널을 저장하면 이전의 `LLM_HERMES_API_KEYS` / `LLM_HERMES_EXTRA_HEADERS`를 명시적으로 비우고 warning을 반환합니다. 이전 값을 복원하려면 `.env` 백업, Git 이력 또는 데스크톱 앱 내보내기 백업에서 수동으로 복원하세요. 단, Phase 3는 여전히 비어 있지 않은 다중 Key / Extra Headers 설정을 거부합니다.

### MiniMax 채널 모델 입력 설명

- For the official OpenAI-compatible MiniMax channel, use `MiniMax-M3.1-Flash,MiniMax-M3`. Explicit saved provider-prefixed IDs such as `minimax/MiniMax-M3.1-Flash` remain supported.
- Web 설정 페이지의 주 모델, Agent 주 모델, Fallback, Vision 드롭다운은 이 값을 원래대로 유지해 표시하며, 더 이상 `openai/minimax/<모델명>`으로 잘못 바꾸지 않습니다.

### 기본 모델 종목 문답 / LiteLLM 설정 호환 설명

- `AGENT_BACKEND=auto|litellm`일 때 종목 문답 Agent는 일반 분석과 같은 3단계 우선순위를 따릅니다: `LITELLM_CONFIG`(LiteLLM YAML) > `LLM_CHANNELS` > legacy provider keys. 상위 설정이 유효하게 적용되면 하위 설정은 이번 요청에 더 이상 참여하지 않습니다.
- YAML 모드에서 Agent는 LiteLLM `model_list` / `model_name` 라우팅 의미를 그대로 재사용합니다. 채널 모드에서는 `AGENT_LITELLM_MODEL`을 우선 읽고, 비어 있으면 `LITELLM_MODEL`을 상속하며, 이어서 `LITELLM_FALLBACK_MODELS`에 따라 fallback을 계속합니다.
- YAML / Channels를 활성화하지 않았고 `AGENT_LITELLM_MODEL`도 비어 있지만 로컬에 legacy 환경 변수가 남아 있다면, 종목 문답 Agent는 여전히 이전 설정을 상속합니다: `GEMINI_API_KEY + GEMINI_MODEL` -> `gemini/<model>`, `OPENAI_API_KEY + OPENAI_MODEL` -> `openai/<model>`, `ANTHROPIC_API_KEY + ANTHROPIC_MODEL` -> `anthropic/<model>`.
- 이 호환 로직은 "실패 시 백엔드의 실제 오류 원인 유지"와 "LLM 미설정 시 더 구체적인 진단 제공"만 강화하며, 기존의 `GEMINI_*` / `OPENAI_*` / `ANTHROPIC_*` / `LITELLM_*` 설정을 조용히 삭제, 비우기, 마이그레이션 또는 다시 쓰지 **않습니다**.
- 현재 환경에 유효한 Agent 모델 경로가 하나도 없으면 종목 문답 페이지는 계속 실패 의미로 반환하고 백엔드의 실제 설정 진단을 바로 표시합니다. 유효한 모델 출처를 하나라도 보충하면 복구되며, 추가 설정 마이그레이션 스크립트를 실행할 필요가 없습니다.
- 권장하는 새 설정 방식은 여전히 `LITELLM_MODEL` / `AGENT_LITELLM_MODEL`을 명시적으로 설정하거나 `LLM_CHANNELS`를 사용하는 것입니다. legacy provider keys는 현재 호환용 폴백 경로로 유지되어, 이전 `.env`, 로컬 macOS 개발 환경 및 기존 배포가 원활하게 계속 실행되도록 합니다.

### 종목 문답 표시 대화 컨텍스트 압축

기본적으로 종목 문답은 기존 동작대로 최근 20개의 표시 대화만 주입합니다. 기본 모델의 긴 세션에서 token을 절약해야 한다면 다음을 켤 수 있습니다:

```env
AGENT_CONTEXT_COMPRESSION_ENABLED=true
AGENT_CONTEXT_COMPRESSION_PROFILE=balanced
# 비워 두면 profile preset을 따름
AGENT_CONTEXT_COMPRESSION_TRIGGER_TOKENS=
AGENT_CONTEXT_PROTECTED_TURNS=
```

압축은 `session_id` 아래의 사용자에게 보이는 `user` / `assistant` 텍스트 이력만 처리하며, provider trace, thinking blocks, tool calls 또는 tool results는 처리하지 않고 같은 턴의 도구 호출 전달도 바꾸지 않습니다. 세 가지 preset은 각각 `cost`(6000 tokens / 2턴 보호), `balanced`(12000 / 4), `long_context_raw_first`(24000 / 6)입니다. trigger / protected를 비워 두면 현재 profile을 따르고, 명시적으로 입력하면 profile을 덮어씁니다.

종목 문답 single-agent 경로는 DeepSeek V4 thinking + tool-call의 턴 간 프로토콜 재생을 위해 provider-aware trace 별도 트랙을 추가로 유지합니다. 같은 턴에 `tool_calls`와 `reasoning_content`가 동시에 나타날 때만 현재 `session_id + provider + model` 기준으로 최근 3개의 최소 프로토콜 자료를 저장하고, 다음 턴에서 원래 시간 순서대로 해당 표시 assistant 응답 앞에 다시 삽입합니다. 이 trace는 원래대로 유지하거나 통째로 버릴 수만 있으며, 요약에 참여하지 않고 Web 세션 메시지에 기록되지 않으며 `.env` 설정도 추가하지 않습니다. model/provider가 일치하지 않거나, 앵커가 summary에 덮였거나, 예산이 부족하면 통째로 건너뜁니다. Claude extended thinking은 이번에 adapter/storage 수준의 opaque `thinking` / `redacted_thinking` / `signature` blocks plumbing과 오프라인 fixture만 다루며, 운영 환경 종단 간 지원을 선언하지 않습니다. multi-agent trace 주입은 여전히 follow-up입니다. 외부 프로토콜 근거로는 DeepSeek thinking mode 문서(<https://api-docs.deepseek.com/guides/thinking_mode>)와 Anthropic Claude extended thinking 문서(<https://platform.claude.com/docs/en/docs/build-with-claude/extended-thinking>)가 있으며, LiteLLM 호환 범위는 여전히 `requirements.txt`의 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`을 기준으로 합니다.

### 엄격한 temperature 모델 호환 설명

- Moonshot 공식 문서에 따르면 Kimi API는 OpenAI 인터페이스와 호환되며, Base URL은 `https://api.moonshot.ai/v1`을 사용합니다: <https://platform.kimi.ai/docs/guide/kimi-k2-6-quickstart>
- LiteLLM 공식 문서는 OpenAI Compatible 채널 모델명에 `openai/` 접두사를 사용하도록 요구합니다: <https://docs.litellm.ai/docs/providers/openai_compatible>
- Moonshot 공식 호환성 문서는 두 가지 고정값을 구분합니다: **thinking 모드는 `1.0` 고정, non-thinking 모드는 `0.6` 고정**이며, 다른 값을 전달하면 인터페이스가 거부합니다: <https://platform.moonshot.ai/docs/guide/compatibility#parameters-differences-in-request-body>
- OpenAI Chat Completions 규격에서 `temperature`는 선택 파라미터입니다. GPT-5 / GPT-6 / o 시리즈 등 기본 온도만 받는 모델에 대해서는, 이 프로젝트가 사용자의 `LLM_TEMPERATURE`를 다시 쓰는 대신 요청 계층에서 `temperature`를 생략하여 서버가 기본값을 사용하도록 합니다: <https://platform.openai.com/docs/api-reference/chat/create>
- 현재 저장소의 런타임 의존성 제약은 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`입니다(`requirements.txt` 참고). 이번 호환 로직은 이 제약에서 주 분석, 시장 장 마감 리뷰, Agent의 LiteLLM 직접 연결, 그리고 시스템 설정 페이지의 채널 연결 테스트를 회귀 검증했습니다.
- 따라서 이 프로젝트는 요청을 보내기 전에 **실제 요청 모드**에 따라 `kimi-k2.6` 및 그 `kimi-k2.6-*` 변형을 정규화합니다. 기본 / thinking 경로는 `temperature=1.0`을 사용하며, LiteLLM YAML 라우팅 별칭에 `litellm_params.extra_body.thinking.type: disabled`(또는 동등한 non-thinking 설정)를 명시했다면 자동으로 `temperature=0.6`으로 전환합니다. `.env`나 Web 설정에 저장한 `LLM_TEMPERATURE`는 다시 쓰이지 않습니다.
- 호환 플랫폼이 수록되지 않은 새 모델에 대해 명확한 파라미터 오류(예: `temperature` 미지원, 기본값 `1.0`만 사용 가능, `top_p` 미지원)를 반환하면, 런타임은 **현재 요청**에 대해 파라미터를 한 번 수정해 재시도합니다. 재시도가 성공한 경우에만 그 전략을 현재 프로세스 안에 캐시합니다. 이 캐시는 `.env`에 다시 기록되지 않으며, 서비스를 재시작하면 설정과 적응 규칙에 따라 다시 판단합니다.
- 이미 일부 내용을 생성한 스트리밍 응답에 대해서는, 시스템이 출력 도중에 파라미터를 전환하지 않습니다. 여전히 기존의 "같은 모델 비스트리밍 재시도 / fallback 모델" 안정 경로를 따라, 일관성 없는 응답이 이어 붙는 것을 방지합니다.
- `SystemConfigService`는 Web 설정 저장 / 데스크톱 앱 `.env` 가져오기 시 사용자가 제출한 key만 업데이트하며, 엄격한 temperature 모델로 전환했다는 이유로 기존 `LLM_TEMPERATURE`를 조용히 비우거나 마이그레이션하거나 다시 쓰지 않습니다. 채널 테스트 요청의 임시 파라미터 전략도 설정 파일에 다시 기록되지 않습니다.
- 엄격하지 않은 주 모델, 엄격하지 않은 fallback, 그리고 일반 모델로 다시 전환한 후의 요청은 여전히 사용자가 설정한 온도를 사용합니다. 즉, 이전 설정은 마이그레이션할 필요가 없으며 모델을 전환하면 원래 동작이 자동으로 복원됩니다.
- 이 저장소의 호환성 회귀 커버리지는 `tests/test_llm_channel_config.py`, `tests/test_market_analyzer_generate_text.py`, `tests/test_agent_pipeline.py`, `tests/test_system_config_service.py`를 참고하세요.
- 최소 롤백 방식: 이번 LLM 파라미터 적응 관련 변경을 바로 되돌리면 되며, 기존 `LLM_TEMPERATURE` 설정을 별도로 마이그레이션할 필요가 없습니다.

### 호환성 및 폴백 재검토 체크리스트(PR 리뷰 기준)

- 런타임 의존성 제약: `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`(`requirements.txt`와 일치).
- 회귀 검증 진입점:
  - 채널 모델 탐색 및 연결: `tests/test_llm_channel_config.py`
  - 런타임 소스 정리 및 복원(데스크톱 내보내기 백업 경로 포함): `tests/test_system_config_service.py`
  - 인터페이스 검증 및 문제 지향 필드: `tests/test_system_config_api.py`
  - 설정 페이지 상호작용 및 저장 후 안내: `apps/dsa-web/src/components/settings/__tests__/LLMChannelEditor.test.tsx`
- 이전 설정 폴백 경로: `데스크톱 내보내기 백업 -> /api/v1/system/config/import`, 또는 `LLM_* / LITELLM_* / AGENT_LITELLM_MODEL / VISION_MODEL / LLM_TEMPERATURE / LLM_USAGE_HMAC_*`를 수동으로 복원합니다. Web에서 백업을 가져오기 전에도 `ADMIN_AUTH_ENABLED=true`가 필요하며, 그렇지 않으면 403을 반환합니다.

> **치명적 함정 주의**: `LLM_CHANNELS`를 활성화하면 외부에 직접 작성한 `DEEPSEEK_API_KEY`나 `OPENAI_API_KEY`는 **모두 무효가 됩니다(시스템이 일괄 무시)**! 둘 중 **하나만 선택하세요**. 초보자 모드와 채널 모드를 모두 작성해 충돌이 생기지 않도록 절대 주의하세요.
> **Docker 주의**: `docker compose environment:`나 `docker run -e`에서 `LITELLM_MODEL`, `LLM_CHANNELS`, `LLM_DEEPSEEK_MODELS` 등의 변수를 명시적으로 전달하면, 컨테이너 재시작 후 이 환경 변수가 Web 설정 페이지가 기록한 `.env`를 덮어쓰므로 배포 설정도 함께 수정해야 합니다.

### 호환 근거와 폴백 감사 설명(이번 PR 적응 설명)

- 공식 및 런타임 호환 근거는 두 계층입니다. 첫째는 공식 인터페이스 의미(LiteLLM OpenAI-compatible 라우팅, OpenAI Chat Completions, Moonshot/Kimi 문서 및 공식 모델 설명), 둘째는 이 저장소의 현재 런타임 의미(`litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`)에서의 실제 오류 분류입니다.
- 이번 호환 복구는 "로컬 런타임 오류 분류 + 단일 요청 수정 재시도 + 프로세스 내 캐시" 전략만 사용하며, `.env`에 쓰지 않고 설정 마이그레이션도 하지 않습니다. 실행 경로에서만 지원되지 않는 파라미터(`temperature`, `top_p`, `presence_penalty`, `frequency_penalty`, `seed`)를 동적으로 회피합니다. 롤백하려면 추가 마이그레이션 명령 없이 이전 값을 복원하면 됩니다.
- 회귀와 증거: `tests/test_llm_param_recovery.py`, `tests/test_system_config_service.py`, `tests/test_llm_channel_config.py`, `tests/test_system_config_api.py`, `tests/test_market_analyzer_generate_text.py`, `tests/test_agent_pipeline.py`. 데스크톱 가져오기 및 런타임 정리 폴백은 `test_import_desktop_env_restores_runtime_models_after_cleanup`가 별도로 직접 커버합니다.

---

### LLM usage HMAC 텔레메트리

P0a usage telemetry는 실제로 전송된 message에 대해 HMAC-SHA256 지문을 생성하여, 이후 같은 prompt/message 접두사가 안정적인지 판단하는 데 사용합니다. 이 기능은 로컬 `llm_usage` 레코드에만 기록하며, prompt, provider 파라미터, cache hint, 모델 출력 또는 fallback 순서를 바꾸지 않습니다.

Usage 출처는 세 단계로 읽습니다:

- provider / LiteLLM 공개 응답 필드 `usage`를 우선 읽습니다.
- 그다음 LiteLLM 공개 응답 필드 `usage_metadata`를 읽습니다.
- 마지막으로만 `_hidden_params["usage"]`를 읽습니다. 이는 LiteLLM private/internal의 best-effort fallback이며 안정적인 공개 계약이 아닙니다. 없을 때는 usage/cache telemetry가 불완전할 수 있음을 의미할 뿐, 모델 요청 실패를 의미하지 않습니다.

Cache token 정규화는 allowlisted best-effort normalization만 수행합니다. 공식 안정 계약, LiteLLM의 현재 정규화 동작, 이 저장소의 호환 allowlist가 혼동되지 않도록 외부 필드 근거와 런타임 경계를 다음과 같이 정리합니다:

| Provider / 출처 | 읽는 필드 | 근거와 경계 | 커버리지 |
| --- | --- | --- | --- |
| OpenAI | `usage.prompt_tokens_details.cached_tokens` | 공식 Prompt Caching 문서에 따르면 1024 tokens 미만에서도 `cached_tokens=0`을 반환합니다: <https://developers.openai.com/api/docs/guides/prompt-caching> | unit/mock 커버. 이 PR에서는 OpenAI live smoke를 하지 않음 |
| Anthropic | `cache_creation_input_tokens` / `cache_read_input_tokens` / `input_tokens` | 공식 Prompt Caching 문서는 `total_input_tokens = cache_read_input_tokens + cache_creation_input_tokens + input_tokens`로 정의합니다: <https://platform.claude.com/docs/en/build-with-claude/prompt-caching> | unit/mock 커버. 이 PR에서는 Anthropic live smoke를 하지 않음 |
| Gemini / Vertex AI | 공식 필드는 `UsageMetadata.cachedContentTokenCount`. 런타임은 LiteLLM이 노출하는 snake_case / normalized 필드(예: `cached_content_token_count`, `cache_read_input_tokens` 또는 `prompt_tokens_details.cached_tokens`)를 소비 | Gemini `UsageMetadata` 공식 필드는 <https://ai.google.dev/api/generate-content#UsageMetadata> 참고. 이 저장소는 native camelCase runtime fallback을 추가하지 않으며, 런타임 경계는 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`을 기준으로 함 | unit/mock 커버. 이 PR에서는 Gemini / Vertex live smoke를 하지 않음 |
| DeepSeek | `prompt_cache_hit_tokens` / `prompt_cache_miss_tokens` | DeepSeek Chat Completion 문서에 따르면 `prompt_tokens = prompt_cache_hit_tokens + prompt_cache_miss_tokens`입니다: <https://api-docs.deepseek.com/api/create-chat-completion> | unit/mock 커버. 이 PR에서는 마스킹된 DeepSeek smoke를 한 번만 수행했으며 전체 응답은 저장하지 않음 |
| GLM / OpenAI-compatible / StepFun 등 호환 플랫폼 | 모델링된 token/cache count allowlist 중 통합 필드로 매핑 가능한 값 | 공식 안정 cache telemetry contract를 선언하지 않음. 현재 LiteLLM / OpenAI-compatible shape에서 best-effort normalization을 한다는 의미일 뿐이며, 모델링되지 않은 metadata는 영속화하지 않음 | unit/fixture/mock 커버. 이 PR에서는 이 provider들의 live smoke를 하지 않음 |
| LiteLLM public response shape | `usage` / `usage_metadata` | 현재 의존성 범위 `litellm>=1.80.10,!=1.82.7,!=1.82.8,<1.99.0`의 response / `Usage` object shape에 따라 소비. LiteLLM 2.x 호환을 약속하지 않음 | Analyzer / Agent / usage tests 커버 |
| LiteLLM private fallback | `_hidden_params["usage"]` | private/internal best-effort fallback이며 LiteLLM의 안정적인 공개 계약이 아님. public usage가 zero-only/no-signal인 좁은 상황에서만 streaming usage를 보완하며 provider 요청 파라미터를 바꾸지 않음 | unit/mock 커버. 없을 때는 telemetry 완전성에만 영향을 주며 모델 요청 실패를 의미하지 않음 |

```env
LLM_USAGE_HMAC_SECRET=
LLM_USAGE_HMAC_KEY_VERSION=local-v1
```

- `LLM_USAGE_HMAC_SECRET`을 비워 두면 시스템이 데이터 디렉터리에 `.llm_usage_hmac_secret`을 생성하며, 단일 배포의 로컬 비교에 적합합니다.
- 배포 간에 HMAC를 비교해야 할 때만 같은 고엔트로피 무작위 키를 명시적으로 설정하세요. `openssl rand -hex 32`로 생성하는 것을 권장합니다.
- `.llm_usage_hmac_secret`은 로컬 secret artifact이며, `.gitignore`에서 파일명 기준으로 무시됩니다.
- 키를 교체할 때는 `LLM_USAGE_HMAC_KEY_VERSION`도 함께 업데이트하여, 서로 다른 키로 생성된 HMAC가 잘못 비교되지 않도록 하세요.
- 로그인 session secret을 재사용하지 말고, 실제 키를 버전 관리에 커밋하거나 issue, 로그, 스크린샷에 노출하지 마세요.

### Provider prompt cache 설정(P1 / P1.5)

Prompt cache 설정은 이 프로젝트가 cache usage / diagnostics를 기록할지, 그리고 주 분석 경로가 검증된 provider-specific hint를 능동적으로 보낼지만 제어합니다. OpenAI, Gemini, DeepSeek 등 provider의 implicit / provider-managed cache는 제어하지 않습니다.

```env
LLM_PROMPT_CACHE_TELEMETRY_ENABLED=true
LLM_PROMPT_CACHE_HINTS_ENABLED=false
LLM_PROMPT_CACHE_DIAGNOSTICS_LEVEL=off
```

- `LLM_PROMPT_CACHE_TELEMETRY_ENABLED=false`이면 provider raw usage JSON, normalized cache fields 및 cache decision diagnostics를 영속화하지 않습니다. 기본 token usage 기록은 호환성을 유지합니다.
- `LLM_PROMPT_CACHE_HINTS_ENABLED=true`는 주 분석 / analyzer LiteLLM 경로가 registry에서 검증되었거나 smoke-tested된 provider / route에 `prompt_cache_key`, `cache_control`, `user_id` 등의 hint를 보내는 것만 허용합니다. 종목 문답 Agent 경로는 현재 capability / usage diagnostics만 기록하며, provider-specific hints를 능동적으로 보내지 않습니다. 알 수 없는 OpenAI-compatible gateway는 기본적으로 telemetry only입니다.
- `LLM_PROMPT_CACHE_DIAGNOSTICS_LEVEL=basic`은 debug 로그와 테스트에서 관찰 가능한 객체에만 provider, api surface, verification status, hint applied / disabled reason 등 민감하지 않은 열거값을 제공합니다. `debug`는 같은 범위에서 HMAC-derived route/cache diagnostics와 matched caps id를 추가로 제공하지만, raw prompt, request body, message content, 종목/사용자 원문, webhook 또는 API key는 여전히 금지됩니다. 이 진단은 공개 Usage API나 일반 설정 페이지 출력이 아닙니다.
- Provider Cache Capability Registry는 `src/llm/provider_cache.py`에 있는 code-level 수동 기능 표입니다. 항목에는 `doc_sources`, `last_verified_at`, `verification_status`가 있으며, provider를 추가하거나 LiteLLM을 업그레이드한 후에는 항목과 테스트를 함께 업데이트해야 합니다.
- Prompt cache key, route key 및 DeepSeek session isolation은 `LLM_USAGE_HMAC_SECRET` / `.llm_usage_hmac_secret`을 재사용해 domain-separated HMAC를 수행하며, prompt-cache 전용 secret을 추가하지 않습니다.

### Legacy message stability audit(P0.5a)

P0.5a는 일반 개별 종목 분석 경로에서 legacy `[system, user]` message에 내부 안정성 감사 필드를 추가하며, 계속 로컬 `llm_usage`에 기록합니다. 위의 message HMAC를 재사용하며, prompt 내용, message 순서, provider 요청 파라미터, cache hint, 모델 출력, fallback 순서를 수정하지 않고 공개 Usage API나 Web 페이지도 확장하지 않습니다.

새 필드는 메인테이너 진단용입니다:

- `language`, `market_group`, `analysis_mode`, `legacy_prompt_mode`, `provider`, `transport`, `message_count`는 이번 일반 개별 종목 분석 호출의 저민감도 라우팅 컨텍스트를 설명합니다.
- `skill_config_hmac`은 파싱된 skill prompt 조각, 기본 skill 전략 및 legacy prompt 모드를 바탕으로 생성한 HMAC-SHA256으로, system message가 skill configuration에 따라 바뀌는지 판단하는 데 사용됩니다. skill 원문은 저장하지 않습니다.
- `known_dynamic_marker_positions`는 JSON string이며 `marker_name`, `message_role`, `char_offset`만 기록합니다. 종목 코드, 종목명, 날짜, 뉴스 본문, 시세 값, headers, response text 또는 prompt 조각은 저장하지 않습니다.
- `estimated_total_prompt_tokens`, `approx_common_prefix_chars`, `approx_common_prefix_tokens`는 프로젝트 내부의 안정적인 canonical render를 기준으로 추정합니다. message 순서대로 `role + "\n" + content`를 이어 붙이고 고정 구분자로 연결합니다. 이 기준이 provider의 실제 wire bytes와 같다고 주장하지 않습니다.
- `char_offset`은 해당 message `content` 안에서 marker의 위치입니다. `approx_common_prefix_chars`는 canonical render 시작점부터 첫 번째 알려진 동적 marker 직전까지의 문자 수입니다. marker가 없으면 common-prefix 필드는 `NULL`입니다.
- token 추정은 `ceil(chars / 3)`을 사용하며 diagnostics 용도로만 쓰입니다. provider usage를 대체하지 않으며 cache threshold 판정에도 참여하지 않습니다. 중국어 상황에서는 낮게 추정될 수 있습니다.

P0.5a는 PromptBlock IR, `block_id`, `stability_class`, `static_prefix_hash` 또는 `dynamic_context_hash`를 도입하지 않습니다. Agent, research 및 market review 경로는 아직 이 감사에 연결되지 않았습니다.

---

## 방식 3: YAML 고급 설정(숙련자 사용자 정의용)

**목표:** 학습 난이도는 상관없고, 최고 수준의 제어권을 원하며, 네이티브 규칙으로 엔터프라이즈급 고가용성을 구현하고 싶습니다!

이 계층은 내부 LiteLLM 라우팅 기능에 직접 매핑되며, 높은 동시성, 자동 재시도, RPM/TPM 기준 로드 밸런싱 등을 지원합니다.

### 로컬 실행 / Docker 배포 모드 설정 설명

1. `.env`에는 다음과 같이 가리키는 선언 한 줄만 남깁니다:
   ```env
   LITELLM_CONFIG=./litellm_config.yaml
   ```
2. 프로젝트 루트 디렉터리에 `litellm_config.yaml`을 만듭니다(포함된 `docs/examples/litellm_config.example.yaml`을 참고할 수 있습니다).

예시 `litellm_config.yaml`:
```yaml
model_list:
  - model_name: my-smart-model
    litellm_params:
      model: deepseek/deepseek-flash
      api_base: https://api.deepseek.com
      api_key: "os.environ/MY_CUSTOM_SECRET_KEY"  # 환경 변수에서 Key를 읽어 유출을 방지

  # Ollama 로컬 모델(api_key 불필요)
  - model_name: ollama/qwen3:8b
    litellm_params:
      model: ollama/qwen3:8b
      api_base: http://localhost:11434
```

### GitHub Actions 설정 설명

1. `Settings` → `Secrets and variables` → `Actions`. 민감하지 않은 설정(예: 모델명, 스위치, Base URL)은 `Secret` 또는 `Variables`에 둘 수 있습니다. `*_API_KEY` / `*_API_KEYS` 및 `LLM_<NAME>_API_KEY` / `LLM_<NAME>_API_KEYS` 같은 키 필드는 모두 `Secret` 탭의 `New repository secret`에 두세요

2. 아래 표에 따라 설정합니다. 필수 설정을 모두 올바르게 설정해야 YAML 고급 설정 모드가 적용됩니다. YAML 설정 파일 작성법은 포함된 `docs/examples/litellm_config.example.yaml`을 참고할 수 있습니다

| Secret 이름 | 설명 | 필수 |
|------------|------|:----:|
| `LITELLM_CONFIG` | 고급 모델 라우팅 설정 파일 경로. 보통 `./litellm_config.yaml`로 설정 | 필수 |
| `LITELLM_MODEL` | 기본 주 모델 이름 또는 라우팅 별칭 | 필수 |
| `LITELLM_CONFIG_YAML` | YAML 설정 파일 내용을 저장. 저장소에 실제 파일을 커밋하지 않아도 됨 | 선택 |
| `LITELLM_API_KEY` | API Key 저장용으로, 설정 파일에서 참조 가능(환경 변수 참조 방식). GitHub Actions는 가져올 환경 변수를 반드시 지정해야 하므로, 로컬 실행 모드처럼 환경 변수 이름을 자유롭게 지을 수 없음 | 선택, 반드시 repository secret에 설정 |
| `ANTHROPIC_API_KEY` | API Key가 여러 개 필요하면 이 변수 이름도 사용할 수 있음 | 선택, 반드시 repository secret에 설정 |
| `OPENAI_API_KEY` | 위와 같이 API Key 저장에 사용할 수 있음 | 선택, 반드시 repository secret에 설정 |

채널 모드는 YAML 파일을 업로드할 필요가 없습니다. 저장소에 포함된 `00-daily-analysis.yml`은 다음과 같은 자주 쓰는 필드를 명시적으로 전달합니다:

- 런타임 선택: `GENERATION_BACKEND`, `GENERATION_FALLBACK_BACKEND`, `GENERATION_BACKEND_TIMEOUT_SECONDS`, `GENERATION_BACKEND_MAX_OUTPUT_BYTES`, `GENERATION_BACKEND_MAX_CONCURRENCY`, `LOCAL_CLI_BACKEND_MAX_CONCURRENCY`, `AGENT_GENERATION_BACKEND`, `LLM_CHANNELS`, `LITELLM_MODEL`, `LITELLM_FALLBACK_MODELS`, `AGENT_LITELLM_MODEL`, `VISION_MODEL`, `VISION_PROVIDER_PRIORITY`, `LLM_TEMPERATURE`, `LLM_USAGE_HMAC_SECRET`, `LLM_USAGE_HMAC_KEY_VERSION`, `LLM_PROMPT_CACHE_TELEMETRY_ENABLED`, `LLM_PROMPT_CACHE_HINTS_ENABLED`, `LLM_PROMPT_CACHE_DIAGNOSTICS_LEVEL`
- 다중 Key: `GEMINI_API_KEYS`, `ANTHROPIC_API_KEYS`, `OPENAI_API_KEYS`, `DEEPSEEK_API_KEYS`(현재 workflow는 repository secrets에서만 가져오며, 같은 이름의 Variables는 읽지 않음)
- 자주 쓰는 채널명: `modelflare`, `primary`, `secondary`, `aihubmix`, `anspire`, `deepseek`, `dashscope`, `zhipu`, `moonshot`, `minimax`, `volcengine`, `siliconflow`, `openrouter`, `requesty`, `gemini`, `anthropic`, `openai`, `ollama`, `hermes`

예를 들어 GitHub Actions에서 `LLM_CHANNELS=primary,deepseek`를 설정하면 `LLM_PRIMARY_*` / `LLM_DEEPSEEK_*`도 함께 설정해야 합니다. 이 중 `LLM_<NAME>_API_KEY` / `LLM_<NAME>_API_KEYS`도 현재 repository secrets에서만 가져옵니다. 이 값들을 Variables에 두면 런타임에 적용되지 않습니다. 사용자 정의 채널명(예: `my_proxy`)을 사용하는 경우 GitHub Actions에서는 workflow `env:`에 해당하는 `LLM_MY_PROXY_*` 매핑도 명시적으로 추가해야 합니다. 로컬 `.env`와 Docker는 이 제한을 받지 않습니다.


> **3단계 설정 상호 배타 원칙**: YAML의 우선순위가 가장 높습니다! YAML을 설정하기만 하면 **채널 모드**와 **초보자 초간단 모드**는 모두 무시됩니다. 시스템 우선순위는 `YAML 설정 > 채널 모드 > 초간단 단일 모델`입니다.

---

## 확장 기능: 이미지 인식 모델 (Vision) 설정

시스템의 일부 특정 기능(예: 증권 앱 스크린샷을 업로드해 AI가 스크린샷 속 종목 코드를 추출하고 관심 종목 풀에 넣는 기능)은 반드시 "비전 능력"을 갖춘 모델이 필요합니다. `.env`에서 이미지를 이해하는 모델을 별도로 지정해야 합니다.

```env
# 이미지 인식 전용 모델명을 지정
VISION_MODEL=openai/gpt-6.1-sol
# 해당 제공자의 API KEY도 잊지 말고 입력하세요. OpenAI 호환 채널이라면 OPENAI_API_KEY를 제공:
# OPENAI_API_KEY=xxx
```

**백업 이미지 인식 메커니즘:** 가끔 작동하지 않는 경우를 대비해 시스템에 전환 전략이 내장되어 있습니다. 주 비전 모델 호출이 실패하면 아래 순서에 따라 다른 이미지 인식 모델의 Key가 있는지 찾아 시도합니다:
```env
# 기본 백업 순서:
VISION_PROVIDER_PRIORITY=gemini,anthropic,openai
```

---

## 점검과 문제 해결(Troubleshooting)

설정을 마쳤는데 맞는지 불안하신가요? 명령줄(Terminal)에 아래 명령을 입력해 진단해 보세요:

- `python scripts/check_env.py --config`: `.env` 설정 파일의 로직이 올바르게 작성되었는지, 빠진 것이 없는지만 검사합니다. (결과가 즉시 나오며, 네트워크를 호출하지 않고 로컬 텍스트 철자만 검사)
- `python scripts/check_env.py --llm`: 시스템이 실제로 대형 모델에 인사말을 한 번 보내, 그 응답을 직접 확인할 수 있게 합니다. 이를 통해 **네트워크가 연결되는지, 계정 잔액이 부족하지 않은지**를 확실히 테스트할 수 있습니다.

### 자주 겪는 문제 Q&A

| 어떤 이상한 오류가 났나요? | 주범은 무엇일까요? | 어떻게 해결하나요? |
|----------------------|----------------------|------------------|
| **화면에 주 모델이 설정되지 않았다고 표시됨** | 시스템이 어느 업체의 어떤 모델을 쓰려는지 모름 | `.env`에 명확하게 한 줄 작성: `LITELLM_MODEL=provider/모델명`. 예: `openai/gpt-6.1-sol` |
| **여러 업체의 Key를 썼는데 왜 하나만 적용되나요? 수정해도 소용이 없어요** | **초간단 모드**와 **채널 모드**를 섞어서 작성했습니다! | 한 가지 방식만 끝까지 쓰세요. 단순하게 쓰려면 `LLM_CHANNELS`로 시작하는 항목을 지우고, 풍부한 백업 전환을 원하면 모두 `LLM_CHANNELS` 체계로 옮기세요. |
| **오류 코드 400 또는 401 또는 Invalid API Key** | API Key를 잘못 입력했거나, 일부만 복사했거나, 계정 충전이 반영되지 않았거나, 모델명을 잘못 입력함(매우 흔함). | 1. 복사한 Key 앞뒤에 공백이 잘못 들어가지 않았는지 확인하세요.<br> 2. Base URL 끝에 `/v1`이 빠지지 않았는지 확인하세요.<br> 3. 모델명에 `openai/` 같은 접두사가 빠지지 않았는지 확인하세요! |
| **Kimi K2.6에서 `invalid temperature` 오류(`1.0` 또는 `0.6`만 허용한다고 표시될 수 있음)** | 이 모델은 thinking / non-thinking 모드에 따라 서로 다른 고정 temperature를 요구하는데, 이전 설정이나 호출 진입점이 여전히 `0.7`을 보내고 있을 수 있음. | 업그레이드 후 시스템은 `kimi-k2.6`의 기본 / thinking 요청에 자동으로 `temperature=1.0`을 사용합니다. LiteLLM YAML 라우팅에서 thinking을 명시적으로 끄면 자동으로 `0.6`을 사용합니다. 모델명은 `openai/kimi-k2.6`으로 쓰고 Moonshot / 통합 플랫폼의 OpenAI 호환 Base URL 및 API Key와 함께 사용할 것을 권장합니다. Kimi가 아닌 fallback은 계속 사용자가 설정한 `LLM_TEMPERATURE`를 사용합니다. |
| **GPT-5 / GPT-6 / o 시리즈에서 `temperature` 미지원 또는 기본값만 허용 오류** | 이런 모델은 서버 기본 샘플링 파라미터만 받지만, 이전 호출 진입점이 `0.7`을 명시적으로 보냄. | 업그레이드 후 요청 계층이 `temperature`를 생략해 서버가 기본값을 사용하도록 합니다. `.env` / Web 설정의 `LLM_TEMPERATURE`는 다시 쓰이지 않으며, 일반 모델로 다시 전환하면 원래 값으로 계속 전송됩니다. |
| **계속 로딩만 되다가 결국 Timeout / ConnectionRefused 등 오류** | 1. 중국 본토에서 해외 원본 서비스(Google, OpenAI 등)를 프록시 없이 사용해 차단됨.<br>2. 구매한 클라우드 서버가 아예 해외로 나갈 수 없음. | **중국 내 공식 서비스**(예: DeepSeek, Alibaba) 또는 각종 **OpenAI 호환 통합 중계 인터페이스** 사용을 적극 권장합니다. 중계 서비스가 네트워크 문제를 대신 해결해 주기 때문입니다. |
| **Ollama에서 404, `Could not get model info` 또는 `api/generate/api/show` 오류** | `OPENAI_BASE_URL`로 Ollama를 잘못 설정해 시스템이 URL을 잘못 조합함 | `OLLAMA_API_BASE=http://localhost:11434` 또는 채널 모드(`LLM_CHANNELS=ollama` + `LLM_OLLAMA_BASE_URL`)로 바꾸세요 |

*숙련자를 위한 조언: **Agent(심층 사고 웹 검색 종목 문답) 모드**를 켰다면, 경험상 `deepseek-v4-pro`처럼 논리 추론 능력이 더 강한 대형 모델을 선택할 것을 권장합니다. 비용을 아끼려고 소형 모델로 Agent를 돌리면 논리 능력이 따라가지 못할 가능성이 커서, 기대에 못 미칠 뿐 아니라 쓸데없는 빈 흐름만 잔뜩 돌게 됩니다.*
