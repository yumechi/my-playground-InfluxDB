#!/bin/bash

# Python環境セットアップスクリプト

set -e

echo "Python環境をセットアップしています..."

# mise.tomlの作成
if [ ! -f "mise.toml" ]; then
    echo "mise.tomlを作成しています..."
    cat > mise.toml << 'EOF'
[tools]
python = "latest"
EOF
fi

# Pythonのインストール
echo "Pythonをインストールしています..."
mise install

# uvで仮想環境を作成
echo "仮想環境を作成しています..."
if [ ! -d ".venv" ]; then
    uv venv
fi

# 仮想環境をアクティベート
echo "仮想環境をアクティベートしています..."
source .venv/bin/activate

# 必要なパッケージをインストール
echo "InfluxDBクライアントとその他のパッケージをインストールしています..."
uv pip install influxdb-client pandas numpy jupyter

echo "Python環境のセットアップが完了しました！"
echo ""
echo "使用方法:"
echo "  source .venv/bin/activate  # 仮想環境をアクティベート"
echo "  python scripts/test_connection.py  # InfluxDB接続テスト"