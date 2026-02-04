@echo off
echo ====================================
echo   ChromeDriverキャッシュ修正
echo ====================================
echo.

echo このスクリプトはChromeDriverキャッシュをクリアします
echo これにより正しく再ダウンロードできるようになります。
echo.

pause

echo.
echo ChromeDriverキャッシュをクリア中...
if exist "%USERPROFILE%\.wdm" (
    rmdir /s /q "%USERPROFILE%\.wdm"
    echo キャッシュを正常にクリアしました！
) else (
    echo キャッシュフォルダが見つかりません（既にクリアされている可能性があります）。
)

echo.
echo ====================================
echo   キャッシュをクリアしました！
echo ====================================
echo.
echo 次のステップ:
echo 1. ListersFormアプリケーションを再起動してください
echo 2. ChromeDriverが自動的に再ダウンロードされます
echo 3. エラーが解決されるはずです
echo.
pause
