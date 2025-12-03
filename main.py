"""
Secure Login System - Cybersecurity Project
Implements industry-standard security practices for authentication
"""

import os
import hashlib
import secrets
import json
import sqlite3
from datetime import datetime, timedelta
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import re
import base64
import requests

# Initialize password hasher with Argon2id
ph = PasswordHasher(
    time_cost=3,        # Number of iterations
    memory_cost=65536,  # Memory usage in KiB (64 MB)
    parallelism=4,      # Number of parallel threads
    hash_len=32,        # Length of hash in bytes
    salt_len=16         # Length of salt in bytes
)

class SecureLoginSystem:
    def __init__(self, db_path='secure_login.db'):
        self.db_path = db_path
        self.master_key = self._get_or_create_master_key()
        self.cipher = AESGCM(self.master_key)
        self._initialize_database()
    
    def _get_or_create_master_key(self):
        """Get or create master encryption key (in production, use HSM/KMS)"""
        key_file = 'master.key'
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            # Generate 256-bit key
            key = AESGCM.generate_key(bit_length=256)
            with open(key_file, 'wb') as f:
                f.write(key)
            # In production: secure file permissions, use HSM
            os.chmod(key_file, 0o600)
            return key
    
    def _initialize_database(self):
        """Create database tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                email_hash TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                encrypted_email TEXT NOT NULL,
                encrypted_full_name TEXT NOT NULL,
                encrypted_phone TEXT,
                encrypted_dob TEXT,
                account_status TEXT DEFAULT 'unverified',
                email_verified INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                last_login TEXT,
                failed_login_attempts INTEGER DEFAULT 0,
                lockout_until TEXT
            )
        ''')
        
        # Login attempts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS login_attempts (
                attempt_id TEXT PRIMARY KEY,
                user_id TEXT,
                username_attempted TEXT,
                ip_address TEXT,
                attempt_time TEXT NOT NULL,
                success INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                token_hash TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                last_activity TEXT NOT NULL,
                ip_address TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # MFA codes table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mfa_codes (
                code_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                code_hash TEXT NOT NULL,
                code_type TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                used INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Password reset tokens table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS password_reset_tokens (
                token_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                token_hash TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                used INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _encrypt_data(self, data):
        """Encrypt data using AES-256-GCM"""
        if not data:
            return None
        # Generate random 96-bit nonce
        nonce = os.urandom(12)
        # Encrypt data
        ciphertext = self.cipher.encrypt(nonce, data.encode(), None)
        # Return nonce + ciphertext, base64 encoded
        return base64.b64encode(nonce + ciphertext).decode()
    
    def _decrypt_data(self, encrypted_data):
        """Decrypt data using AES-256-GCM"""
        if not encrypted_data:
            return None
        # Decode from base64
        data = base64.b64decode(encrypted_data)
        # Extract nonce (first 12 bytes) and ciphertext
        nonce = data[:12]
        ciphertext = data[12:]
        # Decrypt
        plaintext = self.cipher.decrypt(nonce, ciphertext, None)
        return plaintext.decode()
    
    def _hash_email(self, email):
        """Create SHA-256 hash of email for indexing"""
        return hashlib.sha256(email.lower().encode()).hexdigest()
    
    def _validate_password_strength(self, password):
        """Validate password meets security requirements"""
        if len(password) < 12:
            return False, "Password must be at least 12 characters"
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain uppercase letter"
        if not re.search(r'[a-z]', password):
            return False, "Password must contain lowercase letter"
        if not re.search(r'\d', password):
            return False, "Password must contain number"
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "Password must contain special character"
        
        # Check against common passwords (simplified)
        common_passwords = ['password123', 'Password123!', '123456789012']
        if password in common_passwords:
            return False, "Password is too common"
        
        return True, "Password is strong"
    
    def _validate_username(self, username):
        """Validate username format"""
        if not 3 <= len(username) <= 20:
            return False, "Username must be 3-20 characters"
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            return False, "Username can only contain letters, numbers, and underscores"
        return True, "Username is valid"
    
    def _validate_email(self, email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Invalid email format"
        return True, "Email is valid"
    
    def signup(self, username, email, password, full_name, phone=None, dob=None):
        """Register a new user with secure password hashing and PII encryption"""
        # Validate inputs
        valid, msg = self._validate_username(username)
        if not valid:
            return False, msg
        
        valid, msg = self._validate_email(email)
        if not valid:
            return False, msg
        
        valid, msg = self._validate_password_strength(password)
        if not valid:
            return False, msg
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Check if username or email already exists
            email_hash = self._hash_email(email)
            cursor.execute('SELECT user_id FROM users WHERE username = ? OR email_hash = ?', 
                          (username, email_hash))
            if cursor.fetchone():
                return False, "Username or email already exists"
            
            # Generate user ID
            user_id = secrets.token_urlsafe(16)
            
            # Hash password with Argon2id (automatically generates salt)
            password_hash = ph.hash(password)
            
            # Encrypt PII
            encrypted_email = self._encrypt_data(email)
            encrypted_full_name = self._encrypt_data(full_name)
            encrypted_phone = self._encrypt_data(phone) if phone else None
            encrypted_dob = self._encrypt_data(dob) if dob else None
            
            # Current timestamp
            now = datetime.utcnow().isoformat()
            
            # Insert user
            cursor.execute('''
                INSERT INTO users (
                    user_id, username, email_hash, password_hash,
                    encrypted_email, encrypted_full_name, encrypted_phone, encrypted_dob,
                    account_status, email_verified, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'unverified', 0, ?, ?)
            ''', (user_id, username, email_hash, password_hash,
                  encrypted_email, encrypted_full_name, encrypted_phone, encrypted_dob,
                  now, now))
            
            conn.commit()
            
            # In production: send verification email here
            print(f"\n[INFO] Verification email would be sent to: {email}")
            print(f"[INFO] User registered successfully with ID: {user_id}")
            
            return True, f"Account created successfully! User ID: {user_id}"
        
        except Exception as e:
            conn.rollback()
            return False, f"Registration failed: {str(e)}"
        finally:
            conn.close()
    
    def login(self, username, password, ip_address='127.0.0.1', mfa_code=None):
        """Authenticate user with rate limiting and lockout"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        attempt_id = secrets.token_urlsafe(16)
        now = datetime.utcnow()
        
        try:
            # Fetch user data
            cursor.execute('''
                SELECT user_id, password_hash, account_status, 
                       failed_login_attempts, lockout_until, last_login
                FROM users WHERE username = ?
            ''', (username,))
            
            user = cursor.fetchone()
            
            # Check if account is locked
            if user and user[4]:  # lockout_until
                lockout_time = datetime.fromisoformat(user[4])
                if now < lockout_time:
                    remaining = (lockout_time - now).seconds // 60
                    return False, f"Account locked. Try again in {remaining} minutes"
                else:
                    # Reset lockout
                    cursor.execute('''
                        UPDATE users 
                        SET failed_login_attempts = 0, lockout_until = NULL
                        WHERE username = ?
                    ''', (username,))
            
            # Verify password
            if user:
                try:
                    # Constant-time password verification
                    ph.verify(user[1], password)
                    
                    # Check if password needs rehashing (parameters changed)
                    if ph.check_needs_rehash(user[1]):
                        new_hash = ph.hash(password)
                        cursor.execute(
                            'UPDATE users SET password_hash = ? WHERE user_id = ?',
                            (new_hash, user[0])
                        )
                    
                    # Check if MFA is required
                    if not mfa_code:
                        # Generate and send MFA code
                        conn.commit()  # Commit password verification first
                        conn.close()
                        
                        # Try SMS first if phone available, fallback to email
                        cursor_temp = sqlite3.connect(self.db_path).cursor()
                        cursor_temp.execute('SELECT encrypted_phone FROM users WHERE user_id = ?', (user[0],))
                        phone_result = cursor_temp.fetchone()
                        cursor_temp.connection.close()
                        
                        has_phone = phone_result and phone_result[0]
                        mfa_method = 'sms' if has_phone else 'email'
                        
                        mfa_success, mfa_message = self.generate_mfa_code(user[0], 'login', mfa_method)
                        if mfa_success:
                            return True, {
                                'message': mfa_message,
                                'requires_mfa': True,
                                'mfa_method': mfa_method,
                                'user_id': user[0]
                            }
                        else:
                            return False, f"Failed to send MFA code: {mfa_message}"
                    else:
                        # Verify MFA code (determine method based on user data)
                        cursor_temp = sqlite3.connect(self.db_path).cursor()
                        cursor_temp.execute('SELECT encrypted_phone FROM users WHERE user_id = ?', (user[0],))
                        phone_result = cursor_temp.fetchone()
                        cursor_temp.connection.close()
                        
                        has_phone = phone_result and phone_result[0]
                        mfa_method = 'sms' if has_phone else 'email'
                        
                        mfa_valid, mfa_msg = self.verify_mfa_code(user[0], mfa_code, 'login', mfa_method)
                        if not mfa_valid:
                            conn.commit()
                            return False, mfa_msg
                    
                    # Successful login (with MFA if required)
                    cursor.execute('''
                        UPDATE users 
                        SET failed_login_attempts = 0, lockout_until = NULL, 
                            last_login = ?
                        WHERE user_id = ?
                    ''', (now.isoformat(), user[0]))
                    
                    # Log successful attempt
                    cursor.execute('''
                        INSERT INTO login_attempts 
                        (attempt_id, user_id, username_attempted, ip_address, 
                         attempt_time, success)
                        VALUES (?, ?, ?, ?, ?, 1)
                    ''', (attempt_id, user[0], username, ip_address, now.isoformat()))
                    
                    # Create session
                    session_token = self._create_session(user[0], ip_address, cursor)
                    
                    conn.commit()
                    return True, {
                        'message': 'Login successful',
                        'user_id': user[0],
                        'session_token': session_token
                    }
                
                except VerifyMismatchError:
                    # Failed login - increment counter
                    failed_attempts = user[3] + 1
                    
                    # Lock account after 5 failed attempts
                    if failed_attempts >= 5:
                        lockout_until = (now + timedelta(minutes=30)).isoformat()
                        cursor.execute('''
                            UPDATE users 
                            SET failed_login_attempts = ?, lockout_until = ?
                            WHERE user_id = ?
                        ''', (failed_attempts, lockout_until, user[0]))
                        result_msg = "Account locked due to multiple failed attempts"
                    else:
                        cursor.execute('''
                            UPDATE users 
                            SET failed_login_attempts = ?
                            WHERE user_id = ?
                        ''', (failed_attempts, user[0]))
                        result_msg = "Invalid credentials"
                    
                    # Log failed attempt
                    cursor.execute('''
                        INSERT INTO login_attempts 
                        (attempt_id, user_id, username_attempted, ip_address, 
                         attempt_time, success)
                        VALUES (?, ?, ?, ?, ?, 0)
                    ''', (attempt_id, user[0], username, ip_address, now.isoformat()))
                    
                    conn.commit()
                    return False, result_msg
            else:
                # User not found - log attempt with no user_id
                cursor.execute('''
                    INSERT INTO login_attempts 
                    (attempt_id, user_id, username_attempted, ip_address, 
                     attempt_time, success)
                    VALUES (?, NULL, ?, ?, ?, 0)
                ''', (attempt_id, username, ip_address, now.isoformat()))
                conn.commit()
                
                # Generic message to prevent username enumeration
                return False, "Invalid credentials"
        
        except Exception as e:
            conn.rollback()
            return False, f"Login failed: {str(e)}"
        finally:
            conn.close()
    
    def _create_session(self, user_id, ip_address, cursor):
        """Create secure session token"""
        session_id = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(session_id.encode()).hexdigest()
        now = datetime.utcnow()
        expires_at = now + timedelta(hours=24)
        
        cursor.execute('''
            INSERT INTO sessions 
            (session_id, user_id, token_hash, created_at, expires_at, 
             last_activity, ip_address)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (secrets.token_urlsafe(16), user_id, token_hash, 
              now.isoformat(), expires_at.isoformat(), now.isoformat(), ip_address))
        
        return session_id
    
    def get_user_info(self, user_id):
        """Retrieve and decrypt user information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT username, encrypted_email, encrypted_full_name, 
                       encrypted_phone, encrypted_dob, account_status, 
                       email_verified, created_at, last_login
                FROM users WHERE user_id = ?
            ''', (user_id,))
            
            user = cursor.fetchone()
            if not user:
                return None
            
            return {
                'username': user[0],
                'email': self._decrypt_data(user[1]),
                'full_name': self._decrypt_data(user[2]),
                'phone': self._decrypt_data(user[3]) if user[3] else None,
                'dob': self._decrypt_data(user[4]) if user[4] else None,
                'account_status': user[5],
                'email_verified': bool(user[6]),
                'created_at': user[7],
                'last_login': user[8]
            }
        finally:
            conn.close()
    
    def change_password(self, user_id, old_password, new_password):
        """Change user password with verification"""
        # Validate new password
        valid, msg = self._validate_password_strength(new_password)
        if not valid:
            return False, msg
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Verify old password
            cursor.execute('SELECT password_hash FROM users WHERE user_id = ?', (user_id,))
            result = cursor.fetchone()
            
            if not result:
                return False, "User not found"
            
            try:
                ph.verify(result[0], old_password)
            except VerifyMismatchError:
                return False, "Current password is incorrect"
            
            # Hash new password
            new_hash = ph.hash(new_password)
            
            # Update password
            cursor.execute('''
                UPDATE users 
                SET password_hash = ?, updated_at = ?
                WHERE user_id = ?
            ''', (new_hash, datetime.utcnow().isoformat(), user_id))
            
            # Invalidate all sessions
            cursor.execute('DELETE FROM sessions WHERE user_id = ?', (user_id,))
            
            conn.commit()
            return True, "Password changed successfully. Please login again."
        
        except Exception as e:
            conn.rollback()
            return False, f"Password change failed: {str(e)}"
        finally:
            conn.close()
    
    def _send_email_simulation(self, email, subject, body):
        """Simulate email sending by writing to local files
        TODO: Replace with actual email API provided by professor
        """
        # Create emails directory if it doesn't exist
        os.makedirs('emails', exist_ok=True)
        
        # Generate filename based on email and timestamp
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        filename = f"emails/{email.replace('@', '_at_').replace('.', '_')}_{timestamp}.txt"
        
        with open(filename, 'w') as f:
            f.write(f"To: {email}\n")
            f.write(f"Subject: {subject}\n")
            f.write(f"Time: {datetime.utcnow().isoformat()}\n")
            f.write("\n" + body)
        
        print(f"[EMAIL SIMULATION] Email saved to: {filename}")
        return True
    
    def generate_mfa_code(self, user_id, code_type='login', mfa_method='email'):
        """Generate MFA code for user (email or SMS)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get user data
            cursor.execute('SELECT encrypted_email, encrypted_phone FROM users WHERE user_id = ?', (user_id,))
            result = cursor.fetchone()
            if not result:
                return False, "User not found"
            
            email = self._decrypt_data(result[0])
            phone = self._decrypt_data(result[1]) if result[1] else None
            
            if mfa_method == 'sms':
                if not phone:
                    return False, "No phone number registered for SMS MFA"
                return self._send_sms_mfa(phone)
            else:
                # Email MFA (existing functionality)
                return self._send_email_mfa(user_id, email, code_type)
        
        except Exception as e:
            return False, f"Failed to generate MFA code: {str(e)}"
        finally:
            conn.close()
    
    def _send_sms_mfa(self, phone):
        """Send SMS MFA code using professor's API"""
        try:
            # Clean phone number (remove any formatting)
            clean_phone = re.sub(r'[^0-9]', '', phone)
            
            # Call SMS setup API
            setup_url = f"https://wa-ocu-mfa-fre6d6guhve2afcw.centralus-01.azurewebsites.net/mfa/setup/sms/{clean_phone}"
            response = requests.get(setup_url, timeout=10)
            
            if response.status_code == 200:
                return True, f"SMS verification code sent to {phone[:3]}***{phone[-4:]}"
            else:
                return False, f"Failed to send SMS: HTTP {response.status_code}"
        
        except requests.RequestException as e:
            return False, f"SMS service error: {str(e)}"
        except Exception as e:
            return False, f"Failed to send SMS: {str(e)}"
    
    def _send_email_mfa(self, user_id, email, code_type):
        """Send email MFA code (existing functionality)"""
        # Generate 6-digit code
        code = f"{secrets.randbelow(1000000):06d}"
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Clean up old codes
            cursor.execute('DELETE FROM mfa_codes WHERE user_id = ? AND code_type = ?', 
                          (user_id, code_type))
            
            # Store new code
            code_id = secrets.token_urlsafe(16)
            now = datetime.utcnow()
            expires_at = now + timedelta(minutes=10)  # Code expires in 10 minutes
            
            cursor.execute('''
                INSERT INTO mfa_codes 
                (code_id, user_id, code_hash, code_type, created_at, expires_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (code_id, user_id, code_hash, code_type, now.isoformat(), expires_at.isoformat()))
            
            # Send email with code
            subject = f"Your {code_type.title()} Verification Code"
            body = f"""Your verification code is: {code}

This code will expire in 10 minutes.
If you didn't request this code, please ignore this email.

For security, never share this code with anyone."""
            
            self._send_email_simulation(email, subject, body)
            
            conn.commit()
            return True, f"Verification code sent to {email[:3]}***{email.split('@')[1]}"
        
        except Exception as e:
            conn.rollback()
            return False, f"Failed to generate email MFA code: {str(e)}"
        finally:
            conn.close()
    
    def verify_mfa_code(self, user_id, code, code_type='login', mfa_method='email'):
        """Verify MFA code (email or SMS)"""
        if mfa_method == 'sms':
            return self._verify_sms_mfa(user_id, code)
        else:
            return self._verify_email_mfa(user_id, code, code_type)
    
    def _verify_sms_mfa(self, user_id, code):
        """Verify SMS MFA code using professor's API"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get user phone
            cursor.execute('SELECT encrypted_phone FROM users WHERE user_id = ?', (user_id,))
            result = cursor.fetchone()
            if not result or not result[0]:
                return False, "No phone number found"
            
            phone = self._decrypt_data(result[0])
            clean_phone = re.sub(r'[^0-9]', '', phone)
            
            # Verify code with API
            verify_url = "https://wa-ocu-mfa-fre6d6guhve2afcw.centralus-01.azurewebsites.net/mfa/verify/sms"
            payload = {
                "id": clean_phone,
                "code": code
            }
            
            response = requests.post(verify_url, json=payload, timeout=10)
            
            if response.status_code == 200:
                # Check if verification was successful
                result_text = response.text.strip().lower()
                if result_text == 'true':
                    return True, "SMS code verified successfully"
                else:
                    return False, "Invalid SMS verification code"
            else:
                return False, f"SMS verification failed: HTTP {response.status_code}"
        
        except requests.RequestException as e:
            return False, f"SMS verification service error: {str(e)}"
        except Exception as e:
            return False, f"SMS verification failed: {str(e)}"
        finally:
            conn.close()
    
    def _verify_email_mfa(self, user_id, code, code_type):
        """Verify email MFA code (existing functionality)"""
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Find valid code
            cursor.execute('''
                SELECT code_id, expires_at FROM mfa_codes 
                WHERE user_id = ? AND code_hash = ? AND code_type = ? AND used = 0
            ''', (user_id, code_hash, code_type))
            
            result = cursor.fetchone()
            if not result:
                return False, "Invalid or expired verification code"
            
            # Check if code is expired
            expires_at = datetime.fromisoformat(result[1])
            if datetime.utcnow() > expires_at:
                return False, "Verification code has expired"
            
            # Mark code as used
            cursor.execute('UPDATE mfa_codes SET used = 1 WHERE code_id = ?', (result[0],))
            
            conn.commit()
            return True, "Email code verified successfully"
        
        except Exception as e:
            conn.rollback()
            return False, f"Email code verification failed: {str(e)}"
        finally:
            conn.close()
    
    def initiate_password_reset(self, email, reset_method='auto'):
        """Initiate password reset process (SMS or email)"""
        email_hash = self._hash_email(email)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Find user by email
            cursor.execute('SELECT user_id, encrypted_phone FROM users WHERE email_hash = ?', (email_hash,))
            result = cursor.fetchone()
            
            if not result:
                # Don't reveal if email exists - security best practice
                return True, "If this email is registered, you will receive reset instructions"
            
            user_id, encrypted_phone = result
            phone = self._decrypt_data(encrypted_phone) if encrypted_phone else None
            
            # Determine reset method
            if reset_method == 'auto':
                reset_method = 'sms' if phone else 'email'
            elif reset_method == 'sms' and not phone:
                return False, "No phone number registered for SMS reset"
            
            if reset_method == 'sms':
                return self._send_sms_password_reset(phone)
            else:
                return self._send_email_password_reset(user_id, email)
        
        except Exception as e:
            return False, f"Password reset failed: {str(e)}"
        finally:
            conn.close()
    
    def _send_sms_password_reset(self, phone):
        """Send SMS password reset code using professor's API"""
        try:
            # Clean phone number
            clean_phone = re.sub(r'[^0-9]', '', phone)
            
            # Call SMS setup API for password reset
            setup_url = f"https://wa-ocu-mfa-fre6d6guhve2afcw.centralus-01.azurewebsites.net/mfa/setup/sms/{clean_phone}"
            response = requests.get(setup_url, timeout=10)
            
            if response.status_code == 200:
                return True, f"Password reset code sent to {phone[:3]}***{phone[-4:]}"
            else:
                return False, f"Failed to send SMS reset code: HTTP {response.status_code}"
        
        except requests.RequestException as e:
            return False, f"SMS service error: {str(e)}"
        except Exception as e:
            return False, f"Failed to send SMS reset code: {str(e)}"
    
    def _send_email_password_reset(self, user_id, email):
        """Send email password reset token (existing functionality)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Clean up old tokens
            cursor.execute('DELETE FROM password_reset_tokens WHERE user_id = ?', (user_id,))
            
            # Generate reset token
            reset_token = secrets.token_urlsafe(32)
            token_hash = hashlib.sha256(reset_token.encode()).hexdigest()
            
            token_id = secrets.token_urlsafe(16)
            now = datetime.utcnow()
            expires_at = now + timedelta(hours=1)  # Token expires in 1 hour
            
            cursor.execute('''
                INSERT INTO password_reset_tokens 
                (token_id, user_id, token_hash, created_at, expires_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (token_id, user_id, token_hash, now.isoformat(), expires_at.isoformat()))
            
            # Send reset email
            subject = "Password Reset Request"
            body = f"""You have requested a password reset.

Your reset token is: {reset_token}

This token will expire in 1 hour.
If you didn't request this reset, please ignore this email.

For security, never share this token with anyone."""
            
            self._send_email_simulation(email, subject, body)
            
            conn.commit()
            return True, "If this email is registered, you will receive reset instructions"
        
        except Exception as e:
            conn.rollback()
            return False, f"Email password reset failed: {str(e)}"
        finally:
            conn.close()
    
    def reset_password_with_code(self, email, reset_code, new_password, reset_method='auto'):
        """Reset password using SMS code or email token"""
        # Validate new password
        valid, msg = self._validate_password_strength(new_password)
        if not valid:
            return False, msg
        
        email_hash = self._hash_email(email)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Find user
            cursor.execute('SELECT user_id, encrypted_phone FROM users WHERE email_hash = ?', (email_hash,))
            result = cursor.fetchone()
            if not result:
                return False, "User not found"
            
            user_id, encrypted_phone = result
            phone = self._decrypt_data(encrypted_phone) if encrypted_phone else None
            
            # Determine reset method
            if reset_method == 'auto':
                reset_method = 'sms' if phone else 'email'
            
            # Verify reset code
            if reset_method == 'sms':
                code_valid, msg = self._verify_sms_reset_code(phone, reset_code)
            else:
                code_valid, msg = self._verify_email_reset_token(user_id, reset_code)
            
            if not code_valid:
                return False, msg
            
            # Hash new password
            new_hash = ph.hash(new_password)
            
            # Update password
            cursor.execute('''
                UPDATE users 
                SET password_hash = ?, updated_at = ?, failed_login_attempts = 0, lockout_until = NULL
                WHERE user_id = ?
            ''', (new_hash, datetime.utcnow().isoformat(), user_id))
            
            # Clean up reset tokens if email method
            if reset_method == 'email':
                cursor.execute('UPDATE password_reset_tokens SET used = 1 WHERE user_id = ?', (user_id,))
            
            # Invalidate all sessions
            cursor.execute('DELETE FROM sessions WHERE user_id = ?', (user_id,))
            
            conn.commit()
            return True, "Password reset successfully. Please login with your new password."
        
        except Exception as e:
            conn.rollback()
            return False, f"Password reset failed: {str(e)}"
        finally:
            conn.close()
    
    def _verify_sms_reset_code(self, phone, code):
        """Verify SMS password reset code using professor's API"""
        try:
            clean_phone = re.sub(r'[^0-9]', '', phone)
            
            # Verify code with API
            verify_url = "https://wa-ocu-mfa-fre6d6guhve2afcw.centralus-01.azurewebsites.net/mfa/verify/sms"
            payload = {
                "id": clean_phone,
                "code": code
            }
            
            response = requests.post(verify_url, json=payload, timeout=10)
            
            if response.status_code == 200:
                result_text = response.text.strip().lower()
                if result_text == 'true':
                    return True, "SMS reset code verified successfully"
                else:
                    return False, "Invalid SMS reset code"
            else:
                return False, f"SMS verification failed: HTTP {response.status_code}"
        
        except requests.RequestException as e:
            return False, f"SMS verification service error: {str(e)}"
        except Exception as e:
            return False, f"SMS verification failed: {str(e)}"
    
    def _verify_email_reset_token(self, user_id, reset_token):
        """Verify email reset token (existing functionality)"""
        token_hash = hashlib.sha256(reset_token.encode()).hexdigest()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Find valid token
            cursor.execute('''
                SELECT token_id, expires_at FROM password_reset_tokens 
                WHERE user_id = ? AND token_hash = ? AND used = 0
            ''', (user_id, token_hash))
            
            result = cursor.fetchone()
            if not result:
                return False, "Invalid or expired reset token"
            
            # Check if token is expired
            expires_at = datetime.fromisoformat(result[1])
            if datetime.utcnow() > expires_at:
                return False, "Reset token has expired"
            
            return True, "Email reset token verified successfully"
        
        except Exception as e:
            return False, f"Email token verification failed: {str(e)}"
        finally:
            conn.close()
    
    def _reset_password_by_phone(self, phone, new_password):
        """Reset password using phone number (after SMS verification)"""
        # Validate new password
        valid, msg = self._validate_password_strength(new_password)
        if not valid:
            return False, msg
        
        clean_phone = re.sub(r'[^0-9]', '', phone)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Find user by phone number
            cursor.execute('SELECT user_id FROM users WHERE encrypted_phone IS NOT NULL')
            users = cursor.fetchall()
            
            user_id = None
            for (uid,) in users:
                cursor.execute('SELECT encrypted_phone FROM users WHERE user_id = ?', (uid,))
                result = cursor.fetchone()
                if result and result[0]:
                    stored_phone = self._decrypt_data(result[0])
                    if stored_phone and re.sub(r'[^0-9]', '', stored_phone) == clean_phone:
                        user_id = uid
                        break
            
            if not user_id:
                return False, "Phone number not found"
            
            # Hash new password
            new_hash = ph.hash(new_password)
            
            # Update password
            cursor.execute('''
                UPDATE users 
                SET password_hash = ?, updated_at = ?, failed_login_attempts = 0, lockout_until = NULL
                WHERE user_id = ?
            ''', (new_hash, datetime.utcnow().isoformat(), user_id))
            
            # Invalidate all sessions
            cursor.execute('DELETE FROM sessions WHERE user_id = ?', (user_id,))
            
            conn.commit()
            return True, "Password reset successfully. Please login with your new password."
        
        except Exception as e:
            conn.rollback()
            return False, f"Password reset failed: {str(e)}"
        finally:
            conn.close()
    
    # Keep backward compatibility
    def reset_password_with_token(self, email, reset_token, new_password):
        """Legacy method for backward compatibility"""
        return self.reset_password_with_code(email, reset_token, new_password, 'email')


# Demo/Testing Functions
def print_menu():
    print("\n" + "="*50)
    print("SECURE LOGIN SYSTEM - DEMO")
    print("="*50)
    print("1. Sign Up")
    print("2. Login")
    print("3. View User Info (requires login)")
    print("4. Change Password (requires login)")
    print("5. Exit")
    print("="*50)

def main():
    system = SecureLoginSystem()
    current_user = None
    
    print("\n✓ Secure Login System Initialized")
    print("✓ Using Argon2id for password hashing")
    print("✓ Using AES-256-GCM for PII encryption")
    
    while True:
        print_menu()
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == '1':
            print("\n--- SIGN UP ---")
            username = input("Username: ").strip()
            email = input("Email: ").strip()
            password = input("Password: ").strip()
            full_name = input("Full Name: ").strip()
            phone = input("Phone (optional): ").strip() or None
            dob = input("Date of Birth (YYYY-MM-DD, optional): ").strip() or None
            
            success, message = system.signup(username, email, password, full_name, phone, dob)
            print(f"\n{'✓' if success else '✗'} {message}")
        
        elif choice == '2':
            print("\n--- LOGIN ---")
            username = input("Username: ").strip()
            password = input("Password: ").strip()
            
            success, result = system.login(username, password)
            if success:
                current_user = result['user_id']
                print(f"\n✓ {result['message']}")
                print(f"Session Token: {result['session_token'][:20]}...")
            else:
                print(f"\n✗ {result}")
        
        elif choice == '3':
            if not current_user:
                print("\n✗ Please login first")
                continue
            
            print("\n--- USER INFORMATION ---")
            user_info = system.get_user_info(current_user)
            if user_info:
                print(f"Username: {user_info['username']}")
                print(f"Email: {user_info['email']}")
                print(f"Full Name: {user_info['full_name']}")
                print(f"Phone: {user_info['phone'] or 'N/A'}")
                print(f"DOB: {user_info['dob'] or 'N/A'}")
                print(f"Status: {user_info['account_status']}")
                print(f"Email Verified: {'Yes' if user_info['email_verified'] else 'No'}")
                print(f"Account Created: {user_info['created_at']}")
                print(f"Last Login: {user_info['last_login'] or 'N/A'}")
            else:
                print("\n✗ User not found")
        
        elif choice == '4':
            if not current_user:
                print("\n✗ Please login first")
                continue
            
            print("\n--- CHANGE PASSWORD ---")
            old_password = input("Current Password: ").strip()
            new_password = input("New Password: ").strip()
            confirm_password = input("Confirm New Password: ").strip()
            
            if new_password != confirm_password:
                print("\n✗ Passwords do not match")
                continue
            
            success, message = system.change_password(current_user, old_password, new_password)
            print(f"\n{'✓' if success else '✗'} {message}")
            
            if success:
                current_user = None  # User needs to login again
        
        elif choice == '5':
            print("\n Goodbye!")
            break
        
        else:
            print("\n✗ Invalid choice. Please enter 1-5.")


if __name__ == "__main__":
    main()