# Combined Name Fields Implementation

## Overview

The system now supports **combined name fields** instead of requiring separate first/last name fields. This matches common Japanese form patterns where names are entered as single fields.

## Changes Made

### 1. Field Patterns Updated (`config.py`)

Added new field patterns for combined names:

- **`full_name`**: 担当者氏名（姓・名）
  - Patterns: "担当者氏名", "氏名", "お名前", "名前", "name", "姓名", "姓・名", "氏名（姓・名）"
  
- **`full_name_kana`**: フリガナ（セイ・メイ）
  - Patterns: "フリガナ", "フリガナ（セイ・メイ）", "フリガナ（全角）", "ふりがな", "カナ", "セイメイ"

**Note**: Separate fields (`last_name`, `first_name`, `last_name_kana`, `first_name_kana`) are still supported for backward compatibility.

### 2. Form Data Structure Updated (`automation_engine.py`)

Added new fields to form data:
```python
'full_name': '',      # Combined name (姓・名)
'full_name_kana': '', # Combined kana (セイ・メイ)
```

Separate fields remain for backward compatibility.

### 3. GUI Updated (`main_gui.py`)

The message editor now shows:
- **担当者氏名（姓・名）** - Single field for full name
- **フリガナ（セイ・メイ）** - Single field for full kana

Instead of separate Last Name / First Name fields.

### 4. Smart Field Matching (`form_detector.py`)

The system now intelligently handles both combined and separate fields:

#### When Form Has Combined Field, Data Has Combined Field:
✅ **Direct match** - Uses `full_name` value directly

#### When Form Has Combined Field, Data Has Separate Fields:
✅ **Auto-combine** - Combines `last_name + first_name` → `full_name`
- Example: `last_name="山田"` + `first_name="太郎"` → `full_name="山田 太郎"`

#### When Form Has Separate Fields, Data Has Combined Field:
✅ **Auto-split** - Splits `full_name` → `last_name` + `first_name`
- Example: `full_name="山田 太郎"` → `last_name="山田"` + `first_name="太郎"`

#### When Form Has Separate Fields, Data Has Separate Fields:
✅ **Direct match** - Uses separate values as before

#### Same Logic for Kana Fields:
- `full_name_kana` ↔ `last_name_kana` + `first_name_kana`

## Usage Examples

### Example 1: Combined Name Input

**In GUI:**
```
担当者氏名（姓・名）: 山田 太郎
フリガナ（セイ・メイ）: ヤマダ タロウ
```

**Form Detection:**
- If form has "担当者氏名" field → Uses "山田 太郎" directly ✅
- If form has separate "姓" and "名" fields → Splits to "山田" and "太郎" ✅

### Example 2: Separate Name Input (Backward Compatible)

**In GUI (if you enter in separate fields - though GUI now shows combined):**
```
Last Name: 山田
First Name: 太郎
```

**Form Detection:**
- If form has "担当者氏名" field → Combines to "山田 太郎" ✅
- If form has separate "姓" and "名" fields → Uses separately ✅

## Field Priority

The system checks fields in this priority order:

1. **Combined fields first**: `full_name`, `full_name_kana`
2. **Separate fields second**: `last_name`, `first_name`, `last_name_kana`, `first_name_kana`
3. **Other fields**: `company_name`, `email`, etc.

This ensures combined fields are matched before separate fields when both patterns exist.

## Benefits

✅ **Simpler Input**: Users enter name in one field instead of two
✅ **Better Matching**: Matches Japanese forms that use combined name fields
✅ **Backward Compatible**: Still works with separate fields if needed
✅ **Smart Conversion**: Automatically converts between combined/separate formats

## Technical Details

### Field Identification Priority

```python
priority_fields = ["full_name", "full_name_kana", "last_name", "first_name", 
                   "last_name_kana", "first_name_kana"]
```

The system checks these fields first before checking other field types.

### Auto-Combination Logic

```python
# If full_name field found but empty, combine separate fields
if field_type == "full_name" and not value:
    value = f"{last_name} {first_name}".strip()
```

### Auto-Splitting Logic

```python
# If separate field found but empty, extract from combined field
if field_type == "last_name" and not value:
    parts = full_name.split()
    value = parts[0]  # First part
```

## Migration Notes

**Existing configurations**: Will continue to work. The system will:
- Use `full_name` if provided
- Fall back to combining `last_name` + `first_name` if `full_name` is empty
- Use separate fields if form requires them

**New configurations**: Should use combined fields for simplicity.

---

**The system now supports both combined and separate name fields seamlessly!** ✅
