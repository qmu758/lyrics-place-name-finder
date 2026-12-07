import sys,csv,zipfile,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.core import connect,import_csv,normalize
ROOT=Path(__file__).resolve().parents[1]
def postal(db,path):
    # Japan Post KEN_ALL: municipality code, old postal code, postal code, kana prefecture/city/town, kanji prefecture/city/town
    seen=set()
    with zipfile.ZipFile(path) as z:
        with z.open(next(n for n in z.namelist() if n.lower().endswith('.csv'))) as f:
            for r in csv.reader(io.TextIOWrapper(f,encoding='cp932')):
                if len(r)<9: continue
                pref,city=r[6:8]; kana=normalize(r[4]); key=(pref,city,kana)
                if key in seen: continue
                seen.add(key)
                db.execute('INSERT OR IGNORE INTO places(name,reading,prefecture,municipality,category,status,source,verified) VALUES(?,?,?,?,?,?,?,?)',(city,kana,pref,city,'市区町村','現存','日本郵便 KEN_ALL',1))
    db.commit()
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('file'); p.add_argument('--postal',action='store_true'); a=p.parse_args()
    with connect(ROOT/'data/places.sqlite') as db:
        (postal if a.postal else import_csv)(db,a.file)
        print(db.execute('SELECT count(*) FROM places').fetchone()[0])
