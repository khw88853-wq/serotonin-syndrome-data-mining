# Endpoint First 첫 번째 실험: 세로토닌 증후군에서 출발한 화학물질 관계 분석

## 목적과 출발점

출발 질환은 Serotonin Syndrome, MESH:D020230입니다. 질환 관련 화학물질을 찾은 뒤 기존 Chemical First의 약물-유전자 자료와 Chemical ID로 연결합니다.
이번 분석은 chemical-disease 기반이며 gene-disease 직접 근거 분석이 아닙니다. 최종 영문 보고서는 작성하지 않습니다.

## 입력과 원본 보호

입력 데이터 5개와 기존 Chemical First 폴더의 모든 파일을 읽기 전용으로 사용합니다. input_manifest.csv에 상대 경로, 바이트 수, SHA-256, 역할을 기록합니다.
실행 전후 19개 입력/기존 결과 파일의 해시가 동일함을 확인했습니다. 네트워크 연결 및 다운로드는 하지 않았습니다.
CSV는 UTF-8 BOM과 쉼표 구분입니다. 출력 파일이 있으면 덮어쓰지 않고 중단합니다.

## 분류 및 연결 기준

- Disease ID가 MESH:D020230인 52행, 고유 Chemical ID 52개인지 검증합니다.
- Direct Evidence를 |로 분리하여 marker/mechanism만 46개, therapeutic만 5개, 두 분류 모두 1개인지 검증합니다.
- 두 분류 모두인 화학물질은 Methysergide / D008784입니다. 포함 집계로는 marker/mechanism 47개, therapeutic 6개입니다.
- 대상 약물의 이름과 ID가 모두 일치해야 합니다: Sertraline / D020280, Tramadol / D014147, Dextromethorphan / D003915.
- CTD chemical-gene에서는 정확한 Chemical ID 및 Organisms == Homo sapiens 조건만 사용합니다. 종 미상과 복수 종은 제외합니다.
- 원본 Gene Symbol을 그대로 비교하며 별칭/최신 유전자명 변환은 하지 않습니다.
- 기존 drug_genes.csv의 유전자 집합과 새 계산이 정확히 같은지, 기존 source_manifest.csv의 원본 해시와 현재 파일 해시가 같은지도 검증합니다.
- 연결한 관계: 질환-화학물질과 화학물질-유전자 관계를 Chemical ID로 연결. 연결된 유전자의 분류는 모두 '간접적인 기전 검토 후보'입니다.
- 같은 CTD 자료를 연결했으므로 독립적인 생물학적 검증으로 표현하지 않습니다. 재실행 검증은 계산 재현성 확인일 뿐입니다.

## 주요 결과

| 약물 | Chemical First 고유 유전자 | 질환 Direct Evidence | Reference Count | 간접 후보 유전자 |
|---|---:|---|---:|---:|
| Sertraline | 109 | marker/mechanism | 6 | 109 |
| Tramadol | 9 | marker/mechanism | 3 | 9 |
| Dextromethorphan | 15 | marker/mechanism | 1 | 15 |

간접 후보 CSV는 약물-유전자 조합 기준 133행이며 서로 다른 유전자는 전체 126개입니다. 세 약물 공통은 CYP2D6 1개입니다.
원본 52행 모두 직접 근거 분류가 있고 Inference Network와 Inference Score는 빈칸입니다. 이는 이번 파일에서 추론 기록이 표시되지 않았다는 뜻이며 CTD 전체에 추론 자료가 없다는 뜻이 아닙니다.
CAS RN은 10행이 비어 있습니다. 결측값을 채우지 않습니다.

## 근거와 해석 한계

- curated gene-disease 직접 근거는 CTD 화면에서 0개였다는 사용자 보고를 기록합니다. 해당 화면/별도 gene-disease 내보내기를 이번 분석에서 독립 검증하지 않았습니다.
- chemical-disease CSV에는 유전자 열이 없으므로 직접 질환 유전자 목록을 만들지 않았습니다.
- Direct Evidence는 chemical-disease 관계의 근거입니다. marker/mechanism은 질환 표지/기전 관련 분류이며 유해성의 크기나 인과관계 확정이 아닙니다. therapeutic은 치료 관련 분류이며 질환 유발 근거로 취급하지 않습니다.
- Reference Count는 문헌 수입니다. PMID/References 필드는 없으며 빈 references_or_pmids는 미확보를 뜻합니다. chemical-gene 문헌을 질환 관계의 문헌으로 대체하지 않습니다.
- 문헌 수, 유전자 수, 겹침 개수로 병용 상승 독성, 인과관계 또는 위험 순위를 주장하지 않습니다. 이번 파일에는 용량/시간/병용 효과를 검증할 정보가 없습니다.
- chemical-disease CSV에는 종 정보 열이 없으므로 모든 질환 근거가 사람 임상 근거라고 가정하지 않습니다.
- Reactome JSON의 대표 단백질은 ALDH2/P05091, MAOA/P21397, SLC6A4/P31645입니다. 경로 기전 참고자료이며 직접적인 세로토닌 증후군 유전자 근거가 아닙니다.
- 사용자 제공 다운로드 경로 기록: https://reactome.org/ContentService/data/participants/R-HSA-380615/referenceEntities
- JSON 내부에 경로 ID가 없어 R-HSA-380615 소속을 내부 정보로 검증하지 못했습니다. URL에 접속하지 않았습니다.
- Sertraline의 MAOA/SLC6A4 겹침만 확인되며 나머지 두 약물의 0개 겹침은 현재 자료/필터에서 미검출이라는 뜻입니다.
- 질환에서 출발한 화학물질 분류와 간접 후보 연결은 가능하지만 직접 gene-disease 목록, 직접 disease-pathway 근거, 실제 병용 독성 검증은 아직 수행할 수 없습니다.

## 생성 파일

| 파일 | 내용 |
|---|---|
| analyze.py | 재현용 Python 코드 |
| endpoint_chemicals.csv | 원본 화학물질 52개와 배타적 근거 분류 |
| evidence_classification.csv | 근거 분류별 개수 |
| target_drug_disease_evidence.csv | 세 약물의 ID·Direct Evidence·문헌 수 |
| indirect_mechanism_candidates.csv | 질환-화학물질-유전자 연결의 간접 기전 후보 |
| chemical_first_endpoint_comparison.csv | Chemical First와 Endpoint First의 관계·개수 비교 |
| reactome_reference_proteins.csv | 직접 질환 근거와 구분한 경로 참고 단백질 |
| target_reactome_overlap.csv | 간접 후보와 Reactome 참고 목록의 겹침 |
| input_manifest.csv | 모든 보호 입력의 SHA-256 |
| drug_gene_counts.png | 약물별 고유 유전자 수 막대그래프 |
| disease_evidence_counts.png | 질환 관련 화학물질의 근거 분류 막대그래프 |
| verification.json | 기대값·기존 결과 일치·입력 무변경 검증 |
| README.md | 기준·한계·재실행 방법 |
| reexecution_validation.json | 별도 하위 폴더 재실행 후 최초 실행과 비교한 기록 |

CSV의 direct_evidence/endpoint_direct_evidence는 약물-질환 근거, gene_symbol/gene_ids는 기존 약물-유전자 관계의 유전자입니다.
is_direct_gene_disease_evidence와 is_independent_validation은 모두 False입니다. PMID가 없는 상태를 0개 문헌으로 해석하지 않습니다.

## 재현 방법

프로젝트 최상위 폴더에서 실행합니다. 설치된 Python, matplotlib, Windows 맑은 고딕을 사용합니다.

```powershell
python experiment/endpoint_first_20261104_01/analyze.py --output-dir experiment/endpoint_first_20261104_01/reexecution
```

이미 결과가 있으면 새 하위 폴더 이름을 지정하세요. 같은 결과를 덮어쓰지 않습니다.
실행 환경: Python 3.14.7, matplotlib 3.11.2. 모든 PNG는 한글 설명, 300 DPI, 0 시작 축과 실제 개수 라벨을 사용합니다.
재실행 결과의 비교는 별도 reexecution_validation.json을 참고하세요. 재실행 자체가 독립 질환 근거 검증을 의미하지 않습니다.
