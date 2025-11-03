# 🔐 Secure Login System

A cybersecurity-focused authentication system implementing industry-standard security practices including Argon2id password hashing, AES-256-GCM encryption, and comprehensive security features.

## 🚀 Features

- **Secure Authentication**: Argon2id password hashing with configurable parameters
- **Data Encryption**: AES-256-GCM encryption for sensitive user data (PII)
- **Account Security**: Account lockout, failed login tracking, session management
- **Modern GUI**: Clean, responsive interface built with tkinter
- **Cross-Platform**: Works on Windows, Linux, and macOS
- **Security Best Practices**: Input validation, secure password requirements, encrypted storage

## 📋 Requirements

- Python 3.8 or higher
- pip (Python package installer)

## 🛠️ Installation Instructions

### Windows

#### Option 1: Using Command Prompt
1. **Install Python** (if not already installed):
   - Download from [python.org](https://www.python.org/downloads/)
   - During installation, check "Add Python to PATH"

2. **Clone or download the project**:
   ```cmd
   git clone <repository-url>
   cd Cyber_login_assignment
   ```

3. **Install dependencies**:
   ```cmd
   pip install argon2-cffi cryptography
   ```

4. **Run the application**:
   ```cmd
   python gui_login.py
   ```

#### Option 2: Using the provided batch file
1. **Double-click** `start_gui.bat` to automatically install dependencies and run the application

### Linux

#### Ubuntu/Debian
1. **Update package list**:
   ```bash
   sudo apt update
   ```

2. **Install Python and pip** (if not already installed):
   ```bash
   sudo apt install python3 python3-pip python3-tk
   ```

3. **Clone or download the project**:
   ```bash
   git clone <repository-url>
   cd Cyber_login_assignment
   ```

4. **Install dependencies**:
   ```bash
   pip3 install argon2-cffi cryptography
   ```

5. **Run the application**:
   ```bash
   python3 gui_login.py
   ```

#### CentOS/RHEL/Fedora
1. **Install Python and pip**:
   ```bash
   # CentOS/RHEL
   sudo yum install python3 python3-pip python3-tkinter
   
   # Fedora
   sudo dnf install python3 python3-pip python3-tkinter
   ```

2. **Follow steps 3-5 from Ubuntu/Debian section**

#### Using the provided shell script
1. **Make the script executable**:
   ```bash
   chmod +x start_gui.sh
   ```

2. **Run the script**:
   ```bash
   ./start_gui.sh
   ```

### macOS

#### Option 1: Using Terminal
1. **Install Python** (if not already installed):
   - Download from [python.org](https://www.python.org/downloads/)
   - Or use Homebrew: `brew install python`

2. **Clone or download the project**:
   ```bash
   git clone <repository-url>
   cd Cyber_login_assignment
   ```

3. **Install dependencies**:
   ```bash
   pip3 install argon2-cffi cryptography
   ```

4. **Run the application**:
   ```bash
   python3 gui_login.py
   ```

#### Option 2: Using Homebrew
1. **Install Homebrew** (if not already installed):
   ```bash
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

2. **Install Python**:
   ```bash
   brew install python python-tk
   ```

3. **Follow steps 2-4 from Option 1**

## 🏃‍♂️ Quick Start

### First Time Setup
1. **Install dependencies** using one of the methods above
2. **Run the application**:
   - Windows: `python gui_login.py` or double-click `start_gui.bat`
   - Linux/macOS: `python3 gui_login.py` or run `./start_gui.sh`

### Creating Your First Account
1. **Launch the application**
2. **Click "CREATE NEW ACCOUNT"**
3. **Fill in the required fields**:
   - Username (3-20 characters, letters/numbers/underscores only)
   - Email (valid email format)
   - Password (minimum 12 characters with uppercase, lowercase, number, and special character)
   - Full Name
   - Phone (optional)
   - Date of Birth (optional, format: YYYY-MM-DD)
4. **Click "CREATE ACCOUNT"**
5. **Return to login screen and sign in**

### Password Requirements
- Minimum 12 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character (!@#$%^&*(),.?":{}|<>)
- Cannot be a common password

## 📁 Project Structure

```
Cyber_login_assignment/
├── main.py              # Core security system (backend)
├── gui_login.py         # GUI application (frontend)
├── start_gui.bat        # Windows startup script
├── start_gui.sh         # Linux/macOS startup script
├── README.md            # This file
├── secure_login.db      # SQLite database (created automatically)
├── master.key           # Encryption key (created automatically)
└── markdown/            # Additional documentation
    ├── FEATURES_CHECKLIST.md
    ├── GUI_README.md
    └── ...
```

## 🔧 Dependencies

The application requires the following Python packages:

- **argon2-cffi**: For Argon2id password hashing
- **cryptography**: For AES-256-GCM encryption
- **tkinter**: For GUI (usually included with Python)
- **sqlite3**: For database (included with Python)

## 🛡️ Security Features

### Password Security
- **Argon2id hashing** with configurable parameters
- **Salt generation** for each password
- **Password strength validation**
- **Account lockout** after failed attempts

### Data Protection
- **AES-256-GCM encryption** for PII data
- **Secure key management** (master.key file)
- **Email hashing** for indexing without exposure
- **Session management** with secure tokens

### Database Security
- **Encrypted sensitive data** storage
- **Audit trail** for login attempts
- **Session tracking** and management
- **Account status** monitoring

## 🚨 Troubleshooting

### Common Issues

#### "Module not found" errors
```bash
# Install missing dependencies
pip install argon2-cffi cryptography

# On Linux/macOS, use pip3
pip3 install argon2-cffi cryptography
```

#### "tkinter not found" on Linux
```bash
# Ubuntu/Debian
sudo apt install python3-tk

# CentOS/RHEL
sudo yum install python3-tkinter

# Fedora
sudo dnf install python3-tkinter
```

#### Permission errors on Linux/macOS
```bash
# Make scripts executable
chmod +x start_gui.sh

# Or run with python directly
python3 gui_login.py
```

#### Database/Key file issues
- Delete `secure_login.db` and `master.key` to reset (will lose all data)
- Ensure write permissions in the project directory

### Platform-Specific Notes

#### Windows
- Ensure Python is added to PATH during installation
- Use Command Prompt or PowerShell to run commands
- Antivirus software may flag the executable - add exception if needed

#### Linux
- Some distributions may require additional packages for tkinter
- Use `python3` instead of `python` on most systems
- Ensure X11 forwarding is enabled if using SSH

#### macOS
- May need to install Python from python.org if using system Python
- Homebrew installation recommended for easier package management
- Grant terminal permissions if prompted

## 📝 Usage Examples

### Command Line Interface
```python
from main import SecureLoginSystem

# Initialize system
system = SecureLoginSystem()

# Create account
success, message = system.signup(
    username="johndoe",
    email="john@example.com", 
    password="SecurePass123!",
    full_name="John Doe"
)

# Login
success, result = system.login("johndoe", "SecurePass123!")
```

### GUI Application
Simply run `python gui_login.py` and use the graphical interface for all operations.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is for educational purposes. Please ensure compliance with local regulations when implementing in production environments.

## ⚠️ Security Notice

This is a demonstration project. For production use:
- Use proper key management systems (HSM/KMS)
- Implement proper logging and monitoring
- Add rate limiting and DDoS protection
- Use HTTPS for all communications
- Regular security audits and updates
- Proper backup and recovery procedures