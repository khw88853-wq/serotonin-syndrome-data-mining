# STRING 네 단백질 네트워크 검증 및 그림

## 입력과 실제 검증 결과

원본: `data/string_9606_score700_20261116_01/network_raw.tsv`

절대 위치: `ORIGINAL_PROJECT\data\string_9606_score700_20261116_01\network_raw.tsv`

파일 크기 399바이트, 탭 구분, 헤더 13개 열, 데이터 3행이다. 원본은 ASCII 문자로만 구성되어 UTF-8로 읽을 수 있다. 전체 행 중복, 방향을 뒤집은 연결 중복, 결측값은 없다. 모든 행의 ncbiTaxonId는 9606이고 STRING ID의 종 접두사도 9606이다. 모든 점수 열은 0~1 범위이며, 세 결합 점수는 모두 0.700 이상이다. 예상한 연결·점수와 다르면 코드가 오류를 내며 가짜 연결로 채우지 않는다.

| 원본 연결 | STRING combined score | 0~1000 환산 |
|---|---:|---:|
| SLC6A4–MAOA | 0.938 | 938 |
| ALDH2–MAOA | 0.969 | 969 |
| MAOA–CYP2D6 | 0.961 | 961 |

| 단백질 | TSV에 실제 기록된 STRING ID |
|---|---|
| MAOA | 9606.ENSP00000340684 |
| ALDH2 | 9606.ENSP00000261733 |
| SLC6A4 | 9606.ENSP00000261707 |
| CYP2D6 | 9606.ENSP00000496150 |

위 ID는 이 TSV의 연결에서 추출했다. 별도의 새 ID 매핑 API 호출을 수행한 것은 아니다.

원본 SHA-256:

`49ca26108028d1fb4c9034e0ead0874d43f6c9b1a86afda432aa32520c449f43`

## 근거 채널

`interactions.csv`에는 원본 13개 열을 모두 보존하고 0~1000 환산 점수와 원본 행 번호만 추가했다. `score`는 combined score이며 채널 점수를 단순 합산해 재계산하지 않았다.

| 채널 | 의미 |
|---|---|
| nscore | 유전자 이웃 관계 |
| fscore | 유전자 융합 |
| pscore | 계통학적 공출현 |
| ascore | 공동 발현 |
| escore | 실험 근거 |
| dscore | 데이터베이스 근거 |
| tscore | 텍스트 마이닝 |

SLC6A4–MAOA의 escore/dscore는 0이며 tscore는 0.937이다. ALDH2–MAOA는 escore 0.046, dscore 0.919, tscore 0.618이고, MAOA–CYP2D6는 각각 0.045, 0.900, 0.626이다. 이 값들은 이번 반환의 채널 점수이지 문헌 개수나 독성 크기가 아니다. 점수 0을 근거가 전 세계에 없다는 뜻으로 해석하지 않는다. 개별 논문이나 직접 결합 실험을 새로 검토하지 않았다.

## 그림과 해석 제한

`string_network.png`는 matplotlib으로 만든 영어 그림이다. 네 단백질, 원본의 세 무방향 연결, combined score를 표시했다. 연결 두께와 노드 크기는 모두 동일하다. 위치는 가독성을 위한 고정 배치이며 생물학적 거리·분자 구조·위험도를 뜻하지 않는다. MAOA가 중앙에 보이는 것은 이 네 단백질과 점수 기준으로 제한된 반환 네트워크에서의 연결 모양이다. 이를 전체 생물학적 네트워크의 핵심 독성 유전자라는 결론으로 확장하지 않는다.

기능적 연관성은 직접 물리적 결합, 세로토닌 증후군의 직접 gene–disease 근거, 약물 병용 상승 독성 또는 임상 위험 순위를 입증하지 않는다. 그리지 않은 다른 쌍은 이 파일에서 반환되지 않았다는 뜻이지 생물학적으로 무관하다는 뜻이 아니다. STRING 문서: https://string-db.org/help/api/

## 출처와 확보 범위

사용자가 Windows 일반 CMD에서 공식 STRING API를 통해 다운로드한 파일로 제공했다. 이전에 안내한 요청 URL은 다음과 같다.

`https://string-db.org/api/tsv/network?identifiers=MAOA%0DALDH2%0DSLC6A4%0DCYP2D6&species=9606&required_score=700&add_nodes=0&network_type=functional`

species=9606, required_score=700, add_nodes=0, network_type=functional은 사용자·다운로드 명령 기록이다. 종·이름·관측 노드·점수는 파일 내용과 직접 대조했다. TSV에는 정확한 다운로드 시각, STRING 릴리스 버전, 원래 URL 및 HTTP 헤더가 없으므로 이 정보는 독립적으로 확인하지 못했다. 파일명 날짜를 검증된 조회 시각으로 간주하지 않는다. `source_manifest.json`에 이를 구분했다. 이 분석은 인터넷이나 API를 사용하지 않았다.

## 생성 파일

- `analyze.py`: 원본 검증, CSV 저장, 그림 생성 및 해시 검사를 하는 재현 코드.
- `interactions.csv`: 검증된 세 연결과 원본 근거 채널 점수.
- `proteins.csv`: 관측된 네 STRING ID와 이 네트워크 안에서의 연결 수.
- `string_network.png`: 유전자 이름과 점수가 있는 네트워크 그림, 300dpi.
- `source_manifest.json`: 입력 경로·원본 해시·출처·조회 조건과 한계.
- `verification.json`: 실제 실행의 검증 결과와 출력 해시.
- `original_files_sha256.json`: 실행 전 기존 프로젝트 파일의 SHA-256 목록.
- `requirements.txt`: 분석에 필요한 외부 Python 패키지.
- `README.md`: 현재 문서.

## 재현 방법

프로젝트 최상위에서 실행한다. 이 코드의 외부 의존성은 matplotlib뿐이며, CSV·검증·그림을 모두 원본 파일에서 만든다.

```powershell
python -m pip install -r experiment/string_network_20261116_01/requirements.txt
python -B experiment/string_network_20261116_01/analyze.py --output-dir experiment/string_network_reproduce_new
```

재현 결과 폴더 이름은 새 이름을 사용한다. 기존 결과가 있으면 덮어쓰지 않고 중단한다. 기본 입력은 지정된 원본 TSV이며 필요하면 `--input`으로 명시할 수 있다. 검증에 성공한 뒤에만 분석 결과를 쓴다. 그래프 레이아웃은 고정되어 있지만 Python·matplotlib 버전이 달라지면 PNG 바이트가 달라질 수 있으므로, 연결·점수·CSV를 우선 비교한다. 실행 환경 버전은 `verification.json`에 기록된다.

기존 data/experiment/skill/report 파일은 변경하지 않는다. 최종 보고서는 수정하지 않았으며, 이 결과는 보고서에 아직 반영되지 않았다.
