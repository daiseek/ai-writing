# 파싱 요청 처리 기술 문서

## 1. 목적과 범위

개발자와 연동 담당자가 파싱 요청의 접수, 비동기 실행, 결과 저장과 실패 처리를 확인하기 위한 문서다. 대상은 `pnt-ax-parsing-server`의 `fix/#17` 작업 트리이며 HEAD는 `354f1cfc007eaac6be5e933b39fa00f4f46d244f`다. 미커밋 변경을 포함한 정적 분석이므로 HEAD만의 동작으로 단정하지 않는다. 아래 근거 경로는 대상 저장소 루트 기준이다.

## 2. 파싱 요청 API

### 2.1. 요청

`POST /v1/parsing`은 `parsingTargets`에서 대상별 `fileId`와 `callbackURL`을 받는다. 두 값은 필수 문자열이다. 스키마에는 URL 형식이나 목록 크기의 전용 제약이 보이지 않는다. 근거: `fastapi-server/app/api/v1/endpoints/parsing.py:21-79`, `fastapi-server/app/schemas/parsing.py:15-49`.

### 2.2. 응답과 오류

응답에는 전체 `code`, `internalCode`, `status`, `message`와 대상별 동일 필드 및 `fileId`를 담은 `results`가 포함된다. 이 응답은 접수 결과이며 비동기 callback의 최종 결과와 구분한다. 접수 잠금 시간 초과 시 남은 대상에 서버 불가 결과를 넣고 HTTP 503을 반환한다. 이미 접수한 태스크는 유지한다. 대기열 한도 결과가 있으면 HTTP 500을 반환한다. 근거: `fastapi-server/app/api/v1/endpoints/parsing.py:21-79`, `fastapi-server/app/schemas/parsing.py:15-49`.

## 3. 접수와 결과 재사용

서버는 대상마다 스레드풀에서 예약을 시도하고 접수 성공 코드인 대상만 백그라운드 태스크로 등록한다. `fileId` 검증 후 접수 잠금 안에서 기존 파싱 상태와 예약 여부를 확인한다. 해시 기반 ID는 원본 경로와 SHA-256 일치 여부 및 검사 전후 파일 상태를 확인한다. 스냅샷이 바뀌거나 원본 신원이 맞지 않으면 내부 오류를 반환한다. PDF 활성 작업 한도를 검사하고 신규 run ID와 접수 시각을 만든다. 근거: `fastapi-server/app/api/v1/endpoints/parsing.py:37-79`, `fastapi-server/app/services/parsing_job_service.py:129-208`.

기존 업로드 작업의 존재와 삭제 중 여부를 검사한 뒤 `callbackURL`, `PARSING_PENDING`, `pendingRunId`, `acceptedAt` 등을 메타데이터에 기록한다. 접수 잠금 시간 초과는 상위에 전파하고 다른 지정 예외는 내부 오류로 처리한다. 근거: `fastapi-server/app/services/parsing_job_service.py:331-373`.

삭제 중이 아니고 `parsingStatus`가 성공이며 `pipelineStatus`가 completed인 작업은 원본과 결과 경로가 유효하고 모든 페이지가 성공하며 실패 페이지가 없을 때 결과를 재사용한다. 이때 새 파싱 대신 기존 결과의 callback 전송을 예약한다. 실패한 실행은 재사용하지 않는다. 근거: `fastapi-server/app/services/parsing_job_service.py:211-245`, `fastapi-server/app/api/v1/endpoints/parsing.py:37-79`.

## 4. 비동기 실행과 입력 처리

FastAPI 백그라운드 태스크는 dispatch 서비스에 작업을 전달한다. dispatch는 PDF를 OCR 실행기로, 일반 파일을 CPU 실행기로 전달한다. HWP/PPT/PPS는 CPU 전처리 후 `preparation.json`의 경로, 해시와 `needsOcr`을 검증해 실행기를 선택한다. 전처리 실패는 기록되며 파이프라인에서 실패로 처리될 수 있다. 근거: `fastapi-server/app/services/parsing_dispatch_service.py:21-29,101-175,201-234`, `fastapi-server/app/services/pipeline_service.py:181-201`.

파이프라인은 취소 여부와 run 소유권을 확인해 실행을 claim하고 `PARSING_RUNNING` 및 `RUNNING`으로 전환한다. 입력 준비 후 별도 worker subprocess를 실행하고 재시도, 종료 코드, 오류와 제한 시간을 처리한다. 근거: `fastapi-server/app/services/pipeline_service.py:181-298`, `fastapi-server/app/repositories/job_repository.py:452-485`, `fastapi-server/app/services/script_runner.py:155-195,243-284`.

Worker는 입력 형식에 따라 처리한다.

- PDF: 페이지 렌더링 후 OCR 엔진 호출.
- native 문서(DOCX/PPTX/HWPX): 텍스트 추출.
- 레거시 Office와 HWP: 각각 `convert_legacy_office`, `convert_hwp` 설정이 활성화된 경우 처리한다. 각각 LibreOffice와 rhwp로 변환 후 PDF 또는 native 경로로 합류한다.
- 평문: OCR 없이 병합 결과 경로로 복사.
- 지원 입력이 없을 때: `FileNotFoundError` 발생.

근거: `fastapi-server/parsing_worker/runner.py:88,176,421-510,676-689`.

## 5. 산출물과 상태 저장

Worker의 OCR 페이지 출력 함수는 `ocr_manifest.json`, `ocr_raw.jsonl`, `ocr_blocks.json`, `ocr_validation.jsonl`, `page_document.json`, `page_result.md`를 기록한다. 페이지 결과를 병합하며 다른 입력 형식에도 이 OCR 파일들이 생성되는지는 확인되지 않았다. 최종 문서별 Markdown은 `PARSING_OUTPUTS_ROOT/<fileId>/results/<runId>/merged_results`에 생성된다. 근거: `fastapi-server/parsing_worker/outputs/writer.py:11-20`, `fastapi-server/parsing_worker/outputs/merge.py:92-99`, `fastapi-server/app/core/paths.py:4-8,198`, `fastapi-server/parsing_worker/runner.py:676-689`.

서버는 최종 Markdown artifact와 실패 페이지를 반영해 성공 또는 부분 실패 결과, 페이지 수와 최종 결과 경로를 기록한다. `parsingStatus`는 `PARSING_SUCCESS`이며 세부 pipeline 상태는 artifact 결과를 반영한다. callback 성공·실패는 별도 상태로 기록한다. 작업 메타데이터는 JSON 파일에서 읽고 원자적 JSON 쓰기로 저장하며 모니터링 인덱스도 갱신한다. 근거: `fastapi-server/app/services/pipeline_service.py:301-335,542-587`, `fastapi-server/app/repositories/job_repository.py:382-425`.

## 6. 실패 처리와 확인 범위

전처리 실패, worker stage 실패·비정상 종료, 타임아웃과 병합 오류 등은 파이프라인의 실패 처리로 전달된다. 실패 상태와 callback 상태는 별도로 기록하고 오류 종류별 코드를 선택한다. 근거: `fastapi-server/app/services/pipeline_service.py:286-298,350-380,591-637`, `fastapi-server/app/services/script_runner.py:267-284`.

서버 실행과 외부 서비스 연동 테스트는 수행하지 않았다. 실행 환경·설정별 제한 수치, 실제 운영 결과와 입력 형식별 세부 구현은 확인하지 않았다. 인증·권한, 요청 헤더와 예시, 상세 오류 코드 및 대응, 호출자의 재시도 조건과 수용 기준도 이 자료만으로는 확인이 필요하다.
