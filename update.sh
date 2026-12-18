#!/usr/bin/env bash

set -u

usage() {
  printf '사용법: bash update.sh [--upstream]\n'
}

upstream=0
if [ "$#" -eq 1 ] && [ "$1" = '--upstream' ]; then
  upstream=1
elif [ "$#" -ne 0 ]; then
  usage >&2
  exit 1
fi

fail() {
  printf '오류: %s\n' "$1" >&2
  if [ -n "${repo_dir:-}" ]; then
    printf '현재 저장소 상태:\n' >&2
    git -C "$repo_dir" status --short --branch --ignore-submodules=none >&2 || :
    git -C "$repo_dir" submodule status --recursive >&2 || :
  fi
  printf '복구 방법: %s\n' "$2" >&2
  exit 1
}

command -v git >/dev/null 2>&1 || fail 'Git을 찾을 수 없습니다.' 'Git을 설치한 후 다시 실행하세요.'
repo_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P) || fail '스크립트 위치를 확인할 수 없습니다.' '스크립트 위치와 접근 권한을 확인하세요.'
submodule_path=external/Should_Developers_wrtie_well
submodule_dir=$repo_dir/$submodule_path
git -C "$repo_dir" rev-parse --show-toplevel >/dev/null 2>&1 || fail 'Git 저장소를 확인할 수 없습니다.' '저장소에서 스크립트를 실행하세요.'

status=$(git -C "$repo_dir" status --porcelain --untracked-files=all --ignore-submodules=none) || fail '로컬 변경 사항을 확인할 수 없습니다.' '저장소 상태와 접근 권한을 확인하세요.'
[ -z "$status" ] || fail '커밋되지 않은 변경 사항이 있습니다.' '상위 저장소와 Submodule의 변경 사항을 확인하고 보존한 후 다시 실행하세요.'

before_repo=$(git -C "$repo_dir" rev-parse HEAD) || fail '상위 저장소 커밋을 확인할 수 없습니다.' '저장소의 커밋 상태를 확인하세요.'
if [ -e "$submodule_dir/.git" ]; then
  before_submodule=$(git -C "$submodule_dir" rev-parse HEAD) || fail 'Submodule 커밋을 확인할 수 없습니다.' 'Submodule 상태를 확인하세요.'
else
  before_submodule='미초기화'
fi

git -C "$repo_dir" pull --ff-only || fail '상위 저장소 갱신에 실패했습니다.' '원격 연결과 브랜치의 fast-forward 가능 여부를 확인하세요. 현재 상태를 확인한 뒤 다시 실행하세요.'
git -C "$repo_dir" submodule sync --recursive || fail 'Submodule URL 동기화에 실패했습니다.' 'Submodule 설정과 접근 권한을 확인한 뒤 다시 실행하세요.'
git -C "$repo_dir" submodule update --init --recursive || fail '고정된 Submodule 갱신에 실패했습니다.' '원격 연결과 Submodule 상태를 확인한 뒤 다시 실행하세요.'

if [ "$upstream" -eq 1 ]; then
  upstream_before=$(git -C "$submodule_dir" rev-parse HEAD) || fail '갱신 전 외부 저장소 커밋을 확인할 수 없습니다.' 'Submodule 상태를 확인하세요.'
  git -C "$repo_dir" submodule update --remote -- "$submodule_path" || fail '외부 저장소 최신 버전 갱신에 실패했습니다.' '원격 연결과 추적 브랜치 설정을 확인한 뒤 현재 상태를 검토하세요.'
  upstream_after=$(git -C "$submodule_dir" rev-parse HEAD) || fail '갱신 후 외부 저장소 커밋을 확인할 수 없습니다.' 'Submodule 상태를 확인하세요.'
  printf '외부 저장소 수동 갱신: %s → %s\n' "$upstream_before" "$upstream_after"
  if [ "$upstream_before" != "$upstream_after" ]; then
    printf '변경된 Submodule 커밋을 검토하고 상위 저장소에 직접 커밋하세요.\n'
  fi
fi

bash "$repo_dir/install.sh" --verify-current-submodule || fail '필수 파일 검증 또는 Skill 설치에 실패했습니다.' '위에 출력된 누락 파일이나 설치 경로 충돌을 해결한 뒤 현재 상태를 확인하세요.'
after_repo=$(git -C "$repo_dir" rev-parse HEAD) || fail '갱신 후 상위 저장소 커밋을 확인할 수 없습니다.' '저장소 상태를 확인하세요.'
after_submodule=$(git -C "$submodule_dir" rev-parse HEAD) || fail '갱신 후 외부 저장소 커밋을 확인할 수 없습니다.' 'Submodule 상태를 확인하세요.'
printf 'ai-writing Commit: %s → %s\nSubmodule Commit: %s → %s\nSkill 설치 경로: %s/.agents/skills/ai-writing\n업데이트 및 필수 파일 검증 완료.\n' "$before_repo" "$after_repo" "$before_submodule" "$after_submodule" "$HOME"
