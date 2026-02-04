# EXEファイル作成ガイド

## 概要

このガイドでは、ListersFormプロジェクトをWindows実行ファイル（.exe）に変換する方法を説明します。

## 前提条件

- Python 3.11以上がインストールされていること
- 仮想環境（.venv）が作成されていること
- すべての依存パッケージがインストールされていること

## 手順

### ステップ1: 依存パッケージのインストール

```powershell
# 仮想環境をアクティベート
.\.venv\Scripts\activate

# 依存パッケージをインストール（PyInstallerを含む）
pip install -r requirements.txt
```

### ステップ2: EXEファイルのビルド

#### 方法1: バッチスクリプトを使用（推奨）

```powershell
# ビルドスクリプトを実行
.\build_exe.bat
```

#### 方法2: PyInstallerを直接実行

```powershell
# 仮想環境をアクティベート
.\.venv\Scripts\activate

# PyInstallerでビルド
pyinstaller ListersForm.spec
```

または、コマンドラインから直接：

```powershell
pyinstaller --name=ListersForm --onefile --windowed --hidden-import=customtkinter --hidden-import=selenium --hidden-import=pandas --hidden-import=openpyxl --hidden-import=webdriver_manager --collect-all=customtkinter --collect-all=selenium --noconfirm --clean main_gui.py
```

### ステップ3: EXEファイルの確認

ビルドが完了すると、`dist`フォルダに`ListersForm.exe`が作成されます。

```
dist/
  └── ListersForm.exe
```

## 使用方法

### EXEファイルの実行

1. `dist\ListersForm.exe`をダブルクリックして実行
2. または、コマンドプロンプトから実行：
   ```powershell
   .\dist\ListersForm.exe
   ```

### ChromeDriverの設定

EXEファイルを実行する際、ChromeDriverは以下の順序で検索されます：

1. **EXEファイルと同じフォルダ内の`chromedriver.exe`**（推奨）
2. **webdriver-managerによる自動ダウンロード**（初回のみ時間がかかります）

#### 推奨: ローカルChromeDriverを使用

1. `setup_chromedriver.py`を実行してChromeDriverをダウンロード
2. `chromedriver.exe`を`dist`フォルダにコピー
3. EXEファイルと同じフォルダに配置

```
dist/
  ├── ListersForm.exe
  └── chromedriver.exe  ← ここに配置
```

## ヘッドレスモード

**デフォルトでヘッドレスモード（Chrome非表示）が有効になっています。**

- Chromeブラウザは表示されません
- バックグラウンドで実行されます
- GUIは表示されます（フォーム入力の設定とログ確認用）

ヘッドレスモードを無効にするには、GUIの「設定」から「ヘッドレスモード」のチェックを外してください。

## トラブルシューティング

### エラー: "PyInstallerが見つかりません"

```powershell
pip install pyinstaller
```

### エラー: "モジュールが見つかりません"

PyInstallerの`hiddenimports`に追加する必要があります。`ListersForm.spec`ファイルを編集してください。

### EXEファイルが大きい

- `--onefile`オプションを使用しているため、すべての依存関係が1つのファイルに含まれます
- 通常、50-100MB程度のサイズになります

### ChromeDriverが見つからない

1. `chromedriver.exe`をEXEファイルと同じフォルダに配置
2. または、初回実行時に自動ダウンロードを待つ（数分かかる場合があります）

### ログファイルの場所

EXEファイルを実行すると、同じフォルダに`listerform.log`が作成されます。

```
dist/
  ├── ListersForm.exe
  ├── chromedriver.exe
  └── listerform.log  ← 実行時に作成
```

## 配布方法

EXEファイルを他のPCで使用する場合：

1. `ListersForm.exe`をコピー
2. （オプション）`chromedriver.exe`を同じフォルダにコピー
3. そのPCにChromeブラウザがインストールされていることを確認

**注意**: Pythonや仮想環境は不要です。EXEファイルだけで実行できます。

## ビルドオプションの説明

- `--onefile`: 単一のEXEファイルにまとめる
- `--windowed`: コンソールウィンドウを表示しない（GUIアプリ用）
- `--noconfirm`: 既存のビルドファイルを上書き確認しない
- `--clean`: ビルド前に一時ファイルをクリーンアップ
- `--hidden-import`: 自動検出されないモジュールを明示的に含める
- `--collect-all`: パッケージのすべてのサブモジュールを含める

## 参考情報

- PyInstaller公式ドキュメント: https://pyinstaller.org/
- カスタムTkinter: https://customtkinter.tomschimansky.com/
