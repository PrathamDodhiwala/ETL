
import csv, sqlite3, random, json
from pathlib import Path
from collections import Counter

def load(path, db):
    counts=Counter()
    with open(path) as f, db:
        reader=csv.DictReader(f)
        if set(reader.fieldnames or []) != {'id','amount','version'}: raise ValueError('schema mismatch')
        for row in reader:
            counts['read']+=1
            try:
                key=int(row['id']); amount=float(row['amount']); version=int(row['version'])
                if key<0 or not 0<=amount<=100000 or version<1: raise ValueError('range')
            except ValueError:
                counts['rejected']+=1
                db.execute('insert or ignore into quarantine values (?)',(json.dumps(row),)); continue
            cur=db.execute('insert into facts values (?,?,?) on conflict(id) do update set amount=excluded.amount,version=excluded.version where excluded.version>facts.version',(key,amount,version))
            counts['changed' if cur.rowcount else 'unchanged']+=1
    assert counts['read']==counts['changed']+counts['unchanged']+counts['rejected']
    return dict(counts)

def main():
    rng=random.Random(42); db=sqlite3.connect('warehouse.db')
    db.executescript('drop table if exists facts; drop table if exists quarantine; create table facts(id integer primary key,amount real,version integer); create table quarantine(payload text primary key);')
    for batch in (1,2):
        p=Path(f'batch{batch}.csv')
        with p.open('w',newline='') as f:
            w=csv.writer(f); w.writerow(['id','amount','version'])
            for i in range(5000): w.writerow([i if batch==1 else i+2500, -1 if i%100==0 else rng.randrange(100,9000),batch])
            for i in range(100): w.writerow([i,100,batch])
        print('batch',batch,load(p,db))
    before=db.execute('select count(*),sum(amount) from facts').fetchone()
    print('replay',load('batch2.csv',db)); assert before==db.execute('select count(*),sum(amount) from facts').fetchone()
    print('warehouse rows and amount:',before); print('quarantine rows:',db.execute('select count(*) from quarantine').fetchone()[0]); print('PASS: replay and reconciliation')
if __name__=='__main__': main()
