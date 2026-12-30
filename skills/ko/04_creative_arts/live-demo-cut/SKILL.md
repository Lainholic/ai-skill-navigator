---
name: live-demo-cut
description: 실제로 실행 중인 웹앱을 Playwright로 녹화하고, 필요하면 탭 자체 오디오까지 캡처한 뒤, 내레이션(Gemini TTS, OpenAI 호환 TTS 서버, 직접 준비한 음성 파일)을 붙여 FFmpeg로 합성하며 바뀐 장면만 다시 렌더링하는 제품 데모 영상 제작 스킬입니다. 단독 도구 Lainholic/live-demo-cut(Node.js 20+, TypeScript)과 연결해 사용합니다. 사용자가 YAML 시나리오 기반으로 웹앱 시연 영상, 제품 데모, 내레이션 화면 녹화를 원할 때 사용합니다.
---

# live-demo-cut (시나리오 기반 웹앱 데모 영상 제작)

[**Lainholic/live-demo-cut**](https://github.com/Lainholic/live-demo-cut)을 연결하는 스킬입니다. 에이전트가 `demo.yaml` 시나리오를 작성하면 도구가 Chromium에서 실제 앱을 조작해 장면별로 녹화하고, 내레이션과 자막을 붙이며, 장면 단위 캐시로 수정한 장면만 다시 렌더링합니다.

## 연결 저장소
- **공식 저장소**: https://github.com/Lainholic/live-demo-cut (MIT)
- **사전 준비**: Node.js 20 이상, `PATH`에 등록된 FFmpeg·FFprobe(`tab-audio` 자동 더킹에는 `libx264` 포함 7.0 이상 권장, 저장소에 포함되지 않음), Playwright Chromium.

## 실행 절차

### 1단계: 설치
```bash
git clone https://github.com/Lainholic/live-demo-cut.git
cd live-demo-cut
npm install
npx playwright install chromium
cp .env.example .env    # tts.provider가 "gemini"일 때만 GEMINI_API_KEY 필요
```
- API 키는 사용자가 `.env`에 직접 입력하도록 안내합니다. 채팅으로 키를 받거나 출력하지 않습니다.
- 녹화 대상 웹앱이 이미 실행 중인지 확인합니다(예: `http://127.0.0.1:4173`). 이 도구는 실행 중인 앱을 녹화할 뿐 앱을 띄우지 않습니다.

### 2단계: 시나리오 작성
```bash
npx tsx src/cli.ts init demo.yaml
```
주요 필드(zod 스키마로 검증하며, 잘못된 파일은 녹화 전에 실패합니다):
- `name`, `scenes[].id`: 영문·숫자·`-`·`_`만 허용. 장면 id는 중복될 수 없고 예약어(`con`, `nul`, `__proto__` 등)를 쓸 수 없습니다.
- `baseUrl`, `audioMode`(기본 `silent`, 또는 `tab-audio`), `viewport`, `cursorHighlight`.
- `tts.provider`: `gemini`(기본), `openai-compat`(`tts.baseUrl`의 `POST /v1/audio/speech` 서버), `file`(장면별 `audioFile`, API 비용 0원).
- `pronunciations`: TTS 전에 내레이션에 적용할 발음 치환표(예: `PDF: 피디에프`).
- 액션 종류: `goto`, `click`, `fill`, `hover`, `scroll`, `wait`, `assertVisible`.

클릭 대상마다 앞에 `assertVisible`을 넣어 두면, 화면이 깨졌을 때 잘못된 테이크를 녹화하지 않고 바로 실패합니다.

### 3단계: 렌더링
```bash
npx tsx src/cli.ts run demo.yaml --out .demo-output
npx tsx src/cli.ts run demo.yaml --out .demo-output --scene intro          # 특정 장면만 강제 재녹화 (여러 번 지정 가능)
npx tsx src/cli.ts run demo.yaml --out .demo-output --audio-mode silent    # audioMode 덮어쓰기
```
- `tts.provider: gemini`에서는 내레이션이 바뀔 때마다 유료 TTS 호출이 발생합니다. 첫 유료 실행 전에 사용자에게 알립니다.

### 4단계: 검토
```bash
npx tsx src/cli.ts review demo.yaml --out .demo-output --port 4310
```
로컬 검토 화면에서 테이크 비교, 장면 클립 미리보기, MP4·SRT·마크다운 대본 다운로드, 단일 장면 재녹화를 할 수 있습니다.

### 5단계: 결과 보고
새로 렌더링한 장면과 캐시를 재사용한 장면, 사용한 TTS 제공자, 출력 경로, 그리고 완성 영상을 직접 확인했는지 아니면 명령 종료 코드만 확인했는지를 구분해 보고합니다.

## 한계
- 사용자가 소유했거나 시연 권한이 있는 앱만 녹화합니다. 실제 고객 데이터나 비밀값이 보이는 화면은 녹화하지 않습니다.
- `tab-audio`는 대상 탭의 소리만 캡처하며 OS 알림음은 들어가지 않습니다. 내레이션 더킹은 FFmpeg `sidechaincompress`를 씁니다.
- 상업용 영상에 서드파티 로컬 TTS 모델을 쓸 때는 모델 가중치 라이선스(Apache-2.0·OpenRAIL-M인지 CC-BY-NC인지)를 확인합니다.
- 도구의 기본 Gemini TTS 모델은 `gemini-2.5-flash-preview-tts`입니다. 프리뷰 모델은 바뀔 수 있으니 실사용 전에 현재 모델명을 확인합니다.
