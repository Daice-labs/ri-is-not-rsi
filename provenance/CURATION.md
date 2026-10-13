# Curation Boundary

`source_file_map.json` records every copied v8 file and its checksum. Scientific code and result snapshots were copied without changing their bytes. Historical directory names are preserved under `research/`.

The compact Git tree omits raw call/evaluation logs, generated program/improver directories, dry-run data, the stopped `pilot2` precursor, most editing scripts, obsolete manuscript builds and operating logs. They remain in the untouched full v8 release archive. No omitted run is silently reclassified as completed. `results_two` is retained as a lineage/provenance record but not added to the merged `results_rsi` experimental counts.

The rewritten manuscript sources and newly authored packaging tools are separate from those copied scientific files. Their hashes are in `repository_manifest.json`. Original archive checksums and recorded protocol commitments identify bytes; they do not establish chronology beyond the supporting records, independent preregistration or research validity.
