# kindle_extract_pdf

※ ほぼ全部AI製です

Kindle の KFX 形式（固定レイアウト書籍。数学書・参考書などの Kindle Textbook Creator 由来のファイルに多い）から、内部に埋め込まれているオリジナルの PDF をそのまま抽出するツールです。

対応している KFX ファイルは、Amazon の変換過程を経ずに元の組版そのものを取り出せるため、calibre の標準変換（HTMLZ/EPUB/PDF）で発生するレイアウト崩れ（テキストが重なって表示される問題）を回避できます。

## 動作要件

- Python 3（開発・動作確認は 3.14）
- 依存ライブラリ（`requirements.txt` 参照）: `pypdf`, `pillow`, `lxml`, `beautifulsoup4`
- `kfxlib/`

`kfxlib` は calibre の KFX Input プラグインの一部をそのままコピーしたものです。

## セットアップ

Pythonのライブラリをインストールします。

```bash
pip install -r requirements.txt
```

次に`kfxlib/`をコピーしてきます。

入手先は
[KFX Conversion Input Plugin](https://www.mobileread.com/forums/showthread.php?t=291290)
です。最初の投稿の末尾に`KFX Input.zip`へのリンクがあるのでそこからダウンロードします。

zipを展開すると、`kfxlib/` という名前のディレクトリがあるので、それをそのままコピーします。


## 使い方

```bash
python extract-pdf.py <input.kfx> [--output DIR]
```

- `--output` を省略すると、実行時のカレントディレクトリに保存されます。
- 出力ファイル名は KFX 内のメタデータから取得した書籍タイトル（取得できない場合は入力ファイル名）。
- 指定した `--output` ディレクトリが存在しない場合は自動作成します。
- 対象の`*.kfx`ファイルはDRMを解除している前提です。

複数ファイルの一括処理はこのツールでは行わず、呼び出し側のシェルスクリプトでループしてください。

```bash
VENV_PY="./.venv/bin/python"
for f in */*/*.kfx; do
    "$VENV_PY" extract-pdf.py "$f" --output extracted_pdfs
done
```

## 成功/失敗の挙動

- 成功時: `OK: <input> -> <output>` を標準出力に表示し、終了コード `0`
- 失敗時: `error: ...` を標準エラーに表示し、終了コード `1`（エラーの種類分けはせず単純化しています）

失敗するケース：
- 入力ファイルが存在しない
- KFX が DRM 保護されている（`KFXDRMError`）
- KFX 内に埋め込み PDF リソースが存在しない（`has_pdf_resource = False`）
- そのほか KFX のデコード・PDF抽出時の例外

**このツールは「PDF が抽出できない」ケースへの代替手段（画像化・OCR等）を持ちません。** 対象外だった場合の対応は、別のツールで行う想定です（自動リカバリはせず、人間が判断して次の手段を選ぶ運用を想定しています）。

