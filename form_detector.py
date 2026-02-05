"""
フォーム検出とインタラクションロジック
Enhanced version with improved form discovery, field filling, and submit button detection
"""

import logging
import re
import time
from typing import Optional, Dict, List, Tuple, Any
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import StaleElementReferenceException, NoSuchElementException
import config
from chrome_controller import ChromeController

logger = logging.getLogger(__name__)


class FormDetector:
    """お問い合わせフォームを検出して操作 - Enhanced version"""
    
    def __init__(self, controller: ChromeController):
        self.controller = controller
        self._filled_fields = set()  # Track which fields have been filled
        self._skip_check_callback = None  # Callback to check if skip was requested
    
    def set_skip_check_callback(self, callback):
        """
        Set a callback function that returns True if skip was requested.
        This allows the search loop to be interrupted by user action.
        """
        self._skip_check_callback = callback
    
    def _is_skip_requested(self) -> bool:
        """Check if skip was requested (via callback)"""
        if self._skip_check_callback:
            return self._skip_check_callback()
        return False
    
    def _fill_split_fields(self, elements: List, form_data: Dict[str, str]) -> int:
        """
        分割された入力フィールド（電話番号3分割、郵便番号2分割など）を処理
        戻り値: 入力したフィールド数
        """
        filled_count = 0
        try:
            # Group elements by their likely field type based on name/id patterns
            phone_fields = []
            postal_fields = []
            
            for elem in elements:
                try:
                    name = (elem.get_attribute("name") or "").lower()
                    id_attr = (elem.get_attribute("id") or "").lower()
                    input_type = (elem.get_attribute("type") or "text").lower()
                    
                    # Skip non-text inputs
                    if input_type not in ["text", "tel", "number"]:
                        continue
                    
                    # Check for phone field patterns (tel1, tel2, tel3 or phone1, phone2, phone3)
                    if any(pattern in name or pattern in id_attr for pattern in ["tel", "phone", "電話"]):
                        phone_fields.append(elem)
                    
                    # Check for postal code patterns (zip1, zip2 or postal1, postal2)
                    if any(pattern in name or pattern in id_attr for pattern in ["zip", "postal", "郵便"]):
                        postal_fields.append(elem)
                        
                except Exception:
                    continue
            
            # Handle split phone fields (3 parts: area code, exchange, subscriber)
            if len(phone_fields) >= 2:
                phone_value = form_data.get("phone", "") or form_data.get("tel", "")
                if phone_value:
                    # Remove non-digit characters
                    digits = re.sub(r'\D', '', phone_value)
                    
                    if len(phone_fields) == 3 and len(digits) >= 10:
                        # Split into 3 parts (e.g., 03-1234-5678 -> 03, 1234, 5678)
                        parts = [digits[:3], digits[3:7], digits[7:]]
                        for i, (field, part) in enumerate(zip(phone_fields[:3], parts)):
                            try:
                                if field.is_displayed():
                                    self.controller.fill_input(field, part)
                                    filled_count += 1
                                    logger.info(f"[SPLIT_FIELDS] 電話番号パート{i+1}を入力: {part}")
                            except Exception:
                                pass
                    elif len(phone_fields) == 2 and len(digits) >= 10:
                        # Split into 2 parts
                        parts = [digits[:4], digits[4:]]
                        for i, (field, part) in enumerate(zip(phone_fields[:2], parts)):
                            try:
                                if field.is_displayed():
                                    self.controller.fill_input(field, part)
                                    filled_count += 1
                                    logger.info(f"[SPLIT_FIELDS] 電話番号パート{i+1}を入力: {part}")
                            except Exception:
                                pass
            
            # Handle split postal code fields (2 parts: first 3 digits, last 4 digits)
            if len(postal_fields) >= 2:
                postal_value = form_data.get("postal_code", "") or form_data.get("zip", "")
                if postal_value:
                    # Remove non-digit characters
                    digits = re.sub(r'\D', '', postal_value)
                    
                    if len(digits) >= 7:
                        # Split into 2 parts (e.g., 100-0001 -> 100, 0001)
                        parts = [digits[:3], digits[3:7]]
                        for i, (field, part) in enumerate(zip(postal_fields[:2], parts)):
                            try:
                                if field.is_displayed():
                                    self.controller.fill_input(field, part)
                                    filled_count += 1
                                    logger.info(f"[SPLIT_FIELDS] 郵便番号パート{i+1}を入力: {part}")
                            except Exception:
                                pass
            
            return filled_count
            
        except Exception as e:
            logger.debug(f"[SPLIT_FIELDS] 分割フィールド処理エラー: {str(e)}")
            return filled_count
    
    def _is_field_required(self, element) -> bool:
        """
        フィールドが必須かどうかを複数の方法で判定 - COMPREHENSIVE CHECK
        Returns True if the field is required
        """
        try:
            # Method 1: Check HTML5 required attribute
            if element.get_attribute("required") is not None:
                return True
            
            # Method 2: Check aria-required attribute
            if element.get_attribute("aria-required") == "true":
                return True
            
            # Method 3: Check label text for required indicators
            try:
                label_text = self._get_element_label(element)
                if label_text:
                    required_indicators = [
                        "*", "必須", "required", "必", "※", 
                        "（必須）", "(必須)", "【必須】", "[必須]",
                        "＊", "★", "●"  # Japanese markers
                    ]
                    label_lower = label_text.lower()
                    if any(indicator in label_text or indicator in label_lower for indicator in required_indicators):
                        return True
            except Exception:
                pass
            
            # Method 4: Check CSS class names for required indicators
            try:
                class_attr = (element.get_attribute("class") or "").lower()
                required_class_keywords = ["required", "必須", "mandatory", "req", "must", "need"]
                if any(keyword in class_attr for keyword in required_class_keywords):
                    return True
            except Exception:
                pass
            
            # Method 5: Check parent element for required indicators
            try:
                parent = element.find_element(By.XPATH, "..")
                parent_class = (parent.get_attribute("class") or "").lower()
                if any(kw in parent_class for kw in ["required", "必須", "mandatory"]):
                    return True
                
                # Check parent text (first 200 chars)
                parent_text = parent.text[:200] if parent.text else ""
                if parent_text:
                    required_indicators = ["*", "必須", "required", "必", "※"]
                    if any(indicator in parent_text for indicator in required_indicators):
                        return True
            except Exception:
                pass
            
            # Method 6: Check for validation attributes
            try:
                # Check for pattern, minlength, maxlength (often indicates required)
                if element.get_attribute("pattern") or element.get_attribute("minlength"):
                    # These often indicate the field is important
                    pass  # Don't return True, just note it
            except Exception:
                pass
            
            # Method 7: Check data attributes
            try:
                data_required = element.get_attribute("data-required")
                data_validate = element.get_attribute("data-validate")
                if data_required == "true" or (data_validate and "required" in data_validate.lower()):
                    return True
            except Exception:
                pass
            
            return False
            
        except Exception as e:
            logger.debug(f"[IS_REQUIRED] 必須チェックエラー: {str(e)}")
            return False
    
    def _get_field_value_from_data(self, field_type: str, form_data: Dict[str, str]) -> str:
        """
        フィールドタイプに基づいてform_dataから適切な値を取得
        Combined/separate name fields の変換も処理
        """
        # Direct match
        value = form_data.get(field_type, "")
        if value:
            return value
        
        # Handle combined name fields
        if field_type == "full_name":
            last_name = form_data.get("last_name", "")
            first_name = form_data.get("first_name", "")
            if last_name or first_name:
                return f"{last_name} {first_name}".strip()
        
        # Handle separate name fields from combined
        if field_type == "last_name":
            full_name = form_data.get("full_name", "")
            if full_name:
                parts = full_name.split()
                if parts:
                    return parts[0]
        
        if field_type == "first_name":
            full_name = form_data.get("full_name", "")
            if full_name:
                parts = full_name.split()
                if len(parts) > 1:
                    return " ".join(parts[1:])
        
        # Handle combined kana fields
        if field_type == "full_name_kana":
            last_kana = form_data.get("last_name_kana", "")
            first_kana = form_data.get("first_name_kana", "")
            if last_kana or first_kana:
                return f"{last_kana} {first_kana}".strip()
        
        # Handle separate kana fields from combined
        if field_type == "last_name_kana":
            full_kana = form_data.get("full_name_kana", "")
            if full_kana:
                parts = full_kana.split()
                if parts:
                    return parts[0]
        
        if field_type == "first_name_kana":
            full_kana = form_data.get("full_name_kana", "")
            if full_kana:
                parts = full_kana.split()
                if len(parts) > 1:
                    return " ".join(parts[1:])
        
        # Fallback aliases
        aliases = {
            "company_name": ["company", "organization", "会社名"],
            "email": ["mail", "e-mail", "メール", "メールアドレス"],
            "phone": ["tel", "telephone", "電話", "電話番号"],
            "address": ["住所", "所在地"],
            "postal_code": ["zip", "郵便番号", "〒"],
            "prefecture": ["都道府県", "県"],
            "city": ["市区町村", "市"],
            "url": ["website", "ホームページ", "URL"],
            "subject": ["件名", "タイトル"],
            "message": ["content", "body", "本文", "内容", "お問い合わせ内容"],
            "department": ["部署", "所属"],
        }
        
        if field_type in aliases:
            for alias in aliases[field_type]:
                if alias in form_data and form_data[alias]:
                    return form_data[alias]
        
        return ""
    
    def find_inquiry_page(self, start_url: str, direct_mode: bool = False) -> Tuple[bool, str, str]:
        """
        開始URLからお問い合わせ/連絡先ページを検索 - BALANCED VERSION
        
        バランス方式（速度 + 精度）:
        1. 直接URLパターンをFIRSTに試行（config.CONTACT_URL_PATTERNSから）
        2. ホームページ上のリンクを検索（フォールバック）
        3. 見つからなければスキップ
        
        各ページで完全なフォーム検出ヒューリスティックを使用
        
        戻り値: (成功, お問い合わせURL, 理由)
        """
        from urllib.parse import urlparse, urljoin
        
        logger.info(f"[FIND_INQUIRY] 検索開始: {start_url}")
        
        # Direct mode: treat URL as inquiry page directly
        if direct_mode:
            logger.info(f"[FIND_INQUIRY] ダイレクトモード - URLを直接お問い合わせページとして扱います")
            if self.controller.navigate(start_url):
                return True, start_url, "ダイレクトモード"
            else:
                return False, "", config.REASON_INQUIRY_NOT_FOUND
        
        # Check for skip request
        if self._is_skip_requested():
            logger.info(f"[FIND_INQUIRY] スキップ要求を検出")
            return False, "", getattr(config, 'REASON_SKIPPED_BY_USER', config.REASON_INQUIRY_NOT_FOUND)
        
        # Get site root for direct URL attempts
        try:
            parsed = urlparse(start_url)
            site_root = f"{parsed.scheme}://{parsed.netloc}"
        except Exception:
            site_root = start_url
        
        # === STEP 1: Try direct URL patterns FIRST ===
        # Use patterns from config, limited by MAX_DIRECT_INQUIRY_URL_ATTEMPTS
        logger.info(f"[FIND_INQUIRY] Step1: 直接URLパターンを試行中...")
        
        max_direct = getattr(config, 'MAX_DIRECT_INQUIRY_URL_ATTEMPTS', 8)
        direct_patterns = config.CONTACT_URL_PATTERNS[:max_direct]
        
        for pattern in direct_patterns:
            # Check for skip request
            if self._is_skip_requested():
                logger.info(f"[FIND_INQUIRY] スキップ要求を検出")
                return False, "", getattr(config, 'REASON_SKIPPED_BY_USER', config.REASON_INQUIRY_NOT_FOUND)

            candidate_url = urljoin(site_root, pattern)
            logger.info(f"[FIND_INQUIRY] 直接URL試行: {candidate_url}")
            
            if self.controller.navigate(candidate_url):
                cand_current = self.controller.get_current_url()
                
                # Check if page exists (not 404/error)
                if cand_current and not self._is_error_page(cand_current):
                    # Google Form is special - always accept
                    if self._is_google_form(cand_current):
                        logger.info(f"[FIND_INQUIRY] Googleフォームを発見: {cand_current}")
                        return True, cand_current, f"Googleフォーム"
                    
                    # FAST CHECK FIRST (JavaScript - no slow element iteration)
                    # 1) Quick JS check - is there any form on the page?
                    has_form = False
                    try:
                        has_form = self._quick_form_check()
                    except Exception:
                        pass
                    
                    if has_form:
                        # 2) FULL heuristic check - only if quick check passed
                        try:
                            form_elements = self.get_form_fields()
                            if form_elements and len(form_elements) > 0:
                                if self._has_contact_form_fields(form_elements):
                                    logger.info(f"[FIND_INQUIRY] 直接URLから発見（フォーム検出）: {cand_current}")
                                    return True, cand_current, f"直接URL: {pattern}"
                        except Exception as e:
                            logger.debug(f"[FIND_INQUIRY] フォーム検出エラー: {e}")
                        
                        # Quick check passed but full heuristic didn't - accept anyway
                        logger.info(f"[FIND_INQUIRY] 直接URLから発見（簡易チェック）: {cand_current}")
                        return True, cand_current, f"直接URL: {pattern}"
                    
                    logger.debug(f"[FIND_INQUIRY] {cand_current} にフォームが見つかりません")
        
        # === STEP 2: Navigate to start URL and check it ===
        logger.info(f"[FIND_INQUIRY] Step2: 開始URLをチェック中...")
        
        if self._is_skip_requested():
            logger.info(f"[FIND_INQUIRY] スキップ要求を検出")
            return False, "", getattr(config, 'REASON_SKIPPED_BY_USER', config.REASON_INQUIRY_NOT_FOUND)
        
        if not self.controller.navigate(start_url):
            logger.error(f"[FIND_INQUIRY] 開始URLへの移動に失敗")
            return False, "", config.REASON_INQUIRY_NOT_FOUND
        
        current_url = self.controller.get_current_url()
        
        # Google Form is special - always accept
        if self._is_google_form(current_url):
            logger.info(f"[FIND_INQUIRY] Googleフォームを検出！")
            return True, current_url, "Googleフォーム"
        
        # FAST CHECK FIRST for start page
        has_form = False
        try:
            has_form = self._quick_form_check()
        except Exception:
            pass
        
        if has_form:
            # Full heuristic check only if quick check passed
            try:
                form_elements = self.get_form_fields()
                if form_elements and len(form_elements) > 0:
                    if self._has_contact_form_fields(form_elements):
                        logger.info(f"[FIND_INQUIRY] 開始ページでフォームを検出！")
                        return True, current_url, "開始ページにフォーム検出"
            except Exception as e:
                logger.debug(f"[FIND_INQUIRY] 開始ページフォーム検出エラー: {e}")
            
            # Quick check passed - accept anyway
            logger.info(f"[FIND_INQUIRY] 開始ページでフォームを検出（簡易）！")
            return True, current_url, "開始ページにフォーム検出"
        
        # Check for skip request
        if self._is_skip_requested():
            logger.info(f"[FIND_INQUIRY] スキップ要求を検出")
            return False, "", getattr(config, 'REASON_SKIPPED_BY_USER', config.REASON_INQUIRY_NOT_FOUND)
        
        # === STEP 3: Search for contact links ===
        logger.info(f"[FIND_INQUIRY] Step3: お問い合わせリンクを検索中...")
        
        contact_links = self._fast_find_contact_links()
        
        if contact_links:
            logger.info(f"[FIND_INQUIRY] {len(contact_links)}件のリンクを発見、試行中...")
            max_link_attempts = getattr(config, 'MAX_INQUIRY_LINK_ATTEMPTS', 5)
            
            for href in contact_links[:max_link_attempts]:
                # Check for skip request
                if self._is_skip_requested():
                    logger.info(f"[FIND_INQUIRY] スキップ要求を検出")
                    return False, "", getattr(config, 'REASON_SKIPPED_BY_USER', config.REASON_INQUIRY_NOT_FOUND)
                
                logger.info(f"[FIND_INQUIRY] リンクを試行: {href}")
                if self.controller.navigate(href):
                    nav_url = self.controller.get_current_url()
                    
                    # Google Form is special - always accept
                    if self._is_google_form(nav_url):
                        logger.info(f"[FIND_INQUIRY] Googleフォームを発見: {nav_url}")
                        return True, nav_url, f"Googleフォーム"
                    
                    # FAST CHECK FIRST for links
                    has_form = False
                    try:
                        has_form = self._quick_form_check()
                    except Exception:
                        pass
                    
                    if has_form:
                        # Full heuristic check only if quick check passed
                        try:
                            form_elements = self.get_form_fields()
                            if form_elements and len(form_elements) > 0:
                                if self._has_contact_form_fields(form_elements):
                                    logger.info(f"[FIND_INQUIRY] リンクからフォームを発見: {nav_url}")
                                    return True, nav_url, f"リンクで発見"
                        except Exception as e:
                            logger.debug(f"[FIND_INQUIRY] リンクフォーム検出エラー: {e}")
                        
                        # Quick check passed - accept anyway
                        logger.info(f"[FIND_INQUIRY] リンクからフォーム発見（簡易）: {nav_url}")
                        return True, nav_url, f"リンクで発見"
                    
                    logger.debug(f"[FIND_INQUIRY] {nav_url} にフォームが見つかりません")
        
        # === NOT FOUND ===
        logger.warning(f"[FIND_INQUIRY] お問い合わせページが見つかりませんでした")
        return False, "", config.REASON_INQUIRY_NOT_FOUND
    
    def _is_error_page(self, url: str) -> bool:
        """Check if URL looks like an error page"""
        error_patterns = ["404", "not-found", "error", "notfound"]
        url_lower = url.lower()
        return any(p in url_lower for p in error_patterns)
    
    def _quick_form_check(self) -> bool:
        """Ultra-fast form element check using JavaScript"""
        try:
            # Use JavaScript for speed - check for common form indicators
            script = """
            var forms = document.querySelectorAll('form');
            if (forms.length > 0) return true;
            var inputs = document.querySelectorAll('input[type="text"], input[type="email"], textarea');
            return inputs.length >= 2;
            """
            return self.controller.driver.execute_script(script)
        except Exception:
            return False
    
    def _fast_find_contact_links(self) -> List[str]:
        """Ultra-fast contact link search using JavaScript"""
        try:
            script = """
            var links = document.querySelectorAll('a[href]');
            var contactLinks = [];
            var patterns = ['contact', 'inquiry', 'toiawase', 'otoiawase', '問い合わせ', '問合せ'];
            
            for (var i = 0; i < links.length && contactLinks.length < 10; i++) {
                var href = links[i].href || '';
                var text = links[i].textContent || '';
                var lowerHref = href.toLowerCase();
                var lowerText = text.toLowerCase();
                
                for (var j = 0; j < patterns.length; j++) {
                    if (lowerHref.indexOf(patterns[j]) !== -1 || lowerText.indexOf(patterns[j]) !== -1) {
                        if (href.indexOf('mailto:') === -1 && href.indexOf('tel:') === -1 && href.indexOf('#') !== 0) {
                            contactLinks.push(href);
                            break;
                        }
                    }
                }
            }
            return contactLinks;
            """
            result = self.controller.driver.execute_script(script)
            return result if result else []
        except Exception as e:
            logger.debug(f"[FIND_INQUIRY] 高速リンク検索エラー: {e}")
            return []
    
    def _score_contact_links(self, links: List[Tuple[str, str]]) -> List[Tuple[str, str]]:
        """
        リンクをスコアリングして並べ替え
        戻り値: (テキスト, href)のリスト（スコア順）
        """
        scored = []
        seen_hrefs = set()
        
        for text, href in links:
            if href in seen_hrefs:
                continue
            seen_hrefs.add(href)
            
            score = 0
            text_lower = text.lower()
            href_lower = href.lower()
            
            # High score for URL patterns
            high_priority_patterns = ["/contact", "/inquiry", "/toiawase", "/otoiawase"]
            for pattern in high_priority_patterns:
                if pattern in href_lower:
                    score += 20
                    break
            
            # Medium score for other contact patterns
            for pattern in config.CONTACT_URL_PATTERNS:
                if pattern in href_lower:
                    score += 10
                    break
            
            # Score for text keywords
            strong_keywords = ["お問い合わせ", "問い合わせ", "contact", "inquiry", "お問合せ"]
            for kw in strong_keywords:
                if kw in text_lower:
                    score += 15
                    break
            
            # Penalize false positives
            false_positive_patterns = ["blog", "news", "article", "product", "shop", "cart"]
            inquiry_patterns = ["contact", "inquiry", "toiawase", "form", "問い合わせ"]
            has_inquiry = any(ip in href_lower for ip in inquiry_patterns)
            
            if not has_inquiry:
                for fp in false_positive_patterns:
                    if fp in href_lower:
                        score -= 20
                        break
            
            if score >= 0:
                scored.append((score, text, href))
        
        # Sort by score (highest first)
        scored.sort(key=lambda x: x[0], reverse=True)
        return [(text, href) for score, text, href in scored]
    
    def _is_inquiry_page(self, url: str) -> bool:
        """URLがお問い合わせページのように見えるかチェック"""
        url_lower = url.lower()
        return any(pattern in url_lower for pattern in config.CONTACT_URL_PATTERNS)
    
    def _find_nav_menu_links(self) -> List[Tuple[str, str]]:
        """
        ナビゲーションメニュー（ヘッダー/フッター）内のお問い合わせリンクを検索
        戻り値: (テキスト, href)タプルのリスト
        """
        links = []
        try:
            # Common navigation selectors
            nav_selectors = [
                "header a", "footer a", "nav a",
                "[class*='nav'] a", "[class*='menu'] a",
                "[class*='header'] a", "[class*='footer'] a",
                "[id*='nav'] a", "[id*='menu'] a",
                "[role='navigation'] a",
                ".global-nav a", ".main-nav a", ".site-nav a",
                ".gnav a", ".g-nav a", ".gNav a",
            ]
            
            for selector in nav_selectors:
                try:
                    elements = self.controller.driver.find_elements(By.CSS_SELECTOR, selector)
                    for elem in elements:
                        try:
                            text = elem.text.strip()
                            href = elem.get_attribute("href")
                            
                            if not href or not text:
                                continue
                            
                            # Skip non-http links
                            if href.startswith(("mailto:", "tel:", "javascript:", "#")):
                                continue
                            
                            text_lower = text.lower()
                            href_lower = href.lower()
                            
                            # Check if it matches contact keywords
                            contact_keywords = ["お問い合わせ", "問い合わせ", "contact", "inquiry", "お問合せ", "問合せ"]
                            if any(kw in text_lower or kw in href_lower for kw in contact_keywords):
                                links.append((text, href))
                                logger.debug(f"[FIND_NAV_LINKS] ナビゲーションリンクを発見: '{text}' -> {href}")
                        except Exception:
                            continue
                except Exception:
                    continue
            
            # Remove duplicates
            seen = set()
            unique_links = []
            for text, href in links:
                if href not in seen:
                    seen.add(href)
                    unique_links.append((text, href))
            
            return unique_links
            
        except Exception as e:
            logger.debug(f"[FIND_NAV_LINKS] ナビゲーションリンク検索エラー: {str(e)}")
            return []
    
    def _is_google_form(self, url: str = None) -> bool:
        """Googleフォームかどうかを判定"""
        try:
            if url:
                url_lower = url.lower()
                if "docs.google.com/forms" in url_lower:
                    logger.info("[IS_GOOGLE_FORM] Googleフォームを検出しました（URLパターン）")
                    return True
            
            # Also check current page
            current_url = self.controller.get_current_url()
            if "docs.google.com/forms" in current_url.lower():
                logger.info("[IS_GOOGLE_FORM] Googleフォームを検出しました（現在のページ）")
                return True
            
            # Check for Google Forms specific DOM elements
            try:
                # Google Forms often have specific class names or IDs
                google_form_indicators = [
                    "freebirdFormviewerViewFormContentWrapper",
                    "freebirdFormviewerViewFormCard",
                    "freebirdFormviewerViewItemsItemItem",
                ]
                page_source = self.controller.driver.page_source
                for indicator in google_form_indicators:
                    if indicator in page_source:
                        logger.info(f"[IS_GOOGLE_FORM] Googleフォームを検出しました（DOM要素: {indicator}）")
                        return True
            except Exception:
                pass
            
            return False
        except Exception as e:
            logger.debug(f"[IS_GOOGLE_FORM] チェックエラー: {str(e)}")
            return False
    
    def _has_contact_form_fields(self, elements: List) -> bool:
        """
        フォーム要素がお問い合わせフォームの特徴を持っているかチェック
        会社名フィールドの存在と name/email/phone/message の典型的な順序を検証
        戻り値: True if it looks like a contact form
        """
        try:
            # Count typical contact form fields
            contact_field_indicators = 0
            found_fields = {
                'company_name': False,
                'name': False,
                'email': False,
                'phone': False,
                'message': False
            }
            
            # Track field positions for order validation
            field_positions = []
            
            for idx, element in enumerate(elements):
                try:
                    tag_name = element.tag_name.lower()
                    input_type = (element.get_attribute("type") or "text").lower()
                    name_attr = (element.get_attribute("name") or "").lower()
                    id_attr = (element.get_attribute("id") or "").lower()
                    placeholder = (element.get_attribute("placeholder") or "").lower()
                    
                    # Try to get label text
                    label_text = ""
                    try:
                        element_id = element.get_attribute("id")
                        if element_id:
                            label = self.controller.driver.find_element(
                                By.CSS_SELECTOR, f"label[for='{element_id}']"
                            )
                            label_text = label.text.lower()
                    except Exception:
                        pass
                    
                    # Combine all text for matching
                    all_text = f"{name_attr} {id_attr} {placeholder} {label_text}".lower()
                    
                    # Check for company name field (important indicator - often appears first)
                    company_keywords = ["company", "会社", "企業", "社名", "法人名", "organization", "会社名"]
                    if any(kw in all_text for kw in company_keywords):
                        found_fields['company_name'] = True
                        contact_field_indicators += 2  # Company name is a strong indicator
                        field_positions.append(('company', idx))
                        logger.debug(f"[HAS_CONTACT_FIELDS] 会社名フィールドを検出 (位置: {idx}): {all_text[:50]}")
                    
                    # Check for name field
                    name_keywords = ["name", "名前", "氏名", "fullname", "full_name", "姓名", "担当者"]
                    if any(kw in all_text for kw in name_keywords):
                        found_fields['name'] = True
                        contact_field_indicators += 1
                        field_positions.append(('name', idx))
                    
                    # Check for email field
                    email_keywords = ["email", "mail", "メール", "mailaddress", "e-mail"]
                    if any(kw in all_text for kw in email_keywords) or input_type == "email":
                        found_fields['email'] = True
                        contact_field_indicators += 2  # Email is a strong indicator
                        field_positions.append(('email', idx))
                    
                    # Check for phone field
                    phone_keywords = ["phone", "tel", "電話", "telephone", "電話番号"]
                    if any(kw in all_text for kw in phone_keywords) or input_type == "tel":
                        found_fields['phone'] = True
                        contact_field_indicators += 1
                        field_positions.append(('phone', idx))
                    
                    # Check for message field (textarea is often used)
                    message_keywords = ["message", "本文", "内容", "inquiry", "問い合わせ", "お問い合わせ内容", "メッセージ"]
                    if tag_name == "textarea" or any(kw in all_text for kw in message_keywords):
                        found_fields['message'] = True
                        contact_field_indicators += 2  # Message field is a strong indicator
                        field_positions.append(('message', idx))
                    
                    # Other contact form fields (subject, address, etc.)
                    other_keywords = ["subject", "件名", "address", "住所", "postal", "郵便", "prefecture", "都道府県"]
                    if any(keyword in all_text for keyword in other_keywords):
                        contact_field_indicators += 1
                    
                except Exception:
                    continue
            
            # Enhanced validation: Check for typical contact form structure
            # Pattern 1: Company name appears early (often first or second field)
            company_early = False
            if found_fields['company_name']:
                company_positions = [pos for field_type, pos in field_positions if field_type == 'company']
                if company_positions:
                    earliest_company = min(company_positions)
                    # Company name should be in the first 3 fields (index 0, 1, or 2)
                    if earliest_company <= 2:
                        company_early = True
                        contact_field_indicators += 1
                        logger.debug(f"[HAS_CONTACT_FIELDS] 会社名が早期に検出されました (位置: {earliest_company})")
            
            # Pattern 2: Check for typical order: company -> name -> email -> phone -> message
            # This is a common pattern in Japanese contact forms
            has_typical_order = False
            if found_fields['company_name'] and found_fields['name'] and found_fields['email']:
                # Check if fields appear in a reasonable order
                company_pos = [pos for field_type, pos in field_positions if field_type == 'company']
                name_pos = [pos for field_type, pos in field_positions if field_type == 'name']
                email_pos = [pos for field_type, pos in field_positions if field_type == 'email']
                
                if company_pos and name_pos and email_pos:
                    # Company should come before name, name before email (with some flexibility)
                    if (min(company_pos) < max(name_pos) + 2 and 
                        min(name_pos) < max(email_pos) + 2):
                        has_typical_order = True
                        contact_field_indicators += 2
                        logger.debug(f"[HAS_CONTACT_FIELDS] 典型的な順序を検出: 会社名({min(company_pos)}) -> 名前({min(name_pos)}) -> メール({min(email_pos)})")
            
            # Pattern 3: At least 3 of the core fields (company, name, email, phone, message)
            core_fields_count = sum([
                found_fields['company_name'],
                found_fields['name'],
                found_fields['email'],
                found_fields['phone'],
                found_fields['message']
            ])
            
            if core_fields_count >= 3:
                contact_field_indicators += 2
                logger.debug(f"[HAS_CONTACT_FIELDS] コアフィールドを{core_fields_count}個検出")
            
            # Final decision: Multiple criteria (STRICTER to avoid false positives)
            # 1. Strong indicators: company_name + email + message
            strong_match = (found_fields['company_name'] and 
                          found_fields['email'] and 
                          (found_fields['message'] or found_fields['name']))
            
            # 2. Good indicators: email + message + (name or phone)
            good_match = (found_fields['email'] and 
                         found_fields['message'] and 
                         (found_fields['name'] or found_fields['phone']))
            
            # 3. Minimum threshold: require at least one key contact field (email/message/company) 
            #    AND a minimum indicator score. Don't accept just based on element count.
            has_key_field = found_fields['email'] or found_fields['message'] or found_fields['company_name']
            minimum_match = has_key_field and contact_field_indicators >= 3
            
            result = strong_match or good_match or minimum_match
            
            if result:
                logger.debug(f"[HAS_CONTACT_FIELDS] お問い合わせフォームの特徴を検出:")
                logger.debug(f"  指標スコア: {contact_field_indicators}")
                logger.debug(f"  検出フィールド: {[k for k, v in found_fields.items() if v]}")
                logger.debug(f"  要素数: {len(elements)}")
                logger.debug(f"  強一致: {strong_match}, 良好一致: {good_match}, 最小一致: {minimum_match}")
            else:
                logger.debug(f"[HAS_CONTACT_FIELDS] お問い合わせフォームの特徴が不十分:")
                logger.debug(f"  指標スコア: {contact_field_indicators}, キーフィールド: {has_key_field}")
                logger.debug(f"  検出フィールド: {[k for k, v in found_fields.items() if v]}")
            
            return result
            
        except Exception as e:
            logger.debug(f"[HAS_CONTACT_FIELDS] チェック中にエラー: {str(e)}")
            # If we can't check, return False to be safe (don't assume it's a contact form)
            return False
    
    def detect_ng_phrases(self) -> Tuple[bool, str]:
        """
        ページにNG（送信禁止）フレーズが含まれているかチェック
        戻り値: (NGフレーズがあるか, 一致したフレーズ)
        """
        page_text = self.controller.get_page_text()
        
        for phrase in config.NG_PHRASES:
            if phrase in page_text:
                logger.warning(f"NGフレーズを検出しました: {phrase}")
                return True, phrase
        
        return False, ""
    
    def get_form_fields(self) -> List:
        """すべてのフォーム入力要素を取得"""
        return self.controller.find_form_elements()
    
    def identify_field_type(self, element) -> str:
        """
        属性に基づいてフィールドのタイプを識別 - ENHANCED VERSION
        Multiple detection methods for higher accuracy
        config.FIELD_PATTERNSからフィールドタイプキーを返す
        """
        try:
            # Get element attributes
            tag_name = element.tag_name.lower()
            input_type = (element.get_attribute("type") or "text").lower()
            name_attr = (element.get_attribute("name") or "").lower()
            id_attr = (element.get_attribute("id") or "").lower()
            placeholder = (element.get_attribute("placeholder") or "").lower()
            class_attr = (element.get_attribute("class") or "").lower()
            aria_label = (element.get_attribute("aria-label") or "").lower()
            autocomplete = (element.get_attribute("autocomplete") or "").lower()
            
            # Get label text using enhanced method
            label_text = self._get_element_label(element).lower()
            
            # Combine all text to search - ENHANCED with more attributes
            search_text = f"{name_attr} {id_attr} {placeholder} {label_text} {class_attr} {aria_label} {autocomplete}"
            
            # SPECIAL CASE: Check input type for automatic detection
            if input_type == "email":
                logger.debug(f"フィールドを 'email' として識別 (input type=email)")
                return "email"
            elif input_type == "tel":
                logger.debug(f"フィールドを 'phone' として識別 (input type=tel)")
                return "phone"
            elif input_type == "url":
                logger.debug(f"フィールドを 'url' として識別 (input type=url)")
                return "url"
            
            # SPECIAL CASE: Check autocomplete attribute for automatic detection
            autocomplete_mapping = {
                "email": "email",
                "tel": "phone",
                "organization": "company_name",
                "name": "full_name",
                "given-name": "first_name",
                "family-name": "last_name",
                "postal-code": "postal_code",
                "address-level1": "prefecture",
                "address-level2": "city",
                "street-address": "address",
            }
            if autocomplete in autocomplete_mapping:
                field_type = autocomplete_mapping[autocomplete]
                logger.debug(f"フィールドを '{field_type}' として識別 (autocomplete='{autocomplete}')")
                return field_type
            
            # Priority order: Check combined fields first, then separate fields
            priority_fields = ["full_name", "full_name_kana", "last_name", "first_name", 
                             "last_name_kana", "first_name_kana"]
            
            # First check priority fields (combined names first)
            for field_type in priority_fields:
                if field_type in config.FIELD_PATTERNS:
                    patterns = config.FIELD_PATTERNS[field_type]
                    for pattern in patterns:
                        if pattern.lower() in search_text:
                            logger.debug(f"フィールドを '{field_type}' として識別 (優先一致: '{pattern}')")
                            return field_type
            
            # Then check all other fields
            for field_type, patterns in config.FIELD_PATTERNS.items():
                if field_type not in priority_fields:  # Skip already checked
                    for pattern in patterns:
                        if pattern.lower() in search_text:
                            logger.debug(f"フィールドを '{field_type}' として識別 (一致: '{pattern}')")
                            return field_type
            
            # FALLBACK: Check for textarea - likely message field
            if tag_name == "textarea":
                logger.debug(f"フィールドを 'message' として識別 (textarea要素)")
                return "message"
            
            return "unknown"
            
        except Exception as e:
            logger.error(f"フィールド識別エラー: {str(e)}")
            return "unknown"
    
    def fill_form(self, form_data: Dict[str, str]) -> Tuple[bool, str]:
        """
        提供されたデータでフォームを入力（必須フィールドを確認）
        フォームの最後にあるテキストエリアをメッセージフィールドとして優先的に処理
        戻り値: (成功, 理由)
        """
        try:
            # Check if this is a Google Form
            is_google_form = self._is_google_form()
            if is_google_form:
                logger.info("[FILL_FORM] Googleフォームとして処理します")
                return self._fill_google_form(form_data)
            
            # Wait a moment for dynamic content to load
            import time
            time.sleep(1)
            
            # Try multiple times to find form elements (some forms load dynamically)
            elements = []
            max_retries = 3
            for retry in range(max_retries):
                elements = self.get_form_fields()
                if elements:
                    break
                if retry < max_retries - 1:
                    logger.info(f"[FILL_FORM] フォーム要素が見つかりませんでした。{retry + 1}秒後に再試行します...")
                    time.sleep(1)
            
            if not elements:
                # Last attempt: try to scroll and wait for lazy-loaded content
                try:
                    self.controller.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(1)
                    elements = self.get_form_fields()
                except Exception:
                    pass
            
            if not elements:
                return False, "フォーム要素が見つかりませんでした"
            
            # Find the last textarea / rich text editor element (message field at the end of the form)
            last_textarea = None
            textareas = [elem for elem in elements if elem.tag_name.lower() == "textarea"]
            # Some sites use contenteditable要素 instead of <textarea> for the message editor
            content_editors = []
            for elem in elements:
                try:
                    if (elem.tag_name.lower() in ["div", "section", "article"]
                        and (elem.get_attribute("contenteditable") or "").lower() == "true"):
                        content_editors.append(elem)
                except Exception:
                    continue
            
            if textareas:
                last_textarea = textareas[-1]  # Get the last textarea
                logger.info(f"[FILL_FORM] フォームの最後のテキストエリアを発見（メッセージフィールドとして優先処理）")
            elif content_editors:
                # When there is no <textarea>, treat the last contenteditable editor as message field
                last_textarea = content_editors[-1]
                logger.info(f"[FILL_FORM] contenteditableのリッチテキストエディタを発見（メッセージフィールドとして優先処理）")
            
            filled_count = 0
            required_field_types = ["company_name", "email", "message"]
            filled_required = set()
            filled_details = []  # Track what was filled
            message_filled = False  # Track if message field has been filled
            required_fields_found = []  # Track all required fields found in the form
            
            logger.info(f"[FILL_FORM] {len(elements)}個の要素を処理中...")
            logger.info(f"[FILL_FORM] 利用可能なデータ: {', '.join([k for k, v in form_data.items() if v])}")
            
            # First, try to handle split fields (phone with 3 inputs, postal code with 2 inputs)
            logger.info(f"[FILL_FORM] 分割フィールド（電話番号・郵便番号）を処理中...")
            split_filled = self._fill_split_fields(elements, form_data)
            if split_filled > 0:
                filled_count += split_filled
                logger.info(f"[FILL_FORM] 分割フィールドを{split_filled}個入力しました")
            
            # Then, fill the last textarea with message if it exists
            if last_textarea and not message_filled:
                message_value = form_data.get("message", "")
                if message_value:
                    try:
                        logger.info(f"[FILL_FORM] 最後のテキストエリアにメッセージを入力中...")
                        self.controller.fill_input(last_textarea, message_value)
                        filled_count += 1
                        message_filled = True
                        filled_required.add("message")
                        
                        display_value = message_value if len(str(message_value)) <= 30 else str(message_value)[:27] + "..."
                        filled_details.append({
                            'field_type': 'message',
                            'value': display_value,
                            'required': True
                        })
                        logger.info(f"[FILL_FORM] ✓ 最後のテキストエリアにメッセージを入力しました（長さ: {len(message_value)} 文字）")
                    except Exception as e:
                        logger.warning(f"[FILL_FORM] 最後のテキストエリアへの入力に失敗: {str(e)}")
            
            # Then process all other elements
            for idx, element in enumerate(elements, 1):
                try:
                    logger.debug(f"[FILL_FORM] 要素 {idx}/{len(elements)} を処理中")
                    
                    # Check if element is still valid (not stale)
                    try:
                        # Try to access element to check if it's still valid
                        _ = element.tag_name
                    except Exception as stale_error:
                        logger.warning(f"[FILL_FORM] 要素 {idx} が無効になりました（stale element）、スキップします: {str(stale_error)}")
                        continue
                    
                    # Check if field is required (multiple methods)
                    is_required = False
                    try:
                        tag_name = element.tag_name.lower()
                        input_type = (element.get_attribute("type") or "text").lower()
                    except Exception as e:
                        logger.warning(f"[FILL_FORM] 要素 {idx} の属性取得に失敗、スキップします: {str(e)}")
                        continue
                    
                    # Method 1: Check required attribute
                    if element.get_attribute("required") is not None:
                        is_required = True
                    
                    # Method 2: Check aria-required attribute
                    if not is_required and element.get_attribute("aria-required") == "true":
                        is_required = True
                    
                    # Method 3: Check label text for required indicators (*, 必須, required, etc.)
                    if not is_required:
                        try:
                            label_text = self._get_element_label(element)
                            if label_text:
                                label_lower = label_text.lower()
                                required_indicators = ["*", "必須", "required", "必", "※", "（必須）", "(必須)", "【必須】"]
                                if any(indicator in label_text or indicator in label_lower for indicator in required_indicators):
                                    is_required = True
                                    logger.debug(f"[FILL_FORM] 要素 {idx}: ラベルテキストから必須フィールドを検出: '{label_text}'")
                        except Exception:
                            pass
                    
                    # Method 4: Check CSS class names for required indicators
                    if not is_required:
                        try:
                            class_attr = (element.get_attribute("class") or "").lower()
                            required_class_keywords = ["required", "必須", "mandatory", "req"]
                            if any(keyword in class_attr for keyword in required_class_keywords):
                                is_required = True
                                logger.debug(f"[FILL_FORM] 要素 {idx}: CSSクラス名から必須フィールドを検出: '{class_attr}'")
                        except Exception:
                            pass
                    
                    # Method 5: Check parent element for required indicators
                    if not is_required:
                        try:
                            parent = element.find_element(By.XPATH, "..")
                            parent_text = parent.text
                            if parent_text:
                                parent_lower = parent_text.lower()
                                required_indicators = ["*", "必須", "required", "必", "※"]
                                if any(indicator in parent_text or indicator in parent_lower for indicator in required_indicators):
                                    # Check if the indicator is near this field (within 50 chars)
                                    element_name = element.get_attribute("name") or element.get_attribute("id") or ""
                                    if element_name and element_name in parent_text[:200]:
                                        is_required = True
                                        logger.debug(f"[FILL_FORM] 要素 {idx}: 親要素のテキストから必須フィールドを検出")
                        except Exception:
                            pass
                    
                    # Track required fields
                    if is_required:
                        required_fields_found.append({
                            'element': element,
                            'field_type': None,  # Will be set after identification
                            'index': idx
                        })
                    
                    field_type = self.identify_field_type(element)
                    
                    # If field type is unknown, try to infer from attributes and context
                    if field_type == "unknown":
                        # Try to infer field type from name/id/placeholder
                        name_attr = (element.get_attribute("name") or "").lower()
                        id_attr = (element.get_attribute("id") or "").lower()
                        placeholder = (element.get_attribute("placeholder") or "").lower()
                        
                        # Try to match with available data
                        inferred_type = None
                        if any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["company", "会社", "企業"]):
                            inferred_type = "company_name"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["email", "mail", "メール"]):
                            inferred_type = "email"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["tel", "phone", "電話"]):
                            inferred_type = "phone"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["address", "住所"]):
                            inferred_type = "address"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["postal", "zip", "郵便"]):
                            inferred_type = "postal_code"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["prefecture", "都道府県", "県"]):
                            inferred_type = "prefecture"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["city", "市", "区", "町", "村"]):
                            inferred_type = "city"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["url", "website", "ホームページ"]):
                            inferred_type = "url"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["subject", "件名", "タイトル"]):
                            inferred_type = "subject"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["message", "本文", "内容", "メッセージ"]):
                            inferred_type = "message"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["name", "名前", "氏名"]):
                            inferred_type = "full_name"
                        
                        if inferred_type:
                            field_type = inferred_type
                            logger.info(f"[FILL_FORM] 要素 {idx}: フィールドタイプを推測: '{field_type}' (元: unknown)")
                        elif is_required:
                            # For required fields with unknown type, try to infer more aggressively
                            # Check if it's a dropdown/select
                            if tag_name == "select":
                                # Try to identify as inquiry_type if it's a select
                                field_type = "inquiry_type"
                                logger.info(f"[FILL_FORM] 要素 {idx}: 必須selectフィールドをinquiry_typeとして処理します")
                            else:
                                # For other required unknown fields, try to fill with generic data
                                logger.warning(f"[FILL_FORM] 要素 {idx}: 必須フィールドですがタイプが不明です。可能なデータで入力を試行します")
                                # Try to use a default value based on field position or context
                                field_type = "unknown"  # Keep as unknown but will try to fill
                        else:
                            logger.debug(f"[FILL_FORM] 要素 {idx}: フィールドタイプが不明で必須でもないため、スキップします")
                            continue
                    
                    logger.info(f"[FILL_FORM] 要素 {idx}: '{field_type}' として識別されました (必須: {is_required})")
                    
                    # Get value for this field type
                    value = form_data.get(field_type, "")
                    
                    # Handle combined name fields - if full_name field is found but empty, try combining separate fields
                    if field_type == "full_name" and not value:
                        last_name = form_data.get("last_name", "")
                        first_name = form_data.get("first_name", "")
                        if last_name or first_name:
                            value = f"{last_name} {first_name}".strip()
                            logger.info(f"[FILL_FORM] 要素 {idx}: 別々の名前フィールドを結合: '{value}'")
                    
                    # Handle combined kana fields - if full_name_kana field is found but empty, try combining separate kana fields
                    if field_type == "full_name_kana" and not value:
                        last_kana = form_data.get("last_name_kana", "")
                        first_kana = form_data.get("first_name_kana", "")
                        if last_kana or first_kana:
                            value = f"{last_kana} {first_kana}".strip()
                            logger.info(f"[FILL_FORM] 要素 {idx}: 別々のカナフィールドを結合: '{value}'")
                    
                    # Handle separate name fields - if full_name exists, use it for both last_name and first_name
                    if field_type == "last_name" and not value:
                        full_name = form_data.get("full_name", "")
                        if full_name:
                            # Try to split full_name (assuming space or no separator)
                            parts = full_name.split()
                            if len(parts) >= 2:
                                value = parts[0]  # First part as last name
                                logger.info(f"[FILL_FORM] 要素 {idx}: full_nameから姓を抽出: '{value}'")
                            elif len(parts) == 1:
                                value = full_name  # Use full name if can't split
                                logger.info(f"[FILL_FORM] 要素 {idx}: full_nameをlast_nameとして使用: '{value}'")
                    
                    if field_type == "first_name" and not value:
                        full_name = form_data.get("full_name", "")
                        if full_name:
                            parts = full_name.split()
                            if len(parts) >= 2:
                                value = " ".join(parts[1:])  # Rest as first name
                                logger.info(f"[FILL_FORM] 要素 {idx}: full_nameから名を抽出: '{value}'")
                    
                    # Handle separate kana fields - if full_name_kana exists, use it
                    if field_type == "last_name_kana" and not value:
                        full_kana = form_data.get("full_name_kana", "")
                        if full_kana:
                            parts = full_kana.split()
                            if len(parts) >= 2:
                                value = parts[0]  # First part as last kana
                                logger.info(f"[FILL_FORM] 要素 {idx}: full_name_kanaからセイを抽出: '{value}'")
                            elif len(parts) == 1:
                                value = full_kana
                                logger.info(f"[FILL_FORM] 要素 {idx}: full_name_kanaをlast_name_kanaとして使用: '{value}'")
                    
                    if field_type == "first_name_kana" and not value:
                        full_kana = form_data.get("full_name_kana", "")
                        if full_kana:
                            parts = full_kana.split()
                            if len(parts) >= 2:
                                value = " ".join(parts[1:])  # Rest as first kana
                                logger.info(f"[FILL_FORM] 要素 {idx}: full_name_kanaからメイを抽出: '{value}'")
                    
                    # If value is empty, try to use fallback data or default values
                    if not value:
                        # For required fields, try harder to find a value
                        if is_required:
                            # Try fallback values based on field type
                            if field_type == "company_name":
                                value = form_data.get("company_name", "") or form_data.get("company", "") or "株式会社"
                            elif field_type == "email":
                                value = form_data.get("email", "") or form_data.get("mail", "") or form_data.get("e-mail", "")
                            elif field_type == "phone":
                                value = form_data.get("phone", "") or form_data.get("tel", "") or form_data.get("telephone", "")
                            elif field_type == "full_name":
                                # Try to combine last_name and first_name
                                last_name = form_data.get("last_name", "")
                                first_name = form_data.get("first_name", "")
                                if last_name or first_name:
                                    value = f"{last_name} {first_name}".strip()
                                else:
                                    value = form_data.get("full_name", "") or form_data.get("name", "")
                            elif field_type == "last_name":
                                value = form_data.get("last_name", "") or form_data.get("full_name", "").split()[0] if form_data.get("full_name", "") else ""
                            elif field_type == "first_name":
                                full_name = form_data.get("full_name", "")
                                if full_name:
                                    parts = full_name.split()
                                    if len(parts) > 1:
                                        value = " ".join(parts[1:])
                                value = value or form_data.get("first_name", "")
                            elif field_type == "full_name_kana":
                                last_kana = form_data.get("last_name_kana", "")
                                first_kana = form_data.get("first_name_kana", "")
                                if last_kana or first_kana:
                                    value = f"{last_kana} {first_kana}".strip()
                                else:
                                    value = form_data.get("full_name_kana", "") or form_data.get("kana", "")
                            elif field_type == "message":
                                value = form_data.get("message", "") or form_data.get("content", "") or form_data.get("body", "")
                            elif field_type == "address":
                                value = form_data.get("address", "") or form_data.get("住所", "")
                            elif field_type == "postal_code":
                                value = form_data.get("postal_code", "") or form_data.get("zip", "") or form_data.get("郵便番号", "")
                            elif field_type == "prefecture":
                                value = form_data.get("prefecture", "") or form_data.get("都道府県", "")
                            elif field_type == "city":
                                value = form_data.get("city", "") or form_data.get("市区町村", "")
                            elif field_type == "url":
                                value = form_data.get("url", "") or form_data.get("website", "") or form_data.get("ホームページ", "")
                            elif field_type == "subject":
                                value = form_data.get("subject", "") or form_data.get("件名", "")
                            elif field_type == "department":
                                value = form_data.get("department", "") or form_data.get("部署", "")
                            elif field_type == "unknown" and is_required:
                                # For unknown required fields, try to use any available data
                                # Priority: email > full_name > company_name > message
                                value = (form_data.get("email", "") or 
                                        form_data.get("full_name", "") or 
                                        form_data.get("company_name", "") or 
                                        form_data.get("message", "") or 
                                        "入力済み")
                                logger.info(f"[FILL_FORM] 要素 {idx}: 必須unknownフィールドに汎用データを使用: '{value[:30]}...'")
                            
                            # If still no value, use appropriate default values for required fields
                            if not value:
                                if field_type in ["company_name", "会社名", "企業名"]:
                                    value = "株式会社"
                                elif field_type in ["email", "mail", "メール"]:
                                    value = form_data.get("email", "") or "contact@example.com"  # Use provided email or placeholder
                                elif field_type in ["full_name", "name", "氏名", "名前"]:
                                    value = form_data.get("full_name", "") or form_data.get("name", "") or "山田 太郎"
                                elif field_type in ["phone", "tel", "電話"]:
                                    value = form_data.get("phone", "") or form_data.get("tel", "") or "03-1234-5678"
                                elif field_type in ["message", "本文", "内容"]:
                                    value = form_data.get("message", "") or "お問い合わせ"
                                elif field_type in ["address", "住所"]:
                                    value = form_data.get("address", "") or "東京都千代田区"
                                elif field_type in ["postal_code", "郵便番号"]:
                                    value = form_data.get("postal_code", "") or "100-0001"
                                else:
                                    # Generic default for any other required field
                                    value = "入力済み"
                                
                                logger.warning(f"[FILL_FORM] 要素 {idx}: 必須フィールド '{field_type}' に値がなかったため、デフォルト値を使用: '{value}'")
                        else:
                            logger.debug(f"[FILL_FORM] 要素 {idx}: '{field_type}' の値が提供されていません、スキップします")
                            continue
                    
                    # Handle different element types
                    # (tag_name and input_type already defined above)
                    
                    # For unknown required fields, try to fill them
                    if field_type == "unknown" and is_required and value:
                        try:
                            logger.info(f"[FILL_FORM] 要素 {idx}: 必須unknownフィールドに入力を試行中...")
                            # Check if element is still valid
                            try:
                                _ = element.tag_name
                            except Exception as stale_err:
                                logger.warning(f"[FILL_FORM] 要素 {idx}: 要素が無効になりました（stale）、スキップします")
                                continue
                            
                            if tag_name == "select":
                                # Try to select first available option
                                try:
                                    from selenium.webdriver.support.ui import Select
                                    select = Select(element)
                                    if len(select.options) > 1:
                                        select.select_by_index(1)
                                        filled_count += 1
                                        filled_required.add("unknown")
                                        logger.info(f"[FILL_FORM] 要素 {idx}: 必須unknown selectに最初のオプションを選択しました")
                                except Exception as select_err:
                                    logger.warning(f"[FILL_FORM] 要素 {idx}: 必須unknown selectの選択に失敗: {str(select_err)}")
                            else:
                                # Try to fill with the value
                                try:
                                    if self.controller.fill_input(element, value):
                                        filled_count += 1
                                        filled_required.add("unknown")
                                        logger.info(f"[FILL_FORM] 要素 {idx}: 必須unknownフィールドに入力しました")
                                except Exception as fill_err:
                                    logger.warning(f"[FILL_FORM] 要素 {idx}: 必須unknownフィールドの入力に失敗: {str(fill_err)}")
                        except Exception as unknown_err:
                            logger.warning(f"[FILL_FORM] 要素 {idx}: 必須unknownフィールドの処理エラー: {str(unknown_err)}")
                        continue
                    
                    if tag_name == "select":
                        logger.info(f"[FILL_FORM] 要素 {idx}: '{field_type}' のドロップダウン（select）を処理中")
                        # Handle dropdown
                        if field_type == "inquiry_type":
                            # Special handling for inquiry type
                            logger.info(f"[FILL_FORM] 要素 {idx}: inquiry_typeドロップダウンの特別処理")
                            try:
                                success, selected = self.controller.select_dropdown_option(
                                    element, config.INQUIRY_TYPE_PREFERENCE
                                )
                                if not success:
                                    # If preferred options not found, try to select first non-empty option
                                    logger.warning(f"[FILL_FORM] 要素 {idx}: inquiry_typeで「その他」が見つかりません。最初の利用可能なオプションを選択します")
                                    try:
                                        from selenium.webdriver.support.ui import Select
                                        select = Select(element)
                                        # Skip first option if it's empty/placeholder
                                        options = select.options
                                        selected_option = None
                                        for opt in options[1:] if len(options) > 1 else options:
                                            opt_value = opt.get_attribute("value") or opt.text
                                            if opt_value and opt_value.strip():
                                                select.select_by_value(opt_value) if opt.get_attribute("value") else select.select_by_visible_text(opt.text)
                                                selected_option = opt.text
                                                break
                                        
                                        if selected_option:
                                            success = True
                                            selected = selected_option
                                            logger.info(f"[FILL_FORM] 要素 {idx}: inquiry_typeに '{selected}' を選択しました（フォールバック）")
                                        else:
                                            # Last resort: select first option
                                            if len(options) > 0:
                                                select.select_by_index(0)
                                                selected = options[0].text
                                                success = True
                                                logger.info(f"[FILL_FORM] 要素 {idx}: inquiry_typeに最初のオプション '{selected}' を選択しました（最終フォールバック）")
                                    except Exception as fallback_err:
                                        logger.error(f"[FILL_FORM] 要素 {idx}: inquiry_typeドロップダウンのフォールバック選択も失敗: {str(fallback_err)}")
                                        return False, config.REASON_NO_SONOTA
                                
                                if success:
                                    filled_count += 1
                                    filled_details.append({
                                        'field_type': field_type,
                                        'value': selected,
                                        'required': True
                                    })
                                    if field_type in required_field_types:
                                        filled_required.add(field_type)
                                    if is_required:
                                        filled_required.add(field_type)
                                    logger.info(f"[FILL_FORM] 要素 {idx}: フィールド '{field_type}' を入力しました (必須: {is_required}, 値: '{selected}')")
                            except Exception as e:
                                logger.error(f"[FILL_FORM] 要素 {idx}: inquiry_typeドロップダウン処理エラー: {str(e)}")
                                # Don't fail completely, continue with other fields
                                if is_required:
                                    logger.warning(f"[FILL_FORM] 要素 {idx}: 必須inquiry_typeフィールドの処理に失敗しましたが、続行します")
                                continue
                            
                        elif field_type == "contact_method":
                            logger.info(f"[FILL_FORM] 要素 {idx}: 連絡方法を選択中（メール優先）")
                            success, selected = self.controller.select_dropdown_option(
                                element, config.CONTACT_METHOD_PREFERENCE
                            )
                            if success:
                                filled_count += 1
                                filled_details.append({
                                    'field_type': field_type,
                                    'value': selected,
                                    'required': is_required
                                })
                            elif is_required:
                                # Required dropdown but selection failed - try to select first available option
                                logger.warning(f"[FILL_FORM] 要素 {idx}: 必須ドロップダウン '{field_type}' の選択に失敗、最初のオプションを試行中...")
                                try:
                                    from selenium.webdriver.support.ui import Select
                                    select = Select(element)
                                    if len(select.options) > 1:  # Skip empty first option
                                        select.select_by_index(1)
                                        selected_value = select.first_selected_option.text
                                        filled_count += 1
                                        filled_details.append({
                                            'field_type': field_type,
                                            'value': selected_value,
                                            'required': True
                                        })
                                        logger.info(f"[FILL_FORM] 要素 {idx}: 必須ドロップダウンに最初のオプションを選択しました: '{selected_value}'")
                                except Exception as select_err:
                                    logger.warning(f"[FILL_FORM] 要素 {idx}: 必須ドロップダウンの自動選択に失敗: {str(select_err)}")
                            
                        elif field_type == "source":
                            logger.info(f"[FILL_FORM] 要素 {idx}: 情報源を選択中（検索エンジン優先）")
                            success, selected = self.controller.select_dropdown_option(
                                element, config.SOURCE_PREFERENCE
                            )
                            if success:
                                filled_count += 1
                                filled_details.append({
                                    'field_type': field_type,
                                    'value': selected,
                                    'required': is_required
                                })
                            elif is_required:
                                # Required dropdown but selection failed - try to select first available option
                                logger.warning(f"[FILL_FORM] 要素 {idx}: 必須ドロップダウン '{field_type}' の選択に失敗、最初のオプションを試行中...")
                                try:
                                    from selenium.webdriver.support.ui import Select
                                    select = Select(element)
                                    if len(select.options) > 1:  # Skip empty first option
                                        select.select_by_index(1)
                                        selected_value = select.first_selected_option.text
                                        filled_count += 1
                                        filled_details.append({
                                            'field_type': field_type,
                                            'value': selected_value,
                                            'required': True
                                        })
                                        logger.info(f"[FILL_FORM] 要素 {idx}: 必須ドロップダウンに最初のオプションを選択しました: '{selected_value}'")
                                except Exception as select_err:
                                    logger.warning(f"[FILL_FORM] 要素 {idx}: 必須ドロップダウンの自動選択に失敗: {str(select_err)}")
                            
                        elif field_type == "prefecture":
                            logger.info(f"[FILL_FORM] 要素 {idx}: 都道府県を選択中: {value}")
                            success, selected = self.controller.select_dropdown_option(
                                element, [value]
                            )
                            if success:
                                filled_count += 1
                                filled_details.append({
                                    'field_type': field_type,
                                    'value': selected,
                                    'required': is_required
                                })
                            elif is_required:
                                # Required dropdown but selection failed - try to select first available option
                                logger.warning(f"[FILL_FORM] 要素 {idx}: 必須ドロップダウン '{field_type}' の選択に失敗、最初のオプションを試行中...")
                                try:
                                    from selenium.webdriver.support.ui import Select
                                    select = Select(element)
                                    if len(select.options) > 1:  # Skip empty first option
                                        select.select_by_index(1)
                                        selected_value = select.first_selected_option.text
                                        filled_count += 1
                                        filled_details.append({
                                            'field_type': field_type,
                                            'value': selected_value,
                                            'required': True
                                        })
                                        logger.info(f"[FILL_FORM] 要素 {idx}: 必須ドロップダウンに最初のオプションを選択しました: '{selected_value}'")
                                except Exception as select_err:
                                    logger.warning(f"[FILL_FORM] 要素 {idx}: 必須ドロップダウンの自動選択に失敗: {str(select_err)}")
                    
                    elif input_type == "checkbox":
                        logger.info(f"[FILL_FORM] 要素 {idx}: '{field_type}' のチェックボックスをチェック中")
                        # Check privacy/agreement checkboxes
                        label_text = self._get_element_label(element).lower()
                        if any(kw in label_text for kw in config.PRIVACY_KEYWORDS):
                            logger.info(f"[FILL_FORM] 要素 {idx}: プライバシーチェックボックスを検出、チェック中...")
                            self.controller.check_checkbox(element)
                            filled_count += 1
                            filled_details.append({
                                'field_type': 'privacy_checkbox',
                                'value': '✓ チェック済み',
                                'required': True
                            })
                        else:
                            logger.debug(f"[FILL_FORM] 要素 {idx}: プライバシーに関連しないチェックボックス、スキップします")
                    
                    elif input_type == "radio":
                        logger.info(f"[FILL_FORM] 要素 {idx}: '{field_type}' のラジオボタンを処理中")
                        # Handle radio buttons (e.g., contact method)
                        label_text = self._get_element_label(element).lower()
                        if field_type == "contact_method":
                            if any(kw in label_text for kw in config.CONTACT_METHOD_PREFERENCE):
                                logger.info(f"[FILL_FORM] 要素 {idx}: メール連絡方法のラジオボタンを発見、選択中...")
                                element.click()
                                filled_count += 1
                                filled_details.append({
                                    'field_type': field_type,
                                    'value': label_text[:30] if label_text else 'メール',
                                    'required': False
                                })
                            else:
                                logger.debug(f"[FILL_FORM] 要素 {idx}: メール優先ではないラジオボタン、スキップします")
                    
                    elif input_type in ["text", "email", "tel", "url"] or tag_name == "textarea" or (element.get_attribute("contenteditable") or "").lower() == "true":
                        # Skip if this is the last textarea / editor and we already filled it
                        if element == last_textarea and message_filled:
                            logger.debug(f"[FILL_FORM] 要素 {idx}: 最後のメッセージエディタは既に入力済み、スキップします")
                            continue
                        
                        logger.info(f"[FILL_FORM] 要素 {idx}: '{field_type}' のテキスト入力/テキストエリアに入力中")
                        # Text input
                        # For required fields, we MUST fill with a value (even if it's a default)
                        if value or is_required:
                            # If required but no value, this should not happen due to fallback logic above
                            # But just in case, ensure we have a value
                            if is_required and not value:
                                # Last resort: use a generic value
                                value = "入力済み"
                                logger.warning(f"[FILL_FORM] 要素 {idx}: 必須フィールド '{field_type}' に最終デフォルト値を使用: '{value}'")
                            
                            self.controller.fill_input(element, value)
                            filled_count += 1
                            
                            # Track what was filled
                            display_value = value if len(str(value)) <= 30 else str(value)[:27] + "..."
                            filled_details.append({
                                'field_type': field_type,
                                'value': display_value,
                                'required': is_required or field_type in required_field_types
                            })
                            
                            if field_type in required_field_types:
                                filled_required.add(field_type)
                            if is_required:
                                filled_required.add(field_type)
                            logger.info(f"[FILL_FORM] 要素 {idx}: フィールド '{field_type}' を入力しました (必須: {is_required}, 値: '{display_value}')")
                        else:
                            # Non-required field with no value - skip
                            logger.debug(f"[FILL_FORM] 要素 {idx}: 非必須フィールド '{field_type}' に値がないため、スキップします")
                    
                except Exception as e:
                    error_str = str(e).lower()
                    # Check if it's a stale element or no such element error
                    if "stale" in error_str or "no such element" in error_str:
                        logger.warning(f"[FILL_FORM] 要素 {idx} が無効になりました（stale/no such element）、スキップします")
                    else:
                        logger.error(f"[FILL_FORM] 要素 {idx} の入力エラー: {str(e)}")
                    continue
            
            # After filling all fields, try to fill any remaining required fields that were missed
            logger.info(f"[FILL_FORM] 未入力の必須フィールドを再確認中...")
            self._fill_remaining_required_fields(elements, form_data, filled_details)
            
            # After filling all fields, check and select the last checkbox in the form (if any)
            logger.info(f"[FILL_FORM] フォームの最後のチェックボックスを確認中...")
            self._check_last_checkbox_in_form()
            
            # CRITICAL: Final validation - verify all required fields are actually filled
            logger.info(f"[FILL_FORM] 送信前の最終検証: すべての必須フィールドが入力されているか確認中...")
            missing_required = self._verify_required_fields_filled(elements)
            if missing_required:
                logger.warning(f"[FILL_FORM] ⚠ 未入力の必須フィールドが{len(missing_required)}個あります。再入力を試行します...")
                # Try one more time to fill missing required fields
                for missing_field in missing_required:
                    try:
                        element = missing_field['element']
                        field_type = missing_field.get('field_type', 'unknown')
                        is_required = missing_field.get('is_required', True)
                        
                        if is_required:
                            # Try to get value for this field
                            value = form_data.get(field_type, "")
                            if not value and field_type != "unknown":
                                # Try fallback values
                                if field_type == "company_name":
                                    value = form_data.get("company_name", "") or "株式会社"
                                elif field_type == "email":
                                    value = form_data.get("email", "") or form_data.get("mail", "")
                                elif field_type == "full_name":
                                    last_name = form_data.get("last_name", "")
                                    first_name = form_data.get("first_name", "")
                                    if last_name or first_name:
                                        value = f"{last_name} {first_name}".strip()
                                    else:
                                        value = form_data.get("full_name", "") or "山田 太郎"
                                elif field_type == "message":
                                    value = form_data.get("message", "") or "お問い合わせ"
                                else:
                                    value = "入力済み"
                            
                            if value:
                                logger.info(f"[FILL_FORM] 必須フィールド '{field_type}' に再入力中: '{value[:30]}...'")
                                self.controller.fill_input(element, value)
                                # Verify it was set
                                import time
                                time.sleep(0.3)  # Wait for value to be set
                                if self._verify_field_has_value(element):
                                    logger.info(f"[FILL_FORM] ✓ 必須フィールド '{field_type}' の再入力に成功しました")
                                else:
                                    logger.warning(f"[FILL_FORM] ✗ 必須フィールド '{field_type}' の再入力後も値が設定されていません")
                    except Exception as e:
                        logger.warning(f"[FILL_FORM] 必須フィールドの再入力エラー: {str(e)}")
                
                # Final check after retry
                still_missing = self._verify_required_fields_filled(elements)
                if still_missing:
                    missing_names = [f.get('field_type', 'unknown') for f in still_missing]
                    logger.error(f"[FILL_FORM] ✗ 最終検証: {len(still_missing)}個の必須フィールドが未入力のままです: {', '.join(missing_names)}")
                    return False, f"{len(still_missing)}個の必須フィールドが未入力です: {', '.join(missing_names)}"
                else:
                    logger.info(f"[FILL_FORM] ✓ 再入力後、すべての必須フィールドが入力されました")
            else:
                logger.info(f"[FILL_FORM] ✓ 最終検証: すべての必須フィールドが入力されています")
            
            # Summary logging
            logger.info("=" * 60)
            logger.info(f"[FILL_FORM] フォーム入力完了サマリー")
            logger.info(f"  入力済みフィールド: {filled_count}個")
            logger.info(f"  フォーム内の必須フィールド: {len(required_fields_found)}個")
            logger.info(f"  必須フィールド入力: {len(filled_required)}/{len(required_field_types)} 個（標準必須）")
            
            # Check if required fields were filled
            if len(filled_required) < len(required_field_types):
                missing = set(required_field_types) - filled_required
                logger.warning(f"  ⚠ 未入力の標準必須フィールド: {', '.join(missing)}")
            else:
                logger.info(f"  ✓ すべての標準必須フィールドを入力しました")
            
            # Check if all form-required fields were filled
            if len(required_fields_found) > 0:
                filled_required_count = sum(1 for detail in filled_details if detail.get('required', False))
                logger.info(f"  フォーム必須フィールド入力: {filled_required_count}/{len(required_fields_found)} 個")
                if filled_required_count < len(required_fields_found):
                    logger.warning(f"  ⚠ 一部のフォーム必須フィールドが未入力の可能性があります")
            
            # Display filled fields
            if filled_details:
                logger.info("  入力済みフィールド詳細:")
                for detail in filled_details:
                    required_mark = "【必須】" if detail['required'] else ""
                    logger.info(f"    - {detail['field_type']:15s} {required_mark}: {detail['value']}")
            
            # Check for unused data
            used_fields = {detail['field_type'] for detail in filled_details}
            available_fields = {k for k, v in form_data.items() if v and k not in used_fields}
            if available_fields:
                logger.info(f"  未使用の利用可能データ: {', '.join(available_fields)}")
                logger.info(f"    → これらのデータはフォームに該当するフィールドが見つかりませんでした")
            
            logger.info("=" * 60)
            
            if filled_count == 0:
                # Last attempt: try to fill any visible input/textarea even if type is unknown
                logger.warning(f"[FILL_FORM] 通常の方法でフィールドを入力できませんでした。最後の試行として、すべての表示されている入力フィールドを試行します...")
                import time
                time.sleep(0.5)
                
                retry_filled = 0
                for elem in elements:
                    try:
                        tag_name = elem.tag_name.lower()
                        if tag_name in ["input", "textarea"]:
                            input_type = (elem.get_attribute("type") or "text").lower()
                            if input_type not in ["hidden", "submit", "button", "reset", "image", "file"]:
                                if elem.is_displayed():
                                    # Try to fill with any available data
                                    value_to_fill = None
                                    name_attr = (elem.get_attribute("name") or "").lower()
                                    id_attr = (elem.get_attribute("id") or "").lower()
                                    
                                    # Try to match with form data
                                    for key, val in form_data.items():
                                        if val and (key in name_attr or key in id_attr):
                                            value_to_fill = val
                                            break
                                    
                                    # If no match, use a default value
                                    if not value_to_fill:
                                        if "email" in name_attr or "mail" in name_attr or "email" in id_attr:
                                            value_to_fill = form_data.get("email", "test@example.com")
                                        elif "name" in name_attr or "name" in id_attr or "氏名" in name_attr:
                                            value_to_fill = form_data.get("full_name", "山田 太郎")
                                        elif "company" in name_attr or "会社" in name_attr:
                                            value_to_fill = form_data.get("company_name", "株式会社")
                                        elif "message" in name_attr or "内容" in name_attr or "本文" in name_attr:
                                            value_to_fill = form_data.get("message", "お問い合わせ")
                                        else:
                                            value_to_fill = form_data.get("email", "") or form_data.get("full_name", "") or "入力済み"
                                    
                                    if value_to_fill:
                                        try:
                                            self.controller.fill_input(elem, value_to_fill)
                                            retry_filled += 1
                                            logger.info(f"[FILL_FORM] 最後の試行: フィールドに入力しました ({retry_filled}個目)")
                                        except Exception as fill_err:
                                            logger.debug(f"[FILL_FORM] 最後の試行で入力失敗: {str(fill_err)}")
                    except Exception:
                        continue
                
                if retry_filled > 0:
                    filled_count = retry_filled
                    logger.info(f"[FILL_FORM] 最後の試行で{retry_filled}個のフィールドを入力しました")
                else:
                    logger.error(f"[FILL_FORM] 入力できるフィールドがありませんでした")
                    return False, "入力できるフィールドがありませんでした"
            
            logger.info(f"[FILL_FORM] フォーム入力に成功: {filled_count}個のフィールドを入力しました")
            return True, f"{filled_count}個のフィールドを入力しました"
            
        except Exception as e:
            logger.error(f"[FILL_FORM] フォーム入力エラー: {str(e)}")
            return False, str(e)
    
    def _get_element_label(self, element) -> str:
        """
        要素のラベルテキストを取得 - ENHANCED VERSION
        Multiple methods to find associated label text for better field identification
        """
        label_text = ""
        
        # Method 1: Check for label with 'for' attribute matching element id
        try:
            element_id = element.get_attribute("id")
            if element_id:
                label = self.controller.driver.find_element(
                    By.CSS_SELECTOR, f"label[for='{element_id}']"
                )
                if label and label.text:
                    label_text = label.text.strip()
                    if label_text:
                        return label_text
        except Exception:
            pass
        
        # Method 2: Check if element is wrapped in a label
        try:
            parent = element.find_element(By.XPATH, "..")
            if parent.tag_name.lower() == "label":
                label_text = parent.text.strip()
                if label_text:
                    return label_text
        except Exception:
            pass
        
        # Method 3: Check for label as previous sibling
        try:
            prev_sibling = element.find_element(By.XPATH, "./preceding-sibling::label[1]")
            if prev_sibling and prev_sibling.text:
                label_text = prev_sibling.text.strip()
                if label_text:
                    return label_text
        except Exception:
            pass
        
        # Method 4: Check parent's text content (common in Japanese forms)
        try:
            parent = element.find_element(By.XPATH, "..")
            parent_text = parent.text.strip()
            if parent_text:
                # Get only the first line or first 100 chars
                lines = parent_text.split('\n')
                if lines:
                    label_text = lines[0].strip()[:100]
                    if label_text:
                        return label_text
        except Exception:
            pass
        
        # Method 5: Check for dt/dd structure (common in Japanese forms)
        try:
            # Check if element is in a dd, and get the corresponding dt
            dd_parent = element.find_element(By.XPATH, "./ancestor::dd[1]")
            if dd_parent:
                dt_sibling = dd_parent.find_element(By.XPATH, "./preceding-sibling::dt[1]")
                if dt_sibling and dt_sibling.text:
                    label_text = dt_sibling.text.strip()
                    if label_text:
                        return label_text
        except Exception:
            pass
        
        # Method 6: Check for th/td structure (table-based forms)
        try:
            td_parent = element.find_element(By.XPATH, "./ancestor::td[1]")
            if td_parent:
                th_sibling = td_parent.find_element(By.XPATH, "./preceding-sibling::th[1]")
                if th_sibling and th_sibling.text:
                    label_text = th_sibling.text.strip()
                    if label_text:
                        return label_text
        except Exception:
            pass
        
        # Method 7: Check aria-label attribute
        try:
            aria_label = element.get_attribute("aria-label")
            if aria_label:
                return aria_label.strip()
        except Exception:
            pass
        
        # Method 8: Check placeholder as last resort
        try:
            placeholder = element.get_attribute("placeholder")
            if placeholder:
                return placeholder.strip()
        except Exception:
            pass
        
        return label_text
    
    def submit_form(self) -> Tuple[bool, str, int]:
        """
        フォームを送信、マルチステップ確認フローを処理
        戻り値: (成功, 理由, 完了したステップ数)
        """
        max_steps = 10  # Increased from 5 to handle more complex multi-step forms
        step = 0
        
        try:
            # Check if this is a Google Form
            is_google_form = self._is_google_form()
            if is_google_form:
                logger.info("[SUBMIT_FORM] Googleフォームとして処理します")
                return self._submit_google_form()
            
            logger.info(f"[SUBMIT_FORM] フォーム送信プロセスを開始（最大{max_steps}ステップ）")
            
            while step < max_steps:
                step += 1
                logger.info(f"[SUBMIT_FORM] ステップ {step}/{max_steps}: 処理中...")
                
                # Check all checkboxes before attempting submit (at each step)
                if step == 1:  # Only on first step to avoid redundant checking
                    logger.info("=" * 60)
                    logger.info(f"[SUBMIT_FORM] ステップ {step}: 送信前の最終チェック")
                    logger.info("=" * 60)
                    logger.info(f"[SUBMIT_FORM] 1. すべての必須チェックボックスを確認中...")
                    self._check_all_required_checkboxes()
                    logger.info(f"[SUBMIT_FORM] ✓ チェックボックス確認完了")
                    logger.info("=" * 60)
                
                # Note: CAPTCHA check is done AFTER submit button click (see below)
                # This is because CAPTCHA often appears only when the submit button is clicked
                
                # Check for validation errors
                logger.debug(f"[SUBMIT_FORM] ステップ {step}: バリデーションエラーをチェック中...")
                if self.controller.detect_validation_error():
                    logger.error(f"[SUBMIT_FORM] ステップ {step}: バリデーションエラーを検出しました！")
                    return False, config.REASON_VALIDATION_ERROR, step
                logger.debug(f"[SUBMIT_FORM] ステップ {step}: バリデーションエラーはありません")
                
                # Look for submit button
                logger.info(f"[SUBMIT_FORM] ステップ {step}: 送信ボタンを検索中...")
                submit_btn = self.controller.find_button_by_keywords(
                    config.SUBMIT_BUTTON_KEYWORDS
                )
                
                if submit_btn:
                    logger.info(f"[SUBMIT_FORM] ステップ {step}: 送信ボタンを発見！クリック中...")
                    
                    # Wait a moment for button to be enabled (some forms enable submit only after checkboxes are checked)
                    import time
                    time.sleep(0.5)
                    
                    # Check if button is still disabled and wait a bit longer if needed
                    # Handle StaleElementReferenceException in case button is replaced
                    max_wait = 3
                    waited = 0
                    try:
                        while waited < max_wait:
                            try:
                                if not submit_btn.get_attribute("disabled"):
                                    break  # Button is enabled, proceed
                            except StaleElementReferenceException:
                                logger.warning(f"[SUBMIT_FORM] ステップ {step}: 送信ボタンがstaleになりました、再検索します...")
                                submit_btn = self.controller.find_button_by_keywords(config.SUBMIT_BUTTON_KEYWORDS)
                                if not submit_btn:
                                    logger.error(f"[SUBMIT_FORM] ステップ {step}: 送信ボタンの再検索に失敗しました")
                                    return False, "送信ボタンが見つかりませんでした（stale後の再検索失敗）", step
                                break  # Re-found button, proceed with click
                            logger.debug(f"[SUBMIT_FORM] ステップ {step}: ボタンが無効化されています、有効化を待機中...")
                            time.sleep(0.5)
                            waited += 0.5
                    except Exception as e:
                        logger.warning(f"[SUBMIT_FORM] ステップ {step}: ボタン待機中にエラー: {str(e)}")
                    
                    if not self.controller.click_element(submit_btn):
                        logger.error(f"[SUBMIT_FORM] ステップ {step}: 送信ボタンのクリックに失敗しました")
                        return False, "送信ボタンのクリックに失敗しました", step
                    
                    # Store URL before submit to detect redirects
                    url_before_submit = self.controller.get_current_url()
                    
                    # After clicking submit, wait 2〜5秒 for completion and DO NOT click again
                    import time
                    logger.info(f"[SUBMIT_FORM] ステップ {step}: 送信クリック後、結果反映まで数秒待機中...")
                    time.sleep(3)  # 2〜5秒の中間程度（実質的な待機時間）
                    
                    # Get URL after submit to check for redirect
                    url_after_submit = self.controller.get_current_url()
                    url_changed = url_before_submit != url_after_submit
                    
                    # PRIORITY 1: Check for SUCCESS indicators FIRST (before CAPTCHA check)
                    # Success conditions: success message, redirect, or no errors after wait
                    logger.info(f"[SUBMIT_FORM] ステップ {step}: 送信成功の確認中...")
                    
                    # Check 1: Success message on page
                    if self._is_success_page():
                        logger.info(f"[SUBMIT_FORM] ステップ {step}: 成功メッセージを検出しました！送信成功と判定します")
                        return True, f"{step}ステップで送信成功（成功メッセージ検出）", step
                    
                    # Check 2: URL redirect (page changed after submit)
                    if url_changed:
                        logger.info(f"[SUBMIT_FORM] ステップ {step}: ページがリダイレクトしました（{url_before_submit} → {url_after_submit}）！送信成功と判定します")
                        return True, f"{step}ステップで送信成功（リダイレクト検出）", step
                    
                    # Check 3: No validation errors (implies successful submission)
                    has_validation_error = self.controller.detect_validation_error()
                    if not has_validation_error:
                        # No errors found - check for CAPTCHA only if no success indicators
                        # But be more careful: only treat as CAPTCHA if it's actually visible/active in the FORM
                        logger.debug(f"[SUBMIT_FORM] ステップ {step}: バリデーションエラーはありません")
                        
                        # Get form container to check CAPTCHA only within the form
                        forms = self.controller.find_form_containers()
                        form_container = forms[0] if forms else None
                        
                        # Check for CAPTCHA within the form only (ignore CAPTCHA outside the form)
                        captcha_detected = self.controller.detect_captcha(form_container=form_container)
                        if captcha_detected:
                            # Double-check: is CAPTCHA actually visible/active in the form, or just leftover in source?
                            if self.controller.is_captcha_visible(form_container=form_container):
                                logger.error(f"[SUBMIT_FORM] ステップ {step}: フォーム内でアクティブなCAPTCHAを検出しました！")
                                return False, config.REASON_CAPTCHA_DETECTED, step
                            else:
                                # CAPTCHA text found in form but not visible - likely leftover from previous state
                                logger.debug(f"[SUBMIT_FORM] ステップ {step}: フォーム内でCAPTCHA関連のテキストは見つかりましたが、表示されていません（成功後の残存の可能性）")
                        
                        # No errors and no active CAPTCHA in form = success
                        # Even if CAPTCHA exists outside the form, we ignore it
                        logger.info(f"[SUBMIT_FORM] ステップ {step}: エラー表示がなく、フォーム内にアクティブなCAPTCHAもないため送信成功とみなします")
                        return True, f"{step}ステップで送信成功（エラーなし）", step
                    else:
                        # Validation error found
                        logger.error(f"[SUBMIT_FORM] ステップ {step}: 送信後にバリデーションエラーを検出しました！")
                        return False, config.REASON_VALIDATION_ERROR, step
                
                # Look for confirmation button
                logger.info(f"[SUBMIT_FORM] ステップ {step}: 送信ボタンが見つかりませんでした。確認ボタンを検索中...")
                confirm_btn = self.controller.find_button_by_keywords(
                    config.CONFIRM_BUTTON_KEYWORDS
                )
                
                if confirm_btn:
                    logger.info(f"[SUBMIT_FORM] ステップ {step}: 確認ボタンを発見！クリック中...")
                    if not self.controller.click_element(confirm_btn):
                        logger.error(f"[SUBMIT_FORM] ステップ {step}: 確認ボタンのクリックに失敗しました")
                        return False, config.REASON_CONFIRMATION_FAILED, step
                    
                    # Wait for next page
                    import time
                    logger.info(f"[SUBMIT_FORM] ステップ {step}: 確認後、次のページまで2秒待機中...")
                    time.sleep(2)
                    logger.info(f"[SUBMIT_FORM] ステップ {step}: 確認をクリックしました、次のステップに進みます...")
                    continue
                
                # No more buttons found - try additional fallback methods
                logger.warning(f"[SUBMIT_FORM] ステップ {step}: 送信/確認ボタンが見つかりませんでした。追加の検索方法を試行します...")
                
                # Fallback 1: Try to find any button in the form
                try:
                    forms = self.controller.driver.find_elements(By.TAG_NAME, "form")
                    for form in forms:
                        try:
                            # Find any button or submit input in the form
                            fallback_buttons = form.find_elements(
                                By.CSS_SELECTOR,
                                "button, input[type='submit'], input[type='button']"
                            )
                            for btn in fallback_buttons:
                                try:
                                    if btn.is_displayed() and not btn.get_attribute("disabled"):
                                        logger.info(f"[SUBMIT_FORM] ステップ {step}: フォールバック方法でボタンを発見、クリックを試行します...")
                                        if self.controller.click_element(btn):
                                            import time
                                            time.sleep(3)
                                            # Check if submission was successful
                                            if self._is_success_page():
                                                return True, f"{step}ステップで送信成功（フォールバック方法）", step
                                            url_before = self.controller.get_current_url()
                                            time.sleep(2)
                                            url_after = self.controller.get_current_url()
                                            if url_before != url_after:
                                                return True, f"{step}ステップで送信成功（フォールバック方法、リダイレクト検出）", step
                                            # Continue to next step if button was clicked
                                            continue
                                except Exception:
                                    continue
                        except Exception:
                            continue
                except Exception as e:
                    logger.debug(f"[SUBMIT_FORM] フォールバック検索エラー: {str(e)}")
                
                # Fallback 2: Try JavaScript form submission
                try:
                    forms = self.controller.driver.find_elements(By.TAG_NAME, "form")
                    if forms:
                        logger.info(f"[SUBMIT_FORM] ステップ {step}: JavaScriptでフォーム送信を試行します...")
                        form = forms[0]
                        url_before = self.controller.get_current_url()
                        self.controller.driver.execute_script("arguments[0].submit();", form)
                        import time
                        time.sleep(3)
                        if self._is_success_page():
                            return True, f"{step}ステップで送信成功（JavaScript送信）", step
                        url_after = self.controller.get_current_url()
                        if url_before != url_after:
                            return True, f"{step}ステップで送信成功（JavaScript送信、リダイレクト検出）", step
                except Exception as e:
                    logger.debug(f"[SUBMIT_FORM] JavaScript送信エラー: {str(e)}")
                
                # If all fallbacks fail, return error
                logger.error(f"[SUBMIT_FORM] ステップ {step}: すべての方法で送信ボタンが見つかりませんでした")
                return False, "送信ボタンが見つかりませんでした", step
            
            logger.error(f"[SUBMIT_FORM] 最大ステップ数（{max_steps}）を超えました！")
            return False, "最大ステップ数を超えました", step
            
        except Exception as e:
            logger.error(f"[SUBMIT_FORM] ステップ {step} で送信エラー: {str(e)}")
            return False, config.REASON_UNKNOWN_ERROR, step
    
    def _check_all_required_checkboxes(self):
        """送信前にすべての必須チェックボックスをチェック（個人情報保護を含む）"""
        try:
            logger.info(f"[CHECK_CHECKBOXES] すべてのチェックボックスを検索中...")
            
            # Find all checkbox input elements
            checkboxes = self.controller.driver.find_elements(By.CSS_SELECTOR, "input[type='checkbox']")
            logger.info(f"[CHECK_CHECKBOXES] {len(checkboxes)}個のチェックボックスを発見")
            
            checked_count = 0
            privacy_checkbox_found = False
            checked_details = []
            
            for idx, checkbox in enumerate(checkboxes, 1):
                try:
                    # Skip if already checked
                    if checkbox.is_selected():
                        logger.debug(f"[CHECK_CHECKBOXES] チェックボックス {idx}: 既にチェック済み")
                        continue
                    
                    # Check if this is a privacy/agreement checkbox
                    should_check = False
                    reason = ""
                    is_privacy = False
                    
                    # Get all possible text sources
                    label_text = self._get_element_label(checkbox).lower()
                    name_attr = (checkbox.get_attribute("name") or "").lower()
                    id_attr = (checkbox.get_attribute("id") or "").lower()
                    class_attr = (checkbox.get_attribute("class") or "").lower()
                    
                    # Check for required attribute
                    is_required = checkbox.get_attribute("required") is not None
                    
                    # Combine all text for keyword matching
                    all_text = f"{label_text} {name_attr} {id_attr} {class_attr}"
                    
                    # Get nearby text (within same parent or nearby labels) for display
                    nearby_text = ""
                    try:
                        parent = checkbox.find_element(By.XPATH, "..")
                        nearby_text = parent.text[:100]  # First 100 chars for logging
                    except Exception:
                        pass
                    
                    # Check if it matches privacy/agreement keywords
                    for keyword in config.PRIVACY_KEYWORDS:
                        if keyword in all_text:
                            should_check = True
                            reason = f"キーワード一致: {keyword}"
                            
                            # Check specifically for privacy-related keywords
                            if any(pk in all_text for pk in ['個人情報', 'プライバシー', 'privacy', '同意']):
                                is_privacy = True
                                privacy_checkbox_found = True
                            break
                    
                    # Also check if it's marked as required
                    if not should_check and is_required:
                        should_check = True
                        reason = "必須チェックボックス"
                    
                    # Check parent text for keywords
                    if not should_check:
                        try:
                            parent = checkbox.find_element(By.XPATH, "..")
                            parent_text = parent.text.lower()
                            for keyword in config.PRIVACY_KEYWORDS:
                                if keyword in parent_text:
                                    should_check = True
                                    reason = f"親要素のテキストで一致: {keyword}"
                                    
                                    # Check for privacy keywords in parent text
                                    if any(pk in parent_text for pk in ['個人情報', 'プライバシー', 'privacy', '同意']):
                                        is_privacy = True
                                        privacy_checkbox_found = True
                                    break
                        except Exception:
                            pass
                    
                    if should_check:
                        checkbox_type = "【個人情報保護】" if is_privacy else "【必須】"
                        logger.info(f"[CHECK_CHECKBOXES] チェックボックス {idx}: {checkbox_type} チェック中（{reason}）")
                        
                        if nearby_text:
                            logger.debug(f"  ラベルテキスト: {nearby_text}")
                        
                        if self.controller.check_checkbox(checkbox):
                            checked_count += 1
                            checked_details.append({
                                'index': idx,
                                'type': checkbox_type,
                                'reason': reason,
                                'label': nearby_text
                            })
                        else:
                            logger.warning(f"[CHECK_CHECKBOXES] チェックボックス {idx}: チェックに失敗しました")
                    else:
                        logger.debug(f"[CHECK_CHECKBOXES] チェックボックス {idx}: 必須ではないためスキップ")
                        
                except Exception as e:
                    logger.warning(f"[CHECK_CHECKBOXES] チェックボックス {idx} の処理エラー: {str(e)}")
                    continue
            
            # Summary logging
            logger.info("=" * 60)
            logger.info(f"[CHECK_CHECKBOXES] チェックボックス処理完了")
            logger.info(f"  チェック済み: {checked_count}個")
            logger.info(f"  個人情報保護チェックボックス: {'発見・チェック済み' if privacy_checkbox_found else '未発見'}")
            
            if checked_details:
                logger.info("  チェック済み詳細:")
                for detail in checked_details:
                    label_short = detail['label'][:50] if detail['label'] else "(ラベルなし)"
                    logger.info(f"    - {detail['type']} {detail['reason']}: {label_short}")
            
            logger.info("=" * 60)
            
            if not privacy_checkbox_found and checked_count == 0:
                logger.warning("[CHECK_CHECKBOXES] 警告: 個人情報保護チェックボックスが見つかりませんでした")
            
        except Exception as e:
            logger.error(f"[CHECK_CHECKBOXES] チェックボックス確認エラー: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
    
    def _fill_remaining_required_fields(self, elements: List, form_data: Dict[str, str], filled_details: List):
        """未入力の必須フィールドを再確認して入力"""
        try:
            logger.info(f"[FILL_REMAINING] 未入力の必須フィールドを再確認中...")
            
            # Get all filled field types
            filled_field_types = {detail['field_type'] for detail in filled_details}
            
            # Check each element for required fields that weren't filled
            for idx, element in enumerate(elements, 1):
                try:
                    # Check if field is required (same multiple methods as in fill_form)
                    is_required = False
                    
                    # Method 1: Check required attribute
                    if element.get_attribute("required") is not None:
                        is_required = True
                    
                    # Method 2: Check aria-required attribute
                    if not is_required and element.get_attribute("aria-required") == "true":
                        is_required = True
                    
                    # Method 3: Check label text for required indicators
                    if not is_required:
                        try:
                            label_text = self._get_element_label(element)
                            if label_text:
                                label_lower = label_text.lower()
                                required_indicators = ["*", "必須", "required", "必", "※", "（必須）", "(必須)", "【必須】"]
                                if any(indicator in label_text or indicator in label_lower for indicator in required_indicators):
                                    is_required = True
                        except Exception:
                            pass
                    
                    # Method 4: Check CSS class names for required indicators
                    if not is_required:
                        try:
                            class_attr = (element.get_attribute("class") or "").lower()
                            required_class_keywords = ["required", "必須", "mandatory", "req"]
                            if any(keyword in class_attr for keyword in required_class_keywords):
                                is_required = True
                        except Exception:
                            pass
                    
                    # Method 5: Check parent element for required indicators
                    if not is_required:
                        try:
                            parent = element.find_element(By.XPATH, "..")
                            parent_text = parent.text
                            if parent_text:
                                parent_lower = parent_text.lower()
                                required_indicators = ["*", "必須", "required", "必", "※"]
                                if any(indicator in parent_text or indicator in parent_lower for indicator in required_indicators):
                                    element_name = element.get_attribute("name") or element.get_attribute("id") or ""
                                    if element_name and element_name in parent_text[:200]:
                                        is_required = True
                        except Exception:
                            pass
                    
                    if not is_required:
                        continue
                    
                    tag_name = element.tag_name.lower()
                    input_type = (element.get_attribute("type") or "text").lower()
                    
                    # Skip if already filled (check by checking if element has value)
                    try:
                        if tag_name == "textarea" or input_type in ["text", "email", "tel", "url"]:
                            current_value = element.get_attribute("value") or element.text
                            if current_value and current_value.strip():
                                continue  # Already has value
                    except Exception:
                        pass
                    
                    # Try to identify field type
                    field_type = self.identify_field_type(element)
                    
                    # If unknown, try to infer
                    if field_type == "unknown":
                        name_attr = (element.get_attribute("name") or "").lower()
                        id_attr = (element.get_attribute("id") or "").lower()
                        placeholder = (element.get_attribute("placeholder") or "").lower()
                        
                        if any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["company", "会社", "企業"]):
                            field_type = "company_name"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["email", "mail", "メール"]):
                            field_type = "email"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["tel", "phone", "電話"]):
                            field_type = "phone"
                        elif any(kw in name_attr or kw in id_attr or kw in placeholder for kw in ["name", "名前", "氏名"]):
                            field_type = "full_name"
                    
                    if field_type == "unknown":
                        continue
                    
                    # Get value
                    value = form_data.get(field_type, "")
                    
                    # Try fallback values (same comprehensive logic as in fill_form)
                    if not value:
                        if field_type == "company_name":
                            value = form_data.get("company_name", "") or form_data.get("company", "") or "株式会社"
                        elif field_type == "email":
                            value = form_data.get("email", "") or form_data.get("mail", "") or form_data.get("e-mail", "")
                        elif field_type == "phone":
                            value = form_data.get("phone", "") or form_data.get("tel", "") or form_data.get("telephone", "")
                        elif field_type == "full_name":
                            last_name = form_data.get("last_name", "")
                            first_name = form_data.get("first_name", "")
                            if last_name or first_name:
                                value = f"{last_name} {first_name}".strip()
                            else:
                                value = form_data.get("full_name", "") or form_data.get("name", "")
                        elif field_type == "last_name":
                            value = form_data.get("last_name", "") or form_data.get("full_name", "").split()[0] if form_data.get("full_name", "") else ""
                        elif field_type == "first_name":
                            full_name = form_data.get("full_name", "")
                            if full_name:
                                parts = full_name.split()
                                if len(parts) > 1:
                                    value = " ".join(parts[1:])
                            value = value or form_data.get("first_name", "")
                        elif field_type == "message":
                            value = form_data.get("message", "") or form_data.get("content", "") or form_data.get("body", "")
                        elif field_type == "address":
                            value = form_data.get("address", "") or form_data.get("住所", "")
                        elif field_type == "postal_code":
                            value = form_data.get("postal_code", "") or form_data.get("zip", "") or form_data.get("郵便番号", "")
                        elif field_type == "prefecture":
                            value = form_data.get("prefecture", "") or form_data.get("都道府県", "")
                        elif field_type == "city":
                            value = form_data.get("city", "") or form_data.get("市区町村", "")
                        elif field_type == "url":
                            value = form_data.get("url", "") or form_data.get("website", "") or form_data.get("ホームページ", "")
                        elif field_type == "subject":
                            value = form_data.get("subject", "") or form_data.get("件名", "")
                        elif field_type == "department":
                            value = form_data.get("department", "") or form_data.get("部署", "")
                    
                    # If still no value, use default values for required fields
                    if not value:
                        if field_type in ["company_name", "会社名", "企業名"]:
                            value = "株式会社"
                        elif field_type in ["email", "mail", "メール"]:
                            value = form_data.get("email", "") or "contact@example.com"
                        elif field_type in ["full_name", "name", "氏名", "名前"]:
                            value = form_data.get("full_name", "") or form_data.get("name", "") or "山田 太郎"
                        elif field_type in ["phone", "tel", "電話"]:
                            value = form_data.get("phone", "") or form_data.get("tel", "") or "03-1234-5678"
                        elif field_type in ["message", "本文", "内容"]:
                            value = form_data.get("message", "") or "お問い合わせ"
                        elif field_type in ["address", "住所"]:
                            value = form_data.get("address", "") or "東京都千代田区"
                        elif field_type in ["postal_code", "郵便番号"]:
                            value = form_data.get("postal_code", "") or "100-0001"
                        else:
                            # Generic default for any other required field
                            value = "入力済み"
                        logger.warning(f"[FILL_REMAINING] 必須フィールド '{field_type}' にデフォルト値を使用: '{value}'")
                    
                    # Fill the field (must have a value at this point since it's required)
                    if (tag_name == "textarea" or input_type in ["text", "email", "tel", "url"]):
                        try:
                            logger.info(f"[FILL_REMAINING] 必須フィールド '{field_type}' に値を入力中（再試行）: '{value[:30]}...'")
                            self.controller.fill_input(element, value)
                            filled_details.append({
                                'field_type': field_type,
                                'value': value[:30] if len(str(value)) <= 30 else str(value)[:27] + "...",
                                'required': True
                            })
                            logger.info(f"[FILL_REMAINING] ✓ 必須フィールド '{field_type}' を入力しました（再試行成功）")
                        except Exception as e:
                            logger.warning(f"[FILL_REMAINING] 必須フィールド '{field_type}' の再入力に失敗: {str(e)}")
                    
                except Exception as e:
                    logger.debug(f"[FILL_REMAINING] 要素 {idx} の再確認エラー: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"[FILL_REMAINING] 未入力必須フィールドの再確認エラー: {str(e)}")
    
    def _check_last_checkbox_in_form(self):
        """フォームの最後にあるチェックボックスを自動的に選択"""
        try:
            from selenium.webdriver.common.by import By
            
            logger.info(f"[CHECK_LAST_CHECKBOX] フォーム内のすべてのチェックボックスを検索中...")
            
            # Find all checkboxes in the form
            checkboxes = self.controller.driver.find_elements(By.CSS_SELECTOR, "input[type='checkbox']")
            
            if not checkboxes:
                logger.debug(f"[CHECK_LAST_CHECKBOX] チェックボックスが見つかりませんでした")
                return
            
            # Filter visible checkboxes
            visible_checkboxes = []
            for checkbox in checkboxes:
                try:
                    if checkbox.is_displayed():
                        visible_checkboxes.append(checkbox)
                except Exception:
                    continue
            
            if not visible_checkboxes:
                logger.debug(f"[CHECK_LAST_CHECKBOX] 表示されているチェックボックスが見つかりませんでした")
                return
            
            logger.info(f"[CHECK_LAST_CHECKBOX] {len(visible_checkboxes)}個の表示チェックボックスを発見")
            
            # Get the last checkbox (assuming it's at the end of the form)
            last_checkbox = visible_checkboxes[-1]
            
            # Check if it's already checked
            if last_checkbox.is_selected():
                logger.debug(f"[CHECK_LAST_CHECKBOX] 最後のチェックボックスは既にチェック済みです")
                return
            
            # Get label text for logging
            label_text = self._get_element_label(last_checkbox)
            if not label_text:
                try:
                    parent = last_checkbox.find_element(By.XPATH, "..")
                    label_text = parent.text[:100] if parent.text else "(ラベルなし)"
                except Exception:
                    label_text = "(ラベルなし)"
            
            logger.info(f"[CHECK_LAST_CHECKBOX] フォームの最後のチェックボックスをチェック中: {label_text[:50]}")
            
            # Check the checkbox
            if self.controller.check_checkbox(last_checkbox):
                logger.info(f"[CHECK_LAST_CHECKBOX] ✓ 最後のチェックボックスをチェックしました")
            else:
                logger.warning(f"[CHECK_LAST_CHECKBOX] ✗ 最後のチェックボックスのチェックに失敗しました")
            
        except Exception as e:
            logger.error(f"[CHECK_LAST_CHECKBOX] 最後のチェックボックス確認エラー: {str(e)}")
            import traceback
            logger.debug(traceback.format_exc())
    
    def _verify_required_fields_filled(self, elements: List) -> List:
        """
        すべての必須フィールドが実際に値を持っているか検証
        戻り値: 未入力の必須フィールドのリスト
        """
        missing_fields = []
        try:
            for element in elements:
                try:
                    # Check if field is required (same methods as fill_form)
                    is_required = False
                    
                    if element.get_attribute("required") is not None:
                        is_required = True
                    elif element.get_attribute("aria-required") == "true":
                        is_required = True
                    else:
                        # Check label and parent for required indicators
                        try:
                            label_text = self._get_element_label(element)
                            if label_text:
                                required_indicators = ["*", "必須", "required", "必", "※", "（必須）", "(必須)", "【必須】"]
                                if any(indicator in label_text for indicator in required_indicators):
                                    is_required = True
                        except Exception:
                            pass
                        
                        if not is_required:
                            try:
                                class_attr = (element.get_attribute("class") or "").lower()
                                if any(kw in class_attr for kw in ["required", "必須", "mandatory", "req"]):
                                    is_required = True
                            except Exception:
                                pass
                    
                    if not is_required:
                        continue
                    
                    # Check if field has a value
                    if not self._verify_field_has_value(element):
                        field_type = self.identify_field_type(element)
                        missing_fields.append({
                            'element': element,
                            'field_type': field_type,
                            'is_required': True
                        })
                        
                except Exception:
                    continue
            
            return missing_fields
            
        except Exception as e:
            logger.error(f"[VERIFY_REQUIRED] 検証エラー: {str(e)}")
            return []
    
    def _verify_field_has_value(self, element) -> bool:
        """フィールドに実際に値が設定されているか検証"""
        try:
            tag_name = element.tag_name.lower()
            input_type = (element.get_attribute("type") or "text").lower()
            
            if tag_name == "textarea":
                # For textarea, check both value attribute and text content
                value = element.get_attribute("value") or element.text or ""
                return bool(value and value.strip())
            elif input_type in ["text", "email", "tel", "url"]:
                value = element.get_attribute("value") or ""
                return bool(value and value.strip())
            elif tag_name == "select":
                # For select, check if something is selected
                from selenium.webdriver.support.ui import Select
                select = Select(element)
                selected = select.first_selected_option
                return selected.get_attribute("value") != "" or selected.text.strip() != ""
            elif input_type == "checkbox" or input_type == "radio":
                return element.is_selected()
            elif (element.get_attribute("contenteditable") or "").lower() == "true":
                # For contenteditable, check innerText
                value = element.get_attribute("innerText") or element.text or ""
                return bool(value and value.strip())
            else:
                # For other types, try to get value
                value = element.get_attribute("value") or ""
                return bool(value and value.strip())
                
        except Exception as e:
            logger.debug(f"[VERIFY_FIELD] フィールド検証エラー: {str(e)}")
            return False
    
    def _is_success_page(self) -> bool:
        """現在のページが送信成功を示しているかチェック"""
        try:
            page_text = self.controller.get_page_text().lower()
            current_url = self.controller.get_current_url().lower()
            
            # Check URL for success indicators
            url_success_patterns = ["thank", "success", "complete", "done", "finish", "confirm", "sent"]
            for pattern in url_success_patterns:
                if pattern in current_url:
                    logger.info(f"[IS_SUCCESS] URLに成功パターンを発見: {pattern}")
                    return True
            
            # Check page text for success keywords
            for keyword in config.SUCCESS_KEYWORDS:
                if keyword.lower() in page_text:
                    logger.info(f"[IS_SUCCESS] 成功キーワードを発見: {keyword}")
                    return True
            
            # Check for common success page elements
            try:
                # Check for success message containers
                success_selectors = [
                    ".success", ".complete", ".thank-you", ".thanks",
                    "[class*='success']", "[class*='complete']", "[class*='thank']",
                    "[id*='success']", "[id*='complete']", "[id*='thank']",
                ]
                for selector in success_selectors:
                    try:
                        elements = self.controller.driver.find_elements(By.CSS_SELECTOR, selector)
                        for elem in elements:
                            if elem.is_displayed() and elem.text.strip():
                                logger.info(f"[IS_SUCCESS] 成功要素を発見: {selector}")
                                return True
                    except Exception:
                        continue
            except Exception:
                pass
            
            # Check if form is no longer visible (might indicate success)
            try:
                forms = self.controller.driver.find_elements(By.TAG_NAME, "form")
                visible_forms = [f for f in forms if f.is_displayed()]
                if len(visible_forms) == 0:
                    # No visible forms - might be success page
                    # But only if we also see some success-like text
                    partial_success_keywords = ["ありがとう", "thank", "受付", "完了", "送信"]
                    if any(kw in page_text for kw in partial_success_keywords):
                        logger.info(f"[IS_SUCCESS] フォームが非表示になり、成功関連テキストを発見")
                        return True
            except Exception:
                pass
            
            return False
            
        except Exception as e:
            logger.debug(f"[IS_SUCCESS] 成功ページチェックエラー: {str(e)}")
            return False
    
    def _fill_google_form(self, form_data: Dict[str, str]) -> Tuple[bool, str]:
        """
        Googleフォーム用の特別な入力処理
        戻り値: (成功, 理由)
        """
        try:
            logger.info("[FILL_GOOGLE_FORM] Googleフォームの入力処理を開始")
            
            # Wait for Google Form to load
            import time
            time.sleep(2)
            
            filled_count = 0
            filled_fields = []
            
            # Google Forms use contenteditable divs and input elements
            # Try to find all input fields
            try:
                # Find all input elements (text, email, etc.)
                inputs = self.controller.driver.find_elements(By.CSS_SELECTOR, "input[type='text'], input[type='email'], input[type='tel'], input[type='url']")
                logger.info(f"[FILL_GOOGLE_FORM] 入力フィールドを{len(inputs)}個発見")
                
                for idx, input_elem in enumerate(inputs, 1):
                    try:
                        if not input_elem.is_displayed():
                            continue
                        
                        # Try to identify field type from nearby labels or placeholders
                        field_type = self._identify_google_form_field(input_elem)
                        
                        if field_type == "unknown":
                            continue
                        
                        # Get value for this field type
                        value = self._get_field_value(form_data, field_type)
                        if not value:
                            logger.debug(f"[FILL_GOOGLE_FORM] フィールド {idx}: '{field_type}' の値がありません")
                            continue
                        
                        # Fill the field
                        logger.info(f"[FILL_GOOGLE_FORM] フィールド {idx}: '{field_type}' に '{value[:50]}...' を入力中")
                        self.controller.fill_input(input_elem, value)
                        filled_count += 1
                        filled_fields.append(field_type)
                        time.sleep(0.3)  # Small delay between fields
                        
                    except Exception as e:
                        logger.debug(f"[FILL_GOOGLE_FORM] フィールド {idx} の入力エラー: {str(e)}")
                        continue
                
            except Exception as e:
                logger.warning(f"[FILL_GOOGLE_FORM] 入力フィールドの検索エラー: {str(e)}")
            
            # Try to find textarea or contenteditable elements for message
            try:
                # Textareas
                textareas = self.controller.driver.find_elements(By.TAG_NAME, "textarea")
                for textarea in textareas:
                    try:
                        if textarea.is_displayed():
                            message_value = form_data.get("message", "")
                            if message_value:
                                logger.info(f"[FILL_GOOGLE_FORM] テキストエリアにメッセージを入力中")
                                self.controller.fill_input(textarea, message_value)
                                filled_count += 1
                                filled_fields.append("message")
                                break
                    except Exception:
                        continue
                
                # Contenteditable divs (Google Forms often use these)
                content_editable = self.controller.driver.find_elements(By.CSS_SELECTOR, "[contenteditable='true']")
                for elem in content_editable:
                    try:
                        if elem.is_displayed() and "message" not in filled_fields:
                            message_value = form_data.get("message", "")
                            if message_value:
                                logger.info(f"[FILL_GOOGLE_FORM] contenteditable要素にメッセージを入力中")
                                self.controller.fill_input(elem, message_value)
                                filled_count += 1
                                filled_fields.append("message")
                                break
                    except Exception:
                        continue
                        
            except Exception as e:
                logger.debug(f"[FILL_GOOGLE_FORM] テキストエリア/メッセージフィールドの検索エラー: {str(e)}")
            
            # Check privacy policy checkboxes
            logger.info("[FILL_GOOGLE_FORM] プライバシーポリシー同意チェックボックスを確認中")
            self._check_all_required_checkboxes()
            
            if filled_count > 0:
                logger.info(f"[FILL_GOOGLE_FORM] Googleフォームの入力完了: {filled_count}個のフィールドを入力しました ({', '.join(filled_fields)})")
                return True, f"Googleフォーム: {filled_count}個のフィールドを入力"
            else:
                logger.warning("[FILL_GOOGLE_FORM] 入力できたフィールドがありませんでした")
                return False, "Googleフォーム: 入力フィールドが見つかりませんでした"
                
        except Exception as e:
            logger.error(f"[FILL_GOOGLE_FORM] Googleフォーム入力エラー: {str(e)}")
            return False, f"Googleフォーム入力エラー: {str(e)}"
    
    def _identify_google_form_field(self, element) -> str:
        """Googleフォームのフィールドタイプを識別"""
        try:
            # Get nearby text (label, placeholder, etc.)
            placeholder = (element.get_attribute("placeholder") or "").lower()
            aria_label = (element.get_attribute("aria-label") or "").lower()
            
            # Try to find label
            label_text = ""
            try:
                element_id = element.get_attribute("id")
                if element_id:
                    label = self.controller.driver.find_element(By.CSS_SELECTOR, f"label[for='{element_id}']")
                    label_text = label.text.lower()
            except Exception:
                pass
            
            # Try to find parent text
            parent_text = ""
            try:
                parent = element.find_element(By.XPATH, "./ancestor::div[contains(@class, 'freebirdFormviewerViewItemsItemItem')][1]")
                parent_text = parent.text.lower()
            except Exception:
                pass
            
            # Combine all text
            all_text = f"{placeholder} {aria_label} {label_text} {parent_text}"
            
            # Check against field patterns
            for field_type, patterns in config.FIELD_PATTERNS.items():
                for pattern in patterns:
                    if pattern.lower() in all_text:
                        logger.debug(f"[IDENTIFY_GOOGLE_FIELD] フィールドを '{field_type}' として識別 (一致: '{pattern}')")
                        return field_type
            
            return "unknown"
            
        except Exception as e:
            logger.debug(f"[IDENTIFY_GOOGLE_FIELD] 識別エラー: {str(e)}")
            return "unknown"
    
    def _submit_google_form(self) -> Tuple[bool, str, int]:
        """
        Googleフォーム用の特別な送信処理
        戻り値: (成功, 理由, ステップ数)
        """
        try:
            logger.info("[SUBMIT_GOOGLE_FORM] Googleフォームの送信処理を開始")
            import time
            
            # Step 1: Check privacy policy checkboxes
            logger.info("[SUBMIT_GOOGLE_FORM] ステップ1: プライバシーポリシー同意チェックボックスを確認中")
            self._check_all_required_checkboxes()
            time.sleep(1)
            
            # Step 2: Look for submit button
            logger.info("[SUBMIT_GOOGLE_FORM] ステップ2: 送信ボタンを検索中")
            
            # Google Forms submit button can be in various forms
            submit_keywords = ["送信", "Submit", "submit", "SUBMIT", "送る", "Send", "send"]
            submit_btn = None
            
            # Try standard button search
            submit_btn = self.controller.find_button_by_keywords(submit_keywords)
            
            # If not found, try Google Forms specific selectors
            if not submit_btn:
                try:
                    # Google Forms often use div with role="button" and specific classes
                    submit_selectors = [
                        "div[role='button'][aria-label*='送信']",
                        "div[role='button'][aria-label*='Submit']",
                        "div[role='button']:contains('送信')",
                        "div[role='button']:contains('Submit')",
                        ".freebirdFormviewerViewNavigationSubmitButton",
                        "div[jsname='M2UYVd']",  # Common Google Forms submit button class
                    ]
                    
                    for selector in submit_selectors:
                        try:
                            if ":contains" in selector:
                                # Use XPath for text content search
                                xpath = "//div[@role='button' and (contains(text(), '送信') or contains(text(), 'Submit'))]"
                                elements = self.controller.driver.find_elements(By.XPATH, xpath)
                            else:
                                elements = self.controller.driver.find_elements(By.CSS_SELECTOR, selector)
                            
                            for elem in elements:
                                try:
                                    if elem.is_displayed():
                                        text = elem.text.strip()
                                        aria_label = (elem.get_attribute("aria-label") or "").strip()
                                        
                                        # Check if it's a submit button
                                        if any(kw in text or kw in aria_label for kw in submit_keywords):
                                            submit_btn = elem
                                            logger.info(f"[SUBMIT_GOOGLE_FORM] Googleフォーム専用セレクタで送信ボタンを発見: {selector}")
                                            break
                                except Exception:
                                    continue
                            
                            if submit_btn:
                                break
                        except Exception:
                            continue
                except Exception as e:
                    logger.debug(f"[SUBMIT_GOOGLE_FORM] Googleフォーム専用セレクタの検索エラー: {str(e)}")
            
            if not submit_btn:
                logger.error("[SUBMIT_GOOGLE_FORM] 送信ボタンが見つかりませんでした")
                return False, "Googleフォーム: 送信ボタンが見つかりませんでした", 1
            
            # Step 3: Click submit button
            logger.info("[SUBMIT_GOOGLE_FORM] ステップ3: 送信ボタンをクリック中")
            
            # Wait a moment for button to be enabled
            time.sleep(0.5)
            
            # Check if button is disabled (with StaleElementReferenceException handling)
            max_wait = 3
            waited = 0
            try:
                while waited < max_wait:
                    try:
                        is_disabled = submit_btn.get_attribute("disabled")
                        is_aria_disabled = submit_btn.get_attribute("aria-disabled") == "true"
                        if not is_disabled and not is_aria_disabled:
                            break  # Button is enabled
                    except StaleElementReferenceException:
                        logger.warning("[SUBMIT_GOOGLE_FORM] 送信ボタンがstaleになりました、再検索します...")
                        # Try to find the button again
                        submit_btn = self.controller.find_button_by_keywords(config.SUBMIT_BUTTON_KEYWORDS)
                        if not submit_btn:
                            logger.error("[SUBMIT_GOOGLE_FORM] 送信ボタンの再検索に失敗しました")
                            return False, "Googleフォーム: 送信ボタンが見つかりませんでした（stale後）", 2
                        break  # Re-found, proceed
                    if waited >= max_wait:
                        logger.warning("[SUBMIT_GOOGLE_FORM] 送信ボタンが無効のままです")
                        break
                    logger.debug("[SUBMIT_GOOGLE_FORM] 送信ボタンが無効化されています、有効化を待機中...")
                    time.sleep(0.5)
                    waited += 0.5
            except Exception as e:
                logger.warning(f"[SUBMIT_GOOGLE_FORM] ボタン待機中にエラー: {str(e)}")
            
            if not self.controller.click_element(submit_btn):
                logger.error("[SUBMIT_GOOGLE_FORM] 送信ボタンのクリックに失敗しました")
                return False, "Googleフォーム: 送信ボタンのクリックに失敗しました", 2
            
            # Step 4: Wait for response
            logger.info("[SUBMIT_GOOGLE_FORM] ステップ4: 送信後の応答を待機中...")
            url_before = self.controller.get_current_url()
            time.sleep(3)
            url_after = self.controller.get_current_url()
            
            # Step 5: Check for success
            logger.info("[SUBMIT_GOOGLE_FORM] ステップ5: 送信成功を確認中...")
            
            # Check for success indicators
            if self._is_success_page():
                logger.info("[SUBMIT_GOOGLE_FORM] 成功メッセージを検出しました！")
                return True, "Googleフォーム: 送信成功（成功メッセージ検出）", 3
            
            # Check for URL change (Google Forms often redirects)
            if url_before != url_after:
                logger.info(f"[SUBMIT_GOOGLE_FORM] ページがリダイレクトしました（{url_before} → {url_after}）！")
                return True, "Googleフォーム: 送信成功（リダイレクト検出）", 3
            
            # Check for validation errors
            if self.controller.detect_validation_error():
                logger.error("[SUBMIT_GOOGLE_FORM] バリデーションエラーを検出しました")
                return False, config.REASON_VALIDATION_ERROR, 3
            
            # Check for CAPTCHA (only in form)
            forms = self.controller.find_form_containers()
            form_container = forms[0] if forms else None
            if self.controller.detect_captcha(form_container=form_container):
                if self.controller.is_captcha_visible(form_container=form_container):
                    logger.error("[SUBMIT_GOOGLE_FORM] フォーム内でCAPTCHAを検出しました")
                    return False, config.REASON_CAPTCHA_DETECTED, 3
                else:
                    logger.debug("[SUBMIT_GOOGLE_FORM] CAPTCHA関連のテキストは見つかりましたが、表示されていません")
            
            # If no errors and no active CAPTCHA, consider it success
            logger.info("[SUBMIT_GOOGLE_FORM] エラー表示がなく、アクティブなCAPTCHAもないため送信成功とみなします")
            return True, "Googleフォーム: 送信成功（エラーなし）", 3
            
        except Exception as e:
            logger.error(f"[SUBMIT_GOOGLE_FORM] Googleフォーム送信エラー: {str(e)}")
            return False, f"Googleフォーム送信エラー: {str(e)}", 1
    
    def _get_field_value(self, form_data: Dict[str, str], field_type: str) -> str:
        """フィールドタイプに応じた値を取得"""
        if field_type == "company_name":
            return form_data.get("company_name", "") or form_data.get("company", "")
        elif field_type == "full_name":
            return form_data.get("full_name", "") or form_data.get("name", "")
        elif field_type == "email":
            return form_data.get("email", "")
        elif field_type == "phone":
            return form_data.get("phone", "") or form_data.get("tel", "")
        elif field_type == "message":
            return form_data.get("message", "") or form_data.get("content", "")
        elif field_type == "postal_code":
            return form_data.get("postal_code", "") or form_data.get("zip", "")
        elif field_type == "address":
            return form_data.get("address", "")
        else:
            return form_data.get(field_type, "")
