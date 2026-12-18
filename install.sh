#!/usr/bin/env bash

set -u

initialize_submodule=1
if [ "${1:-}" = '--verify-current-submodule' ] && [ "$#" -eq 1 ]; then
  initialize_submodule=0
elif [ "$#" -ne 0 ]; then
  printf '사용법: bash install.sh\n' >&2
  exit 1
fi

fail() {
  printf '오류: %s\n' "$1" >&2
  printf '해결 방법: %s\n' "$2" >&2
  exit 1
}

command -v git >/dev/null 2>&1 || fail 'Git을 찾을 수 없습니다.' 'Git을 설치한 후 다시 실행하세요.'
script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P) || fail '스크립트 디렉터리를 확인할 수 없습니다.' '스크립트 위치와 접근 권한을 확인하세요.'
repo_dir=$script_dir
submodule_dir=$repo_dir/external/Should_Developers_wrtie_well
[ -n "${HOME:-}" ] || fail 'HOME 환경 변수가 설정되지 않았습니다.' 'HOME을 설정한 후 다시 실행하세요.'
install_dir=$HOME/.agents/skills/ai-writing

git -C "$repo_dir" rev-parse --show-toplevel >/dev/null 2>&1 || fail 'Git 저장소를 확인할 수 없습니다.' '저장소를 복제한 후 install.sh를 실행하세요.'

if [ -L "$install_dir" ]; then
  link_dir=$(CDPATH='' cd -- "$install_dir" 2>/dev/null && pwd -P) || link_dir=
  [ "$link_dir" = "$repo_dir" ] || fail "설치 경로가 다른 대상을 가리킵니다: $install_dir" '기존 대상을 확인하고 직접 정리한 후 다시 실행하세요.'
elif [ -e "$install_dir" ]; then
  fail "설치 경로가 이미 존재합니다: $install_dir" '기존 대상을 확인하고 직접 정리한 후 다시 실행하세요.'
fi

if [ -e "$submodule_dir/.git" ]; then
  dirty=$(git -C "$submodule_dir" status --porcelain --untracked-files=all --ignore-submodules=none) || fail 'Submodule 상태를 확인할 수 없습니다.' 'Submodule의 Git 상태와 접근 권한을 확인하세요.'
  [ -z "$dirty" ] || fail "Submodule에 로컬 변경 사항이 있습니다: $submodule_dir" '변경 사항을 보존하거나 정리한 후 다시 실행하세요.'
fi

if [ "$initialize_submodule" -eq 1 ]; then
  git -C "$repo_dir" submodule update --init --recursive || fail 'Submodule 초기화에 실패했습니다.' '네트워크, Git 접근 권한과 Submodule 상태를 확인한 후 다시 실행하세요.'
fi

missing=0
for path in SKILL.md references/style-guide.md references/sentence-rules.md references/structure-rules.md references/conciseness-rules.md references/document-selection.md references/review-checklist.md references/integration-im-not-ai.md examples/preferred.md examples/before-after.md examples/preference-tests.md; do
  if [ ! -f "$repo_dir/$path" ]; then
    printf '누락된 파일: %s\n' "$repo_dir/$path" >&2
    missing=1
  fi
done

# 문서 선택 규칙에 기록된 외부 파일 참조를 검증한다.
if [ -f "$repo_dir/references/document-selection.md" ]; then
  external_paths=$(tr ')' '\n' < "$repo_dir/references/document-selection.md" | sed -n 's/.*](\.\.\/external\/\(.*\)/\1/p') || fail '외부 참조 목록을 읽을 수 없습니다.' 'document-selection.md의 접근 권한을 확인하세요.'
  while IFS= read -r path; do
    [ -n "$path" ] || continue
    if [ ! -f "$repo_dir/external/$path" ]; then
      printf '누락된 파일: %s\n' "$repo_dir/external/$path" >&2
      missing=1
    fi
  done <<EOF
$external_paths
EOF
fi
[ "$missing" -eq 0 ] || fail '필수 파일 검증에 실패했습니다.' '누락된 파일을 복구하고 다시 실행하세요.'

repo_commit=$(git -C "$repo_dir" rev-parse HEAD) || fail '상위 저장소 커밋을 확인할 수 없습니다.' '저장소에 유효한 커밋이 있는지 확인하세요.'
external_commit=$(git -C "$submodule_dir" rev-parse HEAD) || fail '외부 저장소 커밋을 확인할 수 없습니다.' 'Submodule 초기화 상태를 확인하세요.'
mkdir -p "$(dirname "$install_dir")" || fail '설치 상위 디렉터리를 만들 수 없습니다.' 'HOME 경로와 쓰기 권한을 확인하세요.'
if [ ! -L "$install_dir" ]; then
  ln -s "$repo_dir" "$install_dir" || fail '심볼릭 링크 생성에 실패했습니다.' '설치 경로의 충돌과 쓰기 권한을 확인하세요.'
fi
printf '설치 경로: %s\n원본 저장소: %s\nai-writing Commit: %s\n외부 저장소 Commit: %s\nCodex CLI 호출: %s\n' "$install_dir" "$repo_dir" "$repo_commit" "$external_commit" "\$ai-writing"
