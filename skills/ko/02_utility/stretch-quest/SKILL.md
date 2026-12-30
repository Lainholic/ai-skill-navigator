---
name: stretch-quest
description: 화면에 떠 있는 미니 스트레칭 휴식 타이머와 코믹북 스타일 체크리스트 알림창(한국어·영어·일본어)을 시작·상태 확인·종료·설정하는 스킬입니다. 단독 도구 Lainholic/stretch-quest(Python 3.10+, PySide6)와 연결해 사용합니다. 사용자가 휴식 타이머 실행, 스트레칭 휴식, 언어·간격 변경, 타이머 상태 확인을 요청할 때 사용합니다.
---

# stretch-quest (플로팅 스트레칭 휴식 타이머)

[**Lainholic/stretch-quest**](https://github.com/Lainholic/stretch-quest) 데스크톱 앱을 AI 에이전트 워크플로에 연결하는 경량 스킬입니다. 장시간 코딩 중 계속 앉아 있지 않도록 항상 위에 떠 있는 카운트다운 위젯을 띄우고, 기본 45분마다 목 풀기·만세 기지개·물 마시기 3가지 체크리스트 알림창을 보여줍니다.

## 연결 저장소
- **공식 저장소**: https://github.com/Lainholic/stretch-quest
- **실행 환경**: Python 3.10 이상 + 전체 `PySide6`(QtWebEngine 포함, `PySide6-Essentials`만으로는 부족).
- **필수 조건**: 데스크톱 화면 세션. 화면이 없는 서버, CI, SSH 세션에서는 실행되지 않습니다.

## 실행 절차

아래 명령의 `<도구폴더>`는 사용자가 저장소를 클론한 폴더입니다.

### 1단계: 설치 및 환경 점검
```bash
git clone https://github.com/Lainholic/stretch-quest.git
pip install -r <도구폴더>/requirements.txt
python <도구폴더>/app/main.py --self-check
```
- `--self-check`가 실패하면 오류 내용을 그대로 보고하고 멈춥니다. 다른 GUI 패키지를 임의로 설치하지 않습니다.

### 2단계: 타이머 시작 (에이전트는 분리 실행 모드 사용)
```bash
python <도구폴더>/app/main.py --detach
python <도구폴더>/app/main.py --detach --interval 45 --lang ko   # lang: auto | ko | en | ja
```
- `--detach`로 실행해야 GUI 프로세스 때문에 에이전트 세션이 멈추지 않습니다.
- 명령줄의 `--interval`, `--lang`은 해당 실행에 적용됩니다.

### 3단계: 상태 확인·종료·미리보기
```bash
python <도구폴더>/app/main.py --status     # JSON 출력, 꺼져 있으면 {"running": false}
python <도구폴더>/app/main.py --stop
python <도구폴더>/app/main.py --demo-lock  # 스트레칭 체크 알림창 즉시 미리보기
```
- 두 번째 실행 전, 그리고 "타이머가 실행 중"이라고 보고하기 전에 반드시 `--status`로 확인합니다.

### 4단계: 결과 보고
- 추측한 상태가 아니라 `--status`의 실제 JSON 결과를 보고합니다.
- 설정과 통계(오늘 휴식 횟수, 연속 달성일)는 로컬 `~/.stretch_quest/config.json`에만 저장됩니다.
- Windows에서는 `scripts/run.bat`을 실행하면 콘솔 창 없이 바로 뜹니다.

## 한계
- 알림창은 체크리스트형 안내이며 웹캠을 쓰지 않고, 사용자가 실제로 스트레칭했는지 확인하지 않습니다.
- 5분 이상 미입력 시 자동 일시정지는 Windows `GetLastInputInfo` API를 사용하므로 Windows 전용입니다.
- 사용자는 `5분만 미루기`, `그냥 닫기`, `ESC`로 언제든 닫을 수 있습니다. 강제 잠금 화면이라고 안내하지 않습니다.
