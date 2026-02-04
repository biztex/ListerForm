"""
CustomTkinterを使用したメインGUIアプリケーション
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import logging
import json
import os
import sys
from datetime import time as dt_time
from automation_engine import AutomationEngine
import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('listerform.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Set appearance
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

SETTINGS_FILENAME = "listersform_settings.json"


def _settings_file_path() -> str:
    """
    設定ファイルの保存先
    - 開発時: このファイルと同じフォルダ
    - ビルド後(EXE): 実行ファイル(exe)と同じフォルダ
    """
    if getattr(sys, "frozen", False):
        # PyInstaller などでビルドされた EXE
        base_dir = os.path.dirname(sys.executable)
    else:
        # 通常の Python 実行
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, SETTINGS_FILENAME)


def _time_to_str(t) -> str:
    if isinstance(t, dt_time):
        return t.strftime("%H:%M")
    if isinstance(t, str):
        return t
    return ""


def _str_to_time(s: str, fallback: dt_time) -> dt_time:
    try:
        if not s:
            return fallback
        hh, mm = map(int, s.strip().split(":"))
        return dt_time(hh, mm)
    except Exception:
        return fallback


def _serialize_engine_state(engine: AutomationEngine) -> dict:
    cfg = engine.config.copy()
    # dt_time is not JSON serializable → store as "HH:MM"
    cfg["time_restriction_start"] = _time_to_str(cfg.get("time_restriction_start"))
    cfg["time_restriction_end"] = _time_to_str(cfg.get("time_restriction_end"))
    return {
        "version": 1,
        "config": cfg,
        "form_data": engine.form_data.copy(),
        "common_message": engine.common_message,
    }


def _apply_loaded_state(engine: AutomationEngine, state: dict) -> None:
    """読み込んだ設定をエンジンに適用（型変換含む）"""
    if not isinstance(state, dict):
        return
    cfg = state.get("config") or {}
    if isinstance(cfg, dict) and cfg:
        # Convert times back to dt_time
        start_fb = engine.config.get("time_restriction_start", dt_time(21, 0))
        end_fb = engine.config.get("time_restriction_end", dt_time(7, 0))
        cfg = cfg.copy()
        cfg["time_restriction_start"] = _str_to_time(cfg.get("time_restriction_start", ""), start_fb)
        cfg["time_restriction_end"] = _str_to_time(cfg.get("time_restriction_end", ""), end_fb)
        engine.set_config(cfg)
    form_data = state.get("form_data") or {}
    if isinstance(form_data, dict) and form_data:
        engine.set_form_data(form_data)
    common_message = state.get("common_message")
    if isinstance(common_message, str):
        engine.set_common_message(common_message)


def save_settings_file(engine: AutomationEngine) -> bool:
    """設定ファイルを作成/更新して保存"""
    try:
        path = _settings_file_path()
        tmp_path = path + ".tmp"
        data = _serialize_engine_state(engine)
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp_path, path)  # atomic on Windows
        logger.info(f"[SETTINGS] saved: {path}")
        return True
    except Exception as e:
        logger.warning(f"[SETTINGS] save failed: {e}")
        return False


def load_settings_file(engine: AutomationEngine) -> bool:
    """設定ファイルがあれば読み込んで適用"""
    path = _settings_file_path()
    if not os.path.exists(path):
        return False
    try:
        with open(path, "r", encoding="utf-8") as f:
            state = json.load(f)
        _apply_loaded_state(engine, state)
        logger.info(f"[SETTINGS] loaded: {path}")
        return True
    except Exception as e:
        logger.warning(f"[SETTINGS] load failed: {e}")
        return False


class ConfigModal(ctk.CTkToplevel):
    """設定モーダルウィンドウ"""
    
    def __init__(self, parent, current_config: dict):
        super().__init__(parent)
        
        self.title("設定")
        self.geometry("600x700")
        self.minsize(550, 400)  # Set minimum size to ensure buttons are visible
        self.config_data = current_config.copy()
        self.result = None
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        
        # Center window
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
    
    def _create_widgets(self):
        # Main container with proper layout management
        # Use grid to ensure buttons stay at bottom
        self.grid_rowconfigure(0, weight=1)  # Scrollable frame expands
        self.grid_rowconfigure(1, weight=0)  # Button frame fixed at bottom
        self.grid_columnconfigure(0, weight=1)
        
        # Scrollable frame - use grid instead of pack for better control
        scroll_frame = ctk.CTkScrollableFrame(self, width=550)
        scroll_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="nsew")
        
        # Direct Mode
        ctk.CTkLabel(scroll_frame, text="ダイレクトモード", font=("Arial", 14, "bold")).pack(anchor="w", pady=(10, 5))
        ctk.CTkLabel(scroll_frame, text="対象URLを直接お問い合わせページとして扱う", 
                    font=("Arial", 11), text_color="gray").pack(anchor="w")
        self.direct_mode_var = ctk.BooleanVar(value=self.config_data['direct_mode'])
        ctk.CTkCheckBox(scroll_frame, text="ダイレクトモードを有効化", 
                       variable=self.direct_mode_var).pack(anchor="w", pady=5)
        
        # Headless Mode
        ctk.CTkLabel(scroll_frame, text="ヘッドレスモード", font=("Arial", 14, "bold")).pack(anchor="w", pady=(15, 5))
        ctk.CTkLabel(scroll_frame, text="Chromeをバックグラウンドで実行（ウィンドウを表示しない）", 
                    font=("Arial", 11), text_color="gray").pack(anchor="w")
        # Default to headless mode (Chrome not displayed)
        # Default to headless mode (Chrome not displayed) for EXE builds
        self.headless_var = ctk.BooleanVar(value=self.config_data.get('headless', True))
        ctk.CTkCheckBox(scroll_frame, text="ヘッドレスモードを有効化", 
                       variable=self.headless_var).pack(anchor="w", pady=5)
        
        # Parallel Processing
        ctk.CTkLabel(scroll_frame, text="並列処理", font=("Arial", 14, "bold")).pack(anchor="w", pady=(15, 5))
        ctk.CTkLabel(scroll_frame, text=f"並列実行数（1-{config.MAX_PARALLEL_COUNT}）", 
                    font=("Arial", 11), text_color="gray").pack(anchor="w")
        self.parallel_var = ctk.IntVar(value=self.config_data['parallel_count'])
        ctk.CTkSlider(scroll_frame, from_=1, to=config.MAX_PARALLEL_COUNT, 
                     variable=self.parallel_var, number_of_steps=config.MAX_PARALLEL_COUNT-1).pack(fill="x", pady=5)
        self.parallel_label = ctk.CTkLabel(scroll_frame, text=f"数: {self.parallel_var.get()}")
        self.parallel_label.pack(anchor="w")
        self.parallel_var.trace_add("write", lambda *args: self.parallel_label.configure(
            text=f"数: {self.parallel_var.get()}"))
        
        # Duplicate Check
        ctk.CTkLabel(scroll_frame, text="重複防止", font=("Arial", 14, "bold")).pack(anchor="w", pady=(15, 5))
        ctk.CTkLabel(scroll_frame, text="以前に成功したURLをスキップする", 
                    font=("Arial", 11), text_color="gray").pack(anchor="w")
        self.duplicate_var = ctk.BooleanVar(value=self.config_data['duplicate_check'])
        ctk.CTkCheckBox(scroll_frame, text="重複チェックを有効化", 
                       variable=self.duplicate_var).pack(anchor="w", pady=5)
        
        # Time Restriction
        ctk.CTkLabel(scroll_frame, text="時間制限", font=("Arial", 14, "bold")).pack(anchor="w", pady=(15, 5))
        ctk.CTkLabel(scroll_frame, text="指定時間中は実行しない（例：21:00-07:00）", 
                    font=("Arial", 11), text_color="gray").pack(anchor="w")
        self.time_restriction_var = ctk.BooleanVar(value=self.config_data['time_restriction_enabled'])
        ctk.CTkCheckBox(scroll_frame, text="時間制限を有効化", 
                       variable=self.time_restriction_var).pack(anchor="w", pady=5)
        
        time_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        time_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(time_frame, text="開始:").pack(side="left", padx=5)
        start_time = self.config_data['time_restriction_start']
        self.time_start_entry = ctk.CTkEntry(time_frame, width=80, 
                                              placeholder_text="HH:MM")
        self.time_start_entry.insert(0, start_time.strftime("%H:%M"))
        self.time_start_entry.pack(side="left", padx=5)
        
        ctk.CTkLabel(time_frame, text="終了:").pack(side="left", padx=5)
        end_time = self.config_data['time_restriction_end']
        self.time_end_entry = ctk.CTkEntry(time_frame, width=80, 
                                            placeholder_text="HH:MM")
        self.time_end_entry.insert(0, end_time.strftime("%H:%M"))
        self.time_end_entry.pack(side="left", padx=5)
        
        # Day Restriction
        ctk.CTkLabel(scroll_frame, text="曜日制限", font=("Arial", 14, "bold")).pack(anchor="w", pady=(15, 5))
        ctk.CTkLabel(scroll_frame, text="指定した曜日は実行しない", 
                    font=("Arial", 11), text_color="gray").pack(anchor="w")
        self.day_restriction_var = ctk.BooleanVar(value=self.config_data['day_restriction_enabled'])
        ctk.CTkCheckBox(scroll_frame, text="曜日制限を有効化", 
                       variable=self.day_restriction_var).pack(anchor="w", pady=5)
        
        day_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        day_frame.pack(fill="x", pady=5)
        
        days = ["月", "火", "水", "木", "金", "土", "日"]
        self.day_vars = []
        for i, day in enumerate(days):
            var = ctk.BooleanVar(value=i in self.config_data['day_restriction_days'])
            self.day_vars.append(var)
            ctk.CTkCheckBox(day_frame, text=day, variable=var, width=60).pack(side="left", padx=2)
        
        # Buttons - use grid to ensure they stay at bottom and are always visible
        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")
        
        ctk.CTkButton(button_frame, text="保存", command=self._save, 
                     width=120, height=35).pack(side="left", padx=10)
        ctk.CTkButton(button_frame, text="キャンセル", command=self.destroy, 
                     width=120, height=35).pack(side="left", padx=10)
    
    def _save(self):
        try:
            # Parse time restrictions
            start_str = self.time_start_entry.get()
            end_str = self.time_end_entry.get()
            
            if self.time_restriction_var.get():
                start_h, start_m = map(int, start_str.split(":"))
                end_h, end_m = map(int, end_str.split(":"))
                start_time = dt_time(start_h, start_m)
                end_time = dt_time(end_h, end_m)
            else:
                start_time = self.config_data['time_restriction_start']
                end_time = self.config_data['time_restriction_end']
            
            # Get selected days
            selected_days = [i for i, var in enumerate(self.day_vars) if var.get()]
            
            # Build result
            self.result = {
                'direct_mode': self.direct_mode_var.get(),
                'headless': self.headless_var.get(),
                'parallel_count': self.parallel_var.get(),
                'duplicate_check': self.duplicate_var.get(),
                'time_restriction_enabled': self.time_restriction_var.get(),
                'time_restriction_start': start_time,
                'time_restriction_end': end_time,
                'day_restriction_enabled': self.day_restriction_var.get(),
                'day_restriction_days': selected_days
            }
            
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("エラー", f"無効な設定: {str(e)}")


class MessageEditorModal(ctk.CTkToplevel):
    """メッセージ編集モーダルウィンドウ"""
    
    def __init__(self, parent, form_data: dict, common_message: str):
        super().__init__(parent)
        
        self.title("フォームデータとメッセージの編集")
        self.geometry("800x900")
        self.minsize(750, 500)  # Set minimum size to ensure buttons are visible
        self.form_data = form_data.copy()
        self.common_message = common_message
        self.result = None
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        
        # Center window
        self.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
    
    def _create_widgets(self):
        # Main container with proper layout management
        # Use grid to ensure buttons stay at bottom
        self.grid_rowconfigure(0, weight=1)  # Scrollable frame expands
        self.grid_rowconfigure(1, weight=0)  # Button frame fixed at bottom
        self.grid_columnconfigure(0, weight=1)
        
        # Scrollable frame - use grid instead of pack for better control
        scroll_frame = ctk.CTkScrollableFrame(self, width=750)
        scroll_frame.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="nsew")
        
        # Company Information
        ctk.CTkLabel(scroll_frame, text="会社情報", 
                    font=("Arial", 16, "bold")).pack(anchor="w", pady=(10, 10))
        
        self.entries = {}
        fields = [
            ("company_name", "会社名 *", True),
            ("department", "部署", False),
            ("full_name", "担当者氏名（姓・名）", False),
            ("last_name", "姓", False),
            ("first_name", "名", False),
            ("full_name_kana", "フリガナ（セイ・メイ）", False),
            ("last_name_kana", "セイ", False),
            ("first_name_kana", "メイ", False),
            ("email", "メールアドレス *", True),
            ("phone", "電話番号", False),
            ("url", "会社URL", False),
            ("postal_code", "郵便番号", False),
            ("prefecture", "都道府県", False),
            ("city", "市区町村", False),
            ("address", "住所", False),
            ("subject", "件名", False),
        ]
        
        for field_key, label, required in fields:
            frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            frame.pack(fill="x", pady=5)
            
            lbl = ctk.CTkLabel(frame, text=label, width=150, anchor="w")
            lbl.pack(side="left", padx=5)
            
            entry = ctk.CTkEntry(frame, width=550)
            entry.insert(0, self.form_data.get(field_key, ""))
            entry.pack(side="left", padx=5)
            
            self.entries[field_key] = entry
        
        # Common Message
        ctk.CTkLabel(scroll_frame, text="共通メッセージテンプレート", 
                    font=("Arial", 16, "bold")).pack(anchor="w", pady=(20, 10))
        ctk.CTkLabel(scroll_frame, text=f"{config.COMPANY_TAG}タグを使用してサイトごとの会社名を置換できます", 
                    font=("Arial", 11), text_color="gray").pack(anchor="w", pady=5)
        
        self.message_text = ctk.CTkTextbox(scroll_frame, width=750, height=300)
        self.message_text.insert("1.0", self.common_message)
        self.message_text.pack(pady=10)
        
        # Buttons - use grid to ensure they stay at bottom and are always visible
        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")
        
        ctk.CTkButton(button_frame, text="保存", command=self._save, 
                     width=120, height=35).pack(side="left", padx=10)
        ctk.CTkButton(button_frame, text="キャンセル", command=self.destroy, 
                     width=120, height=35).pack(side="left", padx=10)
    
    def _save(self):
        # Validate required fields
        if not self.entries['company_name'].get().strip():
            messagebox.showerror("エラー", "会社名は必須です")
            return
        
        if not self.entries['email'].get().strip():
            messagebox.showerror("エラー", "メールアドレスは必須です")
            return
        
        # Get all data
        form_data = {}
        for key, entry in self.entries.items():
            form_data[key] = entry.get().strip()
        
        message = self.message_text.get("1.0", "end-1c").strip()
        
        self.result = (form_data, message)
        self.destroy()


class ListersFormGUI(ctk.CTk):
    """メインアプリケーションウィンドウ"""
    
    def __init__(self):
        super().__init__()
        
        self.title("ListersForm - フォーム自動送信ツール")
        self.geometry("1400x900")
        
        # Initialize engine
        self.engine = AutomationEngine()
        self.engine.on_progress_update = self._on_progress_update
        self.engine.on_log_update = self._on_log_update
        self.engine.on_status_update = self._on_status_update

        # Load saved settings if available
        self.settings_loaded = load_settings_file(self.engine)
        
        self.csv_loaded = False
        
        self._create_widgets()
        
        # Start status updater
        self._update_status_display()
    
    def _create_widgets(self):
        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Left Sidebar
        self._create_sidebar()
        
        # Main Content Area
        self._create_main_area()
    
    def _create_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=300, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        sidebar.grid_rowconfigure(8, weight=1)
        
        # Title
        ctk.CTkLabel(sidebar, text="ListersForm", 
                    font=("Arial", 24, "bold")).pack(pady=20)
        
        # Load CSV Section
        ctk.CTkLabel(sidebar, text="対象CSVファイル", 
                    font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(10, 5))
        
        self.csv_label = ctk.CTkLabel(sidebar, text="ファイル未読み込み", 
                                       font=("Arial", 11), text_color="gray")
        self.csv_label.pack(anchor="w", padx=20, pady=5)
        
        ctk.CTkButton(sidebar, text="CSV読み込み", command=self._load_csv,
                     width=260, height=35).pack(padx=20, pady=5)
        
        # Progress Section
        ctk.CTkLabel(sidebar, text="進捗", 
                    font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        self.progress_label = ctk.CTkLabel(sidebar, text="0 / 0", 
                                           font=("Arial", 12))
        self.progress_label.pack(anchor="w", padx=20, pady=5)
        
        self.progress_bar = ctk.CTkProgressBar(sidebar, width=260)
        self.progress_bar.pack(padx=20, pady=5)
        self.progress_bar.set(0)
        
        # Statistics
        ctk.CTkLabel(sidebar, text="統計", 
                    font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        stats_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        stats_frame.pack(fill="x", padx=20, pady=5)
        
        self.stats_labels = {}
        for key, label in [("success", "成功:"), ("failed", "失敗:"), ("skipped", "スキップ:")]:
            frame = ctk.CTkFrame(stats_frame, fg_color="transparent")
            frame.pack(fill="x", pady=2)
            ctk.CTkLabel(frame, text=label, width=80, anchor="w").pack(side="left")
            lbl = ctk.CTkLabel(frame, text="0", anchor="e")
            lbl.pack(side="right")
            self.stats_labels[key] = lbl
        
        # Control Buttons
        ctk.CTkLabel(sidebar, text="操作", 
                    font=("Arial", 14, "bold")).pack(anchor="w", padx=20, pady=(20, 5))
        
        self.start_btn = ctk.CTkButton(sidebar, text="開始", command=self._start,
                                       width=260, height=40, fg_color="green", 
                                       hover_color="darkgreen")
        self.start_btn.pack(padx=20, pady=5)
        
        self.pause_btn = ctk.CTkButton(sidebar, text="一時停止", command=self._pause,
                                       width=260, height=40, state="disabled")
        self.pause_btn.pack(padx=20, pady=5)
        
        self.stop_btn = ctk.CTkButton(sidebar, text="停止", command=self._stop,
                                      width=260, height=40, fg_color="red", 
                                      hover_color="darkred", state="disabled")
        self.stop_btn.pack(padx=20, pady=5)

        # Skip Button
        self.skip_btn = ctk.CTkButton(
            sidebar,
            text="スキップ",
            command=self._skip,
            width=260,
            height=40,
            state="disabled",
        )
        self.skip_btn.pack(padx=20, pady=5)
        
        # Settings Buttons
        ctk.CTkButton(sidebar, text="フォームデータとメッセージ編集", 
                     command=self._edit_message,
                     width=260, height=35).pack(padx=20, pady=(20, 5))
        
        ctk.CTkButton(sidebar, text="設定", 
                     command=self._open_config,
                     width=260, height=35).pack(padx=20, pady=5)
        
        # Status at bottom
        self.status_label = ctk.CTkLabel(sidebar, text="状態: 待機中", 
                                         font=("Arial", 12, "bold"))
        self.status_label.pack(side="bottom", pady=20)
    
    def _create_main_area(self):
        main_frame = ctk.CTkFrame(self, corner_radius=0)
        main_frame.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Title
        title_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        title_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(title_frame, text="実行ログ", 
                    font=("Arial", 20, "bold")).pack(side="left")
        
        ctk.CTkButton(title_frame, text="ログクリア", command=self._clear_log,
                     width=100, height=30).pack(side="right")
        
        # Log display
        self.log_text = ctk.CTkTextbox(main_frame, font=("Consolas", 11))
        self.log_text.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Initial log message
        self._log("ListersFormへようこそ！")
        self._log("対象CSV/Excelファイルを読み込み、フォームデータを設定して開始してください。")
        self._log("")
        self._log("【対応形式】")
        self._log("  • 旧形式CSV: URL, オプションメッセージ")
        self._log("  • 新形式CSV/Excel: URL, 第2URL, 会社名, 担当者, メッセージ")
        self._log("  • Excel（.xlsx）: シート2に共通フォーム情報を配置可能")
        self._log("=" * 80)
    
    def _load_csv(self):
        filepath = filedialog.askopenfilename(
            title="対象CSV/Excelファイルを選択",
            filetypes=[
                ("対応ファイル", "*.csv;*.xlsx;*.xls"),
                ("CSVファイル", "*.csv"),
                ("Excelファイル", "*.xlsx;*.xls"),
                ("すべてのファイル", "*.*")
            ]
        )
        
        if not filepath:
            return
        
        success, message, count = self.engine.load_targets(filepath)
        
        if success:
            self.csv_loaded = True
            self.csv_label.configure(text=f"{count}件のデータを読み込み")
            self._log(f"✓ ファイルから{count}件のデータを読み込みました")
            
            # Check if common form data was loaded
            common_data = self.engine.csv_handler.get_common_form_data()
            if common_data:
                self._log("")
                self._log("【シート2データ読み込み確認】")
                self._log(f"✓ 共通フォーム情報: {len(common_data)}個のフィールド")
                
                # Display key fields
                key_fields = ['email', 'phone', 'company_name', 'address', 'postal_code', 'url']
                found_keys = [k for k in key_fields if k in common_data]
                if found_keys:
                    self._log(f"  主要フィールド: {', '.join(found_keys)}")
                
                self._log(f"  すべてのフィールド: {', '.join(list(common_data.keys())[:10])}...")
                self._log("")
            
            messagebox.showinfo("成功", message)
        else:
            self.csv_label.configure(text="読み込み失敗")
            self._log(f"✗ ファイルの読み込みに失敗: {message}")
            messagebox.showerror("エラー", message)
    
    def _start(self):
        if not self.csv_loaded:
            messagebox.showwarning("警告", "まず対象CSVファイルを読み込んでください")
            return
        
        # Check if form data is configured
        if not self.engine.form_data.get('company_name'):
            response = messagebox.askyesno(
                "フォームデータ未設定",
                "フォームデータが設定されていません。今すぐ設定しますか？"
            )
            if response:
                self._edit_message()
                return
            else:
                return
        
        if self.engine.start():
            self.start_btn.configure(state="disabled")
            self.pause_btn.configure(state="normal", text="一時停止")
            self.stop_btn.configure(state="normal")
            self.skip_btn.configure(state="normal")
            self._log("▶ 自動化を開始しました")
        else:
            messagebox.showerror("エラー", "自動化の開始に失敗しました")
    
    def _pause(self):
        status = self.engine.get_status()
        
        if status['is_paused']:
            self.engine.resume()
            self.pause_btn.configure(text="一時停止")
            self._log("▶ 再開しました")
        else:
            self.engine.pause()
            self.pause_btn.configure(text="再開")
            self._log("⏸ 一時停止しました")
    
    def _stop(self):
        self.engine.stop()
        self.start_btn.configure(state="normal")
        self.pause_btn.configure(state="disabled")
        self.stop_btn.configure(state="disabled")
        self.skip_btn.configure(state="disabled")
        self._log("■ 停止中...")
    
    def _skip(self):
        """現在のサイトをスキップ"""
        status = self.engine.get_status()
        if not status['is_running']:
            return
        
        self.engine.skip_current()
        self._log("⏭ 現在のサイトのスキップをリクエストしました")
    
    def _edit_message(self):
        modal = MessageEditorModal(self, self.engine.form_data, self.engine.common_message)
        self.wait_window(modal)
        
        if modal.result:
            form_data, message = modal.result
            self.engine.set_form_data(form_data)
            self.engine.set_common_message(message)
            save_settings_file(self.engine)
            self._log("✓ フォームデータとメッセージを更新しました")
            messagebox.showinfo("成功", "フォームデータとメッセージを正常に更新しました")
    
    def _open_config(self):
        modal = ConfigModal(self, self.engine.config)
        self.wait_window(modal)
        
        if modal.result:
            self.engine.set_config(modal.result)
            save_settings_file(self.engine)
            self._log("✓ 設定を更新しました")
            messagebox.showinfo("成功", "設定を正常に更新しました")
    
    def _clear_log(self):
        self.log_text.delete("1.0", "end")
        self._log("ログをクリアしました")
    
    def _log(self, message: str):
        """ログメッセージを表示に追加"""
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
    
    def _on_log_update(self, message: str):
        """エンジンからのコールバック"""
        self.after(0, lambda: self._log(message))
    
    def _on_progress_update(self, current: int, total: int):
        """エンジンからのコールバック"""
        def update():
            self.progress_label.configure(text=f"{current} / {total}")
            progress = current / total if total > 0 else 0
            self.progress_bar.set(progress)
        
        self.after(0, update)
    
    def _on_status_update(self, status: str):
        """エンジンからのコールバック"""
        self.after(0, lambda: self.status_label.configure(text=f"状態: {status}"))
    
    def _update_status_display(self):
        """定期的な状態更新"""
        status = self.engine.get_status()
        stats = status['statistics']
        
        # Update statistics
        self.stats_labels['success'].configure(text=str(stats['success']))
        self.stats_labels['failed'].configure(text=str(stats['failed']))
        self.stats_labels['skipped'].configure(text=str(stats['skipped']))
        
        # Update button states based on status
        if not status['is_running']:
            if self.start_btn.cget("state") == "disabled":
                self.start_btn.configure(state="normal")
                self.pause_btn.configure(state="disabled")
                self.stop_btn.configure(state="disabled")
                self.skip_btn.configure(state="disabled")
        
        # Schedule next update
        self.after(1000, self._update_status_display)


def main():
    """メインエントリーポイント"""
    app = ListersFormGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
