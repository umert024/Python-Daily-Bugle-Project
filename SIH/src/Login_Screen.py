import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from assets.colours import COLORS, FONTS
from db import create_user, get_user

def load_login(parent, show_main):
    f = tk.Frame(parent, bg=COLORS["bg_primary"])
    left = tk.Frame(f, bg=COLORS["bg_primary"], width=520); left.pack(side="left", fill="both", expand=True); left.pack_propagate(False)
    right = tk.Frame(f, bg=COLORS["accent_red"], width=430); right.pack(side="right", fill="both"); right.pack_propagate(False)
    try:
        img = Image.open("../assets/Images/bugle_logo.png").resize((300, 80)); logo = ImageTk.PhotoImage(img)
        lbl = tk.Label(left, image=logo, bg=COLORS["bg_primary"]); lbl.image = logo; lbl.pack(pady=(36, 6))
    except: tk.Label(left, text="DAILY BUGLE", font=FONTS["masthead"], fg=COLORS["accent_red"], bg=COLORS["bg_primary"]).pack(pady=(36, 6))
    tk.Label(left, text="The Voice of the City  —  Est. 1947", font=FONTS["caption"], fg=COLORS["text_muted"], bg=COLORS["bg_primary"]).pack()
    for h, p in [(3, (10, 0)), (1, (2, 0))]: tk.Frame(left, bg=[COLORS["accent_red"], COLORS["accent_gold"]][h==1], height=h).pack(fill="x", padx=40, pady=p)
    s_var, form = tk.StringVar(), tk.Frame(left, bg=COLORS["bg_primary"])
    tk.Label(left, textvariable=s_var, font=FONTS["byline"], bg=COLORS["bg_primary"], fg=COLORS["accent_red"]).pack(pady=(6, 0))
    form.pack(pady=6, padx=55, fill="x")
    tk.Button(left, text="Continue as Guest  →", bg=COLORS["bg_primary"], fg=COLORS["text_muted"], font=FONTS["byline"], relief="flat", cursor="hand2", bd=0, command=lambda: show_main(None)).pack(side="bottom", pady=14)

    def _ent(p, v, h=""): 
        e = tk.Entry(p, textvariable=v, show=h, font=FONTS["body"], width=32, bg=COLORS["bg_secondary"], relief="flat", highlightthickness=1, highlightbackground=COLORS["border_light"], highlightcolor=COLORS["accent_red"])
        e.pack(pady=(2, 10), ipady=6); return e
    def _btn(p, t, c, a=True): tk.Button(p, text=t, command=c, bg=COLORS["accent_red"] if a else COLORS["bg_primary"], fg="white" if a else COLORS["accent_red"], font=FONTS["nav"], relief="flat", cursor="hand2", width=26, pady=6, bd=0).pack(pady=(4, 2))

    def show_login():
        s_var.set(""); [w.destroy() for w in form.winfo_children()]
        tk.Label(form, text="SIGN IN", font=FONTS["section"], bg=COLORS["bg_primary"]).pack(pady=(8, 18))
        u_v, p_v = tk.StringVar(), tk.StringVar()
        for t, v, h in [("Username", u_v, ""), ("Password", p_v, "*")]:
            tk.Label(form, text=t, font=FONTS["byline"], bg=COLORS["bg_primary"], fg=COLORS["text_secondary"], anchor="w").pack(fill="x")
            _ent(form, v, h)
        def do_l():
            u, p = u_v.get().strip(), p_v.get().strip()
            if not u or not p: return s_var.set("⚠ Enter both fields.")
            user = get_user(u, p); (s_var.set(""), show_main(user["id"])) if user else s_var.set("✗ Wrong credentials.")
        _btn(form, "LOGIN  →", do_l); form.bind_all("<Return>", lambda e: do_l())
        tk.Frame(form, bg=COLORS["border_light"], height=1).pack(fill="x", pady=10)
        tk.Button(form, text="Create account →", bg=COLORS["bg_primary"], fg=COLORS["accent_red"], bd=0, command=show_signup).pack()

    def show_signup():
        s_var.set(""); [w.destroy() for w in form.winfo_children()]
        tk.Label(form, text="CREATE ACCOUNT", font=FONTS["section"], bg=COLORS["bg_primary"]).pack(pady=(8, 18))
        flds = {k: tk.StringVar() for k in ['e', 'u', 'p', 'c']}
        for l, k, h in [("Email Address","e",""),("Username","u",""),("Password","p","*"),("Confirm Password","c","*")]:
            tk.Label(form, text=l, font=FONTS["byline"], bg=COLORS["bg_primary"], anchor="w").pack(fill="x")
            _ent(form, flds[k], h)
        def do_s():
            e, u, p, c = [flds[x].get().strip() for x in 'eupc']
            if not all([e,u,p,c]): return s_var.set("⚠ Fill all fields.")
            if "@" not in e: return s_var.set("⚠ Invalid email.")
            if p != c: return s_var.set("✗ Passwords mismatch.")
            if create_user(u,e,p): messagebox.showinfo("Welcome", "Account created!"); show_login()
            else: s_var.set("✗ Username/Email exists.")
        _btn(form, "CREATE ACCOUNT  →", do_s)
        tk.Frame(form, bg=COLORS["border_light"], height=1).pack(fill="x", pady=10)
        tk.Button(form, text="← Back", bg=COLORS["bg_primary"], fg=COLORS["accent_red"], bd=0, command=show_login).pack()

    tk.Frame(right, bg=COLORS["accent_gold"], width=3).place(relx=0.08, rely=0.1, relheight=0.8)
    tk.Label(right, text="THE\nDAILY BUGLE", font=FONTS["masthead"], fg="white", bg=COLORS["accent_red"]).place(relx=0.55, rely=0.22, anchor="center")
    for t, r, s in [("RSS News Aggregator", 0.42, "section"), ("Multiple Sources • Real-time", 0.50, "body"), ("English • Hindi • Arabic • Urdu", 0.56, "body"), ]:
        tk.Label(right, text=t, font=FONTS[s], fg="white" if r==0.42 else COLORS["bg_secondary"], bg=COLORS["accent_red"]).place(relx=0.55, rely=r, anchor="center")
    show_login(); return f