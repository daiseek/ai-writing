# 파싱 요청 처리 기술 문서

개발자가 파싱 요청의 인터페이스와 접수부터 결과 저장까지의 동작을 확인하기 위한 문서다.

## 1. 분석 범위

대상: `/home/daiseek/Desktop/publicAX_projects_2025/parsing_api/pnt-ax-parsing-server`의 현재 작업 트리.

브랜치 `fix/#17`, HEAD `354f1cfc007eaac6be5e933b39fa00f4f46d244f`. API·서비스 등 미커밋 변경이 포함되어 있어 HEAD 커밋만의 동작으로 단정하지 않는다.

아래 경로는 대상 저장소 루트 기준이다. 코드 정적 분석이며 서버 실행이나 외부 서비스 연동 테스트는 수행하지 않았다.

## 2. API 요청과 응답

`POST /v1/parsing`은 `parsingTargets`의 각 `fileId`와 `callbackURL`을 받는다. 두 값은 필수 문자열이며 스키마에 URL 형식 또는 목록 크기의 전용 제약은 보이지 않는다. 응답은 전체 `code`, `internalCode`, `status`, `message`와 대상별 같은 필드 및 `fileId`를 포함하는 `results`다. 접수 응답과 비동기 callback의 최종 결과는 구분한다. 근거 `fastapi-server/app/api/v1/endpoints/parsing.py:21-79`, `fastapi-server/app/schemas/parsing.py:15-49`.

## 3. 접수와 결과 재사용

대상마다 스레드풀에서 예약을 시도하고 접수 성공 코드인 대상만 백그라운드 태스크를 등록한다. 성공 결과를 재사용하는 경우 새 파싱 대신 기존 결과의 callback 전송을 예약한다. 접수 잠금 시간 초과 시 남은 대상에 서버 불가 결과를 넣고 HTTP 503을 반환하며 이전에 접수된 태스크는 유지한다. 대기열 한도 결과가 있으면 HTTP 500이다. 근거 `fastapi-server/app/api/v1/endpoints/parsing.py:37-79`.

`fileId` 식별자 검증 후 접수 잠금 안에서 기존 파싱 상태와 예약 여부를 확인한다. 해시 기반 ID는 원본 파일 경로 및 SHA-256 일치와 검사 전후 파일 상태를 확인한다. 스냅샷이 변했거나 원본 신원이 맞지 않으면 내부 오류 결과를 반환한다. PDF의 활성 작업 한도를 검사하고 신규 run ID와 접수 시각을 만든다. 근거 `fastapi-server/app/services/parsing_job_service.py:129-208`.

기존 업로드 작업 존재와 삭제 중 여부를 검사하고 `callbackURL`, `PARSING_PENDING`, `pendingRunId`, `acceptedAt` 등을 메타데이터에 기록한다. 접수 잠금 시간 초과는 상위에 전파하고 다른 지정 예외는 내부 오류로 처리한다. 근거 `fastapi-server/app/services/parsing_job_service.py:331-373`.

완료된 기존 결과 재사용은 삭제 중이 아니고 `parsingStatus` 성공, `pipelineStatus` completed, 원본 및 결과 경로 유효, 전체 페이지가 성공하고 실패 페이지가 없는 경우에 한한다. 실패한 실행은 재사용 조건에 해당하지 않는다. 근거 `fastapi-server/app/services/parsing_job_service.py:211-245`.

## 4. 실행 흐름

### 4.1. 실행기 선택과 작업 시작

FastAPI 백그라운드 태스크가 dispatch 서비스로 전달한다. dispatch는 CPU와 OCR용 ThreadPoolExecutor를 구분한다. PDF는 OCR 실행기로, 일반 파일은 CPU 실행기로 전달한다. HWP/PPT/PPS는 CPU 전처리 후 `preparation.json`의 경로·해시·`needsOcr`을 검증해 실행기를 선택한다. 전처리 실패는 기록되고 파이프라인 단계에서 실패로 처리될 수 있다. 근거 `fastapi-server/app/services/parsing_dispatch_service.py:21-29,101-175,201-234`, `fastapi-server/app/services/pipeline_service.py:181-201`.

파이프라인은 취소 여부와 run 소유권을 확인해 실행을 claim하고 `PARSING_RUNNING` 및 `RUNNING`으로 전환한다. 입력을 준비하고 별도 worker subprocess를 실행하며 재시도와 종료 코드, 오류 및 제한 시간을 처리한다. 근거 `fastapi-server/app/services/pipeline_service.py:181-298`, `fastapi-server/app/repositories/job_repository.py:452-485`, `fastapi-server/app/services/script_runner.py:155-195,243-284`.

### 4.2. 입력 형식별 처리

Worker는 PDF, native 문서(DOCX/PPTX/HWPX), 평문, 레거시 Office와 HWP를 분류한다. 레거시 Office와 HWP는 각각 `convert_legacy_office`, `convert_hwp` 설정이 활성화된 경우 처리 대상이다. 레거시 Office는 LibreOffice로, HWP는 rhwp로 변환한 뒤 PDF 또는 native 경로로 합류한다. PDF는 페이지 렌더링 후 OCR 엔진을 호출하고, native 문서는 텍스트를 추출한다. 평문은 OCR 없이 병합 결과 경로로 복사한다. 지원 입력이 없으면 `FileNotFoundError`가 발생한다. 근거 `fastapi-server/parsing_worker/runner.py:88,176,421-510,676-689`.

### 4.3. 산출물과 상태 저장

Worker의 OCR 페이지 출력 함수는 `ocr_manifest.json`, `ocr_raw.jsonl`, `ocr_blocks.json`, `ocr_validation.jsonl`, `page_document.json`, `page_result.md`를 기록한다. 페이지 결과를 병합해 최종 Markdown을 만든다. 다른 입력 형식에도 이 OCR 파일들이 생성된다고 단정할 수 없다. 근거 `fastapi-server/parsing_worker/outputs/writer.py:11-20`, `fastapi-server/parsing_worker/outputs/merge.py:92-99`.

최종 문서별 Markdown은 작업별 출력 경로인 `PARSING_OUTPUTS_ROOT/<fileId>/results/<runId>/merged_results`에 생성된다. 근거 `fastapi-server/app/core/paths.py:4-8,198`, `fastapi-server/parsing_worker/runner.py:676-689`.

서버는 최종 Markdown artifact를 읽고 실패 페이지를 반영해 성공 또는 부분 실패 결과와 페이지 수, 최종 결과 경로를 기록한다. `parsingStatus`는 `PARSING_SUCCESS`이고 세부 pipeline 상태는 artifact 결과를 반영한다. callback 성공·실패는 별도 상태로 기록한다. 근거 `fastapi-server/app/services/pipeline_service.py:301-335,542-587`.

작업 메타데이터는 파일에서 JSON으로 읽고 원자적 JSON 쓰기로 저장한다. 모니터링 인덱스도 갱신한다. 근거 `fastapi-server/app/repositories/job_repository.py:382-425`.

## 5. 실패 처리와 확인 범위

전처리 실패, worker stage 실패·비정상 종료, 타임아웃, 병합 오류 등은 파이프라인의 실패 처리로 전달된다. 실패 상태와 callback 상태를 별도로 기록하며 오류 종류별 코드를 선택한다. 근거 `fastapi-server/app/services/pipeline_service.py:286-298,350-380,591-637`, `fastapi-server/app/services/script_runner.py:267-284`.

실행 환경·설정별 제한 수치와 실제 운영 결과, 각 입력 형식의 모든 세부 구현은 이 자료에서 확인하지 않았다. 근거 없는 원인이나 성능 수치는 추가하지 않는다.

<!-- HUMANIZE-SUMMARY -->
등급: B / 자체검증: 6/6 / 수정: 명사형 표현 1건 / 잔존 finding: 없음 / 복원·보류: 0건
<!-- /HUMANIZE-SUMMARY -->
