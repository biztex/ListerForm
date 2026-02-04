# Form Data Examples

This document provides complete examples of form data for ListersForm.

---

## 📋 Complete Example Form Data

### Required Fields (必須項目)

| Field | Example Value | Notes |
|-------|---------------|-------|
| **Company Name** | `株式会社サンプル` | 会社名 - Required |
| **Email** | `contact@sample.co.jp` | メールアドレス - Required |
| **Message** | See below | 問い合わせメッセージ - Required |

### Optional Fields (任意項目)

| Field | Example Value | Notes |
|-------|---------------|-------|
| **Department** | `営業部` | 部署名 |
| **担当者氏名（姓・名）** | `山田 太郎` | Combined name (姓・名 together) |
| **フリガナ（セイ・メイ）** | `ヤマダ タロウ` | Combined kana (セイ・メイ together) |
| **Phone** | `03-1234-5678` | 電話番号 |
| **Company URL** | `https://www.sample.co.jp` | 会社のホームページ |
| **Postal Code** | `100-0001` | 郵便番号 |
| **Prefecture** | `東京都` | 都道府県 |
| **City** | `千代田区` | 市区町村 |
| **Address** | `千代田1-1-1` | 住所の詳細 |
| **Subject** | `お問い合わせ` | 件名 |

---

## 💬 Message Template Examples

### Example 1: Simple Business Inquiry

```
お世話になります。

【company】の山田と申します。
貴社のサービスについてお問い合わせさせていただきます。

詳細な資料をご送付いただけますでしょうか。

よろしくお願いいたします。
```

**Result with CSV Column B = "株式会社Example":**
```
お世話になります。

株式会社Exampleの山田と申します。
貴社のサービスについてお問い合わせさせていただきます。

詳細な資料をご送付いただけますでしょうか。

よろしくお願いいたします。
```

---

### Example 2: Partnership Inquiry

```
お世話になります。

【company】の山田と申します。
貴社との業務提携の可能性についてお問い合わせさせていただきます。

ご都合の良い日時に打ち合わせの機会をいただけますでしょうか。

よろしくお願いいたします。
```

---

### Example 3: Product Information Request

```
お世話になります。

【company】の山田と申します。
貴社の製品について詳細をお聞かせいただきたく、お問い合わせいたします。

カタログや見積もりをご送付いただけますでしょうか。

よろしくお願いいたします。
```

---

### Example 4: Service Inquiry

```
お世話になります。

【company】の山田と申します。
貴社のサービスに興味があり、お問い合わせさせていただきました。

サービス内容や料金について、詳細を教えていただけますでしょうか。

よろしくお願いいたします。
```

---

## 📝 Complete Form Data Example

### Example Configuration

**Company Information:**
- Company Name: `株式会社サンプル`
- Department: `営業部`
- 担当者氏名: `山田 太郎`
- フリガナ: `ヤマダ タロウ`
- Email: `contact@sample.co.jp`
- Phone: `03-1234-5678`
- Company URL: `https://www.sample.co.jp`
- Postal Code: `100-0001`
- Prefecture: `東京都`
- City: `千代田区`
- Address: `千代田1-1-1`
- Subject: `お問い合わせ`

**Message Template:**
```
お世話になります。

【company】の山田と申します。
貴社のサービスについてお問い合わせさせていただきます。

詳細な資料をご送付いただけますでしょうか。

よろしくお願いいたします。
```

---

## 🎯 CSV Target File Example

**File: `targets.csv`**

```csv
https://example.com,株式会社Example
https://example2.com,
https://example3.com,サンプル商事株式会社
```

**Column A**: Target URL (required)
**Column B**: Custom company name (optional - replaces 【company】 tag)

---

## 📊 How Data is Used

### Scenario 1: Form Has Combined Name Field

**Form Field**: `担当者氏名（姓・名）`

**Your Data**: `full_name = "山田 太郎"`

**Result**: ✅ Field filled with "山田 太郎"

---

### Scenario 2: Form Has Separate Name Fields

**Form Fields**: `姓` and `名`

**Your Data**: `full_name = "山田 太郎"`

**Result**: ✅ Auto-splits to:
- `姓` = "山田"
- `名` = "太郎"

---

### Scenario 3: Message with Company Tag

**CSV Row**: `https://example.com,株式会社Example`

**Message Template**: `【company】の山田と申します。`

**Result**: `株式会社Exampleの山田と申します。`

---

## ✅ Best Practices

### 1. Keep Messages Professional
✅ **Good:**
```
お世話になります。
【company】の山田と申します。
貴社のサービスについてお問い合わせさせていただきます。
```

❌ **Avoid:**
```
急いでいます！すぐに返信してください！
営業の電話をください！
```

### 2. Use Appropriate Length
- **Recommended**: 200-500 characters
- **Maximum**: 10,000 characters (system limit)
- **Too Short**: May seem incomplete
- **Too Long**: May be truncated by forms

### 3. Include 【company】Tag
- Use `【company】` in your message template
- Fill Column B in CSV for per-site customization
- Leave Column B empty to keep tag unchanged

### 4. Complete Required Fields
- **Company Name**: Always required
- **Email**: Always required
- **Message**: Always required
- Other fields: Optional but recommended

---

## 🔄 Data Flow Example

```
1. User enters in GUI:
   - Company Name: "株式会社サンプル"
   - Email: "contact@sample.co.jp"
   - 担当者氏名: "山田 太郎"
   - Message: "【company】の山田と申します。"

2. CSV file loaded:
   - Row 1: https://example.com,株式会社Example

3. System processes:
   - Finds inquiry page
   - Detects form fields
   - Identifies: company_name, email, full_name, message
   - Fills:
     * company_name → "株式会社サンプル"
     * email → "contact@sample.co.jp"
     * full_name → "山田 太郎"
     * message → "株式会社Exampleの山田と申します。" (【company】 replaced)

4. Submits form
```

---

## 📁 Sample Files

- **`sample_form_data.csv`**: CSV format with all fields
- **`sample_form_data_example.txt`**: Text format with examples
- **`sample_complete_example.csv`**: Sample target URLs

---

## 💡 Tips

1. **Test First**: Start with 1-2 URLs to verify data format
2. **Check Logs**: Review `listerform.log` to see what fields were detected
3. **Refine Message**: Adjust message based on success rate
4. **Use Company Tag**: Makes messages more personalized
5. **Keep It Simple**: Don't overcomplicate the message

---

**Use these examples as templates for your own form data!** 📝
