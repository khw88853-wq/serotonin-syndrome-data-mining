# Three drugs and serotonin syndrome

Final data-mining project. [Submit this 20-page English PDF](report/final/data_mining_final_submission.pdf). Pages 1–16 preserve the Solar Pro4 main text, references, and the English figure used in the previous preserved edition. Pages 17–20 are the [Codex supplement](report/final/latest_analysis_supplement.pdf) covering the verified November 16 results. The [historical report index](report/README.md) documents earlier versions.

## Repository contents

| Path | Contents |
| --- | --- |
| `data/` | Local source exports, PubChem identifier reference records, and provenance |
| `experiment/` | Analysis code, reference data products, plots, and historical audits |
| `skill/` | Historical report instructions and local assignment checklist |
| `report/` | Final PDF, separate supplement, preserved main PDF, supplement source and builder |
| `validation/` | [Assignment audit](validation/assignment_audit.md), new offline test results, and inherited preparation records labeled `prior_` |
| `reproduce.py` | Offline analysis runner |

## Reproduce the analysis

Tested on Windows with Python 3.14.7. Install the pinned dependencies ahead of the offline run. The historical Endpoint First figure stage uses the Windows Malgun Gothic system font (`C:/Windows/Fonts/malgun.ttf`).

```powershell
python -m pip install -r requirements.txt
python -B reproduce.py --output-dir experiment/reproduced_new
```

Choose a fresh output directory for each run. The Endpoint First stage writes to its own `reproduced_*` subfolder. The runner blocks networking in the analysis subprocesses and compares ordered CSV content and figure pixels against the packaged reference results. The submission check ran all five stages in a separate copy, with reads from the original workspace blocked. The [result](validation/reproduction_validation.json) records 28 matching CSVs and 12 matching PNGs.

The five stages cover Chemical First, Endpoint First chemical–disease, CTD inferred gene comparison, STRING, and Cross-Database Linking. Cross-Database Linking reads the shipped STRING `interactions.csv` and `proteins.csv` and `experiment/final_completion_20261111_01/final_results/validation.json`. Earlier stages also consume shipped analysis outputs. This run establishes reference-assisted computational reproduction. The official Reactome API was not queried again. Historical acquisition and independent Reactome verification remain outside the run.

To rebuild the included PDFs into a new directory, install the report dependency and run:

```powershell
python -m pip install -r report/requirements-report.txt
python -B report/build_final_pdf.py --output-dir report/rebuilt_final
```

## Evidence boundaries

CTD Inference Scores describe inferred gene–disease links. STRING combined scores describe functional associations. Reactome pathway participation provides pathway context with provenance documented in the supplement. The analysis cannot establish disease causality, direct physical binding, drug synergy, or patient-level risk. The CTD export release and retrieval details, STRING release, and official local Reactome response remain unavailable where indicated in the input records.
