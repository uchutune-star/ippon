# きょうの一本（仮）

uchutune LABO のnote記事から、ジャンルを選ぶと1本ランダムに出てくるページ。

- `index.html` … ページ本体
- `notes.json` … 記事リスト（毎日自動で追加される）
- `feeds.json` … どのボタンにどのマガジンをつなぐかの設定
- `scripts/update.py` … マガジンのRSSを読んで記事を足すスクリプト
- `.github/workflows/update.yml` … 毎日 日本時間の朝6時すぎに上のスクリプトを動かす設定
