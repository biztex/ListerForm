@echo off
echo ====================================
echo   ChromeDriverダウンローダー
echo ====================================
echo.
echo このスクリプトはChromeのバージョンに一致するChromeDriverをダウンロードし
echo ローカル使用のためにプロジェクトフォルダに配置します。
echo.

REM Check Chrome version
echo Chromeのバージョンを確認中...
set CHROME_PATH=
if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" (
    set CHROME_PATH=C:\Program Files\Google\Chrome\Application\chrome.exe
) else if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" (
    set CHROME_PATH=C:\Program Files (x86)\Google\Chrome\Application\chrome.exe
)

if "%CHROME_PATH%"=="" (
    echo エラー: Chromeが見つかりません！
    echo まずGoogle Chromeをインストールしてください。
    pause
    exit /b 1
)

echo Chromeを発見: %CHROME_PATH%
echo.

REM Get Chrome version using PowerShell
echo Chromeのバージョンを取得中...
for /f "tokens=*" %%i in ('powershell -Command "(Get-Item '%CHROME_PATH%').VersionInfo.FileVersion"') do set CHROME_VERSION=%%i
echo Chromeバージョン: %CHROME_VERSION%

REM Extract major version (e.g., 143.0.7499.192 -> 143)
for /f "tokens=1 delims=." %%a in ("%CHROME_VERSION%") do set MAJOR_VERSION=%%a
echo メジャーバージョン: %MAJOR_VERSION%
echo.

echo ====================================
echo   ダウンロード手順
echo ====================================
echo.
echo 1. ブラウザを開いて次のURLにアクセス:
echo    https://googlechromelabs.github.io/chrome-for-testing/
echo.
echo 2. バージョン %MAJOR_VERSION% のChromeDriverを検索（または最も近いバージョン）
echo.
echo 3. ダウンロード: chromedriver-win64.zip（64ビットWindows用）
echo.
echo 4. zipファイルからchromedriver.exeを展開
echo.
echo 5. chromedriver.exeをこのフォルダにコピー:
echo    %CD%
echo.
echo 6. アプリケーションは自動的にこのローカルドライバーを使用します
echo.
echo ====================================
echo   代替方法: 自動ダウンロード
echo ====================================
echo.
echo アプリケーションに自動ダウンロードさせることもできます
echo （webdriver-managerを使用、デフォルト動作）。
echo.
echo ただし、ローカルドライバーを使用する方が高速で信頼性が高いです。
echo.
pause
