"""
Seleniumを使用したChrome自動化コントローラー
"""

import time
import logging
from typing import Optional, List, Tuple
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
import config

logger = logging.getLogger(__name__)


class ChromeController:
    """フォーム自動化のためのChromeブラウザを制御"""
    
    def __init__(self, headless: bool = False):
        self.driver: Optional[webdriver.Chrome] = None
        self.headless = headless
        self.wait: Optional[WebDriverWait] = None
        self._temp_user_data_dir: Optional[str] = None  # For cleanup
        
    def start(self) -> bool:
        """Chromeドライバーを初期化"""
        try:
            chrome_options = Options()
            if self.headless:
                chrome_options.add_argument('--headless')
            
            # Security and stability options - ENHANCED to prevent crashes
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument('--remote-debugging-port=0')  # Use random port to avoid conflicts
            chrome_options.add_argument('--disable-crash-reporter')  # Disable crash reporter
            chrome_options.add_argument('--disable-infobars')  # Disable infobars
            chrome_options.add_argument('--disable-browser-side-navigation')  # Helps with stability
            chrome_options.add_argument('--disable-features=VizDisplayCompositor')  # Stability fix
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Performance optimization options (to speed up Chrome startup)
            chrome_options.add_argument('--disable-extensions')
            chrome_options.add_argument('--disable-plugins')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--disable-software-rasterizer')
            chrome_options.add_argument('--disable-background-networking')
            chrome_options.add_argument('--disable-background-timer-throttling')
            chrome_options.add_argument('--disable-renderer-backgrounding')
            chrome_options.add_argument('--disable-features=TranslateUI')
            chrome_options.add_argument('--disable-ipc-flooding-protection')
            chrome_options.add_argument('--disable-sync')  # Disable Chrome sync
            chrome_options.add_argument('--disable-default-apps')  # Disable default apps
            chrome_options.add_argument('--disable-component-update')  # Disable component updates
            
            # SSL and network error handling
            chrome_options.add_argument('--ignore-certificate-errors')  # Ignore SSL certificate errors
            chrome_options.add_argument('--ignore-ssl-errors')  # Ignore SSL errors
            chrome_options.add_argument('--ignore-certificate-errors-spki-list')  # Ignore certificate errors
            chrome_options.add_argument('--allow-running-insecure-content')  # Allow insecure content
            chrome_options.add_argument('--disable-web-security')  # Disable web security (for testing)
            
            # DON'T use custom user-data-dir - let Chrome manage its own temp profile
            # This avoids conflicts with crashed sessions and locked directories
            # Chrome will automatically use a fresh profile each time
            import tempfile
            import os
            import shutil
            
            # Clean up old temp directories from previous sessions (best effort)
            try:
                import glob
                old_dirs = glob.glob(os.path.join(tempfile.gettempdir(), 'chrome_listersform_*'))
                for old_dir in old_dirs:
                    try:
                        shutil.rmtree(old_dir, ignore_errors=True)
                    except Exception:
                        pass
            except Exception:
                pass
            
            self._temp_user_data_dir = None  # Not using custom user data dir
            
            # Faster page loads (but keep images and JS enabled for form functionality)
            prefs = {
                'profile.default_content_setting_values': {
                    'notifications': 2,  # Block notifications
                    'geolocation': 2,  # Block geolocation
                },
                'profile.managed_default_content_settings': {
                    'notifications': 2
                }
            }
            chrome_options.add_experimental_option('prefs', prefs)
            
            # Try to use local ChromeDriver first (in project folder)
            import os
            import shutil
            driver_path = None
            local_driver_path = None
            use_local_driver = False
            
            # Check for local chromedriver.exe in project folder
            project_dir = os.path.dirname(os.path.abspath(__file__))
            local_driver = os.path.join(project_dir, "chromedriver.exe")
            
            if os.path.exists(local_driver):
                logger.info(f"[CHROME_INIT] ローカルChromeDriverを発見: {local_driver}")
                local_driver_path = local_driver
                use_local_driver = True
            else:
                # Check in drivers subfolder
                drivers_dir = os.path.join(project_dir, "drivers")
                if os.path.exists(drivers_dir):
                    local_driver = os.path.join(drivers_dir, "chromedriver.exe")
                    if os.path.exists(local_driver):
                        logger.info(f"[CHROME_INIT] driversフォルダ内でローカルChromeDriverを発見: {local_driver}")
                        local_driver_path = local_driver
                        use_local_driver = True
            
            # Try to use local driver first, with fallback to webdriver-manager if incompatible
            if use_local_driver:
                driver_path = local_driver_path
                logger.info(f"[CHROME_INIT] ローカルChromeDriverの使用を試行: {driver_path}")
                
                # Try to initialize with local driver
                try:
                    # Initialize service
                    service = Service(driver_path)
                    self.driver = webdriver.Chrome(service=service, options=chrome_options)
                    self.driver.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)
                    self.wait = WebDriverWait(self.driver, config.ELEMENT_WAIT_TIMEOUT)
                    
                    logger.info("[CHROME_INIT] ローカルドライバーでChromeドライバーの初期化に成功しました")
                    return True
                    
                except OSError as os_error:
                    # Check if it's WinError 216 (incompatible version)
                    error_str = str(os_error)
                    if "216" in error_str or "not compatible" in error_str.lower():
                        logger.warning(f"[CHROME_INIT] ローカルChromeDriverが互換性がありません: {error_str}")
                        logger.warning(f"[CHROME_INIT] 互換性のないローカルドライバーを削除し、webdriver-managerにフォールバックします...")
                        
                        # Remove incompatible local driver
                        try:
                            if os.path.exists(local_driver_path):
                                os.remove(local_driver_path)
                                logger.info(f"[CHROME_INIT] 互換性のないChromeDriverを削除しました: {local_driver_path}")
                        except Exception as remove_error:
                            logger.warning(f"[CHROME_INIT] 互換性のないドライバーを削除できませんでした: {remove_error}")
                        
                        # Fall through to webdriver-manager
                        driver_path = None
                        use_local_driver = False
                    else:
                        # Other OSError, re-raise
                        raise
                except Exception as local_error:
                    # Other error with local driver, log and fall back
                    error_msg = str(local_error)
                    logger.warning(f"[CHROME_INIT] ローカルChromeDriverが失敗しました: {error_msg}")
                    
                    # Check if it's a Chrome crash error
                    if "crashed" in error_msg.lower() or "DevToolsActivePort" in error_msg:
                        logger.warning(f"[CHROME_INIT] Chromeクラッシュを検出 - webdriver-managerで再試行します")
                    
                    logger.warning(f"[CHROME_INIT] webdriver-managerにフォールバックします...")
                    driver_path = None
                    use_local_driver = False
            
            # If local driver not found or failed, use webdriver-manager
            if not driver_path or not use_local_driver:
                logger.info("[CHROME_INIT] webdriver-managerを使用してChromeDriverを取得中...")
                
                # DON'T clear cache - use existing cache for faster startup
                # Only clear cache if there's an error (handled in exception)
                cache_dir = os.path.join(os.path.expanduser("~"), ".wdm")
                if os.path.exists(cache_dir):
                    logger.info(f"[CHROME_INIT] 既存のキャッシュを使用します（高速起動）: {cache_dir}")
                else:
                    logger.info(f"[CHROME_INIT] キャッシュが見つかりません。初回ダウンロードが必要です（数分かかる場合があります）...")
                
                try:
                    # Download with webdriver-manager
                    driver_manager = ChromeDriverManager()
                    driver_path = driver_manager.install()
                    logger.info(f"[CHROME_INIT] ChromeDriverManagerが返したパス: {driver_path}")
                    
                    # Check if the returned path is directly to chromedriver.exe
                    if driver_path and os.path.exists(driver_path) and driver_path.endswith('chromedriver.exe'):
                        logger.info(f"[CHROME_INIT] chromedriver.exeを直接発見: {driver_path}")
                    else:
                        # Search for actual chromedriver.exe in the download directory
                        driver_dir = os.path.dirname(driver_path) if driver_path else cache_dir
                        found_driver = None
                        
                        logger.info(f"[CHROME_INIT] chromedriver.exeを検索中: {driver_dir}")
                        
                        # First, check if driver_path itself is chromedriver.exe
                        if driver_path and os.path.exists(driver_path):
                            if os.path.basename(driver_path) == 'chromedriver.exe':
                                found_driver = driver_path
                            else:
                                # Check in the same directory
                                potential_driver = os.path.join(os.path.dirname(driver_path), 'chromedriver.exe')
                                if os.path.exists(potential_driver):
                                    found_driver = potential_driver
                        
                        # If not found, search recursively
                        if not found_driver and os.path.exists(driver_dir):
                            for root, dirs, files in os.walk(driver_dir):
                                for file in files:
                                    if file == "chromedriver.exe":
                                        found_driver = os.path.join(root, file)
                                        logger.info(f"[CHROME_INIT] chromedriver.exeを発見: {found_driver}")
                                        break
                                if found_driver:
                                    break
                        
                        if found_driver and os.path.exists(found_driver):
                            driver_path = found_driver
                        elif driver_path and os.path.exists(driver_path):
                            # Use the path returned by manager even if it's not chromedriver.exe
                            logger.warning(f"[CHROME_INIT] chromedriver.exeが見つかりませんでしたが、返されたパスを使用します: {driver_path}")
                        else:
                            raise Exception(f"{driver_dir}内でchromedriver.exeが見つかりませんでした")
                    
                    # Verify it's actually an executable (not a text file)
                    if not os.path.exists(driver_path):
                        raise Exception(f"ChromeDriverが見つかりません: {driver_path}")
                    
                    file_size = os.path.getsize(driver_path)
                    if file_size < 100000:  # ChromeDriver should be > 100KB
                        raise Exception(f"ダウンロードしたファイルが無効のようです（サイズ: {file_size} バイト）")
                    
                    logger.info(f"[CHROME_INIT] ChromeDriverを使用: {driver_path} (サイズ: {file_size / 1024:.1f} KB)")
                    
                    # Initialize Chrome with webdriver-manager driver
                    service = Service(driver_path)
                    self.driver = webdriver.Chrome(service=service, options=chrome_options)
                    self.driver.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)
                    self.wait = WebDriverWait(self.driver, config.ELEMENT_WAIT_TIMEOUT)
                    
                    logger.info("[CHROME_INIT] webdriver-manager経由でChromeドライバーの初期化に成功しました")
                    return True
                    
                except Exception as driver_error:
                    error_str = str(driver_error)
                    logger.error(f"[CHROME_INIT] ChromeDriverセットアップエラー: {error_str}")
                    
                    # Check if it's an architecture mismatch (WinError 193)
                    if "193" in error_str or "not a valid Win32" in error_str:
                        logger.error("[CHROME_INIT] アーキテクチャの不一致が検出されました - 間違ったChromeDriverバージョンがダウンロードされました")
                        logger.error("[CHROME_INIT] このシステムには64ビットChromeDriverが必要です")
                        logger.error("[CHROME_INIT] キャッシュをクリアして再試行します...")
                        
                        # Clear cache and retry once
                        try:
                            if os.path.exists(cache_dir):
                                shutil.rmtree(cache_dir, ignore_errors=True)
                                logger.info(f"[CHROME_INIT] キャッシュをクリアしました: {cache_dir}")
                            
                            # Retry download
                            logger.info("[CHROME_INIT] 再試行: ChromeDriverをダウンロード中...")
                            driver_manager = ChromeDriverManager()
                            driver_path = driver_manager.install()
                            logger.info(f"[CHROME_INIT] ChromeDriverを再ダウンロードしました: {driver_path}")
                            
                            # Search for chromedriver.exe (same logic as above)
                            if driver_path and os.path.exists(driver_path) and driver_path.endswith('chromedriver.exe'):
                                found_driver = driver_path
                            else:
                                driver_dir = os.path.dirname(driver_path) if driver_path else cache_dir
                                found_driver = None
                                
                                if driver_path and os.path.exists(driver_path):
                                    potential_driver = os.path.join(os.path.dirname(driver_path), 'chromedriver.exe')
                                    if os.path.exists(potential_driver):
                                        found_driver = potential_driver
                                
                                if not found_driver and os.path.exists(driver_dir):
                                    for root, dirs, files in os.walk(driver_dir):
                                        for file in files:
                                            if file == "chromedriver.exe":
                                                found_driver = os.path.join(root, file)
                                                break
                                        if found_driver:
                                            break
                            
                            if found_driver and os.path.exists(found_driver):
                                driver_path = found_driver
                            elif not driver_path or not os.path.exists(driver_path):
                                raise Exception(f"再試行後もchromedriver.exeが見つかりませんでした")
                            
                            # Verify file size
                            file_size = os.path.getsize(driver_path)
                            if file_size < 100000:
                                raise Exception(f"ダウンロードしたファイルが無効です（サイズ: {file_size} バイト）")
                            
                            # Initialize Chrome
                            service = Service(driver_path)
                            self.driver = webdriver.Chrome(service=service, options=chrome_options)
                            self.driver.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)
                            self.wait = WebDriverWait(self.driver, config.ELEMENT_WAIT_TIMEOUT)
                            
                            logger.info("[CHROME_INIT] 再試行でChromeドライバーの初期化に成功しました")
                            return True
                            
                        except Exception as retry_error:
                            logger.error(f"[CHROME_INIT] 再試行も失敗しました: {str(retry_error)}")
                            logger.error("[CHROME_INIT] 手動でダウンロードしてください: https://googlechromelabs.github.io/chrome-for-testing/")
                            logger.error("[CHROME_INIT] ダウンロード: chromedriver-win64.zip（win32ではありません！）")
                            logger.error("[CHROME_INIT] chromedriver.exeをプロジェクトフォルダに展開してください")
                    
                    raise driver_error
            
            # Should not reach here, but just in case
            logger.error(f"[CHROME_INIT] ChromeDriverの初期化に失敗しました - 有効なドライバーが見つかりませんでした")
            return False
            
        except Exception as e:
            error_str = str(e)
            error_type = type(e).__name__
            logger.error(f"[CHROME_INIT] Chromeの初期化に失敗しました")
            logger.error(f"[CHROME_INIT] エラータイプ: {error_type}")
            logger.error(f"[CHROME_INIT] エラーメッセージ: {error_str}")
            
            # Provide specific guidance based on error type
            if "chromedriver" in error_str.lower() or "driver" in error_str.lower():
                logger.error("[CHROME_INIT] ChromeDriverの問題が検出されました")
                logger.error("[CHROME_INIT] 解決方法:")
                logger.error("  1. プロジェクトフォルダに chromedriver.exe を配置してください")
                logger.error("  2. または、setup_chromedriver.py を実行してください")
                logger.error("  3. 詳細: https://googlechromelabs.github.io/chrome-for-testing/")
            elif "chrome" in error_str.lower() and "not found" in error_str.lower():
                logger.error("[CHROME_INIT] Chromeブラウザが見つかりません")
                logger.error("[CHROME_INIT] Chromeをインストールしてください: https://www.google.com/chrome/")
            elif "timeout" in error_str.lower():
                logger.error("[CHROME_INIT] タイムアウトエラー - Chromeの起動に時間がかかりすぎています")
                logger.error("[CHROME_INIT] システムリソースを確認してください")
            
            import traceback
            logger.debug(f"[CHROME_INIT] 詳細トレースバック: {traceback.format_exc()}")
            return False
    
    def stop(self):
        """Chromeドライバーを閉じる"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Chromeドライバーを閉じました")
            except Exception as e:
                logger.error(f"Chromeを閉じる際にエラー: {str(e)}")
            finally:
                self.driver = None
                self.wait = None
    
    def navigate(self, url: str) -> bool:
        """URLに移動（リトライ機能付き）"""
        max_retries = 2
        retry_count = 0
        
        while retry_count <= max_retries:
            try:
                if not url.startswith(('http://', 'https://')):
                    url = 'https://' + url
                
                if retry_count > 0:
                    logger.info(f"[NAVIGATE] リトライ {retry_count}/{max_retries}: URLを読み込み中: {url}")
                else:
                    logger.info(f"[NAVIGATE] URLを読み込み中: {url}")
                
                # Use execute_script to navigate with timeout handling
                try:
                    self.driver.set_page_load_timeout(config.PAGE_LOAD_TIMEOUT)
                    self.driver.get(url)
                except TimeoutException:
                    # Page load timeout - try to continue anyway if page is partially loaded
                    logger.warning(f"[NAVIGATE] ページ読み込みタイムアウト（{config.PAGE_LOAD_TIMEOUT}秒）: {url}")
                    logger.warning(f"[NAVIGATE] 部分的な読み込みを確認中...")
                    
                    # Check if page is at least partially loaded
                    try:
                        current_url = self.driver.current_url
                        page_title = self.driver.title
                        if current_url and current_url != "data:,":
                            logger.info(f"[NAVIGATE] ページは部分的に読み込まれています。続行します。URL: {current_url}")
                            time.sleep(2)  # Allow additional time for dynamic content
                            return True
                        else:
                            raise TimeoutException("ページが読み込まれていません")
                    except Exception:
                        if retry_count < max_retries:
                            retry_count += 1
                            logger.info(f"[NAVIGATE] リトライ {retry_count}/{max_retries} を試行します...")
                            time.sleep(2)
                            continue
                        else:
                            logger.error(f"[NAVIGATE] 読み込みタイムアウト（リトライ後も失敗）: {url}")
                            return False
                
                logger.info(f"[NAVIGATE] ページ読み込みを開始、動的コンテンツの読み込みを待機中...")
                
                # Wait for page to be fully loaded
                self._wait_for_page_load()
                
                current_url = self.driver.current_url
                logger.info(f"[NAVIGATE] 正常に読み込みました。現在のURL: {current_url}")
                return True
                
            except TimeoutException:
                if retry_count < max_retries:
                    retry_count += 1
                    logger.warning(f"[NAVIGATE] タイムアウト、リトライ {retry_count}/{max_retries} を試行します...")
                    time.sleep(3)
                    continue
                else:
                    logger.error(f"[NAVIGATE] 読み込みタイムアウト（リトライ後も失敗）: {url}")
                    return False
            except Exception as e:
                error_str = str(e)
                # Check if it's a network/SSL error that might be recoverable
                if any(keyword in error_str.lower() for keyword in ['ssl', 'certificate', 'handshake', 'network', 'timeout']):
                    if retry_count < max_retries:
                        retry_count += 1
                        logger.warning(f"[NAVIGATE] ネットワークエラー（{error_str[:50]}）、リトライ {retry_count}/{max_retries} を試行します...")
                        time.sleep(3)
                        continue
                
                logger.error(f"[NAVIGATE] ナビゲーションエラー: {str(e)}")
                return False
        
        return False
    
    def _wait_for_page_load(self, timeout: int = 10):
        """ページの完全な読み込みを待機"""
        try:
            # Wait for document.readyState to be 'complete'
            WebDriverWait(self.driver, timeout).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            
            # Additional wait for dynamic content (AJAX, etc.)
            time.sleep(1)
            
            # Try to wait for common loading indicators to disappear
            loading_selectors = [
                ".loading", ".spinner", ".loader",
                "[class*='loading']", "[class*='spinner']",
            ]
            for selector in loading_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for elem in elements:
                        if elem.is_displayed():
                            # Wait for loading indicator to disappear
                            WebDriverWait(self.driver, 5).until_not(
                                EC.visibility_of(elem)
                            )
                except Exception:
                    pass
            
            # Final small wait for any remaining dynamic content
            time.sleep(1)
            
        except Exception as e:
            logger.debug(f"[WAIT_PAGE_LOAD] ページ読み込み待機エラー: {str(e)}")
            # Continue anyway - page might still be usable
    
    def get_current_url(self) -> str:
        """現在のページURLを取得"""
        return self.driver.current_url if self.driver else ""
    
    def get_page_text(self) -> str:
        """ページからすべての表示テキストを取得"""
        try:
            return self.driver.find_element(By.TAG_NAME, "body").text
        except Exception:
            return ""
    
    def find_elements_by_text(self, text_patterns: List[str], tag: str = "a") -> List:
        """テキストパターンのいずれかを含む要素を検索"""
        elements = []
        try:
            all_elements = self.driver.find_elements(By.TAG_NAME, tag)
            for element in all_elements:
                element_text = element.text.strip()
                for pattern in text_patterns:
                    if pattern in element_text:
                        elements.append(element)
                        break
        except Exception as e:
            logger.error(f"要素の検索エラー: {str(e)}")
        
        return elements
    
    def find_links_with_keywords(self, keywords: List[str]) -> List[Tuple[str, str]]:
        """
        キーワードを含むリンクを検索。戻り値: (テキスト, href)タプルのリスト
        より正確な検出のため、URLパターンとテキストを分けて評価
        """
        links = []
        try:
            logger.info(f"[FIND_LINKS] キーワードでリンクを検索中: {keywords[:3]}... (最初の3つを表示)")
            all_links = self.driver.find_elements(By.TAG_NAME, "a")
            logger.info(f"[FIND_LINKS] ページ上で{len(all_links)}件のリンクを発見")
            
            # Separate URL patterns from text keywords for better matching
            url_patterns = [kw for kw in keywords if kw.startswith("/") or "/" in kw]
            text_keywords = [kw for kw in keywords if kw not in url_patterns]
            
            for link in all_links:
                try:
                    text = link.text.strip()
                    href = link.get_attribute("href")
                    
                    if not href:
                        continue
                    
                    # Skip external links that don't match our domain (optional - can be relaxed)
                    # Skip mailto:, tel:, javascript: links
                    if href.startswith(("mailto:", "tel:", "javascript:", "#")):
                        continue
                    
                    href_lower = href.lower()
                    text_lower = text.lower()
                    
                    matched = False
                    
                    # First, check URL patterns (more reliable)
                    for pattern in url_patterns:
                        if pattern.lower() in href_lower:
                            links.append((text, href))
                            logger.info(f"[FIND_LINKS] URLパターンで一致: '{text}' -> {href} (パターン: {pattern})")
                            matched = True
                            break
                    
                    if matched:
                        continue
                    
                    # Then check text keywords (but be more selective)
                    # Only match if the keyword appears in a meaningful way
                    for keyword in text_keywords:
                        kw_lower = keyword.lower()
                        # Check if keyword is in text (exact word match preferred)
                        if kw_lower in text_lower:
                            # Additional validation: skip if it's clearly not an inquiry link
                            # (e.g., "contact us" in a blog post title)
                            skip_patterns = ["blog", "news", "article", "press", "media"]
                            should_skip = False
                            for skip in skip_patterns:
                                if skip in href_lower and "contact" not in href_lower and "inquiry" not in href_lower:
                                    should_skip = True
                                    break
                            
                            if not should_skip:
                                links.append((text, href))
                                logger.info(f"[FIND_LINKS] テキストキーワードで一致: '{text}' -> {href} (キーワード: {keyword})")
                                break
                        # Also check href for text keywords (but with lower priority)
                        elif kw_lower in href_lower:
                            # Only match if it's a clear inquiry-related path
                            if any(inq in href_lower for inq in ["contact", "inquiry", "問い合わせ", "問合せ", "toiawase"]):
                                links.append((text, href))
                                logger.info(f"[FIND_LINKS] href内キーワードで一致: '{text}' -> {href} (キーワード: {keyword})")
                                break
                            
                except Exception:
                    continue
            
            logger.info(f"[FIND_LINKS] 一致するリンクを合計{len(links)}件発見")
                    
        except Exception as e:
            logger.error(f"[FIND_LINKS] リンク検索エラー: {str(e)}")
        
        return links
    
    def click_element(self, element, use_js_fallback: bool = True) -> bool:
        """要素を安全にクリック（複数の方法を試行）"""
        try:
            element_text = element.text.strip() or element.get_attribute("value") or "button"
            logger.info(f"[CLICK] 要素のクリックを試行中: '{element_text[:50]}'")
            
            # Method 1: Standard Selenium click with scrolling
            try:
                logger.debug(f"[CLICK] 方法1: 標準的なクリック")
                # Scroll into view (center alignment for better visibility)
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});", element)
                time.sleep(0.5)
                
                # Wait for element to be clickable
                from selenium.webdriver.support import expected_conditions as EC
                WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, element.get_attribute('xpath') if element.get_attribute('xpath') else '.'))
                )
                
                element.click()
                logger.info(f"[CLICK] 正常にクリックしました（標準的な方法）: '{element_text[:50]}'")
                time.sleep(2)
                return True
                
            except Exception as click_error:
                logger.warning(f"[CLICK] 標準的なクリックに失敗: {str(click_error)}")
                
                # Method 2: JavaScript click as fallback
                if use_js_fallback:
                    try:
                        logger.debug(f"[CLICK] 方法2: JavaScriptクリック")
                        self.driver.execute_script("arguments[0].click();", element)
                        logger.info(f"[CLICK] 正常にクリックしました（JavaScript）: '{element_text[:50]}'")
                        time.sleep(2)
                        return True
                    except Exception as js_error:
                        logger.error(f"[CLICK] JavaScriptクリックも失敗: {str(js_error)}")
                        
                        # Method 3: Try to remove any overlay and click
                        try:
                            logger.debug(f"[CLICK] 方法3: オーバーレイを削除してクリック")
                            # Remove common overlay elements
                            self.driver.execute_script("""
                                var overlays = document.querySelectorAll('.overlay, .modal-backdrop, [class*="overlay"]');
                                overlays.forEach(function(el) { el.style.display = 'none'; });
                            """)
                            time.sleep(0.3)
                            self.driver.execute_script("arguments[0].click();", element)
                            logger.info(f"[CLICK] 正常にクリックしました（オーバーレイ削除後）: '{element_text[:50]}'")
                            time.sleep(2)
                            return True
                        except Exception as overlay_error:
                            logger.error(f"[CLICK] オーバーレイ削除後のクリックも失敗: {str(overlay_error)}")
                            raise click_error
                else:
                    raise click_error
                    
        except Exception as e:
            logger.error(f"[CLICK] 要素のクリックエラー（すべての方法が失敗）: {str(e)}")
            return False
    
    def fill_input(self, element, value: str, clear_first: bool = True) -> bool:
        """入力フィールドに値を入力（リッチテキストエディタにも対応）"""
        try:
            # Check if element is still valid (not stale)
            try:
                _ = element.tag_name
            except Exception as stale_check:
                if "stale" in str(stale_check).lower() or "no such element" in str(stale_check).lower():
                    logger.warning(f"[FILL_INPUT] 要素が無効になりました（stale element）、スキップします")
                    return False
                raise
            
            field_name = element.get_attribute("name") or element.get_attribute("id") or "unknown"
            tag_name = element.tag_name.lower()
            
            # Check if this is a rich text editor (TinyMCE, CKEditor, contenteditable など)
            is_rich_editor = False
            is_contenteditable = False
            try:
                # Check for common rich text editor classes/ids
                class_attr = (element.get_attribute("class") or "").lower()
                id_attr = (element.get_attribute("id") or "").lower()
                contenteditable_attr = (element.get_attribute("contenteditable") or "").lower()
                
                rich_editor_keywords = ["tinymce", "ckeditor", "froala", "quill", "summernote", "trumbowyg", "editor"]
                if any(kw in class_attr or kw in id_attr for kw in rich_editor_keywords):
                    is_rich_editor = True
                    logger.info(f"[FILL_INPUT] リッチテキストエディタを検出: {field_name}")
                if contenteditable_attr == "true":
                    is_contenteditable = True
                    is_rich_editor = True
                    logger.info(f"[FILL_INPUT] contenteditableエディタを検出: {field_name}")
            except Exception:
                pass
            
            # Try to fill rich text editor via iframe / contenteditable
            if is_rich_editor or tag_name == "textarea":
                try:
                    # Check if there's an associated iframe (common for rich text editors)
                    iframe = None
                    try:
                        # Try to find iframe near the textarea
                        parent = element.find_element(By.XPATH, "..")
                        iframes = parent.find_elements(By.TAG_NAME, "iframe")
                        if iframes:
                            iframe = iframes[0]
                            logger.debug(f"[FILL_INPUT] リッチテキストエディタのiframeを発見")
                    except Exception:
                        pass
                    
                    if iframe:
                        # Switch to iframe and set content
                        self.driver.switch_to.frame(iframe)
                        try:
                            body = self.driver.find_element(By.TAG_NAME, "body")
                            # Clear and set content
                            self.driver.execute_script("arguments[0].innerHTML = '';", body)
                            self.driver.execute_script("arguments[0].innerText = arguments[1];", body, value)
                            logger.info(f"[FILL_INPUT] リッチテキストエディタ（iframe）に値を設定しました")
                            return True
                        finally:
                            self.driver.switch_to.default_content()
                    elif is_contenteditable:
                        # Directly set content on contenteditable要素
                        try:
                            self.driver.execute_script(
                                "arguments[0].innerHTML = ''; arguments[0].innerText = arguments[1];",
                                element,
                                value,
                            )
                            # Trigger input event
                            self.driver.execute_script("""
                                var event = new Event('input', { bubbles: true });
                                arguments[0].dispatchEvent(event);
                            """, element)
                            logger.info(f"[FILL_INPUT] contenteditableエディタに値を設定しました")
                            return True
                        except Exception as ce_err:
                            logger.debug(f"[FILL_INPUT] contenteditable設定に失敗、通常の入力方法を試行: {str(ce_err)}")
                except Exception as e:
                    logger.debug(f"[FILL_INPUT] リッチテキストエディタのiframe処理に失敗、通常の方法を試行: {str(e)}")
                    # Fall through to normal input method
            
            # Normal input method
            if clear_first:
                logger.debug(f"[FILL_INPUT] フィールドをクリア中: {field_name}")
                element.clear()
            logger.info(f"[FILL_INPUT] フィールド '{field_name}' に値を入力中: {value[:50]}...")
            
            # For textarea, try JavaScript method first (more reliable)
            if tag_name == "textarea":
                try:
                    self.driver.execute_script("arguments[0].value = arguments[1];", element, value)
                    # Trigger input event to notify the form
                    self.driver.execute_script("""
                        var event = new Event('input', { bubbles: true });
                        arguments[0].dispatchEvent(event);
                    """, element)
                    logger.debug(f"[FILL_INPUT] テキストエリアにJavaScriptで値を設定しました")
                except Exception as js_err:
                    logger.debug(f"[FILL_INPUT] JavaScript設定に失敗、send_keysを試行: {str(js_err)}")
                    element.send_keys(value)
            else:
                element.send_keys(value)
            
            logger.debug(f"[FILL_INPUT] フィールドの入力に成功: {field_name}")
            return True
        except Exception as e:
            logger.error(f"[FILL_INPUT] フィールド {field_name} の入力エラー: {str(e)}")
            return False
    
    def select_dropdown_option(self, element, preferred_texts: List[str]) -> Tuple[bool, str]:
        """
        優先リストからドロップダウンオプションを選択
        優先オプションが見つからない場合は最初の有効なオプションを選択
        戻り値: (成功, 選択された値)
        """
        try:
            field_name = element.get_attribute("name") or element.get_attribute("id") or "unknown"
            logger.info(f"[SELECT_DROPDOWN] ドロップダウン '{field_name}' から優先設定で選択中: {preferred_texts}")
            select = Select(element)
            options = select.options
            logger.debug(f"[SELECT_DROPDOWN] ドロップダウン内で{len(options)}個のオプションを発見")
            
            # Try to find preferred option
            for pref_text in preferred_texts:
                for option in options:
                    option_text = option.text.strip()
                    option_value = option.get_attribute("value") or ""
                    if pref_text in option_text or pref_text in option_value:
                        logger.info(f"[SELECT_DROPDOWN] 一致を発見: '{pref_text}' が '{option_text}' に含まれています")
                        select.select_by_visible_text(option_text)
                        logger.info(f"[SELECT_DROPDOWN] 正常に選択しました: {option_text}")
                        return True, option_text
            
            # No preferred option found - try to select first non-empty option as fallback
            logger.warning(f"[SELECT_DROPDOWN] ドロップダウン '{field_name}' で優先オプションが見つかりませんでした。最初の有効なオプションを選択します")
            
            for idx, option in enumerate(options):
                try:
                    option_text = option.text.strip()
                    option_value = option.get_attribute("value") or ""
                    
                    # Skip empty options (often the first "選択してください" option)
                    if not option_text and not option_value:
                        continue
                    
                    # Skip placeholder options
                    placeholder_keywords = ["選択", "select", "---", "---", "未選択", "指定なし", "選んでください"]
                    if any(pk in option_text.lower() for pk in placeholder_keywords) and idx == 0:
                        continue
                    
                    # Select this option
                    if option_value:
                        select.select_by_value(option_value)
                    else:
                        select.select_by_visible_text(option_text)
                    
                    logger.info(f"[SELECT_DROPDOWN] フォールバック: '{option_text}' を選択しました")
                    return True, option_text
                    
                except Exception as e:
                    logger.debug(f"[SELECT_DROPDOWN] オプション {idx} の選択に失敗: {str(e)}")
                    continue
            
            # Last resort: select by index (skip first if there are multiple options)
            try:
                if len(options) > 1:
                    select.select_by_index(1)
                    selected_text = select.first_selected_option.text
                    logger.info(f"[SELECT_DROPDOWN] インデックスで選択: '{selected_text}'")
                    return True, selected_text
                elif len(options) == 1:
                    select.select_by_index(0)
                    selected_text = select.first_selected_option.text
                    logger.info(f"[SELECT_DROPDOWN] 唯一のオプションを選択: '{selected_text}'")
                    return True, selected_text
            except Exception as e:
                logger.error(f"[SELECT_DROPDOWN] インデックス選択も失敗: {str(e)}")
            
            logger.error(f"[SELECT_DROPDOWN] ドロップダウン '{field_name}' の選択に完全に失敗しました")
            return False, ""
            
        except Exception as e:
            logger.error(f"[SELECT_DROPDOWN] ドロップダウン選択エラー: {str(e)}")
            return False, ""
    
    def check_checkbox(self, element) -> bool:
        """チェックボックスが未チェックの場合にチェック"""
        try:
            if not element.is_selected():
                # Try to click the checkbox
                try:
                    # Scroll into view first
                    self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                    time.sleep(0.3)
                    element.click()
                    logger.info("チェックボックスをチェックしました（標準的な方法）")
                except Exception as click_err:
                    # Try JavaScript click as fallback
                    logger.debug(f"標準クリック失敗、JavaScriptで試行: {str(click_err)}")
                    self.driver.execute_script("arguments[0].checked = true; arguments[0].click();", element)
                    logger.info("チェックボックスをチェックしました（JavaScript）")
            else:
                logger.debug("チェックボックスは既にチェックされています")
            return True
        except Exception as e:
            logger.error(f"チェックボックスエラー: {str(e)}")
            return False
    
    def find_form_elements(self) -> List:
        """
        すべてのフォーム入力要素を検索
        より包括的な検出: input, textarea, select, contenteditable要素を含む
        """
        elements = []
        try:
            # Wait a moment for dynamic content to load
            import time
            time.sleep(0.5)
            
            # Input fields (excluding hidden, submit, button, reset types)
            inputs = self.driver.find_elements(By.TAG_NAME, "input")
            for inp in inputs:
                try:
                    input_type = (inp.get_attribute("type") or "text").lower()
                    # Skip hidden, submit, button, reset, image inputs
                    if input_type not in ["hidden", "submit", "button", "reset", "image", "file"]:
                        # Check if element is visible and enabled
                        if inp.is_displayed() and inp.is_enabled():
                            elements.append(inp)
                        elif not inp.is_displayed():
                            # Include hidden but potentially fillable fields (some forms use hidden fields that become visible)
                            # But skip truly hidden fields (type=hidden)
                            if input_type != "hidden":
                                elements.append(inp)
                except Exception:
                    # If we can't check visibility, include it anyway
                    elements.append(inp)
            
            # Textareas
            textareas = self.driver.find_elements(By.TAG_NAME, "textarea")
            for ta in textareas:
                try:
                    if ta.is_displayed() and ta.is_enabled():
                        elements.append(ta)
                    else:
                        # Include textareas even if not visible (might become visible after interaction)
                        elements.append(ta)
                except Exception:
                    elements.append(ta)
            
            # Select dropdowns
            selects = self.driver.find_elements(By.TAG_NAME, "select")
            for sel in selects:
                try:
                    if sel.is_displayed() and sel.is_enabled():
                        elements.append(sel)
                    else:
                        # Include selects even if not visible
                        elements.append(sel)
                except Exception:
                    elements.append(sel)
            
            # Contenteditable elements (rich text editors)
            try:
                contenteditables = self.driver.find_elements(
                    By.CSS_SELECTOR, "[contenteditable='true'], [contenteditable='']"
                )
                for ce in contenteditables:
                    try:
                        # Only include if it's likely a form field (not just any editable div)
                        tag_name = ce.tag_name.lower()
                        if tag_name in ["div", "section", "article", "p", "span"]:
                            # Check if it's inside a form or has form-like attributes
                            parent_form = None
                            try:
                                parent_form = ce.find_element(By.XPATH, "./ancestor::form[1]")
                            except Exception:
                                pass
                            
                            # Include if inside a form, or if it has form-like classes/ids
                            class_attr = (ce.get_attribute("class") or "").lower()
                            id_attr = (ce.get_attribute("id") or "").lower()
                            if parent_form or any(kw in class_attr or kw in id_attr 
                                                for kw in ["message", "content", "body", "text", "editor", "textarea"]):
                                if ce.is_displayed():
                                    elements.append(ce)
                    except Exception:
                        continue
            except Exception as e:
                logger.debug(f"[FIND_FORM_ELEMENTS] contenteditable要素の検索エラー: {str(e)}")
            
            # Try to find elements in iframes (some forms are in iframes)
            try:
                iframes = self.driver.find_elements(By.TAG_NAME, "iframe")
                for iframe in iframes:
                    try:
                        # Switch to iframe
                        self.driver.switch_to.frame(iframe)
                        # Find elements in iframe
                        iframe_inputs = self.driver.find_elements(By.TAG_NAME, "input")
                        iframe_textareas = self.driver.find_elements(By.TAG_NAME, "textarea")
                        iframe_selects = self.driver.find_elements(By.TAG_NAME, "select")
                        
                        for elem in iframe_inputs + iframe_textareas + iframe_selects:
                            try:
                                input_type = (elem.get_attribute("type") or "text").lower()
                                if input_type not in ["hidden", "submit", "button", "reset", "image", "file"]:
                                    if elem.is_displayed() and elem.is_enabled():
                                        elements.append(elem)
                            except Exception:
                                pass
                        
                        # Switch back to default content
                        self.driver.switch_to.default_content()
                    except Exception as e:
                        # If iframe access fails, switch back and continue
                        try:
                            self.driver.switch_to.default_content()
                        except Exception:
                            pass
                        logger.debug(f"[FIND_FORM_ELEMENTS] iframe内の要素検索エラー: {str(e)}")
                        continue
            except Exception as e:
                logger.debug(f"[FIND_FORM_ELEMENTS] iframe検索エラー: {str(e)}")
            
            # Remove duplicates (same element might be found multiple times)
            unique_elements = []
            seen = set()
            for elem in elements:
                try:
                    elem_id = id(elem)  # Use Python id() to uniquely identify elements
                    if elem_id not in seen:
                        seen.add(elem_id)
                        unique_elements.append(elem)
                except Exception:
                    # If we can't get id, include it anyway
                    unique_elements.append(elem)
            
            logger.info(f"[FIND_FORM_ELEMENTS] {len(unique_elements)}個のフォーム要素を検出しました")
            return unique_elements
            
        except Exception as e:
            logger.error(f"[FIND_FORM_ELEMENTS] フォーム要素の検索エラー: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
        
        return elements
    
    def find_form_containers(self) -> List:
        """
        ページ上のすべてのフォームコンテナ（<form>タグ）を取得
        フォームタグがない場合は、フォーム要素を含む親要素を取得
        """
        forms = []
        try:
            # First, try to find <form> tags
            form_tags = self.driver.find_elements(By.TAG_NAME, "form")
            if form_tags:
                logger.debug(f"[FIND_FORM_CONTAINERS] <form>タグを{len(form_tags)}個発見")
                forms.extend(form_tags)
            else:
                # If no <form> tags, try to find containers with form elements
                # Look for common form container patterns
                form_elements = self.find_form_elements()
                if form_elements:
                    # Get unique parent containers (use list to avoid hash issues with WebElement)
                    containers = []
                    seen_ids = set()
                    for elem in form_elements[:10]:  # Check first 10 elements to find containers
                        try:
                            # Try to find the nearest form-like container
                            try:
                                parent = elem.find_element(By.XPATH, "./ancestor::form[1]")
                            except Exception:
                                try:
                                    parent = elem.find_element(By.XPATH, "./ancestor::div[contains(@class, 'form')][1]")
                                except Exception:
                                    try:
                                        parent = elem.find_element(By.XPATH, "./ancestor::section[contains(@class, 'form')][1]")
                                    except Exception:
                                        parent = None
                            
                            if parent:
                                # Use element ID or location to avoid duplicates
                                try:
                                    parent_id = parent.id
                                    if parent_id not in seen_ids:
                                        seen_ids.add(parent_id)
                                        containers.append(parent)
                                except Exception:
                                    # If no ID, just add it (might have duplicates but that's okay)
                                    containers.append(parent)
                        except Exception:
                            # If no specific container, try parent element
                            try:
                                parent = elem.find_element(By.XPATH, "./..")
                                if parent:
                                    try:
                                        parent_id = parent.id
                                        if parent_id not in seen_ids:
                                            seen_ids.add(parent_id)
                                            containers.append(parent)
                                    except Exception:
                                        containers.append(parent)
                            except Exception:
                                pass
                    forms = containers
                    logger.debug(f"[FIND_FORM_CONTAINERS] フォーム要素のコンテナを{len(forms)}個発見（<form>タグなし）")
        except Exception as e:
            logger.warning(f"[FIND_FORM_CONTAINERS] フォームコンテナの検索エラー: {str(e)}")
        
        return forms
    
    def detect_captcha(self, form_container=None) -> bool:
        """
        フォーム内にCAPTCHAが存在するか検出
        form_containerが指定された場合、そのフォーム内のCAPTCHAのみを検出
        form_containerがNoneの場合、すべてのフォーム内のCAPTCHAを検出
        """
        try:
            # If form_container is specified, only check within that form
            if form_container:
                return self._detect_captcha_in_container(form_container)
            
            # Otherwise, check all forms on the page
            forms = self.find_form_containers()
            if not forms:
                # No forms found, check entire page (fallback)
                logger.debug("[DETECT_CAPTCHA] フォームが見つかりませんでした。ページ全体をチェックします")
                return self._detect_captcha_in_page()
            
            # Check each form for CAPTCHA
            for form in forms:
                if self._detect_captcha_in_container(form):
                    logger.warning("[DETECT_CAPTCHA] フォーム内にCAPTCHAを検出しました")
                    return True
            
            logger.debug("[DETECT_CAPTCHA] フォーム内にCAPTCHAは見つかりませんでした")
            return False
            
        except Exception as e:
            logger.error(f"CAPTCHA検出エラー: {str(e)}")
            return False
    
    def _detect_captcha_in_container(self, container) -> bool:
        """指定されたコンテナ（フォーム）内のCAPTCHAを検出"""
        try:
            # Get container's HTML content
            container_html = container.get_attribute("outerHTML") or ""
            container_html_lower = container_html.lower()
            
            # Check for CAPTCHA keywords in container HTML
            for keyword in config.CAPTCHA_KEYWORDS:
                if keyword.lower() in container_html_lower:
                    logger.debug(f"[DETECT_CAPTCHA] フォーム内でCAPTCHAキーワードを検出: {keyword}")
                    return True
            
            # Check for iframe with captcha within the container
            try:
                iframes = container.find_elements(By.TAG_NAME, "iframe")
                for iframe in iframes:
                    src = iframe.get_attribute("src") or ""
                    if any(kw in src.lower() for kw in ["recaptcha", "captcha"]):
                        logger.debug("[DETECT_CAPTCHA] フォーム内でCAPTCHA iframeを検出")
                        return True
            except Exception:
                pass
            
            return False
            
        except Exception as e:
            logger.debug(f"[DETECT_CAPTCHA] コンテナ内のCAPTCHA検出エラー: {str(e)}")
            return False
    
    def _detect_captcha_in_page(self) -> bool:
        """ページ全体のCAPTCHAを検出（フォールバック用）"""
        try:
            page_source = self.driver.page_source.lower()
            
            for keyword in config.CAPTCHA_KEYWORDS:
                if keyword.lower() in page_source:
                    logger.warning(f"[DETECT_CAPTCHA] ページ全体でCAPTCHAを検出: {keyword}")
                    return True
            
            # Check for iframe with captcha
            iframes = self.driver.find_elements(By.TAG_NAME, "iframe")
            for iframe in iframes:
                src = iframe.get_attribute("src")
                if src and any(kw in src.lower() for kw in ["recaptcha", "captcha"]):
                    logger.warning("[DETECT_CAPTCHA] ページ全体でCAPTCHA iframeを検出")
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"[DETECT_CAPTCHA] ページ全体のCAPTCHA検出エラー: {str(e)}")
            return False
    
    def is_captcha_visible(self, form_container=None) -> bool:
        """
        フォーム内でCAPTCHAが実際に表示されている（アクティブ）かチェック
        ページソースに残っているだけの場合はFalseを返す
        form_containerが指定された場合、そのフォーム内のCAPTCHAのみをチェック
        """
        try:
            # Get forms to check
            if form_container:
                containers = [form_container]
            else:
                containers = self.find_form_containers()
                if not containers:
                    # No forms found, check entire page (fallback)
                    logger.debug("[IS_CAPTCHA_VISIBLE] フォームが見つかりませんでした。ページ全体をチェックします")
                    return self._is_captcha_visible_in_page()
            
            # Check each form for visible CAPTCHA
            for container in containers:
                if self._is_captcha_visible_in_container(container):
                    logger.warning("[IS_CAPTCHA_VISIBLE] フォーム内で表示されているCAPTCHAを検出しました")
                    return True
            
            logger.debug("[IS_CAPTCHA_VISIBLE] フォーム内に表示されているCAPTCHAは見つかりませんでした")
            return False
            
        except Exception as e:
            logger.debug(f"[IS_CAPTCHA_VISIBLE] CAPTCHA可視性チェックエラー: {str(e)}")
            # If we can't check visibility, fall back to basic detection
            return self.detect_captcha(form_container)
    
    def _is_captcha_visible_in_container(self, container) -> bool:
        """指定されたコンテナ（フォーム）内で表示されているCAPTCHAをチェック"""
        try:
            # Check for visible CAPTCHA elements within the container
            captcha_selectors = [
                ".g-recaptcha",
                "#recaptcha",
                "[data-sitekey]",  # reCAPTCHA site key
                ".h-captcha",
                "[id*='captcha']",
                "[class*='captcha']"
            ]
            
            for selector in captcha_selectors:
                try:
                    # Find elements within the container
                    elements = container.find_elements(By.CSS_SELECTOR, selector)
                    for elem in elements:
                        # Check if element is actually visible
                        if elem.is_displayed():
                            # Check if it's in viewport (not hidden)
                            try:
                                # Get element location and size
                                location = elem.location
                                size = elem.size
                                if location and size and size['width'] > 0 and size['height'] > 0:
                                    logger.debug(f"[IS_CAPTCHA_VISIBLE] フォーム内で表示されているCAPTCHA要素を検出: {selector}")
                                    return True
                            except Exception:
                                pass
                except Exception:
                    continue
            
            # Check for visible iframes with captcha within the container
            try:
                iframes = container.find_elements(By.TAG_NAME, "iframe")
                for iframe in iframes:
                    try:
                        src = iframe.get_attribute("src") or ""
                        if any(kw in src.lower() for kw in ["recaptcha", "captcha"]):
                            # Check if iframe is visible
                            if iframe.is_displayed():
                                location = iframe.location
                                size = iframe.size
                                if location and size and size['width'] > 0 and size['height'] > 0:
                                    logger.debug("[IS_CAPTCHA_VISIBLE] フォーム内で表示されているCAPTCHA iframeを検出")
                                    return True
                    except Exception:
                        continue
            except Exception:
                pass
            
            return False
            
        except Exception as e:
            logger.debug(f"[IS_CAPTCHA_VISIBLE] コンテナ内のCAPTCHA可視性チェックエラー: {str(e)}")
            return False
    
    def _is_captcha_visible_in_page(self) -> bool:
        """ページ全体で表示されているCAPTCHAをチェック（フォールバック用）"""
        try:
            # Check for visible CAPTCHA elements (not just in source)
            captcha_selectors = [
                ".g-recaptcha",
                "#recaptcha",
                "[data-sitekey]",  # reCAPTCHA site key
                ".h-captcha",
                "[id*='captcha']",
                "[class*='captcha']"
            ]
            
            for selector in captcha_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for elem in elements:
                        # Check if element is actually visible
                        if elem.is_displayed():
                            # Check if it's in viewport (not hidden)
                            try:
                                # Get element location and size
                                location = elem.location
                                size = elem.size
                                if location and size and size['width'] > 0 and size['height'] > 0:
                                    logger.warning(f"[IS_CAPTCHA_VISIBLE] ページ全体で表示されているCAPTCHA要素を検出: {selector}")
                                    return True
                            except Exception:
                                pass
                except Exception:
                    continue
            
            # Check for visible iframes with captcha
            iframes = self.driver.find_elements(By.TAG_NAME, "iframe")
            for iframe in iframes:
                try:
                    src = iframe.get_attribute("src")
                    if src and any(kw in src.lower() for kw in ["recaptcha", "captcha"]):
                        # Check if iframe is visible
                        if iframe.is_displayed():
                            location = iframe.location
                            size = iframe.size
                            if location and size and size['width'] > 0 and size['height'] > 0:
                                logger.warning("[IS_CAPTCHA_VISIBLE] ページ全体で表示されているCAPTCHA iframeを検出しました")
                                return True
                except Exception:
                    continue
            
            return False
            
        except Exception as e:
            logger.debug(f"[IS_CAPTCHA_VISIBLE] ページ全体のCAPTCHA可視性チェックエラー: {str(e)}")
            return False
    
    def detect_validation_error(self) -> bool:
        """バリデーションエラーが存在するか検出"""
        try:
            # Common error class patterns
            error_selectors = [
                ".error", ".alert-error", ".alert-danger",
                "[class*='error']", "[class*='invalid']",
                ".validation-error", ".form-error"
            ]
            
            for selector in error_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for elem in elements:
                        if elem.is_displayed() and elem.text.strip():
                            logger.warning(f"バリデーションエラーを検出しました: {elem.text}")
                            return True
                except Exception:
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"バリデーションエラー検出に失敗: {str(e)}")
            return False
    
    def find_button_by_keywords(self, keywords: List[str]) -> Optional:
        """
        テキスト/属性キーワードで送信ボタンを検索 - ENHANCED VERSION
        Multiple detection methods with scoring for better accuracy
        """
        try:
            logger.info(f"[FIND_BUTTON] キーワードでボタンを検索中: {keywords}")
            lower_keywords = [kw.lower() for kw in keywords]
            
            # Helper: check if any keyword appears in given text
            def _matches(text: str) -> bool:
                if not text:
                    return False
                t = text.lower()
                return any(kw in t for kw in lower_keywords)
            
            # Helper: score a button based on how well it matches
            def _score_button(element) -> int:
                score = 0
                try:
                    text = (element.text or "").strip().lower()
                    value = (element.get_attribute("value") or "").lower()
                    name = (element.get_attribute("name") or "").lower()
                    btn_type = (element.get_attribute("type") or "").lower()
                    class_attr = (element.get_attribute("class") or "").lower()
                    
                    all_text = f"{text} {value} {name}"
                    
                    # Exact match with keywords gets highest score
                    for kw in lower_keywords:
                        if kw == text or kw == value:
                            score += 100
                        elif kw in all_text:
                            score += 50
                    
                    # type="submit" is a strong indicator
                    if btn_type == "submit":
                        score += 30
                    
                    # Class names containing submit/send
                    if "submit" in class_attr or "send" in class_attr:
                        score += 20
                    
                    # Penalize if it looks like a back/cancel button
                    back_keywords = ["戻る", "back", "cancel", "キャンセル", "修正"]
                    if any(bk in all_text for bk in back_keywords):
                        score -= 100
                    
                except Exception:
                    pass
                return score
            
            # 1) <button> 要素
            buttons = self.driver.find_elements(By.TAG_NAME, "button")
            logger.debug(f"[FIND_BUTTON] <button>要素を{len(buttons)}個発見")
            for button in buttons:
                try:
                    if not button.is_displayed():
                        continue
                    text = button.text.strip()
                    value = button.get_attribute("value") or ""
                    name = button.get_attribute("name") or ""
                    aria_label = button.get_attribute("aria-label") or ""
                    all_text = f"{text} {value} {name} {aria_label}"
                    if _matches(all_text):
                        if button.get_attribute("disabled"):
                            logger.debug(f"[FIND_BUTTON] <button>が無効化されています: '{text}'")
                            continue
                        logger.info(f"[FIND_BUTTON] <button>で一致を発見: '{text or aria_label}'")
                        return button
                except Exception:
                    continue
            
            # 2) <input type='submit'|'button'> 要素
            inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='submit'], input[type='button']")
            logger.debug(f"[FIND_BUTTON] <input> submit/button要素を{len(inputs)}個発見")
            for inp in inputs:
                try:
                    if not inp.is_displayed():
                        continue
                    value = inp.get_attribute("value") or ""
                    name = inp.get_attribute("name") or ""
                    aria_label = inp.get_attribute("aria-label") or ""
                    all_text = f"{value} {name} {aria_label}"
                    if _matches(all_text):
                        if inp.get_attribute("disabled"):
                            logger.debug(f"[FIND_BUTTON] <input>が無効化されています: '{value}'")
                            continue
                        logger.info(f"[FIND_BUTTON] <input>で一致を発見: '{value or aria_label}'")
                        return inp
                except Exception:
                    continue
            
            # 3) role=button や onclick を持つ a/div/span など
            role_buttons = self.driver.find_elements(By.CSS_SELECTOR, "[role='button'], a, div, span")
            logger.debug(f"[FIND_BUTTON] role=button/onclick候補要素を{len(role_buttons)}個チェック中")
            for elem in role_buttons:
                try:
                    if not elem.is_displayed():
                        continue
                    tag = elem.tag_name.lower()
                    text = elem.text.strip()
                    aria_label = elem.get_attribute("aria-label") or ""
                    onclick = elem.get_attribute("onclick") or ""
                    role = elem.get_attribute("role") or ""
                    classes = elem.get_attribute("class") or ""
                    
                    # ボタンらしい見た目・属性を持つか判定
                    looks_like_button = (
                        role == "button"
                        or "btn" in classes
                        or "button" in classes
                        or (tag == "a" and onclick)
                    )
                    
                    if not looks_like_button:
                        continue
                    
                    all_text = f"{text} {aria_label} {onclick}"
                    if _matches(all_text):
                        logger.info(f"[FIND_BUTTON] 属性ボタンで一致を発見: tag={tag}, text='{text or aria_label}'")
                        return elem
                except Exception:
                    continue
            
            # 4) XPath でのフォールバック検索
            logger.debug(f"[FIND_BUTTON] XPathを使用して追加検索中...")
            for keyword in lower_keywords:
                try:
                    xpath = (
                        "//*[self::button or self::input[@type='submit'] or self::input[@type='button'] "
                        "or @role='button' or (self::a and @onclick)]"
                        f"[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{keyword}')]"
                    )
                    elements = self.driver.find_elements(By.XPATH, xpath)
                    for elem in elements:
                        try:
                            if elem.is_displayed() and not elem.get_attribute("disabled"):
                                logger.info(f"[FIND_BUTTON] XPathで一致を発見: キーワード '{keyword}'")
                                return elem
                        except Exception:
                            continue
                except Exception:
                    continue
            
            # 5) フォーム内の最後のsubmit/button要素をフォールバックとして使用
            logger.debug(f"[FIND_BUTTON] フォーム内の最後のsubmit/button要素を検索中...")
            try:
                forms = self.driver.find_elements(By.TAG_NAME, "form")
                for form in forms:
                    try:
                        # Find all submit/button elements in form
                        form_buttons = form.find_elements(
                            By.CSS_SELECTOR, 
                            "button[type='submit'], input[type='submit'], button:not([type]), input[type='button']"
                        )
                        if form_buttons:
                            # Get the last button (often the submit button)
                            last_button = form_buttons[-1]
                            if last_button.is_displayed() and not last_button.get_attribute("disabled"):
                                logger.info(f"[FIND_BUTTON] フォーム内の最後のボタンを発見（フォールバック）")
                                return last_button
                    except Exception:
                        continue
            except Exception as e:
                logger.debug(f"[FIND_BUTTON] フォーム内ボタン検索エラー: {str(e)}")
            
            # 6) データ属性やクラス名から検索
            logger.debug(f"[FIND_BUTTON] データ属性やクラス名から検索中...")
            try:
                # Common submit button class patterns
                submit_selectors = [
                    "[class*='submit']",
                    "[class*='send']",
                    "[id*='submit']",
                    "[id*='send']",
                    "[data-action*='submit']",
                    "[data-action*='send']",
                    "[name*='submit']",
                    "[name*='send']"
                ]
                for selector in submit_selectors:
                    try:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        for elem in elements:
                            try:
                                if elem.is_displayed() and not elem.get_attribute("disabled"):
                                    tag_name = elem.tag_name.lower()
                                    # Only consider button-like elements
                                    if tag_name in ["button", "input", "a"]:
                                        logger.info(f"[FIND_BUTTON] データ属性/クラス名から一致を発見: {selector}")
                                        return elem
                            except Exception:
                                continue
                    except Exception:
                        continue
            except Exception as e:
                logger.debug(f"[FIND_BUTTON] データ属性検索エラー: {str(e)}")
            
            # 7) iframe内のボタンを検索
            logger.debug(f"[FIND_BUTTON] iframe内のボタンを検索中...")
            try:
                iframes = self.driver.find_elements(By.TAG_NAME, "iframe")
                for iframe in iframes:
                    try:
                        self.driver.switch_to.frame(iframe)
                        iframe_buttons = self.driver.find_elements(By.TAG_NAME, "button")
                        iframe_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='submit'], input[type='button']")
                        
                        for btn in iframe_buttons + iframe_inputs:
                            try:
                                if btn.is_displayed() and not btn.get_attribute("disabled"):
                                    text = btn.text.strip() or btn.get_attribute("value") or ""
                                    if _matches(text):
                                        logger.info(f"[FIND_BUTTON] iframe内で一致を発見: '{text}'")
                                        self.driver.switch_to.default_content()
                                        return btn
                            except Exception:
                                continue
                        
                        self.driver.switch_to.default_content()
                    except Exception as e:
                        try:
                            self.driver.switch_to.default_content()
                        except Exception:
                            pass
                        logger.debug(f"[FIND_BUTTON] iframe検索エラー: {str(e)}")
                        continue
            except Exception as e:
                logger.debug(f"[FIND_BUTTON] iframe検索エラー: {str(e)}")
            
            logger.warning(f"[FIND_BUTTON] キーワードに一致するボタンが見つかりませんでした: {keywords}")
            return None
            
        except Exception as e:
            logger.error(f"[FIND_BUTTON] ボタン検索エラー: {str(e)}")
            return None
    
    def take_screenshot(self, filepath: str) -> bool:
        """現在のページのスクリーンショットを取得"""
        try:
            self.driver.save_screenshot(filepath)
            return True
        except Exception as e:
            logger.error(f"スクリーンショットエラー: {str(e)}")
            return False
    
    def execute_script(self, script: str):
        """JavaScriptを実行"""
        try:
            return self.driver.execute_script(script)
        except Exception as e:
            logger.error(f"スクリプト実行エラー: {str(e)}")
            return None
