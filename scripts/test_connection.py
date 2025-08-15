#!/usr/bin/env python3
"""
InfluxDB接続テストスクリプト
"""

from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
import sys
from datetime import datetime, timezone

# InfluxDB接続設定
URL = "http://localhost:8086"
TOKEN = "mytoken"
ORG = "myorg"
BUCKET = "mybucket"

def test_connection():
    """InfluxDBへの接続をテストする"""
    try:
        # クライアント作成
        with InfluxDBClient(url=URL, token=TOKEN, org=ORG) as client:
            # ヘルスチェック
            health = client.health()
            print(f"✅ InfluxDB接続成功: {health.status}")
            
            # 書き込みAPIを取得
            write_api = client.write_api(write_options=SYNCHRONOUS)
            
            # テストデータを書き込み
            point = Point("test_measurement") \
                .tag("location", "tokyo") \
                .field("temperature", 25.3) \
                .field("humidity", 60.0) \
                .time(datetime.now(timezone.utc))
            
            print("📝 テストデータを書き込み中...")
            write_api.write(bucket=BUCKET, org=ORG, record=point)
            print("✅ データ書き込み成功")
            
            # クエリAPIを取得
            query_api = client.query_api()
            
            # データを読み取り
            query = f'''
            from(bucket: "{BUCKET}")
            |> range(start: -1h)
            |> filter(fn: (r) => r._measurement == "test_measurement")
            |> last()
            '''
            
            print("📖 データを読み取り中...")
            tables = query_api.query(query, org=ORG)
            
            for table in tables:
                for record in table.records:
                    print(f"✅ データ読み取り成功: {record.get_field()}={record.get_value()}")
            
            print("\n🎉 すべてのテストが成功しました！")
            return True
            
    except Exception as e:
        print(f"❌ エラー: {e}")
        print("\n🔧 トラブルシューティング:")
        print("1. InfluxDBコンテナが動作しているか確認: podman ps")
        print("2. InfluxDBを起動: ./scripts/start-influxdb.sh")
        print("3. WebUIで設定確認: http://localhost:8086")
        return False

if __name__ == "__main__":
    print("🔌 InfluxDB接続テストを開始...")
    print(f"📍 URL: {URL}")
    print(f"🏢 Organization: {ORG}")
    print(f"🪣 Bucket: {BUCKET}")
    print("-" * 50)
    
    success = test_connection()
    sys.exit(0 if success else 1)