#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDFデータベースを操作するためのユーティリティスクリプト
"""

import sqlite3
import json
from typing import List, Dict, Any, Optional
from pathlib import Path

class PDFDatabaseManager:
    def __init__(self, db_path: str = "pdf_database.db"):
        """
        PDFDatabaseManagerクラスの初期化
        
        Args:
            db_path: データベースファイルのパス
        """
        self.db_path = db_path
    
    def get_connection(self):
        """データベース接続を取得"""
        return sqlite3.connect(self.db_path)
    
    def search_text(self, query: str, pdf_file_id: Optional[int] = None, pdf_filename: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        テキストを検索
        
        Args:
            query: 検索クエリ
            pdf_file_id: 特定のPDFファイルID（Noneの場合は全てのPDF）
            pdf_filename: 特定のPDFファイル名で検索
            
        Returns:
            検索結果のリスト
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if pdf_file_id:
            cursor.execute('''
                SELECT 
                    tb.id,
                    tb.text_content,
                    pp.page_number,
                    pf.filename,
                    pf.id as pdf_file_id,
                    tb.position_x,
                    tb.position_y
                FROM text_blocks tb
                JOIN pdf_pages pp ON tb.page_id = pp.id
                JOIN pdf_files pf ON pp.pdf_file_id = pf.id
                WHERE tb.text_content LIKE ? AND pp.pdf_file_id = ?
                ORDER BY pp.page_number, tb.position_y
            ''', (f'%{query}%', pdf_file_id))
        elif pdf_filename:
            cursor.execute('''
                SELECT 
                    tb.id,
                    tb.text_content,
                    pp.page_number,
                    pf.filename,
                    pf.id as pdf_file_id,
                    tb.position_x,
                    tb.position_y
                FROM text_blocks tb
                JOIN pdf_pages pp ON tb.page_id = pp.id
                JOIN pdf_files pf ON pp.pdf_file_id = pf.id
                WHERE tb.text_content LIKE ? AND pf.filename LIKE ?
                ORDER BY pp.page_number, tb.position_y
            ''', (f'%{query}%', f'%{pdf_filename}%'))
        else:
            cursor.execute('''
                SELECT 
                    tb.id,
                    tb.text_content,
                    pp.page_number,
                    pf.filename,
                    pf.id as pdf_file_id,
                    tb.position_x,
                    tb.position_y
                FROM text_blocks tb
                JOIN pdf_pages pp ON tb.page_id = pp.id
                JOIN pdf_files pf ON pp.pdf_file_id = pf.id
                WHERE tb.text_content LIKE ?
                ORDER BY pf.filename, pp.page_number, tb.position_y
            ''', (f'%{query}%',))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row[0],
                'text_content': row[1],
                'page_number': row[2],
                'filename': row[3],
                'pdf_file_id': row[4],
                'position_x': row[5],
                'position_y': row[6]
            })
        
        conn.close()
        return results
    
    def get_keyword_occurrences(self, keyword: str) -> List[Dict[str, Any]]:
        """
        キーワードの出現箇所を取得
        
        Args:
            keyword: 検索するキーワード
            
        Returns:
            キーワード出現箇所のリスト
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                ko.id,
                k.keyword,
                k.definition,
                k.category,
                ko.context,
                ko.position_in_text,
                tb.text_content,
                pp.page_number,
                pf.filename
            FROM keyword_occurrences ko
            JOIN keywords k ON ko.keyword_id = k.id
            JOIN text_blocks tb ON ko.text_block_id = tb.id
            JOIN pdf_pages pp ON tb.page_id = pp.id
            JOIN pdf_files pf ON pp.pdf_file_id = pf.id
            WHERE k.keyword LIKE ?
            ORDER BY pp.page_number, ko.position_in_text
        ''', (f'%{keyword}%',))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row[0],
                'keyword': row[1],
                'definition': row[2],
                'category': row[3],
                'context': row[4],
                'position_in_text': row[5],
                'text_content': row[6],
                'page_number': row[7],
                'filename': row[8]
            })
        
        conn.close()
        return results
    
    def get_pdf_files(self) -> List[Dict[str, Any]]:
        """
        データベース内のPDFファイル一覧を取得
        
        Returns:
            PDFファイル情報のリスト
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                id,
                filename,
                file_path,
                file_size,
                created_at,
                processed_at
            FROM pdf_files
            ORDER BY created_at DESC
        ''')
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row[0],
                'filename': row[1],
                'file_path': row[2],
                'file_size': row[3],
                'created_at': row[4],
                'processed_at': row[5]
            })
        
        conn.close()
        return results
    
    def get_pdf_pages(self, pdf_file_id: int) -> List[Dict[str, Any]]:
        """
        指定されたPDFファイルのページ一覧を取得
        
        Args:
            pdf_file_id: PDFファイルのID
            
        Returns:
            ページ情報のリスト
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                id,
                page_number,
                text_content,
                metadata,
                created_at
            FROM pdf_pages
            WHERE pdf_file_id = ?
            ORDER BY page_number
        ''', (pdf_file_id,))
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row[0],
                'page_number': row[1],
                'text_content': row[2],
                'metadata': json.loads(row[3]) if row[3] else {},
                'created_at': row[4]
            })
        
        conn.close()
        return results
    
    def get_keywords_by_category(self, category: str = None) -> List[Dict[str, Any]]:
        """
        カテゴリ別のキーワード一覧を取得
        
        Args:
            category: カテゴリ名（Noneの場合は全て）
            
        Returns:
            キーワード情報のリスト
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if category:
            cursor.execute('''
                SELECT 
                    id,
                    keyword,
                    definition,
                    category,
                    related_terms,
                    created_at
                FROM keywords
                WHERE category LIKE ?
                ORDER BY keyword
            ''', (f'%{category}%',))
        else:
            cursor.execute('''
                SELECT 
                    id,
                    keyword,
                    definition,
                    category,
                    related_terms,
                    created_at
                FROM keywords
                ORDER BY category, keyword
            ''')
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'id': row[0],
                'keyword': row[1],
                'definition': row[2],
                'category': row[3],
                'related_terms': json.loads(row[4]) if row[4] else [],
                'created_at': row[5]
            })
        
        conn.close()
        return results
    
    def export_to_json(self, output_path: str, pdf_file_id: Optional[int] = None):
        """
        データベースの内容をJSONファイルにエクスポート
        
        Args:
            output_path: 出力ファイルのパス
            pdf_file_id: 特定のPDFファイルID（Noneの場合は全て）
        """
        export_data = {
            'pdf_files': self.get_pdf_files(),
            'keywords': self.get_keywords_by_category(),
            'search_results': {}
        }
        
        if pdf_file_id:
            export_data['pdf_files'] = [f for f in export_data['pdf_files'] if f['id'] == pdf_file_id]
            export_data['pages'] = self.get_pdf_pages(pdf_file_id)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2)
        
        print(f"データを {output_path} にエクスポートしました")
    
    def get_database_stats(self) -> Dict[str, Any]:
        """
        データベースの統計情報を取得
        
        Returns:
            統計情報の辞書
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # PDFファイル数
        cursor.execute('SELECT COUNT(*) FROM pdf_files')
        pdf_count = cursor.fetchone()[0]
        
        # ページ数
        cursor.execute('SELECT COUNT(*) FROM pdf_pages')
        page_count = cursor.fetchone()[0]
        
        # テキストブロック数
        cursor.execute('SELECT COUNT(*) FROM text_blocks')
        block_count = cursor.fetchone()[0]
        
        # キーワード数
        cursor.execute('SELECT COUNT(*) FROM keywords')
        keyword_count = cursor.fetchone()[0]
        
        # キーワード出現数
        cursor.execute('SELECT COUNT(*) FROM keyword_occurrences')
        occurrence_count = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'pdf_files': pdf_count,
            'pages': page_count,
            'text_blocks': block_count,
            'keywords': keyword_count,
            'keyword_occurrences': occurrence_count
        }

def main():
    """メイン関数 - データベースの操作例"""
    db_manager = PDFDatabaseManager()
    
    print("=== PDFデータベース管理ツール ===")
    print()
    
    # データベース統計を表示
    stats = db_manager.get_database_stats()
    print("データベース統計:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    print()
    
    # PDFファイル一覧を表示
    pdf_files = db_manager.get_pdf_files()
    if pdf_files:
        print("登録されているPDFファイル:")
        for pdf_file in pdf_files:
            print(f"  ID: {pdf_file['id']}, ファイル名: {pdf_file['filename']}")
        print()
    
    # キーワード一覧を表示
    keywords = db_manager.get_keywords_by_category()
    if keywords:
        print("登録されているキーワード:")
        for keyword in keywords[:10]:  # 最初の10個のみ表示
            print(f"  {keyword['keyword']} ({keyword['category']})")
        if len(keywords) > 10:
            print(f"  ... 他 {len(keywords) - 10} 個")
        print()
    
    # 検索例
    search_query = input("検索したいテキストを入力してください（Enterでスキップ）: ").strip()
    if search_query:
        results = db_manager.search_text(search_query)
        print(f"\n'{search_query}' の検索結果 ({len(results)} 件):")
        
        # ファイル別に結果をグループ化
        file_results = {}
        for result in results:
            filename = result['filename']
            if filename not in file_results:
                file_results[filename] = []
            file_results[filename].append(result)
        
        for filename, file_result_list in file_results.items():
            print(f"\n📄 {filename} ({len(file_result_list)} 件):")
            for i, result in enumerate(file_result_list[:3]):  # 各ファイルから最初の3件のみ表示
                print(f"  {i+1}. ページ {result['page_number']}: {result['text_content'][:80]}...")
            if len(file_result_list) > 3:
                print(f"  ... 他 {len(file_result_list) - 3} 件")
        
        if len(results) > 5:
            print(f"\n全体で {len(results)} 件の結果があります")

if __name__ == "__main__":
    main()
