#!/usr/bin/env python3
"""
集計処理・分析スクリプト
InfluxDBのデータに対する様々な集計処理とデータ分析
"""

from datetime import datetime, timedelta, timezone
from influxdb_client import InfluxDBClient
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Any
import sys

# InfluxDB接続設定
URL = "http://localhost:8086"
TOKEN = "mytoken"
ORG = "myorg"
BUCKET = "mybucket"

class InfluxDBAnalytics:
    def __init__(self):
        self.client = InfluxDBClient(url=URL, token=TOKEN, org=ORG)
        self.query_api = self.client.query_api()
    
    def execute_query_to_dataframe(self, query: str) -> pd.DataFrame:
        """クエリを実行してDataFrameで結果を返す"""
        try:
            tables = self.query_api.query(query, org=ORG)
            
            data = []
            for table in tables:
                for record in table.records:
                    row = {
                        'time': record.get_time(),
                        'measurement': record.get_measurement(),
                        'field': record.get_field(),
                        'value': record.get_value()
                    }
                    # タグも追加
                    for key, value in record.values.items():
                        if key not in ['_measurement', '_field', '_value', '_time', '_start', '_stop']:
                            row[key] = value
                    data.append(row)
            
            return pd.DataFrame(data)
        except Exception as e:
            print(f"❌ クエリ実行エラー: {e}")
            return pd.DataFrame()
    
    def sensor_data_summary(self) -> Dict[str, Any]:
        """センサーデータの基本統計"""
        print("📊 センサーデータの基本統計を計算中...")
        
        query = f'''
        from(bucket: "{BUCKET}")
        |> range(start: -24h)
        |> filter(fn: (r) => r._measurement == "sensor_data")
        |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
        '''
        
        df = self.execute_query_to_dataframe(query)
        
        if df.empty:
            print("⚠️  センサーデータが見つかりません")
            return {}
        
        summary = {}
        
        # センサータイプ別の統計
        if 'sensor_type' in df.columns and 'value' in df.columns:
            sensor_stats = df.groupby('sensor_type')['value'].agg([
                'count', 'mean', 'std', 'min', 'max'
            ]).round(2)
            
            summary['sensor_statistics'] = sensor_stats
            print("🌡️  センサータイプ別統計:")
            print(sensor_stats.to_string())
        
        # 場所別の統計
        if 'location' in df.columns:
            location_stats = df.groupby('location')['value'].agg([
                'count', 'mean'
            ]).round(2)
            
            summary['location_statistics'] = location_stats
            print("\n📍 場所別統計:")
            print(location_stats.to_string())
        
        return summary
    
    def hourly_aggregation(self) -> pd.DataFrame:
        """時間別集計"""
        print("\n⏰ 時間別集計を実行中...")
        
        query = f'''
        from(bucket: "{BUCKET}")
        |> range(start: -24h)
        |> filter(fn: (r) => r._measurement == "sensor_data")
        |> filter(fn: (r) => r.sensor_type == "temperature")
        |> aggregateWindow(every: 1h, fn: mean, createEmpty: false)
        |> group(columns: ["location"])
        '''
        
        df = self.execute_query_to_dataframe(query)
        
        if not df.empty:
            # 時間別集計結果を表示
            hourly_data = df.pivot_table(
                index='time', 
                columns='location', 
                values='value', 
                aggfunc='mean'
            ).round(2)
            
            print("🌡️  時間別平均温度:")
            print(hourly_data.head(10).to_string())
            
            return hourly_data
        else:
            print("⚠️  時間別集計データが見つかりません")
            return pd.DataFrame()
    
    def user_activity_analysis(self) -> Dict[str, Any]:
        """ユーザーアクティビティ分析"""
        print("\n👤 ユーザーアクティビティ分析中...")
        
        # アクション別カウント
        action_query = f'''
        from(bucket: "{BUCKET}")
        |> range(start: -24h)
        |> filter(fn: (r) => r._measurement == "user_activity")
        |> group(columns: ["action"])
        |> count()
        '''
        
        action_df = self.execute_query_to_dataframe(action_query)
        
        analysis = {}
        
        if not action_df.empty:
            action_counts = action_df.groupby('action')['value'].sum().sort_values(ascending=False)
            analysis['action_counts'] = action_counts
            
            print("🎯 アクション別カウント:")
            print(action_counts.to_string())
        
        # ブラウザ別分析
        browser_query = f'''
        from(bucket: "{BUCKET}")
        |> range(start: -24h)
        |> filter(fn: (r) => r._measurement == "user_activity")
        |> group(columns: ["browser"])
        |> count()
        '''
        
        browser_df = self.execute_query_to_dataframe(browser_query)
        
        if not browser_df.empty:
            browser_counts = browser_df.groupby('browser')['value'].sum().sort_values(ascending=False)
            analysis['browser_counts'] = browser_counts
            
            print("\n🌐 ブラウザ別カウント:")
            print(browser_counts.to_string())
        
        # レスポンス時間分析
        response_query = f'''
        from(bucket: "{BUCKET}")
        |> range(start: -24h)
        |> filter(fn: (r) => r._measurement == "user_activity")
        |> filter(fn: (r) => r._field == "response_time")
        |> group(columns: ["action"])
        |> mean()
        '''
        
        response_df = self.execute_query_to_dataframe(response_query)
        
        if not response_df.empty:
            response_times = response_df.groupby('action')['value'].mean().round(2)
            analysis['avg_response_times'] = response_times
            
            print("\n⚡ アクション別平均レスポンス時間 (ms):")
            print(response_times.to_string())
        
        return analysis
    
    def anomaly_detection(self) -> List[Dict[str, Any]]:
        """異常値検出"""
        print("\n🚨 異常値検出を実行中...")
        
        query = f'''
        from(bucket: "{BUCKET}")
        |> range(start: -24h)
        |> filter(fn: (r) => r._measurement == "sensor_data")
        |> filter(fn: (r) => r._field == "value")
        |> group(columns: ["sensor_type", "location"])
        '''
        
        df = self.execute_query_to_dataframe(query)
        
        anomalies = []
        
        if not df.empty:
            for (sensor_type, location), group in df.groupby(['sensor_type', 'location']):
                if len(group) < 10:  # データが少ない場合はスキップ
                    continue
                
                values = group['value'].astype(float)
                
                # IQRを使った異常値検出
                Q1 = values.quantile(0.25)
                Q3 = values.quantile(0.75)
                IQR = Q3 - Q1
                
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outliers = group[(values < lower_bound) | (values > upper_bound)]
                
                if not outliers.empty:
                    for _, outlier in outliers.iterrows():
                        anomalies.append({
                            'sensor_type': sensor_type,
                            'location': location,
                            'time': outlier['time'],
                            'value': outlier['value'],
                            'expected_range': f"{lower_bound:.2f} - {upper_bound:.2f}"
                        })
        
        if anomalies:
            print(f"🚨 {len(anomalies)}個の異常値を検出:")
            for anomaly in anomalies[:10]:  # 最初の10個を表示
                print(f"  {anomaly['sensor_type']} @ {anomaly['location']}: "
                      f"{anomaly['value']:.2f} (期待範囲: {anomaly['expected_range']})")
        else:
            print("✅ 異常値は検出されませんでした")
        
        return anomalies
    
    def data_quality_check(self) -> Dict[str, Any]:
        """データ品質チェック"""
        print("\n🔍 データ品質をチェック中...")
        
        quality_report = {}
        
        # データ収集状況チェック
        coverage_query = f'''
        from(bucket: "{BUCKET}")
        |> range(start: -24h)
        |> filter(fn: (r) => r._measurement == "sensor_data")
        |> group(columns: ["device_id", "sensor_type"])
        |> count()
        '''
        
        coverage_df = self.execute_query_to_dataframe(coverage_query)
        
        if not coverage_df.empty:
            # デバイス別データ収集状況
            device_coverage = coverage_df.groupby('device_id')['value'].sum().sort_values(ascending=False)
            quality_report['device_coverage'] = device_coverage
            
            print("📱 デバイス別データ収集数:")
            print(device_coverage.head(10).to_string())
            
            # データ欠損チェック
            expected_points_per_device = 24 * 12  # 1時間に12ポイント想定
            low_data_devices = device_coverage[device_coverage < expected_points_per_device * 0.5]
            
            if not low_data_devices.empty:
                quality_report['low_data_devices'] = low_data_devices
                print(f"\n⚠️  データが少ないデバイス ({len(low_data_devices)}台):")
                print(low_data_devices.to_string())
        
        # エラー状態の確認
        error_query = f'''
        from(bucket: "{BUCKET}")
        |> range(start: -24h)
        |> filter(fn: (r) => r._measurement == "sensor_data")
        |> filter(fn: (r) => r._field == "status")
        |> filter(fn: (r) => r._value == "error")
        |> count()
        '''
        
        error_df = self.execute_query_to_dataframe(error_query)
        
        if not error_df.empty and error_df['value'].sum() > 0:
            total_errors = error_df['value'].sum()
            quality_report['total_errors'] = total_errors
            print(f"\n❌ エラー状態のデータポイント数: {total_errors}")
        else:
            print("\n✅ エラー状態のデータはありません")
        
        return quality_report
    
    def generate_summary_report(self) -> Dict[str, Any]:
        """総合分析レポート生成"""
        print("\n📋 総合分析レポートを生成中...")
        
        report = {
            'generated_at': datetime.now(timezone.utc).isoformat(),
            'analysis_period': '24時間',
        }
        
        # 各分析を実行
        report['sensor_summary'] = self.sensor_data_summary()
        report['user_activity'] = self.user_activity_analysis()
        report['anomalies'] = self.anomaly_detection()
        report['data_quality'] = self.data_quality_check()
        
        print("\n📊 総合分析レポート完了")
        
        return report
    
    def close(self):
        """接続を閉じる"""
        self.client.close()

def main():
    """メイン処理"""
    print("🚀 InfluxDB集計・分析処理を開始...")
    print(f"📍 URL: {URL}")
    print(f"🏢 Organization: {ORG}")
    print(f"🪣 Bucket: {BUCKET}")
    print("=" * 60)
    
    analytics = InfluxDBAnalytics()
    
    try:
        # 総合分析レポート生成
        report = analytics.generate_summary_report()
        
        # 時間別集計も実行
        hourly_data = analytics.hourly_aggregation()
        
        print("\n🎉 分析処理が完了しました！")
        print(f"📊 分析結果をreport変数に保存しました")
        
        return 0
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        return 1
    finally:
        analytics.close()

if __name__ == "__main__":
    exit(main())