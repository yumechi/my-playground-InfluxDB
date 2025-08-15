#!/bin/bash

# InfluxDB起動スクリプト（podman用）

set -e

echo "InfluxDBコンテナを起動しています..."

# 既存のコンテナが動いている場合は停止
if podman ps -a --format "{{.Names}}" | grep -q "^influxdb-playground$"; then
    echo "既存のInfluxDBコンテナを停止しています..."
    podman stop influxdb-playground || true
    podman rm influxdb-playground || true
fi

# InfluxDBコンテナを起動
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
    docker.io/library/influxdb:2.7

echo "InfluxDBコンテナが起動しました。"
echo "WebUI: http://localhost:8086"
echo "ユーザー名: admin"
echo "パスワード: password123"

# ヘルスチェック
echo "InfluxDBの起動を待っています..."
for i in {1..30}; do
    if curl -s http://localhost:8086/ping > /dev/null 2>&1; then
        echo "InfluxDBが正常に起動しました！"
        exit 0
    fi
    echo "待機中... ($i/30)"
    sleep 2
done

echo "警告: InfluxDBの起動確認がタイムアウトしました。手動で確認してください。"
exit 1