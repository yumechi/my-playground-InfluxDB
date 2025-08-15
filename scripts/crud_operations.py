#!/usr/bin/env python3
"""
CRUD操作デモスクリプト
InfluxDBでのデータの作成、読み取り、更新、削除操作
"""

from datetime import datetime, timedelta, timezone
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
from influxdb_client.client.delete_api import DeleteApi
import pandas as pd
import sys

# InfluxDB接続設定
URL = "http://localhost:8086"
TOKEN = "mytoken"
ORG = "myorg"
BUCKET = "mybucket"

class InfluxDBCRUD:
    def __init__(self):
        self.client = InfluxDBClient(url=URL, token=TOKEN, org=ORG)
        self.write_api = self.client.write_api(write_options=SYNCHRONOUS)
        self.query_api = self.client.query_api()
        self.delete_api = self.client.delete_api()
    
    def create_data(self) -> None:
        """Create: データを作成/書き込み"""
        print("📝 CREATE: 新しいデータを作成中...")
        
        # テスト用のデータポイントを作成
        points = []
        base_time = datetime.now(timezone.utc)
        
        for i in range(5):
            timestamp = base_time - timedelta(minutes=i * 5)
            
            # 温度データ
            temp_point = Point("test_sensors") \
                .tag("location", "test_room") \
                .tag("sensor_type", "temperature") \
                .tag("device_id", "test_device_001") \
                .field("value", 20.0 + i * 2) \
                .field("status", "normal") \
                .time(timestamp)
            
            # 湿度データ
            humidity_point = Point("test_sensors") \
                .tag("location", "test_room") \
                .tag("sensor_type", "humidity") \
                .tag("device_id", "test_device_001") \
                .field("value", 50.0 + i * 5) \
                .field("status", "normal") \
                .time(timestamp)
            
            points.extend([temp_point, humidity_point])
        
        self.write_api.write(bucket=BUCKET, org=ORG, record=points)
        print(f"✅ {len(points)}個のデータポイントを作成しました")
    
    def read_data(self) -> pd.DataFrame:
        """Read: データを読み取り"""
        print("📖 READ: データを読み取り中...")
        
        query = f'''
        from(bucket: "{BUCKET}")
        |> range(start: -1h)
        |> filter(fn: (r) => r._measurement == "test_sensors")
        |> filter(fn: (r) => r.device_id == "test_device_001")
        |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
        '''
        
        tables = self.query_api.query(query, org=ORG)
        
        # DataFrameに変換
        data = []
        for table in tables:
            for record in table.records:
                data.append({
                    'time': record.get_time(),
                    'location': record.values.get('location'),
                    'sensor_type': record.values.get('sensor_type'),
                    'device_id': record.values.get('device_id'),
                    'value': record.values.get('value'),
                    'status': record.values.get('status')
                })
        
        df = pd.DataFrame(data)
        print(f"✅ {len(df)}行のデータを読み取りました")
        
        if not df.empty:
            print("📊 読み取ったデータのサンプル:")
            print(df.head().to_string(index=False))
        
        return df
    
    def update_data(self) -> None:
        """Update: データを更新（InfluxDBでは新しいポイントを追加）"""
        print("🔄 UPDATE: データを更新中...")
        
        # InfluxDBではデータの直接更新はできないため、
        # 同じタイムスタンプとタグの組み合わせで新しい値を書き込む
        update_point = Point("test_sensors") \
            .tag("location", "test_room") \
            .tag("sensor_type", "temperature") \
            .tag("device_id", "test_device_001") \
            .field("value", 99.9) \
            .field("status", "updated") \
            .time(datetime.now(timezone.utc))
        
        self.write_api.write(bucket=BUCKET, org=ORG, record=update_point)
        print("✅ データを更新しました（新しいポイントを追加）")
    
    def delete_data(self) -> None:
        """Delete: データを削除"""
        print("🗑️  DELETE: データを削除中...")
        
        # 過去1時間のtest_sensorsデータを削除
        start_time = datetime.now(timezone.utc) - timedelta(hours=1)
        stop_time = datetime.now(timezone.utc)
        
        predicate = 'r._measurement == "test_sensors" and r.device_id == "test_device_001"'
        
        try:
            self.delete_api.delete(
                start=start_time,
                stop=stop_time,
                predicate=predicate,
                bucket=BUCKET,
                org=ORG
            )
            print("✅ 指定したデータを削除しました")
        except Exception as e:
            print(f"⚠️  削除中にエラーが発生: {e}")
    
    def advanced_queries(self) -> None:
        """高度なクエリ操作のデモ"""
        print("🔍 ADVANCED: 高度なクエリ操作...")
        
        queries = {
            "平均値計算": f'''
                from(bucket: "{BUCKET}")
                |> range(start: -24h)
                |> filter(fn: (r) => r._measurement == "sensor_data")
                |> filter(fn: (r) => r.sensor_type == "temperature")
                |> group(columns: ["location"])
                |> mean()
            ''',
            
            "最大・最小値": f'''
                from(bucket: "{BUCKET}")
                |> range(start: -24h)
                |> filter(fn: (r) => r._measurement == "sensor_data")
                |> filter(fn: (r) => r.sensor_type == "humidity")
                |> group(columns: ["location"])
                |> aggregateWindow(every: 1h, fn: max)
            ''',
            
            "データ数カウント": f'''
                from(bucket: "{BUCKET}")
                |> range(start: -24h)
                |> filter(fn: (r) => r._measurement == "user_activity")
                |> group(columns: ["action"])
                |> count()
            '''
        }
        
        for query_name, query in queries.items():
            try:
                print(f"\n📊 {query_name}:")
                tables = self.query_api.query(query, org=ORG)
                
                results = []
                for table in tables:
                    for record in table.records:
                        results.append({
                            'measurement': record.get_measurement(),
                            'time': record.get_time(),
                            'value': record.get_value(),
                            **{k: v for k, v in record.values.items() 
                               if k not in ['_measurement', '_time', '_value', '_field', '_start', '_stop']}
                        })
                
                if results:
                    df = pd.DataFrame(results)
                    print(df.head().to_string(index=False))
                else:
                    print("  データなし")
                    
            except Exception as e:
                print(f"  ❌ エラー: {e}")
    
    def close(self):
        """接続を閉じる"""
        self.client.close()

def demonstrate_crud():
    """CRUD操作のデモンストレーション"""
    print("🚀 InfluxDB CRUD操作デモを開始...")
    print(f"📍 URL: {URL}")
    print(f"🏢 Organization: {ORG}")
    print(f"🪣 Bucket: {BUCKET}")
    print("=" * 60)
    
    crud = InfluxDBCRUD()
    
    try:
        # Create - データ作成
        crud.create_data()
        print()
        
        # Read - データ読み取り
        df = crud.read_data()
        print()
        
        # Update - データ更新
        crud.update_data()
        print()
        
        # Read again - 更新後のデータを確認
        print("📖 UPDATE後のデータを確認:")
        crud.read_data()
        print()
        
        # Advanced Queries - 高度なクエリ
        crud.advanced_queries()
        print()
        
        # Delete - データ削除（最後に実行）
        print("⚠️  注意: テストデータを削除します...")
        response = input("削除を実行しますか？ (y/N): ").lower()
        if response == 'y':
            crud.delete_data()
        else:
            print("削除をスキップしました")
        
        print("\n🎉 CRUD操作デモが完了しました！")
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        return 1
    finally:
        crud.close()
    
    return 0

if __name__ == "__main__":
    exit(demonstrate_crud())