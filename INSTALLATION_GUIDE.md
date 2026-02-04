# ListersForm - Installation & Setup Guide

## 📋 System Requirements

### Minimum Requirements
- **Operating System**: Windows 10 (version 1903 or later) or Windows 11
- **Processor**: Intel Core i3 or equivalent (2.0 GHz+)
- **RAM**: 4 GB
- **Disk Space**: 500 MB free space
- **Internet**: Active internet connection
- **Browser**: Google Chrome (latest version)

### Recommended Requirements
- **Operating System**: Windows 11
- **Processor**: Intel Core i5 or equivalent (2.5 GHz+)
- **RAM**: 8 GB or more
- **Disk Space**: 1 GB free space
- **Internet**: High-speed broadband connection
- **Browser**: Google Chrome (latest version)

## 🔧 Installation Steps

### Step 1: Install Python

1. **Download Python**
   - Go to [python.org/downloads](https://www.python.org/downloads/)
   - Download Python 3.8 or higher (3.11 recommended)
   - Choose "Windows installer (64-bit)"

2. **Run Python Installer**
   - Double-click the downloaded `.exe` file
   - **IMPORTANT**: Check ☑ "Add Python to PATH"
   - Click "Install Now"
   - Wait for installation to complete
   - Click "Close"

3. **Verify Python Installation**
   ```powershell
   # Open PowerShell or Command Prompt
   python --version
   # Should show: Python 3.x.x
   
   pip --version
   # Should show: pip x.x.x
   ```

### Step 2: Install Google Chrome

1. **Download Chrome**
   - Go to [google.com/chrome](https://www.google.com/chrome/)
   - Click "Download Chrome"
   - Run the installer

2. **Update Chrome** (if already installed)
   - Open Chrome
   - Go to Settings → About Chrome
   - Chrome will auto-update if needed
   - Restart Chrome

### Step 3: Extract Project Files

1. Extract the ListersForm project to your preferred location
   - Example: `C:\Projects\ListerForm`
   - **Avoid paths with special characters or spaces**

2. Open the project folder
   ```powershell
   cd "C:\Projects\ListerForm"
   # or wherever you extracted it
   ```

### Step 4: Run Automated Installation

**Option A: Double-Click (Easiest)**
1. Find `install.bat` in the project folder
2. Double-click it
3. Wait for installation to complete
4. Press any key when prompted

**Option B: Command Line**
```powershell
# Navigate to project folder
cd "E:\work\task\work25(listerform)\ListersForm\ListersForm\ListerForm"

# Run installation script
.\install.bat
```

The script will:
- ✅ Create Python virtual environment
- ✅ Install all required packages
- ✅ Verify Chrome installation
- ✅ Configure project

**Expected Output:**
```
====================================
  ListersForm Installation Script
====================================

Python detected:
Python 3.11.0

Creating virtual environment...
Virtual environment created successfully.

Activating virtual environment...

Upgrading pip...
Successfully upgraded pip

Installing dependencies...
Installing collected packages: selenium, pandas, customtkinter...
Successfully installed [packages]

Checking for Google Chrome...
✓ Google Chrome found

====================================
  Installation Complete!
====================================
```

### Step 5: Verify Installation

1. **Check Virtual Environment**
   ```powershell
   # Should see .venv folder in project directory
   dir .venv
   ```

2. **Check Python Packages**
   ```powershell
   .\.venv\Scripts\activate
   pip list
   # Should show: selenium, pandas, customtkinter, etc.
   ```

## 🚀 First Launch

### Method 1: Using Start Script (Recommended)

1. Double-click `start.bat` in project folder
2. Application window should appear
3. If errors occur, check the console output

### Method 2: Manual Launch

```powershell
# Activate virtual environment
.\.venv\Scripts\activate

# Run application
python main_gui.py
```

### Method 3: From Python IDE

1. Open project in your IDE (VS Code, PyCharm, etc.)
2. Select Python interpreter from `.venv` folder
3. Run `main_gui.py`

## ✅ Post-Installation Checklist

After installation, verify everything works:

- [ ] Python installed and in PATH
- [ ] Chrome installed and updated
- [ ] Virtual environment created (`.venv` folder exists)
- [ ] All packages installed (no errors in install.bat)
- [ ] Application launches successfully
- [ ] GUI window appears correctly
- [ ] Can click "Load CSV" button
- [ ] Can open "Configuration" modal
- [ ] Can open "Edit Form Data & Message" modal

If all items checked, installation is successful! ✅

## 🔄 Updating the Application

### Update Python Packages

```powershell
# Activate virtual environment
.\.venv\Scripts\activate

# Update all packages
pip install --upgrade -r requirements.txt
```

### Update Chrome

1. Open Chrome
2. Go to `chrome://settings/help`
3. Chrome will update automatically
4. Restart Chrome

### Update ChromeDriver

ChromeDriver is auto-managed by `webdriver-manager`.
If issues occur:

```powershell
# Activate virtual environment
.\.venv\Scripts\activate

# Clear driver cache
pip install --upgrade webdriver-manager

# Or manually delete cache
rmdir /s "%USERPROFILE%\.wdm"
```

## 🛠️ Troubleshooting Installation

### Problem: "Python is not recognized"

**Cause**: Python not in system PATH

**Solution**:
1. Uninstall Python
2. Reinstall Python
3. **Check** "Add Python to PATH" during installation
4. Restart Command Prompt/PowerShell

### Problem: "pip is not recognized"

**Cause**: pip not installed or not in PATH

**Solution**:
```powershell
python -m ensurepip --upgrade
python -m pip install --upgrade pip
```

### Problem: "Permission denied" during installation

**Cause**: Insufficient permissions

**Solution**:
1. Run PowerShell/CMD as Administrator
2. Or install Python to user directory (default option)

### Problem: Installation fails with "SSL Certificate" error

**Cause**: Corporate firewall or proxy

**Solution**:
```powershell
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

### Problem: "Chrome not found" warning

**Cause**: Chrome installed in non-standard location

**Solution**:
- The tool will still try to find Chrome automatically
- If issues persist, reinstall Chrome to default location
- Or check `chrome_controller.py` for custom path

### Problem: Virtual environment creation fails

**Cause**: Python venv module not available

**Solution**:
```powershell
# Reinstall Python with all optional features
# Or manually install venv
pip install virtualenv
virtualenv .venv
```

### Problem: customtkinter fails to install

**Cause**: Requires Visual C++ build tools on some systems

**Solution**:
1. Download Visual Studio Build Tools
2. Install "Desktop development with C++"
3. Or use pre-built wheels: `pip install --only-binary :all: customtkinter`

### Problem: Application window doesn't appear

**Cause**: Display scaling or graphics issues

**Solution**:
1. Update graphics drivers
2. Try running as administrator
3. Check `listerform.log` for errors

## 🔧 Manual Installation (Alternative)

If automated installation fails, try manual installation:

### 1. Create Virtual Environment

```powershell
python -m venv .venv
```

### 2. Activate Virtual Environment

```powershell
# PowerShell
.\.venv\Scripts\Activate.ps1

# CMD
.venv\Scripts\activate.bat
```

### 3. Upgrade pip

```powershell
python -m pip install --upgrade pip
```

### 4. Install Each Package

```powershell
pip install selenium==4.16.0
pip install webdriver-manager==4.0.1
pip install pandas==2.1.4
pip install customtkinter==5.2.1
pip install Pillow==10.1.0
pip install openpyxl==3.1.2
pip install python-dotenv==1.0.0
```

### 5. Verify Installations

```powershell
pip list
```

## 🌐 Firewall and Antivirus

### Windows Firewall

The application may trigger Windows Firewall prompts for:
- Python.exe
- Chrome.exe
- ChromeDriver.exe

**Action**: Click "Allow access" when prompted

### Antivirus Software

Some antivirus may flag Selenium or ChromeDriver as suspicious.

**Solution**:
1. Add project folder to antivirus exclusions
2. Add `.venv\Scripts` to exclusions
3. Add Chrome to exclusions if needed

**Safe**: This is normal for browser automation tools

## 📁 Recommended Folder Structure

```
C:\Projects\ListerForm\          ← Install here
├── .venv\                        ← Virtual environment
├── main_gui.py                   ← Main application
├── automation_engine.py
├── chrome_controller.py
├── form_detector.py
├── csv_handler.py
├── config.py
├── requirements.txt
├── install.bat                   ← Run this first
├── start.bat                     ← Then run this
├── README.md
├── QUICKSTART.md
├── sample_targets.csv
└── [generated files]
    ├── listerform.log
    └── ツール実行結果_*.csv
```

## 🎯 Quick Install Summary

```powershell
# 1. Install Python 3.8+ (with PATH)
# 2. Install Chrome (latest)
# 3. Extract project
# 4. Run install script
cd "path\to\ListerForm"
.\install.bat

# 5. Launch application
.\start.bat
```

## 📞 Getting Help

### Check Log Files

```powershell
# View installation log (if created)
type install.log

# View application log
type listerform.log
```

### Test Python Environment

```powershell
.\.venv\Scripts\activate
python -c "import selenium; import customtkinter; import pandas; print('All packages OK!')"
```

### System Information

```powershell
# Windows version
winver

# Python version
python --version

# Chrome version
# Open Chrome → Settings → About Chrome

# pip packages
pip list
```

## ✨ Next Steps

After successful installation:

1. **Read Quick Start Guide**: See `QUICKSTART.md`
2. **Prepare CSV File**: Create target URL list
3. **Configure Settings**: Set up form data and message
4. **Run Test**: Try with 5-10 URLs first
5. **Review Results**: Check output CSV
6. **Scale Up**: Process larger batches

---

## 📌 Installation Complete!

If you've reached this point without errors:

✅ Python is installed
✅ Virtual environment is ready
✅ All packages are installed
✅ Application is ready to use

**Next command:**
```powershell
.\start.bat
```

Good luck! 🚀
