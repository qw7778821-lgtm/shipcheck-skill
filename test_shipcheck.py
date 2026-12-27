from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,main
from zipfile import ZipFile
from shipcheck import audit,SUMS

class ReleaseTests(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.names=["Mac.zip","Windows.exe"]
        self.exe=self.root/self.names[1]
        self.exe.write_bytes(b"fixture")
        with ZipFile(self.root/self.names[0],"w") as z:
            z.writestr("Mac.app/Contents/sample","test")

    def check(self,**kwargs):
        return audit(self.root,self.names,**kwargs)

    def remote(self):
        files=self.check(write=True)
        return dict(tag_name="v1",draft=False,assets=[dict(name=n,state="uploaded",size=s,digest="sha256:"+h) for n,(s,h) in files.items()])

    def test_local(self):
        self.assertEqual(len(self.check()),2)
        self.assertFalse((self.root/SUMS).exists())

    def test_protect(self):
        self.check(write=True)
        with self.assertRaises(ValueError):self.check(write=True)
        self.exe.write_bytes(b"newfile")
        with self.assertRaises(ValueError):self.check()

    def test_release(self):
        data=self.remote()
        self.assertEqual(len(self.check(release=data,tag="v1")),3)
        with self.assertRaises(ValueError):self.check(release=data,tag="v2")
        data["assets"][0]["digest"]=None
        with self.assertRaises(ValueError):self.check(release=data,tag="v1")

    def test_content_mismatch(self):
        data=self.remote()
        data["assets"][-1]["digest"]="sha256:"+"0"*64
        with self.assertRaises(ValueError):self.check(release=data,tag="v1")

    def test_unsafe_archive(self):
        with ZipFile(self.root/self.names[0],"a") as z:z.writestr("../outside","no")
        with self.assertRaises(ValueError):self.check()

    def test_extra(self):
        (self.root/"scratch.txt").write_text("private")
        with self.assertRaises(ValueError):self.check()

    def test_collision(self):
        with self.assertRaises(ValueError):audit(self.root,["mac.zip","Mac.zip"])

    def test_empty(self):
        self.exe.write_bytes(b"")
        with self.assertRaises(ValueError):self.check()

    def test_missing(self):
        self.exe.unlink()
        with self.assertRaises(ValueError):self.check()

    def test_file_is_also_folder(self):
        for names in [('Mac.app','mac.APP/file'),('mac.APP/file','Mac.app')]:
            with self.subTest(names=names):
                with ZipFile(self.root/self.names[0],'w') as z:
                    for name in names:
                        z.writestr(name,'test')
                with self.assertRaises(ValueError):
                    self.check(write=True)
                self.assertFalse((self.root/SUMS).exists())

    def test_normal_folder_after_child(self):
        with ZipFile(self.root/self.names[0],'w') as z:
            z.writestr('Mac.app/Contents/file','test')
            z.writestr('Mac.app/','')
        self.check()

if __name__=="__main__":main()
