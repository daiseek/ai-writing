# 문서 유형별 참조 규칙

## 1. 문서 유형 식별

사용자 요청에서 문서의 독자, 목적, 범위, 유형과 출력 형식을 확인한다. 기존 문서를 다룰 때는 리뷰와 수정 중 허용된 작업도 확인한다. 리뷰만 요청받은 경우 원문을 수정하지 않는다.

독자가 특정 정보를 찾아 읽으면 사전형, 처음부터 끝까지 논리를 따라 읽으면 읽기형으로 분류한다. 독자, 목적 또는 읽기 방식을 판단할 근거가 부족하면 추정하지 않고 확인이 필요한 사항과 이유를 보고한다. 확인 전 기존 문서를 임의로 수정하지 않는다.

참조 경로는 이 파일이 있는 `references/` 디렉터리를 기준으로 한다. 외부 저장소 내부 지침의 상대 경로는 해당 저장소 루트를 기준으로 해석한다.

## 2. 체크리스트 적용 순서

먼저 외부 저장소의 [에이전트 문서 리뷰 지침](../external/Should_Developers_wrtie_well/04_agent_guideline/AGENTS_Doc_Review.md)을 읽고 작업 범위를 확인한다. 다음 공통 체크리스트를 순서대로 적용한다.

1. [공통 품질](../external/Should_Developers_wrtie_well/02_checklists/00_common/01_common_quality.md)
2. [독자와 주제](../external/Should_Developers_wrtie_well/02_checklists/00_common/02_reader_and_topic.md)
3. [목차](../external/Should_Developers_wrtie_well/02_checklists/00_common/03_outline.md)

이어서 읽기 방식에 맞는 기본 체크리스트와 세부 유형 체크리스트를 적용한다. 세부 체크리스트는 기본적으로 하나를 선택하고, 외부 저장소에서 조합을 지정한 경우 해당 순서를 따른다. 선택 절차와 조합은 외부 저장소의 [체크리스트 안내](../external/Should_Developers_wrtie_well/02_checklists/README.md)에서도 확인할 수 있다.

### 2.1. 사전형 문서

[사전형 기본 체크리스트](../external/Should_Developers_wrtie_well/02_checklists/10_reference_documents/10_reference_base.md)를 적용한 후 문서에 해당하는 세부 체크리스트를 선택한다.

| 문서 유형 | 세부 체크리스트 |
| --- | --- |
| 프로덕트 매뉴얼 | [제품 매뉴얼](../external/Should_Developers_wrtie_well/02_checklists/10_reference_documents/11_product_manual.md) |
| 기능 매뉴얼 | [기능 매뉴얼](../external/Should_Developers_wrtie_well/02_checklists/10_reference_documents/12_feature_manual.md) |
| 절차서 | [절차서](../external/Should_Developers_wrtie_well/02_checklists/10_reference_documents/13_procedure.md) |
| 외부 기능 명세서, API 명세서 | [외부 기능 명세](../external/Should_Developers_wrtie_well/02_checklists/10_reference_documents/14_external_function_spec.md) |
| 기능 구현 명세서 | [기능 구현 명세](../external/Should_Developers_wrtie_well/02_checklists/10_reference_documents/15_implementation_spec.md) |
| 프로젝트 README | [프로젝트 README](../external/Should_Developers_wrtie_well/02_checklists/10_reference_documents/17_project_readme.md) |

### 2.2. 읽기형 문서

[읽기형 기본 체크리스트](../external/Should_Developers_wrtie_well/02_checklists/20_reading_documents/20_reading_base.md)를 적용한 후 문서에 해당하는 세부 체크리스트를 선택한다.

| 문서 유형 | 세부 체크리스트 |
| --- | --- |
| 개발 보고서 | [개발 보고서](../external/Should_Developers_wrtie_well/02_checklists/20_reading_documents/21_development_report.md) |
| 모델 개발 업무 보고서 | [개발 보고서](../external/Should_Developers_wrtie_well/02_checklists/20_reading_documents/21_development_report.md)를 먼저 적용하고 [모델 개발 업무 보고서](../external/Should_Developers_wrtie_well/02_checklists/20_reading_documents/24_model_development_report.md)를 추가 |
| 프로덕트 제안서 | [프로덕트 제안서](../external/Should_Developers_wrtie_well/02_checklists/20_reading_documents/22_product_proposal.md) |
| 기술 블로그 | [기술 블로그](../external/Should_Developers_wrtie_well/02_checklists/20_reading_documents/23_technical_blog.md) |
| 기술 설계 문서 | [기술 설계 문서](../external/Should_Developers_wrtie_well/02_checklists/20_reading_documents/25_technical_design_document.md) |

시스템 아키텍처 문서가 기술 설계를 설명하는 경우 기술 설계 문서 체크리스트를 참조한다. 적용 범위가 불명확하면 확인이 필요한 사항으로 보고한다.

## 3. 출력 양식과 구조 설계

사용자가 출력 양식을 지정하면 그 형식을 따른다. 지정하지 않았다면 작업 목적에 맞는 외부 저장소의 양식을 읽고 사용한다. 출력 양식과 체크리스트 유형은 별도로 선택한다. 구현 계획서나 완료 보고서라는 이유만으로 특정 세부 체크리스트를 단정하지 않는다.

| 작업 목적 | 출력 양식 |
| --- | --- |
| 구현 전 계획 합의 | [구현 계획서](../external/Should_Developers_wrtie_well/03_docs_template/01_agent/implementation-plan-template.md) |
| 구현·수정 완료 보고 | [작업 완료 보고서](../external/Should_Developers_wrtie_well/03_docs_template/01_agent/task-completion-report-template.md) |
| 문서 품질 검토 | [문서 리뷰 보고서](../external/Should_Developers_wrtie_well/03_docs_template/01_agent/document-review-report-template.md) |
| 변경 코드 검토 | [코드 리뷰 보고서](../external/Should_Developers_wrtie_well/03_docs_template/01_agent/code-review-report-template.md) |
| 원인 조사와 진단 | [조사 보고서](../external/Should_Developers_wrtie_well/03_docs_template/01_agent/investigation-report-template.md) |
| 테스트 결과 보고 | [검증 보고서](../external/Should_Developers_wrtie_well/03_docs_template/01_agent/verification-report-template.md) |
| 사용자 결정 요청 | [판단 요청서](../external/Should_Developers_wrtie_well/03_docs_template/01_agent/blocker-decision-request-template.md) |

출력 양식 지정 없이 문서 리뷰 결과를 Markdown 파일로 저장할 때는 문서 리뷰 보고서 양식을 따른다. 문서 구조를 설계할 때 필요하면 [독자](../external/Should_Developers_wrtie_well/03_docs_template/02_users/01_readers.md), [주제](../external/Should_Developers_wrtie_well/03_docs_template/02_users/02_themes.md), [목차](../external/Should_Developers_wrtie_well/03_docs_template/02_users/03_outline.md) 양식을 참조한다.

## 4. 혼합 유형과 지원하지 않는 유형

하나의 문서에 여러 유형이 섞인 경우 독자와 목적을 기준으로 해당 부분의 체크리스트를 선택한다. 공통 체크리스트는 한 번 적용하고, 외부 저장소가 명시한 조합은 지정된 순서를 따른다. 외부 기능 명세와 기능 구현 명세는 외부 저장소의 안내에 따라 하나로 합칠 수 있다. 체크리스트가 충돌하거나 적용 여부가 불명확하면 근거와 함께 확인이 필요한 사항으로 보고한다.

전용 세부 체크리스트가 없는 유형은 공통 체크리스트와 읽기 방식에 적합한 기본 체크리스트를 적용한다. 전용 체크리스트가 없다는 사실을 보고하며, 존재하지 않는 체크리스트를 적용했다고 기록하지 않는다. 읽기 방식도 판단할 수 없으면 확인을 요청한다.

## 5. 규칙 적용 우선순위

1. 사용자의 명시적 요구사항.
2. 기술적 정확성과 사실 보존.
3. 외부 저장소의 문서별 필수 내용과 목차.
4. ai-writing의 개인 문체 규칙.

문체 지침이 충돌하면 필수 내용과 목차, 기술적 의미를 유지하면서 [공통 문체](style-guide.md), [문장 규칙](sentence-rules.md), [표현 형식](structure-rules.md), [정보 밀도 규칙](conciseness-rules.md)을 적용한다. 필수 내용이나 적용 여부 자체가 충돌하면 근거를 제시하고 확인을 요청한다.

## 6. 외부 참조 누락과 버전 관리

외부 저장소가 초기화되지 않았거나 선택한 필수 참조 파일이 없으면 누락된 경로와 영향을 보고한다. 읽지 못한 템플릿이나 체크리스트를 적용했다고 주장하지 않으며, 해당 참조를 바탕으로 한 작업은 확인과 복구를 기다린다.

현재 저장소에서는 프로젝트 루트에서 `git submodule update --init --recursive`로 상위 저장소에 기록된 커밋을 초기화할 수 있다. 초기화가 실패하거나 파일이 계속 누락되면 원인과 재실행 방법을 보고한다.

설계상 추후 `install.sh`와 `update.sh`가 초기화와 필수 파일 검증을 담당한다. 스크립트가 제공되면 설치 또는 일반 갱신에 해당 스크립트를 사용하며, 실패 시 원인을 보고하고 해당 설치·갱신을 중단한다. 외부 저장소의 최신 버전 갱신은 사용자 명시 요청에 따른 수동 작업이며, 에이전트가 참조 커밋을 임의로 변경하지 않는다.
