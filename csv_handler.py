"""
CSV入出力ハンドラー
"""

import pandas as pd
import logging
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import os
import config

logger = logging.getLogger(__name__)


class CSVHandler:
    """対象CSVの読み込みと結果CSVの書き込みを処理"""
    
    def __init__(self):
        self.input_data: List[Dict] = []
        self.results: List[Dict] = []
        self.output_filepath: Optional[str] = None
        self.processed_urls: set = set()
        self.common_form_data: Dict = {}  # Common form data from sheet 2
    
    def load_target_csv(self, filepath: str) -> Tuple[bool, str, int]:
        """
        対象CSV/Excelを読み込み
        
        新形式（Excel/CSV）:
        シート1（またはCSV）:
          列1: お問い合わせフォームURL（必須）
          列2: オプションの第2連絡先URL
          列3: 会社名
          列4: 受信者名
          列5: カスタマイズされた連絡メッセージ
        
        シート2（Excelの場合）:
          共通フォーム情報（キー・値ペア）
        
        旧形式CSV（後方互換性）:
          列A: サイトのメインURL（必須）
          列B: お問い合わせフォームに送信するメッセージ内容（オプション）
          
          動作:
          - 列Bが存在し、値がある場合: その行の列Bのメッセージ内容を使用
          - 列Bが存在しない、または空の場合: 設定情報の共通メッセージ内容を使用
        
        戻り値: (成功, メッセージ, 件数)
        """
        try:
            # Check file extension
            file_ext = os.path.splitext(filepath)[1].lower()
            
            if file_ext in ['.xlsx', '.xls']:
                # Excel file - new format
                return self._load_excel_format(filepath)
            else:
                # CSV file - try both new and old format
                return self._load_csv_format(filepath)
            
        except Exception as e:
            logger.error(f"CSV/Excel読み込みエラー: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return False, f"エラー: {str(e)}", 0
    
    def _load_excel_format(self, filepath: str) -> Tuple[bool, str, int]:
        """Excel形式を読み込み（列A=URL, 列B=メッセージ内容）"""
        try:
            logger.info(f"Excel形式として読み込み中: {filepath}")
            
            # Read first sheet (company data)
            df_companies = pd.read_excel(filepath, sheet_name=0, header=None)
            
            # Try to read second sheet (common form data)
            try:
                df_form = pd.read_excel(filepath, sheet_name=1, header=None)
                self._parse_common_form_data(df_form)
                logger.info(f"シート2から共通フォーム情報を読み込みました")
            except Exception as e:
                logger.warning(f"シート2の読み込みに失敗しました（オプション）: {str(e)}")
                self.common_form_data = {}
            
            # Always use old format: Column A = URL, Column B = message content (optional)
            logger.info("Excel形式: 列A=URL, 列B=メッセージ内容")
            return self._parse_old_csv_format(df_companies)
            
        except Exception as e:
            logger.error(f"Excel読み込みエラー: {str(e)}")
            raise
    
    def _load_csv_format(self, filepath: str) -> Tuple[bool, str, int]:
        """
        CSV形式を読み込み（新形式または旧形式）
        
        形式の検出:
        - 3列以上: 新形式（列1=URL, 列2=第2URL, 列3=会社名, 列4=担当者名, 列5=カスタムメッセージ）
        - 1-2列: 旧形式（列A=メインURL, 列B=メッセージ内容（オプション））
        """
        try:
            logger.info(f"CSV形式として読み込み中: {filepath}")
            
            # Try reading CSV with different encodings
            encodings = ['utf-8', 'utf-8-sig', 'shift-jis', 'cp932']
            df = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(filepath, encoding=encoding, header=None)
                    logger.info(f"エンコーディング {encoding} で読み込み成功")
                    break
                except UnicodeDecodeError:
                    continue
            
            if df is None:
                return False, "サポートされているエンコーディングでCSVを読み込めませんでした", 0
            
            # Detect format based on number of columns
            if df.shape[1] >= 3:
                # New format (3+ columns)
                logger.info("新形式CSVとして検出（3列以上）")
                return self._parse_company_data(df, "CSV")
            else:
                # Old format (1-2 columns): Column A = main URL, Column B = message content (optional)
                logger.info("旧形式CSVとして検出（1-2列）")
                return self._parse_old_csv_format(df)
            
        except Exception as e:
            logger.error(f"CSV読み込みエラー: {str(e)}")
            raise
    
    def _parse_company_data(self, df: pd.DataFrame, format_type: str) -> Tuple[bool, str, int]:
        """会社データを解析（新形式）"""
        try:
            logger.info(f"{format_type}から会社データを解析中...")
            
            if df.shape[1] < 1:
                return False, "CSVには少なくとも1列（URL）が必要です", 0
            
            # Parse data
            self.input_data = []
            skipped_count = 0
            
            for idx, row in df.iterrows():
                # Column 1: Primary URL (required)
                url = str(row[0]).strip() if pd.notna(row[0]) else ""
                
                if not url or url.lower() in ['url', 'お問い合わせurl', '問い合わせurl']:  # Skip header or empty
                    skipped_count += 1
                    continue
                
                # Column 2: Secondary URL (optional)
                secondary_url = ""
                if df.shape[1] >= 2 and pd.notna(row[1]):
                    secondary_url = str(row[1]).strip()
                
                # Column 3: Company name (optional)
                company_name = ""
                if df.shape[1] >= 3 and pd.notna(row[2]):
                    company_name = str(row[2]).strip()
                
                # Column 4: Recipient name (optional)
                recipient_name = ""
                if df.shape[1] >= 4 and pd.notna(row[3]):
                    recipient_name = str(row[3]).strip()
                
                # Column 5: Custom message (optional)
                custom_message = ""
                if df.shape[1] >= 5 and pd.notna(row[4]):
                    custom_message = str(row[4]).strip()
                
                self.input_data.append({
                    'url': url,
                    'secondary_url': secondary_url,
                    'company_name': company_name,
                    'recipient_name': recipient_name,
                    'custom_message': custom_message,
                    'index': idx
                })
            
            logger.info(f"{format_type}から{len(self.input_data)}件の会社データを読み込みました（{skipped_count}件スキップ）")
            return True, f"{len(self.input_data)}件の会社データを読み込みました", len(self.input_data)
            
        except Exception as e:
            logger.error(f"会社データ解析エラー: {str(e)}")
            raise
    
    def _parse_common_form_data(self, df: pd.DataFrame):
        """共通フォームデータを解析（シート2）"""
        try:
            logger.info("共通フォームデータを解析中...")
            
            self.common_form_data = {}
            
            for idx, row in df.iterrows():
                # Assume key-value pairs in first two columns
                if pd.notna(row[0]):
                    key = str(row[0]).strip()
                    value = str(row[1]).strip() if len(row) > 1 and pd.notna(row[1]) else ""
                    
                    # Skip empty values
                    if not value:
                        continue
                    
                    # Map common field names (more comprehensive mapping)
                    key_lower = key.lower()
                    
                    # Email
                    if any(k in key_lower for k in ['mail', 'メール', 'email', 'e-mail']):
                        self.common_form_data['email'] = value
                        logger.debug(f"  マッピング: {key} -> email = {value}")
                    
                    # Phone
                    elif any(k in key_lower for k in ['tel', '電話', 'phone', '会社電話', '連絡先電話']):
                        self.common_form_data['phone'] = value
                        logger.debug(f"  マッピング: {key} -> phone = {value}")
                    
                    # Company name
                    elif any(k in key_lower for k in ['会社名', '企業名', '社名', 'company', '法人名']):
                        self.common_form_data['company_name'] = value
                        logger.debug(f"  マッピング: {key} -> company_name = {value}")
                    
                    # Department
                    elif any(k in key_lower for k in ['部署', '部門', 'department', 'division']):
                        self.common_form_data['department'] = value
                        logger.debug(f"  マッピング: {key} -> department = {value}")
                    
                    # Postal code
                    elif any(k in key_lower for k in ['郵便', 'postal', 'zip', '〒', '郵便番号']):
                        self.common_form_data['postal_code'] = value
                        logger.debug(f"  マッピング: {key} -> postal_code = {value}")
                    
                    # Prefecture
                    elif any(k in key_lower for k in ['都道府県', 'prefecture', '県']):
                        self.common_form_data['prefecture'] = value
                        logger.debug(f"  マッピング: {key} -> prefecture = {value}")
                    
                    # City
                    elif any(k in key_lower for k in ['市区町村', '市', '区', '町', '村', 'city']):
                        self.common_form_data['city'] = value
                        logger.debug(f"  マッピング: {key} -> city = {value}")
                    
                    # Address
                    elif any(k in key_lower for k in ['住所', 'address', '番地', '所在地']):
                        self.common_form_data['address'] = value
                        logger.debug(f"  マッピング: {key} -> address = {value}")
                    
                    # URL
                    elif any(k in key_lower for k in ['url', 'website', 'ホームページ', 'web', '会社url']):
                        self.common_form_data['url'] = value
                        logger.debug(f"  マッピング: {key} -> url = {value}")
                    
                    # Subject
                    elif any(k in key_lower for k in ['件名', 'subject', 'title', 'タイトル', '表題']):
                        self.common_form_data['subject'] = value
                        logger.debug(f"  マッピング: {key} -> subject = {value}")
                    
                    # Representative name
                    elif any(k in key_lower for k in ['代表', '代表者', '社長', '代表取締役', 'representative', 'ceo']):
                        # Could be mapped to full_name if no other name is set
                        self.common_form_data['representative_name'] = value
                        logger.debug(f"  マッピング: {key} -> representative_name = {value}")
                    
                    # Inquiry hours (for reference, not typically a form field)
                    elif any(k in key_lower for k in ['問い合わせ', '受付時間', '営業時間', '可能時間']):
                        self.common_form_data['inquiry_hours'] = value
                        logger.debug(f"  マッピング: {key} -> inquiry_hours = {value}")
                    
                    # Business type/industry
                    elif any(k in key_lower for k in ['業種', '業界', 'industry', '事業内容', '業務内容']):
                        self.common_form_data['industry'] = value
                        logger.debug(f"  マッピング: {key} -> industry = {value}")
                    
                    else:
                        # Store with original key for any unmapped fields
                        self.common_form_data[key] = value
                        logger.debug(f"  保存: {key} = {value[:50]}...")
            
            logger.info(f"共通フォームデータを読み込みました: {len(self.common_form_data)}個のフィールド")
            if self.common_form_data:
                logger.info(f"  マッピング済みフィールド: {', '.join([k for k in self.common_form_data.keys() if not any(c in k for c in ['【', '(', '（'])])}")
                
                # Print detailed extraction verification
                logger.info("=" * 60)
                logger.info("【シート2データ抽出確認】")
                logger.info("=" * 60)
                for key, value in self.common_form_data.items():
                    # Truncate long values for display
                    display_value = value if len(str(value)) <= 50 else str(value)[:47] + "..."
                    logger.info(f"  {key:20s} : {display_value}")
                logger.info("=" * 60)
            
        except Exception as e:
            logger.error(f"共通フォームデータ解析エラー: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            self.common_form_data = {}
    
    def _parse_old_csv_format(self, df: pd.DataFrame) -> Tuple[bool, str, int]:
        """
        旧形式CSVを解析（後方互換性）
        
        形式:
        - 列A: サイトのメインURL（必須）
        - 列B: お問い合わせフォームに送信するメッセージ内容（オプション）
        
        動作:
        - 列Bが存在し、値がある場合: その行の列Bのメッセージ内容を使用
        - 列Bが存在しない、または空の場合: 設定情報の共通メッセージ内容を使用
        """
        try:
            logger.info("旧形式CSVを解析中...")
            
            if df.shape[1] < 1:
                return False, "CSVには少なくとも1列（URL）が必要です", 0
            
            # Check if column B exists
            has_column_b = df.shape[1] >= 2
            
            if has_column_b:
                logger.info("列Bが検出されました: 各行の列Bのメッセージ内容を優先して使用します")
            
            # Parse data
            self.input_data = []
            for idx, row in df.iterrows():
                url = str(row[0]).strip() if pd.notna(row[0]) else ""
                
                if not url or url.lower() == 'url':  # Skip header or empty
                    continue
                
                # Column B: Message content for this site (if exists and has value)
                # PRIORITY: Always use Column B message if it exists and is not empty
                custom_message = ""
                if has_column_b and pd.notna(row[1]):
                    msg_value = str(row[1]).strip()
                    if msg_value:  # Only use if not empty after stripping
                        custom_message = msg_value
                        logger.info(f"  行{idx}: 列Bのメッセージを使用 (長さ: {len(custom_message)} 文字)")
                
                if not custom_message:
                    logger.info(f"  行{idx}: 列Bが空のため、共通メッセージを使用します")
                
                self.input_data.append({
                    'url': url,
                    'secondary_url': '',
                    'company_name': '',
                    'recipient_name': '',
                    'custom_message': custom_message,  # Column B message content (empty if not provided)
                    'index': idx
                })
            
            logger.info(f"旧形式CSVから{len(self.input_data)}件のURLを読み込みました")
            return True, f"{len(self.input_data)}件のURLを読み込みました", len(self.input_data)
            
        except Exception as e:
            logger.error(f"旧形式CSV解析エラー: {str(e)}")
            raise
    
    def get_common_form_data(self) -> Dict:
        """共通フォームデータを取得"""
        return self.common_form_data
    
    def get_target_data(self) -> List[Dict]:
        """読み込んだ対象データを取得"""
        return self.input_data
    
    def initialize_output_csv(self) -> str:
        """
        出力CSVファイル名を作成し、結果を初期化
        形式: ツール実行結果_YYYYMMDDhhmmss.csv
        """
        timestamp = datetime.now().strftime(config.CSV_DATETIME_FORMAT)
        self.output_filepath = f"ツール実行結果_{timestamp}.csv"
        self.results = []
        logger.info(f"出力ファイル: {self.output_filepath}")
        return self.output_filepath
    
    def add_result(self, target_url: str, result: str, reason: str, 
                   inquiry_url: str = "", message_used: str = ""):
        """結果リストに単一の結果を追加"""
        self.results.append({
            '対象URL': target_url,
            '結果': result,
            '理由': reason,
            'お問い合わせURL': inquiry_url,
            'タイムスタンプ': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            '使用メッセージ': message_used
        })
        
        # Also save immediately to CSV (incremental save)
        self._save_results()
    
    def _save_results(self):
        """現在の結果をCSVに保存"""
        if not self.output_filepath or not self.results:
            return
        
        try:
            df = pd.DataFrame(self.results)
            # Ensure column order matches config
            if self.results:
                # Use only existing columns to avoid errors with older pandas versions
                existing_columns = [col for col in config.CSV_COLUMNS if col in df.columns]
                if existing_columns:
                    df = df[existing_columns]
                # Add missing columns with empty values
                for col in config.CSV_COLUMNS:
                    if col not in df.columns:
                        df[col] = ''
                # Reorder columns to match config
                df = df[config.CSV_COLUMNS]
            df.to_csv(self.output_filepath, index=False, encoding='utf-8-sig')
            logger.info(f"{len(self.results)}件の結果を{self.output_filepath}に保存しました")
        except Exception as e:
            logger.error(f"結果の保存エラー: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
    
    def finalize_output(self) -> str:
        """最終保存して出力ファイルパスを返す"""
        self._save_results()
        return self.output_filepath
    
    def load_processed_urls(self, directory: str = ".") -> int:
        """
        過去の結果CSVから以前に処理されたURLを読み込み
        重複防止のため
        戻り値: 読み込んだURLの件数
        """
        try:
            self.processed_urls = set()
            
            # Find all result CSV files
            result_files = [f for f in os.listdir(directory) 
                          if f.startswith("ツール実行結果_") and f.endswith(".csv")]
            
            for filename in result_files:
                filepath = os.path.join(directory, filename)
                try:
                    df = pd.read_csv(filepath, encoding='utf-8-sig')
                    
                    # Add successful inquiry URLs
                    if '結果' in df.columns and 'お問い合わせURL' in df.columns:
                        success_urls = df[df['結果'] == config.RESULT_SUCCESS]['お問い合わせURL']
                        self.processed_urls.update(success_urls.dropna())
                    elif 'Result' in df.columns and 'Inquiry URL' in df.columns:
                        # Backward compatibility
                        success_urls = df[df['Result'] == config.RESULT_SUCCESS]['Inquiry URL']
                        self.processed_urls.update(success_urls.dropna())
                    
                except Exception as e:
                    logger.warning(f"{filename}を読み込めませんでした: {str(e)}")
                    continue
            
            logger.info(f"重複チェックのために{len(self.processed_urls)}件の処理済みURLを読み込みました")
            return len(self.processed_urls)
            
        except Exception as e:
            logger.error(f"処理済みURLの読み込みエラー: {str(e)}")
            return 0
    
    def is_duplicate(self, inquiry_url: str) -> bool:
        """お問い合わせURLが既に正常に処理されたかチェック"""
        return inquiry_url in self.processed_urls
    
    def get_statistics(self) -> Dict[str, int]:
        """現在の結果の統計を取得"""
        stats = {
            'total': len(self.results),
            'success': 0,
            'failed': 0,
            'skipped': 0
        }
        
        for result in self.results:
            result_type = result.get('結果', result.get('Result', ''))
            if result_type == config.RESULT_SUCCESS:
                stats['success'] += 1
            elif result_type == config.RESULT_FAILED:
                stats['failed'] += 1
            elif result_type == config.RESULT_SKIPPED:
                stats['skipped'] += 1
        
        return stats


class MessageFormatter:
    """会社タグ置換によるメッセージフォーマット処理"""
    
    @staticmethod
    def format_message(common_message: str, custom_message: str = "") -> str:
        """
        会社タグ置換でメッセージをフォーマット
        custom_messageが存在する場合、【company】をそれで置換
        custom_messageが空の場合、common_messageをそのまま返す
        """
        if not custom_message:
            return common_message
        
        # Replace company tag
        formatted = common_message.replace(config.COMPANY_TAG, custom_message)
        return formatted
    
    @staticmethod
    def validate_message_length(message: str, max_length: int = 10000) -> Tuple[bool, str]:
        """
        メッセージの長さを検証
        戻り値: (有効か, エラーメッセージ)
        """
        if len(message) > max_length:
            return False, f"メッセージが最大長を超えています ({len(message)}/{max_length})"
        
        return True, ""
