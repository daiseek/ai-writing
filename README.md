# ai-wrting
AI 문서 작성 규칙을 정의하는 스킬

## 외부 저장소 초기화

저장소를 복제한 후 고정된 Submodule 커밋을 가져온다.

```bash
git submodule update --init --recursive
```

외부 저장소는 `external/Should_Developers_wrtie_well/`에 위치한다. 참조 버전은 상위 저장소에 기록된 커밋으로 고정하며, 갱신이 필요한 경우 사용자가 수동으로 업데이트하고 변경된 커밋을 검토한다.
