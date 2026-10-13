# Preparing the New GitHub Repository

Suggested repository name: `ri-is-not-rsi`. No repository has been created, and no URL in this package is presented as already live.

## Before Public Upload

Confirm the author details listed in `AUTHOR_FINALIZATION.md`, approve the manuscript and AI disclosure, and choose the code/data/manuscript licenses. Check redistribution rights for retained third-party passages, benchmark metadata and raw provider responses. The pattern scan found no matches for the credential patterns tested; that is not a complete privacy or legal clearance.

Run `python3 tools/verify_package.py` and `python3 tools/verify_results.py` before uploading. Use the final checksums and PDF from this package, not an older manuscript in the original archive.

## Upload the Compact Git Tree

Create an empty repository under the appropriate organization. From this extracted package:

```bash
git init
git add .
git status --short
# Inspect the staged paths before committing; no raw archive or credentials should appear.
git commit -m "Add manuscript, research code, results and reproducibility records"
git branch -M main
# Set the remote to the URL of the repository that you actually created, then push.
```

Do not stage the complete historical archive or raw `calls.jsonl` / `evals.jsonl` files. The compact tree retains small corpora, lineage records, summaries and scientific code. The archive belongs in a release, not in Git history. No Git LFS configuration is needed for this split.

## Attach the Full Execution Snapshot to a Release

Create a release for the source v8 artifact and attach:

- `ri_is_not_rsi_artifacts.tar.xz` (100,794,896 bytes; original content preserved);
- the supplied `SHA256SUMS` and `RELEASE_NOTES.md`.

Current GitHub guidance warns above 50 MiB and blocks ordinary Git files above 100 MiB; browser uploads are limited to 25 MiB. Release assets may be up to 2 GiB each. The full archive is below the release-asset limit, while some raw files exceed the ordinary Git limit. Do not upload the archive by adding it to the repository files tab.

Official sources, checked 13 October 2026:
https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github
https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases

## After the Repository Is Live

Add the actual repository and release URLs to the README, `CITATION.cff` and `paper/metadata.json`. Replace Appendix G.3's accompanying-package wording with an accurate repository availability statement. Do not state that all artifacts are publicly available until the release and its access conditions have been checked. Rebuild the PDF and update its release checksum after that change.

Keep old versions and checksums as release history. A Git tag or checksum is a version commitment, not independent evidence that an experiment was pre-registered before execution.
