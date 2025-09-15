#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDFファイルをデータベース化する実行スクリプト
"""

import sys
import os
from pathlib import Path

# 現在のディレクトリをPythonパスに追加
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from pdf_extractor import PDFToDatabase
from database_utils import PDFDatabaseManager

def process_multiple_pdfs():
    """複数のPDFファイルを処理する関数"""
    print("=== PDFデータベース化ツール ===")
    print()
    
    # 処理対象のPDFファイル一覧
    pdf_files = [
        "/Users/tk.nakamura/projects/mk-growth-weekly/scrnli_F09R2CSOy3x95a.pdf",
        "/Users/tk.nakamura/projects/mk-growth-weekly/scrnli_yzSG8QniH3VVG0.pdf"
    ]
    
    terms_path = "/Users/tk.nakamura/projects/mk-growth-weekly/メルカリ社内主要用語リスト.txt"
    
    # 用語リストファイルの存在確認
    if not Path(terms_path).exists():
        print(f"警告: 用語リストファイルが見つかりません: {terms_path}")
        print("用語リストなしで処理を続行します...")
        terms_path = None
    
    try:
        # PDFデータベースインスタンスを作成
        print("データベースを初期化中...")
        db = PDFToDatabase()
        
        processed_files = []
        failed_files = []
        
        # 各PDFファイルを処理
        for i, pdf_path in enumerate(pdf_files, 1):
            print(f"\n--- PDFファイル {i}/{len(pdf_files)} を処理中 ---")
            print(f"ファイル: {Path(pdf_path).name}")
            
            # ファイルの存在確認
            if not Path(pdf_path).exists():
                print(f"❌ エラー: PDFファイルが見つかりません: {pdf_path}")
                failed_files.append(pdf_path)
                continue
            
            # 最初のファイルのみ用語リストを読み込み
            current_terms_path = terms_path if i == 1 else None
            
            # PDFファイルを処理
            pdf_file_id = db.process_pdf_file(pdf_path, current_terms_path)
            
            if pdf_file_id:
                print(f"✅ 処理完了！PDFファイルID: {pdf_file_id}")
                processed_files.append((pdf_path, pdf_file_id))
            else:
                print("❌ 処理に失敗しました")
                failed_files.append(pdf_path)
        
        # 結果サマリー
        print(f"\n=== 処理結果サマリー ===")
        print(f"成功: {len(processed_files)} ファイル")
        print(f"失敗: {len(failed_files)} ファイル")
        
        if processed_files:
            print("\n処理されたファイル:")
            for pdf_path, pdf_file_id in processed_files:
                print(f"  ID {pdf_file_id}: {Path(pdf_path).name}")
        
        if failed_files:
            print("\n失敗したファイル:")
            for pdf_path in failed_files:
                print(f"  {Path(pdf_path).name}")
        
        # データベース統計を表示
        if processed_files:
            print("\n=== データベース統計 ===")
            db_manager = PDFDatabaseManager()
            stats = db_manager.get_database_stats()
            
            for key, value in stats.items():
                print(f"{key}: {value}")
            
            # キーワード検索の例
            if terms_path:
                print("\n=== キーワード検索例 ===")
                keywords = db_manager.get_keywords_by_category()
                if keywords:
                    # 最初の3つのキーワードで検索例を表示
                    for keyword in keywords[:3]:
                        occurrences = db_manager.get_keyword_occurrences(keyword['keyword'])
                        print(f"キーワード '{keyword['keyword']}': {len(occurrences)} 件の出現")
            
            print(f"\nデータベースファイル: {os.path.abspath('pdf_database.db')}")
            print("\n使用方法:")
            print("  python database_utils.py  # データベース操作ツール")
            print("  python run_pdf_to_db.py  # このスクリプトの再実行")
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()

def main():
    """メイン実行関数"""
    process_multiple_pdfs()

if __name__ == "__main__":
    main()
