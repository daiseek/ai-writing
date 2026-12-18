# NoteQueue API 명세

NoteQueue는 텍스트 메모를 비동기로 색인하는 내부 서비스다. 인증과 검색 API는 범위에 포함되지 않는다.

## 작업 생성

`POST /jobs`에 JSON `{"text":"hello"}`를 보낸다.

성공 시 HTTP 202와 `{"job_id":"job-001","status":"PENDING"}`을 반환한다. 빈 `text`에는 HTTP 400과 `{"error":"text_required"}`를 반환한다.

## 작업 조회

`GET /jobs/{job_id}`는 HTTP 200과 `{"job_id":"job-001","status":"DONE"}`을 반환할 수 있다. 없는 ID에는 HTTP 404와 `{"error":"not_found"}`를 반환한다.

## 처리 및 운영

API 서버는 작업을 SQLite에 저장한다. Worker는 PENDING 작업을 조회해 조건부 상태 변경으로 선점하고 색인 후 DONE으로 변경한다. 실패한 작업은 FAILED로 변경한다. 서버 재시작 시 RUNNING 작업은 FAILED로 변경되며 자동 재실행되지 않는다. 색인 데이터는 로컬 파일에 저장한다. 여러 Worker 사이의 분산 처리와 삭제 기능은 범위 밖이다.

색인 결과는 최대 16건씩 배치 저장하며, 작업 종료 시 남은 결과도 저장한다. 이 크기는 쓰기 횟수와 반영 지연을 고려해 선택했다. 테스트 12건이 모두 통과했다. 별도 시험에서 결과 32건의 DB 쓰기 트랜잭션이 32회에서 2회로 줄었으나 운영 환경의 성능 향상은 검증되지 않았다.
