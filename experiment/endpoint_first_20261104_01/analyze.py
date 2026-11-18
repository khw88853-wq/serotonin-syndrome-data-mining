"""세로토닌 증후군 chemical-disease 기반 Endpoint First 분석. 원본 및 기존 결과 덮어쓰기 금지."""

import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import tempfile
from datetime import datetime, timezone

TARGETS = [
    ("Sertraline", "D020280", "CTD_D020280_ixns_20261103222612.csv"),
    ("Tramadol", "D014147", "CTD_D014147_ixns_20261103223143.csv"),
    ("Dextromethorphan", "D003915", "CTD_D003915_ixns_20261103223247.csv"),
]
DISEASE_ID = "MESH:D020230"
CLASSES = ["marker/mechanism만", "therapeutic만", "두 분류 모두"]
EXPECTED_COUNTS = {"Sertraline": 109, "Tramadol": 9, "Dextromethorphan": 15}
RELATION = "질환-화학물질과 화학물질-유전자 관계를 Chemical ID로 연결"
CANDIDATE_LABEL = "간접적인 기전 검토 후보"
DOWNLOAD_URL = "https://reactome.org/ContentService/data/participants/R-HSA-380615/referenceEntities"
TABLE_NAMES = [
    "endpoint_chemicals.csv", "evidence_classification.csv", "target_drug_disease_evidence.csv",
    "indirect_mechanism_candidates.csv", "chemical_first_endpoint_comparison.csv",
    "reactome_reference_proteins.csv", "target_reactome_overlap.csv", "input_manifest.csv",
]
PNG_NAMES = ["drug_gene_counts.png", "disease_evidence_counts.png"]
GENERATED_NAMES = TABLE_NAMES + PNG_NAMES + ["README.md", "verification.json"]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    reader = csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig"), newline=""))
    rows = list(reader)
    check(all(None not in row and all(value is not None for value in row.values()) for row in rows),
          f"CSV 열 개수 오류: {path.name}")
    return reader.fieldnames, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    root = args.project_root.resolve()
    run_root = (root / "experiment" / "endpoint_first_20261104_01").resolve()
    out = args.output_dir.resolve()
    check(out.is_relative_to(run_root), "출력은 새 Endpoint First 실험 폴더 안에만 허용됩니다.")
    check(not any((out / n).exists() for n in GENERATED_NAMES), "기존 결과가 있습니다. 새 output-dir을 사용하세요.")
    prior = root / "experiment" / "chemical_first_reactome_20261104_01"
    data_paths = [root / "data" / "CTD_D020230_chemicals_20261103232907.csv"]
    data_paths += [root / "data" / f for _, _, f in TARGETS]
    data_paths += [root / "data" / "referenceEntities.json"]
    # 비교 입력뿐 아니라 기존 Chemical First 결과 폴더의 모든 파일을 보호합니다.
    protected = sorted(data_paths + [p for p in prior.rglob("*") if p.is_file()])
    check(all(p.is_file() and not p.is_symlink() for p in protected), "입력 파일 누락 또는 심볼릭 링크")
    initial_hashes = {p: sha(p) for p in protected}

    endpoint_columns, endpoint = read_csv(data_paths[0])
    expected_columns = ["Chemical Name", "Chemical ID", "CAS RN", "Disease Name", "Disease ID",
                        "Direct Evidence", "Inference Network", "Inference Score", "Reference Count"]
    check(endpoint_columns == expected_columns, "질환 CSV 구조가 바뀌었습니다.")
    check(len(endpoint) == 52 and all(r["Disease ID"] == DISEASE_ID for r in endpoint), "질환/행 수 불일치")
    check(len({r["Chemical ID"] for r in endpoint}) == 52, "화학물질 ID 중복")
    classified = []
    for row in endpoint:
        tokens = set(row["Direct Evidence"].split("|"))
        check(tokens <= {"marker/mechanism", "therapeutic"} and bool(tokens), "알 수 없는 근거 분류")
        label = CLASSES[2] if len(tokens) == 2 else CLASSES[0] if "marker/mechanism" in tokens else CLASSES[1]
        check(row["Reference Count"].isdigit(), "문헌 수가 숫자가 아닙니다.")
        check(not row["Inference Network"] and not row["Inference Score"], "추론 정보가 추가되었습니다. 기준 검토 필요")
        classified.append({**row, "evidence_class": label, "relationship_type": "chemical-disease",
                           "reference_identifier_status": "문헌 수만 있음; PMID 없음"})
    actual_classes = {c: sum(r["evidence_class"] == c for r in classified) for c in CLASSES}
    check(list(actual_classes.values()) == [46, 5, 1], "근거 분류 46/5/1 불일치")
    class_rows = [{"evidence_class": c, "unique_chemical_count": actual_classes[c],
                   "counting_rule": "서로 배타적인 분류; Chemical ID 기준"} for c in CLASSES]

    _, old_gene_rows = read_csv(prior / "drug_genes.csv")
    _, old_summary = read_csv(prior / "drug_summary.csv")
    _, old_manifest = read_csv(prior / "source_manifest.csv")
    for row in old_manifest:
        p = root / row["source_file"]
        check(p in initial_hashes and initial_hashes[p] == row["sha256"], "기존 Chemical First 입력 해시와 불일치")
    target_evidence, candidates, comparisons, gene_sets = [], [], [], {}
    for drug, cid, filename in TARGETS:
        matches = [r for r in classified if r["Chemical ID"] == cid]
        check(len(matches) == 1 and matches[0]["Chemical Name"] == drug, "대상 약물 ID/이름 불일치")
        relation = matches[0]
        check(relation["Direct Evidence"] == "marker/mechanism", "대상 약물 근거 분류 변경")
        expected_ref = {"Sertraline": 6, "Tramadol": 3, "Dextromethorphan": 1}[drug]
        check(int(relation["Reference Count"]) == expected_ref, "문헌 수 변경")
        target_evidence.append({
            "drug": drug, "chemical_id": cid, "disease_id": DISEASE_ID,
            "direct_evidence": relation["Direct Evidence"], "reference_count": expected_ref,
            "references_or_pmids": "", "reference_status": "원본에 문헌 수만 있음",
            "relationship_type": "chemical-disease",
        })
        _, source_rows = read_csv(root / "data" / filename)
        selected = [r for r in source_rows if r["Chemical ID"] == cid and r["Organisms"] == "Homo sapiens"]
        genes = {r["Gene Symbol"] for r in selected}
        check(all(genes) and len(genes) == EXPECTED_COUNTS[drug], "약물별 고유 유전자 수 불일치")
        previous_genes = {r["gene_symbol"] for r in old_gene_rows if r["chemical_id"] == cid}
        check(genes == previous_genes, "기존 Chemical First 유전자 집합과 불일치")
        old = [r for r in old_summary if r["chemical_id"] == cid]
        check(len(old) == 1 and int(old[0]["unique_gene_count"]) == len(genes)
              and int(old[0]["selected_rows"]) == len(selected), "기존 요약 수치 불일치")
        gene_sets[drug] = genes
        for gene in sorted(genes):
            gene_rows = [r for r in selected if r["Gene Symbol"] == gene]
            candidates.append({
                "disease_id": DISEASE_ID, "drug": drug, "chemical_id": cid,
                "gene_symbol": gene, "gene_ids": "|".join(sorted({r["Gene ID"] for r in gene_rows})),
                "chemical_gene_organisms": "Homo sapiens", "chemical_disease_evidence": relation["Direct Evidence"],
                "chemical_disease_reference_count": expected_ref,
                "candidate_label": CANDIDATE_LABEL, "joined_relationships": RELATION,
                "is_direct_gene_disease_evidence": False, "is_independent_validation": False,
                "chemical_gene_source_file": "data/" + filename,
                "chemical_disease_source_file": "data/" + data_paths[0].name,
            })
        comparisons.append({
            "drug": drug, "chemical_id": cid,
            "chemical_first_selected_rows": len(selected), "chemical_first_unique_genes": len(genes),
            "endpoint_start_disease": DISEASE_ID, "endpoint_direct_evidence": relation["Direct Evidence"],
            "endpoint_reference_count": expected_ref, "indirect_candidate_gene_count": len(genes),
            "matches_existing_chemical_first": True, "joined_relationships": RELATION,
            "is_direct_gene_disease_evidence": False, "is_independent_validation": False,
        })
    common = sorted(set.intersection(*gene_sets.values()))
    check(common == ["CYP2D6"], "세 약물 교집합 불일치")

    reference = json.loads(data_paths[-1].read_text(encoding="utf-8-sig"))
    reactome = []
    for record in reference:
        if record.get("moleculeType") == "Protein" and record.get("databaseName") == "UniProt":
            check(len(record.get("name", [])) == 1, "대표 이름 모호")
            reactome.append({"gene_symbol": record["name"][0], "uniprot_id": record["identifier"],
                "evidence_role": "경로 기전 참고; 직접 질환 유전자 근거 아님",
                "download_url_record": DOWNLOAD_URL, "pathway_id_verified_in_json": False})
    reactome.sort(key=lambda r: r["gene_symbol"])
    rg = {r["gene_symbol"] for r in reactome}
    check(rg == {"MAOA", "ALDH2", "SLC6A4"}, "Reactome 참고 목록 불일치")
    check("R-HSA-380615" not in json.dumps(reference), "경로 메타데이터 변경")
    overlaps = [{"drug": drug, "gene_symbol": gene, "evidence_role": "간접 후보와 경로 참고 목록의 겹침",
                 "is_direct_gene_disease_evidence": False}
                for drug, genes in gene_sets.items() for gene in sorted(genes & rg)]
    manifest = [{"input_file": p.relative_to(root).as_posix(), "bytes": p.stat().st_size,
                 "sha256": initial_hashes[p], "role": "원본 데이터" if p in data_paths else "기존 Chemical First 결과"}
                for p in protected]
    tables = {
        "endpoint_chemicals.csv": (list(classified[0]), classified),
        "evidence_classification.csv": (list(class_rows[0]), class_rows),
        "target_drug_disease_evidence.csv": (list(target_evidence[0]), target_evidence),
        "indirect_mechanism_candidates.csv": (list(candidates[0]), candidates),
        "chemical_first_endpoint_comparison.csv": (list(comparisons[0]), comparisons),
        "reactome_reference_proteins.csv": (list(reactome[0]), reactome),
        "target_reactome_overlap.csv": (list(overlaps[0]), overlaps),
        "input_manifest.csv": (list(manifest[0]), manifest),
    }
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".matplotlib_", dir=out) as cache:
        os.environ["MPLCONFIGDIR"] = cache
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib import font_manager
        from matplotlib.ticker import MaxNLocator
        font_path = Path("C:/Windows/Fonts/malgun.ttf")
        check(font_path.is_file(), "한글 글꼴 malgun.ttf를 찾을 수 없습니다.")
        font_manager.fontManager.addfont(str(font_path))
        font_name = font_manager.FontProperties(fname=str(font_path)).get_name()
        with plt.rc_context({"font.family": font_name, "axes.unicode_minus": False,
                             "font.size": 11, "axes.spines.top": False, "axes.spines.right": False}):
            plots = [
                ("drug_gene_counts.png", list(gene_sets), [len(g) for g in gene_sets.values()],
                 "약물별 Chemical First 고유 유전자 수", "고유 유전자 수",
                 "정확한 Chemical ID + Homo sapiens 단독 행 기준\n질환 관계와 연결된 유전자는 간접적인 기전 검토 후보이며 직접 질환 근거가 아닙니다."),
                ("disease_evidence_counts.png", CLASSES, list(actual_classes.values()),
                 "세로토닌 증후군 관련 화학물질의 직접 근거 분류", "고유 화학물질 수",
                 "출발 질환: Serotonin Syndrome (MESH:D020230), 화학물질 52개\n세 범주는 서로 배타적이며, 문헌 수나 분류는 위험 순위를 뜻하지 않습니다."),
            ]
            for filename, labels, values, title, ylabel, caption in plots:
                fig, ax = plt.subplots(figsize=(10, 6))
                bars = ax.bar(labels, values, color=["#0072B2", "#E69F00", "#009E73"], edgecolor="#333333", linewidth=0.6)
                ax.bar_label(bars, padding=5)
                ax.set(title=title, ylabel=ylabel, ylim=(0, max(values) * 1.18))
                ax.yaxis.set_major_locator(MaxNLocator(integer=True)); ax.grid(axis="y", alpha=0.2);ax.set_axisbelow(True)
                fig.subplots_adjust(left=0.12, right=0.97, top=0.85, bottom=0.26)
                fig.text(0.5, 0.07, caption, ha="center", fontsize=10)
                with (out / filename).open("xb") as f: fig.savefig(f, format="png", dpi=300)
                plt.close(fig)
        mpl_version = matplotlib.__version__
    for name, (columns, records) in tables.items():
        with (out / name).open("x", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns);writer.writeheader();writer.writerows(records)
        actual_columns, actual_rows = read_csv(out / name)
        check(actual_columns == columns and len(actual_rows) == len(records), "출력 CSV 재읽기 검증 실패")
    check(all(sha(p) == h for p, h in initial_hashes.items()), "입력 또는 기존 결과가 변경되었습니다.")
    verification = {
        "run_time_utc": datetime.now(timezone.utc).isoformat(), "python_version": platform.python_version(),
        "matplotlib_version": mpl_version, "disease_start": DISEASE_ID,
        "unique_chemicals": len(endpoint), "exclusive_evidence_class_counts": actual_classes,
        "gene_counts": {d: len(g) for d, g in gene_sets.items()}, "common_genes": common,
        "reference_counts": {r["drug"]: r["reference_count"] for r in target_evidence},
        "csv_data_rows": {n: len(records) for n, (_, records) in tables.items()},
        "protected_input_file_count": len(protected), "all_input_sha256_unchanged": True,
        "existing_chemical_first_sets_match": True, "all_checks_passed": True,
        "curated_gene_disease_zero_status": "사용자가 CTD 화면에서 0개로 확인했다고 보고; 이 CSV로 재검증하지 않음",
        "direct_gene_disease_list_generated": False, "independent_biological_validation": False,
        "output_sha256": {n: sha(out / n) for n in TABLE_NAMES + PNG_NAMES},
    }
    with (out / "verification.json").open("x", encoding="utf-8") as f:
        json.dump(verification, f, ensure_ascii=False, indent=2);f.write("\n")
    readme = f"""# Endpoint First 첫 번째 실험: 세로토닌 증후군에서 출발한 화학물질 관계 분석

## 목적과 출발점

출발 질환은 Serotonin Syndrome, MESH:D020230입니다. 질환 관련 화학물질을 찾은 뒤 기존 Chemical First의 약물-유전자 자료와 Chemical ID로 연결합니다.
이번 분석은 chemical-disease 기반이며 gene-disease 직접 근거 분석이 아닙니다. 최종 영문 보고서는 작성하지 않습니다.

## 입력과 원본 보호

입력 데이터 5개와 기존 Chemical First 폴더의 모든 파일을 읽기 전용으로 사용합니다. input_manifest.csv에 상대 경로, 바이트 수, SHA-256, 역할을 기록합니다.
실행 전후 {len(protected)}개 입력/기존 결과 파일의 해시가 동일함을 확인했습니다. 네트워크 연결 및 다운로드는 하지 않았습니다.
CSV는 UTF-8 BOM과 쉼표 구분입니다. 출력 파일이 있으면 덮어쓰지 않고 중단합니다.

## 분류 및 연결 기준

- Disease ID가 MESH:D020230인 52행, 고유 Chemical ID 52개인지 검증합니다.
- Direct Evidence를 |로 분리하여 marker/mechanism만 46개, therapeutic만 5개, 두 분류 모두 1개인지 검증합니다.
- 두 분류 모두인 화학물질은 Methysergide / D008784입니다. 포함 집계로는 marker/mechanism 47개, therapeutic 6개입니다.
- 대상 약물의 이름과 ID가 모두 일치해야 합니다: Sertraline / D020280, Tramadol / D014147, Dextromethorphan / D003915.
- CTD chemical-gene에서는 정확한 Chemical ID 및 Organisms == Homo sapiens 조건만 사용합니다. 종 미상과 복수 종은 제외합니다.
- 원본 Gene Symbol을 그대로 비교하며 별칭/최신 유전자명 변환은 하지 않습니다.
- 기존 drug_genes.csv의 유전자 집합과 새 계산이 정확히 같은지, 기존 source_manifest.csv의 원본 해시와 현재 파일 해시가 같은지도 검증합니다.
- 연결한 관계: {RELATION}. 연결된 유전자의 분류는 모두 '{CANDIDATE_LABEL}'입니다.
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
- 사용자 제공 다운로드 경로 기록: {DOWNLOAD_URL}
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
실행 환경: Python {platform.python_version()}, matplotlib {mpl_version}. 모든 PNG는 한글 설명, 300 DPI, 0 시작 축과 실제 개수 라벨을 사용합니다.
재실행 결과의 비교는 별도 reexecution_validation.json을 참고하세요. 재실행 자체가 독립 질환 근거 검증을 의미하지 않습니다.
"""
    with (out / "README.md").open("x", encoding="utf-8") as f:f.write(readme)
    print(json.dumps({k:v for k,v in verification.items() if k != "output_sha256"},ensure_ascii=False,indent=2))
    print("저장 위치:",out)


if __name__ == "__main__":
    main()
