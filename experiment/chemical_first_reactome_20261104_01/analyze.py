"""Reproduce the local CTD/Reactome gene-set comparison without overwriting files."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import os
from pathlib import Path
import platform
import tempfile
from datetime import datetime, timezone


SPECS = [
    ("Sertraline", "D020280", "CTD_D020280_ixns_20261103222612.csv"),
    ("Tramadol", "D014147", "CTD_D014147_ixns_20261103223143.csv"),
    ("Dextromethorphan", "D003915", "CTD_D003915_ixns_20261103223247.csv"),
]
DOWNLOAD_URL = "https://reactome.org/ContentService/data/participants/R-HSA-380615/referenceEntities"
OUTPUTS = [
    "drug_genes.csv", "drug_gene_evidence.csv", "drug_summary.csv",
    "pairwise_shared_genes.csv", "three_drug_shared_genes.csv",
    "reactome_proteins.csv", "reactome_shared_genes.csv", "overlap_summary.csv",
    "source_manifest.csv", "gene_counts.png", "common_gene_counts.png",
    "verification.json", "README.md",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path, columns, rows):
    # Exclusive creation: existing files are never replaced.
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    project = args.project_root.resolve()
    experiment = (project / "experiment").resolve()
    out = args.output_dir.resolve()
    require(out.is_relative_to(experiment), "Output directory must stay inside experiment.")
    require(not any((out / name).exists() for name in OUTPUTS),
            "An output already exists. Choose a NEW --output-dir; overwriting is prohibited.")

    paths = [project / "data" / filename for _, _, filename in SPECS]
    paths.append(project / "data" / "referenceEntities.json")
    require(all(p.is_file() and not p.is_symlink() for p in paths), "Missing or symlink input.")
    before = {p: digest(p) for p in paths}
    raw_ctd = {p: p.read_bytes() for p in paths[:3]}
    reference = json.loads(paths[-1].read_text(encoding="utf-8-sig"))
    require(isinstance(reference, list), "Reactome JSON must be a list.")
    protein_rows = []
    for record in reference:
        if record.get("moleculeType") == "Protein" and record.get("databaseName") == "UniProt":
            names = record.get("name", [])
            require(isinstance(names, list) and len(names) == 1,
                    "Ambiguous representative protein name; manual review required.")
            protein_rows.append({
                "uniprot_id": record["identifier"], "gene_symbol": names[0],
                "gene_name_strings": "|".join(record.get("geneName", [])),
                "molecule_type": record["moleculeType"], "database_name": record["databaseName"],
                "source_file": "data/referenceEntities.json",
                "download_url_record": DOWNLOAD_URL, "pathway_id_verified_in_json": False,
            })
    protein_rows.sort(key=lambda r: (r["gene_symbol"], r["uniprot_id"]))
    reactome_genes = {r["gene_symbol"] for r in protein_rows}
    require(reactome_genes == {"ALDH2", "MAOA", "SLC6A4"}, "Unexpected Reactome representative set.")
    require("R-HSA-380615" not in json.dumps(reference), "Pathway metadata changed; review README.")

    genes, selected, unique_rows, evidence, summary = {}, {}, [], [], []
    expected_counts = {"Sertraline": 109, "Tramadol": 9, "Dextromethorphan": 15}
    expected_rows = {"Sertraline": 143, "Tramadol": 21, "Dextromethorphan": 59}
    for drug, cid, filename in SPECS:
        path = project / "data" / filename
        reader = csv.DictReader(io.StringIO(raw_ctd[path].decode("utf-8-sig"), newline=""))
        required = {"Chemical ID", "Gene Symbol", "Gene ID", "Interaction", "Interaction Actions", "References", "Organisms"}
        require(required.issubset(reader.fieldnames or []), "Missing required CTD columns.")
        all_rows = list(reader)
        require(all(None not in row and all(v is not None for v in row.values()) for row in all_rows),
                "Malformed CTD row width.")
        hits = [(i, row) for i, row in enumerate(all_rows, start=2)
                if row["Chemical ID"] == cid and row["Organisms"] == "Homo sapiens"]
        require(all(r["Gene Symbol"] and r["Gene Symbol"] == r["Gene Symbol"].strip() for _, r in hits),
                "Missing or whitespace-padded gene symbol.")
        selected[drug] = len(hits)
        genes[drug] = {r["Gene Symbol"] for _, r in hits}
        require(len(genes[drug]) == expected_counts[drug], f"Gene-count mismatch: {drug}")
        require(len(hits) == expected_rows[drug], f"Selected-row mismatch: {drug}")
        for gene in sorted(genes[drug]):
            gene_hits = [r for _, r in hits if r["Gene Symbol"] == gene]
            unique_rows.append({
                "drug": drug, "chemical_id": cid, "gene_symbol": gene,
                "gene_ids": "|".join(sorted({r["Gene ID"] for r in gene_hits})),
                "organisms": "Homo sapiens", "selected_interaction_rows": len(gene_hits),
                "source_file": "data/" + filename,
            })
        for row_number, r in hits:
            evidence.append({
                "drug": drug, "chemical_id": cid, "gene_symbol": r["Gene Symbol"],
                "gene_id": r["Gene ID"], "organisms": r["Organisms"],
                "interaction": r["Interaction"], "interaction_actions": r["Interaction Actions"],
                "references_as_reported": r["References"], "source_file": "data/" + filename,
                "source_csv_record_number": row_number,
            })
        overlap = sorted(genes[drug] & reactome_genes)
        summary.append({
            "drug": drug, "chemical_id": cid, "input_rows": len(all_rows),
            "selected_rows": len(hits), "unique_gene_count": len(genes[drug]),
            "reactome_overlap_count": len(overlap), "reactome_overlap_genes": "|".join(overlap),
        })

    pair_rows, overlap_summary = [], []
    for a, b in itertools.combinations(genes, 2):
        overlap = sorted(genes[a] & genes[b])
        pair_rows.extend({"drug_a": a, "drug_b": b, "gene_symbol": g} for g in overlap)
        overlap_summary.append({"comparison_type": "drug_pair", "comparison": f"{a} + {b}",
                                "shared_gene_count": len(overlap), "shared_genes": "|".join(overlap)})
    three = sorted(set.intersection(*genes.values()))
    require(three == ["CYP2D6"], "Three-drug intersection does not equal CYP2D6.")
    overlap_summary.append({"comparison_type": "three_drugs", "comparison": "All three drugs",
                            "shared_gene_count": len(three), "shared_genes": "|".join(three)})
    reactome_shared = []
    for drug in genes:
        overlap = sorted(genes[drug] & reactome_genes)
        reactome_shared.extend({"drug": drug, "gene_symbol": g} for g in overlap)
        overlap_summary.append({"comparison_type": "reactome_reference", "comparison": f"{drug} + Reactome reference",
                                "shared_gene_count": len(overlap), "shared_genes": "|".join(overlap)})
    require([r["reactome_overlap_genes"] for r in summary] == ["MAOA|SLC6A4", "", ""],
            "Unexpected Reactome overlap.")

    out.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).isoformat()
    tables = {
        "drug_genes.csv": (["drug", "chemical_id", "gene_symbol", "gene_ids", "organisms", "selected_interaction_rows", "source_file"], unique_rows),
        "drug_gene_evidence.csv": (["drug", "chemical_id", "gene_symbol", "gene_id", "organisms", "interaction", "interaction_actions", "references_as_reported", "source_file", "source_csv_record_number"], evidence),
        "drug_summary.csv": (list(summary[0]), summary),
        "pairwise_shared_genes.csv": (["drug_a", "drug_b", "gene_symbol"], pair_rows),
        "three_drug_shared_genes.csv": (["gene_symbol"], [{"gene_symbol": g} for g in three]),
        "reactome_proteins.csv": (list(protein_rows[0]), protein_rows),
        "reactome_shared_genes.csv": (["drug", "gene_symbol"], reactome_shared),
        "overlap_summary.csv": (list(overlap_summary[0]), overlap_summary),
        "source_manifest.csv": (["source_file", "bytes", "sha256", "run_time_utc", "download_url_record", "pathway_id_verified_in_json"], [
            {"source_file": p.relative_to(project).as_posix(), "bytes": p.stat().st_size,
             "sha256": before[p], "run_time_utc": timestamp,
             "download_url_record": DOWNLOAD_URL if p.suffix == ".json" else "",
             "pathway_id_verified_in_json": False if p.suffix == ".json" else "not_applicable"}
            for p in paths]),
    }
    # Keep Matplotlib's incidental cache inside this output folder, then remove it.
    with tempfile.TemporaryDirectory(prefix=".matplotlib_cache_", dir=out) as cache:
        os.environ["MPLCONFIGDIR"] = cache
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.ticker import MaxNLocator

        with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 11,
                             "axes.spines.top": False, "axes.spines.right": False}):
            fig, ax = plt.subplots(figsize=(9, 5))
            bars = ax.bar(list(genes), [len(g) for g in genes.values()],
                          color=["#0072B2", "#E69F00", "#009E73"], edgecolor="#333333", linewidth=0.6)
            ax.bar_label(bars, padding=4)
            ax.set(title="Unique CTD gene symbols by drug", ylabel="Unique gene symbols", ylim=(0, 125))
            ax.yaxis.set_major_locator(MaxNLocator(integer=True))
            ax.grid(axis="y", alpha=0.2); ax.set_axisbelow(True)
            fig.subplots_adjust(bottom=0.24, top=0.86, left=0.10, right=0.97)
            fig.text(0.5, 0.07, "Exact Chemical ID; Organisms = Homo sapiens only.\nRecord counts are not toxicity estimates.", ha="center", fontsize=10)
            with (out / "gene_counts.png").open("xb") as stream:
                fig.savefig(stream, format="png", dpi=300)
            plt.close(fig)

            fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
            groups = [overlap_summary[:4], overlap_summary[4:]]
            labels = [["Sertraline + Tramadol", "Sertraline + Dextromethorphan", "Tramadol + Dextromethorphan", "All three drugs"], list(genes)]
            for ax, group, names, title in zip(axes, groups, labels,
                    ["Shared genes between drugs", "Shared with Reactome reference (3 genes)"]):
                bars = ax.barh(names, [r["shared_gene_count"] for r in group], color="#0072B2", edgecolor="#333333", linewidth=0.6)
                ax.bar_label(bars, padding=4)
                ax.invert_yaxis(); ax.set_xlim(0, 6); ax.set_xlabel("Shared gene symbols"); ax.set_title(title, fontsize=11)
                ax.xaxis.set_major_locator(MaxNLocator(integer=True))
                ax.grid(axis="x", alpha=0.2); ax.set_axisbelow(True)
            fig.subplots_adjust(left=0.22, right=0.96, bottom=0.25, top=0.85, wspace=0.85)
            fig.text(0.5, 0.07, "Pairwise counts include CYP2D6 shared by all three drugs.\nOverlap does not establish serotonin syndrome or combination toxicity.", ha="center", fontsize=10)
            with (out / "common_gene_counts.png").open("xb") as stream:
                fig.savefig(stream, format="png", dpi=300)
            plt.close(fig)
        mpl_version = matplotlib.__version__

    for filename, (columns, rows) in tables.items():
        write_csv(out / filename, columns, rows)
    reread_counts = {}
    for filename, (columns, rows) in tables.items():
        with (out / filename).open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream); actual = list(reader)
            require(reader.fieldnames == columns and len(actual) == len(rows), "CSV round-trip check failed.")
            reread_counts[filename] = len(actual)
    require(all(digest(p) == before[p] for p in paths), "Source content changed during analysis.")
    for filename in ["gene_counts.png", "common_gene_counts.png"]:
        require((out / filename).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), "Invalid PNG signature.")

    verification = {
        "run_time_utc": timestamp, "python_version": platform.python_version(),
        "matplotlib_version": mpl_version, "expected_unique_gene_counts": expected_counts,
        "observed_unique_gene_counts": {k: len(v) for k, v in genes.items()},
        "selected_ctd_row_counts": selected, "three_drug_shared_genes": three,
        "reactome_representative_genes": sorted(reactome_genes),
        "csv_data_row_counts": reread_counts, "input_hashes_unchanged": True,
        "checks_passed": True,
        "output_sha256": {name: digest(out / name) for name in tables.keys() | {"gene_counts.png", "common_gene_counts.png"}},
    }
    with (out / "verification.json").open("x", encoding="utf-8") as stream:
        json.dump(verification, stream, ensure_ascii=False, indent=2)
        stream.write("\n")

    readme = f"""# CTD Chemical First와 Reactome 참고 목록 비교

이 폴더는 로컬 원본 네 파일로 재현한 기술적 유전자 집합 비교 결과입니다. 최종 영문 보고서가 아닙니다.

## 실행 기록

- 실행 시각(UTC): {timestamp}
- Python: {platform.python_version()}; matplotlib: {mpl_version}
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
- 사용자 제공 다운로드 경로 기록: {DOWNLOAD_URL}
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
"""
    with (out / "README.md").open("x", encoding="utf-8") as stream:
        stream.write(readme)
    print(json.dumps(verification, ensure_ascii=False, indent=2))
    print("OUTPUT_DIRECTORY", out)
    print("FILES", json.dumps(sorted(p.name for p in out.iterdir() if p.is_file())))


if __name__ == "__main__":
    main()
