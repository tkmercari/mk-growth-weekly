#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDFファイルからテキストを抽出し、データベース化するためのスクリプト
"""

import sqlite3
import json
import re
from pathlib import Path
from typing import List, Dict, Any
import PyPDF2
import pdfplumber
from datetime import datetime
import pytesseract
from PIL import Image
import io

class PDFToDatabase:
    def __init__(self, db_path: str = "pdf_database.db"):
        """
        PDFToDatabaseクラスの初期化
        
        Args:
            db_path: データベースファイルのパス
        """
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """データベースの初期化"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # PDFファイル情報テーブル
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pdf_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_size INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processed_at TIMESTAMP
            )
        ''')
        
        # ページ情報テーブル
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pdf_pages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pdf_file_id INTEGER,
                page_number INTEGER,
                text_content TEXT,
                metadata TEXT,  -- JSON形式でページのメタデータを保存
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (pdf_file_id) REFERENCES pdf_files (id)
            )
        ''')
        
        # 抽出されたテキストブロックテーブル
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS text_blocks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                page_id INTEGER,
                block_type TEXT,  -- 'paragraph', 'heading', 'table', 'list' など
                text_content TEXT,
                position_x REAL,
                position_y REAL,
                width REAL,
                height REAL,
                font_size REAL,
                font_family TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (page_id) REFERENCES pdf_pages (id)
            )
        ''')
        
        # キーワード・用語テーブル（メルカリ用語リストとの関連付け用）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS keywords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT UNIQUE,
                definition TEXT,
                category TEXT,
                related_terms TEXT,  -- JSON形式で関連用語を保存
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # キーワード出現箇所テーブル
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS keyword_occurrences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword_id INTEGER,
                text_block_id INTEGER,
                position_in_text INTEGER,
                context TEXT,  -- キーワード周辺のテキスト
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (keyword_id) REFERENCES keywords (id),
                FOREIGN KEY (text_block_id) REFERENCES text_blocks (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def extract_text_from_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """
        PDFファイルからテキストを抽出
        
        Args:
            pdf_path: PDFファイルのパス
            
        Returns:
            抽出されたテキストとメタデータの辞書
        """
        pdf_data = {
            'filename': Path(pdf_path).name,
            'file_path': pdf_path,
            'file_size': Path(pdf_path).stat().st_size,
            'pages': []
        }
        
        try:
            # pdfplumberを使用してテキスト抽出
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    # テキスト抽出
                    text = page.extract_text()
                    
                    # テキストが抽出できない場合はOCRを試行
                    if not text or len(text.strip()) < 10:
                        print(f"ページ {page_num + 1}: テキスト抽出失敗、OCRを試行中...")
                        try:
                            # ページを画像として取得
                            page_image = page.to_image(resolution=300)
                            if page_image:
                                # OCRでテキスト抽出
                                text = pytesseract.image_to_string(page_image.original, lang='jpn+eng')
                                print(f"ページ {page_num + 1}: OCRでテキスト抽出成功 ({len(text)} 文字)")
                        except Exception as ocr_error:
                            print(f"ページ {page_num + 1}: OCRエラー: {ocr_error}")
                            text = ""
                    
                    # テキストブロックの詳細情報を取得
                    blocks = []
                    if text and text.strip():
                        # 簡単なブロック分割（改行で分割）
                        text_lines = text.split('\n')
                        for i, line in enumerate(text_lines):
                            if line.strip():
                                blocks.append({
                                    'text': line.strip(),
                                    'bbox': [0, i * 20, 100, (i + 1) * 20]  # 簡易的な座標
                                })
                    
                    page_data = {
                        'page_number': page_num + 1,
                        'text_content': text or "",
                        'blocks': blocks,
                        'metadata': {
                            'width': page.width if hasattr(page, 'width') else 0,
                            'height': page.height if hasattr(page, 'height') else 0,
                            'rotation': 0
                        }
                    }
                    
                    pdf_data['pages'].append(page_data)
            
        except Exception as e:
            print(f"pdfplumber読み込みエラー: {e}")
            # フォールバック: PyPDF2を使用
            try:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    
                    for page_num, page in enumerate(pdf_reader.pages):
                        text = page.extract_text()
                        
                        # テキストが抽出できない場合はOCRを試行
                        if not text or len(text.strip()) < 10:
                            print(f"ページ {page_num + 1}: PyPDF2でもテキスト抽出失敗、OCRを試行中...")
                            try:
                                # ページを画像として取得（PyPDF2では直接できないため、pdfplumberを使用）
                                with pdfplumber.open(pdf_path) as pdf_fallback:
                                    if page_num < len(pdf_fallback.pages):
                                        page_image = pdf_fallback.pages[page_num].to_image(resolution=300)
                                        if page_image:
                                            text = pytesseract.image_to_string(page_image.original, lang='jpn+eng')
                                            print(f"ページ {page_num + 1}: OCRでテキスト抽出成功 ({len(text)} 文字)")
                            except Exception as ocr_error:
                                print(f"ページ {page_num + 1}: OCRエラー: {ocr_error}")
                                text = ""
                        
                        page_data = {
                            'page_number': page_num + 1,
                            'text_content': text or "",
                            'blocks': [],
                            'metadata': {}
                        }
                        
                        pdf_data['pages'].append(page_data)
                        
            except Exception as e2:
                print(f"PyPDF2でもエラー: {e2}")
                return None
        
        return pdf_data
    
    def save_pdf_to_database(self, pdf_data: Dict[str, Any]) -> int:
        """
        抽出したPDFデータをデータベースに保存
        
        Args:
            pdf_data: 抽出されたPDFデータ
            
        Returns:
            保存されたPDFファイルのID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # PDFファイル情報を保存
        cursor.execute('''
            INSERT INTO pdf_files (filename, file_path, file_size, processed_at)
            VALUES (?, ?, ?, ?)
        ''', (
            pdf_data['filename'],
            pdf_data['file_path'],
            pdf_data['file_size'],
            datetime.now()
        ))
        
        pdf_file_id = cursor.lastrowid
        
        # 各ページのデータを保存
        for page_data in pdf_data['pages']:
            cursor.execute('''
                INSERT INTO pdf_pages (pdf_file_id, page_number, text_content, metadata)
                VALUES (?, ?, ?, ?)
            ''', (
                pdf_file_id,
                page_data['page_number'],
                page_data['text_content'],
                json.dumps(page_data['metadata'])
            ))
            
            page_id = cursor.lastrowid
            
            # テキストブロックを保存
            if page_data['blocks']:
                for block in page_data['blocks']:
                    if 'text' in block and block['text'].strip():
                        cursor.execute('''
                            INSERT INTO text_blocks (
                                page_id, block_type, text_content,
                                position_x, position_y, width, height,
                                font_size, font_family
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            page_id,
                            'text',
                            block['text'].strip(),
                            block.get('bbox', [0, 0, 0, 0])[0],
                            block.get('bbox', [0, 0, 0, 0])[1],
                            block.get('bbox', [0, 0, 0, 0])[2] - block.get('bbox', [0, 0, 0, 0])[0],
                            block.get('bbox', [0, 0, 0, 0])[3] - block.get('bbox', [0, 0, 0, 0])[1],
                            0,  # font_sizeは後で実装
                            ''  # font_familyは後で実装
                        ))
        
        conn.commit()
        conn.close()
        
        return pdf_file_id
    
    def load_mercari_terms(self, terms_file_path: str):
        """
        メルカリ用語リストをデータベースに読み込み
        
        Args:
            terms_file_path: 用語リストファイルのパス
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        with open(terms_file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # 用語を抽出（簡単なパターンマッチング）
        lines = content.split('\n')
        current_category = ""
        
        for line in lines:
            line = line.strip()
            
            # カテゴリの検出
            if line.endswith('関連') and '用語' in line:
                current_category = line
                continue
            
            # 用語の検出（コロンで終わる行）
            if ':' in line and not line.startswith('定義:') and not line.startswith('計算式:'):
                term = line.split(':')[0].strip()
                if term and len(term) > 1:
                    # 定義を次の行から取得
                    definition = ""
                    # ここでは簡単な実装。実際にはより複雑な解析が必要
                    
                    cursor.execute('''
                        INSERT OR REPLACE INTO keywords (keyword, definition, category)
                        VALUES (?, ?, ?)
                    ''', (term, definition, current_category))
        
        conn.commit()
        conn.close()
    
    def search_keywords_in_pdf(self, pdf_file_id: int):
        """
        PDF内でキーワードを検索し、出現箇所を記録
        
        Args:
            pdf_file_id: PDFファイルのID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # キーワード一覧を取得
        cursor.execute('SELECT id, keyword FROM keywords')
        keywords = cursor.fetchall()
        
        # PDFのテキストブロックを取得
        cursor.execute('''
            SELECT tb.id, tb.text_content, tb.page_id
            FROM text_blocks tb
            JOIN pdf_pages pp ON tb.page_id = pp.id
            WHERE pp.pdf_file_id = ?
        ''', (pdf_file_id,))
        
        text_blocks = cursor.fetchall()
        
        # 各キーワードの出現箇所を検索
        for keyword_id, keyword in keywords:
            for text_block_id, text_content, page_id in text_blocks:
                if keyword.lower() in text_content.lower():
                    # キーワードの位置を検索
                    positions = []
                    start = 0
                    while True:
                        pos = text_content.lower().find(keyword.lower(), start)
                        if pos == -1:
                            break
                        positions.append(pos)
                        start = pos + 1
                    
                    # 各出現箇所を記録
                    for pos in positions:
                        # コンテキストを取得（前後50文字）
                        context_start = max(0, pos - 50)
                        context_end = min(len(text_content), pos + len(keyword) + 50)
                        context = text_content[context_start:context_end]
                        
                        cursor.execute('''
                            INSERT INTO keyword_occurrences 
                            (keyword_id, text_block_id, position_in_text, context)
                            VALUES (?, ?, ?, ?)
                        ''', (keyword_id, text_block_id, pos, context))
        
        conn.commit()
        conn.close()
    
    def process_pdf_file(self, pdf_path: str, terms_file_path: str = None):
        """
        PDFファイルを完全に処理してデータベースに保存
        
        Args:
            pdf_path: PDFファイルのパス
            terms_file_path: 用語リストファイルのパス（オプション）
        """
        print(f"PDFファイルを処理中: {pdf_path}")
        
        # PDFからテキストを抽出
        pdf_data = self.extract_text_from_pdf(pdf_path)
        if not pdf_data:
            print("PDFファイルの処理に失敗しました")
            return None
        
        # データベースに保存
        pdf_file_id = self.save_pdf_to_database(pdf_data)
        print(f"PDFファイルをデータベースに保存しました (ID: {pdf_file_id})")
        
        # 用語リストを読み込み（提供されている場合）
        if terms_file_path and Path(terms_file_path).exists():
            print("メルカリ用語リストを読み込み中...")
            self.load_mercari_terms(terms_file_path)
            print("用語リストをデータベースに保存しました")
            
            # キーワード検索を実行
            print("PDF内でキーワードを検索中...")
            self.search_keywords_in_pdf(pdf_file_id)
            print("キーワード検索が完了しました")
        
        return pdf_file_id

def main():
    """メイン関数"""
    # データベースインスタンスを作成
    db = PDFToDatabase()
    
    # PDFファイルのパス
    pdf_path = "/Users/tk.nakamura/projects/mk-growth-weekly/scrnli_F09R2CSOy3x95a.pdf"
    terms_path = "/Users/tk.nakamura/projects/mk-growth-weekly/メルカリ社内主要用語リスト.txt"
    
    # PDFファイルを処理
    pdf_file_id = db.process_pdf_file(pdf_path, terms_path)
    
    if pdf_file_id:
        print(f"\n処理完了！PDFファイルID: {pdf_file_id}")
        print("データベースファイル: pdf_database.db")
    else:
        print("処理に失敗しました")

if __name__ == "__main__":
    main()
