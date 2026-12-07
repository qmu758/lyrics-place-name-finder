from src.core import *
def test_normalize(): assert normalize('ｸﾜﾅ、 ！')=='くわな'
def test_cross_boundary():
    m=Matcher([(1,'桑名','くわな'),(2,'奈良','なら')]); assert [(a,b,r[1]) for a,b,r in m.search(normalize('ぼく わ なら'))]==[(1,4,'桑名'),(3,5,'奈良')]
def test_remap(): assert remap('あい','あうい',[(0,1),(1,2)])==[(0,1),(0,1),(1,2)]
def test_db(tmp_path):
    db=connect(tmp_path/'test.sqlite'); import_csv(db,Path(__file__).resolve().parents[1]/'data/seed.csv'); import_csv(db,Path(__file__).resolve().parents[1]/'data/seed.csv'); assert db.execute('select count(*) from places').fetchone()[0]==83

def test_expanded_seed(tmp_path):
    db=connect(tmp_path/'test.sqlite')
    import_csv(db,Path(__file__).resolve().parents[1]/'data/seed.csv')
    rows=list(db.execute('select * from places where verified=1'))
    stations=set('東京 神田 秋葉原 御徒町 上野 鶯谷 日暮里 西日暮里 田端 駒込 巣鴨 大塚 池袋 目白 高田馬場 新大久保 新宿 代々木 原宿 渋谷 恵比寿 目黒 五反田 大崎 品川 高輪ゲートウェイ 田町 浜松町 新橋 有楽町'.split())
    assert stations <= {r[1] for r in rows if r[5]=='駅'}
    requested=set('上野 青森 津軽 竜飛岬 横浜 川崎 厚木 相模原 小田原 海老名 湘南 横須賀 八王子 府中 多摩 立川 日野 青梅 渋谷 池袋 品川 秋葉原 大宮 浦和 所沢 和光 川口 春日部 千葉 市川 浦安 船橋 名古屋 一宮 江南 春日井 小牧 犬山 瀬戸 岡崎 蒲郡 豊橋 豊川 安城 知立 碧南'.split())
    assert requested <= {r[1] for r in rows}
    assert {'上野','青森','津軽','竜飛岬'} <= {r[1] for a,b,r in Matcher(rows).search('うえのあおもりつがるたっぴみさき')}
    db.execute("insert into places(name,reading,source) values ('試験用','しけんよう','test')")
    db.commit()
    import_csv(db,Path(__file__).resolve().parents[1]/'data/seed.csv')
    assert db.execute('select count(*) from places').fetchone()[0]==84
