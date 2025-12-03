# 🔐 Secure Login System

A cybersecurity authentication system with Argon2id password hashing, AES-256-GCM encryption, multi-factor authentication, and password recovery.

## 🚀 Quick Start

### Option 1: Windows (Easiest)
1. **Double-click** `start_gui.bat` - this will automatically install dependencies and run the application

### Option 2: Manual Setup
1. **Install Python 3.8+** from [python.org](https://www.python.org/downloads/)
2. **Open terminal/command prompt** in project folder
3. **Install dependencies**:
   ```bash
   pip install argon2-cffi cryptography requests
   ```
4. **Run the application**:
   ```bash
   python gui_login.py
   ```

## 📱 Testing the System

### Create Test Account
1. Click **"CREATE NEW ACCOUNT"**
2. Fill required fields:
   - Username: `testuser`
   - Email: `test@example.com`
   - Password: `SecurePass123!`
   - Full Name: `Test User`
   - Phone: `1234567890` (for SMS MFA testing)
3. Click **"CREATE ACCOUNT"**

### Test Login with MFA
1. Enter username: `testuser` and password: `SecurePass123!`
2. Click **"LOGIN"**
3. **SMS MFA**: If phone provided, real SMS sent via your API
4. **Email MFA**: If no phone, check `emails/` folder for code
5. Enter 6-digit code and click **"VERIFY"**

### Test Password Recovery
1. Click **"FORGOT PASSWORD?"**
2. Enter phone number: `1234567890`
3. Click **"SEND SMS CODE"**
4. Enter the 6-digit SMS code received
5. Enter new password and confirm
6. Click **"RESET PASSWORD"**

## 🔧 Key Features Implemented

- **Argon2id Password Hashing** with salt generation
- **AES-256-GCM Encryption** for sensitive data
- **SMS MFA** using your provided API endpoints
- **Email MFA** with local file simulation
- **Password Recovery** with SMS codes and email tokens
- **Account Lockout** after 5 failed attempts
- **Session Management** with secure tokens
- **Input Validation** and security best practices

## 📁 Project Files

```
Cyber_login_assignment/
├── gui_login.py         # Main GUI application
├── main.py              # Security backend
├── start_gui.bat        # Windows quick start
├── start_gui.sh         # Linux/Mac quick start
├── secure_login.db      # Database (auto-created)
├── master.key           # Encryption key (auto-created)
└── emails/              # Simulated emails (auto-created)
```

## 🔐 Security Implementation Details

### Password Security
- Argon2id hashing (time_cost=3, memory_cost=64MB, parallelism=4)
- Minimum 12 characters with complexity requirements
- Account lockout after 5 failed attempts (30-minute lockout)

### Multi-Factor Authentication & Password Recovery
- **SMS**: Uses your API endpoints for real SMS delivery
- **Email**: Local file simulation for testing
- Automatic method selection based on phone availability
- 6-digit codes for MFA and password reset
- Secure token system for email-based recovery

### Data Encryption
- AES-256-GCM for all PII (email, name, phone, DOB)
- Secure key management with master.key file
- Email hashing for database indexing without exposure

### API Integration
- SMS MFA Setup: `GET /mfa/setup/sms/[PHONE]`
- SMS MFA Verify: `POST /mfa/verify/sms` with JSON payload
- SMS Password Reset: Same endpoints for password recovery
- Proper error handling and timeouts

## 🚨 Troubleshooting

### Common Issues
- **"Module not found"**: Run `pip install argon2-cffi cryptography requests`
- **"tkinter not found"** (Linux): Run `sudo apt install python3-tk`
- **Permission errors**: Use `python3` instead of `python` on Linux/Mac

### Reset Everything
Delete `secure_login.db`, `master.key`, and `emails/` folder to start fresh

## 📞 Contact
If you encounter any issues running the project, the most common solution is ensuring all dependencies are installed with the pip command above.