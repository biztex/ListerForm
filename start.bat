@echo off
echo ====================================
echo   ListersForm起動スクリプト
echo ====================================
echo.

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo エラー: 仮想環境が見つかりません！
    echo 次のコマンドを実行してください: python -m venv .venv
    echo その後、依存関係をインストール: pip install -r requirements.txt
    pause
    exit /b 1
)

REM Activate virtual environment
echo 仮想環境をアクティブ化中...
call .venv\Scripts\activate.bat

REM Check if main_gui.py exists
if not exist "main_gui.py" (
    echo エラー: main_gui.pyが見つかりません！
    echo 正しいディレクトリにいることを確認してください。
    pause
    exit /b 1
)

REM Start application
echo ListersFormを起動中...
echo.
python main_gui.py

REM If error occurred
if errorlevel 1 (
    echo.
    echo エラー: アプリケーションの起動に失敗しました！
    echo 詳細はlisterform.logを確認してください。
    pause
)
