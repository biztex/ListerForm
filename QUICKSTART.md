# ListersForm - Quick Start Guide

## 🚀 Installation (First Time Only)

### 1. Install Python
- Download Python 3.8+ from [python.org](https://www.python.org/downloads/)
- **Important**: Check "Add Python to PATH" during installation

### 2. Run Installation Script
```powershell
# Double-click or run in terminal:
install.bat
```

This will:
- Create virtual environment
- Install all dependencies
- Check for Chrome

### 3. Install Google Chrome (if not installed)
- Download from [google.com/chrome](https://www.google.com/chrome/)

## 📋 Quick Start (5 Minutes)

### Step 1: Prepare Your CSV File

Create a CSV file with your target URLs:

```csv
https://example.com/,株式会社Example
https://sample-company.co.jp/,
https://another-site.com/,サンプル商事
```

- **Column A**: Target URL (required)
- **Column B**: Custom company name (optional)

Save as UTF-8 encoding.

### Step 2: Launch Application

Double-click `start.bat` or run:
```powershell
python main_gui.py
```

### Step 3: Load CSV

1. Click **"Load CSV"** in sidebar
2. Select your CSV file
3. Confirm number of URLs loaded

### Step 4: Configure Form Data

1. Click **"Edit Form Data & Message"**
2. Fill in at minimum:
   - Company Name *
   - Email *
3. Edit the message template (use 【company】 for dynamic replacement)
4. Click **"Save"**

### Step 5: Start Automation

1. Click **"Start"** button (green)
2. Watch real-time log for progress
3. View statistics in sidebar

### Step 6: Review Results

Results saved automatically to:
```
ツール実行結果_YYYYMMDDhhmmss.csv
```

## 🎯 Common Use Cases

### Case 1: Simple Inquiry Submission

**Goal**: Send inquiries to 100 companies

**Setup**:
1. Prepare CSV with 100 URLs
2. Write professional inquiry message
3. Fill company contact information
4. **Configuration**: Direct Mode OFF, Headless OFF, Parallel 1
5. Start and monitor

**Expected**: 
- Some success (sites with simple forms)
- Some failures (CAPTCHA, no inquiry page)
- Some skipped (NG phrases detected)

### Case 2: Direct URL Mode

**Goal**: Target URLs that ARE inquiry pages

**Setup**:
1. CSV with direct inquiry page URLs
2. Configure form data
3. **Configuration**: Direct Mode ON
4. Start

**Benefit**: Faster, no need to search for inquiry links

### Case 3: Headless Bulk Processing

**Goal**: Process large list overnight

**Setup**:
1. Large CSV file (500+ URLs)
2. Configure form data
3. **Configuration**: 
   - Headless Mode ON (faster)
   - Time Restriction: OFF or set allowed hours
   - Day Restriction: OFF
4. Start before leaving

**Benefit**: Runs faster in background, can run unattended

### Case 4: Business Hours Only

**Goal**: Only run during business hours

**Setup**:
1. Configure form data
2. **Configuration**:
   - Time Restriction: ON (Start: 09:00, End: 18:00)
   - Day Restriction: ON (Select Sat, Sun)
3. Start

**Behavior**: Automatically pauses outside allowed times

## ⚙️ Essential Settings Explained

### Direct Mode
- **OFF**: Tool searches for inquiry link on target page
- **ON**: Treats target URL as inquiry page directly
- **Use when**: You already have direct inquiry URLs

### Headless Mode
- **OFF**: Shows Chrome window (good for debugging)
- **ON**: Runs Chrome hidden (faster, good for bulk)
- **Use when**: You trust the configuration and want speed

### Duplicate Prevention
- **OFF**: Process all URLs
- **ON**: Skip URLs already successfully processed before
- **Use when**: Re-running with partially completed list

### Parallel Processing
- **1**: Sequential (safest, recommended)
- **2-8**: Multiple Chrome instances
- **Use when**: Large lists and powerful PC

## 📊 Understanding Results

### Success ✓
- Form found and submitted successfully
- Check "Inquiry URL" to see where it was submitted
- Message was delivered

### Failed ✗
- Check "Reason" column for details:
  - **Inquiry page not found**: No contact form on site
  - **CAPTCHA detected**: Site uses CAPTCHA (requires manual)
  - **Validation error**: Form rejected submission
  - **Required dropdown missing その他**: Form incompatible
  
### Skipped ⊘
- Site intentionally skipped:
  - **NG phrase detected**: Site prohibits sales contact
  - **Duplicate URL**: Already processed successfully

## 🔧 Troubleshooting

### "No form fields could be filled"
**Cause**: Form uses non-standard field names
**Solution**: 
- Check the form manually
- Site may need manual submission

### "CAPTCHA detected" on many sites
**Cause**: Sites use bot protection
**Solution**: 
- This is intentional (no bypass allowed)
- These sites require manual follow-up
- Export failed list and handle manually

### Chrome crashes frequently
**Cause**: System resources low
**Solution**:
- Reduce parallel count to 1
- Enable headless mode
- Close other applications

### CSV shows garbled Japanese
**Cause**: Encoding issue
**Solution**:
- Open in Excel
- Save As → CSV UTF-8 (BOM)
- Reload in tool

## 💡 Pro Tips

### 1. Test First
- Start with small CSV (5-10 URLs)
- Verify results before large batch
- Adjust message/settings based on results

### 2. Monitor Initial Runs
- Don't enable headless mode first time
- Watch what happens in Chrome
- Identify patterns in failures

### 3. Refine Your Message
- Keep professional and concise
- Avoid overly sales-y language
- Test different versions

### 4. Use Company Tag Wisely
```
【company】様

貴社のサービスについてお問い合わせです。
```

If CSV has custom names, they'll replace 【company】

### 5. Check NG Phrases
- Review sites that were skipped
- Respect their wishes
- Don't try to circumvent

### 6. Regular Cleanup
- Delete old log files occasionally
- Archive result CSVs by date
- Keep workspace organized

## 📈 Expected Success Rates

**Typical Results** (100 sites):
- ✓ Success: 20-40% (sites with standard forms)
- ✗ Failed: 30-50% (CAPTCHA, complex forms, validation)
- ⊘ Skipped: 10-30% (NG phrases, no inquiry page)

**Factors affecting success**:
- Site complexity
- Form standardization
- CAPTCHA usage
- NG phrase prevalence

## 🆘 Getting Help

### Check These First
1. **listerform.log** - Detailed error messages
2. **Output CSV** - Specific failure reasons
3. **README.md** - Full documentation
4. **This guide** - Common solutions

### Debug Mode
Run in non-headless mode and watch:
- Which fields get filled
- Where process fails
- Error messages in Chrome

### Manual Verification
For important sites:
1. Note the "Inquiry URL" from results
2. Visit manually
3. Verify if message was received
4. Follow up if needed

## ✅ Best Practices Checklist

Before starting large batch:

- [ ] Tested with 5-10 URLs first
- [ ] Message is professional and clear
- [ ] Company information is accurate
- [ ] Reviewed configuration settings
- [ ] Duplicate prevention enabled (if rerun)
- [ ] Time/day restrictions set (if needed)
- [ ] Sufficient time to monitor
- [ ] Chrome is updated to latest version

## 🎓 Learning Curve

**Day 1**: 
- Install and setup
- Run first 10 URLs
- Understand results

**Week 1**:
- Optimize message
- Configure settings
- Handle 100-200 URLs

**Month 1**:
- Master all features
- Efficient large batches
- Minimal supervision needed

## 📞 Support Workflow

```
Issue
  ↓
Check listerform.log
  ↓
Check README/QUICKSTART
  ↓
Try different settings
  ↓
Manual test problematic site
  ↓
Document findings
```

---

**Ready to start? Run `install.bat` then `start.bat`!**

Good luck with your form automation! 🚀
