# InfluxDB プレイグラウンド

InfluxDBを試すためのリポジトリです。podmanを使った環境構築とPythonでのデータベースアクセスを行います。

## 環境構築

### 前提条件
- podman
- mise
- uv

### Python環境セットアップ

1. mise.tomlでPython最新版を管理：
```toml
[tools]
python = "latest"
```

2. Python環境のインストール：
```bash
mise install
```

3. uvで仮想環境を作成：
```bash
uv venv
source .venv/bin/activate
```

4. 必要なパッケージをインストール：
```bash
uv pip install influxdb-client pandas numpy
```

### InfluxDB環境構築（podman）

1. InfluxDBコンテナを起動：
```bash
podman run -d \
  --name influxdb \
  -p 8086:8086 \
  -e DOCKER_INFLUXDB_INIT_MODE=setup \
  -e DOCKER_INFLUXDB_INIT_USERNAME=admin \
  -e DOCKER_INFLUXDB_INIT_PASSWORD=password123 \
  -e DOCKER_INFLUXDB_INIT_ORG=myorg \
  -e DOCKER_INFLUXDB_INIT_BUCKET=mybucket \
  -e DOCKER_INFLUXDB_INIT_ADMIN_TOKEN=mytoken \
  influxdb:2.7
```

2. InfluxDB WebUIにアクセス：
http://localhost:8086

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

## 開発ガイドライン

- このプロジェクトでは日本語でコミュニケーションを行います
- Pythonコードは仮想環境内で実行してください
- InfluxDBのデータ操作はPythonクライアントライブラリを使用してください
- コンテナの管理はpodmanを使用してください

## よく使うコマンド

### 環境起動
```bash
# InfluxDBコンテナ起動
podman start influxdb

# Python仮想環境アクティベート
source .venv/bin/activate
```

### 環境停止
```bash
# InfluxDBコンテナ停止
podman stop influxdb

# Python仮想環境デアクティベート
deactivate
```

### 開発・テスト
```bash
# Pythonスクリプト実行
python scripts/main.py

# テスト実行（pytestがある場合）
pytest tests/
```