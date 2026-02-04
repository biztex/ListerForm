# ListersForm - Complete File Structure

## 📂 Project Files Overview

```
ListerForm/
│
├── 🚀 APPLICATION CORE FILES
│   ├── main_gui.py                  (24 KB) - Main GUI application with CustomTkinter
│   ├── automation_engine.py         (14 KB) - Core automation orchestration engine
│   ├── chrome_controller.py         (12 KB) - Selenium WebDriver wrapper
│   ├── form_detector.py             (14 KB) - Form detection and interaction logic
│   ├── csv_handler.py               ( 8 KB) - CSV input/output handler
│   └── config.py                    ( 5 KB) - Configuration constants and settings
│
├── 📋 DOCUMENTATION FILES
│   ├── README.md                    (13 KB) - Complete user manual and reference
│   ├── QUICKSTART.md                ( 8 KB) - 5-minute quick start guide
│   ├── INSTALLATION_GUIDE.md        (10 KB) - Detailed installation instructions
│   ├── PROJECT_SUMMARY.md           (15 KB) - Technical project overview
│   └── FILE_STRUCTURE.md            (This file) - File structure documentation
│
├── 🛠️ SETUP & UTILITY FILES
│   ├── requirements.txt             ( 1 KB) - Python package dependencies
│   ├── install.bat                  ( 2 KB) - Automated installation script
│   ├── start.bat                    ( 1 KB) - Application launcher script
│   └── .gitignore                   ( 1 KB) - Git ignore patterns
│
├── 📁 SAMPLE FILES
│   └── sample_targets.csv           ( 1 KB) - Example input CSV format
│
├── 🔧 GENERATED RUNTIME FILES (Created during use)
│   ├── .venv/                       (Virtual environment folder)
│   ├── listerform.log               (Application execution log)
│   └── ツール実行結果_*.csv         (Result CSV files with timestamps)
│
└── 📊 STATISTICS
    Total Source Code:    ~96 KB (6 Python files, ~2000+ lines)
    Total Documentation:  ~46 KB (5 markdown files)
    Total Scripts:        ~ 4 KB (3 batch/config files)
```

## 📄 Detailed File Descriptions

### Core Application Files

#### `main_gui.py` - Main GUI Application (24 KB, ~500 lines)
**Purpose**: Primary user interface and application entry point

**Key Components**:
- `ListersFormGUI` class - Main application window
- `ConfigModal` class - Configuration settings modal dialog
- `MessageEditorModal` class - Form data and message editor
- Sidebar controls (Load CSV, Progress, Statistics, Control buttons)
- Main log display area with real-time updates
- Event handlers for all user interactions

**Key Features**:
- CustomTkinter dark theme interface
- Real-time progress tracking and log display
- Modal dialogs for configuration and message editing
- Start/Stop/Pause/Resume controls
- Statistics panel (Success/Failed/Skipped)
- Callbacks integration with automation engine

**Dependencies**: customtkinter, tkinter, automation_engine, config

---

#### `automation_engine.py` - Automation Engine (14 KB, ~400 lines)
**Purpose**: Core orchestration logic for automation workflow

**Key Components**:
- `AutomationEngine` class - Main automation controller
- Threading for non-blocking execution
- State management (running/paused/stopped)
- Configuration management
- Target processing loop

**Key Features**:
- CSV target loading and management
- Sequential and parallel processing support
- Time/day restriction enforcement
- Duplicate URL prevention
- Progress tracking and callbacks
- Result logging and statistics
- Error handling and recovery

**Dependencies**: chrome_controller, form_detector, csv_handler, config

---

#### `chrome_controller.py` - Browser Controller (12 KB, ~350 lines)
**Purpose**: Selenium WebDriver wrapper for Chrome automation

**Key Components**:
- `ChromeController` class - Chrome browser controller
- WebDriver initialization and configuration
- Page navigation and element interaction
- Detection utilities (CAPTCHA, validation errors)

**Key Features**:
- Chrome driver auto-installation via webdriver-manager
- Headless mode support
- Element finding with multiple strategies
- Form field interaction (input, select, checkbox, radio)
- CAPTCHA detection (no bypass)
- Validation error detection
- Screenshot capability
- JavaScript execution

**Dependencies**: selenium, webdriver-manager

---

#### `form_detector.py` - Form Detection Logic (14 KB, ~350 lines)
**Purpose**: Intelligent form detection and interaction

**Key Components**:
- `FormDetector` class - Form detection and filling logic
- Field type identification algorithms
- NG phrase detection
- Multi-step submission handling

**Key Features**:
- Automatic inquiry page discovery
- NG phrase detection (15+ phrases)
- Form field type identification
- Smart field filling with rules
- Dropdown option selection with preferences
- Privacy checkbox auto-selection
- Multi-step confirmation flow support
- Success/failure detection

**Dependencies**: chrome_controller, config

---

#### `csv_handler.py` - CSV Management (8 KB, ~200 lines)
**Purpose**: CSV input/output and data formatting

**Key Components**:
- `CSVHandler` class - CSV file operations
- `MessageFormatter` class - Message tag replacement
- Encoding detection and handling
- Incremental result saving

**Key Features**:
- Multi-encoding support (UTF-8, Shift-JIS, CP932)
- Target CSV parsing (URL + optional message)
- Output CSV generation with timestamps
- Incremental result saving (auto-save after each site)
- Duplicate URL tracking
- Message tag replacement (【company】)
- Statistics calculation

**Dependencies**: pandas

---

#### `config.py` - Configuration (5 KB, ~150 lines)
**Purpose**: Centralized configuration and constants

**Contents**:
- NG phrase list (15+ phrases)
- Contact/inquiry page keywords
- URL pattern definitions
- Field selection preferences
- Button text patterns
- Timeout settings
- Field name detection patterns
- Result type constants
- Failure reason constants
- CSV format specifications

**Purpose**: Single source of truth for all configuration

---

### Documentation Files

#### `README.md` - User Manual (13 KB)
**Audience**: End users
**Contents**:
- Feature overview
- Requirements and installation
- Usage instructions
- CSV format specifications
- Configuration options
- Form field mapping
- NG phrase list
- Failure reasons
- Troubleshooting
- Best practices
- Legal compliance

---

#### `QUICKSTART.md` - Quick Start Guide (8 KB)
**Audience**: New users wanting fast setup
**Contents**:
- 5-minute installation
- Basic workflow
- Common use cases
- Essential settings
- Understanding results
- Pro tips
- Expected success rates

---

#### `INSTALLATION_GUIDE.md` - Installation Manual (10 KB)
**Audience**: Users needing detailed installation help
**Contents**:
- System requirements
- Step-by-step installation
- Python setup
- Chrome installation
- Troubleshooting installation issues
- Manual installation fallback
- Firewall/antivirus configuration
- Verification steps

---

#### `PROJECT_SUMMARY.md` - Technical Overview (15 KB)
**Audience**: Developers and technical users
**Contents**:
- Architecture overview
- Component structure
- Technology stack
- Data flow diagrams
- Design patterns
- Performance characteristics
- Error handling strategy
- Security considerations

---

#### `FILE_STRUCTURE.md` - This Document
**Audience**: Anyone wanting to understand project organization
**Contents**: Complete file listing and descriptions

---

### Setup & Utility Files

#### `requirements.txt` - Python Dependencies
```
selenium==4.16.0         # Browser automation
webdriver-manager==4.0.1 # Auto ChromeDriver management
pandas==2.1.4            # Data manipulation
customtkinter==5.2.1     # Modern GUI framework
Pillow==10.1.0           # Image processing (for CustomTkinter)
openpyxl==3.1.2          # Excel file support
python-dotenv==1.0.0     # Environment variables (future use)
```

---

#### `install.bat` - Installation Script (2 KB)
**Purpose**: Automated Windows installation
**Actions**:
1. Check Python installation
2. Create virtual environment (if needed)
3. Activate virtual environment
4. Upgrade pip
5. Install all dependencies
6. Verify Chrome installation
7. Display success message

**Usage**: Double-click or run `.\install.bat`

---

#### `start.bat` - Launcher Script (1 KB)
**Purpose**: Application launcher for Windows
**Actions**:
1. Check virtual environment exists
2. Activate virtual environment
3. Check main_gui.py exists
4. Launch application
5. Handle errors

**Usage**: Double-click or run `.\start.bat`

---

#### `.gitignore` - Git Ignore Rules
**Purpose**: Prevent unnecessary files from being committed
**Ignores**:
- Python cache files (`__pycache__`, `*.pyc`)
- Virtual environment (`.venv/`)
- Log files (`*.log`)
- Output CSV files (`ツール実行結果_*.csv`)
- IDE files (`.vscode/`, `.idea/`)
- OS files (`.DS_Store`, `Thumbs.db`)
- WebDriver cache (`.wdm/`)

---

### Sample Files

#### `sample_targets.csv` - Example Input
**Purpose**: Demonstrate CSV format
**Contents**:
```csv
https://example.com,株式会社サンプル
https://example2.com,
https://example3.com,エグザンプル商事株式会社
```

**Format**:
- Column A: Target URL (required)
- Column B: Custom message (optional, replaces 【company】 tag)

---

## 🔄 Runtime Generated Files

### `.venv/` - Virtual Environment
**Created by**: `install.bat` or manual venv creation
**Contains**:
- Python interpreter copy
- Installed packages (Lib/site-packages/)
- Scripts (Scripts/activate.bat, python.exe, pip.exe)
- Package metadata

**Size**: ~200-300 MB
**Note**: Not included in Git, recreated during installation

---

### `listerform.log` - Application Log
**Created by**: Application at first run
**Contains**:
- Timestamped log entries
- Info, warning, and error messages
- Detailed execution trace
- Exception stack traces

**Format**:
```
2024-01-01 10:30:45 - automation_engine - INFO - Started automation
2024-01-01 10:30:50 - chrome_controller - INFO - Chrome initialized
2024-01-01 10:31:00 - form_detector - WARNING - NG phrase detected: 営業禁止
```

**Usage**: Debugging and audit trail

---

### `ツール実行結果_YYYYMMDDhhmmss.csv` - Result Files
**Created by**: Application for each execution
**Filename format**: `ツール実行結果_20240101103045.csv`

**Columns**:
1. Target URL - Original URL from input CSV
2. Result - Success / Failed / Skipped
3. Reason - Detailed reason for result
4. Inquiry URL - Actual inquiry page URL detected
5. Timestamp - When this site was processed
6. Message Used - First 100 characters of submitted message

**Example**:
```csv
Target URL,Result,Reason,Inquiry URL,Timestamp,Message Used
https://example.com,Success,Submitted successfully in 2 steps,https://example.com/contact,2024-01-01 10:31:25,お世話になります...
https://example2.com,Failed,CAPTCHA detected,https://example2.com/inquiry,2024-01-01 10:32:10,
https://example3.com,Skipped,NG phrase detected: 営業禁止,https://example3.com/contact,2024-01-01 10:32:45,
```

---

## 📊 Project Statistics

### Lines of Code
| File | Lines | Language |
|------|-------|----------|
| main_gui.py | ~500 | Python |
| automation_engine.py | ~400 | Python |
| chrome_controller.py | ~350 | Python |
| form_detector.py | ~350 | Python |
| csv_handler.py | ~200 | Python |
| config.py | ~150 | Python |
| **Total** | **~1,950** | **Python** |

### File Sizes
| Category | Size | Files |
|----------|------|-------|
| Source Code | 96 KB | 6 files |
| Documentation | 46 KB | 5 files |
| Scripts | 4 KB | 3 files |
| **Total** | **146 KB** | **14 files** |

### Dependencies
- **Python Packages**: 7 packages
- **External Tools**: Chrome browser, ChromeDriver (auto-managed)
- **Platform**: Windows 10/11

---

## 🗺️ File Relationships

```
main_gui.py
    ↓ uses
automation_engine.py
    ↓ uses
    ├── chrome_controller.py
    ├── form_detector.py
    │       ↓ uses
    │   chrome_controller.py
    ├── csv_handler.py
    └── config.py (used by all)
```

---

## 📁 Typical Working Directory After First Run

```
ListerForm/
├── .venv/                           ← Virtual environment (~300 MB)
├── .gitignore
├── automation_engine.py
├── chrome_controller.py
├── config.py
├── csv_handler.py
├── form_detector.py
├── FILE_STRUCTURE.md
├── INSTALLATION_GUIDE.md
├── install.bat
├── listerform.log                   ← Application log (created)
├── main_gui.py
├── PROJECT_SUMMARY.md
├── QUICKSTART.md
├── README.md
├── requirements.txt
├── sample_targets.csv
├── start.bat
├── my_targets.csv                   ← Your input CSV (user-created)
├── ツール実行結果_20240101103045.csv  ← Results (auto-created)
└── ツール実行結果_20240102094512.csv  ← Results (auto-created)
```

---

## 🎯 File Usage by User Role

### For End Users (Must Read)
1. ✅ `README.md` - Full manual
2. ✅ `QUICKSTART.md` - Fast start
3. ✅ `INSTALLATION_GUIDE.md` - If installation issues
4. ⚠️ `requirements.txt` - Just install via install.bat
5. ⚠️ Sample CSV - Reference only

### For Developers (Should Read)
1. ✅ `PROJECT_SUMMARY.md` - Architecture overview
2. ✅ `FILE_STRUCTURE.md` - This document
3. ✅ All `.py` files - Source code
4. ✅ `config.py` - Configuration reference
5. ⚠️ README.md - User perspective

### For System Admins (Should Read)
1. ✅ `INSTALLATION_GUIDE.md` - Setup requirements
2. ✅ `README.md` - Features and requirements
3. ⚠️ `.gitignore` - If setting up version control
4. ⚠️ System requirements section

---

## 🔧 Maintenance Files

### Files to Edit (Customization)
- `config.py` - Add/remove NG phrases, keywords, patterns
- `requirements.txt` - Update package versions
- `.gitignore` - Add more ignore patterns

### Files to NOT Edit (Core Logic)
- All `.py` files except `config.py` (unless you know what you're doing)
- `.venv/` folder (regenerate via install.bat)

### Files to Update (Documentation)
- `README.md` - If features change
- `QUICKSTART.md` - If workflow changes
- Version numbers in PROJECT_SUMMARY.md

---

## 📦 Distribution Package

**Recommended files to include when sharing**:

**Essential** (Must include):
- All `.py` files (6 files)
- `requirements.txt`
- `install.bat`
- `start.bat`
- `README.md`

**Recommended** (Should include):
- `QUICKSTART.md`
- `INSTALLATION_GUIDE.md`
- `sample_targets.csv`
- `.gitignore`

**Optional** (Can include):
- `PROJECT_SUMMARY.md`
- `FILE_STRUCTURE.md`

**Exclude** (Never include):
- `.venv/` folder (user creates their own)
- `listerform.log` (user-specific)
- `ツール実行結果_*.csv` (user results)
- `__pycache__/` (Python cache)
- Any personal CSV files

---

## 🎓 Learning Path by File

**Beginner Users**:
1. Read `QUICKSTART.md`
2. Run `install.bat`
3. Run `start.bat`
4. Load `sample_targets.csv`
5. Experiment with UI

**Intermediate Users**:
1. Read full `README.md`
2. Review `config.py` for NG phrases
3. Understand all configuration options
4. Review `listerform.log` for insights
5. Analyze result CSVs

**Advanced Users / Developers**:
1. Read `PROJECT_SUMMARY.md`
2. Review all `.py` source files
3. Understand `automation_engine.py` flow
4. Study `form_detector.py` logic
5. Modify `config.py` for customization

---

## ✅ File Checklist

Before distributing or deploying, verify:

- [ ] All 6 `.py` files present
- [ ] `requirements.txt` present and complete
- [ ] `install.bat` and `start.bat` present
- [ ] At least `README.md` present
- [ ] Sample CSV present
- [ ] `.gitignore` present (if using Git)
- [ ] No `.venv/` folder included
- [ ] No `listerform.log` included
- [ ] No result CSV files included
- [ ] No personal data in any file

---

**File Structure Version**: 1.0.0
**Last Updated**: 2024-01-01
**Total Project Size** (excluding .venv): ~150 KB
**Total Project Size** (with .venv): ~300-400 MB
