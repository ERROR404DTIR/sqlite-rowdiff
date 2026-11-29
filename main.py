import argparse, csv, json, sqlite3, sys
from pathlib import Path

def connect_readonly(path): return sqlite3.connect(f'file:{Path(path).resolve()}?mode=ro',uri=True)
def tables(conn): return {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
def table_info(conn,table): return list(conn.execute(f'PRAGMA table_info("{table.replace(chr(34),chr(34)*2)}")'))
def rows_by_key(conn,table,key):
    cols=[r[1] for r in table_info(conn,table)]
    if key not in cols: raise ValueError(f'Key column {key!r} is not present in {table}.')
    q='SELECT * FROM "'+table.replace('"','""')+'"'
    result={}
    for row in conn.execute(q):
        item=dict(zip(cols,row)); k=item[key]
        if k in result: raise ValueError(f'Duplicate key {k!r} in {table}.')
        result[k]=item
    return cols,result

def compare(db_a,db_b,table,key=None):
    a=connect_readonly(db_a); b=connect_readonly(db_b)
    try:
        if table not in tables(a) or table not in tables(b): raise ValueError(f'Table {table!r} must exist in both databases.')
        ia,ra=rows_by_key(a,table,key) if key else (None,None)
        ib,rb=rows_by_key(b,table,key) if key else (None,None)
        if key is None:
            info=table_info(a,table); pk=[r[1] for r in info if r[5]>0]
            if not pk: raise ValueError('Table has no primary key; pass --key explicitly.')
            if len(pk)>1: raise ValueError('Composite primary keys are not supported; pass a single --key.')
            key=pk[0]; ia,ra=rows_by_key(a,table,key); ib,rb=rows_by_key(b,table,key)
        if ia!=ib: raise ValueError('Column sets differ; compare schemas first.')
        added=[rb[k] for k in sorted(rb.keys()-ra.keys(),key=str)]; removed=[ra[k] for k in sorted(ra.keys()-rb.keys(),key=str)]
        changed=[]
        for k in sorted(ra.keys() & rb.keys(),key=str):
            diffs={c:{'before':ra[k][c],'after':rb[k][c]} for c in ia if ra[k][c]!=rb[k][c]}
            if diffs: changed.append({'key':k,'changes':diffs})
        return {'table':table,'key':key,'added':added,'removed':removed,'changed':changed}
    finally: a.close(); b.close()

def main(argv=None):
    ap=argparse.ArgumentParser(description='Read-only row-level comparison for two SQLite databases.')
    ap.add_argument('before',nargs='?'); ap.add_argument('after',nargs='?'); ap.add_argument('--table'); ap.add_argument('--key'); ap.add_argument('--json',action='store_true'); ap.add_argument('--self-test',action='store_true')
    a=ap.parse_args(argv)
    if a.self_test:
        import unittest; r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests')); return 0 if r.wasSuccessful() else 1
    if not a.before or not a.after or not a.table: ap.error('provide BEFORE AFTER and --table')
    try: result=compare(a.before,a.after,a.table,a.key)
    except (OSError,sqlite3.Error,ValueError) as e: print(f'error: {e}',file=sys.stderr); return 2
    if a.json: print(json.dumps(result,indent=2,default=str))
    else: print(f"{a.table}: +{len(result['added'])} added, -{len(result['removed'])} removed, ~{len(result['changed'])} changed")
    return 0
if __name__=='__main__': raise SystemExit(main())
