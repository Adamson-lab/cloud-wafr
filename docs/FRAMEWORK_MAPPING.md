# Framework mapping policy

* Mappings live in `src/wafr/catalog.py` as data, one reference per cloud per control.
* AWS references use the question IDs of the current AWS Well-Architected Framework (for example SEC08, REL09).
* Azure references use Azure Well-Architected recommendation codes (for example SE:07) where known.
* GCP references name the Architecture Framework pillar and topic; Azure sustainability points to its
  sustainable-workloads guidance because Azure's core pillars do not include sustainability.
* **Frameworks are revised.** Before an audit, have the CCoE verify every reference against the current published
  versions and bump the catalog. A reference mismatch is a documentation defect, not a scoring change.
* Compliance tags (NIST, PCI DSS, ISO, DORA, FFIEC, SOX) are indicative aids for GRC mapping only.
