import customtkinter as ctk
from tkinter import messagebox
import banking_logic
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import qrcode
import os
import io
import time

# --- Professional Theme Configuration ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue") 

# Elite Gold Theme Constants
GOLD_MAIN = "#D4AF37"
GOLD_DARK = "#C5A028"
GOLD_GLOW = "#FFD700"
DEEP_BLACK = "#050505"
CARD_BLACK = "#121212"
TEXT_MUTED = "#888888"

class BankingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Global Trust Bank | Elite Private Banking")
        self.geometry("1350x900")
        
        self.current_user = None
        self.active_account_id = None
        
        # Configure grid layout
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.show_login_screen()

    def clear_screen(self):
        for widget in self.winfo_children():
            widget.destroy()

    def create_input_field(self, parent, lbl, ph):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.pack(fill="x", pady=10)
        ctk.CTkLabel(f, text=lbl, font=ctk.CTkFont(size=11, weight="bold"), text_color=GOLD_DARK).pack(anchor="w")
        e = ctk.CTkEntry(f, height=45, placeholder_text=ph, corner_radius=15, fg_color="#080808", border_color="#222")
        e.pack(fill="x", pady=(5, 0))
        return e

    def clean_amount(self, amt_str):
        """Clean currency string and convert to float"""
        if not amt_str: return 0.0
        # Remove currency symbols, commas, and spaces
        cleaned = amt_str.replace("₹", "").replace(",", "").replace(" ", "").strip()
        try:
            return float(cleaned)
        except ValueError:
            raise ValueError(f"Invalid format: '{amt_str}'. Please enter a numeric value.")

    # --- Authentication Screens ---

    def show_login_screen(self):
        self.clear_screen()
        self.configure(fg_color=DEEP_BLACK)
        
        bg_canvas = ctk.CTkCanvas(self, bg=DEEP_BLACK, highlightthickness=0)
        bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        
        login_card = ctk.CTkFrame(self, width=480, height=620, corner_radius=40, fg_color=CARD_BLACK, border_width=1, border_color=GOLD_DARK)
        login_card.place(relx=0.5, rely=0.5, anchor="center")
        
        title_lbl = ctk.CTkLabel(login_card, text="GTB", font=ctk.CTkFont(size=52, weight="bold"), text_color=GOLD_MAIN)
        title_lbl.place(relx=0.5, rely=0.15, anchor="center")
        
        ctk.CTkLabel(login_card, text="ELITE PRIVATE ACCESS", font=ctk.CTkFont(size=12, weight="bold"), text_color=TEXT_MUTED).place(relx=0.5, rely=0.25, anchor="center")
        
        self.username_entry = ctk.CTkEntry(login_card, width=340, height=50, placeholder_text="Credentials ID", corner_radius=18, fg_color="#080808", border_color="#222")
        self.username_entry.place(relx=0.5, rely=0.4, anchor="center")
        
        self.password_entry = ctk.CTkEntry(login_card, width=340, height=50, placeholder_text="Access Key", corner_radius=18, fg_color="#080808", border_color="#222", show="*")
        self.password_entry.place(relx=0.5, rely=0.52, anchor="center")
        
        login_btn = ctk.CTkButton(login_card, text="AUTHORIZE ACCESS", width=340, height=60, corner_radius=20, 
                                  font=ctk.CTkFont(size=16, weight="bold"), command=self.handle_login,
                                  fg_color=GOLD_MAIN, hover_color=GOLD_DARK, text_color="black")
        login_btn.place(relx=0.5, rely=0.62, anchor="center")
        
        # Biometric Simulation
        def bio_scan():
            btn_bio.configure(text="SCANNING...")
            self.after(1000, lambda: [btn_bio.configure(text="FACE ID VERIFIED"), self.after(500, self.handle_login)])
            
        btn_bio = ctk.CTkButton(login_card, text="✧ SCAN FACE ID", width=340, height=50, corner_radius=20, 
                               fg_color="transparent", border_width=1, border_color=GOLD_DARK, text_color=GOLD_MAIN,
                               font=ctk.CTkFont(size=12, weight="bold"), command=bio_scan)
        btn_bio.place(relx=0.5, rely=0.74, anchor="center")
        
        ctk.CTkButton(login_card, text="Request Elite Membership", fg_color="transparent", text_color=GOLD_MAIN, 
                      hover_color="#1a1a1a", command=self.show_signup_screen).place(relx=0.5, rely=0.88, anchor="center")

    def handle_login(self):
        u, p = self.username_entry.get(), self.password_entry.get()
        user = banking_logic.login_user(u, p)
        if user:
            if "error" in user: messagebox.showerror("Security Alert", user["error"]); return
            self.current_user = user
            self.show_dashboard()
        else:
            messagebox.showerror("Auth Error", "Invalid credentials.")

    def show_signup_screen(self):
        self.clear_screen()
        signup_card = ctk.CTkFrame(self, width=950, height=780, corner_radius=40, fg_color=CARD_BLACK, border_width=1, border_color=GOLD_DARK)
        signup_card.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(signup_card, text="Elite Membership Application", font=ctk.CTkFont(size=32, weight="bold"), text_color=GOLD_MAIN).pack(pady=(50, 40))
        
        grid = ctk.CTkFrame(signup_card, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=70)
        grid.grid_columnconfigure((0, 1), weight=1)
        
        def add_f(r, c, lbl, ph, is_p=False):
            ctk.CTkLabel(grid, text=lbl, font=ctk.CTkFont(size=11, weight="bold"), text_color=GOLD_DARK).grid(row=r*2, column=c, sticky="w", padx=20, pady=(15, 0))
            e = ctk.CTkEntry(grid, width=360, height=45, placeholder_text=ph, corner_radius=15, fg_color="#080808", border_color="#222", show="*" if is_p else "")
            e.grid(row=r*2+1, column=c, padx=20, pady=(8, 15))
            return e

        self.reg_fullname = add_f(0, 0, "FULL LEGAL NAME", "As per Government ID")
        self.reg_username = add_f(1, 0, "DESIRED USERNAME", "Unique Identifier")
        self.reg_password = add_f(2, 0, "SECURITY PASSPHRASE", "Min 8 characters", True)
        self.reg_email = add_f(3, 0, "OFFICIAL EMAIL", "corporate@email.com")
        self.reg_contact = add_f(0, 1, "MOBILE NUMBER", "+91 XXXXX XXXXX")
        self.reg_age = add_f(1, 1, "AGE", "18 or above")
        self.reg_pan = add_f(2, 1, "PAN CARD ID", "10-character Alphanumeric")
        self.reg_aadhaar = add_f(3, 1, "AADHAAR NUMBER", "12-digit UIDAI ID")
        self.reg_pin = add_f(4, 0, "TRANSACTION PIN", "4-6 digit secret", True)
        
        btn_f = ctk.CTkFrame(signup_card, fg_color="transparent")
        btn_f.pack(pady=40)
        ctk.CTkButton(btn_f, text="SUBMIT APPLICATION", width=300, height=55, corner_radius=20, 
                      command=self.handle_signup, fg_color=GOLD_MAIN, hover_color=GOLD_DARK, text_color="black",
                      font=ctk.CTkFont(weight="bold")).pack(side="left", padx=15)
        ctk.CTkButton(btn_f, text="RETURN TO LOGIN", width=150, height=55, corner_radius=20, 
                      fg_color="transparent", border_width=1, border_color=GOLD_DARK, text_color=GOLD_MAIN,
                      command=self.show_login_screen).pack(side="left", padx=15)

    def handle_signup(self):
        success, msg = banking_logic.register_user(
            self.reg_username.get(), self.reg_password.get(), self.reg_fullname.get(),
            self.reg_email.get(), self.reg_contact.get(), self.reg_age.get(),
            self.reg_pan.get(), self.reg_aadhaar.get(), self.reg_pin.get()
        )
        if success: messagebox.showinfo("Success", msg); self.show_login_screen()
        else: messagebox.showerror("Error", msg)

    # --- Dashboard UI ---

    def show_dashboard(self):
        self.clear_screen()
        self.configure(fg_color=DEEP_BLACK)
        
        self.sidebar = ctk.CTkFrame(self, width=300, corner_radius=0, fg_color="#080808", border_width=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(12, weight=1)
        
        logo_lbl = ctk.CTkLabel(self.sidebar, text="GTB ELITE", font=ctk.CTkFont(size=32, weight="bold"), text_color=GOLD_MAIN)
        logo_lbl.grid(row=0, column=0, pady=(60, 50))
        
        self.nav_btns = {}
        items = [("home", "Dashboard"), ("accounts", "Assets"), ("transactions", "Ledger"), 
                 ("investments", "Investments"), ("loans", "Credit Hub"), ("analytics", "Intelligence"), ("profile", "Security")]
        
        for i, (name, lbl) in enumerate(items):
            btn = ctk.CTkButton(self.sidebar, text=f"  {lbl.upper()}", height=55, corner_radius=18, anchor="w",
                               fg_color="transparent", text_color="#666", hover_color="#121212",
                               font=ctk.CTkFont(size=13, weight="bold"),
                               command=lambda n=name: self.navigate(n))
            btn.grid(row=i+1, column=0, padx=25, pady=6, sticky="ew")
            self.nav_btns[name] = btn

        if self.current_user['role'] == 'admin':
            self.admin_btn = ctk.CTkButton(self.sidebar, text="  ADMIN TERMINAL", height=55, corner_radius=18, anchor="w",
                                         fg_color="#1a1a1a", text_color=GOLD_MAIN, font=ctk.CTkFont(size=13, weight="bold"),
                                         command=lambda: self.navigate("admin"))
            self.admin_btn.grid(row=9, column=0, padx=25, pady=(35, 6), sticky="ew")
            self.nav_btns["admin"] = self.admin_btn

        ctk.CTkButton(self.sidebar, text="✧ ELITE CONCIERGE", height=55, corner_radius=20, 
                                   fg_color="#1a1a1a", text_color=GOLD_MAIN, border_width=1, border_color=GOLD_DARK,
                                   font=ctk.CTkFont(weight="bold"), command=self.show_ai_chat).grid(row=11, column=0, padx=25, pady=10, sticky="ew")

        # Security Status Widget
        stat_f = ctk.CTkFrame(self.sidebar, fg_color="transparent", height=80)
        stat_f.grid(row=12, column=0, padx=25, pady=20, sticky="ew")
        ctk.CTkLabel(stat_f, text="SECURITY STATUS", font=ctk.CTkFont(size=9, weight="bold"), text_color="#444").pack(anchor="w")
        
        inner_stat = ctk.CTkFrame(stat_f, fg_color="#0a0a0a", corner_radius=10, height=40, border_width=1, border_color="#1a1a1a")
        inner_stat.pack(fill="x", pady=5)
        inner_stat.pack_propagate(False)
        
        ctk.CTkLabel(inner_stat, text="● ENCRYPTED", font=ctk.CTkFont(size=10, weight="bold"), text_color="#2fa572").place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkButton(self.sidebar, text="Terminate Session", height=45, fg_color="transparent", text_color="#800", 
                      command=self.show_login_screen).grid(row=13, column=0, padx=25, pady=20, sticky="ew")

        self.content = ctk.CTkScrollableFrame(self, corner_radius=0, fg_color="transparent")
        self.content.grid(row=0, column=1, sticky="nsew", padx=50, pady=50)
        self.navigate("home")

    def navigate(self, name):
        for k, b in self.nav_btns.items():
            b.configure(fg_color=GOLD_MAIN if k == name else "transparent", 
                        text_color="black" if k == name else "#666")
        for w in self.content.winfo_children():
            w.destroy()
        self.render_page(name)

    def render_page(self, name):
        if name == "home": self.render_home()
        elif name == "accounts": self.render_accounts()
        elif name == "transactions": self.render_history()
        elif name == "investments": self.render_investments()
        elif name == "loans": self.render_loans()
        elif name == "analytics": self.render_analytics()
        elif name == "profile": self.render_profile()
        elif name == "admin": self.render_admin()

    def render_home(self):
        h_f = ctk.CTkFrame(self.content, fg_color="transparent")
        h_f.pack(fill="x", pady=(0, 40))
        lbl = ctk.CTkLabel(h_f, text=f"Welcome, {self.current_user['full_name'].split()[0]}", font=ctk.CTkFont(size=36, weight="bold"), text_color=GOLD_MAIN)
        lbl.pack(side="left")
        
        # Elite Membership Badge
        badge = ctk.CTkLabel(h_f, text="PLATINUM ELITE MEMBER", font=ctk.CTkFont(size=10, weight="bold"), 
                             fg_color="#1a1a1a", text_color=GOLD_MAIN, corner_radius=10, width=160, height=25)
        badge.pack(side="left", padx=20, pady=(15, 0))
        
        # Pending Approvals Notification
        approvals = banking_logic.get_pending_approvals(self.current_user['id'])
        if approvals:
            notif = ctk.CTkFrame(self.content, fg_color="#1a1200", border_width=1, border_color=GOLD_DARK, height=60, corner_radius=15)
            notif.pack(fill="x", pady=(0, 25))
            notif.pack_propagate(False)
            ctk.CTkLabel(notif, text=f"🔔 {len(approvals)} PENDING AUTHORIZATIONS", text_color=GOLD_MAIN, font=ctk.CTkFont(weight="bold", size=12)).place(relx=0.05, rely=0.5, anchor="w")
            ctk.CTkButton(notif, text="REVIEW NOW", width=120, height=30, fg_color=GOLD_MAIN, text_color="black", font=ctk.CTkFont(size=11, weight="bold"),
                          command=self.show_approvals_dialog).place(relx=0.95, rely=0.5, anchor="e")

        # Quick Actions Bar
        qa_f = ctk.CTkFrame(self.content, fg_color="#080808", height=100, corner_radius=25, border_width=1, border_color="#1a1a1a")
        qa_f.pack(fill="x", pady=(0, 30))
        qa_f.pack_propagate(False)
        
        ctk.CTkLabel(qa_f, text="QUICK ACTIONS", font=ctk.CTkFont(size=10, weight="bold"), text_color="#444").place(x=30, y=15)
        
        actions = [
            ("Transfer", "⇄", self.transfer_dialog), 
            ("Deposit", "⇊", self.deposit_dialog), 
            ("Investment", "✧", lambda: self.navigate("investments"))
        ]
        for i, (name, icon, cmd) in enumerate(actions):
            btn = ctk.CTkButton(qa_f, text=f"{icon} {name}", width=130, height=45, corner_radius=15, 
                               fg_color="#121212", border_width=1, border_color="#222", text_color="white",
                               hover_color="#1a1a1a", command=cmd)
            btn.place(x=30 + (i * 145), y=40)

        dash_f = ctk.CTkFrame(self.content, fg_color="transparent")
        dash_f.pack(fill="both", expand=True)
        dash_f.grid_columnconfigure((0, 1), weight=1)

        accs = banking_logic.get_user_accounts(self.current_user['id'])
        l_col = ctk.CTkFrame(dash_f, fg_color="transparent")
        l_col.grid(row=0, column=0, sticky="nsew", padx=(0, 20))
        
        # --- Virtual Platinum Card ---
        if accs:
            v_card = ctk.CTkFrame(l_col, height=240, corner_radius=35, fg_color="#000", border_width=1, border_color=GOLD_DARK)
            v_card.pack(fill="x", pady=(0, 30))
            v_card.grid_propagate(False)
            
            # Glossy overlay simulation
            ctk.CTkLabel(v_card, text="GTB PRIVATE", font=ctk.CTkFont(size=14, weight="bold"), text_color=GOLD_MAIN).place(x=35, y=30)
            ctk.CTkLabel(v_card, text="PLATINUM ELITE", font=ctk.CTkFont(size=10, weight="bold"), text_color="#555").place(x=35, y=55)
            
            # Card Number Simulation
            ctk.CTkLabel(v_card, text="4532  8871  0092  1104", font=ctk.CTkFont(size=22, family="Courier"), text_color="white").place(x=35, y=110)
            
            # Card Holder and Expiry
            ctk.CTkLabel(row:=ctk.CTkFrame(v_card, fg_color="transparent"), text="CARD HOLDER", font=ctk.CTkFont(size=8, weight="bold"), text_color="#444").place(x=35, y=170)
            ctk.CTkLabel(v_card, text=self.current_user['full_name'].upper(), font=ctk.CTkFont(size=13, weight="bold"), text_color=GOLD_MAIN).place(x=35, y=185)
            
            ctk.CTkLabel(v_card, text="EXPIRY", font=ctk.CTkFont(size=8, weight="bold"), text_color="#444").place(x=300, y=170)
            ctk.CTkLabel(v_card, text="12 / 30", font=ctk.CTkFont(size=13, weight="bold"), text_color="white").place(x=300, y=185)
            
            # Visa/Mastercard Logo Simulation
            ctk.CTkLabel(v_card, text="VISA", font=ctk.CTkFont(size=24, weight="bold", slant="italic"), text_color="white").place(x=340, y=30)
        
        for i, (a_id, a_no, a_type, bal, st, is_j) in enumerate(accs):
            card = ctk.CTkFrame(l_col, height=220, corner_radius=35, fg_color="#111", border_width=1, border_color="#222")
            card.pack(fill="x", pady=(0, 25))
            card.grid_propagate(False)
            
            accent = ctk.CTkFrame(card, width=5, height=100, fg_color=GOLD_MAIN, corner_radius=10)
            accent.place(x=0, y=60)
            
            ctk.CTkLabel(card, text=f"{'JOINT ' if is_j else ''}{a_type.upper()} ACCOUNT", font=ctk.CTkFont(size=12, weight="bold"), text_color=GOLD_DARK).place(x=35, y=30)
            ctk.CTkLabel(card, text=f"₹{bal:,.2f}", font=ctk.CTkFont(size=42, weight="bold"), text_color="white").place(x=35, y=65)
            ctk.CTkLabel(card, text=a_no, font=ctk.CTkFont(size=15, family="Courier"), text_color=TEXT_MUTED).place(x=35, y=145)
            
            op_btn = ctk.CTkButton(card, text="OPERATE", width=120, height=45, corner_radius=18, fg_color=GOLD_MAIN, 
                                   hover_color=GOLD_DARK, text_color="black", font=ctk.CTkFont(weight="bold"),
                                   command=lambda aid=a_id: self.show_operations(aid))
            op_btn.place(x=290, y=30)
            
            qr_btn = ctk.CTkButton(card, text="PAYMENT QR", width=120, height=40, corner_radius=15, fg_color="transparent", 
                                   text_color=GOLD_MAIN, border_width=1, border_color=GOLD_DARK, hover_color="#1a1a1a",
                                   command=lambda n=a_no: self.show_qr(n))
            qr_btn.place(x=290, y=140)

        r_col = ctk.CTkFrame(dash_f, fg_color="#111", corner_radius=35, border_width=1, border_color="#222")
        r_col.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(r_col, text="EXPENDITURE ANALYTICS", font=ctk.CTkFont(size=14, weight="bold"), text_color=GOLD_DARK).pack(pady=35)
        self.render_mini_chart(r_col)
        
        # Platinum Perks Section
        perks_f = ctk.CTkFrame(r_col, fg_color="transparent")
        perks_f.pack(fill="x", padx=30, pady=(30, 0))
        ctk.CTkLabel(perks_f, text="PLATINUM PRIVILEGES", font=ctk.CTkFont(size=10, weight="bold"), text_color="#444").pack(anchor="w")
        
        perks = [("24/7 Concierge", "✧"), ("Airport Lounges", "✈"), ("Global Coverage", "🌐")]
        for p_name, p_icon in perks:
            row = ctk.CTkFrame(perks_f, fg_color="#121212", height=45, corner_radius=12, border_width=1, border_color="#1a1a1a")
            row.pack(fill="x", pady=5)
            row.pack_propagate(False)
            ctk.CTkLabel(row, text=f"{p_icon}  {p_name}", font=ctk.CTkFont(size=11, weight="bold"), text_color=GOLD_MAIN).place(relx=0.05, rely=0.5, anchor="w")

    def render_mini_chart(self, parent):
        data = banking_logic.get_spending_analytics(self.current_user['id'])
        if not data:
            ctk.CTkLabel(parent, text="Insufficient data for insights.", text_color=TEXT_MUTED).pack(pady=80)
            return
        fig, ax = plt.subplots(figsize=(4.5, 4.5), dpi=90)
        fig.patch.set_facecolor('#111')
        cats, vals = zip(*data)
        colors = [GOLD_MAIN, GOLD_DARK, '#333', '#555', GOLD_GLOW]
        ax.pie(vals, labels=cats, autopct='%1.1f%%', textprops={'color':"w", 'size':9}, colors=colors)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=10, padx=20)

    def render_accounts(self):
        ctk.CTkLabel(self.content, text="Asset Management", font=ctk.CTkFont(size=32, weight="bold"), text_color=GOLD_MAIN).pack(anchor="w", pady=(0, 40))
        
        # --- Section 1: Existing Assets ---
        ctk.CTkLabel(self.content, text="YOUR CURRENT VAULTS", font=ctk.CTkFont(size=14, weight="bold"), text_color=GOLD_DARK).pack(anchor="w", padx=10, pady=(0, 15))
        
        accs = banking_logic.get_user_accounts(self.current_user['id'])
        if not accs:
            ctk.CTkLabel(self.content, text="No active financial instruments found.", text_color=TEXT_MUTED).pack(pady=20)
        else:
            for a_id, a_no, a_type, bal, st, is_j in accs:
                row = ctk.CTkFrame(self.content, height=100, corner_radius=25, fg_color="#111", border_width=1, border_color="#222")
                row.pack(fill="x", pady=10)
                row.pack_propagate(False)
                
                # Account Details
                ctk.CTkLabel(row, text=f"{'JOINT ' if is_j else ''}{a_type.upper()}", font=ctk.CTkFont(size=11, weight="bold"), text_color=GOLD_MAIN).place(x=30, y=25)
                ctk.CTkLabel(row, text=a_no, font=ctk.CTkFont(size=14, family="Courier"), text_color=TEXT_MUTED).place(x=30, y=50)
                
                # Balance
                ctk.CTkLabel(row, text=f"₹{bal:,.2f}", font=ctk.CTkFont(size=20, weight="bold"), text_color="white").place(x=350, y=35)
                
                # Status
                st_color = "#2fa572" if st == "active" else "#c23e2b"
                ctk.CTkLabel(row, text=st.upper(), font=ctk.CTkFont(size=9, weight="bold"), text_color=st_color, fg_color="#0a0a0a", corner_radius=8, width=70, height=22).place(x=600, y=38)

        # --- Section 2: Provision New Instrument ---
        ctk.CTkLabel(self.content, text="PROVISION NEW FINANCIAL INSTRUMENT", font=ctk.CTkFont(size=14, weight="bold"), text_color=GOLD_DARK).pack(anchor="w", padx=10, pady=(40, 15))
        
        form_card = ctk.CTkFrame(self.content, fg_color="#111", corner_radius=35, border_width=1, border_color="#222")
        form_card.pack(fill="x", pady=10, padx=5)
        
        # Inner padding frame
        inner = ctk.CTkFrame(form_card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=40, pady=40)

        # Account Type Selection
        ctk.CTkLabel(inner, text="SELECT INSTRUMENT TYPE", font=ctk.CTkFont(size=11, weight="bold"), text_color=GOLD_DARK).pack(anchor="w")
        t_var = ctk.StringVar(value="savings")
        
        type_f = ctk.CTkFrame(inner, fg_color="transparent")
        type_f.pack(fill="x", pady=(10, 20))
        
        ctk.CTkRadioButton(type_f, text="Elite Savings", variable=t_var, value="savings", text_color="white", fg_color=GOLD_MAIN).pack(side="left", padx=(0, 30))
        ctk.CTkRadioButton(type_f, text="Corporate Current", variable=t_var, value="current", text_color="white", fg_color=GOLD_MAIN).pack(side="left", padx=30)
        ctk.CTkRadioButton(type_f, text="Joint Partnership", variable=t_var, value="joint", text_color="white", fg_color=GOLD_MAIN).pack(side="left", padx=30)
        
        # Input Fields
        nom_f = self.create_input_field(inner, "NOMINEE LEGAL NAME", "Full Name")
        
        # Joint Account Field (shown conditionally)
        sec_container = ctk.CTkFrame(inner, fg_color="transparent")
        sec_container.pack(fill="x")
        sec_f = self.create_input_field(sec_container, "SECONDARY OWNER USERNAME", "Enter partner's username")
        
        dep_f = self.create_input_field(inner, "INITIAL LIQUIDITY (₹)", "Min 1000")

        def toggle_fields(*args):
            if t_var.get() == "joint":
                sec_container.pack(fill="x", before=dep_f.master)
            else:
                sec_container.pack_forget()
        
        t_var.trace_add("write", toggle_fields)
        toggle_fields() # Initial state

        def do():
            try:
                amt = self.clean_amount(dep_f.get())
                if amt < 1000:
                    messagebox.showerror("Error", "Minimum initial liquidity required is ₹1,000.")
                    return
                s, m = banking_logic.create_account(self.current_user['id'], t_var.get(), nom_f.get(), amt, sec_f.get() if t_var.get() == "joint" else None)
                if s: 
                    messagebox.showinfo("Provisioned", m)
                    self.navigate("accounts") # Refresh this page
                else: 
                    messagebox.showerror("Error", m)
            except ValueError as e: 
                messagebox.showerror("Input Error", str(e))
        
        ctk.CTkButton(inner, text="ACTIVATE FINANCIAL ACCOUNT", height=55, corner_radius=20, 
                      fg_color=GOLD_MAIN, hover_color=GOLD_DARK, text_color="black", 
                      font=ctk.CTkFont(weight="bold"), command=do).pack(fill="x", pady=(30, 0))

    def render_history(self):
        ctk.CTkLabel(self.content, text="Transaction Ledger", font=ctk.CTkFont(size=32, weight="bold"), text_color=GOLD_MAIN).pack(anchor="w", pady=(0, 40))
        accs = banking_logic.get_user_accounts(self.current_user['id'])
        if not accs: return
        sel_f = ctk.CTkFrame(self.content, fg_color="#111", corner_radius=25, height=80, border_width=1, border_color="#222")
        sel_f.pack(fill="x", pady=(0, 25))
        sel_f.grid_propagate(False)
        opts = [a[1] for a in accs]
        var = ctk.StringVar(value=opts[0])
        ctk.CTkLabel(sel_f, text="FILTER BY ACCOUNT:", font=ctk.CTkFont(size=11, weight="bold"), text_color=GOLD_DARK).place(x=35, y=30)
        
        def refresh(choice):
            for w in self.ledger.winfo_children(): w.destroy()
            aid = next(a[0] for a in accs if a[1] == choice)
            txs = banking_logic.get_transactions(aid)
            for t, amt, cat, desc, d in txs:
                row = ctk.CTkFrame(self.ledger, height=90, corner_radius=20, fg_color="#141414", border_width=1, border_color="#1a1a1a")
                row.pack(fill="x", pady=7)
                row.grid_propagate(False)
                is_c = "in" in t or t == "deposit" or t == "loan_disbursement"
                ctk.CTkLabel(row, text=t.replace('_', ' ').upper(), font=ctk.CTkFont(size=14, weight="bold"), text_color=GOLD_MAIN).place(x=30, y=20)
                ctk.CTkLabel(row, text=f"{cat} • {desc}", text_color=TEXT_MUTED, font=ctk.CTkFont(size=11)).place(x=30, y=48)
                ctk.CTkLabel(row, text=f"{'+' if is_c else '-'}₹{amt:,.2f}", text_color="#2fa572" if is_c else "#c23e2b", font=ctk.CTkFont(size=18, weight="bold")).place(x=580, y=30)
                ctk.CTkLabel(row, text=d[:16], text_color="#444", font=ctk.CTkFont(size=11)).place(x=380, y=35)

        ctk.CTkOptionMenu(sel_f, values=opts, variable=var, command=refresh, width=300, height=40, corner_radius=12, fg_color="#1a1a1a", button_color=GOLD_DARK).place(x=180, y=20)
        self.ledger = ctk.CTkFrame(self.content, fg_color="transparent")
        self.ledger.pack(fill="both", expand=True)
        refresh(opts[0])

    def render_investments(self):
        ctk.CTkLabel(self.content, text="Investment Portfolio", font=ctk.CTkFont(size=32, weight="bold"), text_color=GOLD_MAIN).pack(anchor="w", pady=(0, 40))
        tabs = ctk.CTkTabview(self.content, fg_color="#111", corner_radius=35, border_width=1, border_color="#222")
        tabs.pack(fill="both", expand=True)
        tabs.add("NEW INVESTMENT"); tabs.add("ACTIVE PORTFOLIO")
        
        f_new = tabs.tab("NEW INVESTMENT")
        accs = banking_logic.get_user_accounts(self.current_user['id'])
        if not accs:
            ctk.CTkLabel(f_new, text="Activate a savings/current account first.", text_color=TEXT_MUTED).pack(pady=100)
            return

        ctk.CTkLabel(f_new, text="SELECT INVESTMENT TYPE", font=ctk.CTkFont(size=12, weight="bold"), text_color=GOLD_DARK).pack(pady=(20, 10))
        i_type = ctk.StringVar(value="FD")
        ctk.CTkRadioButton(f_new, text="Fixed Deposit (7.5% p.a.)", variable=i_type, value="FD", text_color="white", fg_color=GOLD_MAIN).pack(pady=5)
        ctk.CTkRadioButton(f_new, text="Recurring Deposit (7.0% p.a.)", variable=i_type, value="RD", text_color="white", fg_color=GOLD_MAIN).pack(pady=5)

        opts = [a[1] for a in accs]
        a_var = ctk.StringVar(value=opts[0])
        ctk.CTkLabel(f_new, text="LINKED ACCOUNT", font=ctk.CTkFont(size=12, weight="bold"), text_color=GOLD_DARK).pack(pady=(20, 5))
        ctk.CTkOptionMenu(f_new, values=opts, variable=a_var, width=300, height=40, corner_radius=12, fg_color="#1a1a1a", button_color=GOLD_DARK).pack()

        amt_f = self.create_input_field(f_new, "PRINCIPAL / MONTHLY INSTALLMENT (₹)", "Amount")
        ten_f = self.create_input_field(f_new, "TENURE (MONTHS)", "12, 24, 60...")
        
        res_f = ctk.CTkFrame(f_new, fg_color="#080808", corner_radius=20, height=80)
        res_f.pack(fill="x", padx=100, pady=20)
        res_f.pack_propagate(False)
        mat_lbl = ctk.CTkLabel(res_f, text="ESTIMATED MATURITY: ₹0.00", font=ctk.CTkFont(size=18, weight="bold"), text_color=GOLD_MAIN)
        mat_lbl.place(relx=0.5, rely=0.5, anchor="center")

        def update_maturity(*args):
            try:
                p = self.clean_amount(amt_f.get())
                m = int(ten_f.get() or 0)
                if p > 0 and m > 0:
                    rate = 7.5 if i_type.get() == "FD" else 7.0
                    res = banking_logic.calculate_maturity(p if i_type.get() == 'FD' else 0, rate, m, i_type.get(), p if i_type.get() == 'RD' else 0)
                    mat_lbl.configure(text=f"ESTIMATED MATURITY: ₹{res:,.2f}")
            except: pass

        amt_f._entry.bind("<KeyRelease>", update_maturity)
        ten_f._entry.bind("<KeyRelease>", update_maturity)

        def create():
            try:
                aid = next(a[0] for a in accs if a[1] == a_var.get())
                amt = self.clean_amount(amt_f.get())
                if amt <= 0: messagebox.showerror("Error", "Amount must be positive."); return
                s, m = banking_logic.create_deposit(self.current_user['id'], aid, i_type.get(), amt, int(ten_f.get()))
                if s: messagebox.showinfo("Success", m); self.navigate("investments")
                else: messagebox.showerror("Error", m)
            except ValueError as e: messagebox.showerror("Input Error", str(e))
            except Exception as e: messagebox.showerror("Error", f"An error occurred: {str(e)}")
        ctk.CTkButton(f_new, text="INITIALIZE INVESTMENT", width=300, height=55, corner_radius=20, fg_color=GOLD_MAIN, hover_color=GOLD_DARK, text_color="black", font=ctk.CTkFont(weight="bold"), command=create).pack(pady=30)

        f_port = ctk.CTkScrollableFrame(tabs.tab("ACTIVE PORTFOLIO"), fg_color="transparent")
        f_port.pack(fill="both", expand=True, padx=20, pady=20)
        deps = banking_logic.get_user_deposits(self.current_user['id'])
        if not deps:
            ctk.CTkLabel(f_port, text="No active investments found.", text_color=TEXT_MUTED).pack(pady=100)
        else:
            for d_id, d_type, p_amt, m_inst, rate, tenure, m_amt, m_date, status in deps:
                row = ctk.CTkFrame(f_port, height=120, corner_radius=25, fg_color="#141414", border_width=1, border_color="#222")
                row.pack(fill="x", pady=10)
                row.pack_propagate(False)
                ctk.CTkLabel(row, text=f"{d_type} - {tenure} MONTHS", font=ctk.CTkFont(size=14, weight="bold"), text_color=GOLD_MAIN).place(x=30, y=20)
                ctk.CTkLabel(row, text=f"Principal: ₹{p_amt or m_inst:,.2f} @ {rate}%", text_color=TEXT_MUTED).place(x=30, y=50)
                ctk.CTkLabel(row, text=f"Maturity Date: {m_date[:10]}", text_color="#555", font=ctk.CTkFont(size=11)).place(x=30, y=80)
                ctk.CTkLabel(row, text=f"₹{m_amt:,.2f}", font=ctk.CTkFont(size=24, weight="bold"), text_color="white").place(x=450, y=35)
                ctk.CTkLabel(row, text="MATURITY VALUE", font=ctk.CTkFont(size=10), text_color=GOLD_DARK).place(x=450, y=70)
                st_lbl = ctk.CTkLabel(row, text=status.upper(), font=ctk.CTkFont(size=10, weight="bold"), fg_color="#1a1a1a", text_color=GOLD_MAIN, width=80, height=25, corner_radius=10)
                st_lbl.place(x=620, y=45)

    def render_loans(self):
        ctk.CTkLabel(self.content, text="Credit Hub", font=ctk.CTkFont(size=32, weight="bold"), text_color=GOLD_MAIN).pack(anchor="w", pady=(0, 40))
        tabs = ctk.CTkTabview(self.content, fg_color="#111", corner_radius=35, border_width=1, border_color="#222")
        tabs.pack(fill="both", expand=True)
        tabs.add("APPLY FOR CREDIT"); tabs.add("EMI CALCULATOR"); tabs.add("ACTIVE INSTRUMENTS")
        
        f_apply = tabs.tab("APPLY FOR CREDIT")
        amt_f = self.create_input_field(f_apply, "REQUIRED CAPITAL", "₹ 100,000+")
        ten_f = self.create_input_field(f_apply, "TENURE (MONTHS)", "12, 24, 36...")
        pur_f = self.create_input_field(f_apply, "STRATEGIC PURPOSE", "Expansion, Asset Acquisition...")
        def apply():
            try:
                amt = self.clean_amount(amt_f.get())
                if amt <= 0: messagebox.showerror("Error", "Amount must be positive."); return
                s, m = banking_logic.apply_loan(self.current_user['id'], amt, int(ten_f.get()), pur_f.get())
                messagebox.showinfo("Intelligence Result", m); self.navigate("loans")
            except ValueError as e: messagebox.showerror("Input Error", str(e))
            except Exception as e: messagebox.showerror("Error", f"An error occurred: {str(e)}")
        ctk.CTkButton(f_apply, text="SUBMIT FOR RISK ANALYSIS", width=350, height=55, corner_radius=18, fg_color=GOLD_MAIN, hover_color=GOLD_DARK, text_color="black", font=ctk.CTkFont(weight="bold"), command=apply).pack(pady=45)

        f_calc = tabs.tab("EMI CALCULATOR")
        c_amt = self.create_input_field(f_calc, "LOAN AMOUNT (PRINCIPAL)", "₹ 0.00")
        c_ten = self.create_input_field(f_calc, "DURATION (MONTHS)", "e.g. 24")
        c_rate = self.create_input_field(f_calc, "ANNUAL INTEREST RATE (%)", "10.5")
        res_frame = ctk.CTkFrame(f_calc, fg_color="#080808", corner_radius=20, height=100)
        res_frame.pack(fill="x", padx=40, pady=20); res_frame.grid_propagate(False)
        emi_res_lbl = ctk.CTkLabel(res_frame, text="MONTHLY EMI: ₹0.00", font=ctk.CTkFont(size=22, weight="bold"), text_color=GOLD_MAIN)
        emi_res_lbl.place(relx=0.5, rely=0.5, anchor="center")
        def run_calc():
            try:
                amt = self.clean_amount(c_amt.get())
                rate = float(c_rate.get().replace("%", "").strip() or 0)
                if amt <= 0: messagebox.showerror("Error", "Amount must be positive."); return
                emi = banking_logic.calculate_emi(amt, int(c_ten.get()), rate)
                emi_res_lbl.configure(text=f"MONTHLY EMI: ₹{emi:,.2f}")
            except ValueError as e: messagebox.showerror("Calc Error", str(e))
            except Exception as e: messagebox.showerror("Error", f"An error occurred: {str(e)}")
        ctk.CTkButton(f_calc, text="CALCULATE INSTALLMENT", width=300, height=50, corner_radius=15, fg_color=GOLD_MAIN, hover_color=GOLD_DARK, text_color="black", command=run_calc).pack(pady=20)

        l_list = ctk.CTkScrollableFrame(tabs.tab("ACTIVE INSTRUMENTS"), fg_color="transparent")
        l_list.pack(fill="both", expand=True, padx=25, pady=25)
        loans = banking_logic.get_user_loans(self.current_user['id'])
        if not loans:
            ctk.CTkLabel(l_list, text="No active credit instruments found.", text_color=TEXT_MUTED).pack(pady=100)
        else:
            for a, t, e, p, st, d in loans:
                row = ctk.CTkFrame(l_list, height=95, corner_radius=20, fg_color="#141414", border_width=1, border_color="#1a1a1a")
                row.pack(fill="x", pady=10); row.grid_propagate(False)
                c = "#2fa572" if st == "approved" else ("#c23e2b" if st == "rejected" else "#b8860b")
                ctk.CTkLabel(row, text=f"₹{a:,.2f}", font=ctk.CTkFont(size=18, weight="bold"), text_color=GOLD_MAIN).place(x=30, y=20)
                ctk.CTkLabel(row, text=p, text_color=TEXT_MUTED).place(x=30, y=50)
                ctk.CTkLabel(row, text=f"EMI: ₹{e:,.2f} | {t} Mo", font=ctk.CTkFont(size=12, weight="bold")).place(x=300, y=35)
                ctk.CTkLabel(row, text=st.upper(), text_color=c, font=ctk.CTkFont(size=13, weight="bold")).place(x=600, y=35)

    def render_analytics(self):
        ctk.CTkLabel(self.content, text="Intelligence Analytics", font=ctk.CTkFont(size=32, weight="bold"), text_color=GOLD_MAIN).pack(anchor="w", pady=(0, 40))
        chart_f = ctk.CTkFrame(self.content, fg_color="#111", corner_radius=35, border_width=1, border_color="#222")
        chart_f.pack(fill="both", expand=True, padx=5, pady=5)
        data = banking_logic.get_spending_analytics(self.current_user['id'])
        if not data:
            ctk.CTkLabel(chart_f, text="Insufficient transaction history for intelligence reports.", font=ctk.CTkFont(size=16), text_color=TEXT_MUTED).pack(pady=120)
            return
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.5), dpi=100)
        fig.patch.set_facecolor('#111')
        cats, vals = zip(*data)
        colors = [GOLD_MAIN, GOLD_DARK, '#333', '#555', GOLD_GLOW]
        ax1.pie(vals, labels=cats, autopct='%1.1f%%', textprops={'color':"w", 'size':10}, startangle=90, pctdistance=0.85, colors=colors)
        centre_circle = plt.Circle((0,0), 0.70, fc='#111')
        ax1.add_artist(centre_circle)
        ax1.set_title("CAPITAL ALLOCATION", color=GOLD_DARK, fontdict={'weight': 'bold'})
        ax2.bar(cats, vals, color=GOLD_MAIN, edgecolor=GOLD_DARK, linewidth=1)
        ax2.set_title("TRANSACTION VOLUME", color=GOLD_DARK, fontdict={'weight': 'bold'})
        ax2.tick_params(colors='w', labelsize=9); ax2.set_facecolor('#111')
        for s in ax2.spines.values(): s.set_edgecolor('#333')
        canvas = FigureCanvasTkAgg(fig, master=chart_f); canvas.draw()
        canvas.get_tk_widget().pack(pady=50, padx=40, fill="both", expand=True)

    def render_profile(self):
        ctk.CTkLabel(self.content, text="Security & Profile", font=ctk.CTkFont(size=32, weight="bold"), text_color=GOLD_MAIN).pack(anchor="w", pady=(0, 40))
        card = ctk.CTkFrame(self.content, fg_color="#111", corner_radius=35, border_width=1, border_color="#222")
        card.pack(fill="x", pady=20)
        conn = banking_logic.get_connection(); c = conn.cursor()
        c.execute("SELECT full_name, email, phone, age, pan_number, aadhaar_number FROM users WHERE id=?", (self.current_user['id'],))
        u = c.fetchone(); conn.close()
        grid = ctk.CTkFrame(card, fg_color="transparent"); grid.pack(fill="both", expand=True, padx=50, pady=50)
        grid.grid_columnconfigure((0, 1), weight=1)
        def add_p(r, col, lbl, val):
            ctk.CTkLabel(grid, text=lbl, font=ctk.CTkFont(size=11, weight="bold"), text_color=GOLD_DARK).grid(row=r*2, column=col, sticky="w", padx=15)
            e = ctk.CTkEntry(grid, width=350, height=45, corner_radius=15, fg_color="#080808", border_color="#222")
            e.insert(0, str(val)); e.grid(row=r*2+1, column=col, padx=15, pady=(5, 20))
            return e
        e_fn = add_p(0, 0, "FULL NAME", u[0]); e_em = add_p(1, 0, "EMAIL", u[1]); e_ph = add_p(2, 0, "MOBILE", u[2])
        e_ag = add_p(0, 1, "AGE", u[3]); e_pn = add_p(1, 1, "PAN ID", u[4]); e_ad = add_p(2, 1, "AADHAAR ID", u[5])
        def save():
            try:
                s, m = banking_logic.update_user_details(self.current_user['id'], e_fn.get(), e_em.get(), e_ph.get(), int(e_ag.get()), e_pn.get(), e_ad.get())
                if s: messagebox.showinfo("Security", "Profile synchronized complete.")
                else: messagebox.showerror("Error", m)
            except ValueError: messagebox.showerror("Error", "Check age format.")
        ctk.CTkButton(card, text="SYNCHRONIZE PROFILE", width=300, height=55, corner_radius=20, fg_color=GOLD_MAIN, hover_color=GOLD_DARK, text_color="black", font=ctk.CTkFont(weight="bold"), command=save).pack(pady=(0, 50))

    def render_admin(self):
        ctk.CTkLabel(self.content, text="Admin Terminal", font=ctk.CTkFont(size=32, weight="bold"), text_color=GOLD_MAIN).pack(anchor="w", pady=(0, 40))
        tabs = ctk.CTkTabview(self.content, fg_color="#111", corner_radius=35, border_width=1, border_color=GOLD_DARK)
        tabs.pack(fill="both", expand=True)
        tabs.add("MEMBER APPROVALS"); tabs.add("USER REPOSITORY")
        f_users = tabs.tab("MEMBER APPROVALS")
        users = banking_logic.admin_get_pending_users()
        if not users:
            ctk.CTkLabel(f_users, text="No pending membership applications.", text_color=TEXT_MUTED).pack(pady=100)
        else:
            for uid, un, fn, em, ph in users:
                row = ctk.CTkFrame(f_users, height=100, corner_radius=20, fg_color="#141414", border_width=1, border_color="#222")
                row.pack(fill="x", pady=10, padx=20); row.pack_propagate(False)
                ctk.CTkLabel(row, text=fn.upper(), font=ctk.CTkFont(size=14, weight="bold"), text_color=GOLD_MAIN).place(x=30, y=25)
                ctk.CTkLabel(row, text=f"{em} • {ph}", text_color=TEXT_MUTED).place(x=30, y=55)
                ctk.CTkButton(row, text="AUTHORIZE", width=140, height=40, fg_color=GOLD_MAIN, text_color="black", command=lambda i=uid: [banking_logic.admin_approve_user(i, 'active'), self.render_admin()]).place(x=580, y=30)

    def show_ai_chat(self):
        chat_win = ctk.CTkToplevel(self)
        chat_win.title("Elite AI Concierge")
        chat_win.geometry("500x750")
        chat_win.configure(fg_color=DEEP_BLACK)
        chat_win.attributes("-topmost", True)
        
        # Header
        header = ctk.CTkFrame(chat_win, height=80, fg_color="#0a0a0a", corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text="✧ ELITE CONCIERGE", font=ctk.CTkFont(size=18, weight="bold"), text_color=GOLD_MAIN).place(relx=0.5, rely=0.4, anchor="center")
        ctk.CTkLabel(header, text="AI POWERED BANKING ASSISTANT", font=ctk.CTkFont(size=9, weight="bold"), text_color="#444").place(relx=0.5, rely=0.7, anchor="center")
        
        def clear_chat():
            for widget in history_f.winfo_children():
                widget.destroy()
            add_message("Concierge", f"Chat history purged. How can I facilitate your banking today, {self.current_user['full_name']}?")

        ctk.CTkButton(header, text="CLEAR", width=60, height=25, corner_radius=10, fg_color="transparent", 
                     border_width=1, border_color="#333", text_color="#666", font=ctk.CTkFont(size=10),
                     command=clear_chat).place(relx=0.9, rely=0.4, anchor="center")

        # Chat History Area
        history_f = ctk.CTkScrollableFrame(chat_win, fg_color="transparent", corner_radius=0)
        history_f.pack(fill="both", expand=True, padx=10, pady=10)

        def add_message(sender, text, is_user=False):
            color = "#1a1a1a" if is_user else "#0a0a0a"
            text_col = "white" if is_user else GOLD_MAIN
            align = "e" if is_user else "w"
            
            msg_f = ctk.CTkFrame(history_f, fg_color=color, corner_radius=15, border_width=1, border_color="#222")
            msg_f.pack(fill="x", pady=8, padx=10 if is_user else (10, 50))
            
            lbl = ctk.CTkLabel(msg_f, text=f"{sender.upper()}\n{text}", font=ctk.CTkFont(size=12), 
                               text_color=text_col, justify="left", wraplength=350)
            lbl.pack(padx=15, pady=10, anchor=align)
            
            # Auto-scroll to bottom
            history_f._parent_canvas.yview_moveto(1.0)

        # Initial Welcome
        add_message("Concierge", f"Welcome, {self.current_user['full_name']}. I am your Elite AI Assistant. How can I facilitate your financial operations today?")

        # Input Area
        input_f = ctk.CTkFrame(chat_win, height=100, fg_color="#0a0a0a", corner_radius=0)
        input_f.pack(fill="x")
        
        entry = ctk.CTkEntry(input_f, width=350, height=50, corner_radius=20, placeholder_text="Inquire about your assets...", 
                             fg_color="#080808", border_color="#222")
        entry.place(relx=0.4, rely=0.5, anchor="center")

        def handle_send(event=None):
            q = entry.get().strip()
            if not q: return
            
            add_message("You", q, is_user=True)
            entry.delete(0, 'end')
            
            # Simulate AI Thinking
            chat_win.after(600, lambda: process_ai_response(q.lower()))

        def process_ai_response(q):
            ans = ""
            if any(x in q for x in ["balance", "money", "much"]):
                accs = banking_logic.get_user_accounts(self.current_user['id'])
                total = sum(a[3] for a in accs)
                ans = f"Your consolidated liquidity across {len(accs)} accounts is ₹{total:,.2f}. You can view individual vault details on your main dashboard."
            elif any(x in q for x in ["transfer", "send"]):
                ans = "To initiate a secure inter-vault transfer, please use the 'Transfer' action on your dashboard or navigate to the Assets section."
            elif any(x in q for x in ["deposit", "fd", "rd", "invest"]):
                ans = "Our current Fixed Deposit rates are at a gold-standard 7.5% APY. You can initialize a new investment instrument in the 'Investments' tab."
            elif any(x in q for x in ["loan", "credit", "borrow"]):
                ans = "Your current elite status qualifies you for priority risk analysis. Navigate to the 'Credit Hub' to explore bespoke lending solutions."
            elif any(x in q for x in ["security", "safe", "protect"]):
                ans = "All operations are secured via 256-bit quantum-resistant encryption. Your assets are monitored 24/7 by our security protocols."
            elif any(x in q for x in ["hello", "hi", "hey"]):
                ans = f"Greetings, {self.current_user['full_name']}. I am at your service. Would you like a summary of your latest transactions or asset allocation?"
            elif "who are you" in q:
                ans = "I am the GTB Elite AI, a bespoke intelligence designed to manage the complex financial needs of our most distinguished members."
            else:
                ans = "I am specialized in elite banking operations. I can assist with balance inquiries, investment analysis, or security protocols. How else may I serve you?"
            
            add_message("Concierge", ans)

        entry.bind("<Return>", handle_send)
        
        send_btn = ctk.CTkButton(input_f, text="➤", width=60, height=50, corner_radius=20, 
                                 fg_color=GOLD_MAIN, text_color="black", font=ctk.CTkFont(size=20),
                                 command=handle_send)
        send_btn.place(relx=0.88, rely=0.5, anchor="center")

    def show_phonepe_qr(self):
        qr_win = ctk.CTkToplevel(self)
        qr_win.title("Global Trust System QR")
        qr_win.geometry("450x650")
        qr_win.configure(fg_color=DEEP_BLACK)
        qr_win.attributes("-topmost", True)
        
        # Header
        ctk.CTkLabel(qr_win, text="GENERIC PAYMENT QR", font=ctk.CTkFont(size=18, weight="bold"), text_color=GOLD_MAIN).pack(pady=(40, 10))
        ctk.CTkLabel(qr_win, text="SCAN TO PAY ANY MERCHANT", font=ctk.CTkFont(size=10, weight="bold"), text_color="#444").pack(pady=(0, 20))
        
        # Generate a generic QR code (e.g., for a dummy UPI ID or a generic payment link)
        # For demonstration, we'll use a placeholder. In a real app, this might be a bank's generic UPI ID or a payment gateway link.
        generic_payment_data = "upi://pay?pa=genericbank@upi&pn=GlobalTrustBank&mc=0000&mode=02&purpose=00"
        qr_pil = banking_logic.generate_qr_code(generic_payment_data)
        
        img = ctk.CTkImage(light_image=qr_pil, dark_image=qr_pil, size=(350, 350))
        ctk.CTkLabel(qr_win, image=img, text="").pack(pady=20)
        
        ctk.CTkLabel(qr_win, text="SCAN WITH ANY UPI APP", font=ctk.CTkFont(size=12, weight="bold"), text_color=TEXT_MUTED).pack(pady=10)
        ctk.CTkLabel(qr_win, text="BENEFICIARY: GLOBAL TRUST BANK", font=ctk.CTkFont(size=14, weight="bold"), text_color="white").pack()
        ctk.CTkLabel(qr_win, text="SECURE & UNIVERSAL PAYMENT", font=ctk.CTkFont(size=9, weight="bold"), text_color=GOLD_DARK).pack(pady=5)
            
        ctk.CTkButton(qr_win, text="CLOSE SECURE WINDOW", width=250, height=45, corner_radius=20, 
                      fg_color="#1a1a1a", text_color="white", border_width=1, border_color="#333",
                      command=qr_win.destroy).pack(pady=30)

    def show_qr(self, acc_no):
        qr_pil = banking_logic.generate_qr_code(acc_no)
        qr_win = ctk.CTkToplevel(self)
        qr_win.title("Elite Private Pay")
        qr_win.geometry("450x650")
        qr_win.configure(fg_color=DEEP_BLACK)
        qr_win.attributes("-topmost", True)
        
        # Header
        ctk.CTkLabel(qr_win, text="ACCOUNT PAYMENT QR", font=ctk.CTkFont(size=18, weight="bold"), text_color=GOLD_MAIN).pack(pady=(40, 10))
        
        # QR Display using ctk.CTkImage for proper scaling and visibility
        img = ctk.CTkImage(light_image=qr_pil, dark_image=qr_pil, size=(350, 350))
        lbl = ctk.CTkLabel(qr_win, image=img, text="")
        lbl.pack(pady=30)
        
        ctk.CTkLabel(qr_win, text="GLOBAL TRUST ELITE PAY", font=ctk.CTkFont(size=14, weight="bold"), text_color=GOLD_MAIN).pack()
        ctk.CTkLabel(qr_win, text=f"VAULT ID: {acc_no}", font=ctk.CTkFont(size=12, family="Courier"), text_color=TEXT_MUTED).pack(pady=10)
        
        ctk.CTkButton(qr_win, text="DISMISS", width=200, height=45, corner_radius=20, 
                      fg_color="#1a1a1a", text_color="white", command=qr_win.destroy).pack(pady=30)

    def show_operations(self, aid):
        self.active_account_id = aid; op_win = ctk.CTkToplevel(self)
        op_win.title("Authorize Transaction"); op_win.geometry("450x600"); op_win.configure(fg_color=DEEP_BLACK); op_win.attributes("-topmost", True)
        ctk.CTkLabel(op_win, text="SECURE OPERATIONS", font=ctk.CTkFont(size=22, weight="bold"), text_color=GOLD_MAIN).pack(pady=50)
        style = {"width": 340, "height": 60, "corner_radius": 20, "font": ctk.CTkFont(weight="bold"), "fg_color": GOLD_MAIN, "hover_color": GOLD_DARK, "text_color": "black"}
        ctk.CTkButton(op_win, text="DEPOSIT ASSETS", **style, command=lambda: [op_win.destroy(), self.deposit_dialog()]).pack(pady=12)
        ctk.CTkButton(op_win, text="WITHDRAW LIQUIDITY", **style, command=lambda: [op_win.destroy(), self.withdraw_dialog()]).pack(pady=12)
        ctk.CTkButton(op_win, text="TRANSFER CAPITAL", **style, command=lambda: [op_win.destroy(), self.transfer_dialog()]).pack(pady=12)
        ctk.CTkButton(op_win, text="TERMINATE ACCOUNT", width=340, height=55, corner_radius=20, fg_color="transparent", border_width=1, border_color="#800", text_color="#800", hover_color="#2d0000", command=lambda: [op_win.destroy(), self.handle_close_account()]).pack(pady=60)

    def show_transaction_qr(self, account_id, trans_type, amount, category, receiver_acc_no=None):
        print(f"show_transaction_qr called with: account_id={account_id}, trans_type={trans_type}, amount={amount}, category={category}, receiver_acc_no={receiver_acc_no}")
        qr_win = ctk.CTkToplevel(self)
        qr_win.title(f"Transaction {trans_type} QR")
        qr_win.geometry("450x700")
        qr_win.configure(fg_color=DEEP_BLACK)
        qr_win.attributes("-topmost", True)

        # Header
        ctk.CTkLabel(qr_win, text=f"TRANSACTION {trans_type.upper()} CONFIRMATION", font=ctk.CTkFont(size=18, weight="bold"), text_color=GOLD_MAIN).pack(pady=(40, 10))
        ctk.CTkLabel(qr_win, text="SCAN FOR TRANSACTION DETAILS", font=ctk.CTkFont(size=10, weight="bold"), text_color="#444").pack(pady=(0, 20))

        # Generate QR code data
        qr_data = f"Type: {trans_type}\nAmount: ₹{amount:,.2f}\nAccount ID: {account_id}\nCategory: {category}"
        if receiver_acc_no:
            qr_data += f"\nRecipient: {receiver_acc_no}"
        
        print(f"QR Data: {qr_data}")
        qr_pil = banking_logic.generate_qr_code(qr_data)
        
        if qr_pil:
            print("QR PIL Image generated successfully.")
            img = ctk.CTkImage(light_image=qr_pil, dark_image=qr_pil, size=(350, 350))
            ctk.CTkLabel(qr_win, image=img, text="").pack(pady=20)
            
            ctk.CTkLabel(qr_win, text=f"AMOUNT: ₹{amount:,.2f}", font=ctk.CTkFont(size=14, weight="bold"), text_color="white").pack()
            ctk.CTkLabel(qr_win, text=f"TYPE: {trans_type.upper()}", font=ctk.CTkFont(size=12), text_color=TEXT_MUTED).pack(pady=5)
            if receiver_acc_no:
                ctk.CTkLabel(qr_win, text=f"TO: {receiver_acc_no}", font=ctk.CTkFont(size=12), text_color=TEXT_MUTED).pack(pady=2)
        else:
            print("QR PIL Image generation failed.")
            ctk.CTkLabel(qr_win, text="QR Code Generation Failed", font=ctk.CTkFont(size=16, weight="bold"), text_color="red").pack(pady=50)

        ctk.CTkButton(qr_win, text="DISMISS", width=200, height=45, corner_radius=20, 
                      fg_color="#1a1a1a", text_color="white", command=qr_win.destroy).pack(pady=30)

    def show_approvals_dialog(self):
        app_win = ctk.CTkToplevel(self); app_win.title("Authorizations"); app_win.geometry("600x500"); app_win.configure(fg_color=DEEP_BLACK); app_win.attributes("-topmost", True)
        ctk.CTkLabel(app_win, text="PENDING AUTHORIZATIONS", font=ctk.CTkFont(size=20, weight="bold"), text_color=GOLD_MAIN).pack(pady=30)
        scroll = ctk.CTkScrollableFrame(app_win, fg_color="transparent"); scroll.pack(fill="both", expand=True, padx=20, pady=20)
        approvals = banking_logic.get_pending_approvals(self.current_user['id'])
        for a_id, a_no, req_name, t_type, amt, recv, ts in approvals:
            row = ctk.CTkFrame(scroll, height=140, corner_radius=25, fg_color="#141414", border_width=1, border_color="#222"); row.pack(fill="x", pady=10); row.pack_propagate(False)
            ctk.CTkLabel(row, text=f"{t_type.upper()} REQUEST", font=ctk.CTkFont(size=13, weight="bold"), text_color=GOLD_MAIN).place(x=20, y=15)
            ctk.CTkLabel(row, text=f"Amount: ₹{amt:,.2f}", font=ctk.CTkFont(size=16, weight="bold"), text_color="white").place(x=20, y=40)
            ctk.CTkLabel(row, text=f"Requested by: {req_name}", text_color=TEXT_MUTED, font=ctk.CTkFont(size=11)).place(x=20, y=70)
            def proc(aid=a_id, act='approved'):
                s, m = banking_logic.process_approval(aid, act)
                if s: messagebox.showinfo("Processed", m); app_win.destroy(); self.navigate("home")
                else: messagebox.showerror("Error", m)
            ctk.CTkButton(row, text="APPROVE", width=100, height=35, fg_color="#1a3a1a", text_color="#2fa572", command=lambda aid=a_id: proc(aid, 'approved')).place(x=350, y=30)
            ctk.CTkButton(row, text="REJECT", width=100, height=35, fg_color="#3a1a1a", text_color="#c23e2b", command=lambda aid=a_id: proc(aid, 'rejected')).place(x=350, y=75)

    def deposit_dialog(self):
        cat_win = ctk.CTkToplevel(self); cat_win.title("Elite Deposit"); cat_win.geometry("450x600"); cat_win.configure(fg_color=DEEP_BLACK); cat_win.attributes("-topmost", True)
        ctk.CTkLabel(cat_win, text="SECURE DEPOSIT", font=ctk.CTkFont(size=20, weight="bold"), text_color=GOLD_MAIN).pack(pady=40)
        cats = ["General", "Investment", "Business", "Salary"]; c_var = ctk.StringVar(value=cats[0])
        ctk.CTkOptionMenu(cat_win, values=cats, variable=c_var, width=320, height=50, fg_color="#1a1a1a", button_color=GOLD_DARK).pack(pady=10)
        amt_e = ctk.CTkEntry(cat_win, placeholder_text="Liquidity Amount ₹", width=320, height=50, corner_radius=15, border_color="#222")
        amt_e.pack(pady=15)
        pin_e = ctk.CTkEntry(cat_win, placeholder_text="Transaction PIN", width=320, height=50, corner_radius=15, border_color="#222", show="*")
        pin_e.pack(pady=15)
        def do():
            try:
                if not banking_logic.verify_transaction_pin(self.current_user['id'], pin_e.get()):
                    messagebox.showerror("Error", "Invalid Transaction PIN."); return
                amt = self.clean_amount(amt_e.get())
                if amt <= 0: messagebox.showerror("Error", "Amount must be positive."); return
                s, m = banking_logic.deposit(self.active_account_id, amt, c_var.get())
                if s: 
                    messagebox.showinfo("Success", m)
                    cat_win.destroy()
                    self.show_transaction_qr(self.active_account_id, "Deposit", amt, c_var.get())
                    self.navigate("home")
                else: messagebox.showerror("Error", m)
            except ValueError as e: messagebox.showerror("Error", str(e))
            except Exception as e: messagebox.showerror("Error", f"An error occurred: {str(e)}")
        ctk.CTkButton(cat_win, text="CONFIRM AUTHORIZATION", width=320, height=60, fg_color=GOLD_MAIN, text_color="black", command=do).pack(pady=30)

    def withdraw_dialog(self):
        cat_win = ctk.CTkToplevel(self); cat_win.title("Elite Withdrawal"); cat_win.geometry("450x600"); cat_win.configure(fg_color=DEEP_BLACK); cat_win.attributes("-topmost", True)
        ctk.CTkLabel(cat_win, text="SECURE WITHDRAWAL", font=ctk.CTkFont(size=20, weight="bold"), text_color=GOLD_MAIN).pack(pady=40)
        cats = ["Shopping", "Bills", "Food", "Entertainment", "General"]; c_var = ctk.StringVar(value=cats[4])
        ctk.CTkOptionMenu(cat_win, values=cats, variable=c_var, width=320, height=50, fg_color="#1a1a1a", button_color=GOLD_DARK).pack(pady=10)
        amt_e = ctk.CTkEntry(cat_win, placeholder_text="Liquidity Amount ₹", width=320, height=50, corner_radius=15, border_color="#222")
        amt_e.pack(pady=15)
        pin_e = ctk.CTkEntry(cat_win, placeholder_text="Transaction PIN", width=320, height=50, corner_radius=15, border_color="#222", show="*")
        pin_e.pack(pady=15)
        def do():
            try:
                if not banking_logic.verify_transaction_pin(self.current_user['id'], pin_e.get()):
                    messagebox.showerror("Error", "Invalid Transaction PIN."); return
                amt = self.clean_amount(amt_e.get())
                if amt <= 0: messagebox.showerror("Error", "Amount must be positive."); return
                s, m = banking_logic.withdraw(self.active_account_id, amt, self.current_user['id'], c_var.get())
                if s: 
                    messagebox.showinfo("Success", m)
                    cat_win.destroy()
                    self.show_transaction_qr(self.active_account_id, "Withdrawal", amt, c_var.get())
                    self.navigate("home")
                else: messagebox.showerror("Error", m)
            except ValueError as e: messagebox.showerror("Error", str(e))
            except Exception as e: messagebox.showerror("Error", f"An error occurred: {str(e)}")
        ctk.CTkButton(cat_win, text="CONFIRM AUTHORIZATION", width=320, height=60, fg_color=GOLD_MAIN, text_color="black", command=do).pack(pady=30)

    def transfer_dialog(self):
        t_win = ctk.CTkToplevel(self); t_win.title("Inter-Vault Transfer"); t_win.geometry("500x650"); t_win.configure(fg_color=DEEP_BLACK); t_win.attributes("-topmost", True)
        ctk.CTkLabel(t_win, text="SECURE TRANSFER", font=ctk.CTkFont(size=20, weight="bold"), text_color=GOLD_MAIN).pack(pady=40)
        acc_e = ctk.CTkEntry(t_win, placeholder_text="Recipient Vault ID", width=350, height=50, corner_radius=15, border_color="#222"); acc_e.pack(pady=10)
        amt_e = ctk.CTkEntry(t_win, placeholder_text="Liquidity Amount ₹", width=350, height=50, corner_radius=15, border_color="#222"); amt_e.pack(pady=10)
        pin_e = ctk.CTkEntry(t_win, placeholder_text="Transaction PIN", width=350, height=50, corner_radius=15, border_color="#222", show="*")
        pin_e.pack(pady=10)
        cats = ["Family", "Services", "Business", "General"]; c_var = ctk.StringVar(value=cats[3])
        ctk.CTkOptionMenu(t_win, values=cats, variable=c_var, width=350, height=50, fg_color="#1a1a1a", button_color=GOLD_DARK).pack(pady=10)
        def do():
            try:
                if not banking_logic.verify_transaction_pin(self.current_user['id'], pin_e.get()):
                    messagebox.showerror("Error", "Invalid Transaction PIN."); return
                amt = self.clean_amount(amt_e.get())
                if amt <= 0: messagebox.showerror("Error", "Amount must be positive."); return
                s, m = banking_logic.transfer(self.active_account_id, acc_e.get(), amt, self.current_user['id'], c_var.get())
                if s: 
                    messagebox.showinfo("Success", m)
                    t_win.destroy()
                    self.show_transaction_qr(self.active_account_id, "Transfer", amt, c_var.get(), acc_e.get())
                    self.navigate("home")
                else: messagebox.showerror("Error", m)
            except ValueError as e: messagebox.showerror("Error", str(e))
            except Exception as e: messagebox.showerror("Error", f"An error occurred: {str(e)}")
        ctk.CTkButton(t_win, text="EXECUTE TRANSFER", width=350, height=60, fg_color=GOLD_MAIN, text_color="black", command=do).pack(pady=30)

    def handle_close_account(self):
        if messagebox.askyesno("Security", "Close this instrument?"): banking_logic.close_account(self.active_account_id); self.navigate("home")

if __name__ == "__main__":
    app = BankingApp()
    app.mainloop()
