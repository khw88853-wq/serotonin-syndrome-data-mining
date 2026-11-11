---
name: solar-pro4-report-20261104-01
description: Guide Solar Pro4 in writing the final English report for this CTD Chemical First and chemical-disease-based Endpoint First project, using verified local artifacts and explicit evidence limitations.
---

# Solar Pro4 전용 최종 영문 보고서 작성 지침

이 파일은 보고서 작성 지침이며 최종 보고서 본문이 아니다. 준비 기준일: 2026-11-04.
프로젝트: `C:\Users\DS\Desktop\data-mining-final`.

## 1. 작성 주체와 산출물

- 최종 영문 보고서는 **Solar Pro4가 직접** 이 지침, `data`, `experiment`를 읽고 작성한다. 다른 모델이 만든 지침을 읽었다는 이유로 최종 보고서를 Solar Pro4가 작성했다고 기록하지 않는다.
- 최종 산출물은 `report` 안의 새로운 `.docx` 또는 `.pdf`이며 **표지, 표, 그림, 참고문헌, 부록을 포함해 최대 20페이지**로 한다. 16~18페이지를 목표로 하되 실제 렌더링한 페이지 수를 검사한다.
- 최종 보고서 본문·표·그림 캡션은 영어로 작성한다. 저자·학번·과목명 등 제공되지 않은 인적 정보는 만들지 않는다.
- 기존 파일을 변경·삭제·덮어쓰지 않는다. 보고서는 새 이름으로 저장한다. 원본 데이터, 기존 분석 코드와 결과를 조용히 수정하지 않는다.
- 이 프로젝트의 결론은 기술적 데이터 연결과 기전 검토 후보 탐색이다. 임상적 위험 예측이나 병용 독성 입증으로 확대하지 않는다.

## 2. 필수 읽기 순서

1. 이 파일과 **[검증 수치·입력·출처 기록](references/verified-evidence-and-paths.md)**을 모두 읽는다.
2. `data`의 8개 파일을 직접 확인한다. 참고자료와 실제 분석 입력을 구분한다.
3. `experiment/chemical_first_reactome_20261104_01/`의 `README.md`, `analyze.py`, CSV, PNG, `verification.json`을 읽는다.
4. `experiment/endpoint_first_20261104_01/`의 `README.md`, `analyze.py`, CSV, PNG, `verification.json`, `reexecution_validation.json`을 읽는다. `reexecution/`은 같은 입력의 재실행본이지 추가 독립 연구가 아니다.
5. 실제 CSV와 검증 기록을 우선하여 아래 기대값과 비교한다. 불일치가 있으면 보고서에 확인된 상태를 명시하고 기대값을 맞추려고 데이터를 바꾸지 않는다.
6. 실제로 파일을 읽을 수 없는 환경이라면 접근 불가를 알린다. 지침의 표만 읽고 원본을 검토했다고 주장하지 않는다. 필요한 파일 접근을 확보한 뒤 작성한다.

## 3. 보고서 구조

다음 구조를 권장하되 20페이지 제한에 맞춰 통합할 수 있다.

1. **Title and Abstract**: exploratory/integrative라는 범위를 표현한다. 임상 독성 입증을 암시하는 제목을 피한다. 150~250단어 초록에 방법·핵심 수치·핵심 한계를 함께 제시한다.
2. **Introduction and Research Questions**: 세 약물과 serotonin syndrome을 연구 대상으로 삼은 이유, Chemical First와 Endpoint First의 차이. 배경 임상 주장에는 확인된 문헌이 필요하다.
3. **Data Sources and Provenance**: CTD, PubChem 참고자료, Reactome 다운로드 경로 기록, UniProt 식별자, 자료 미확보 항목. 이름이 다른 ID 체계와 출처 확인 수준을 설명한다.
4. **Methods**: 입력 파일·SHA-256·필터·중복 제거·근거 분류·Chemical ID 연결·집합 교집합·matplotlib·재현 환경을 설명한다.
5. **Results — Chemical First**: 143/21/59행, 109/9/15개, 약물 쌍별 교집합과 CYP2D6, Reactome 참고 목록과의 겹침을 기술한다.
6. **Results — Endpoint First and Integration**: 질환에서 출발한 52개 화학물질과 46/5/1 분류, 세 약물의 근거·문헌 수, 간접 기전 후보 연결을 제시한다.
7. **Discussion — Cross-database Relationships, Psychiatric Adverse Reactions, and Individual Variability**: 아래 논의 기준을 따른다.
8. **Limitations and Future Work**: 직접 gene-disease 미확보, 순환적 자료 연결, 출처 한계, 미실시 분석을 명시한다.
9. **Reproducibility and Data Availability**: 실행 명령, 원본 해시, 코드·결과 상대 경로, GitHub 주소가 실제 제공되면 그 주소를 기재한다.
10. **Conclusion and References**: 확인한 기술적 결과만 결론으로 삼는다. 새 발견·독성 순위·임상 권고를 추가하지 않는다.

## 4. 반드시 유지할 근거 구분

| 자료/관계 | 보고서에서 허용되는 표현 | 피해야 할 표현 |
|---|---|---|
| CTD chemical-gene | 해당 약물과 유전자 사이의 기록된 상호작용 | 모두 직접 표적 결합, 모두 독성 유전자 |
| CTD chemical-disease Direct Evidence | 화학물질-질환 관계의 근거 분류 | 유전자-질환 직접 근거 |
| marker/mechanism | 질환 표지/기전 관련 분류 | 확정 원인, 독성의 크기 |
| therapeutic | 치료 관련 분류 | 질환을 유발하는 물질 |
| CTD 관계를 Chemical ID로 연결한 유전자 | **indirect candidates for mechanistic review** | directly implicated serotonin syndrome genes |
| Reactome/UniProt 단백질 기록 | 경로 기전 검토용 참고 목록 | 세로토닌 증후군 직접 질환 유전자 |
| 같은 입력의 재실행과 해시 일치 | computational reproducibility | independent biological validation |
| Reference Count | 문헌 개수 | PMID, 환자 수, 위험 점수 |

- **직접 gene-disease 근거는 로컬 자료로 확보되지 않았다.** curated gene-disease가 CTD 화면에서 0개였다는 내용은 **사용자가 확인했다고 보고한 관찰**이다. 화면 캡처·별도 내보내기·확인 날짜는 자료에 없으므로 이번 코드가 0개를 검증했다고 쓰지 않는다.
- 따라서 Endpoint First는 **serotonin syndrome → chemicals**에서 출발한 분석이다. 질환에서 독립 수집한 직접 유전자 목록과 Chemical First를 비교했다고 쓰지 않는다.
- 같은 CTD 자료의 연결은 **독립적인 생물학적 검증이 아니다**. 세 약물 공통 CYP2D6, Sertraline의 MAOA/SLC6A4 겹침은 **병용 상승 독성·세로토닌 증후군·인과관계의 입증이 아니다**.
- 물질·유전자·단백질·경로·질환의 ID를 혼동하지 않는다. Guide to Pharmacology의 sertraline 4798은 PubChem CID 68617이 아니다.
- 현재 자료에는 질환의 inferred gene-disease 결과표가 없다. 직접/추론 gene-disease 건수를 만들어내지 않는다. chemical-disease 파일에서 추론 열이 빈 것은 그 파일에서 미표시라는 뜻이다.

보고서에 사용할 수 있는 범위 한정 문장 예시:

> The chemical-disease and chemical-gene records were linked by Chemical ID to identify indirect candidates for mechanistic review. This linkage does not constitute direct gene-disease evidence or independent biological validation.

> Shared gene annotations do not establish causality, clinical risk, or synergistic toxicity during co-administration.

## 5. 방법을 정확히 설명하기

- CTD Chemical ID: Sertraline `D020280`, Tramadol `D014147`, Dextromethorphan `D003915`.
- `Chemical ID` 정확 일치 및 `Organisms == Homo sapiens` **단독 표기**만 선택한다. 사람 포함 복수 종·종 미상·다른 물질 행은 제외한다.
- `Gene Symbol` 원문 문자열 집합을 사용했다. 최신 HGNC 정규화·별칭 통합을 했다고 쓰지 않는다. `Homo sapiens`는 환자 임상시험을 뜻하지 않는다.
- 약물 쌍별 교집합은 세 약물 공통 CYP2D6를 포함한다. 두 약물에만 고유한 목록이 아니다.
- Endpoint First 질환 ID는 `MESH:D020230`. 52행 모두 해당 질환이며 Chemical ID도 52개다. marker/mechanism만, therapeutic만, 둘 모두를 서로 배타적으로 센다.
- Reactome JSON은 `moleculeType == Protein` 및 `databaseName == UniProt` 조건을 사용하고 `name`의 단일 대표 이름을 추출한다. 추가 이름 ALDM/HTT/SERT를 별도 유전자로 세지 않는다.
- 133은 약물-유전자 조합 행 수다. 전체 합집합은 126개, 직접 질환 유전자 수는 아니다. 223은 선택한 chemical-gene 상호작용 기록 수이며 실험 표본 수나 환자 수가 아니다.
- 네트워크 분석, 경로 풍부도 검정, 통계적 유의성 검정, 용량-반응 모델, 약물 병용 효과 검정은 실시하지 않았다. p값/FDR/위험비/상승효과 점수를 만들지 않는다.

## 6. 표·그림 사용법

- 수치표는 실제 CSV에서 작성하고 각 표의 근거 파일 상대 경로를 캡션 또는 방법/데이터 가용성에 연결한다.
- 권장 표: 데이터 출처 및 근거 수준; 약물별 필터링·유전자 수·질환 근거; 약물 간 및 Reactome 겹침; 근거 한계와 후속 작업.
- 권장 그림 3개: Chemical First `gene_counts.png`, Chemical First `common_gene_counts.png`, Endpoint First `disease_evidence_counts.png`.
- Endpoint First `drug_gene_counts.png`는 같은 109/9/15 결과를 반복하므로 중복 삽입은 피한다. 필요하면 그림을 교체한다.
- 영어 보고서에 한글 그래프를 사용할 때 영어 캡션·범주 설명을 함께 제공한다. 완전한 영문 그림이 필요하면 검증된 CSV로부터 새 영문 PNG를 `report`의 새 자산 폴더에 작성할 수 있으나, 기존 PNG와 수치·축·분류를 유지하고 새 파일임을 기록한다. 기존 PNG를 덮어쓰거나 AI 이미지로 수치를 다시 그리지 않는다.
- 막대 축은 0에서 시작하고 0개 범주도 표시한다. 단순 기록 집계에 임의 오차막대·유의성 표시를 붙이지 않는다.
- 52개 화학물질 분류 그림은 46/5/1을 사용한다. 포함 집계 47/6은 교집합 1개를 포함하므로 합계가 52가 아님을 설명한다.
- 기존 matplotlib PNG는 300 DPI이다. 그림 번호·표 번호·캡션을 영어로 붙이고 문서 실제 크기에서 글자 잘림·가독성을 검사한다.

## 7. 정신과적 이상반응과 개인차 논의

- 결과가 아니라 **문헌 기반 논의와 검증되지 않은 가설**로 구분한다. 현재 데이터에 환자 증상·진단·유전자형·용량·농도·연령·병용 시점은 없다.
- 확인된 공식 의약품 설명서 또는 원 연구에 근거하여 정신상태 변화 등 이상반응과 정신질환 진단/치료 적응증을 구분한다. 급성 약물 관련 증상과 우울증·정신병 등의 진단을 동일시하지 않는다.
- CYP2D6 공통 기록을 개인차 논의의 출발점으로 삼을 수 있으나, 유전자형·대사형·활성 변화나 환자별 위험을 이번 자료에서 측정했다고 쓰지 않는다.
- 유전적 변이, 약물 대사, 원약물과 대사체, 병용약, 용량·노출, 간·신장 기능, 연령 등을 후속 검토 요소로 논의할 수 있다. 각 임상적 주장과 작용 방향은 확인된 문헌으로 뒷받침한다. 유전자 이름만으로 위험 증가/감소 방향을 추정하지 않는다.
- 개인차를 고려하지 못한 현재 자료의 한계를 명시하고 처방 변경·개별 환자 치료 권고는 하지 않는다.

## 8. 인용·출처 규칙

- [출처 기록](references/verified-evidence-and-paths.md)의 **확인된 URL와 확인 수준**을 그대로 구분한다. 홈페이지, 사용자 제공 다운로드 경로, 실제 API 응답을 같은 수준으로 기술하지 않는다.
- 현재 지침은 새로운 논문을 수집하거나 서지사항을 검증하지 않았다. 제목·저자·연도·DOI·PMID·접근일을 추정하지 않는다.
- CTD chemical-gene의 References는 원본에 있는 문헌 식별자다. 실제 논문을 읽지 않고 제목·임상 결론을 만들어내지 않는다. chemical-disease의 Reference Count 6/3/1로 PMID를 생성하지 않는다.
- 배경·정신과적 이상반응·개인차·데이터베이스 설명의 외부 주장은 공식 문서/라벨 또는 원 논문을 실제 확인한 뒤 인용한다. 작성 환경에서 웹 접근이 불가능하면 미검증 문헌을 쓰지 말고 해당 논의를 제한하고 남은 근거 확인 작업을 알린다.
- 추가 문헌 검증은 새 분석 데이터 다운로드를 의미하지 않는다. 새로운 데이터 수집·모델링을 수행했다면 기존 분석과 구분하며, 사용자 범위를 벗어나 확장하지 않는다.
- 번호식 인용 등 일관된 형식을 사용하고 본문 인용과 참고문헌을 일대일로 확인한다. 데이터셋의 재현 근거는 원본 상대 경로와 manifest의 해시로 남긴다.
- 인용문헌 개수·저널·발행연도·데이터 접근 시점을 보고서 분량을 채우기 위해 만들지 않는다.

## 9. 재현과 제출 전 점검

정확한 명령과 현재 상태는 [참고 파일](references/verified-evidence-and-paths.md)의 재현 절차와 체크리스트를 따른다. 보고서 작성만으로 새 실험을 수행했다고 표현하지 않는다.

- 기존 파일 무변경, 분석 수치 일치, 단위/행 수/고유 수 구분, 인용 검증, 실제 페이지 수 <=20, 문서 열기/렌더링 검사를 완료한다.
- `report`에 새 파일로 저장한다. `.docx`/`.pdf`가 실제로 생성되지 않았다면 작성 완료라고 주장하지 않는다.
- GitHub 제출은 별도 작업이다. 원격 주소와 업로드가 확인되지 않았으면 저장소 제출 완료라고 쓰지 않는다. 비어 있는 폴더는 Git에 자동 포함되지 않는다는 점을 확인한다.
- 확인한 작성 도구/모델 정보만 AI 사용 고지에 적는다. Solar Pro4 실행·작성 기록이 없으면 해당 모델로 작성했다고 주장하지 않는다.
