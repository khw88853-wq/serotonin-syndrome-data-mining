# Input provenance

The filenames identify the exact local inputs in this repository. The analysis-specific source manifests under `experiment/` record their SHA-256 hashes and evidence roles.

| Input | Recorded source and selection |
| --- | --- |
| `CTD_D020280_ixns_20261103222612.csv`, `CTD_D014147_ixns_20261103223143.csv`, `CTD_D003915_ixns_20261103223247.csv` | Comparative Toxicogenomics Database (CTD) chemical–gene exports for sertraline, tramadol, and dextromethorphan. Chemical First uses the exact chemical ID and `Homo sapiens` organism field. |
| `CTD_D020230_chemicals_20261103232907.csv` | CTD chemical–disease export for serotonin syndrome (MESH:D020230). |
| `CTD_D020230_genes_20261110223909.csv` | CTD gene–disease export for MESH:D020230. The selected export contains inferred links, blank Direct Evidence fields, and no organism column. |
| `pubchem_page_index_reference_20261104_a83f.csv`, `serotonin_syndrome_identifier_reference_20261104_a83f.csv` | Historical identifier references. The compound record transcribes PubChem page identifiers. |
| `referenceEntities.json` | Local Reactome reference-entity JSON. The recorded pathway association with R-HSA-380615 is documented in `experiment/cross_database_linking_20261116_01/reactome_verification_record.json`. The JSON itself omits the pathway ID. |
| `Participating Molecules [R-HSA-112311].tsv` | Historical Reactome comparison file. The latest cross-database analysis uses the R-HSA-380615 record above. |
| `string_9606_score700_20261116_01/network_raw.tsv` | User-supplied STRING functional export for human species 9606. User-recorded settings specify score 700 and zero added nodes. |

Exact CTD download links, original retrieval times, database releases, and applicable redistribution terms were not captured with the local exports. Filename timestamps do not establish retrieval times. See the packaged experiment provenance and report references for the source details that were recorded.
