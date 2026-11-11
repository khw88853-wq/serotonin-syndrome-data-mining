# 검증 수치·입력·출처 기록

준비 기준일: 2026-11-04. 모든 로컬 경로는 프로젝트 최상위를 기준으로 한다.
이 문서는 보고서용 사실 확인 자료이며 최종 보고서가 아니다.

## A. 준비 단계에서 실제 확인한 상태

- `data`: 파일 8개. `experiment`: 파일 40개(Chemical First 14개, Endpoint First 최상위 14개 + 재실행본 12개).
- 준비 전 `skill`, `report`는 비어 있었다. 이번 작업은 새 skill 지침만 작성한다.
- 로컬 프로젝트 최상위에 `.git`이 없다. 원격 GitHub 저장소 존재/업로드 여부는 확인하지 않았다.
- Chemical First `verification.json`의 CSV/PNG 해시 11개가 실제 파일과 일치했다.
- Endpoint First `verification.json`의 CSV/PNG 해시 10개가 실제 파일과 일치했다.
- Endpoint First `input_manifest.csv`의 입력 19개 해시가 현재 파일과 일치했다.
- `reexecution_validation.json`이 보호한 기존 data/Chemical First 파일 22개가 현재 파일과 일치했다.
- Endpoint First 최초 실행과 `reexecution/`의 CSV 8개 및 PNG 2개가 실제 파일의 SHA-256 비교에서도 모두 동일했다.
- 검증 기록의 실행 환경은 Python 3.14.7, matplotlib 3.11.2. Endpoint First 그래프는 Windows `C:/Windows/Fonts/malgun.ttf`를 사용한다.
- 이는 파일 무결성과 계산 재현성 확인이며 생물학적 독립 검증이 아니다.

## B. data의 파일과 출처 확인 수준

| 상대 경로 | 역할/확인된 내용 | 출처·다운로드 기록의 한계 |
|---|---|---|
| `data/CTD_D020280_ixns_20261103222612.csv` | CTD chemical-gene 원본. 전체 217행. 목표 Sertraline D020280 217행 | 사용자가 CTD에서 직접 내려받아 제공했다고 보고. 정확한 개별 다운로드 URL/실제 조회일/DB 버전은 로컬 manifest에 없음 |
| `data/CTD_D014147_ixns_20261103223143.csv` | 전체 127행: Tramadol D014147 124행, O-demethyltramadol C080580 3행 | 동일한 출처 기록 한계. 다른 물질은 분석 대상에서 제외 |
| `data/CTD_D003915_ixns_20261103223247.csv` | 전체 209행: Dextromethorphan D003915 200행, 3-methoxymorphinan C028657 6행, norlevorphanol C054116 3행 | 동일한 출처 기록 한계. 다른 물질은 분석 대상에서 제외 |
| `data/CTD_D020230_chemicals_20261103232907.csv` | CTD chemical-disease 원본. Serotonin Syndrome / MESH:D020230 52행·52개 Chemical ID | 사용자 제공 원본. References/PMID와 종 정보 없음. Reference Count만 있음. 정확한 다운로드 URL/DB 버전 미기록 |
| `data/referenceEntities.json` | 배열 42개: Chemical 13, Protein 3, ChemicalDrug 26 | 사용자 제공 Reactome 자료. 아래 URL은 사용자 제공 다운로드 경로 기록이며 JSON 내부에서 경로 ID·Reactome 출처를 확인할 수 없음 |
| `data/Participating Molecules [R-HSA-112311].tsv` | 42행, 이름 있는 열 3개+빈 열 1개. 참여 분자 참고자료 | 파일명은 R-HSA-112311이며 본문에는 경로 ID 없음. R-HSA-380615 전용 파일이라고 바꿔 부르지 말 것. 핵심 계산 입력에 쓰이지 않음 |
| `data/pubchem_page_index_reference_20261104_a83f.csv` | 약물 식별자 참고자료 3행 | 공식 페이지의 검색 색인에서 전사한 값. PUG-REST 실패. API 원본 응답이 아님. Canonical SMILES 열은 모두 빈칸. 핵심 집합 비교에 쓰이지 않음 |
| `data/serotonin_syndrome_identifier_reference_20261104_a83f.csv` | 질환 식별자 연결 참고자료 1행 | MeSH D020230, MONDO:0018546, MedGen 152119, UMLS C0699828. gene-disease 근거 아님 |

확인된 출처 기록 URL:

- CTD 공식 사이트: `https://ctdbase.org/` (홈페이지이지 네 CSV의 정확한 다운로드 주소가 아님).
- Reactome 사용자 제공 다운로드 경로 기록: `https://reactome.org/ContentService/data/participants/R-HSA-380615/referenceEntities`.
- Sertraline 공식 페이지 색인 출처: `https://pubchem.ncbi.nlm.nih.gov/compound/68617`.
- Tramadol 공식 페이지 색인 출처: `https://pubchem.ncbi.nlm.nih.gov/compound/Tramadol`.
- Dextromethorphan 공식 페이지 색인 출처: `https://pubchem.ncbi.nlm.nih.gov/compound/dextromethorphan`.
- MeSH 질환 기록: `https://meshb.nlm.nih.gov/record/ui?ui=D020230`.
- MedGen 질환 기록: `https://www.ncbi.nlm.nih.gov/medgen/152119`.

참고 CSV에 저장된 PubChem/질환 식별자 조회일은 2026-11-04이다. CTD 파일명에 들어 있는 숫자를 실제 다운로드 시각·DB 릴리스로 확정하지 않는다.
준비 작업에서는 외부 URL 재조회·새 문헌 수집·다운로드를 하지 않았다. 확인하지 못한 개별 CTD export URL이나 참고문헌을 만들지 않는다.

PubChem CID는 Sertraline 68617, Tramadol 33741, Dextromethorphan 5360696이며 페이지 색인 참고값이다. 염 형태와 입체구조가 CTD 약물 개념과 동일한 범위라고 가정하지 않는다.

## C. Chemical First 검증 결과

기준: 목표 Chemical ID 정확 일치 + `Organisms == Homo sapiens` 단독 표기. Gene Symbol 원문으로 중복 제거.

| 약물 | Chemical ID | 원본 전체 행 | 목표 약물 전체 행 | 사람 단독 선택 행 | 고유 Gene Symbol | Reactome 참고 목록과 겹침 |
|---|---|---:|---:|---:|---:|---|
| Sertraline | D020280 | 217 | 217 | 143 | 109 | MAOA, SLC6A4 (2개) |
| Tramadol | D014147 | 127 | 124 | 21 | 9 | 없음 (0개) |
| Dextromethorphan | D003915 | 209 | 200 | 59 | 15 | 없음 (0개) |

| 약물 교집합 | 유전자 | 수 |
|---|---|---:|
| Sertraline + Tramadol | CASP3, CYP2D6 | 2 |
| Sertraline + Dextromethorphan | CYP2C19, CYP2D6, CYP3A4, KCNH2, TNF | 5 |
| Tramadol + Dextromethorphan | CYP2D6 | 1 |
| 세 약물 모두 | CYP2D6 | 1 |

약물-유전자 조합은 133행, 선택된 상호작용 기록은 223행, 세 목록 합집합은 고유 유전자 126개다.
Reactome 대표 목록은 ALDH2/P05091, MAOA/P21397, SLC6A4/P31645의 3개다. geneName 문자열 6개를 6개 유전자로 세지 않는다.

## D. Endpoint First 검증 결과

시작점은 Serotonin Syndrome / MESH:D020230이다. MONDO:0018546은 질환 식별자 참고값이며 별도의 MONDO 관계 데이터가 확보된 것은 아니다.

| 배타적 Direct Evidence 분류 | 화학물질 수 |
|---|---:|
| marker/mechanism만 | 46 |
| therapeutic만 | 5 |
| 둘 모두 | 1 |
| 합계 | 52 |

- 둘 모두: Methysergide / D008784, Reference Count 2.
- 포함 집계: marker/mechanism 47개, therapeutic 6개, 교집합 1개.
- therapeutic만: Chlorpromazine, Cyproheptadine, Diazepam, Midazolam, Propranolol.
- 52행 모두 Direct Evidence가 있다. Inference Network/Inference Score는 각각 52행 모두 빈칸. CAS RN은 10행 빈칸이다.

| 대상 약물 | Chemical ID | Direct Evidence | Reference Count | 기존 Chemical First와 연결된 후보 수 |
|---|---|---|---:|---:|
| Sertraline | D020280 | marker/mechanism | 6 | 109 |
| Tramadol | D014147 | marker/mechanism | 3 | 9 |
| Dextromethorphan | D003915 | marker/mechanism | 1 | 15 |

연결 구조: `Serotonin Syndrome --chemical-disease--> Chemical ID --chemical-gene--> Gene Symbol`.
52개 화학물질 모두에 대해 유전자를 수집한 것은 아니다. 기존 분석 대상 세 약물만 연결했다.
연결 후 후보 수가 기존 109/9/15와 같은 것은 같은 약물 목록을 재사용했기 때문이다. 새 질환 유전자 목록의 독립적 일치가 아니다.

## E. 산출물 경로 안내

### Chemical First 기준 폴더

`experiment/chemical_first_reactome_20261104_01/`

- `analyze.py`, `README.md`: 구현·기준·한계.
- `drug_genes.csv` (133행): 약물별 고유 유전자. `drug_gene_evidence.csv` (223행): 상호작용 문장·작용·문헌 번호·원본 위치.
- `drug_summary.csv` (3행): 143/21/59, 109/9/15, Reactome 겹침.
- `pairwise_shared_genes.csv` (8행), `three_drug_shared_genes.csv` (1행), `overlap_summary.csv` (7행).
- `reactome_proteins.csv` (3행), `reactome_shared_genes.csv` (2행).
- `gene_counts.png`, `common_gene_counts.png`: 실제 matplotlib 결과.
- `source_manifest.csv` (4행), `verification.json`: 원본 해시·실행 환경·수치 검증.

### Endpoint First 기준 폴더

`experiment/endpoint_first_20261104_01/`

- `analyze.py`, `README.md`: chemical-disease 기반 연결 구현·기준·한계.
- `endpoint_chemicals.csv` (52행), `evidence_classification.csv` (3행).
- `target_drug_disease_evidence.csv` (3행): 세 약물 ID·근거·Reference Count. references_or_pmids는 미확보로 빈칸.
- `indirect_mechanism_candidates.csv` (133행): 간접 기전 검토 후보. 직접 질환 근거 및 독립 검증 여부는 모두 False.
- `chemical_first_endpoint_comparison.csv` (3행): 두 방향 관계 비교.
- `reactome_reference_proteins.csv` (3행), `target_reactome_overlap.csv` (2행).
- `drug_gene_counts.png`, `disease_evidence_counts.png`: 한글 matplotlib 그림.
- `input_manifest.csv` (19행), `verification.json`: 입력/기존 결과 해시·분석 검증.
- `reexecution_validation.json`: 실제 2회 실행, CSV 8개/PNG 2개 동일, 기존 파일 22개 무변경.
- `reexecution/`: 재실행본 12개 파일. 원본 결과와 중복된 증거이지 별도 독립 분석 아님.

## F. 재현 방법과 주의

프로젝트 최상위에서 실행한다. 아래 새 출력 폴더가 아직 없는지 먼저 확인하고, 존재하면 새 이름을 사용한다.
기존 결과 폴더를 기본 출력으로 재실행하면 덮어쓰기 방지로 종료된다.

```powershell
python experiment/chemical_first_reactome_20261104_01/analyze.py --output-dir experiment/chemical_first_reactome_solar_recheck_01
python experiment/endpoint_first_20261104_01/analyze.py --output-dir experiment/endpoint_first_20261104_01/solar_recheck_01
```

Endpoint First 코드는 기존 Chemical First 폴더를 비교 입력으로 계속 읽는다. Endpoint First 출력은 그 실험 폴더 내부에만 허용된다.
기존 검증 결과를 확인하는 것만으로도 이번 보고서의 재현성 근거를 설명할 수 있다. 실제 새 실행을 하지 않았다면 실행했다고 쓰지 않는다.
원본 SHA-256은 manifest와 비교한다. 실행 환경 버전은 검증 JSON에서 읽는다. 설치 명세/lock 파일은 현재 없다.
다른 OS에서는 Endpoint First의 맑은 고딕 경로 제약을 설명한다. 이번 코드가 모든 플랫폼에서 실행된다고 주장하지 않는다.

## G. 교수님 요구사항 대비 체크리스트

### 로컬에서 확보/준비된 항목

- [x] data/experiment/skill/report 네 폴더 존재.
- [x] 실제 분석 입력 CTD CSV 4개와 Reactome JSON 보존.
- [x] 출처 참고 CSV 및 원본 SHA-256 manifest(일부 출처 항목은 불완전).
- [x] Chemical First와 chemical-disease 기반 Endpoint First CSV, 비교표, matplotlib PNG, 코드·README.
- [x] 실제 재실행 및 해시 비교 기록.
- [x] Solar Pro4 필수 읽기 지침과 검증 결과·출처 기록.

### 제출 전 필수 또는 조건부 보완

- [ ] Solar Pro4가 실제로 skill/data/experiment를 읽고 최종 영문 docx 또는 pdf를 작성한 기록.
- [ ] report에 최종 파일 저장, 실제 렌더링 페이지 수 <=20 검증, 표·그림·인용 검수.
- [ ] GitHub 저장소 생성/연결/업로드 확인. 로컬 .git 없음; 원격 미확인. 네 폴더가 실제 제출 저장소에 포함되는지 확인.
- [ ] data 폴더 안에 CTD 4개 원본의 상세 출처 기록 보완: 실제 다운로드 페이지/가능한 URL, 질환/약물 ID, 확인 가능한 조회일, 제공 버전, 라이선스·이용조건. 이번 지침은 skill에 있으므로 data 내 출처 기록의 완전한 대체가 아님.
- [ ] CTD chemical-disease의 구체적인 문헌 번호·원문 확인. 현재 Reference Count만 존재.
- [ ] curated gene-disease 0개 화면 관찰의 날짜/화면·내보내기 기록이 필요하면 별도 확보. 미확보 상태를 솔직하게 보고. 직접 질환 유전자 목록을 채우지 않음.
- [ ] 정신과적 이상반응·개인차 논의용 공식 설명서/원 논문의 검증된 서지·내용. 현재 로컬에 검증된 문헌 패키지 없음.
- [ ] 교수님이 STRING을 필수 DB로 요구한다면 실제 STRING 분석/출처/결과 추가 또는 미수행을 명시하고 충족 여부 확인. 현재 STRING 네트워크·분석 결과 없음.
- [ ] 교수님이 두 방향 모두 직접 유전자/단백질/질환 경로 수집을 요구한다면 현재 Endpoint First는 부분 충족임을 명시. 직접 gene-disease 및 직접 disease-pathway 자료 미확보를 숨기지 않음.
- [ ] requirements/lock, 최상위 실행 안내 및 타 OS 글꼴 제약의 제출 문서화 권장. 이번 단계에서는 새 환경 파일을 만들지 않음.

위 미완료 항목은 허구의 데이터·인용으로 채우지 않는다. 현재 근거 범위의 제한된 보고서 초안 작성 준비는 되어 있으나, 모든 제출 요건이 완료된 상태는 아니다.
