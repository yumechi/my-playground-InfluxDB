#!/bin/bash

# InfluxDB停止スクリプト（podman用）

set -e

echo "InfluxDBコンテナを停止しています..."

if podman ps --format "{{.Names}}" | grep -q "^influxdb-playground$"; then
    podman stop influxdb-playground
    echo "InfluxDBコンテナが停止されました。"
else
    echo "InfluxDBコンテナは動作していません。"
fi