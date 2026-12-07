import unicodedata as u
import sqlite3,csv
from collections import deque
from difflib import SequenceMatcher
from pathlib import Path

def normalize(s):
    return ''.join(chr(ord(c)-96) if 'ァ'<=c<='ヶ' else c for c in u.normalize('NFKC',s) if c.isalnum() or c=='ー')

def reading(text):
    from sudachipy import dictionary, tokenizer
    t=dictionary.Dictionary().create()
    out=[]; spans=[]
    for m in t.tokenize(text,tokenizer.Tokenizer.SplitMode.C):
        r=m.reading_form() if not m.is_oov() else m.surface()
        if m.part_of_speech()[0]=='助詞': r={'は':'わ','へ':'え','を':'お'}.get(m.surface(),r)
        r=normalize(r)
        out.append(r); spans.extend([(m.begin(),m.end())]*len(r))
    return ''.join(out),spans

def remap(old,new,spans):
    result=[]
    for tag,a,b,c,d in SequenceMatcher(None,old,new,autojunk=False).get_opcodes():
        if tag=='equal': result.extend(spans[a:b])
        elif d>c:
            region=spans[a:b] or spans[max(0,a-1):max(1,a)]
            result.extend([(region[0][0],region[-1][1]) if region else (0,0)]*(d-c))
    return result

FIELDS='name reading prefecture municipality category status latitude longitude source verified'.split()
def connect(path):
    db=sqlite3.connect(path)
    db.execute('CREATE TABLE IF NOT EXISTS places(id INTEGER PRIMARY KEY,name TEXT NOT NULL,reading TEXT,prefecture TEXT,municipality TEXT,category TEXT,status TEXT,latitude REAL,longitude REAL,source TEXT,verified INTEGER, UNIQUE(name,reading,prefecture,municipality,category,source))')
    return db

def import_csv(db,path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        rows=csv.DictReader(f)
        if not set(FIELDS)<=set(rows.fieldnames or []): raise ValueError('CSV列が不足しています')
        with db:
            for row in rows:
                vals=[row[k] for k in FIELDS]; vals[1]=normalize(vals[1]); vals[6:8]=[float(x) if x else None for x in vals[6:8]]; vals[9]=int(vals[9]=='1' and bool(vals[1]) and all('ぁ'<=c<='ゖ' or c=='ー' for c in vals[1]))
                db.execute('INSERT INTO places('+','.join(FIELDS)+') VALUES ('+','.join('?'*10)+') ON CONFLICT(name,reading,prefecture,municipality,category,source) DO UPDATE SET status=excluded.status,latitude=excluded.latitude,longitude=excluded.longitude,verified=excluded.verified',vals)

class Matcher:
    def __init__(self,rows,stop=lambda:False):
        self.edges=[{}]; self.fail=[0]; self.outputs=[[]]
        for row in rows:
            if stop(): return
            node=0
            for c in row[2]:
                if c not in self.edges[node]:
                    self.edges[node][c]=len(self.edges); self.edges.append({}); self.fail.append(0); self.outputs.append([])
                node=self.edges[node][c]
            self.outputs[node].append(row)
        q=deque(self.edges[0].values())
        while q:
            if stop(): return
            v=q.popleft()
            for c,w in self.edges[v].items():
                q.append(w); f=self.fail[v]
                while f and c not in self.edges[f]: f=self.fail[f]
                self.fail[w]=self.edges[f].get(c,0); self.outputs[w].extend(self.outputs[self.fail[w]])
    def search(self,text,stop=lambda:False):
        node=0
        for i,c in enumerate(text):
            if stop(): return
            while node and c not in self.edges[node]: node=self.fail[node]
            node=self.edges[node].get(c,0)
            for row in self.outputs[node]: yield i+1-len(row[2]),i+1,row
