@echo off
chcp 65001 >nul
echo ========================================
echo ListersForm EXE ビルドスクリプト
echo ========================================
echo.

REM 仮想環境をアクティベート
if exist .venv\Scripts\activate.bat (
    echo 仮想環境をアクティベート中...
    call .venv\Scripts\activate.bat
) else (
    echo 警告: 仮想環境が見つかりません。システムのPythonを使用します。
)

REM PyInstallerをインストール（必要に応じて）
echo PyInstallerを確認中...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstallerをインストール中...
    pip install pyinstaller
)

echo.
echo EXEファイルをビルド中...
echo これには数分かかる場合があります...
echo.

REM PyInstallerでビルド（specファイルを使用）
echo specファイルを使用してビルド中...
pyinstaller ListersForm.spec

if errorlevel 1 (
    echo.
    echo ========================================
    echo ビルドエラーが発生しました
    echo ========================================
    pause
    exit /b 1
)

echo.
echo ========================================
echo ビルド完了！
echo ========================================
echo.
echo EXEファイルの場所: dist\ListersForm.exe
echo.
echo 注意事項:
echo - ChromeDriverは実行時に自動的にダウンロードされます
echo - または、chromedriver.exeをEXEファイルと同じフォルダに配置してください
echo - ログファイル（listerform.log）はEXEファイルと同じフォルダに作成されます
echo.
pause
