#!/usr/bin/env python3
"""
統合テストスクリプト
全ての機能を自動実行してテスト結果を報告
"""

import subprocess
import sys
import time
from datetime import datetime

def run_command(command: str, description: str) -> tuple[bool, str]:
    """コマンドを実行して結果を返す"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(
            ["bash", "-c", f"source .venv/bin/activate && {command}"],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            print(f"✅ {description} - 成功")
            return True, result.stdout
        else:
            print(f"❌ {description} - 失敗")
            print(f"エラー出力: {result.stderr}")
            return False, result.stderr
            
    except subprocess.TimeoutExpired:
        print(f"⏰ {description} - タイムアウト")
        return False, "タイムアウト"
    except Exception as e:
        print(f"❌ {description} - 例外: {e}")
        return False, str(e)

def check_influxdb_status() -> bool:
    """InfluxDBの動作状況を確認"""
    print("🔍 InfluxDBの動作状況を確認中...")
    
    try:
        result = subprocess.run(
            ["curl", "-s", "http://localhost:8086/ping"],
            capture_output=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print("✅ InfluxDBは正常に動作しています")
            return True
        else:
            print("❌ InfluxDBに接続できません")
            return False
            
    except Exception as e:
        print(f"❌ InfluxDB状況確認エラー: {e}")
        return False

def main():
    """統合テストのメイン処理"""
    print("🚀 InfluxDB統合テストを開始...")
    print(f"⏰ 開始時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    # テスト結果を記録
    test_results = []
    
    # 1. InfluxDBの動作確認
    if not check_influxdb_status():
        print("❌ InfluxDBが動作していません。先にInfluxDBを起動してください。")
        print("実行コマンド: ./scripts/start-influxdb.sh")
        return 1
    
    # 2. 基本接続テスト
    success, output = run_command(
        "python scripts/test_connection.py",
        "基本接続テスト"
    )
    test_results.append(("基本接続テスト", success))
    
    if not success:
        print("❌ 基本接続に失敗しました。設定を確認してください。")
        return 1
    
    # 3. ダミーデータ生成テスト
    success, output = run_command(
        "python scripts/generate_dummy_data.py",
        "ダミーデータ生成"
    )
    test_results.append(("ダミーデータ生成", success))
    
    # データ生成後少し待機
    if success:
        print("⏳ データが確実に書き込まれるまで待機中...")
        time.sleep(3)
    
    # 4. 集計・分析処理テスト
    success, output = run_command(
        "python scripts/analytics.py",
        "集計・分析処理"
    )
    test_results.append(("集計・分析処理", success))
    
    # 5. CRUD操作テスト（非対話的に実行）
    print("🔄 CRUD操作テスト（非対話モード）...")
    try:
        # CRUDスクリプトを非対話的に実行するための簡単なテスト
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__)))
        from crud_operations import InfluxDBCRUD
        
        crud = InfluxDBCRUD()
        
        # Create
        print("  📝 CREATE操作テスト...")
        crud.create_data()
        
        # Read
        print("  📖 READ操作テスト...")
        df = crud.read_data()
        
        # Update
        print("  🔄 UPDATE操作テスト...")
        crud.update_data()
        
        crud.close()
        
        print("✅ CRUD操作テスト - 成功")
        test_results.append(("CRUD操作", True))
        
    except Exception as e:
        print(f"❌ CRUD操作テスト - 失敗: {e}")
        test_results.append(("CRUD操作", False))
    
    # テスト結果サマリー
    print("\n" + "=" * 60)
    print("📊 統合テスト結果サマリー")
    print("=" * 60)
    
    passed_tests = 0
    total_tests = len(test_results)
    
    for test_name, success in test_results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status:10} {test_name}")
        if success:
            passed_tests += 1
    
    print("-" * 60)
    print(f"結果: {passed_tests}/{total_tests} テストが成功")
    print(f"成功率: {(passed_tests/total_tests)*100:.1f}%")
    
    if passed_tests == total_tests:
        print("🎉 すべてのテストが成功しました！")
        print("\n次のステップ:")
        print("1. WebUI (http://localhost:8086) でデータを確認")
        print("2. 個別スクリプトを実行して詳細を確認")
        print("3. 独自のクエリや分析を試してみる")
        return 0
    else:
        print("⚠️  一部のテストが失敗しました。ログを確認してください。")
        return 1

if __name__ == "__main__":
    exit(main())