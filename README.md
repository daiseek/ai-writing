# ai-wrting

한국어 문서의 작성과 검수에 개인 문체를 적용하는 Codex Skill이다. 간결한 개조식과 기술 서술형을 정보 유형에 맞게 사용하며, 문서별 필수 내용과 기술적 의미를 유지한다.

구현 계획서, 구현 보고서, 시스템 아키텍처, API 명세서, README 등의 작성·수정·검수에 사용할 수 있다. 문서 유형별 목차와 검수 기준은 외부 저장소 [Should_Developers_wrtie_well](https://github.com/Insight-daiseek/Should_Developers_wrtie_well)의 템플릿과 체크리스트를 참조한다.

## 설치

Linux 또는 macOS에서 Bash와 Git이 필요하다. 저장소와 외부 저장소에 접근할 수 있어야 한다.

```bash
git clone https://github.com/daiseek/ai-wrting.git
cd ai-wrting
./install.sh
```

설치 스크립트는 상위 저장소에 기록된 커밋으로 Submodule을 초기화하고 필수 파일을 검증한다. 성공하면 `~/.agents/skills/ai-writing`에 이 저장소를 가리키는 심볼릭 링크를 만들고 설치 경로와 두 저장소의 커밋을 출력한다. 이미 같은 링크가 있으면 재사용하며, 다른 파일이나 링크가 있으면 설치를 중단한다.

링크는 원본 저장소를 참조하므로 설치 후에도 복제한 저장소를 유지해야 한다. 다른 프로젝트에서 새 Codex 세션을 열어 Skill을 사용할 수 있다.

## 사용 방법

Codex에서 Skill 이름을 명시해 요청한다.

```text
$ai-writing을 사용해서 이 프로젝트의 구현 계획서를 작성해줘.
```

`문서 작성해줘`, `기술문서 작성해줘`처럼 이름을 명시하지 않은 요청에도 Skill이 자동 선택될 수 있다. 자동 선택은 요청의 맥락에 따라 달라진다.

문서의 독자와 목적, 대상 내용, 원하는 문서 유형을 함께 전달하면 필요한 템플릿과 체크리스트를 선택하는 데 도움이 된다. 원문을 유지해야 한다면 보존 범위를 요청에 명시한다.

### im-not-ai 선택적 연계

im-not-ai의 `humanize-korean` Skill이 별도로 설치되어 있고 윤문이 허용된 경우, ai-writing으로 문서를 작성한 후 AI 어투와 번역체를 윤문할 수 있다. 윤문 후 개인 문체와 문서별 필수 내용을 다시 검수한다. Skill이 없으면 ai-writing만으로 작성과 검수를 마친다.

두 Skill은 독립적으로 설치·관리한다. 적용 조건과 충돌 처리 기준은 [im-not-ai 연계 지침](references/integration-im-not-ai.md)을 따른다.

## 업데이트

일반 업데이트는 저장소에서 다음 명령으로 실행한다.

```bash
./update.sh
```

상위 저장소를 fast-forward로 갱신하고 그 저장소에 기록된 Submodule 커밋을 적용한다. 이후 필수 파일과 설치 링크를 확인한다. 상위 저장소 또는 Submodule에 커밋되지 않은 변경 사항이 있으면 갱신을 중단하므로, `git status`로 내용을 확인하고 보존한 뒤 다시 실행한다.

외부 저장소의 최신 추적 브랜치를 명시적으로 가져오려면 다음 명령을 사용한다.

```bash
./update.sh --upstream
```

일반 업데이트 후 외부 저장소를 갱신하고 변경 전·후 커밋을 출력한다. 변경된 Submodule 참조는 검토 후 상위 저장소에 직접 커밋해야 한다. 커밋 전에 `./install.sh`를 다시 실행하면 상위 저장소에 기록된 기존 커밋이 적용될 수 있다. 자동 커밋과 자동 업데이트는 수행하지 않는다.

## 문제 해결

- **설치 경로 충돌** — `~/.agents/skills/ai-writing`의 기존 대상과 내용을 확인한 뒤 직접 정리하고 설치를 다시 실행한다. 스크립트는 기존 대상을 덮어쓰지 않는다.
- **커밋되지 않은 변경 사항** — `git status`와 Submodule 상태를 확인하고 필요한 변경 사항을 보존한다. 작업 트리가 정리된 후 업데이트를 다시 실행한다.
- **Submodule 또는 필수 파일 오류** — 출력된 누락 경로와 Git 접근 권한, 네트워크 상태를 확인한다. 복제한 저장소에서 `./install.sh`를 다시 실행해 고정 커밋의 Submodule을 초기화하고 필수 파일을 검증할 수 있다.
- **부분 갱신 실패** — 스크립트가 출력한 상위 저장소와 Submodule 상태를 확인한다. 원인을 해결한 후 현재 변경 사항을 검토하고 다시 실행한다.

## 참조 문서

- [SKILL.md](SKILL.md) — Skill 적용 조건과 작업 절차.
- [문서 유형별 참조 규칙](references/document-selection.md) — 외부 템플릿과 체크리스트 선택 방법.
- [문체 규칙](references/style-guide.md)과 [최종 검수 체크리스트](references/review-checklist.md).
- [문체 예시](examples/preferred.md)와 [수정 전·후 예시](examples/before-after.md).

## 테스트와 CI

로컬 테스트에는 Python 3, PyYAML, Git, Bash와 ShellCheck가 필요하다. 먼저 Submodule을 초기화한다.

```bash
git submodule update --init --recursive
python3 -m pip install 'PyYAML>=6,<7'
bash -n install.sh update.sh
shellcheck install.sh update.sh
python3 -B -m unittest discover -s tests -v
```

테스트는 임시 Git 저장소와 별도 HOME을 사용하며 종료 시 정리한다. 실제 설치 경로와 외부 원격 저장소를 변경하지 않는다. 외부 저장소의 Submodule이 초기화되어 있고 상위 저장소에 기록된 커밋과 일치해야 구조 검증이 통과한다.

GitHub Actions는 Push, Pull Request 및 수동 실행 시 Ubuntu와 macOS에서 같은 셸 검사와 Python 테스트를 실행한다. 재귀적 Submodule 체크아웃에는 외부 저장소에 대한 읽기 권한이 필요하다.

## 라이선스

[Apache License 2.0](LICENSE)
