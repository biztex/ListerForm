@echo off
chcp 65001 >nul
echo ========================================
echo ListersForm EXE ビルド（簡易版）
echo ========================================
echo.

REM 仮想環境をアクティベート
if exist .venv\Scripts\activate.bat (
    call .venv\Scripts\activate.bat
) else (
    echo 警告: 仮想環境が見つかりません。
    pause
    exit /b 1
)

REM PyInstallerをインストール（必要に応じて）
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstallerをインストール中...
    pip install pyinstaller
)

echo.
echo EXEファイルをビルド中（数分かかります）...
echo.

REM 簡易ビルド（specファイルを使用）
pyinstaller ListersForm.spec --clean --noconfirm

if errorlevel 1 (
    echo.
    echo ビルドエラーが発生しました
    pause
    exit /b 1
)

echo.
echo ========================================
echo ビルド完了！
echo ========================================
echo EXEファイル: dist\ListersForm.exe
echo.
pause
