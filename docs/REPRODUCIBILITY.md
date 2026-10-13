# Reproducibility: Three Different Operations

## 1. Package and Summary Checks

```bash
python3 tools/verify_package.py
python3 tools/verify_results.py
```

These checks use Python 3.10 or later and its standard library. The recorded reconstruction was run with Python 3.13.5. They verify file integrity and selected relationships among stored results. They do not call a model, run a generated program or authenticate historical provider records.

## 2. Reconstruct Recorded Analyses

The compact package includes the lineage/run records needed by the supplied Pilot 1 and Pilot 3 extension analyses:

```bash
python3 tools/reconstruct_records.py --pilots 1 3
```

Pilot 2 requires evaluation logs from the separately distributed complete archive:

```bash
python3 tools/extract_records.py /path/to/ri_is_not_rsi_artifacts.tar.xz --out /path/to/ri-rsi-records
python3 tools/reconstruct_records.py --archive-root /path/to/ri-rsi-records
```

The extractor verifies the archive checksum before reading it, refuses unsafe paths and skips symbolic links. By default it extracts data records, not the generated candidate source. The reconstruction tool copies the selected original analysis programs into temporary directories, disables network and child-process operations for those inspected entry points, and compares the reconstructed JSON with the retained summary at numeric tolerance 1e-10 relative / 1e-12 absolute. It writes a report and the reconstructed output under `_work/reconstruction`. It does not overwrite supplied records.

The selected entry points are `pilot/analyze.py`, `pilot3/analyze3_ext.py` and `pilot_rsi/analyze_ext.py`. Their bootstrap procedures and seeds are the supplied ones. Other analyses, the literature classifications and the complete experimental pipeline are outside the scope of these three commands. See `results/validation/` for the exact commands and outcomes actually checked during this revision.

## 3. Re-Execute the Experiments

Full experimental re-execution is a separate, higher-trust operation. Read the original protocols before using any `run*.py`, `loop*.py`, `harness*.py`, or meta-improvement entry point. They can initiate paid API calls and execute generated source. They retain historical model names, paths, assumptions and request conventions; this package does not promise that mutable hosted endpoints will accept the same requests or produce identical outputs today.

The recorded solver is CaDiCaL 3.0.1 at commit `c60730422e758ef1cebe7aeddf2dda31c996bf04`; the checker is drat-trim at commit `2e3b2dc0ecf938addbd779d42877b6ed69d9a985`. Source and binaries for those third-party tools are not in the supplied archive. Install them separately and check their upstream licenses. Historical references point to `pilot/src/`, with `pilot3/src` and `pilot_rsi/src` links in the original tree. The safe extractor does not recreate these links automatically.

The language-model protocols record Claude Haiku 5.5 and Claude Opus 5, with corresponding request identifiers retained in the call logs. The Linux harness assumes process/network isolation, an unprivileged execution user, resource limits and paths including `/opt/p3sbx`. Credential-file references are historical and no credential file is supplied. Replace credential loading with a secure local configuration and independently inspect the isolation setup before any new execution. Do not put credentials or `.hdr` files into Git.

A solver exit code is not the same as a certificate accepted against the original formula. Likewise, re-computing a bootstrap interval from recorded verdicts is not a new independent proof check. The supplied runtime and cost records describe the historical experiment, not a current price or performance estimate.
