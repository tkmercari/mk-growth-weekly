# メルカリ成長週次分析プロジェクト

このプロジェクトは、メルカリのGMV、Demand、Supplyに関するダッシュボードデータを分析し、包括的なレポートを作成するためのツールです。

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## 📁 プロジェクト構造

```
mk-growth-weekly/
├── docs/                    # ドキュメント
│   ├── analysis/           # 詳細分析レポート
│   ├── summaries/          # サマリー・要約
│   ├── data/              # データファイル
│   └── README.md          # ドキュメント概要
├── scripts/                # Pythonスクリプト
│   ├── pdf_extractor.py   # PDFテキスト抽出
│   ├── database_utils.py  # データベース操作
│   ├── run_pdf_to_db.py   # 実行スクリプト
│   └── requirements.txt   # 依存関係
├── .github/               # GitHub設定
│   └── workflows/         # GitHub Actions
├── .gitignore             # Git除外設定
├── LICENSE                # ライセンス
└── README.md              # このファイル
```

## 🚀 クイックスタート

### 前提条件
- Python 3.8以上
- pip

### セットアップ

1. リポジトリをクローン:
```bash
git clone https://github.com/your-username/mk-growth-weekly.git
cd mk-growth-weekly
```

2. 仮想環境を作成・アクティベート:
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. 依存関係をインストール:
```bash
pip install -r scripts/requirements.txt
```

4. PDFファイルを処理:
```bash
python scripts/run_pdf_to_db.py
```

5. データベースを操作:
```bash
python scripts/database_utils.py
```

## 📊 分析レポート

詳細な分析レポートは `docs/` フォルダに整理されています：

- **GMV分析**: 月次・日次データの統合分析
- **Demand分析**: JP、XB-Proxy、Inhouse XBの需要分析
- **Supply分析**: B2C、C2Cの供給分析

## 🔍 主要な洞察

- MK TotalのGMV YoYは107.6%（+6億円）
- XB-Proxyが最高成長率（GMV 75億円、YoY 109.8%）
- B2Cの供給過多とC2Cの供給不足が対照的

## 📈 重要な課題

1. B2Cセグメントの深刻な課題（GMV 57億円、YoY 94.7%）
2. C2Cセグメントの供給不足（出品数83.2%減、GMV 881億円）
3. JPセグメントのコンバージョン率低下

## 📋 技術仕様

### データベース構造
- `pdf_files`: PDFファイルのメタデータ
- `pdf_pages`: ページ情報
- `text_blocks`: テキストブロック
- `keywords`: キーワード定義
- `keyword_occurrences`: キーワード出現記録

### 必要なライブラリ
- PyPDF2: PDF処理
- pdfplumber: 高度なPDF処理
- pytesseract: OCR機能
- Pillow: 画像処理

## 🤝 コントリビューション

1. このリポジトリをフォーク
2. フィーチャーブランチを作成 (`git checkout -b feature/amazing-feature`)
3. 変更をコミット (`git commit -m 'Add some amazing feature'`)
4. ブランチにプッシュ (`git push origin feature/amazing-feature`)
5. プルリクエストを作成

## 📄 ライセンス

このプロジェクトはMITライセンスの下で公開されています。詳細は [LICENSE](LICENSE) ファイルを参照してください。

## 📞 サポート

質問や問題がある場合は、[Issues](https://github.com/your-username/mk-growth-weekly/issues) で報告してください。

詳細は `docs/README.md` を参照してください。