# Quick Setup: Local ChromeDriver

## 🚀 Fastest Method (3 Steps)

### Step 1: Run Setup Script

```powershell
# Activate virtual environment
.\.venv\Scripts\activate

# Run setup script
python setup_chromedriver.py
```

**That's it!** The script will:
- ✅ Download ChromeDriver automatically
- ✅ Place it in project folder
- ✅ Ready to use immediately

---

## 📥 Manual Method (If Script Fails)

### Step 1: Check Chrome Version

Open Chrome → Settings → About Chrome
Note the version (e.g., `143.0.7499.192`)

### Step 2: Download ChromeDriver

1. Go to: https://googlechromelabs.github.io/chrome-for-testing/
2. Find your Chrome version
3. Download: `chromedriver-win64.zip`
4. Extract `chromedriver.exe`

### Step 3: Place in Project Folder

Copy `chromedriver.exe` to:
```
E:\work\task\work25(listerform)\ListersForm\ListersForm\ListerForm\chromedriver.exe
```

---

## ✅ Verify It Works

**Start the application** and check logs:

**With local driver:**
```
[CHROME_INIT] Found local ChromeDriver: chromedriver.exe
[CHROME_INIT] Starting Chrome with driver: chromedriver.exe
```

**Without local driver (fallback):**
```
[CHROME_INIT] Local ChromeDriver not found, using webdriver-manager...
[WDM] Downloading ChromeDriver...
```

---

## 🎯 Benefits

- ⚡ **5-10x faster startup** (no download wait)
- 🔒 **More reliable** (no network dependency)
- 📴 **Works offline** (no internet needed)
- 🎯 **Version control** (use specific version)

---

**Recommended: Use local ChromeDriver for production!** ✅
