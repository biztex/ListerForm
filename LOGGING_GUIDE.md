# Detailed Logging Guide

## Overview

The system now includes comprehensive step-by-step logging for all operations. This allows you to track exactly where errors occur during execution.

## Log File Location

All logs are written to: **`listerform.log`**

## Log Format

Logs use prefixes to identify the operation:
- `[NAVIGATE]` - URL navigation
- `[FIND_INQUIRY]` - Contact page discovery
- `[FIND_LINKS]` - Link searching
- `[FILL_FORM]` - Form filling
- `[FILL_INPUT]` - Individual field filling
- `[SELECT_DROPDOWN]` - Dropdown selection
- `[CLICK]` - Button/element clicking
- `[FIND_BUTTON]` - Button searching
- `[SUBMIT_FORM]` - Form submission
- `[PROCESS_TARGET]` - Overall target processing

## Log Levels

- **INFO**: Important operations and progress
- **DEBUG**: Detailed step-by-step information
- **WARNING**: Non-critical issues
- **ERROR**: Failures and errors

## Example Log Output

### Complete Processing Flow

```
2024-01-18 10:30:45 - automation_engine - INFO - [PROCESS_TARGET] ========== Starting processing for: https://example.com ==========
2024-01-18 10:30:45 - automation_engine - INFO - [PROCESS_TARGET] Step 1/6: Initializing Chrome (headless=False)
2024-01-18 10:30:46 - chrome_controller - INFO - Chrome driver initialized successfully
2024-01-18 10:30:46 - automation_engine - INFO - [PROCESS_TARGET] Chrome initialized successfully

2024-01-18 10:30:46 - automation_engine - INFO - [PROCESS_TARGET] Step 2/6: Finding inquiry page (direct_mode=False)
2024-01-18 10:30:46 - form_detector - INFO - [FIND_INQUIRY] Starting inquiry page search for: https://example.com
2024-01-18 10:30:46 - form_detector - INFO - [FIND_INQUIRY] Direct mode: False
2024-01-18 10:30:46 - form_detector - INFO - [FIND_INQUIRY] Step 1: Navigating to start URL: https://example.com
2024-01-18 10:30:46 - chrome_controller - INFO - [NAVIGATE] Loading URL: https://example.com
2024-01-18 10:30:46 - chrome_controller - INFO - [NAVIGATE] Page load initiated, waiting 2 seconds...
2024-01-18 10:30:48 - chrome_controller - INFO - [NAVIGATE] Successfully loaded. Current URL: https://example.com
2024-01-18 10:30:48 - form_detector - INFO - [FIND_INQUIRY] Step 2: Checking if current URL is already inquiry page
2024-01-18 10:30:48 - form_detector - DEBUG - [FIND_INQUIRY] Current URL: https://example.com
2024-01-18 10:30:48 - form_detector - DEBUG - [FIND_INQUIRY] Current URL is not an inquiry page, searching for links...
2024-01-18 10:30:48 - form_detector - INFO - [FIND_INQUIRY] Step 3: Searching for contact/inquiry links on page
2024-01-18 10:30:48 - chrome_controller - INFO - [FIND_LINKS] Searching for links with keywords: ['お問い合わせ', 'お問合せ', '問い合わせ']... (showing first 3)
2024-01-18 10:30:48 - chrome_controller - INFO - [FIND_LINKS] Found 25 total links on page
2024-01-18 10:30:48 - chrome_controller - INFO - [FIND_LINKS] Match found: 'お問い合わせ' -> /contact
2024-01-18 10:30:48 - chrome_controller - INFO - [FIND_LINKS] Total matching links found: 1
2024-01-18 10:30:48 - form_detector - INFO - [FIND_INQUIRY] Step 4: Found 1 matching link(s), trying first match
2024-01-18 10:30:48 - form_detector - INFO - [FIND_INQUIRY] Attempting to navigate to: /contact (found via link text: 'お問い合わせ')
2024-01-18 10:30:48 - chrome_controller - INFO - [NAVIGATE] Loading URL: /contact
2024-01-18 10:30:50 - chrome_controller - INFO - [NAVIGATE] Successfully loaded. Current URL: https://example.com/contact
2024-01-18 10:30:50 - form_detector - INFO - [FIND_INQUIRY] Successfully navigated to inquiry page: /contact

2024-01-18 10:30:50 - automation_engine - INFO - [PROCESS_TARGET] Step 5/6: Filling form
2024-01-18 10:30:50 - form_detector - INFO - [FILL_FORM] Starting form filling process
2024-01-18 10:30:50 - form_detector - INFO - [FILL_FORM] Found 8 form elements on page
2024-01-18 10:30:50 - form_detector - INFO - [FILL_FORM] Processing 8 elements...
2024-01-18 10:30:50 - form_detector - INFO - [FILL_FORM] Element 1: Identified as 'company_name'
2024-01-18 10:30:50 - form_detector - INFO - [FILL_FORM] Element 1: Filling text input/textarea for 'company_name'
2024-01-18 10:30:50 - chrome_controller - INFO - [FILL_INPUT] Filling field 'company' with value: 株式会社Example...
2024-01-18 10:30:50 - form_detector - INFO - [FILL_FORM] Element 1: Required field 'company_name' filled
2024-01-18 10:30:50 - form_detector - INFO - [FILL_FORM] Element 2: Identified as 'email'
2024-01-18 10:30:50 - chrome_controller - INFO - [FILL_INPUT] Filling field 'email' with value: contact@example.com...
2024-01-18 10:30:50 - form_detector - INFO - [FILL_FORM] Element 2: Required field 'email' filled
2024-01-18 10:30:51 - form_detector - INFO - [FILL_FORM] Element 3: Identified as 'inquiry_type'
2024-01-18 10:30:51 - form_detector - INFO - [FILL_FORM] Element 3: Special handling for inquiry_type dropdown
2024-01-18 10:30:51 - chrome_controller - INFO - [SELECT_DROPDOWN] Selecting from dropdown 'inquiry_type' with preferences: ['その他', 'other', 'Others']
2024-01-18 10:30:51 - chrome_controller - INFO - [SELECT_DROPDOWN] Found match: 'その他' in 'その他（その他のお問い合わせ）'
2024-01-18 10:30:51 - chrome_controller - INFO - [SELECT_DROPDOWN] Successfully selected: その他（その他のお問い合わせ）
2024-01-18 10:30:51 - form_detector - INFO - [FILL_FORM] Element 4: Identified as 'message'
2024-01-18 10:30:51 - chrome_controller - INFO - [FILL_INPUT] Filling field 'message' with value: お世話になります。...
2024-01-18 10:30:51 - form_detector - INFO - [FILL_FORM] Element 4: Required field 'message' filled
2024-01-18 10:30:51 - form_detector - INFO - [FILL_FORM] Completed: Filled 4 form fields
2024-01-18 10:30:51 - form_detector - INFO - [FILL_FORM] Form filling successful: 4 fields filled

2024-01-18 10:30:51 - automation_engine - INFO - [PROCESS_TARGET] Step 6/6: Submitting form
2024-01-18 10:30:51 - form_detector - INFO - [SUBMIT_FORM] Starting form submission process (max 5 steps)
2024-01-18 10:30:51 - form_detector - INFO - [SUBMIT_FORM] Step 1/5: Processing...
2024-01-18 10:30:51 - form_detector - DEBUG - [SUBMIT_FORM] Step 1: Checking for CAPTCHA...
2024-01-18 10:30:51 - form_detector - DEBUG - [SUBMIT_FORM] Step 1: No CAPTCHA detected
2024-01-18 10:30:51 - form_detector - DEBUG - [SUBMIT_FORM] Step 1: Checking for validation errors...
2024-01-18 10:30:51 - form_detector - DEBUG - [SUBMIT_FORM] Step 1: No validation errors
2024-01-18 10:30:51 - form_detector - INFO - [SUBMIT_FORM] Step 1: Searching for submit button...
2024-01-18 10:30:51 - chrome_controller - INFO - [FIND_BUTTON] Searching for button with keywords: ['送信', 'Submit', 'submit', 'SUBMIT', '送る', 'Send', 'send']
2024-01-18 10:30:51 - chrome_controller - DEBUG - [FIND_BUTTON] Found 2 <button> elements
2024-01-18 10:30:51 - chrome_controller - INFO - [FIND_BUTTON] Found match in <button>: '送信'
2024-01-18 10:30:51 - form_detector - INFO - [SUBMIT_FORM] Step 1: Submit button found! Clicking...
2024-01-18 10:30:51 - chrome_controller - INFO - [CLICK] Attempting to click element: '送信'
2024-01-18 10:30:51 - chrome_controller - DEBUG - [CLICK] Scrolling element into view...
2024-01-18 10:30:52 - chrome_controller - DEBUG - [CLICK] Clicking element...
2024-01-18 10:30:52 - chrome_controller - INFO - [CLICK] Successfully clicked: '送信'
2024-01-18 10:30:52 - chrome_controller - DEBUG - [CLICK] Waiting 2 seconds for page response...
2024-01-18 10:30:54 - form_detector - INFO - [SUBMIT_FORM] Step 1: Waiting 3 seconds after submit click...
2024-01-18 10:30:57 - form_detector - INFO - [SUBMIT_FORM] Step 1: Checking for success page...
2024-01-18 10:30:57 - form_detector - INFO - [SUBMIT_FORM] Step 1: Success page detected! Submission successful!
2024-01-18 10:30:57 - automation_engine - INFO - [PROCESS_TARGET] Form submission successful! (Submitted successfully in 1 steps)
2024-01-18 10:30:57 - automation_engine - INFO - [PROCESS_TARGET] ========== Completed processing for: https://example.com ==========
```

## How to Use Logs for Debugging

### 1. Find Where Errors Occur

Search for `ERROR` in the log file:
```bash
# Windows PowerShell
Select-String -Path listerform.log -Pattern "ERROR"
```

### 2. Track a Specific URL

Search for the URL in the log:
```bash
Select-String -Path listerform.log -Pattern "https://example.com"
```

### 3. See All Steps for One Operation

Search for a specific prefix:
```bash
# See all form filling steps
Select-String -Path listerform.log -Pattern "\[FILL_FORM\]"

# See all navigation steps
Select-String -Path listerform.log -Pattern "\[NAVIGATE\]"

# See all submission steps
Select-String -Path listerform.log -Pattern "\[SUBMIT_FORM\]"
```

### 4. Find Failed Operations

Search for failure patterns:
```bash
# Find all failures
Select-String -Path listerform.log -Pattern "Failed|ERROR|✗"

# Find CAPTCHA detections
Select-String -Path listerform.log -Pattern "CAPTCHA detected"

# Find validation errors
Select-String -Path listerform.log -Pattern "Validation error"
```

## Log Entry Examples

### URL Loading
```
[NAVIGATE] Loading URL: https://example.com
[NAVIGATE] Page load initiated, waiting 2 seconds...
[NAVIGATE] Successfully loaded. Current URL: https://example.com
```

### Finding Contact Page
```
[FIND_INQUIRY] Starting inquiry page search for: https://example.com
[FIND_INQUIRY] Step 1: Navigating to start URL: https://example.com
[FIND_INQUIRY] Step 2: Checking if current URL is already inquiry page
[FIND_INQUIRY] Step 3: Searching for contact/inquiry links on page
[FIND_LINKS] Found 25 total links on page
[FIND_LINKS] Match found: 'お問い合わせ' -> /contact
[FIND_INQUIRY] Step 4: Found 1 matching link(s), trying first match
[FIND_INQUIRY] Successfully navigated to inquiry page: /contact
```

### Filling Form
```
[FILL_FORM] Starting form filling process
[FILL_FORM] Found 8 form elements on page
[FILL_FORM] Processing 8 elements...
[FILL_FORM] Element 1: Identified as 'company_name'
[FILL_INPUT] Filling field 'company' with value: 株式会社Example...
[FILL_FORM] Element 1: Required field 'company_name' filled
[FILL_FORM] Completed: Filled 4 form fields
```

### Submitting Form
```
[SUBMIT_FORM] Starting form submission process (max 5 steps)
[SUBMIT_FORM] Step 1/5: Processing...
[SUBMIT_FORM] Step 1: Searching for submit button...
[FIND_BUTTON] Found match in <button>: '送信'
[CLICK] Attempting to click element: '送信'
[CLICK] Successfully clicked: '送信'
[SUBMIT_FORM] Step 1: Success page detected! Submission successful!
```

## Tips for Debugging

1. **Start from the error**: Find the ERROR line, then read backwards to see what led to it
2. **Follow the prefixes**: Each operation has a prefix, making it easy to track
3. **Check step numbers**: Multi-step operations show step numbers (e.g., "Step 1/5")
4. **Look for element numbers**: Form filling shows which element is being processed (e.g., "Element 3/8")
5. **Watch for timeouts**: Navigation timeouts will show in [NAVIGATE] logs

## Log File Size

Logs can grow large over time. Consider:
- Archiving old logs periodically
- Clearing logs before large batches
- Using log rotation if needed

---

**With these detailed logs, you can now track exactly where any error occurs during execution!** 📝
