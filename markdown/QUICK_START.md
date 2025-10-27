# 🚀 Quick Start Guide - Secure Login System GUI

## Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install argon2-cffi cryptography
```

### Step 2: Run the Application
**Windows:**
```bash
python gui_login.py
```
or double-click `start_gui.bat`

**Linux/Mac:**
```bash
python3 gui_login.py
```
or run `./start_gui.sh`

### Step 3: Create Your Account!
Click "CREATE NEW ACCOUNT" and fill in the required fields.

---

## 📝 Quick Reference

### Password Requirements
- ✓ Minimum 12 characters
- ✓ At least 1 uppercase letter (A-Z)
- ✓ At least 1 lowercase letter (a-z)
- ✓ At least 1 number (0-9)
- ✓ At least 1 special character (!@#$%^&*)

**Example of a good password:**
`MySecure123!Pass`

### Username Requirements
- ✓ 3-20 characters
- ✓ Letters, numbers, and underscores only
- ✓ Must start with a letter

**Examples:**
- ✓ `john_doe`
- ✓ `alice123`
- ✗ `ab` (too short)
- ✗ `123user` (starts with number)

---

## 🎯 Common Tasks

### Creating an Account
1. Click "CREATE NEW ACCOUNT"
2. Fill in:
   - Username
   - Email
   - Full Name
   - Password
3. Optional: Add phone and date of birth
4. Click "CREATE ACCOUNT"

### Logging In
1. Enter username and password
2. Click "LOGIN" or press Enter
3. You'll be taken to the dashboard

### Viewing Your Profile
1. Log in
2. Click "VIEW PROFILE" on the dashboard
3. See all your account information

### Changing Password
1. Log in
2. Click "CHANGE PASSWORD" on the dashboard
3. Enter current password
4. Enter new password (must meet requirements)
5. Confirm new password
6. Click "CHANGE PASSWORD"
7. You'll be logged out - login again with new password

### Logging Out
Click the "Logout" button in the top-right corner of the dashboard.

---

## 🔒 Security Features

- **Password Hashing**: Argon2id (industry standard)
- **Data Encryption**: AES-256-GCM (military grade)
- **Session Management**: Secure token-based sessions
- **Brute Force Protection**: Account lockout after failed attempts
- **PII Protection**: All sensitive data encrypted at rest

---

## ❓ Troubleshooting

### "Module not found" error
```bash
pip install argon2-cffi cryptography
```

### GUI doesn't appear
- **Windows/Mac**: tkinter should be pre-installed
- **Linux**: `sudo apt-get install python3-tk`

### Can't login after password change
Make sure you're using the NEW password, not the old one!

### Forgot password
Currently, there's no password recovery feature (this is a demo). You'll need to create a new account or contact your administrator.

---

## 📚 Documentation

- **Full Documentation**: See `GUI_README.md`
- **Visual Guide**: See `GUI_VISUAL_GUIDE.md`
- **Original CLI Version**: Run `python main.py`

---

## 🎨 What You'll See

### Main Screens
1. **Login Screen** - Enter credentials
2. **Sign Up Screen** - Create new account
3. **Dashboard** - Access profile and settings
4. **Profile Modal** - View account details
5. **Change Password Modal** - Update password

### Color Coding
- **Blue** - Primary actions
- **Green** - Success/Create actions
- **Yellow** - Security/Warning actions
- **Red** - Logout/Destructive actions
- **Gray** - Secondary actions

---

## ⚡ Tips & Tricks

1. **Press Enter** to submit the login form quickly
2. **Use Tab** to navigate between form fields
3. **Required fields** are marked with an asterisk (*)
4. **Hover over buttons** to see the interactive effect
5. **Password fields** always show bullets (•) for security

---

## 🎓 Example Workflow

### First Time User
```
1. Launch application
2. Click "CREATE NEW ACCOUNT"
3. Enter: johndoe, john@email.com, John Doe, MySecure123!Pass
4. Click "CREATE ACCOUNT"
5. Back at login, enter: johndoe, MySecure123!Pass
6. Click "LOGIN"
7. Explore dashboard!
```

### Returning User
```
1. Launch application
2. Enter your username and password
3. Click "LOGIN"
4. Access your profile or change password as needed
```

---

## 📞 Need More Help?

- Read the full documentation in `GUI_README.md`
- Check the visual guide in `GUI_VISUAL_GUIDE.md`
- Review error messages carefully - they provide helpful hints!

---

**Enjoy your secure login experience!** 🎉🔐