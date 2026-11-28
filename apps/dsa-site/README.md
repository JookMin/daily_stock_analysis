# DSA Official Website & Docs (`apps/dsa-site`)

`daily_stock_analysis`의 공식 제품 웹사이트이자 문서 센터(온라인 주소: `https://dsa.zhulinsen.tech`)로, **Astro + Starlight + Tailwind CSS v4** 기반으로 구축되었습니다. 메인 저장소의 `../../docs/`, `../../strategies/README.md`, `../../docs/architecture/api_spec.json`에서 실시간으로 컴파일·생성하며, Git에 중복 문서 사본을 보관하지 않습니다.

## 환경 요구 사항

- **Node.js**: `>= 22.23.4`(`package.json`의 `engines.node` 및 고정 버전 `astro@7.4.13`과 일치; Node `22.23.4+` 또는 `24 LTS` 사용 권장)

## 로컬 개발 및 빌드

```bash
cd apps/dsa-site
npm ci
npm run dev       # predev를 자동 실행해 문서를 준비하고 로컬 미리보기 시작 (http://localhost:4321)
npm run build     # prebuild를 자동 실행해 문서를 준비하고 완전 정적 산출물을 ./dist로 출력
npm test          # 빌드 산출물/스크립트/리디렉션 및 문서 계약 회귀 테스트 실행
```

## 디렉터리 설명

- `scripts/prepare-docs.mjs`: 순수 Node.js(추가 의존성 없음) 전처리 스크립트로, `dev` / `build` 전에 이전 생성 산출물을 비우고 메인 저장소의 최신 Markdown, 이미지 및 `docs/architecture/api_spec.json` 스냅샷을 읽습니다(필수 업스트림 입력이 하나라도 없으면 즉시 실패하고 남은 산출물을 정리함).
- `src/components/LandingPage.astro`: Obsidian Bento 스타일의 웹사이트 홈페이지(라이트/다크 테마와 중국어/영어 이중 언어 지원, Starlight와 `starlight-theme` 공유).
- `src/components/ApiExplorer.astro`: 정적 스냅샷 `docs/architecture/api_spec.json` 기반의 인터랙티브 REST 인터페이스 브라우저.
- `src/content/docs/**/*.mdx`: 직접 선별한 안내 페이지(문서 홈, 빠른 시작, 최소 환경 변수, 정적 OpenAPI 스냅샷 진입점 등).
- `astro.config.mjs`: Starlight 5대 기둥 사이드바와 이전 `dsa_page` 문서 URL 리디렉션 매핑(짧은 별칭 및 `/docs/source-*` 공개 경로 포함).
- `tests/site-contracts.test.mjs`: 전처리 잔여물 방지/누락 파일 fail-fast, 이전 경로 리디렉션 및 문서 내용 계약 테스트.

## Cloudflare Workers Builds 배포 설정

Cloudflare 콘솔에서 Worker `dsa-page`를 이 저장소에 연결하기만 하면 되며, GitHub에 별도의 동기화 워크플로를 유지할 필요가 없습니다:

- **Root directory**: 비워 둠(빌드 스크립트가 저장소 루트 디렉터리의 `docs/`와 `strategies/`에 접근할 수 있도록)
- **Build command**: `cd apps/dsa-site && npm ci && npm run build`
- **Deploy command**: `cd apps/dsa-site && npx wrangler deploy`
- **Build watch paths**(선택): `apps/dsa-site/**`, `docs/**`, `strategies/README.md`
- **Node.js version**: `22`(`>= 22.23.4` 필요)

### 롤백 및 원래 빌드 소스 복원

전환 또는 업그레이드 후 운영 사이트를 빠르게 롤백해야 하는 경우:

1. **버전 즉시 롤백**: Cloudflare Dashboard → Workers & Pages → `dsa-page` → **Deployments**로 이동하여 이전에 검증된 버전을 선택하고 **Rollback**을 클릭합니다(자세한 내용은 Cloudflare 공식 문서 [Workers Rollbacks](https://developers.cloudflare.com/workers/versions-and-deployments/rollbacks/) 참고).
2. **원래 독립 저장소 빌드 소스 복원**: 이전 `ZhuLinsen/dsa_page`로 되돌려야 하는 경우, `dsa-page` → **Settings → Build → Git Repository**에서 연결된 저장소와 빌드 명령을 `ZhuLinsen/dsa_page`로 되돌리고(`npx wrangler deploy` / static assets만 실행) 배포를 한 번 다시 트리거하면 됩니다.
