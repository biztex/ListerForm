"""
ChromeDriverをダウンロードしてプロジェクトフォルダに配置するセットアップスクリプト
このスクリプトは64ビット（win64）ChromeDriverのダウンロードを強制します
"""

import os
import shutil
import sys
import subprocess
import zipfile
import urllib.request

def get_chrome_version():
    """インストールされているChromeのバージョンを取得"""
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Google\Chrome\BLBeacon")
        version, _ = winreg.QueryValueEx(key, "version")
        return version
    except:
        try:
            chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
            if os.path.exists(chrome_path):
                result = subprocess.run([chrome_path, "--version"], capture_output=True, text=True)
                version = result.stdout.strip().split()[-1]
                return version
        except:
            pass
    return None

def download_chromedriver_manual(version):
    """ChromeDriver win64バージョンを手動でダウンロード"""
    print(f"\nChromeDriver {version} (win64) をダウンロード中...")
    
    # Construct download URL
    url = f"https://storage.googleapis.com/chrome-for-testing-public/{version}/win64/chromedriver-win64.zip"
    
    print(f"URL: {url}")
    print("ダウンロード中... (数分かかる場合があります)")
    
    temp_zip = "chromedriver_temp.zip"
    
    try:
        # Download the file
        urllib.request.urlretrieve(url, temp_zip)
        print(f"ダウンロード完了: {temp_zip}")
        
        # Extract the zip
        print("展開中...")
        with zipfile.ZipFile(temp_zip, 'r') as zip_ref:
            zip_ref.extractall("temp_chromedriver")
        
        # Find chromedriver.exe
        for root, dirs, files in os.walk("temp_chromedriver"):
            if "chromedriver.exe" in files:
                source = os.path.join(root, "chromedriver.exe")
                return source
        
        raise Exception("ダウンロードしたzip内でchromedriver.exeが見つかりませんでした")
        
    except Exception as e:
        print(f"手動ダウンロードに失敗しました: {e}")
        if os.path.exists(temp_zip):
            os.remove(temp_zip)
        raise
    finally:
        # Clean up zip file
        if os.path.exists(temp_zip):
            os.remove(temp_zip)

def setup_local_chromedriver():
    """ChromeDriverをダウンロードしてプロジェクトフォルダにコピー"""
    
    print("=" * 60)
    print("  ChromeDriverセットアップスクリプト")
    print("=" * 60)
    print()
    
    # Get project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    target_path = os.path.join(project_dir, "chromedriver.exe")
    
    print(f"プロジェクトディレクトリ: {project_dir}")
    print(f"配置先: {target_path}")
    print()
    
    # Check if already exists
    if os.path.exists(target_path):
        response = input("chromedriver.exeは既に存在します。置き換えますか？ (y/n): ")
        if response.lower() != 'y':
            print("セットアップをキャンセルしました。")
            return
        print("既存のchromedriver.exeを削除中...")
        try:
            os.remove(target_path)
        except Exception as e:
            print(f"ファイルの削除エラー: {e}")
            return
    
    # Get Chrome version
    print("Chromeのバージョンを検出中...")
    chrome_version = get_chrome_version()
    
    if chrome_version:
        print(f"Chromeバージョン: {chrome_version}")
    else:
        print("警告: Chromeのバージョンを検出できませんでした")
        print("最新バージョンのダウンロードを試行中...")
        chrome_version = "143.0.7499.192"  # Default fallback
    
    print()
    print("=" * 60)
    print("  方法1: 手動ダウンロード（win64 - 推奨）")
    print("=" * 60)
    print()
    
    downloaded_path = None
    
    # Try manual download first (ensures win64)
    try:
        downloaded_path = download_chromedriver_manual(chrome_version)
        print(f"正常にダウンロードしました: {downloaded_path}")
    except Exception as manual_error:
        print(f"手動ダウンロードに失敗しました: {manual_error}")
        print()
        print("=" * 60)
        print("  方法2: Webdriver-Manager（フォールバック）")
        print("=" * 60)
        print()
        
        # Fallback to webdriver-manager
        try:
            from webdriver_manager.chrome import ChromeDriverManager
            print("webdriver-manager経由でChromeDriverをダウンロード中...")
            print("数分かかる場合があります...")
            print()
            
            driver_manager = ChromeDriverManager()
            downloaded_path = driver_manager.install()
            print(f"ダウンロード先: {downloaded_path}")
            print()
            
            # Verify downloaded file
            if not os.path.exists(downloaded_path):
                # Try to find chromedriver.exe in the directory
                driver_dir = os.path.dirname(downloaded_path)
                exe_path = os.path.join(driver_dir, "chromedriver.exe")
                if os.path.exists(exe_path):
                    downloaded_path = exe_path
                else:
                    # Search for chromedriver.exe
                    for root, dirs, files in os.walk(driver_dir):
                        if "chromedriver.exe" in files:
                            downloaded_path = os.path.join(root, "chromedriver.exe")
                            break
            
            if not os.path.exists(downloaded_path):
                print("エラー: ダウンロード後にChromeDriver実行ファイルが見つかりませんでした！")
                print(f"検索先: {os.path.dirname(downloaded_path)}")
                return
                
        except Exception as wdm_error:
            print(f"webdriver-managerも失敗しました: {wdm_error}")
            print()
            print("手動ダウンロードが必要です:")
            print(f"1. 次のURLにアクセス: https://googlechromelabs.github.io/chrome-for-testing/")
            print(f"2. ChromeDriverバージョンを検索: {chrome_version}")
            print(f"3. ダウンロード: chromedriver-win64.zip（64ビット版）")
            print(f"4. chromedriver.exeを展開: {target_path}")
            return
    
    if not downloaded_path or not os.path.exists(downloaded_path):
        print("エラー: ChromeDriverのダウンロードに失敗しました！")
        return
    
    # Copy to project folder
    try:
        print(f"\nChromeDriverをプロジェクトフォルダにコピー中...")
        shutil.copy2(downloaded_path, target_path)
        
        # Clean up temporary files
        if os.path.exists("temp_chromedriver"):
            print("一時ファイルをクリーンアップ中...")
            shutil.rmtree("temp_chromedriver", ignore_errors=True)
        
        # Verify copy
        if os.path.exists(target_path):
            file_size = os.path.getsize(target_path)
            print()
            print("=" * 60)
            print("  セットアップ完了！")
            print("=" * 60)
            print()
            print(f"✅ ChromeDriverのインストールに成功しました！")
            print(f"   配置先: {target_path}")
            print(f"   サイズ: {file_size / 1024 / 1024:.2f} MB")
            print(f"   アーキテクチャ: 64ビット（win64）")
            print()
            print("アプリケーションは今後、このローカルドライバーを使用します")
            print("毎回ダウンロードする必要はありません。")
            print()
        else:
            print("エラー: ChromeDriverのコピーに失敗しました！")
            # Clean up on failure
            if os.path.exists("temp_chromedriver"):
                shutil.rmtree("temp_chromedriver", ignore_errors=True)
            
    except Exception as e:
        print()
        print("=" * 60)
        print("  セットアップ失敗！")
        print("=" * 60)
        print()
        print(f"エラー: {str(e)}")
        print()
        print("トラブルシューティング:")
        print("1. インターネット接続を確認")
        print("2. Chromeがインストールされているか確認")
        print("3. 管理者として実行を試す")
        print("4. ウイルス対策ソフトの設定を確認")
        print("5. 手動ダウンロード: https://googlechromelabs.github.io/chrome-for-testing/")
        print("   - ダウンロード: chromedriver-win64.zip（64ビット版）")
        print(f"   - 展開先: {target_path}")
        print()
        
        # Clean up temporary files
        if os.path.exists("temp_chromedriver"):
            shutil.rmtree("temp_chromedriver", ignore_errors=True)

if __name__ == "__main__":
    try:
        setup_local_chromedriver()
    except KeyboardInterrupt:
        print("\n\nセットアップがユーザーによってキャンセルされました。")
    except Exception as e:
        print(f"\n\n予期しないエラー: {str(e)}")
        import traceback
        traceback.print_exc()
    
    input("\nEnterキーを押して終了...")
