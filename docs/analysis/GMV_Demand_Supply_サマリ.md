# GMV・Demand・Supply 現状サマリ

## 📊 概要

本サマリは、メルカリの主要ビジネス指標であるGMV（Gross Merchandise Value）、Demand（デマンド）、Supply（サプライ）に関する現状を、データベース化されたPDF資料から分析した結果をまとめたものです。

## 🔍 分析対象資料

- **scrnli_F09R2CSOy3x95a.pdf** (52.3MB)
- **scrnli_yzSG8QniH3VVG0.pdf** (33.8MB)

## 📈 主要指標の定義

### GMV (Gross Merchandise Value)
- **定義**: メルカリC2Cマーケットプレイスで取引された商品の総額
- **計算式**: `kouzoh-bq-basic-tables-jp-prod.actions.transactions_c2c` テーブルの `total_price` の合計
- **重要性**: メルカリの売上規模を表す最重要指標

### Demand (デマンド)
- **定義**: マーケットプレイスにおける商品の「購入需要」や、購入を検討している「お客さま」側
- **重要性**: 買い手側の需要動向を把握する指標

### Supply (サプライ)
- **定義**: マーケットプレイスにおける商品の「供給」や、商品を出品している「お客さま」側
- **重要性**: 売り手側の供給動向を把握する指標

## 📊 データベース分析結果

### GMV関連情報
- **検索結果**: 19件
  - `scrnli_F09R2CSOy3x95a.pdf`: 12件
  - `scrnli_yzSG8QniH3VVG0.pdf`: 7件
- **主要な発見**:
  - GMV Statusページが複数回言及
  - 管理会計基準のセグメントに基づくGMV分類が実施
  - Home > Management Accounting > GMV Status のナビゲーション構造

### Demand関連情報
- **検索結果**: 2件
  - 両方のPDFファイルで「KPI Tree Demand JP」が言及
- **主要な発見**:
  - デマンド側のKPIツリーが構築されている
  - 日本市場向けのデマンド分析が実施

### Supply関連情報
- **検索結果**: 4件
  - C2C（Consumer to Consumer）とB2C（Business to Consumer）の両方で分析
  - 両方のPDFファイルで「KPI Tree Supply C2C」と「KPI Tree Supply B2C」が言及
- **主要な発見**:
  - サプライ側もC2CとB2Cで分けて分析
  - サプライのKPIツリーが構築されている

## 🔗 関連指標

### 取引関連指標
- **Transactions (取引)**: 8件の言及
  - C2Cマーケットプレイスにおける購入アクションの数
- **BUU (Buyer Unique Users)**: 4件の言及
  - 商品を購入したユニークユーザーの数
- **AOV (Average Order Value)**: 4件の言及
  - 平均取引単価

### コンバージョン関連指標
- **BCR (Buyer Conversion Rate)**: 1件の言及
  - 購入に至ったユーザーの割合を示す指標
  - 買物に関するユーザー体験（Buyer UX）の主要指標
- **STR (Sell Through Rate)**: 7件の言及
  - 出品された商品が一定期間内（例: 24時間以内）に売れる率

## 📋 KPI分析

- **KPI関連**: 15件の言及
  - KPI Definition、KPI Overviewが確認
  - 戦略的カテゴリビュー（Strategy Category View）が構築

## 🎯 主要な洞察

1. **GMV中心の分析**: GMVが最も多く言及されており、メルカリの最重要指標として位置づけられている

2. **セグメント別分析**: 
   - Demand/Supplyの両側面から分析
   - C2CとB2Cの両方のビジネスモデルを考慮

3. **KPIツリー構造**: 
   - Demand、SupplyそれぞれにKPIツリーが構築
   - 日本市場特化の分析が実施

4. **管理会計基準**: GMVの分類に管理会計基準のセグメントが適用されている

## 📊 データ品質

- **テキストブロック**: 357件抽出済み
- **OCR処理**: 画像ベースPDFから正常にテキスト抽出
- **検索精度**: キーワード検索で関連情報を効率的に特定

## 🔄 今後の分析推奨事項

1. **時系列分析**: GMV、Demand、Supplyの推移分析
2. **セグメント別詳細**: C2C vs B2Cの詳細比較
3. **KPI連関分析**: 各指標間の相関関係の分析
4. **季節性分析**: BCRの季節要因の詳細分析

---

*本サマリは2024年12月時点でのデータベース分析結果に基づいています。*
