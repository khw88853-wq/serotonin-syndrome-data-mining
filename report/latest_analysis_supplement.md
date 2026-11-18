# Cross-Database Evidence Update

*Supplement prepared by Codex from the verified project outputs dated November 16, 2026. The preceding 16 pages preserve the existing Solar Pro4 report and its previously substituted English figure. This supplement provides the current project results where the historical report describes earlier data availability.*

## Chemical First and Endpoint First

The historical report compares sertraline (D020280), tramadol (D014147), and dextromethorphan (D003915) with serotonin syndrome (MESH:D020230). Its Chemical First results remain supported. Exact CTD Chemical ID and Homo sapiens filtering yields 109, 9, and 15 unique gene symbols, respectively. CYP2D6 is the only gene shared across all three drugs. PubChem identifier records support compound identification. The packaged PubChem records are historical identifier transcriptions.

The Endpoint First chemical export contains 52 records: 46 marker/mechanism only, five therapeutic only, and one in both categories. Each of the three selected drugs is classified as marker/mechanism. In the order above, the CTD Reference Count values are 6, 3, and 1. The counts do not identify individual articles or establish effects of co-exposure.

The newer local Endpoint First gene export has 13,865 unique inferred gene symbols. Every Direct Evidence field is blank, and the export has no organism column. The four network candidates have CTD Inference Scores of 83.12 (CYP2D6), 59.73 (SLC6A4), 57.34 (MAOA), and 7.04 (ALDH2). Each score describes an inferred gene–disease relationship in this export. The export supports no direct causal conclusion about these genes. Overlap with Chemical First may reuse CTD source evidence.

## Clinical context

The main report supplies historical DailyMed label context for psychiatric and behavioral symptoms and individual variability. Agitation and other mental-status changes warrant separate consideration from the database links. Differences in metabolism and exposure are plausible context for variability. This project contains no patient-level exposure, genotype, symptom, or outcome measurements, so it cannot estimate individual risk, psychiatric adverse-event frequency, or the effect of combining the drugs.

*Sources: Solar Pro4 main report and its references; data/source provenance records; experiment/final_completion_20261111_01/final_results/validation.json; experiment/cross_database_linking_20261116_01/relation_evidence.csv. Historical DailyMed label text is archived as report/solar_pro4_evidence/S1.txt and S2.txt.*

---

# Candidate evidence matrix

The matrix keeps CTD curated chemical–gene records, inferred gene–disease links, Reactome pathway participation, and STRING functional associations distinguishable. The four candidates represent a focused comparison within the analysis scope.

![Evidence matrix](experiment/cross_database_linking_20261116_01/gene_evidence_matrix.png)

**Figure S1.** Matplotlib matrix from the cross-database analysis. Categories describe evidence types. A dash means the evidence type was absent from the selected inputs. CTD Inference Scores and STRING scores use separate scales and were not combined.

MAOA and SLC6A4 occur in the selected Chemical First, Reactome, and STRING evidence. ALDH2 joins the three-database comparison when the inferred CTD gene–disease link is considered. CYP2D6 connects all three drugs and occurs in the supplied STRING network. The selected Reactome reference set has no CYP2D6 entry. Identifier links use exact gene-symbol matches alongside available CTD gene, UniProt, and STRING identifiers. Protein isoform equivalence was not independently verified.

*Sources: experiment/cross_database_linking_20261116_01/gene_evidence_matrix.csv, identifier_links.csv, source_manifest.json, and verification.json.*

---

# Integrated network and Reactome provenance

The verified analysis groups 68 source-evidence rows into 18 typed links across nine nodes. It contains five CTD chemical–gene links, three CTD chemical–disease links, four inferred gene–disease links, three Reactome participation links, and three STRING functional associations.

![Integrated network](experiment/cross_database_linking_20261116_01/integrated_network.png)

**Figure S2.** Matplotlib network for the three drugs, four gene/protein candidates, serotonin syndrome, and one pathway. Links encode evidence categories. Layout and connectivity support no causal direction, synergy, or toxicity ranking.

The local Reactome referenceEntities.json includes MAOA (P21397), ALDH2 (P05091), and SLC6A4 (P31645) and omits the pathway ID. A prior official-web check associated those proteins with R-HSA-380615, Serotonin clearance from the synaptic cleft, through its reactions or complexes. The official Reactome API was not queried again for this analysis. The project record documents the earlier web check. An archived official response, release, and pathway revision are unavailable. Pathway participation supports a mechanistic context and does not establish a direct gene–disease link.

*Sources: experiment/cross_database_linking_20261116_01/network_edges.csv and reactome_verification_record.json; data/referenceEntities.json; Reactome pathway URL recorded by the project, https://reactome.org/content/detail/R-HSA-380615.*

---

# STRING evidence and reproducibility

The local human STRING TSV contains three functional associations: SLC6A4–MAOA (0.938), ALDH2–MAOA (0.969), and MAOA–CYP2D6 (0.961). The analysis checked the human species ID (9606), identifiers, and edge records against the TSV. The reported minimum score was 700 with zero added nodes. The exact STRING release and original retrieval time are unavailable. Functional association alone cannot establish direct physical binding or disease causality.

![STRING network](experiment/string_network_20261116_01/string_network.png)

**Figure S3.** Matplotlib rendering of the three associations from the local STRING export. Edge values are STRING combined scores.

## Offline reproduction

Run `python -B reproduce.py --output-dir experiment/reproduced_new` from the submission root in the pinned Windows environment. The offline run reproduced all five analysis stages and matched 28 CSV contents and 12 PNG files. Cross-Database Linking reads three shipped artifacts in addition to its raw and reference inputs: STRING interactions.csv, STRING proteins.csv, and the earlier CTD validation.json under final_results. The run demonstrates reference-assisted computational reproducibility. Historical data acquisition and independent Reactome verification remain outside its scope.

*Sources: data/string_9606_score700_20261116_01/network_raw.tsv; experiment/string_network_20261116_01/interactions.csv, proteins.csv, and verification.json; validation/reproduction_validation.json. No database or model API was called during this submission update.*
