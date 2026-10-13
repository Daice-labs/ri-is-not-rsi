#!/usr/bin/env python3
"""Verify and safely extract the recorded-data subset of the original v8 archive.

This intentionally skips generated source, symbolic links, binaries and stopped-pilot
material. The full original archive remains the authoritative historical snapshot.
"""
from __future__ import annotations
import argparse,hashlib,json,shutil,tarfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[1]
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('archive',type=Path);ap.add_argument('--out',type=Path,required=True);ns=ap.parse_args()
    expected=json.loads((ROOT/'provenance/archive_release.json').read_text())
    if not ns.archive.is_file():ap.error('Archive file not found.')
    if ns.archive.stat().st_size!=expected['bytes'] or sha(ns.archive)!=expected['sha256']:ap.error('Archive size or SHA-256 does not match the recorded v8 release.')
    out=ns.out.resolve()
    if out.exists() and any(out.iterdir()):ap.error('--out must be an empty directory; existing data will not be overwritten.')
    out.mkdir(parents=True,exist_ok=True);seen=set();saved=[];skipped_links=[]
    with tarfile.open(ns.archive,'r|xz') as tf:
        for member in tf:
            path=PurePosixPath(member.name)
            if path.is_absolute() or '..' in path.parts or '\\' in member.name:raise ValueError('Unsafe archive path: '+member.name)
            if member.issym() or member.islnk():skipped_links.append(member.name);continue
            if not member.isfile():continue
            if member.name in seen:raise ValueError('Duplicate archive member: '+member.name)
            seen.add(member.name)
            if path.parts[0] not in {'pilot','pilot3','pilot_rsi','article'}:continue
            if any(x.startswith('dry') or x in {'programs','improvers','tmp','calib'} for x in path.parts):continue
            if path.suffix not in {'.json','.jsonl','.csv','.cnf'}:continue
            destination=out.joinpath(*path.parts)
            if not destination.resolve().is_relative_to(out):raise ValueError('Path leaves destination: '+member.name)
            destination.parent.mkdir(parents=True,exist_ok=True)
            h=hashlib.sha256();n=0
            reader=tf.extractfile(member)
            if reader is None:raise ValueError('Unreadable member: '+member.name)
            with reader, destination.open('xb') as f:
                for block in iter(lambda:reader.read(1024*1024),b''):
                    f.write(block);h.update(block);n+=len(block)
            if n!=member.size:raise ValueError('Truncated member: '+member.name)
            saved.append({'path':str(path),'bytes':n,'sha256':h.hexdigest()})
    report={'source_archive_sha256':expected['sha256'],'files':len(saved),'bytes':sum(x['bytes'] for x in saved),'skipped_links':skipped_links,'members':saved}
    (out/'EXTRACTION_MANIFEST.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'Verified archive; extracted {report["files"]} data files ({report["bytes"]:,} bytes). No generated source executed.')
    return 0
if __name__=='__main__':raise SystemExit(main())
