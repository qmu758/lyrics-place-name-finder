# Lyrics Place Name Finder / Milestone 1.2 prototype
Python 3.11 / Windows 10・11 / qmu758 / MIT（コードのみ）

## インストール・起動（Windows）

Python 3.11以上をインストールしてください。初回の依存ライブラリ導入にはインターネット接続が必要です。検索時は通信しません。

### 方法1：pipで直接インストール

ZIPを展開し、main.py と requirements.txt があるフォルダでコマンドプロンプトまたはPowerShellを開きます。

```bat
python --version
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

`python` が使えない場合は `py -3.11 -m pip install -r requirements.txt` と `py -3.11 main.py` を使用してください（Python 3.11が必要）。

ライブラリを個別に導入する場合：

```bat
python -m pip install "PySide6>=6.7,<7" "SudachiPy>=0.6.8,<0.7" SudachiDict-core
python -m pip install "PyInstaller>=6,<7" "pytest>=8,<10"
```

後者はEXE作成・テスト用です。pip単体より `python -m pip` を推奨します。起動に使うPythonと同じ環境にインストールしてください。

### 方法2：仮想環境を使用

`setup.bat` を実行してから `start.bat` を実行してください。手動の場合：

```bat
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

### start.batについて

依存ライブラリを読み込めるPythonを、仮想環境、PATH上のpython、pyランチャーの順に探します。起動失敗時はエラーを表示して停止します。アプリの実行中にエラーが発生した場合は別環境で自動再起動しません。

起動できない場合は `python main.py` をコマンドプロンプトから実行してエラーを確認してください。

歌詞を貼り付け、ひらがな変換、必要なら読みを修正し検索。結果行をクリックすると原文を選択します。CSVはUTF-8 BOM付き。

## データ
同梱seed.csvは手入力の実在地名83レコードのみで、全国網羅ではありません。全国自治体は日本郵便の従来形式KEN_ALL ZIP（CP932）を https://www.post.japanpost.jp/zipcode/download.html から取得し、` .venv\Scripts\python.exe scripts\import_data.py KEN_ALL.ZIP --postal ` で追加できます。日本郵便の利用条件は配布元で確認してください。本版では外部データを同梱せず、条件の現行確認も未実施です。駅データは読み付きCSVを用意してGUIで追加してください。国土数値情報 https://nlftp.mlit.go.jp/ksj/ は候補ですが駅の読み・利用条件を確認してから登録してください。CSV列はseed.csv参照。verified=1は確認済み、0は検索対象外。出典はsourceに記録。自治体の正式名に加え、一部の略称も別カテゴリで登録。山手線全30駅、首都圏・愛知県・青森県の地名、地域名・岬を同梱。手入力データであり外部データセットの転載ではありません。初期データは起動時に追加・更新され、独自の追加レコードは保持されます。読みが2文字の地名は最小読み文字数を2に変更してください。郵便番号データは郵便住所の範囲であり全国自治体の完全性は未検証です。

## 設計と制約
SudachiPyを文脈・品詞・原文位置の取得のため採用。pykakasiは簡易変換向き、pyopenjtalkは発音向きですが位置対応が難しいため今回は不採用。未知語・英数字・長音は手動修正が必要。位置は形態素単位で、修正後は差分による近似。完全一致はNFKC、カナ変換、記号除去後の文字列一致。Aho-Corasickを標準Pythonで実装。検索はQThread。読み変換とCSV登録はGUIスレッド。設定ファイルは将来用で現状未読込。EXEビルドは試験用で未検証。全国駅データ、あいまい一致、地図、LRC、一括検索、X投稿、JSON、その他未対応カテゴリは未実装。Windows実機・GUI・Sudachi統合試験は未実施。

## テスト
`python -m pytest -q`。自作例文のみ使用。
