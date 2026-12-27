"""Strict, non-recursive release comparison. Standard library, Python 3.9+."""
import argparse
import hashlib
import json
from pathlib import Path, PureWindowsPath
import stat
import sys
import unicodedata
import zipfile

SUMS = "SHA256SUMS.txt"


def key(name):
    return unicodedata.normalize("NFC", name).casefold()


def portable(name):
    return (isinstance(name, str) and bool(name) and name == name.strip()
            and not name.endswith(".") and not PureWindowsPath(name).is_reserved()
            and not any(c in '<>:"/\\|?*' or ord(c)<32 for c in name))


def unique(names):
    if not all(portable(n) for n in names):
        raise ValueError("Invalid or nonportable filename")
    if len({key(n) for n in names}) != len(names):
        raise ValueError("Duplicate or case-insensitive filename collision")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as source:
        for data in iter(lambda: source.read(1024 * 1024), b""):
            h.update(data)
    return h.hexdigest()


def snapshot(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
        raise ValueError("Expected a regular file: " + path.name)
    if info.st_size == 0:
        raise ValueError("Empty: " + path.name)
    return info.st_size, info.st_mtime_ns, info.st_ino


def inspect_zip(path):
    with zipfile.ZipFile(path) as z:
        seen = set()
        # Include implicit folders even if the archive has no directory entries.
        paths = []
        total = 0
        for item in z.infolist():
            parts = item.filename.rstrip("/").split("/")
            normalized = key(item.filename.rstrip("/"))
            if (not all(portable(n) for n in parts) or normalized in seen
                    or stat.S_ISLNK(item.external_attr >> 16)):
                raise ValueError("Check ZIP paths, duplicates or links: " + path.name)
            paths.append((tuple(key(n) for n in parts),item.is_dir()))
            seen.add(normalized)
            total += item.file_size
            if total > 2**31 or len(seen)>50000:
                raise ValueError("ZIP exceeds inspection limits: " + path.name)
        paths.sort()
        # A file precedes its first descendant in component-wise order.
        for (prefix,is_dir),(following,_) in zip(paths,paths[1:]):
            if not is_dir and following[:len(prefix)]==prefix:
                raise ValueError("ZIP file/directory collision: "+path.name)
        if not total or z.testzip() is not None:
            raise ValueError("Empty or damaged ZIP: " + path.name)


def match_names(wanted, actual):
    if set(wanted)!=set(actual):
        raise ValueError("Missing %r, extra %r" %
                         (sorted(set(wanted)-set(actual)), sorted(set(actual)-set(wanted))))


def audit(folder, expected, write=False, release=None, tag=None):
    if not expected or folder.is_symlink() or not folder.is_dir():
        raise ValueError("Provide a regular release folder and expected filenames")
    unique([*expected,SUMS])
    manifest=folder/SUMS
    actual=[f.name for f in folder.iterdir()]
    unique(actual)
    match_names(expected,[f for f in actual if f!=SUMS])
    if write and (SUMS in actual or release is not None):
        raise ValueError("Cannot replace the manifest or write during remote checks")
    if (release is None)!=(tag is None):
        raise ValueError("Supply both release JSON and tag")
    records={}
    before={}
    for name in sorted(expected):
        path=folder/name
        before[name]=snapshot(path)
        if path.suffix.lower()==".zip":
            inspect_zip(path)
        records[name]=(before[name][0],digest(path))
    text="".join(f"{d}  {n}\n" for n,(_,d) in records.items())
    if SUMS in actual:
        before[SUMS]=snapshot(manifest)
        if before[SUMS][0]>4*1024*1024 or manifest.read_text(encoding="utf-8-sig")!=text:
            raise ValueError("Manifest mismatch (requires sorted filenames, two spaces, final newline)")
        records[SUMS]=(before[SUMS][0],digest(manifest))
    if release is not None:
        if not isinstance(release,dict) or release.get("tag_name")!=tag or release.get("draft") is not False:
            raise ValueError("Wrong tag or unpublished release")
        assets=release.get("assets")
        if not isinstance(assets,list) or not all(isinstance(a,dict) for a in assets):
            raise ValueError("Invalid release assets")
        names=[a.get("name") for a in assets]
        unique(names)
        match_names(records,names)
        for a in assets:
            n=a["name"]
            size,sha=records[n]
            if a.get("state")!="uploaded" or a.get("size")!=size:
                raise ValueError("State or size mismatch: "+n)
            if not a.get("digest"):
                raise ValueError("Missing remote digest: "+n)
            if a["digest"]!="sha256:"+sha:
                raise ValueError("Remote digest mismatch: "+n)
    match_names(actual,[f.name for f in folder.iterdir()])
    for n,fingerprint in before.items():
        if snapshot(folder/n)!=fingerprint:
            raise ValueError("Changed during inspection: "+n)
    if write:
        with manifest.open("x",encoding="utf-8",newline="\n") as out:
            out.write(text)
        records[SUMS]=(manifest.stat().st_size,digest(manifest))
    return records


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("--expect",required=True,nargs="+")
    p.add_argument("--write",action="store_true")
    p.add_argument("--release",type=Path)
    p.add_argument("--tag")
    a=p.parse_args()
    try:
        data=None
        if a.release:
            data=json.loads(a.release.read_text(encoding="utf-8-sig"))
            if not isinstance(data,dict):
                raise ValueError("Not a release document")
        files=audit(a.folder,a.expect,a.write,data,a.tag)
    except (ValueError,OSError,RuntimeError,zipfile.BadZipFile,EOFError) as e:
        print("CHECK FAILED:",str(e),file=sys.stderr)
        return 1
    print("MATCH", "release "+a.tag if a.release else "local only")
    for n,(size,h) in files.items():
        print(h, size, n)
    return 0


if __name__=="__main__":
    sys.exit(main())
