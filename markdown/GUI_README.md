# Secure Login System - GUI Documentation

## Overview

This GUI application provides a modern, user-friendly interface for the Secure Login System. It implements all the security features of the command-line version with an intuitive graphical interface built using Python's tkinter library.

## Features

### 🔐 Security Features
- **Argon2id Password Hashing** - Industry-standard password hashing
- **AES-256-GCM Encryption** - Military-grade encryption for sensitive data
- **Session Management** - Secure session token handling
- **Account Lockout Protection** - Protection against brute force attacks
- **Password Strength Validation** - Enforces strong password requirements

### 🎨 User Interface Features
- **Modern Design** - Clean, professional interface with custom styling
- **Intuitive Navigation** - Easy-to-use screens for all operations
- **Responsive Buttons** - Interactive hover effects for better UX
- **Modal Dialogs** - Popup windows for detailed information
- **Error Handling** - Clear, user-friendly error messages

## Installation

### Prerequisites
- Python 3.7 or higher
- Required packages (install using pip)

### Install Dependencies

```bash
pip install argon2-cffi cryptography
```

The GUI uses tkinter, which comes pre-installed with Python on most systems.

## Running the Application

### Start the GUI

```bash
python gui_login.py
```

Or on some systems:

```bash
python3 gui_login.py
```

## Using the Application

### 1. Login Screen

When you first launch the application, you'll see the login screen.

**Features:**
- Username input field
- Password input field (masked with bullets)
- LOGIN button
- CREATE NEW ACCOUNT button

**To Login:**
1. Enter your username
2. Enter your password
3. Click the LOGIN button or press Enter
4. On success, you'll be redirected to the dashboard

### 2. Sign Up Screen

Click "CREATE NEW ACCOUNT" from the login screen.

**Required Fields (marked with *):**
- Username - Must be 3-20 characters, alphanumeric and underscores only
- Email - Must be a valid email address
- Full Name - Your full name
- Password - Must meet strength requirements:
  - At least 12 characters
  - At least one uppercase letter
  - At least one lowercase letter
  - At least one number
  - At least one special character

**Optional Fields:**
- Phone - Your phone number
- Date of Birth - Format: YYYY-MM-DD (e.g., 1990-01-15)

**To Sign Up:**
1. Fill in all required fields
2. Optionally fill in phone and date of birth
3. Click "CREATE ACCOUNT"
4. On success, you'll be redirected to the login screen

### 3. Dashboard

After logging in, you'll see the main dashboard with two main options:

#### View Profile
- Click "VIEW PROFILE" to see your account information
- Opens a modal window displaying:
  - Username
  - Email (decrypted)
  - Full Name (decrypted)
  - Phone (decrypted, if provided)
  - Date of Birth (decrypted, if provided)
  - Account status
  - Email verification status
  - Account creation date
  - Last login timestamp

#### Change Password
- Click "CHANGE PASSWORD" to update your password
- Opens a modal window with three fields:
  - Current Password
  - New Password
  - Confirm New Password
- New password must meet strength requirements
- On success, you'll be logged out and need to login again with the new password

### 4. Logout

Click the "Logout" button in the top-right corner of the dashboard to log out securely.

## Color Scheme

The application uses a professional color palette:
- **Primary Blue** (#007bff) - Main actions, headers
- **Success Green** (#28a745) - Positive actions
- **Danger Red** (#dc3545) - Logout, destructive actions
- **Warning Yellow** (#ffc107) - Security-related actions
- **Dark** (#343a40) - Text
- **Light Gray** (#f8f9fa) - Backgrounds

## Security Notes

### Password Requirements
Passwords must contain:
- Minimum 12 characters
- At least 1 uppercase letter (A-Z)
- At least 1 lowercase letter (a-z)
- At least 1 number (0-9)
- At least 1 special character (!@#$%^&*()_+-=[]{}|;:,.<>?)

### Username Requirements
- 3-20 characters long
- Letters, numbers, and underscores only
- Must start with a letter

### Email Requirements
- Must be a valid email format
- Example: user@example.com

## File Structure

```
Cyber_login_assignment/
├── gui_login.py           # GUI application (this file)
├── main.py                # Core secure login system
├── secure_login.db        # SQLite database (created automatically)
├── master.key             # Encryption key (created automatically)
└── GUI_README.md          # This documentation
```

## Troubleshooting

### "Module not found" errors
Install missing dependencies:
```bash
pip install argon2-cffi cryptography
```

### Database locked errors
- Close any other instances of the application
- Make sure no other program is accessing `secure_login.db`

### GUI doesn't appear
- Make sure tkinter is installed (comes with Python on most systems)
- On Linux, you may need to install: `sudo apt-get install python3-tk`

### Window appears off-screen
- The window should auto-center on launch
- Try maximizing the window or moving it with Alt+Space+M (Windows)

## Keyboard Shortcuts

- **Enter** - Submit login form (when password field is focused)
- **Alt+F4** - Close application (Windows)
- **Cmd+Q** - Close application (macOS)

## Technical Details

### Architecture
- **Frontend**: tkinter with custom widget classes
- **Backend**: SecureLoginSystem from main.py
- **Database**: SQLite with encrypted PII
- **Encryption**: AES-256-GCM for data, Argon2id for passwords

### Custom Components
- **ModernButton**: Custom styled button with hover effects
- **create_labeled_entry**: Helper for consistent form fields
- **Modal dialogs**: Popup windows for detailed views

### Data Flow
1. User enters credentials → GUI validates input
2. GUI calls SecureLoginSystem methods
3. System performs cryptographic operations
4. Results returned to GUI for display
5. GUI updates interface accordingly

## Development

To modify or extend the GUI:

1. **Add new screens**: Create new methods following the pattern:
   ```python
   def show_new_screen(self):
       self.clear_window()
       # Build your UI
   ```

2. **Add new features**: Extend the SecureLoginSystem class in main.py
   and add corresponding GUI elements in gui_login.py

3. **Customize styling**: Modify the `colors` dictionary in `__init__`

## Support

For issues or questions:
1. Check this documentation
2. Review error messages carefully
3. Ensure all dependencies are installed
4. Verify database file permissions

## License

This is a demonstration project for educational purposes.

---

**Built with Security in Mind** 🔒

Features industry-standard security practices including:
- Argon2id password hashing (winner of Password Hashing Competition)
- AES-256-GCM authenticated encryption
- Session token management
- Protection against common attacks (SQL injection, brute force, etc.)