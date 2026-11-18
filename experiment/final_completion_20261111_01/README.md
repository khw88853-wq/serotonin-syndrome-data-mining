# Additional CTD endpoint-gene comparison

This packaged stage reads the five CTD exports and the local Reactome reference JSON. It compares gene sets against the shipped Chemical First drug_genes.csv. Run the complete packaged workflow with `python -B reproduce.py --output-dir experiment/reproduced_new` from the repository root. Never overwrite the shipped reference results.

The 13,865 endpoint genes are inferred records, not directly established serotonin-syndrome genes. This export has no organism column. See the top-level README and the source/validation JSON files for provenance limits. This package intentionally excludes historical API callers and report-generation scripts.
