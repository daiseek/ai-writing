# NoteQueue

NoteQueue는 텍스트 메모를 비동기로 색인하고 작업 상태를 관리하는 내부 서비스입니다. Python 3.12, FastAPI, SQLite를 사용합니다.

## API

`POST /jobs`에 `{"text":"hello"}`를 보내면 HTTP 202와 `{"job_id":"job-001","status":"PENDING"}`을 반환합니다. 빈 text에는 HTTP 400과 `{"error":"text_required"}`를 반환합니다.

`GET /jobs/{job_id}`는 작업 상태를 반환합니다. 예를 들어 HTTP 200과 `{"job_id":"job-001","status":"DONE"}`을 반환할 수 있습니다. 존재하지 않는 ID에는 HTTP 404와 `{"error":"not_found"}`를 반환합니다.

## 처리 방식

API 서버는 작업을 SQLite에 저장합니다. Worker는 PENDING 작업을 선점해 색인하고 완료 시 DONE, 실패 시 FAILED로 변경합니다. 선점은 조건부 상태 변경으로 중복 실행을 방지합니다. 서버 재시작 시 RUNNING 작업은 FAILED로 변경되며 자동 재실행되지 않습니다. 색인 데이터는 로컬 파일에 저장됩니다.

색인 결과는 최대 16건씩 배치 저장하고, 작업 종료 시 남은 결과도 저장합니다. 배치 크기는 쓰기 횟수와 결과 반영 지연을 고려해 선택했습니다.

## 검증 및 범위

구현 기능에 대한 테스트 12건이 모두 통과했습니다. 별도 시험에서 결과 32건 처리 시 DB 쓰기 트랜잭션은 32회에서 2회로 줄었습니다. 운영 환경에서의 성능 향상은 검증되지 않았습니다.

인증, 검색 API, 여러 Worker 사이의 분산 처리, 삭제 기능은 범위 밖입니다.
