import csv,time,threading
from pathlib import Path
from PySide6.QtCore import QThread,Signal
from PySide6.QtGui import QTextCursor,QColor,QTextCharFormat
from PySide6.QtWidgets import *
from src.core import *
ROOT=Path(__file__).resolve().parents[1]
class Worker(QThread):
    done=Signal(object,float); error=Signal(str)
    def __init__(self,text,minimum,categories,pref):
        super().__init__(); self.text=text; self.minimum=minimum; self.categories=categories; self.pref=pref; self.cancel=threading.Event()
    def run(self):
        start=time.perf_counter()
        try:
            with connect(ROOT/'data/places.sqlite') as db:
                rows=[r for r in db.execute('SELECT * FROM places WHERE verified=1 AND status="現存" AND length(reading)>=?',(self.minimum,)) if r[5] in self.categories and (not self.pref or r[3]==self.pref)]
            m=Matcher(rows,self.cancel.is_set); hits=[] if self.cancel.is_set() else list(m.search(self.text,self.cancel.is_set)); hits.sort(key=lambda h:(-len(h[2][2]),h[0])); self.done.emit(hits,time.perf_counter()-start)
        except Exception as e: self.error.emit(str(e))
class Window(QWidget):
    def __init__(self):
        super().__init__(); self.setWindowTitle('歌詞地名検索 Milestone 1.1'); self.resize(1200,750); self.hits=[]; self.worker=None; self.original=''; self.old=''; self.spans=[]
        with connect(ROOT/'data/places.sqlite') as db:
            import_csv(db,ROOT/'data/seed.csv')
        layout=QVBoxLayout(self); top=QHBoxLayout(); layout.addLayout(top)
        self.song=QLineEdit(); self.song.setPlaceholderText('楽曲名'); self.artist=QLineEdit(); self.artist.setPlaceholderText('アーティスト名'); top.addWidget(self.song); top.addWidget(self.artist)
        self.btn(top,'TXT読み込み',self.load); self.btn(top,'貼り付け',lambda:self.lyrics.insertPlainText(QApplication.clipboard().text())); self.btn(top,'CSV地名追加',self.add)
        opts=QHBoxLayout(); layout.addLayout(opts); self.minimum=QSpinBox(); self.minimum.setRange(1,100); self.minimum.setValue(3); opts.addWidget(QLabel('最小読み文字数')); opts.addWidget(self.minimum); self.city=QCheckBox('市区町村'); self.station=QCheckBox('駅'); self.city.setChecked(True); self.station.setChecked(True); opts.addWidget(self.city); opts.addWidget(self.station); self.region=QCheckBox('地域'); self.region.setChecked(True); opts.addWidget(self.region); self.cape=QCheckBox('岬'); self.cape.setChecked(True); opts.addWidget(self.cape); self.pref=QComboBox(); opts.addWidget(self.pref); self.refresh()
        split=QSplitter(); layout.addWidget(split); left=QWidget(); l=QVBoxLayout(left); split.addWidget(left); l.addWidget(QLabel('歌詞')); self.lyrics=QPlainTextEdit(); l.addWidget(self.lyrics); self.btn(l,'ひらがな変換',self.convert); l.addWidget(QLabel('読み（手動修正可能）')); self.read=QPlainTextEdit(); l.addWidget(self.read)
        self.table=QTableWidget(0,8); self.table.setHorizontalHeaderLabels(['地名','読み','都道府県','市区町村','カテゴリ','一致音','方式','類似度']); split.addWidget(self.table); self.table.cellClicked.connect(self.highlight); split.setSizes([480,720]); bottom=QHBoxLayout(); layout.addLayout(bottom); self.go=self.btn(bottom,'検索開始',self.search); self.btn(bottom,'中止',self.stop); self.btn(bottom,'CSV出力',self.export); self.status=QLabel('準備完了'); bottom.addWidget(self.status)
    def btn(self,l,label,fn):
        b=QPushButton(label); b.clicked.connect(fn); l.addWidget(b); return b
    def refresh(self):
        self.pref.clear(); self.pref.addItem('全国','')
        with connect(ROOT/'data/places.sqlite') as db:
            for (p,) in db.execute('SELECT DISTINCT prefecture FROM places ORDER BY prefecture'): self.pref.addItem(p,p)
    def load(self):
        p,_=QFileDialog.getOpenFileName(self,'歌詞','','TXT (*.txt)');
        if p:
            try: self.lyrics.setPlainText(Path(p).read_text(encoding='utf-8-sig'))
            except Exception as e: QMessageBox.warning(self,'エラー',str(e))
    def add(self):
        p,_=QFileDialog.getOpenFileName(self,'地名CSV','','CSV (*.csv)')
        if p:
            try:
                with connect(ROOT/'data/places.sqlite') as db: import_csv(db,p)
                self.refresh()
            except Exception as e: QMessageBox.warning(self,'エラー',str(e))
    def convert(self):
        try:
            self.original=self.lyrics.toPlainText(); self.old,self.spans=reading(self.original); self.read.setPlainText(self.old); return True
        except Exception as e: QMessageBox.warning(self,'変換エラー',str(e)); return False
    def search(self):
        if self.worker and self.worker.isRunning(): return
        if self.original!=self.lyrics.toPlainText() and not self.convert(): return
        text=normalize(self.read.toPlainText()); self.active_spans=remap(self.old,text,self.spans); self.active_original=self.original; self.active_text=text; self.active_song=self.song.text(); self.active_artist=self.artist.text(); self.go.setEnabled(False); self.status.setText('検索中'); self.worker=Worker(text,self.minimum.value(),[x for x,b in [('市区町村',self.city),('市区町村（略称）',self.city),('駅',self.station),('地域',self.region),('岬',self.cape)] if b.isChecked()],self.pref.currentData()); self.worker.done.connect(self.show_hits); self.worker.error.connect(lambda e: QMessageBox.warning(self,'検索エラー',e)); self.worker.finished.connect(lambda:self.go.setEnabled(True)); self.worker.start()
    def stop(self):
        if self.worker: self.worker.cancel.set()
    def show_hits(self,hits,elapsed):
        self.hits=hits; self.table.setRowCount(len(hits))
        for i,(a,b,r) in enumerate(hits):
            for j,v in enumerate([*r[1:6],self.active_text[a:b],'完全一致','100']): self.table.setItem(i,j,QTableWidgetItem(str(v)))
        self.status.setText(f'{len(hits)}件 / {elapsed:.3f}秒'+('（中止）' if self.worker.cancel.is_set() else ''))
    def highlight(self,i,j):
        if self.lyrics.toPlainText()!=self.active_original: return
        a,b,_=self.hits[i]; spans=self.active_spans[a:b]; start,end=spans[0][0],spans[-1][1]; c=self.lyrics.textCursor(); c.setPosition(len(self.active_original[:start].encode('utf-16-le'))//2); c.setPosition(len(self.active_original[:end].encode('utf-16-le'))//2,QTextCursor.MoveMode.KeepAnchor); self.lyrics.setTextCursor(c); self.lyrics.setFocus()
    def export(self):
        p,_=QFileDialog.getSaveFileName(self,'CSV出力','results.csv','CSV (*.csv)')
        if p:
            try:
                with open(p,'w',encoding='utf-8-sig',newline='') as f:
                    w=csv.writer(f); w.writerow(['楽曲名','アーティスト','地名','読み','都道府県','市区町村','カテゴリ','一致音','方式','類似度']); w.writerows([self.active_song,self.active_artist,*r[1:6],self.active_text[a:b],'完全一致',100] for a,b,r in self.hits)
            except Exception as e: QMessageBox.warning(self,'出力エラー',str(e))
    def closeEvent(self,event):
        self.stop()
        if self.worker: self.worker.wait()
        event.accept()
