# 🚀 ListersForm - START HERE

## Welcome to ListersForm!

This is a professional Windows-based form auto-submission tool built with Python.

---

## ⚡ Quick Start (3 Steps)

### 1️⃣ Install Dependencies
```powershell
# Double-click this file:
install.bat
```

### 2️⃣ Launch Application
```powershell
# Double-click this file:
start.bat
```

### 3️⃣ Load CSV & Configure
- Click "Load CSV" → Select your target CSV
- Click "Edit Form Data & Message" → Fill company info
- Click "Start" → Begin automation

---

## 📚 Documentation Quick Links

### For First-Time Users
1. **QUICKSTART.md** - 5-minute guide to get started
2. **USER_GUIDE_JP.md** - Complete Japanese user guide
3. **README.md** - Full English documentation

### For Installation Help
- **INSTALLATION_GUIDE.md** - Detailed installation instructions

### For Developers
- **PROJECT_SUMMARY.md** - Technical architecture overview
- **FILE_STRUCTURE.md** - Complete file descriptions

---

## 📋 What You Need

✅ Windows 10/11
✅ Python 3.8+ ([Download](https://www.python.org/downloads/))
✅ Google Chrome ([Download](https://www.google.com/chrome/))

---

## 🎯 What This Tool Does

✅ **Finds** inquiry/contact forms automatically
✅ **Fills** forms with your company data
✅ **Submits** when allowed (respects restrictions)
✅ **Skips** sites with NG phrases or CAPTCHA
✅ **Logs** everything to detailed CSV

---

## 🔐 Safety Features

✅ Detects NG phrases (営業禁止, etc.) → Auto-skip
✅ Detects CAPTCHA → Auto-skip (no bypass)
✅ Respects legal restrictions
✅ Complete audit trail
✅ Local execution only (no cloud)

---

## 📁 Project Files

### Core Application (6 files)
- `main_gui.py` - GUI application
- `automation_engine.py` - Core engine
- `chrome_controller.py` - Browser control
- `form_detector.py` - Form detection
- `csv_handler.py` - Data management
- `config.py` - Settings

### Setup Scripts
- `install.bat` - One-click installation
- `start.bat` - Application launcher

### Documentation
- `README.md` - English manual
- `USER_GUIDE_JP.md` - Japanese guide
- `QUICKSTART.md` - Quick start
- `INSTALLATION_GUIDE.md` - Install help
- `PROJECT_SUMMARY.md` - Technical docs
- `FILE_STRUCTURE.md` - File reference

---

## 🎨 GUI Preview

```
┌──────────────────────────────────────────────┐
│  ┌──────────┐  ┌──────────────────────┐    │
│  │ Sidebar  │  │   Execution Log      │    │
│  │          │  │                      │    │
│  │ Load CSV │  │  ✓ Success messages │    │
│  │ Progress │  │  ✗ Failure messages │    │
│  │ Stats    │  │  ⊘ Skipped messages │    │
│  │          │  │                      │    │
│  │ [Start]  │  │  [Real-time log...] │    │
│  │ [Pause]  │  │                      │    │
│  │ [Stop]   │  │                      │    │
│  │          │  │                      │    │
│  │ Settings │  │                      │    │
│  └──────────┘  └──────────────────────┘    │
└──────────────────────────────────────────────┘
```

---

## 📖 Recommended Reading Order

### Beginner
1. Read **QUICKSTART.md**
2. Run `install.bat`
3. Run `start.bat`
4. Try with 5 test URLs
5. Review output CSV

### Intermediate
1. Read **README.md** or **USER_GUIDE_JP.md**
2. Understand all settings
3. Review `config.py` for NG phrases
4. Process 50-100 URLs
5. Analyze results

### Advanced / Developer
1. Read **PROJECT_SUMMARY.md**
2. Review all `.py` source files
3. Understand architecture
4. Customize settings
5. Extend functionality

---

## ⚠️ Important Notes

### Legal & Ethical Use
- ✅ Use for legitimate business inquiries only
- ✅ Respect site restrictions (NG phrases)
- ✅ Use professional, polite messages
- ❌ Do NOT spam or send unsolicited messages
- ❌ Do NOT bypass CAPTCHA or restrictions

### Expected Success Rate
- **Success**: 20-40% (standard forms)
- **Failed**: 30-50% (CAPTCHA, complex forms)
- **Skipped**: 10-30% (NG phrases, no form)

---

## 🛠️ Common Commands

### Installation
```powershell
.\install.bat
```

### Launch
```powershell
.\start.bat
```

### Manual Launch
```powershell
.\.venv\Scripts\activate
python main_gui.py
```

### Update Packages
```powershell
.\.venv\Scripts\activate
pip install --upgrade -r requirements.txt
```

---

## 📊 CSV Format

### Input CSV (targets)
```csv
https://example.com,株式会社Example
https://example2.com,
https://example3.com,Sample Corp
```
- Column A: URL (required)
- Column B: Custom company name (optional)

### Output CSV (results)
```csv
Target URL,Result,Reason,Inquiry URL,Timestamp,Message Used
https://example.com,Success,Submitted successfully...
```

---

## 💡 Pro Tips

1. **Start Small**: Test with 5-10 URLs first
2. **Watch First Run**: Don't use headless mode initially
3. **Check Logs**: Review `listerform.log` for issues
4. **Analyze Results**: Learn from failed/skipped sites
5. **Refine Message**: Improve based on success rate

---

## 🆘 Getting Help

### Check These First
1. `listerform.log` - Error details
2. Output CSV - Failure reasons
3. Documentation files
4. Configuration settings

### Common Issues
- **Python not found** → Add Python to PATH
- **Chrome issues** → Update Chrome to latest
- **CSV encoding** → Save as UTF-8 (BOM)
- **Many CAPTCHAs** → Normal (no bypass allowed)

---

## ✅ Pre-Flight Checklist

Before first run:

- [ ] Python 3.8+ installed
- [ ] Chrome installed and updated
- [ ] Ran `install.bat` successfully
- [ ] Prepared target CSV
- [ ] Created inquiry message
- [ ] Filled company information
- [ ] Tested with 5-10 URLs
- [ ] Reviewed results

---

## 🎯 Next Steps

1. **Install**: Run `install.bat`
2. **Read**: Open `QUICKSTART.md`
3. **Launch**: Run `start.bat`
4. **Test**: Load sample CSV
5. **Configure**: Set up your data
6. **Execute**: Start with small batch
7. **Analyze**: Review results
8. **Scale**: Process larger lists

---

## 📞 Support Resources

| Question | Resource |
|----------|----------|
| How do I install? | INSTALLATION_GUIDE.md |
| How do I use it? | QUICKSTART.md or USER_GUIDE_JP.md |
| What are all the features? | README.md |
| How does it work technically? | PROJECT_SUMMARY.md |
| What files do what? | FILE_STRUCTURE.md |
| Installation failed | INSTALLATION_GUIDE.md → Troubleshooting |
| Execution errors | Check listerform.log |

---

## 🌟 Project Statistics

- **Source Code**: 6 Python files, ~2,000 lines
- **Documentation**: 6 comprehensive guides
- **Total Size**: ~160 KB (excluding .venv)
- **Development**: Complete production-ready system
- **Platform**: Windows 10/11 with Python 3.8+

---

## 🔄 Version

**Current Version**: 1.0.0
**Status**: Production Ready ✅
**Last Updated**: 2024-01-18

---

## 🚀 Ready to Begin?

### Step 1: Install
```powershell
.\install.bat
```

### Step 2: Launch
```powershell
.\start.bat
```

### Step 3: Succeed! 🎉

---

**Built with Python, Selenium, and CustomTkinter**
**Made for Windows | Local Execution | Chrome-Based**

---

# Good luck with your form automation! 🚀

**Need help?** → Read QUICKSTART.md
**Installation issues?** → Read INSTALLATION_GUIDE.md
**Want details?** → Read README.md or USER_GUIDE_JP.md
