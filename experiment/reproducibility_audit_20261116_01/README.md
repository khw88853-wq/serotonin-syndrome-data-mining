# Historical reproducibility audit records

These records document the completed offline audit of STRING and Cross-Database Linking. Six CSVs and three PNGs were identical, including SHA-256. STRING also reproduced using a raw-input project. Cross-Database Linking required two processed STRING CSVs and a previous CTD validation JSON. Reactome official evidence was not independently revalidated.

Local machine/user paths have been replaced by placeholders in these historical metadata copies. The original scripts and records remain preserved outside this submission copy. Duplicate rerun outputs, raw-only test projects, runtime guards, stderr dumps and the fixed-output legacy audit runner are intentionally excluded. Use the new top-level `reproduce.py` for a fresh, portable output-directory audit. Do not run historical recorded absolute commands.
