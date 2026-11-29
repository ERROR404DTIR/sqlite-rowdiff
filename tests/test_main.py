import sqlite3, tempfile, unittest
from pathlib import Path
from main import compare
class DiffTests(unittest.TestCase):
    def make_db(self,path,rows):
        c=sqlite3.connect(path); c.execute('create table items(id integer primary key, name text)'); c.executemany('insert into items values(?,?)',rows); c.commit(); c.close()
    def test_added_removed_changed(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a.db'; b=Path(d)/'b.db'; self.make_db(a,[(1,'old'),(2,'gone')]); self.make_db(b,[(1,'new'),(3,'added')])
            r=compare(a,b,'items'); self.assertEqual(len(r['added']),1); self.assertEqual(len(r['removed']),1); self.assertEqual(len(r['changed']),1)
    def test_no_pk_requires_key(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a.db'; b=Path(d)/'b.db'
            for p in (a,b):
                c=sqlite3.connect(p); c.execute('create table t(v text)'); c.commit(); c.close()
            with self.assertRaises(ValueError): compare(a,b,'t')
if __name__=='__main__': unittest.main()
