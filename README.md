# ⚡ Rahul-CLI

```
██████╗  █████╗ ██╗  ██╗██╗   ██╗██╗     
██╔══██╗██╔══██╗██║  ██║██║   ██║██║     
██████╔╝███████║███████║██║   ██║██║     
██╔══██╗██╔══██║██╔══██║██║   ██║██║     
██║  ██║██║  ██║██║  ██║╚██████╔╝███████╗
╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝
```

**Elite Bug Bounty Intelligence CLI Agent**

[![GitHub](https://img.shields.io/badge/GitHub-Open%20Source-red)](https://github.com/devrahulmaida-sketch/Rahul-cli)
[![Python](https://img.shields.io/badge/Python-3.8+-blue)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Free](https://img.shields.io/badge/Cost-100%25%20Free-brightgreen)](https://console.groq.com)

---

## 🚀 Install in 30 Seconds

### Linux / macOS

```bash
git clone https://github.com/devrahulmaida-sketch/Rahul-cli.git
cd Rahul-cli
chmod +x install.sh
./install.sh
```

Then just type:
```bash
rahul
```

### Windows (PowerShell)

```powershell
# 1. Clone the repository
git clone https://github.com/devrahulmaida-sketch/Rahul-cli.git
cd Rahul-cli

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run Rahul-CLI
python rahul.py
```

**Alternative (One-click):**
```powershell
cd Rahul-cli
.\install.bat
python rahul.py
```

---

## 🆓 Free API Keys (Start Here)

| Provider     | Free Tier          | Speed     | Get Key                                      |
|--------------|--------------------|-----------|----------------------------------------------|
| **Groq**     | ✅ YES (Best)      | ⚡ Fastest | [console.groq.com](https://console.groq.com) |
| **Gemini**   | ✅ YES             | 🔥 Fast   | [aistudio.google.com](https://aistudio.google.com) |
| **OpenRouter** | ✅ YES (many free) | 🔥 Fast | [openrouter.ai](https://openrouter.ai)     |
| **Ollama**   | ✅ 100% Local      | 🖥️ Local  | Local install                                |
| **Mistral**  | ✅ Free tier       | 🔥 Fast   | [mistral.ai](https://mistral.ai)             |

---

## ⚡ Quick Start

```bash
# 1. Start Rahul-CLI
rahul

# 2. Add free Groq API
/api add groq YOUR_GROQ_KEY

# 3. Add Gemini as backup
/api add gemini YOUR_GEMINI_KEY

# 4. Start hacking!
/recon target.com
/xss https://target.com/search?q=test
/sqli https://target.com/api/users?id=1
```

### Windows Quick Start (PowerShell)

```powershell
cd Rahul-cli
pip install -r requirements.txt
python rahul.py

# Inside Rahul-CLI:
/api add groq YOUR_GROQ_KEY
/recon example.com
```

---

## 📦 Project Structure

```
Rahul-cli/
├── rahul.py              # Main entry point
├── install.sh            # Linux/Mac installer
├── install.bat           # Windows installer
├── uninstall.sh          # Uninstaller
├── requirements.txt      # All dependencies
├── setup.py              # pip installable
├── README.md             # This file
├── CHANGELOG.md          # Version history
├── .env.example          # Example env file
├── .gitignore            # Git ignore
│
├── core/                 # Core engines
│   ├── cli.py
│   ├── agent.py
│   ├── router.py
│   ├── memory.py
│   ├── commands.py
│   ├── self_improve.py
│   └── parallel.py
│
├── providers/            # AI Provider integrations
├── modules/              # Bug bounty modules
├── utils/                # Utilities
└── data/                 # Payloads & wordlists
```

---

## 🛠️ Setup & Run (Exact Commands)

### Linux / macOS

```bash
# 1. Clone the repository
git clone https://github.com/devrahulmaida-sketch/Rahul-cli.git
cd Rahul-cli

# 2. Make installer executable
chmod +x install.sh

# 3. Run installer (recommended)
./install.sh

# 4. Launch the tool
rahul
# or
python3 rahul.py
```

### Windows

```powershell
# 1. Clone the repository
git clone https://github.com/devrahulmaida-sketch/Rahul-cli.git
cd Rahul-cli

# 2. Run the Windows installer
install.bat

# 3. Launch the tool
python rahul.py
```

### Manual Installation (All Platforms)

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run directly
python3 rahul.py
```

### First Time Setup (Inside Rahul-CLI)

```bash
# Add your first free API key (Groq recommended)
/api add groq sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Test the connection
/api test groq

# List all providers
/api list

# Switch providers
/switch groq
/switch gemini
```

---

## 🎯 Core Features

- **Multi-Provider AI** with automatic rotation on failure/quota
- **Live Quota Status Bar** (shows usage + reset time)
- **Autonomous Agent** mode (`/agent start`)
- **Persistent Memory** across sessions
- **Self-Improvement Engine**
- **Full Bug Bounty Toolkit** (`/recon`, `/xss`, `/sqli`, etc.)
- **File Operations** with AI assistance
- **Parallel Task Execution**
- **Dashboard & Statistics** (`/dashboard`, `/stats`, `/quota`)

## 📋 All Commands

### API & Models
```bash
/api add [provider] [key]    # Add API key
/api list                    # Show all APIs
/model list                  # Show all models
/model set [name]            # Change model
/quota                       # Show quota + reset time
/providers                   # Show all providers
/switch [provider]           # Switch provider
```

### Advanced Commands
```bash
/dashboard                   # Live beautiful dashboard
/stats                       # Usage statistics
/ping                        # Health check all providers
/theme [cyber/hacker]        # Change UI theme
/export                      # Export current session
```

### Bug Bounty
```bash
/recon, /xss, /sqli, /ssrf, /idor, /jwt, /nuclei, /report
```

---

## 📜 License

MIT License — Free for everyone.

**Happy Hacking! 🎯**

*"Hack Smart. Hack Ethical."*