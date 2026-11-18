# CTD・Reactome・STRING 교차 데이터베이스 연결

## 범위와 실제 결과

세 약물, 네 후보 유전자/단백질, 세로토닌 증후군, Reactome R-HSA-380615를 대상으로 한 제한된 근거 연결이다. 전체 CTD/Reactome/STRING 데이터베이스의 완전한 네트워크가 아니다. 그림에는 9개 노드와 관계 유형별로 묶은 18개 연결이 있다: CTD 약물–유전자 5, 약물–질환 3, 추론 질환–유전자 4, Reactome 경로 참여 3, STRING 연관성 3. 여러 CTD 원본 행을 하나의 선으로 묶었지만 relation_evidence.csv에는 각 행의 근거를 보존했다.

Chemical First는 약물별 Chemical ID 정확 일치 및 Organisms = Homo sapiens 정확 일치로 필터링했다. 고유 유전자 수 109/9/15를 기존 검증 결과와 대조했다. 네 후보 중 Sertraline에는 CYP2D6/MAOA/SLC6A4, Tramadol과 Dextromethorphan에는 CYP2D6만 있다. ALDH2는 이 세 약물의 선택된 사람 상호작용 자료에 없다.

Endpoint First는 MESH:D020230에서 출발한다. 세 약물의 chemical–disease Direct Evidence는 모두 marker/mechanism이고 Reference Count는 6/3/1이다. 이는 약물–질환 관계의 직접 근거 분류이며 유전자–질환이나 병용 독성의 직접 증거가 아니다. 네 유전자의 gene–disease Direct Evidence는 모두 공란이고 추론 점수만 있다: CYP2D6 83.12, SLC6A4 59.73, MAOA 57.34, ALDH2 7.04. Endpoint 원본에는 종 컬럼이 없다.

STRING 연결은 원본 TSV와 interactions.csv/proteins.csv를 대조했다: SLC6A4–MAOA 0.938, ALDH2–MAOA 0.969, MAOA–CYP2D6 0.961. 인간 종 ID와 단백질 ID도 일치한다. 다른 연결을 추가하지 않았다. STRING 근거 채널은 relation_evidence.csv의 raw_source_record_json에 원문대로 보존했다.

## 직접 근거와 추론의 구분

- C: CTD의 문헌 기반 약물–유전자 기록. 대사, 발현, 결합, 변이 반응 등이 섞여 있으므로 모두 직접 결합으로 분류하지 않는다.
- Direct C-D: CTD chemical–disease 자료의 marker/mechanism. direct는 이 관계 유형에만 적용한다.
- I: CTD inferred gene–disease. 직접 질환 유전자로 취급하지 않는다.
- P*: Reactome 경로 참여. 아래 출처 한계를 동반한다.
- S: STRING 기능적 연관성. 직접 물리적 결합이나 질환 인과관계로 바꾸지 않는다.

근거 매트릭스의 색은 종류를 나타내며 강도나 위험 순위가 아니다. 대시(-)는 선택된 기록에서 확인되지 않았다는 뜻이며 전 세계적 부재를 뜻하지 않는다. CTD 추론 점수와 STRING 점수는 다른 열로 유지하며 합산하지 않는다. 전체 데이터베이스에 대한 중심성, 통계 검정 또는 경로 풍부도 분석은 수행하지 않았다.

## Reactome 출처와 검증 한계

로컬 referenceEntities.json은 MAOA(P21397), ALDH2(P05091), SLC6A4(P31645)를 포함하지만 경로 ID가 없다. 앞선 대화(2026-11-16)에서 공식 Reactome 웹페이지를 실제 열어 R-HSA-380615의 이름, 사람 종, 세 단백질의 하위 반응/복합체를 통한 참여를 확인했다. 이번 실행은 그 검증 사실을 reactome_verification_record.json에 기록한 것이며, 원본 HTTP/API 응답을 새로 수집한 것이 아니다. 별도 로컬 공식 페이지 스냅샷·Reactome 릴리스·경로 개정 버전은 없다. P* 표시는 이 출처 차이를 드러낸다.

공식 경로: https://reactome.org/content/detail/R-HSA-380615

- MAOA: 반응 R-HSA-141186, 단백질 R-HSA-141183, MAOA:FAD 복합체. 하위 R-HSA-380612를 통해 참여.
- ALDH2: 반응 R-HSA-380608, 단백질 R-HSA-71718, ALDH2 사량체. 하위 R-HSA-380612를 통해 참여.
- SLC6A4: 반응 R-HSA-444008, 단백질 R-HSA-444015. 세로토닌 수송 반응에 참여.

이 확인은 기존 JSON의 원래 다운로드 경로나 정확한 릴리스를 소급 증명하지 않는다. CYP2D6가 이 작은 Reactome 집합에 없다는 사실을 모든 Reactome 경로에서 없다는 뜻으로 확대하지 않는다.

## 식별자 연결과 해석

Gene Symbol 대표 이름을 정확히 대조하고 CTD Gene ID, 로컬 Reactome UniProt ID, STRING ID를 별도로 저장했다. 공식 식별자 변환 API를 새로 실행하지 않았으며 단백질 아이소폼의 완전한 동등성을 입증하지 않았다. CYP2D6의 UniProt ID는 현재 사용한 로컬 Reactome 파일에 없으므로 빈칸이다.

Chemical First+Reactome+STRING의 엄격한 공통 후보는 MAOA/SLC6A4이다. CTD의 질환–유전자 추론까지 포함하면 ALDH2도 세 데이터베이스 연결에 포함된다. CYP2D6는 세 약물을 연결하지만 선택된 Reactome 경로 집합에는 없다. 동일 CTD 기록이나 다른 데이터베이스 근거가 재사용될 수 있으므로 세 데이터베이스의 존재를 세 번의 독립 검증으로 주장하지 않는다. 혼합 독성·상승효과·질환 인과관계·위험 순위는 입증되지 않았다.

## 실행 방법

프로젝트 최상위에서 실행한다. 출력은 기존 파일이 없는 새로운 하위 폴더여야 한다.

```powershell
python -m pip install -r experiment/cross_database_linking_20261116_01/requirements.txt
python -B experiment/cross_database_linking_20261116_01/analyze.py --output-dir experiment/cross_database_reproduce_new
```

인터넷·API·비밀키가 필요 없다. 입력과 기존 프로젝트 파일의 SHA-256을 확인한다. 출력이 이미 있으면 덮어쓰지 않고 중단한다. Python 및 matplotlib 버전은 verification.json에 기록한다. 그림 위치는 설명용 고정 배치이고 모든 선은 인과 방향이 없는 근거 연결이다. 노드 배치, 선 굵기 또는 점수에서 병용 독성을 추정하지 않는다.

## 파일

gene_evidence_matrix.csv/png: 유전자별 근거 연결표와 범주형 그림.
relation_evidence.csv: 원본 행별 관계, 서로 다른 점수 열, 출처와 한계, 원본 행 JSON.
network_edges.csv: 그림의 18개 관계 및 원본 근거 행 ID.
identifier_links.csv: 식별자 연결과 연결 방식.
integrated_network.png: 통합 근거 네트워크.
reactome_verification_record.json: 이전 공식 웹 검증의 사실 기록(원본 응답 아님).
source_manifest.json: 입력 파일·SHA-256·출처 상태.
verification.json / original_files_sha256.json: 실제 검증 및 기존 파일 보존 기록.
analyze.py / README.md / requirements.txt: 코드, 설명, 의존성.

이번 작업에서는 API 호출, GitHub 업로드, 최종 보고서 작성·수정을 하지 않았다.
