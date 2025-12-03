"""
GUI for Secure Login System
Modern graphical interface using tkinter with custom styling
"""

import tkinter as tk
from tkinter import messagebox
from main import SecureLoginSystem


class ModernButton(tk.Button):
    """Custom styled button"""

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            **kwargs,
        )
        self.default_bg = kwargs.get("bg", "#007bff")
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def on_enter(self, e):
        self["background"] = self.lighten_color(self.default_bg)

    def on_leave(self, e):
        self["background"] = self.default_bg

    def lighten_color(self, color):
        """Lighten a hex color"""
        if color.startswith("#"):
            r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
            r = min(255, r + 30)
            g = min(255, g + 30)
            b = min(255, b + 30)
            return f"#{r:02x}{g:02x}{b:02x}"
        return color


class LoginGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Secure Login System")
        self.root.geometry("900x600")
        self.root.resizable(False, False)

        # Initialize the secure login system
        self.system = SecureLoginSystem()
        self.current_user = None
        self.session_token = None

        # Color scheme
        self.colors = {
            "primary": "#007bff",
            "success": "#28a745",
            "danger": "#dc3545",
            "warning": "#ffc107",
            "dark": "#343a40",
            "light": "#f8f9fa",
            "white": "#ffffff",
            "gray": "#6c757d",
        }

        # Configure root window
        self.root.configure(bg=self.colors["light"])

        # Show login screen
        self.show_login_screen()

    def clear_window(self):
        """Clear all widgets from the window"""
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_header(self, parent, title):
        """Create a header section"""
        header_frame = tk.Frame(parent, bg=self.colors["primary"], height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        title_label = tk.Label(
            header_frame,
            text=title,
            font=("Segoe UI", 24, "bold"),
            bg=self.colors["primary"],
            fg=self.colors["white"],
        )
        title_label.pack(pady=20)

        return header_frame

    def create_labeled_entry(self, parent, label_text, show=None, row=0):
        """Create a labeled entry field"""
        label = tk.Label(
            parent,
            text=label_text,
            font=("Segoe UI", 11),
            bg=self.colors["white"],
            fg=self.colors["dark"],
            anchor="w",
        )
        label.grid(row=row, column=0, sticky="w", pady=(10, 5))

        entry = tk.Entry(
            parent, font=("Segoe UI", 11), relief=tk.SOLID, borderwidth=1, show=show
        )
        entry.grid(row=row + 1, column=0, sticky="ew", ipady=8)

        return entry

    def show_login_screen(self):
        """Display the login screen"""
        self.clear_window()

        # Header
        self.create_header(self.root, "🔐 Secure Login System")

        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors["light"])
        main_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=30)

        # Login card
        login_frame = tk.Frame(
            main_frame, bg=self.colors["white"], relief=tk.RAISED, borderwidth=2
        )
        login_frame.place(relx=0.5, rely=0.5, anchor="center", width=400, height=460)

        # Title
        title = tk.Label(
            login_frame,
            text="Login to Your Account",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors["white"],
            fg=self.colors["dark"],
        )
        title.pack(pady=(20, 10))

        # Subtitle
        subtitle = tk.Label(
            login_frame,
            text="Enter your credentials below",
            font=("Segoe UI", 9),
            bg=self.colors["white"],
            fg=self.colors["gray"],
        )
        subtitle.pack(pady=(0, 20))

        # Form frame
        form_frame = tk.Frame(login_frame, bg=self.colors["white"])
        form_frame.pack(padx=40, fill=tk.BOTH)
        form_frame.columnconfigure(0, weight=1)

        # Username
        self.login_username = self.create_labeled_entry(form_frame, "Username", row=0)

        # Password
        self.login_password = self.create_labeled_entry(
            form_frame, "Password", show="•", row=2
        )

        # Bind Enter key
        self.login_password.bind("<Return>", lambda e: self.handle_login())

        # Buttons frame
        buttons_frame = tk.Frame(login_frame, bg=self.colors["white"])
        buttons_frame.pack(pady=20, padx=40, fill=tk.X)

        # Login button
        login_btn = ModernButton(
            buttons_frame,
            text="LOGIN",
            bg=self.colors["primary"],
            fg=self.colors["white"],
            command=self.handle_login,
            height=2,
        )
        login_btn.pack(fill=tk.X, pady=(0, 10))

        # Sign up button
        signup_btn = ModernButton(
            buttons_frame,
            text="CREATE NEW ACCOUNT",
            bg=self.colors["success"],
            fg=self.colors["white"],
            command=self.show_signup_screen,
            height=2,
        )
        signup_btn.pack(fill=tk.X, pady=(0, 10))
        
        # Forgot password button
        forgot_btn = ModernButton(
            buttons_frame,
            text="FORGOT PASSWORD?",
            bg=self.colors["warning"],
            fg=self.colors["dark"],
            command=self.show_forgot_password,
            height=1,
        )
        forgot_btn.pack(fill=tk.X)

        # Footer info
        info_label = tk.Label(
            self.root,
            text="🔒 Secured with Argon2id & AES-256-GCM Encryption",
            font=("Segoe UI", 9),
            bg=self.colors["light"],
            fg=self.colors["gray"],
        )
        info_label.pack(side=tk.BOTTOM, pady=10)

    def handle_login(self):
        """Handle login button click"""
        username = self.login_username.get().strip()
        password = self.login_password.get().strip()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return

        success, result = self.system.login(username, password)

        if success:
            if result.get('requires_mfa'):
                # Show MFA verification dialog
                mfa_method = result.get('mfa_method', 'email')
                self.show_mfa_verification(username, password, result['user_id'], mfa_method)
            else:
                self.current_user = result["user_id"]
                self.session_token = result["session_token"]
                messagebox.showinfo("Success", result["message"])
                self.show_dashboard()
        else:
            messagebox.showerror("Login Failed", result)
            self.login_password.delete(0, tk.END)

    def show_signup_screen(self):
        """Display the signup screen"""
        self.clear_window()

        # Header
        self.create_header(self.root, "📝 Create New Account")

        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors["light"])
        main_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=30)

        # Signup card with fixed size
        signup_frame = tk.Frame(
            main_frame, bg=self.colors["white"], relief=tk.RAISED, borderwidth=2
        )
        signup_frame.place(relx=0.5, rely=0.5, anchor="center", width=500, height=520)

        # Title (fixed at top)
        title = tk.Label(
            signup_frame,
            text="Sign Up",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors["white"],
            fg=self.colors["dark"],
        )
        title.pack(pady=(15, 5))

        # Subtitle (fixed at top)
        subtitle = tk.Label(
            signup_frame,
            text="Fill in your details to create an account",
            font=("Segoe UI", 9),
            bg=self.colors["white"],
            fg=self.colors["gray"],
        )
        subtitle.pack(pady=(0, 10))

        # Create a frame for canvas and scrollbar
        scroll_container = tk.Frame(signup_frame, bg=self.colors["white"])
        scroll_container.pack(fill=tk.BOTH, expand=True, padx=20)

        # Create canvas
        canvas = tk.Canvas(
            scroll_container, bg=self.colors["white"], highlightthickness=0
        )
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Add scrollbar
        scrollbar = tk.Scrollbar(
            scroll_container, orient=tk.VERTICAL, command=canvas.yview
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Configure canvas
        canvas.configure(yscrollcommand=scrollbar.set)

        # Create frame inside canvas for content
        scrollable_frame = tk.Frame(canvas, bg=self.colors["white"])
        canvas_window = canvas.create_window(
            (0, 0), window=scrollable_frame, anchor="nw"
        )

        # Form frame
        form_frame = tk.Frame(scrollable_frame, bg=self.colors["white"])
        form_frame.pack(padx=20, pady=10, fill=tk.BOTH)
        form_frame.columnconfigure(0, weight=1)

        # Username
        self.signup_username = self.create_labeled_entry(
            form_frame, "Username *", row=0
        )

        # Email
        self.signup_email = self.create_labeled_entry(form_frame, "Email *", row=2)

        # Full Name
        self.signup_fullname = self.create_labeled_entry(
            form_frame, "Full Name *", row=4
        )

        # Password
        self.signup_password = self.create_labeled_entry(
            form_frame, "Password *", show="•", row=6
        )

        # Phone (optional)
        self.signup_phone = self.create_labeled_entry(
            form_frame, "Phone (optional)", row=8
        )

        # Date of Birth (optional)
        self.signup_dob = self.create_labeled_entry(
            form_frame, "Date of Birth (YYYY-MM-DD, optional)", row=10
        )

        # Buttons frame
        buttons_frame = tk.Frame(scrollable_frame, bg=self.colors["white"])
        buttons_frame.pack(pady=15, padx=20, fill=tk.X)

        # Create account button
        create_btn = ModernButton(
            buttons_frame,
            text="CREATE ACCOUNT",
            bg=self.colors["success"],
            fg=self.colors["white"],
            command=self.handle_signup,
            height=2,
        )
        create_btn.pack(fill=tk.X, pady=(0, 8))

        # Back to login button
        back_btn = ModernButton(
            buttons_frame,
            text="BACK TO LOGIN",
            bg=self.colors["gray"],
            fg=self.colors["white"],
            command=self.show_login_screen,
            height=1,
        )
        back_btn.pack(fill=tk.X)

        # Add extra padding at bottom for better scrolling
        bottom_padding = tk.Frame(scrollable_frame, bg=self.colors["white"], height=30)
        bottom_padding.pack(fill=tk.X)

        # Update scroll region when content changes
        def configure_scroll_region(event=None):
            scrollable_frame.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))
            # Make canvas width match the window width
            canvas_width = scroll_container.winfo_width() - scrollbar.winfo_width()
            if canvas_width > 0:
                canvas.itemconfig(canvas_window, width=canvas_width)

        scrollable_frame.bind("<Configure>", configure_scroll_region)
        scroll_container.bind("<Configure>", configure_scroll_region)
        
        # Force initial scroll region update
        self.root.after(100, configure_scroll_region)

        # Enable mousewheel scrolling (only when mouse is over canvas)
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def bind_mousewheel(event):
            canvas.bind_all("<MouseWheel>", on_mousewheel)

        def unbind_mousewheel(event):
            canvas.unbind_all("<MouseWheel>")

        canvas.bind("<Enter>", bind_mousewheel)
        canvas.bind("<Leave>", unbind_mousewheel)

    def handle_signup(self):
        """Handle signup button click"""
        username = self.signup_username.get().strip()
        email = self.signup_email.get().strip()
        password = self.signup_password.get().strip()
        full_name = self.signup_fullname.get().strip()
        phone = self.signup_phone.get().strip() or None
        dob = self.signup_dob.get().strip() or None

        if not all([username, email, password, full_name]):
            messagebox.showerror("Error", "Please fill in all required fields (*)")
            return

        success, message = self.system.signup(
            username, email, password, full_name, phone, dob
        )

        if success:
            messagebox.showinfo("Success", message)
            self.show_login_screen()
        else:
            messagebox.showerror("Signup Failed", message)

    def show_dashboard(self):
        """Display the main dashboard after login"""
        self.clear_window()

        # Header
        header = self.create_header(self.root, "🏠 Dashboard")

        # Logout button in header
        logout_btn = ModernButton(
            header,
            text="Logout",
            bg=self.colors["danger"],
            fg=self.colors["white"],
            command=self.handle_logout,
            width=10,
        )
        logout_btn.place(relx=0.95, rely=0.5, anchor="e")

        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors["light"])
        main_frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=30)

        # Welcome message
        user_info = self.system.get_user_info(self.current_user)
        if user_info:
            welcome = tk.Label(
                main_frame,
                text=f"Welcome back, {user_info['full_name']}!",
                font=("Segoe UI", 20, "bold"),
                bg=self.colors["light"],
                fg=self.colors["dark"],
            )
            welcome.pack(pady=(0, 20))

        # Cards frame
        cards_frame = tk.Frame(main_frame, bg=self.colors["light"])
        cards_frame.pack(expand=True)

        # User Info Card
        info_card = tk.Frame(
            cards_frame, bg=self.colors["white"], relief=tk.RAISED, borderwidth=2
        )
        info_card.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        info_title = tk.Label(
            info_card,
            text="👤 Your Information",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors["white"],
            fg=self.colors["dark"],
        )
        info_title.pack(pady=(20, 10))

        info_btn = ModernButton(
            info_card,
            text="VIEW PROFILE",
            bg=self.colors["primary"],
            fg=self.colors["white"],
            command=self.show_user_info,
            width=20,
            height=2,
        )
        info_btn.pack(pady=20)

        info_desc = tk.Label(
            info_card,
            text="View your account details\nand personal information",
            font=("Segoe UI", 9),
            bg=self.colors["white"],
            fg=self.colors["gray"],
            justify=tk.CENTER,
        )
        info_desc.pack(pady=(0, 20))

        # Change Password Card
        pwd_card = tk.Frame(
            cards_frame, bg=self.colors["white"], relief=tk.RAISED, borderwidth=2
        )
        pwd_card.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")

        pwd_title = tk.Label(
            pwd_card,
            text="🔑 Security",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors["white"],
            fg=self.colors["dark"],
        )
        pwd_title.pack(pady=(20, 10))

        pwd_btn = ModernButton(
            pwd_card,
            text="CHANGE PASSWORD",
            bg=self.colors["warning"],
            fg=self.colors["dark"],
            command=self.show_change_password,
            width=20,
            height=2,
        )
        pwd_btn.pack(pady=20)

        pwd_desc = tk.Label(
            pwd_card,
            text="Update your account\npassword securely",
            font=("Segoe UI", 9),
            bg=self.colors["white"],
            fg=self.colors["gray"],
            justify=tk.CENTER,
        )
        pwd_desc.pack(pady=(0, 20))

        # Configure grid weights
        cards_frame.columnconfigure(0, weight=1)
        cards_frame.columnconfigure(1, weight=1)

    def show_user_info(self):
        """Display user information in a new window"""
        user_info = self.system.get_user_info(self.current_user)

        if not user_info:
            messagebox.showerror("Error", "Could not retrieve user information")
            return

        # Create new window
        info_window = tk.Toplevel(self.root)
        info_window.title("User Information")
        info_window.geometry("500x550")
        info_window.resizable(False, False)
        info_window.configure(bg=self.colors["light"])

        # Make it modal
        info_window.transient(self.root)
        info_window.grab_set()

        # Header
        header = tk.Frame(info_window, bg=self.colors["primary"], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        header_label = tk.Label(
            header,
            text="User Profile",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors["primary"],
            fg=self.colors["white"],
        )
        header_label.pack(pady=15)

        # Content frame
        content = tk.Frame(info_window, bg=self.colors["white"])
        content.pack(expand=True, fill=tk.BOTH, padx=30, pady=30)

        # Information fields
        fields = [
            ("Username:", user_info["username"]),
            ("Email:", user_info["email"]),
            ("Full Name:", user_info["full_name"]),
            ("Phone:", user_info["phone"] or "Not provided"),
            ("Date of Birth:", user_info["dob"] or "Not provided"),
            ("Account Status:", user_info["account_status"]),
            ("Email Verified:", "Yes" if user_info["email_verified"] else "No"),
            ("Account Created:", user_info["created_at"]),
            ("Last Login:", user_info["last_login"] or "N/A"),
        ]

        for i, (label_text, value) in enumerate(fields):
            # Label
            label = tk.Label(
                content,
                text=label_text,
                font=("Segoe UI", 10, "bold"),
                bg=self.colors["white"],
                fg=self.colors["dark"],
                anchor="w",
            )
            label.grid(row=i, column=0, sticky="w", pady=8, padx=(0, 10))

            # Value
            value_label = tk.Label(
                content,
                text=value,
                font=("Segoe UI", 10),
                bg=self.colors["white"],
                fg=self.colors["gray"],
                anchor="w",
            )
            value_label.grid(row=i, column=1, sticky="w", pady=8)

        content.columnconfigure(1, weight=1)

        # Close button
        close_btn = ModernButton(
            info_window,
            text="CLOSE",
            bg=self.colors["gray"],
            fg=self.colors["white"],
            command=info_window.destroy,
            width=15,
            height=2,
        )
        close_btn.pack(pady=(0, 20))

    def show_change_password(self):
        """Display change password dialog"""
        # Create new window
        pwd_window = tk.Toplevel(self.root)
        pwd_window.title("Change Password")
        pwd_window.geometry("450x400")
        pwd_window.resizable(False, False)
        pwd_window.configure(bg=self.colors["light"])

        # Make it modal
        pwd_window.transient(self.root)
        pwd_window.grab_set()

        # Header
        header = tk.Frame(pwd_window, bg=self.colors["warning"], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        header_label = tk.Label(
            header,
            text="Change Password",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors["warning"],
            fg=self.colors["dark"],
        )
        header_label.pack(pady=15)

        # Content frame
        content = tk.Frame(pwd_window, bg=self.colors["white"])
        content.pack(expand=True, fill=tk.BOTH, padx=30, pady=30)
        content.columnconfigure(0, weight=1)

        # Info message
        info = tk.Label(
            content,
            text="Please enter your current password and choose a new one.",
            font=("Segoe UI", 9),
            bg=self.colors["white"],
            fg=self.colors["gray"],
            wraplength=350,
            justify=tk.CENTER,
        )
        info.pack(pady=(0, 20))

        # Form frame
        form_frame = tk.Frame(content, bg=self.colors["white"])
        form_frame.pack(fill=tk.BOTH)
        form_frame.columnconfigure(0, weight=1)

        # Current password
        old_pwd = self.create_labeled_entry(
            form_frame, "Current Password", show="•", row=0
        )

        # New password
        new_pwd = self.create_labeled_entry(form_frame, "New Password", show="•", row=2)

        # Confirm password
        confirm_pwd = self.create_labeled_entry(
            form_frame, "Confirm New Password", show="•", row=4
        )

        # Buttons frame
        buttons_frame = tk.Frame(content, bg=self.colors["white"])
        buttons_frame.pack(pady=20, fill=tk.X)

        def handle_password_change():
            old_password = old_pwd.get().strip()
            new_password = new_pwd.get().strip()
            confirm_password = confirm_pwd.get().strip()

            if not all([old_password, new_password, confirm_password]):
                messagebox.showerror("Error", "Please fill in all fields")
                return

            if new_password != confirm_password:
                messagebox.showerror("Error", "New passwords do not match")
                return

            success, message = self.system.change_password(
                self.current_user, old_password, new_password
            )

            if success:
                messagebox.showinfo(
                    "Success", message + "\n\nYou will need to login again."
                )
                pwd_window.destroy()
                self.handle_logout()
            else:
                messagebox.showerror("Error", message)
                old_pwd.delete(0, tk.END)
                new_pwd.delete(0, tk.END)
                confirm_pwd.delete(0, tk.END)

        # Change password button
        change_btn = ModernButton(
            buttons_frame,
            text="CHANGE PASSWORD",
            bg=self.colors["success"],
            fg=self.colors["white"],
            command=handle_password_change,
            height=2,
        )
        change_btn.pack(fill=tk.X, pady=(0, 8))

        # Cancel button
        cancel_btn = ModernButton(
            buttons_frame,
            text="CANCEL",
            bg=self.colors["gray"],
            fg=self.colors["white"],
            command=pwd_window.destroy,
            height=2,
        )
        cancel_btn.pack(fill=tk.X)

    def show_mfa_verification(self, username, password, user_id, mfa_method='email'):
        """Show MFA code verification dialog"""
        mfa_window = tk.Toplevel(self.root)
        mfa_window.title("Multi-Factor Authentication")
        mfa_window.geometry("400x320")
        mfa_window.resizable(False, False)
        mfa_window.configure(bg=self.colors["light"])
        
        # Make it modal
        mfa_window.transient(self.root)
        mfa_window.grab_set()
        
        # Header
        header = tk.Frame(mfa_window, bg=self.colors["primary"], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        header_label = tk.Label(
            header,
            text="🔐 Verification Required",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors["primary"],
            fg=self.colors["white"],
        )
        header_label.pack(pady=15)
        
        # Content frame
        content = tk.Frame(mfa_window, bg=self.colors["white"])
        content.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)
        
        # Info message
        method_text = "SMS" if mfa_method == 'sms' else "email"
        info = tk.Label(
            content,
            text=f"A verification code has been sent to your {method_text}.\nPlease enter the 6-digit code below:",
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["gray"],
            justify=tk.CENTER,
        )
        info.pack(pady=(10, 20))
        
        # Code entry
        code_label = tk.Label(
            content,
            text="Verification Code:",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["white"],
            fg=self.colors["dark"],
        )
        code_label.pack()
        
        code_entry = tk.Entry(
            content,
            font=("Segoe UI", 14),
            justify=tk.CENTER,
            width=10,
        )
        code_entry.pack(pady=10, ipady=5)
        code_entry.focus()
        
        # Buttons frame
        buttons_frame = tk.Frame(content, bg=self.colors["white"])
        buttons_frame.pack(pady=20, fill=tk.X)
        
        def verify_code():
            code = code_entry.get().strip()
            if not code:
                messagebox.showerror("Error", "Please enter the verification code")
                return
            
            success, result = self.system.login(username, password, mfa_code=code)
            
            if success:
                self.current_user = result["user_id"]
                self.session_token = result["session_token"]
                mfa_window.destroy()
                messagebox.showinfo("Success", "Login successful!")
                self.show_dashboard()
            else:
                messagebox.showerror("Verification Failed", result)
                code_entry.delete(0, tk.END)
        
        def resend_code():
            success, message = self.system.generate_mfa_code(user_id, 'login', mfa_method)
            if success:
                messagebox.showinfo("Code Sent", message)
            else:
                messagebox.showerror("Error", message)
        
        # Verify button
        verify_btn = ModernButton(
            buttons_frame,
            text="VERIFY",
            bg=self.colors["success"],
            fg=self.colors["white"],
            command=verify_code,
            height=2,
        )
        verify_btn.pack(fill=tk.X, pady=(0, 8))
        
        # Resend button
        resend_btn = ModernButton(
            buttons_frame,
            text="RESEND CODE",
            bg=self.colors["warning"],
            fg=self.colors["dark"],
            command=resend_code,
            height=1,
        )
        resend_btn.pack(fill=tk.X, pady=(0, 8))
        
        # Cancel button
        cancel_btn = ModernButton(
            buttons_frame,
            text="CANCEL",
            bg=self.colors["gray"],
            fg=self.colors["white"],
            command=mfa_window.destroy,
            height=1,
        )
        cancel_btn.pack(fill=tk.X)
        
        # Bind Enter key
        code_entry.bind("<Return>", lambda e: verify_code())
    
    def show_forgot_password(self):
        """Show forgot password dialog"""
        forgot_window = tk.Toplevel(self.root)
        forgot_window.title("Forgot Password")
        forgot_window.geometry("450x750")
        forgot_window.resizable(False, False)
        forgot_window.configure(bg=self.colors["light"])
        
        # Make it modal
        forgot_window.transient(self.root)
        forgot_window.grab_set()
        
        # Header
        header = tk.Frame(forgot_window, bg=self.colors["warning"], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        header_label = tk.Label(
            header,
            text="🔑 Reset Password",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors["warning"],
            fg=self.colors["dark"],
        )
        header_label.pack(pady=15)
        
        # Content frame
        content = tk.Frame(forgot_window, bg=self.colors["white"])
        content.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)
        content.columnconfigure(0, weight=1)
        
        # Step 1: Email entry
        step1_frame = tk.Frame(content, bg=self.colors["white"])
        step1_frame.pack(fill=tk.X, pady=10)
        step1_frame.columnconfigure(0, weight=1)
        
        info1 = tk.Label(
            step1_frame,
            text="Enter your phone number to receive SMS reset code:",
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["gray"],
        )
        info1.grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        phone_entry = self.create_labeled_entry(step1_frame, "Phone Number", row=1)
        
        send_btn = ModernButton(
            step1_frame,
            text="SEND SMS CODE",
            bg=self.colors["primary"],
            fg=self.colors["white"],
            height=2,
        )
        send_btn.grid(row=3, column=0, sticky="ew", pady=10)
        
        # Step 2: Code/Token and new password (initially hidden)
        step2_frame = tk.Frame(content, bg=self.colors["white"])
        step2_frame.columnconfigure(0, weight=1)
        
        info2 = tk.Label(
            step2_frame,
            text="Enter the 6-digit SMS code and your new password:",
            font=("Segoe UI", 10),
            bg=self.colors["white"],
            fg=self.colors["gray"],
        )
        info2.grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        sms_code_entry = self.create_labeled_entry(step2_frame, "SMS Code (6 digits)", row=1)
        new_pwd_entry = self.create_labeled_entry(step2_frame, "New Password", show="•", row=3)
        confirm_pwd_entry = self.create_labeled_entry(step2_frame, "Confirm New Password", show="•", row=5)
        
        reset_btn = ModernButton(
            step2_frame,
            text="RESET PASSWORD",
            bg=self.colors["success"],
            fg=self.colors["white"],
            height=2,
        )
        reset_btn.grid(row=7, column=0, sticky="ew", pady=10)
        
        def send_sms_code():
            phone = phone_entry.get().strip()
            if not phone:
                messagebox.showerror("Error", "Please enter your phone number")
                return
            
            # Send SMS code directly using phone number
            success, message = self.system._send_sms_password_reset(phone)
            
            if success:
                messagebox.showinfo("SMS Sent", message)
                # Show step 2
                step2_frame.pack(fill=tk.X, pady=10)
                send_btn.configure(state="disabled")
            else:
                messagebox.showerror("Error", message)
        
        def reset_password():
            phone = phone_entry.get().strip()
            sms_code = sms_code_entry.get().strip()
            new_password = new_pwd_entry.get().strip()
            confirm_password = confirm_pwd_entry.get().strip()
            
            if not all([phone, sms_code, new_password, confirm_password]):
                messagebox.showerror("Error", "Please fill in all fields")
                return
            
            if new_password != confirm_password:
                messagebox.showerror("Error", "Passwords do not match")
                return
            
            # Verify SMS code and reset password
            code_valid, msg = self.system._verify_sms_reset_code(phone, sms_code)
            if not code_valid:
                messagebox.showerror("Error", msg)
                return
            
            # Find user by phone and reset password
            success, message = self.system._reset_password_by_phone(phone, new_password)
            
            if success:
                messagebox.showinfo("Success", message)
                forgot_window.destroy()
            else:
                messagebox.showerror("Error", message)
        
        send_btn.configure(command=send_sms_code)
        reset_btn.configure(command=reset_password)
        
        # Close button
        close_btn = ModernButton(
            forgot_window,
            text="CLOSE",
            bg=self.colors["gray"],
            fg=self.colors["white"],
            command=forgot_window.destroy,
            width=15,
            height=1,
        )
        close_btn.pack(pady=(0, 20))
    
    def handle_logout(self):
        """Handle logout"""
        self.current_user = None
        self.session_token = None
        messagebox.showinfo("Logged Out", "You have been logged out successfully.")
        self.show_login_screen()


def main():
    """Main entry point for the GUI application"""
    root = tk.Tk()
    LoginGUI(root)

    # Center window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f"{width}x{height}+{x}+{y}")

    root.mainloop()


if __name__ == "__main__":
    main()
