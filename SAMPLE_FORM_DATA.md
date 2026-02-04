# Sample Form Data - Quick Reference

## 📝 Complete Sample Form Data

Use this as a template when filling out the "Edit Form Data & Message" dialog.

---

## Required Fields (必須項目) *

### Company Name (会社名) *
```
株式会社サンプル
```

### Email (メールアドレス) *
```
contact@sample.co.jp
```

### Message Template (メッセージ) *
```
お世話になります。

【company】の山田と申します。
貴社のサービスについてお問い合わせさせていただきます。

詳細な資料をご送付いただけますでしょうか。

よろしくお願いいたします。
```

---

## Optional Fields (任意項目)

### Department (部署)
```
営業部
```

### 担当者氏名（姓・名）
```
山田 太郎
```
**Note**: Enter full name (姓・名 together) in one field

### フリガナ（セイ・メイ）
```
ヤマダ タロウ
```
**Note**: Enter full kana (セイ・メイ together) in one field

### Phone (電話番号)
```
03-1234-5678
```

### Company URL (会社URL)
```
https://www.sample.co.jp
```

### Postal Code (郵便番号)
```
100-0001
```

### Prefecture (都道府県)
```
東京都
```

### City (市区町村)
```
千代田区
```

### Address (住所)
```
千代田1-1-1
```

### Subject (件名)
```
お問い合わせ
```

---

## 📋 Visual Example (GUI Layout)

```
┌─────────────────────────────────────────────────────┐
│  Edit Form Data & Message                          │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Company Information                               │
│                                                     │
│  Company Name *        [株式会社サンプル        ]  │
│  Department            [営業部                  ]  │
│  担当者氏名（姓・名）   [山田 太郎              ]  │
│  フリガナ（セイ・メイ） [ヤマダ タロウ          ]  │
│  Email *              [contact@sample.co.jp    ]  │
│  Phone                 [03-1234-5678           ]  │
│  Company URL           [https://www.sample.co.jp]  │
│  Postal Code           [100-0001                ]  │
│  Prefecture            [東京都                  ]  │
│  City                  [千代田区                ]  │
│  Address               [千代田1-1-1             ]  │
│  Subject               [お問い合わせ            ]  │
│                                                     │
│  Common Message Template                           │
│                                                     │
│  ┌─────────────────────────────────────────────┐ │
│  │ お世話になります。                           │ │
│  │                                             │ │
│  │ 【company】の山田と申します。               │ │
│  │ 貴社のサービスについてお問い合わせさせて   │ │
│  │ いただきます。                             │ │
│  │                                             │ │
│  │ 詳細な資料をご送付いただけますでしょうか。 │ │
│  │                                             │ │
│  │ よろしくお願いいたします。                 │ │
│  └─────────────────────────────────────────────┘ │
│                                                     │
│  [Save]  [Cancel]                                  │
└─────────────────────────────────────────────────────┘
```

---

## 🎯 Quick Copy-Paste Template

Copy this into the GUI fields:

**Company Name**: `株式会社サンプル`

**Email**: `contact@sample.co.jp`

**担当者氏名（姓・名）**: `山田 太郎`

**フリガナ（セイ・メイ）**: `ヤマダ タロウ`

**Message**:
```
お世話になります。

【company】の山田と申します。
貴社のサービスについてお問い合わせさせていただきます。

詳細な資料をご送付いただけますでしょうか。

よろしくお願いいたします。
```

---

## 📊 CSV Target File Example

**File**: `targets.csv`

```csv
https://example.com,株式会社Example
https://example2.com,
https://example3.com,サンプル商事株式会社
```

**Column A**: Target URL
**Column B**: Custom company name (replaces 【company】 tag)

---

## 💡 Message Template Variations

### Short Version
```
お世話になります。
【company】の山田と申します。
貴社のサービスについてお問い合わせいたします。
よろしくお願いいたします。
```

### Detailed Version
```
お世話になります。

【company】の山田と申します。
この度は、貴社のサービスについてお問い合わせさせていただきます。

つきましては、以下の点についてご教示いただけますでしょうか。
・サービス内容の詳細
・料金体系
・導入事例

ご多忙のところ恐縮ですが、ご返信いただけますと幸いです。

よろしくお願いいたします。
```

### Partnership Inquiry
```
お世話になります。

【company】の山田と申します。
貴社との業務提携の可能性についてお問い合わせさせていただきます。

ご都合の良い日時に打ち合わせの機会をいただけますでしょうか。

よろしくお願いいたします。
```

---

## ✅ Validation Checklist

Before starting automation, verify:

- [ ] Company Name is filled
- [ ] Email is filled and valid format
- [ ] Message template is filled
- [ ] 【company】tag is used in message (if you want per-site customization)
- [ ] 担当者氏名 is in combined format (姓・名 together)
- [ ] フリガナ is in combined format (セイ・メイ together)
- [ ] All data looks professional and appropriate

---

## 🔄 How It Works

1. **Enter data in GUI** → Saved to form_data
2. **Load CSV** → Contains URLs and optional company names
3. **System processes each URL**:
   - Finds inquiry page
   - Detects form fields
   - Matches fields to your data
   - Fills form automatically
   - Replaces 【company】tag if CSV Column B has value
   - Submits form

---

**Use this sample data to get started quickly!** 🚀
