"""
ListersForm自動化ツールの設定定数
Enhanced version with improved patterns for higher success rate
"""

# NG Phrases - sites containing these will be skipped
NG_PHRASES = [
    # Core restrictions
    "営業禁止", "営業不可", "営業お断り",
    # Legal/Enforcement
    "法的措置", "法的な処置", "法的処置", "法的手段", "法的対応",
    "特定電子メール", "送信の適正化",
    # Sales blocking
    "広告宣伝", "一方的な営業",
    "営業行為", "売り込み", "売込み", "売りこみ", "セールス"
]

# Contact/Inquiry page keywords - ENHANCED with more patterns
CONTACT_KEYWORDS = [
    # Japanese patterns (primary)
    "お問い合わせ", "お問合せ", "問い合わせ", "問合せ", "お問合わせ",
    "お問い合わせはこちら", "お問い合わせフォーム", "問い合わせフォーム",
    "お客様相談", "ご相談", "資料請求", "お見積り", "お見積もり",
    "ご連絡", "連絡先", "メールでのお問い合わせ",
    # English patterns
    "contact", "Contact", "CONTACT", "Contact Us", "contact us", "CONTACT US",
    "inquiry", "Inquiry", "INQUIRY", "enquiry", "Enquiry",
    "get in touch", "Get in Touch", "reach us", "Reach Us",
    # Additional patterns
    "フォーム", "Form", "FORM",
    # More Japanese patterns
    "お問い合せ", "問合わせ", "お問合", "問合",
    "ご質問", "ご意見", "ご要望", "ご相談窓口",
    "メールフォーム", "送信フォーム", "入力フォーム",
    # Navigation menu patterns
    "お問い合わせへ", "問い合わせへ", "contactへ",
    # Button/Link patterns
    "お問い合わせする", "問い合わせる", "相談する",
]

# Contact/Inquiry URL patterns - ENHANCED with more comprehensive patterns
CONTACT_URL_PATTERNS = [
    # Standard patterns
    "/contact", "/inquiry", "/ask", "/form", "/toiawase",
    "/お問い合わせ", "/問い合わせ", "/contact-us", "/contact_us", "/問合せ",
    "/contact/index.html", "/inquiry/index.html",
    # Additional common patterns
    "/contactus", "/enquiry", "/support", "/help",
    "/contact.html", "/inquiry.html", "/form.html", "/toiawase.html",
    "/contact/form", "/inquiry/form", "/contact/input",
    "/otoiawase", "/お問合せ", "/お問合わせ",
    # Japanese romanization variants
    "/otoiawase", "/toiawase", "/renraku",
    # Subdirectory patterns
    "/company/contact", "/about/contact", "/info/contact",
    "/corporate/contact", "/jp/contact", "/ja/contact",
    # CMS patterns
    "/contact-form", "/inquiry-form", "/mail-form",
    "/mailform", "/contactform", "/inquiryform",
    # Additional Japanese patterns
    "/soudan", "/相談", "/資料請求", "/shiryou",
    "/request", "/feedback", "/message",
    # WordPress/CMS common patterns
    "/contact-2", "/contact-3", "/page/contact",
    "/pages/contact", "/forms/contact",
    # Support patterns
    "/support/contact", "/help/contact", "/customer/contact",
    "/service/contact", "/sales/contact",
    # Mail patterns
    "/mail", "/email", "/send", "/sendmail",
    # Index patterns
    "/contact/", "/inquiry/", "/form/",
]

# Form field selection rules - ENHANCED with more options
INQUIRY_TYPE_PREFERENCE = [
    "その他", "other", "Others", "その他のお問い合わせ", "一般的なお問い合わせ", 
    "その他（自由記入）", "その他お問い合わせ", "その他のご質問", "その他ご質問",
    "一般", "general", "General", "お問い合わせ", "問い合わせ",
    "ご質問", "質問", "サービスについて", "製品について", "情報",
]
CONTACT_METHOD_PREFERENCE = [
    "メール", "メールで回答希望", "メールで連絡希望", "email", "e-mail", "Eメール", 
    "メールでの回答", "メールにて", "メールで", "Emailで", "電子メール",
    "メールアドレスへ", "メールで返信", "メール希望",
]
SOURCE_PREFERENCE = [
    "検索エンジン", "検索", "Google", "google", "search engine", "インターネット検索", 
    "Web検索", "ホームページ", "ウェブ検索", "ネット検索", "Yahoo", "Bing",
    "インターネット", "ウェブサイト", "HP", "その他", "other",
]

# Button text patterns - ENHANCED with more comprehensive patterns
SUBMIT_BUTTON_KEYWORDS = [
    # Japanese submit patterns
    "送信", "送信する", "送信します", "送る", "送信完了",
    "送信内容を確認のうえ送信", "この内容で送信", "上記内容で送信",
    "入力内容を送信", "フォームを送信", "メールを送信",
    # English submit patterns
    "Submit", "submit", "SUBMIT", "Send", "send", "SEND",
    "送信ボタン", "Submit Form", "Send Message",
    # Additional patterns
    "完了", "申し込む", "申込む", "申込", "登録",
    # More Japanese patterns
    "送る", "送付", "送付する", "メール送信", "問い合わせる",
    "お問い合わせを送信", "内容を送信", "フォーム送信",
    "上記の内容で送信", "この内容で送る", "入力内容で送信",
    # Button variations
    "送信 ▶", "送信▶", "▶送信", "→送信", "送信→",
    "送信 >", "> 送信", ">> 送信",
]

CONFIRM_BUTTON_KEYWORDS = [
    # Japanese confirm patterns
    "確認", "確認する", "入力内容の確認", "内容を確認", "確認画面へ",
    "次へ", "次に進む", "次のステップへ", "次へ進む",
    "入力内容を確認", "確認画面に進む", "確認ページへ",
    # English confirm patterns
    "confirm", "Confirm", "CONFIRM", "Confirmation",
    "next", "Next", "NEXT", "proceed", "Proceed", "continue", "Continue",
    # Additional patterns
    "進む", "先へ進む", "入力確認", "内容確認",
    # More Japanese patterns
    "確認へ", "確認画面", "内容の確認", "入力内容確認",
    "次のページへ", "次ページへ", "次画面へ",
    "確認する ▶", "確認▶", "▶確認", "→確認", "確認→",
    "次へ ▶", "次へ▶", "▶次へ", "→次へ", "次へ→",
]

BACK_BUTTON_KEYWORDS = ["戻る", "戻るボタン", "前へ戻る", "back", "Back", "返回", "前に戻る", "修正する"]

# Privacy/Agreement checkbox keywords - ENHANCED
PRIVACY_KEYWORDS = [
    # Japanese patterns
    "同意", "プライバシー", "規約", "利用規約", "個人情報", "承諾", "了承",
    "確認", "同意します", "理解しました", "必須", "チェック",
    "個人情報保護", "プライバシーポリシー", "個人情報の取り扱い",
    "上記に同意", "内容に同意", "規約に同意", "ポリシーに同意",
    "同意する", "承諾する", "了承する", "確認しました",
    # English patterns
    "privacy", "agree", "acceptance", "consent", "terms", "policy",
    "agree to", "accept", "I agree", "I accept",
    # Additional patterns
    "約款", "ポリシー", "取扱い", "取り扱い",
]

# CAPTCHA detection keywords
CAPTCHA_KEYWORDS = [
    "recaptcha", "captcha", "CAPTCHA", "reCAPTCHA",
    "g-recaptcha", "h-captcha", "hcaptcha", "turnstile",
    "私はロボットではありません", "I'm not a robot",
]

# Timeout settings (seconds)
PAGE_LOAD_TIMEOUT = 90  # Increased from 60 to handle slow-loading pages
ELEMENT_WAIT_TIMEOUT = 15  # Increased from 10 for dynamic content
FORM_SUBMIT_TIMEOUT = 20  # Increased from 15 for slow form processing

# Inquiry page search limits (prevent unbounded / effectively infinite search)
MAX_DIRECT_INQUIRY_URL_ATTEMPTS = 15  # Max direct URL patterns to try (e.g. /contact, /inquiry)
MAX_INQUIRY_LINK_ATTEMPTS = 15  # Max links to try when following contact links from a page

# Retry settings
MAX_RETRIES = 1  # Allow 1 retry for better success rate

# Default parallel execution
DEFAULT_PARALLEL_COUNT = 1
MAX_PARALLEL_COUNT = 8

# CSV output format
CSV_DATETIME_FORMAT = "%Y%m%d%H%M%S"
CSV_COLUMNS = ["対象URL", "結果", "理由", "お問い合わせURL", "タイムスタンプ", "使用メッセージ"]

# Result types
RESULT_SUCCESS = "成功"
RESULT_FAILED = "失敗"
RESULT_SKIPPED = "スキップ"

# Failure reasons
REASON_INQUIRY_NOT_FOUND = "お問い合わせページが見つかりませんでした"
REASON_INQUIRY_EXPLORATION_LOGGED = "お問い合わせページが見つかりませんでした（探索ログあり）"
REASON_CAPTCHA_DETECTED = "CAPTCHAが検出されました"
REASON_VALIDATION_ERROR = "バリデーションエラー"
REASON_CHARACTER_LIMIT = "文字数制限を超えました"
REASON_URL_REJECTED = "URL入力が拒否されました（URL記載不可）"
REASON_NO_SONOTA = "必須ドロップダウンに「その他」がありません"
REASON_NG_PHRASE = "NGフレーズが検出されました"
REASON_CONFIRMATION_FAILED = "確認フローに失敗しました"
REASON_ENVIRONMENT_CHROME_FAILED = "Chrome起動に失敗しました（環境要因）"
REASON_ENVIRONMENT_NETWORK_FAILED = "ネットワーク取得に失敗しました（環境要因）"
REASON_HTTP_BLOCKED = "サイトからのアクセスがブロックされました（403/429）"
REASON_UNKNOWN_ERROR = "不明なエラー"
REASON_STOPPED_BY_USER = "ユーザーによって停止されました"
REASON_SKIPPED_BY_USER = "ユーザーによってスキップされました"
REASON_DUPLICATE_URL = "重複URL（既に処理済み）"
REASON_REQUIRED_FIELDS_MISSING = "必須フィールドが入力できませんでした"

# Field name patterns for auto-detection - ENHANCED with more comprehensive patterns
FIELD_PATTERNS = {
    "company_name": [
        "会社名", "企業名", "社名", "法人名", "団体名", "組織名",
        "company", "organization", "organisation", "corp", "firm",
        "貴社名", "御社名", "会社・団体名",
    ],
    "department": [
        "部署", "部門", "所属", "課", "グループ",
        "department", "division", "section", "unit",
        "部署名", "所属部署",
    ],
    # Combined name field (姓・名 together) - PRIORITY
    "full_name": [
        "担当者氏名", "氏名", "お名前", "名前", "ご担当者名", "担当者名",
        "姓名", "姓・名", "氏名（姓・名）", "フルネーム",
        "name", "fullname", "full_name", "your name", "contact name",
        "ご氏名", "お名前（フルネーム）", "代表者名",
    ],
    # Separate name fields (for backward compatibility)
    "last_name": [
        "姓", "名字", "苗字", "氏",
        "lastname", "last_name", "family name", "surname",
        "お名前（姓）", "氏名（姓）",
    ],
    "first_name": [
        "名", "下の名前",
        "firstname", "first_name", "given name",
        "お名前（名）", "氏名（名）",
    ],
    # Combined kana field (セイ・メイ together) - PRIORITY
    "full_name_kana": [
        "フリガナ", "ふりがな", "カナ", "かな",
        "フリガナ（セイ・メイ）", "フリガナ（全角）", "セイメイ",
        "kana", "fullname_kana", "full_name_kana",
        "お名前（フリガナ）", "氏名（フリガナ）", "ヨミガナ", "読み仮名",
    ],
    # Separate kana fields (for backward compatibility)
    "last_name_kana": [
        "姓（カナ）", "セイ", "せい", "フリガナ（姓）", "姓フリガナ",
        "kana_last", "lastname_kana",
    ],
    "first_name_kana": [
        "名（カナ）", "メイ", "めい", "フリガナ（名）", "名フリガナ",
        "kana_first", "firstname_kana",
    ],
    "email": [
        "メール", "メールアドレス", "Eメール", "e-mail", "E-mail",
        "email", "mail", "mailaddress", "mail_address",
        "ご連絡先メール", "連絡先メールアドレス", "PCメールアドレス",
    ],
    "phone": [
        "電話", "電話番号", "TEL", "tel", "連絡先電話番号",
        "phone", "telephone", "phone number", "contact number",
        "お電話番号", "ご連絡先電話番号", "携帯電話", "携帯番号",
    ],
    "url": [
        "url", "URL", "ホームページ", "サイト", "ウェブサイト",
        "website", "web", "homepage", "site",
        "会社URL", "貴社URL", "御社URL", "WebサイトURL",
    ],
    "postal_code": [
        "郵便番号", "〒", "ポスタルコード",
        "postal", "zip", "zipcode", "zip_code", "postcode",
        "郵便", "郵便番号（ハイフンなし）",
    ],
    "prefecture": [
        "都道府県", "県", "都", "府", "道",
        "prefecture", "state", "region",
        "お住まいの都道府県", "所在地（都道府県）",
    ],
    "city": [
        "市区町村", "市", "区", "町", "村", "郡",
        "city", "municipality",
        "市区町村名", "所在地（市区町村）",
    ],
    "address": [
        "住所", "所在地", "番地", "丁目", "ビル名", "建物名",
        "address", "street", "location",
        "ご住所", "会社住所", "詳細住所", "番地以降",
    ],
    "subject": [
        "件名", "タイトル", "表題", "題名",
        "subject", "title", "topic",
        "お問い合わせ件名", "メール件名",
    ],
    "message": [
        "本文", "内容", "お問い合わせ内容", "メッセージ", "詳細",
        "message", "inquiry", "content", "body", "description",
        "ご質問内容", "ご相談内容", "お問合せ内容", "備考",
    ],
    "inquiry_type": [
        "お問い合わせ種類", "種別", "目的", "用件", "カテゴリ",
        "type", "category", "inquiry type",
        "問い合わせ内容", "お問い合わせの種類", "ご用件",
    ],
    "contact_method": [
        "連絡方法", "希望連絡方法", "回答方法", "返信方法",
        "contact method", "preferred contact",
        "ご希望の連絡方法", "連絡希望方法",
    ],
    "source": [
        "どこで知りましたか", "知ったきっかけ", "情報源", "きっかけ",
        "how did you", "source", "referral",
        "当社を知ったきっかけ", "弊社を知ったきっかけ",
    ],
}

# Company tag for message replacement
COMPANY_TAG = "【company】"

# Required field validation - fields that MUST be filled for successful submission
CRITICAL_REQUIRED_FIELDS = ["email"]  # At minimum, email is almost always required
STANDARD_REQUIRED_FIELDS = ["company_name", "full_name", "email", "message"]

# Character limits for common fields (to avoid validation errors)
DEFAULT_MESSAGE_MAX_LENGTH = 2000
DEFAULT_FIELD_MAX_LENGTH = 100

# Success detection keywords - ENHANCED
SUCCESS_KEYWORDS = [
    # Japanese
    "送信完了", "送信しました", "ありがとうございました", "ありがとうございます",
    "受け付けました", "受付完了", "お問い合わせを受け付けました",
    "送信が完了しました", "正常に送信されました", "メールを送信しました",
    "お問い合わせありがとうございます", "お問合せありがとうございます",
    # English
    "thank you", "thanks", "success", "completed", "submitted",
    "successfully sent", "message sent", "form submitted",
    "we have received", "your inquiry has been",
    # Additional Japanese patterns
    "お問い合わせいただき", "お問合せいただき", "ご連絡いただき",
    "受付いたしました", "承りました", "完了いたしました",
    "送信されました", "送付されました", "届きました",
    "確認メール", "自動返信", "返信メール",
    "担当者より", "折り返し", "ご連絡", "ご返信",
    "数日以内", "営業日以内", "お待ちください",
    # More success indicators
    "完了画面", "送信完了画面", "サンキューページ",
    "thank-you", "thankyou", "complete",
]

# Validation error detection keywords
VALIDATION_ERROR_KEYWORDS = [
    # Japanese
    "入力してください", "必須項目", "エラー", "正しく入力",
    "入力内容に誤り", "入力エラー", "未入力", "必須です",
    "形式が正しくありません", "文字数が超えています",
    # English
    "required", "error", "invalid", "please enter", "must be",
    "cannot be blank", "is required", "please fill",
]
