#!/bin/bash

# GitHubリポジトリ初期化スクリプト
# 使用方法: ./setup_github.sh <your-github-username>

if [ $# -eq 0 ]; then
    echo "使用方法: $0 <your-github-username>"
    echo "例: $0 your-username"
    exit 1
fi

GITHUB_USERNAME=$1
REPO_NAME="mk-growth-weekly"

echo "🚀 GitHubリポジトリを初期化しています..."

# Gitリポジトリを初期化
git init

# リモートリポジトリを追加
git remote add origin https://github.com/${GITHUB_USERNAME}/${REPO_NAME}.git

# すべてのファイルをステージング
git add .

# 初回コミット
git commit -m "Initial commit: メルカリ成長週次分析プロジェクト"

# メインブランチを設定
git branch -M main

echo "✅ 初期化完了！"
echo ""
echo "次のステップ:"
echo "1. GitHubでリポジトリを作成: https://github.com/new"
echo "2. リポジトリ名: ${REPO_NAME}"
echo "3. プライベート/パブリックを選択"
echo "4. README、.gitignore、LICENSEは追加しない（既に存在）"
echo "5. 作成後、以下のコマンドを実行:"
echo "   git push -u origin main"
echo ""
echo "または、GitHub CLIがインストールされている場合:"
echo "gh repo create ${REPO_NAME} --public --source=. --remote=origin --push"
