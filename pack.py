from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from shipcheck import audit

root=Path(__file__).resolve().parent
out=root/"dist"
out.mkdir(exist_ok=True)
name="shipcheck-skill.zip"
with ZipFile(out/name,"x") as z:
    for f in ["SKILL.md","shipcheck.py","LICENSE"]:
        entry=ZipInfo("shipcheck/"+f,(2026,12,27,0,0,0))
        entry.create_system=3
        entry.external_attr=0o100644<<16
        z.writestr(entry,(root/f).read_bytes().replace(b"\r\n",b"\n"),compress_type=ZIP_DEFLATED)
print(audit(out,[name],write=True))
