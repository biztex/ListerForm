@echo off
echo ====================================
echo   ListersFormインストールスクリプト
echo ====================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo エラー: Pythonがインストールされていないか、PATHに含まれていません！
    echo python.orgからPython 3.8以上をインストールしてください
    pause
    exit /b 1
)

echo Pythonを検出:
python --version
echo.

REM Check if virtual environment exists
if exist ".venv" (
    echo 仮想環境は既に存在します。
    echo venvの作成をスキップします...
) else (
    echo 仮想環境を作成中...
    python -m venv .venv
    if errorlevel 1 (
        echo エラー: 仮想環境の作成に失敗しました！
        pause
        exit /b 1
    )
    echo 仮想環境を正常に作成しました。
)
echo.

REM Activate virtual environment
echo 仮想環境をアクティブ化中...
call .venv\Scripts\activate.bat
echo.

REM Upgrade pip
echo pipをアップグレード中...
python -m pip install --upgrade pip
echo.

REM Install requirements
echo 依存関係をインストール中...
pip install -r requirements.txt
if errorlevel 1 (
    echo エラー: 依存関係のインストールに失敗しました！
    pause
    exit /b 1
)
echo.

REM Check Chrome installation
echo Google Chromeを確認中...
if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" (
    echo ✓ Google Chromeを発見
) else if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" (
    echo ✓ Google Chromeを発見
) else (
    echo 警告: 標準的な場所でGoogle Chromeが見つかりませんでした！
    echo Chromeがインストールされていることを確認してください。
    echo ダウンロード: https://www.google.com/chrome/
)
echo.

echo ====================================
echo   インストール完了！
echo ====================================
echo.
echo アプリケーションを起動するには、次を実行:
echo   start.bat
echo.
echo または手動で:
echo   .venv\Scripts\activate
echo   python main_gui.py
echo.
pause
