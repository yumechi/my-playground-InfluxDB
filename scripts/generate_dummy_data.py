#!/usr/bin/env python3
"""
ダミーデータ生成・投入スクリプト
IoTセンサーデータのシミュレーション
"""

import random
from datetime import datetime, timedelta, timezone
from faker import Faker
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
import pandas as pd
import time

# InfluxDB接続設定
URL = "http://localhost:8086"
TOKEN = "mytoken"
ORG = "myorg"
BUCKET = "mybucket"

fake = Faker("ja_JP")

def generate_sensor_data(num_points: int = 1000, days_back: int = 7) -> list[Point]:
    """IoTセンサーデータを生成"""
    points = []
    
    # 複数の場所とセンサータイプ
    locations = ["東京", "大阪", "名古屋", "福岡", "札幌"]
    sensor_types = ["temperature", "humidity", "pressure", "light", "co2"]
    device_ids = [f"device_{i:03d}" for i in range(1, 21)]
    
    start_time = datetime.now(timezone.utc) - timedelta(days=days_back)
    
    print(f"📊 {num_points}個のセンサーデータポイントを生成中...")
    
    for i in range(num_points):
        timestamp = start_time + timedelta(
            seconds=random.randint(0, days_back * 24 * 3600)
        )
        
        location = random.choice(locations)
        sensor_type = random.choice(sensor_types)
        device_id = random.choice(device_ids)
        
        # センサータイプに応じたリアルなデータ生成
        if sensor_type == "temperature":
            value = random.uniform(-5, 35)  # 温度（℃）
            unit = "celsius"
        elif sensor_type == "humidity":
            value = random.uniform(20, 95)  # 湿度（%）
            unit = "percent"
        elif sensor_type == "pressure":
            value = random.uniform(990, 1030)  # 気圧（hPa）
            unit = "hPa"
        elif sensor_type == "light":
            value = random.uniform(0, 100000)  # 照度（lux）
            unit = "lux"
        else:  # co2
            value = random.uniform(400, 2000)  # CO2濃度（ppm）
            unit = "ppm"
        
        point = Point("sensor_data") \
            .tag("location", location) \
            .tag("sensor_type", sensor_type) \
            .tag("device_id", device_id) \
            .tag("unit", unit) \
            .field("value", value) \
            .field("status", random.choice(["normal", "warning", "error"])) \
            .field("battery_level", random.uniform(10, 100)) \
            .time(timestamp)
        
        points.append(point)
        
        if (i + 1) % 100 == 0:
            print(f"  生成済み: {i + 1}/{num_points}")
    
    return points

def generate_user_activity_data(num_points: int = 500) -> list[Point]:
    """ユーザーアクティビティデータを生成"""
    points = []
    
    actions = ["login", "logout", "view_page", "click_button", "submit_form", "download"]
    browsers = ["Chrome", "Firefox", "Safari", "Edge"]
    os_types = ["Windows", "macOS", "Linux", "iOS", "Android"]
    
    print(f"👤 {num_points}個のユーザーアクティビティデータを生成中...")
    
    for i in range(num_points):
        timestamp = datetime.now(timezone.utc) - timedelta(
            minutes=random.randint(0, 10080)  # 過去1週間
        )
        
        user_id = fake.uuid4()
        session_id = fake.uuid4()[:8]
        action = random.choice(actions)
        
        point = Point("user_activity") \
            .tag("action", action) \
            .tag("browser", random.choice(browsers)) \
            .tag("os", random.choice(os_types)) \
            .tag("country", fake.country_code()) \
            .field("user_id", user_id) \
            .field("session_id", session_id) \
            .field("response_time", random.uniform(50, 2000)) \
            .field("page_load_time", random.uniform(500, 5000)) \
            .field("success", random.choice([True, False])) \
            .time(timestamp)
        
        points.append(point)
        
        if (i + 1) % 50 == 0:
            print(f"  生成済み: {i + 1}/{num_points}")
    
    return points

def write_data_to_influxdb(points: list[Point]) -> None:
    """データをInfluxDBに書き込み"""
    try:
        with InfluxDBClient(url=URL, token=TOKEN, org=ORG) as client:
            write_api = client.write_api(write_options=SYNCHRONOUS)
            
            print(f"📝 InfluxDBに{len(points)}個のデータポイントを書き込み中...")
            
            # バッチで書き込み（パフォーマンス向上）
            batch_size = 100
            for i in range(0, len(points), batch_size):
                batch = points[i:i + batch_size]
                write_api.write(bucket=BUCKET, org=ORG, record=batch)
                print(f"  書き込み済み: {min(i + batch_size, len(points))}/{len(points)}")
                time.sleep(0.1)  # 負荷軽減
            
            print("✅ データ書き込み完了")
            
    except Exception as e:
        print(f"❌ エラー: {e}")
        raise

def main():
    """メイン処理"""
    print("🚀 ダミーデータ生成を開始...")
    print(f"📍 URL: {URL}")
    print(f"🏢 Organization: {ORG}")
    print(f"🪣 Bucket: {BUCKET}")
    print("-" * 50)
    
    try:
        # センサーデータ生成
        sensor_points = generate_sensor_data(1000, 7)
        
        # ユーザーアクティビティデータ生成
        activity_points = generate_user_activity_data(500)
        
        # 全データを結合
        all_points = sensor_points + activity_points
        
        # InfluxDBに書き込み
        write_data_to_influxdb(all_points)
        
        print(f"\n🎉 ダミーデータ生成完了！")
        print(f"📊 総データポイント数: {len(all_points)}")
        print(f"🌡️  センサーデータ: {len(sensor_points)}")
        print(f"👤 ユーザーアクティビティ: {len(activity_points)}")
        print(f"\n🔍 WebUIで確認: {URL}")
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())