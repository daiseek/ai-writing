# NoteQueue 시스템 아키텍처

## 개요
NoteQueue는 텍스트 메모를 비동기로 색인하고 검색 가능한 상태를 관리하는 내부 서비스다. Python 3.12, FastAPI, SQLite를 사용한다. 인증과 검색 API는 범위에 포함되지 않는다.

## 구성과 처리 흐름
API 서버는 요청받은 작업을 SQLite에 저장한다. Worker는 PENDING 작업을 조회하고 조건부 상태 변경으로 선점한 뒤 색인한다. 성공하면 DONE, 실패하면 FAILED로 변경한다. 색인 데이터는 로컬 파일에 저장한다. 서버 재시작 시 RUNNING 작업은 FAILED로 변경되며 자동 재실행되지 않는다. 여러 Worker 간 분산 처리와 삭제 기능은 범위 밖이다.

## API
- `POST /jobs`: `{"text":"hello"}`를 받아 HTTP 202와 `{"job_id":"job-001","status":"PENDING"}`을 반환한다. 빈 text에는 HTTP 400과 `{"error":"text_required"}`를 반환한다.
- `GET /jobs/{job_id}`: 상태 조회에 HTTP 200과 예를 들어 `{"job_id":"job-001","status":"DONE"}`을 반환한다. 없는 ID에는 HTTP 404와 `{"error":"not_found"}`를 반환한다.

## 배치 저장과 검증
색인 결과는 최대 16건씩 배치 저장하고 작업 종료 시 남은 결과도 저장한다. 배치 크기는 쓰기 횟수와 결과 반영 지연을 고려해 선택했다. 구현 기능의 테스트 12건이 모두 통과했다. 별도 시험에서 결과 32건 처리 시 DB 쓰기 트랜잭션이 32회에서 2회로 줄었다. 운영 환경의 성능 향상은 검증되지 않았다.
