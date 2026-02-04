"""
フォーム送信プロセスを調整するメイン自動化エンジン
"""

import logging
import time
import threading
import queue
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Optional, Callable
from datetime import datetime, time as dt_time
import config
from chrome_controller import ChromeController
from form_detector import FormDetector
from csv_handler import CSVHandler, MessageFormatter

logger = logging.getLogger(__name__)


class AutomationEngine:
    """メイン自動化エンジン"""
    
    def __init__(self):
        self.csv_handler = CSVHandler()
        self.controllers: list = []
        self.is_running = False
        self.is_paused = False
        self.should_stop = False
        self.skip_requested = False  # ユーザーによる現在サイトのスキップ要求フラグ
        self.current_index = 0
        self.threads: list = []
        
        # Configuration
        self.config = {
            'parallel_count': 1,
            'direct_mode': False,
            'headless': False,  # Default to headless mode (Chrome not displayed)
            'duplicate_check': True,
            'time_restriction_enabled': False,
            'time_restriction_start': dt_time(21, 0),  # 21:00
            'time_restriction_end': dt_time(7, 0),  # 07:00
            'day_restriction_enabled': False,
            'day_restriction_days': [5, 6],  # Saturday, Sunday (0=Monday)
        }
        
        # Company/form data
        self.form_data = {
            'company_name': '株式会社ウェブリカ',
            'department': '営業部',
            'full_name': '石塚直樹',  # Combined name (姓・名)
            'full_name_kana': 'いしづか なおき',  # Combined kana (セイ・メイ)
            # Backward compatibility - separate fields
            'last_name': '直樹',
            'first_name': '石塚',
            'last_name_kana': 'なおき',
            'first_name_kana': 'いしづか',
            'email': 'contact@webrica.jp',
            'phone': '453056551',
            'url': '',
            'postal_code': '2310007',
            'prefecture': '神奈川県',
            'city': '横浜市中区',
            'address': '神奈川県横浜市中区弁天通2-25-401',
            'subject': 'お問い合わせ',
            'message': 'よこはましなかくべんてんどおり',
        }
        
        self.common_message = ''
        
        # Callbacks for UI updates
        self.on_progress_update: Optional[Callable] = None
        self.on_log_update: Optional[Callable] = None
        self.on_status_update: Optional[Callable] = None
    
    def set_config(self, config_dict: Dict):
        """設定を更新"""
        self.config.update(config_dict)
        logger.info(f"設定を更新しました: {config_dict}")
    
    def set_form_data(self, form_data: Dict):
        """フォームデータを更新"""
        self.form_data.update(form_data)
        logger.info("フォームデータを更新しました")
    
    def set_common_message(self, message: str):
        """共通メッセージテンプレートを設定"""
        self.common_message = message
        logger.info("共通メッセージを更新しました")
    
    def load_targets(self, csv_filepath: str) -> tuple:
        """対象CSV/Excelを読み込み"""
        success, message, count = self.csv_handler.load_target_csv(csv_filepath)
        
        if success:
            # Load common form data from sheet 2 (if available)
            common_data = self.csv_handler.get_common_form_data()
            if common_data:
                logger.info(f"共通フォームデータを読み込みました: {list(common_data.keys())}")
                self.log("")
                self.log("=" * 60)
                self.log("【シート2データ適用確認】")
                self.log("=" * 60)
                
                # Update form_data with common data (don't override existing values)
                applied_count = 0
                for key, value in common_data.items():
                    if key in self.form_data and value:
                        old_value = self.form_data.get(key, '')
                        self.form_data[key] = value
                        applied_count += 1
                        
                        # Log the application
                        display_value = value if len(str(value)) <= 40 else str(value)[:37] + "..."
                        if old_value and old_value != value:
                            self.log(f"  {key:15s} : {display_value} (上書き)")
                        else:
                            self.log(f"  {key:15s} : {display_value}")
                
                self.log(f"  適用したフィールド: {applied_count}個")
                self.log("=" * 60)
                self.log("")
                logger.info(f"共通データから{applied_count}個のフィールドをform_dataに適用しました")
            
            if self.config['duplicate_check']:
                # Load processed URLs for duplicate checking
                self.csv_handler.load_processed_urls()
        
        return success, message, count
    
    def start(self) -> bool:
        """自動化プロセスを開始"""
        if self.is_running:
            self.log("既に実行中です")
            return False
        
        # Validate data
        if not self.csv_handler.get_target_data():
            self.log("対象データが読み込まれていません")
            return False
        
        if not self.form_data.get('company_name') or not self.form_data.get('email'):
            self.log("会社名とメールアドレスは必須です")
            return False
        
        # Initialize
        self.is_running = True
        self.should_stop = False
        self.is_paused = False
        self.current_index = 0
        
        # Initialize output CSV
        output_file = self.csv_handler.initialize_output_csv()
        self.log(f"自動化を開始しました。出力: {output_file}")
        self.update_status("実行中")
        
        # Start automation in separate thread
        thread = threading.Thread(target=self._run_automation, daemon=True)
        thread.start()
        self.threads.append(thread)
        
        return True
    
    def stop(self):
        """自動化を停止"""
        if not self.is_running:
            return
        
        self.should_stop = True
        self.log("停止要求を受け付けました。現在のサイト処理後に停止します...")
        self.update_status("停止中...")
    
    def skip_current(self):
        """現在処理中のサイトをスキップ（次の安全ポイントで反映）"""
        if not self.is_running:
            return
        
        self.skip_requested = True
        self.log("スキップ要求を受け付けました。現在のサイトをスキップします...")
    
    def pause(self):
        """自動化を一時停止"""
        if not self.is_running or self.is_paused:
            return
        
        self.is_paused = True
        self.log("一時停止しました")
        self.update_status("一時停止中")
    
    def resume(self):
        """自動化を再開"""
        if not self.is_paused:
            return
        
        self.is_paused = False
        self.log("再開しました")
        self.update_status("実行中")
    
    def _run_automation(self):
        """メイン自動化ループ"""
        try:
            targets = self.csv_handler.get_target_data()
            total = len(targets)
            
            parallel_count = self.config['parallel_count']
            
            if parallel_count == 1:
                # Sequential processing
                for i, target in enumerate(targets):
                    if self.should_stop:
                        break
                    
                    # Wait if paused
                    while self.is_paused and not self.should_stop:
                        time.sleep(1)
                    
                    # Check time/day restrictions
                    if not self._is_execution_allowed():
                        self.log("現在の時刻では実行が許可されていません。一時停止中...")
                        self.is_paused = True
                        while not self._is_execution_allowed() and not self.should_stop:
                            time.sleep(60)
                        self.is_paused = False
                    
                    self.current_index = i
                    self.update_progress(i + 1, total)
                    self._process_single_target(target)
            
            else:
                # Parallel processing with thread pool
                self.log(f"並列処理を開始します（{parallel_count}並列）")
                
                # Create a queue for targets
                target_queue = queue.Queue()
                for target in targets:
                    target_queue.put(target)
                
                # Process with thread pool (prioritize success rate - one at a time per thread)
                completed_count = 0
                with ThreadPoolExecutor(max_workers=parallel_count) as executor:
                    # Submit all tasks
                    futures = {}
                    active_count = 0
                    
                    while completed_count < total and not self.should_stop:
                        # Wait if paused
                        while self.is_paused and not self.should_stop:
                            time.sleep(1)
                        
                        # Check time/day restrictions
                        if not self._is_execution_allowed():
                            self.log("現在の時刻では実行が許可されていません。一時停止中...")
                            self.is_paused = True
                            while not self._is_execution_allowed() and not self.should_stop:
                                time.sleep(60)
                            self.is_paused = False
                        
                        # Submit new tasks up to parallel_count
                        while active_count < parallel_count and not target_queue.empty() and not self.should_stop:
                            try:
                                target = target_queue.get_nowait()
                                future = executor.submit(self._process_single_target, target)
                                futures[future] = target
                                active_count += 1
                            except queue.Empty:
                                break
                        
                        # Check for completed tasks
                        for future in as_completed(list(futures.keys()), timeout=1):
                            if self.should_stop:
                                break
                            
                            try:
                                future.result()  # Get result (may raise exception)
                                completed_count += 1
                                active_count -= 1
                                self.current_index = completed_count
                                self.update_progress(completed_count, total)
                            except Exception as e:
                                completed_count += 1
                                active_count -= 1
                                self.current_index = completed_count
                                self.update_progress(completed_count, total)
                                logger.error(f"並列処理中にエラー: {str(e)}")
                            
                            # Remove completed future
                            del futures[future]
                            
                            # Break to re-check queue
                            break
                        
                        # Small delay to prevent busy waiting
                        if active_count >= parallel_count or target_queue.empty():
                            time.sleep(0.5)
                
                self.log(f"並列処理が完了しました（{completed_count}/{total}件処理）")
            
            # Finish
            self.log("自動化が完了しました")
            output_file = self.csv_handler.finalize_output()
            self.log(f"結果を保存しました: {output_file}")
            
            # Show statistics
            stats = self.csv_handler.get_statistics()
            self.log(f"統計 - 合計: {stats['total']}, 成功: {stats['success']}, "
                    f"失敗: {stats['failed']}, スキップ: {stats['skipped']}")
            
        except Exception as e:
            error_msg = str(e)
            # 英語のエラーメッセージを日本語で説明
            if "timeout" in error_msg.lower():
                error_msg = "タイムアウトエラーが発生しました"
            elif "no such element" in error_msg.lower():
                error_msg = "要素が見つかりませんでした"
            elif "session" in error_msg.lower():
                error_msg = "ブラウザセッションが無効になりました"
            
            logger.error(f"自動化エラー: {error_msg}")
            self.log(f"エラー: {error_msg}")
        
        finally:
            self.is_running = False
            self.update_status("停止")
            # 次回実行のためにスキップフラグをクリア
            self.skip_requested = False
    
    def _check_skip_requested(self, url: str, inquiry_url: str = "", message: str = "") -> bool:
        """
        ユーザーがスキップを要求している場合、このサイトをスキップとして結果に記録してTrueを返す
        """
        if not self.skip_requested:
            return False
        
        # このターゲットに対するスキップ要求を消費し、次のターゲットには影響しないようにする
        self.skip_requested = False
        
        reason = getattr(config, "REASON_SKIPPED_BY_USER", config.REASON_STOPPED_BY_USER)
        self.log("  ⊘ ユーザー操作により、このサイトをスキップします")
        self._log_result(
            url,
            config.RESULT_SKIPPED,
            reason,
            inquiry_url,
            message[:100] if message else "",
        )
        return True
    
    def _process_single_target(self, target: Dict):
        """単一の対象URLを処理"""
        url = target['url']
        custom_message = target.get('custom_message', '')
        secondary_url = target.get('secondary_url', '')
        company_name = target.get('company_name', '')
        recipient_name = target.get('recipient_name', '')
        
        self.log(f"\n{'='*60}")
        self.log(f"処理中: {url}")
        if company_name:
            self.log(f"  会社名: {company_name}")
        if recipient_name:
            self.log(f"  担当者: {recipient_name}")
        logger.info(f"[PROCESS_TARGET] ========== 処理開始: {url} ==========")
        
        # Prepare company-specific form data
        target_form_data = self.form_data.copy()
        
        # Override with company-specific data if available
        if company_name:
            target_form_data['company_name'] = company_name
        if recipient_name:
            target_form_data['full_name'] = recipient_name
        
        controller = None
        inquiry_url = ""
        formatted_message = ""
        
        try:
            # Initialize Chrome
            self.log(f"  [1/6] Chromeブラウザを初期化中...")
            logger.info(f"[PROCESS_TARGET] ステップ 1/6: Chromeを初期化中 (headless={self.config['headless']})")
            
            try:
                controller = ChromeController(headless=self.config['headless'])
                if not controller.start():
                    error_msg = "Chromeの起動に失敗しました。ログファイル（listerform.log）を確認してください。"
                    logger.error(f"[PROCESS_TARGET] Chromeの起動に失敗しました")
                    self.log(f"  ✗ {error_msg}")
                    self.log(f"  → 解決方法: setup_chromedriver.py を実行するか、chromedriver.exe をプロジェクトフォルダに配置してください")
                    self._log_result(url, config.RESULT_FAILED, error_msg, "", "")
                    return
                self.log(f"  ✓ Chromeを初期化しました")
                logger.info(f"[PROCESS_TARGET] Chromeの初期化に成功しました")

                # ユーザーからスキップ要求があればここでスキップ
                if self._check_skip_requested(url):
                    return
            except Exception as chrome_error:
                chrome_error_str = str(chrome_error)
                # 英語のエラーメッセージを日本語で説明
                if "timeout" in chrome_error_str.lower():
                    error_detail = "タイムアウトエラー"
                elif "no such" in chrome_error_str.lower() or "not found" in chrome_error_str.lower():
                    error_detail = "ChromeDriverが見つかりません"
                elif "session" in chrome_error_str.lower():
                    error_detail = "ブラウザセッションエラー"
                elif "webdriver" in chrome_error_str.lower():
                    error_detail = "WebDriverエラー"
                else:
                    error_detail = "初期化エラー"
                
                error_msg = f"Chromeの初期化中にエラーが発生しました: {error_detail}"
                logger.error(f"[PROCESS_TARGET] Chrome初期化エラー: {error_detail}")
                self.log(f"  ✗ {error_msg}")
                self.log(f"  → 解決方法: setup_chromedriver.py を実行するか、chromedriver.exe をプロジェクトフォルダに配置してください")
                self._log_result(url, config.RESULT_FAILED, error_msg, "", "")
                return
            
            detector = FormDetector(controller)
            
            # Set skip check callback so detector can check for skip during search
            # The callback consumes (clears) the flag when it detects a skip
            def _check_and_consume_skip():
                if self.skip_requested:
                    self.skip_requested = False  # Consume the flag
                    return True
                return False
            detector.set_skip_check_callback(_check_and_consume_skip)
            
            # Try primary URL first
            self.log(f"  [2/6] お問い合わせページを検索中...")
            logger.info(f"[PROCESS_TARGET] ステップ 2/6: お問い合わせページを検索中 (direct_mode={self.config['direct_mode']})")
            success, inquiry_url, reason = detector.find_inquiry_page(
                url, direct_mode=self.config['direct_mode']
            )
            
            # If primary URL fails and secondary URL is available, try secondary URL
            if not success and secondary_url:
                self.log(f"  ✗ 主URLが失敗しました。第2URLを試行中: {secondary_url}")
                logger.info(f"[PROCESS_TARGET] 主URLが失敗、第2URLを試行: {secondary_url}")
                success, inquiry_url, reason = detector.find_inquiry_page(
                    secondary_url, direct_mode=self.config['direct_mode']
                )
            
            if not success:
                logger.error(f"[PROCESS_TARGET] お問い合わせページの検索に失敗: {reason}")
                
                # スキップ理由のリスト（フォーム未検出、探索失敗、ユーザー操作）
                skip_reasons = [
                    config.REASON_INQUIRY_NOT_FOUND,
                    config.REASON_INQUIRY_EXPLORATION_LOGGED,
                    getattr(config, 'REASON_SKIPPED_BY_USER', None),
                ]
                
                if reason in skip_reasons:
                    self.log(f"  ⊘ {reason}")
                    if reason == getattr(config, 'REASON_SKIPPED_BY_USER', None):
                        self.log("  → ユーザー操作によりスキップしました")
                    else:
                        self.log("  → お問い合わせフォームが見つからなかったため、このサイトはスキップします")
                    result_type = config.RESULT_SKIPPED
                else:
                    self.log(f"  ✗ {reason}")
                    result_type = config.RESULT_FAILED
                
                self._log_result(url, result_type, reason, "", "")
                return
            
            self.log(f"  ✓ お問い合わせページを見つけました: {inquiry_url}")
            logger.info(f"[PROCESS_TARGET] お問い合わせページが見つかりました: {inquiry_url} (理由: {reason})")

            # ユーザーからスキップ要求があればここでスキップ
            if self._check_skip_requested(url, inquiry_url):
                return
            
            # Check for duplicate
            self.log(f"  [3/6] 重複と安全性をチェック中...")
            logger.info(f"[PROCESS_TARGET] ステップ 3/6: 重複と安全性をチェック中")
            if self.config['duplicate_check'] and self.csv_handler.is_duplicate(inquiry_url):
                logger.warning(f"[PROCESS_TARGET] 重複URLを検出: {inquiry_url}")
                self.log(f"  ⊘ 重複URL（既に処理済み）")
                self._log_result(url, config.RESULT_SKIPPED, 
                               config.REASON_DUPLICATE_URL, inquiry_url, "")
                return
            
            # Check for NG phrases
            logger.debug(f"[PROCESS_TARGET] NGフレーズをチェック中...")
            has_ng, ng_phrase = detector.detect_ng_phrases()
            if has_ng:
                logger.warning(f"[PROCESS_TARGET] NGフレーズを検出: {ng_phrase}")
                self.log(f"  ⊘ NGフレーズを検出: {ng_phrase}")
                self._log_result(url, config.RESULT_SKIPPED, 
                               f"{config.REASON_NG_PHRASE}: {ng_phrase}", inquiry_url, "")
                return
            logger.debug(f"[PROCESS_TARGET] NGフレーズは検出されませんでした")
            
            # Note: CAPTCHA check is now done AFTER submit button click (in submit_form method)
            # This is because CAPTCHA often appears only when the submit button is clicked
            logger.debug(f"[PROCESS_TARGET] 安全性チェックを通過しました（CAPTCHAは送信時にチェック）")
            self.log(f"  ✓ 安全性チェックを通過しました")

            # ユーザーからスキップ要求があればここでスキップ
            if self._check_skip_requested(url, inquiry_url):
                return
            
            # Format message
            self.log(f"  [4/6] フォームデータを準備中...")
            logger.info(f"[PROCESS_TARGET] ステップ 4/6: フォームデータとメッセージを準備中")
            
            # Message selection logic:
            # - If custom_message exists (from CSV Column B in old format, or Column 5 in new format),
            #   use it directly as the message content for this site
            # - Otherwise, use the common message from configuration information
            if custom_message and custom_message.strip():
                # Use custom_message directly as the message to send (from CSV Column B)
                formatted_message = custom_message.strip()
                logger.info(f"[PROCESS_TARGET] CSV列Bのメッセージ内容を使用します (長さ: {len(formatted_message)} 文字)")
                self.log(f"  ✓ CSV列Bのメッセージを使用: {formatted_message[:50]}...")
            else:
                # Use common message template from configuration information
                formatted_message = self.common_message
                logger.info(f"[PROCESS_TARGET] 設定情報の共通メッセージ内容を使用します (長さ: {len(formatted_message)} 文字)")
            
            logger.debug(f"[PROCESS_TARGET] メッセージを準備しました (長さ: {len(formatted_message)} 文字)")
            
            # Validate message length
            is_valid, error = MessageFormatter.validate_message_length(formatted_message)
            if not is_valid:
                logger.error(f"[PROCESS_TARGET] メッセージの検証に失敗: {error}")
                self.log(f"  ✗ {error}")
                self._log_result(url, config.RESULT_FAILED, 
                               config.REASON_CHARACTER_LIMIT, inquiry_url, "")
                return
            
            # Use company-specific form data with message
            target_form_data['message'] = formatted_message
            logger.info(f"[PROCESS_TARGET] フォームデータを準備しました ({len(target_form_data)} フィールド)")
            if company_name:
                logger.info(f"[PROCESS_TARGET] 会社固有データ: 会社名={company_name}, 担当者={recipient_name}")
            
            # メッセージ準備後にスキップ要求があればここでスキップ
            if self._check_skip_requested(url, inquiry_url, formatted_message):
                return

            # Fill form
            self.log(f"  [5/6] 連絡先情報でフォームを入力中...")
            logger.info(f"[PROCESS_TARGET] ステップ 5/6: フォームを入力中")
            success, reason = detector.fill_form(target_form_data)
            
            if not success:
                logger.error(f"[PROCESS_TARGET] フォーム入力に失敗: {reason}")
                self.log(f"  ✗ {reason}")
                self._log_result(url, config.RESULT_FAILED, reason, inquiry_url, "")
                return
            
            self.log(f"  ✓ {reason}")
            logger.info(f"[PROCESS_TARGET] フォーム入力に成功: {reason}")

            # フォーム入力後にスキップ要求があればここでスキップ
            if self._check_skip_requested(url, inquiry_url, formatted_message):
                return
            
            # Submit form
            self.log(f"  [6/6] 送信ボタンを押下中...")
            logger.info(f"[PROCESS_TARGET] ステップ 6/6: フォームを送信中")
            success, reason, steps = detector.submit_form()
            
            if success:
                logger.info(f"[PROCESS_TARGET] フォーム送信に成功しました！ ({reason})")
                self.log(f"  ✓ {reason}")
                self._log_result(url, config.RESULT_SUCCESS, reason, 
                               inquiry_url, formatted_message[:100])
            else:
                logger.error(f"[PROCESS_TARGET] フォーム送信に失敗: {reason}")
                self.log(f"  ✗ {reason}")
                self._log_result(url, config.RESULT_FAILED, reason, inquiry_url, "")
            
            logger.info(f"[PROCESS_TARGET] ========== 処理完了: {url} ==========")
        
        except Exception as e:
            error_msg = str(e)
            # 英語のエラーメッセージを日本語で説明
            if "timeout" in error_msg.lower() or "TimeoutException" in str(type(e)):
                error_msg = "タイムアウトエラーが発生しました"
            elif "no such element" in error_msg.lower() or "NoSuchElementException" in str(type(e)):
                error_msg = "要素が見つかりませんでした"
            elif "session" in error_msg.lower() or "InvalidSessionIdException" in str(type(e)):
                error_msg = "ブラウザセッションが無効になりました"
            elif "webdriver" in error_msg.lower() or "WebDriverException" in str(type(e)):
                error_msg = "ブラウザドライバーエラーが発生しました"
            elif "network" in error_msg.lower() or "ssl" in error_msg.lower() or "certificate" in error_msg.lower():
                error_msg = "ネットワークまたはSSLエラーが発生しました"
            
            logger.error(f"[PROCESS_TARGET] {url}の処理中にエラー: {error_msg}", exc_info=True)
            self.log(f"  ✗ エラー: {error_msg}")
            self._log_result(url, config.RESULT_FAILED, 
                           f"{config.REASON_UNKNOWN_ERROR}: {error_msg}", "", "")
        
        finally:
            # Clean up
            if controller:
                logger.info(f"[PROCESS_TARGET] Chromeブラウザを閉じています...")
                controller.stop()
                logger.info(f"[PROCESS_TARGET] Chromeブラウザを閉じました")
            
            # Small delay between sites
            logger.debug(f"[PROCESS_TARGET] 次のサイトまで2秒待機中...")
            time.sleep(2)
    
    def _log_result(self, target_url: str, result: str, reason: str, 
                    inquiry_url: str, message: str):
        """結果をCSVに記録"""
        self.csv_handler.add_result(target_url, result, reason, inquiry_url, message)
    
    def _is_execution_allowed(self) -> bool:
        """時間/曜日制限に基づいて実行が許可されているかチェック"""
        now = datetime.now()
        
        # Check day restriction
        if self.config['day_restriction_enabled']:
            if now.weekday() in self.config['day_restriction_days']:
                return False
        
        # Check time restriction
        if self.config['time_restriction_enabled']:
            current_time = now.time()
            start_time = self.config['time_restriction_start']
            end_time = self.config['time_restriction_end']
            
            # Handle time range that crosses midnight
            if start_time > end_time:
                # e.g., 21:00 - 07:00
                if current_time >= start_time or current_time <= end_time:
                    return False
            else:
                # e.g., 01:00 - 06:00
                if start_time <= current_time <= end_time:
                    return False
        
        return True
    
    def log(self, message: str):
        """ログメッセージをUIに送信"""
        logger.info(message)
        if self.on_log_update:
            self.on_log_update(message)
    
    def update_progress(self, current: int, total: int):
        """進捗をUIに更新"""
        if self.on_progress_update:
            self.on_progress_update(current, total)
    
    def update_status(self, status: str):
        """状態をUIに更新"""
        if self.on_status_update:
            self.on_status_update(status)
    
    def get_status(self) -> Dict:
        """現在の状態を取得"""
        return {
            'is_running': self.is_running,
            'is_paused': self.is_paused,
            'current_index': self.current_index,
            'total_targets': len(self.csv_handler.get_target_data()),
            'statistics': self.csv_handler.get_statistics()
        }
