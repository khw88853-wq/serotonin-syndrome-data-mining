# CTD Chemical First와 Reactome 참고 목록 비교

이 폴더는 로컬 원본 네 파일로 재현한 기술적 유전자 집합 비교 결과입니다. 최종 영문 보고서가 아닙니다.

## 실행 기록

- 실행 시각(UTC): 2026-11-04T04:19:35.036733+00:00
- Python: 3.14.7; matplotlib: 3.11.2
- 네트워크 조회 및 데이터 다운로드 없음. 원본은 읽기만 수행.
- CSV: UTF-8 BOM, 쉼표 구분. gene 목록 구분자는 필요한 열에서 `|` 사용.
- 그래프: matplotlib Agg, PNG 300 DPI. 축은 0에서 시작하며 실제 개수를 표시.
- 원본 SHA-256은 source_manifest.csv에 기록하고 읽기 전후 동일 여부를 검증.

## 분석 기준

1. CTD에서 Chemical ID가 약물별 D020280 / D014147 / D003915와 정확히 일치하는 행만 선택.
2. Organisms가 문자열 Homo sapiens와 정확히 일치해야 함. 사람 포함 복수 종과 종 미상은 제외.
3. 원본 Gene Symbol 문자열을 사용하여 약물별 중복 제거. 별칭 또는 최신 명칭 변환은 하지 않음.
4. Reactome JSON은 moleculeType == Protein, databaseName == UniProt 조건으로 선택.
5. name 배열의 단일 대표 이름을 사용. geneName의 추가 이름 ALDM / HTT / SERT는 별도 유전자로 세지 않음.
6. 두 약물 교집합은 세 약물 공통 유전자도 포함. 두 약물에만 고유한 교집합이 아님.
7. 관계 문장, 작용 종류, 원문 References를 evidence CSV에 유지. References의 문헌 내용은 별도로 검증하지 않음.

## 검증된 결과

| 약물 | 선택한 CTD 행 | 고유 유전자 | Reactome 참고 목록과 공통 |
|---|---:|---:|---|
| Sertraline | 143 | 109 | MAOA, SLC6A4 (2개) |
| Tramadol | 21 | 9 | 없음 (0개) |
| Dextromethorphan | 59 | 15 | 없음 (0개) |

- Sertraline + Tramadol: CASP3, CYP2D6 (2개)
- Sertraline + Dextromethorphan: CYP2C19, CYP2D6, CYP3A4, KCNH2, TNF (5개)
- Tramadol + Dextromethorphan: CYP2D6 (1개)
- 세 약물 공통: CYP2D6 (1개)
- Reactome 대표 목록: ALDH2 / P05091, MAOA / P21397, SLC6A4 / P31645.

## 출처와 한계

- CTD 자료 출처는 data 폴더의 원본 CSV 세 개이며 파일명·해시는 source_manifest.csv에 기록.
- referenceEntities.json은 사용자가 Reactome 다운로드 자료로 제공한 로컬 파일.
- 사용자 제공 다운로드 경로 기록: https://reactome.org/ContentService/data/participants/R-HSA-380615/referenceEntities
- 위 URL에는 이번 실행에서 접속하지 않았음. JSON 내부에 R-HSA-380615가 없어 정확한 경로 소속을 내부 정보로 독립 검증하지 못함.
- Reactome 참고 목록은 경로 기전 검토용 정보이며 세로토닌 증후군의 직접 gene-disease 근거가 아님.
- 유전자 겹침은 병용 시 세로토닌 증후군, 독성 증가 또는 상승 독성을 입증하지 않음. 독성 위험 순위로 사용하지 말 것.
- CTD 행은 결합, 발현, 대사, 다른 물질이 관여한 복합 반응 등 다양한 관계. 모두 직접 표적 결합이나 유해 작용을 뜻하지 않음.
- Homo sapiens 표기는 종 정보이며 임상 환자 근거라는 뜻이 아님.
- 약물별 자료량과 연구 편향이 다름. 0개 겹침은 이번 자료·필터에서 미검출이라는 뜻이며 생물학적 관련성 부재가 아님.
- 유전자 식별자 최신화, 상호작용 방향별 분석, 질환 근거 검증, 통계적 유의성 검정, 용량·시간·노출 평가를 수행하지 않음.

## 생성 파일

| 파일 | 내용 |
|---|---|
| analyze.py | 재현용 코드 |
| drug_genes.csv | 약물별 고유 유전자와 원본 연결 |
| drug_gene_evidence.csv | 선택한 CTD 행의 상호작용·문헌·원본 위치 |
| drug_summary.csv | 약물별 행 수·유전자 수·Reactome 겹침 요약 |
| pairwise_shared_genes.csv | 약물 쌍별 공통 유전자 |
| three_drug_shared_genes.csv | 세 약물 공통 유전자 |
| reactome_proteins.csv | JSON에서 추출한 대표 단백질·유전자 |
| reactome_shared_genes.csv | 약물별 Reactome 공통 유전자; 0개 결과는 summary에 표시 |
| overlap_summary.csv | 모든 비교의 개수와 목록; 0개 비교 포함 |
| source_manifest.csv | 원본 경로·해시·분석 시각·출처 한계 |
| gene_counts.png | 약물별 고유 유전자 수 막대그래프 |
| common_gene_counts.png | 약물 간 및 Reactome과의 공통 유전자 수 막대그래프 |
| verification.json | 기대값 일치·CSV 재읽기·원본 무변경 검증 |
| README.md | 분석 기준·한계·실행 방법 |

## 재현 실행

프로젝트 최상위 data-mining-final에서 실행합니다. Python과 matplotlib가 필요합니다.
이번 실행은 설치된 환경만 사용했으며 패키지를 다운로드하지 않았습니다.

```powershell
python experiment/chemical_first_reactome_20261104_01/analyze.py --output-dir experiment/chemical_first_reactome_reproduction_01
```

기존 결과 파일이 하나라도 있으면 덮어쓰지 않고 종료합니다. 재실행할 때는 새 output-dir 이름을 사용하세요.
입력이 기존 기대값과 달라지면 오류로 중단하므로 원본 변경 여부와 기준을 먼저 검토해야 합니다.
