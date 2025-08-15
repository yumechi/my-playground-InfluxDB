# InfluxDB プレイグラウンド

InfluxDBを試すためのリポジトリです。podmanを使った環境構築とPythonでのデータベースアクセスを行います。

## 環境構築

### 前提条件
- podman
- mise
- uv

### Python環境セットアップ

1. .mise.tomlでPython 3.12を管理：
```toml
[tools]
python = "3.12"
```

2. Python環境のインストール：
```bash
mise install
```

3. uvで仮想環境を作成と依存関係のインストール：
```bash
uv venv
source .venv/bin/activate
uv sync
```

### InfluxDB環境構築（podman）

1. InfluxDBコンテナを起動：
```bash
podman run -d \
  --name influxdb-playground \
  -p 8086:8086 \
  -e DOCKER_INFLUXDB_INIT_MODE=setup \
  -e DOCKER_INFLUXDB_INIT_USERNAME=admin \
  -e DOCKER_INFLUXDB_INIT_PASSWORD=password123 \
  -e DOCKER_INFLUXDB_INIT_ORG=myorg \
  -e DOCKER_INFLUXDB_INIT_BUCKET=mybucket \
  -e DOCKER_INFLUXDB_INIT_ADMIN_TOKEN=mytoken \
  -v influxdb_data:/var/lib/influxdb2 \
  -v influxdb_config:/etc/influxdb2 \
  influxdb:2.7
```

2. InfluxDB WebUIにアクセス：
http://localhost:8086
- ユーザー名: admin
- パスワード: password123

### Python接続設定

```python
from influxdb_client import InfluxDBClient

# InfluxDB接続設定
url = "http://localhost:8086"
token = "mytoken"
org = "myorg"
bucket = "mybucket"

client = InfluxDBClient(url=url, token=token, org=org)
```

## よく使うコマンド

### 環境起動
```bash
# InfluxDBコンテナ起動
podman start influxdb-playground

# Python仮想環境アクティベート
source .venv/bin/activate
```

### 環境停止
```bash
# InfluxDBコンテナ停止
podman stop influxdb-playground

# Python仮想環境デアクティベート
deactivate
```

### 接続テスト
```bash
# InfluxDB接続テスト
python scripts/test_connection.py
```

### 利用可能なスクリプト

- `scripts/test_connection.py` - InfluxDB接続テスト
- `scripts/generate_dummy_data.py` - サンプルデータの生成
- `scripts/crud_operations.py` - CRUD操作のデモ
- `scripts/analytics.py` - データ分析例
- `scripts/run_integration_test.py` - 統合テスト

### 開発・テスト
```bash
# テスト実行（pytestがある場合）
pytest tests/

# リント実行
ruff check .

# 型チェック実行
mypy .
```

## プロジェクト構成

```
.
├── scripts/           # 実行スクリプト
├── pyproject.toml     # プロジェクト設定（パッケージ配布無効）
├── uv.lock            # 依存関係ロック
├── .mise.toml         # Python環境設定
└── README.md          # このファイル
```

**注意**: このプロジェクトはパッケージとして配布されません。学習・実験用のプレイグラウンドです。