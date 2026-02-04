# -*- mode: python ; coding: utf-8 -*-
# ListersForm EXE ビルド設定ファイル

# Initialize variables (fallback values)
customtkinter_datas = []
customtkinter_binaries = []
customtkinter_hiddenimports = []
selenium_hiddenimports = []
webdriver_manager_datas = []
webdriver_manager_binaries = []
webdriver_manager_hiddenimports = []

# Try to collect additional resources using PyInstaller hooks
try:
    from PyInstaller.utils.hooks import collect_all, collect_submodules
    customtkinter_datas, customtkinter_binaries, customtkinter_hiddenimports = collect_all('customtkinter')
    selenium_hiddenimports = collect_submodules('selenium')
    webdriver_manager_datas, webdriver_manager_binaries, webdriver_manager_hiddenimports = collect_all('webdriver_manager')
except (ImportError, Exception):
    # Fallback if hooks are not available - variables already initialized above
    pass

block_cipher = None

a = Analysis(
    ['main_gui.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('config.py', '.'),
    ] + customtkinter_datas + webdriver_manager_datas,
    hiddenimports=[
        'customtkinter',
        'selenium',
        'pandas',
        'openpyxl',
        'webdriver_manager',
        'PIL',
        'PIL._tkinter_finder',
        'selenium.webdriver.chrome.service',
        'selenium.webdriver.chrome.options',
        'selenium.webdriver.common.by',
        'selenium.webdriver.support.ui',
        'selenium.webdriver.support',
        'selenium.webdriver.support.expected_conditions',
        'selenium.common.exceptions',
        'webdriver_manager.chrome',
        'webdriver_manager.core',
        'webdriver_manager.core.driver',
        'webdriver_manager.core.driver_cache',
        'webdriver_manager.core.os_manager',
        'pandas.io.excel',
        'pandas.io.excel._base',
        'openpyxl.cell',
        'openpyxl.workbook',
        'openpyxl.worksheet',
        'automation_engine',
        'chrome_controller',
        'form_detector',
        'csv_handler',
        'config',
    ] + selenium_hiddenimports + customtkinter_hiddenimports + webdriver_manager_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['matplotlib', 'numpy.distutils', 'scipy', 'IPython'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='ListersForm',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # GUIアプリケーションなのでコンソールを表示しない
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
