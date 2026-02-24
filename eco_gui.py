import customtkinter as ctk
from tkinter import messagebox
from types import SimpleNamespace
import threading
import time
import random
import tkinter as tk
import json
import os

# ─────────────────────────────────────────────
#  BACKEND — swap mock with your real import
# ─────────────────────────────────────────────
from services.carbon_calculator import analyze_carbon


# ─────────────────────────────────────────────
#  THEME
# ─────────────────────────────────────────────
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

BG     = "#F5FAF5"
BG2    = "#EDF5ED"
CARD   = "#FFFFFF"
CARD2  = "#F0F7F0"
BORDER = "#C8E0C8"
ACCENT = "#3DAF6E"
TEAL   = "#2A9D8F"
LIME   = "#6DBF67"
WARN   = "#E0A458"
DANGER = "#D95F6E"
WHITE  = "#FFFFFF"
MUTED  = "#6B9E7A"
DIM    = "#B0CEB8"
BLACK  = "#1A2E1A"

F_H1   = ("Courier New", 20, "bold")
F_H2   = ("Courier New", 13, "bold")
F_BODY = ("Courier New", 15)
F_DESC = ("Courier New", 13)
F_SMALL= ("Courier New", 10)
F_MONO = ("Courier New", 11, "bold")
F_MED  = ("Courier New", 15, "bold")


# ─────────────────────────────────────────────
#  PERSISTENT USER STORE  (saves to users.json)
# ─────────────────────────────────────────────
USERS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.json")

def _load_users():
    """Load users from disk. Always includes built-in demo accounts."""
    base = {"admin": "admin123", "demo": "demo"}
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r") as f:
                saved = json.load(f)
            base.update(saved)
        except Exception:
            pass
    return base

def _save_users(users_dict):
    """Persist users to disk (excludes built-in demo accounts)."""
    to_save = {u: p for u, p in users_dict.items()
               if u not in ("admin", "demo")}
    try:
        with open(USERS_FILE, "w") as f:
            json.dump(to_save, f, indent=2)
    except Exception as e:
        print(f"[EcoSphere] Could not save users: {e}")

# Live dict — loaded from file at startup, written on every new signup
DUMMY_USERS = _load_users()


# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
def mk_card(parent, **kw):
    return ctk.CTkFrame(parent, fg_color=CARD, border_width=1,
                        border_color=BORDER, corner_radius=14, **kw)

def mk_entry(parent, ph, show=None, w=320):
    return ctk.CTkEntry(parent, placeholder_text=ph, fg_color=CARD2,
                        border_color=BORDER, text_color=BLACK,
                        placeholder_text_color=DIM, font=F_BODY,
                        corner_radius=8, width=w, height=40, show=show)

def mk_btn(parent, text, cmd, w=200, color=ACCENT, tcolor=WHITE, **kw):
    return ctk.CTkButton(parent, text=text, command=cmd, fg_color=color,
                         hover_color=LIME, text_color=tcolor,
                         font=("Courier New", 12, "bold"), corner_radius=8,
                         width=w, height=40, **kw)

def mk_ghost(parent, text, cmd, w=200, **kw):
    return ctk.CTkButton(parent, text=text, command=cmd, fg_color="transparent",
                         hover_color=CARD2, text_color=ACCENT,
                         border_color=BORDER, border_width=1,
                         font=("Courier New", 12, "bold"), corner_radius=8,
                         width=w, height=40, **kw)

def mk_label(parent, text, color=BLACK, font=F_BODY, **kw):
    return ctk.CTkLabel(parent, text=text, text_color=color, font=font, **kw)

def divider(parent):
    ctk.CTkFrame(parent, height=1, fg_color=BORDER).pack(fill="x", pady=6)


# ─────────────────────────────────────────────
#  PARTICLE CANVAS (login bg)
# ─────────────────────────────────────────────
class ParticleBG(tk.Canvas):
    GLYPHS = ["◆", "●", "▲", "+", "○", "◇", "⬡"]
    def __init__(self, parent, **kw):
        super().__init__(parent, bg="#D6EDD6", highlightthickness=0, **kw)
        self._alive = True
        self._pts = []
        self.after(120, self._init)

    def _init(self):
        w, h = max(self.winfo_width(), 800), max(self.winfo_height(), 600)
        for _ in range(55):
            x, y = random.randint(0, w), random.randint(0, h)
            g = random.choice(self.GLYPHS)
            c = random.choice([ACCENT, TEAL, DIM, "#A8D8A8", "#C5E8C5"])
            sz = random.randint(7, 14)
            item = self.create_text(x, y, text=g, fill=c, font=("Courier New", sz))
            self._pts.append({"i": item, "x": float(x), "y": float(y),
                               "dx": random.uniform(-0.3, 0.3),
                               "dy": random.uniform(-0.6, -0.2)})
        self._tick()

    def _tick(self):
        if not self._alive: return
        w, h = self.winfo_width() or 800, self.winfo_height() or 600
        for p in self._pts:
            p["x"] += p["dx"]; p["y"] += p["dy"]
            if p["y"] < -20:
                p["y"] = h + 20; p["x"] = random.randint(0, w)
            if not (0 <= p["x"] <= w): p["dx"] *= -1
            self.coords(p["i"], p["x"], p["y"])
        self.after(50, self._tick)

    def stop(self): self._alive = False


# ═════════════════════════════════════════════
#  LOGIN PAGE
# ═════════════════════════════════════════════
class LoginPage(ctk.CTkFrame):
    def __init__(self, parent, on_login, on_signup):
        super().__init__(parent, fg_color=BG)
        self._on_login = on_login
        self._build(on_signup)

    def _build(self, on_signup):
        self.columnconfigure(0, weight=2)
        self.columnconfigure(1, weight=3)
        self.rowconfigure(0, weight=1)

        left = ctk.CTkFrame(self, fg_color="#C8E6C8", corner_radius=0)
        left.grid(row=0, column=0, sticky="nsew")
        ParticleBG(left).place(relwidth=1, relheight=1)
        ov = ctk.CTkFrame(left, fg_color="transparent")
        ov.place(relx=0.5, rely=0.5, anchor="center")
        mk_label(ov, "ECO",    ACCENT, ("Courier New", 64, "bold")).pack()
        mk_label(ov, "SPHERE", TEAL,   ("Courier New", 40, "bold")).pack()
        ctk.CTkFrame(ov, height=2, fg_color=BORDER, width=220).pack(pady=14)
        mk_label(ov, "Carbon Intelligence Platform", MUTED, F_BODY).pack()
        mk_label(ov, "Track  ·  Reduce  ·  Earn",   DIM,   F_SMALL).pack(pady=4)

        right = ctk.CTkFrame(self, fg_color=BG2, corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew")
        form = ctk.CTkFrame(right, fg_color="transparent")
        form.place(relx=0.5, rely=0.5, anchor="center")
        mk_label(form, "SIGN IN",                    ACCENT, F_H1).pack(anchor="w")
        mk_label(form, "Access your carbon dashboard", MUTED, F_SMALL).pack(anchor="w", pady=(2, 26))
        mk_label(form, "USERNAME", MUTED, F_SMALL).pack(anchor="w")
        self._u = mk_entry(form, "your username", w=360)
        self._u.pack(pady=(3, 14))
        mk_label(form, "PASSWORD", MUTED, F_SMALL).pack(anchor="w")
        self._p = mk_entry(form, "your password", show="●", w=360)
        self._p.pack(pady=(3, 22))
        self._err = mk_label(form, "", DANGER, F_SMALL)
        self._err.pack()
        mk_btn(form,   "▶  LOGIN",       self._try_login, w=360).pack(pady=(6, 10))
        mk_ghost(form, "CREATE ACCOUNT", on_signup,       w=360).pack()
        mk_label(form, "\nDemo: admin / admin123", DIM, F_SMALL).pack()

    def _try_login(self):
        u, p = self._u.get().strip(), self._p.get().strip()
        if DUMMY_USERS.get(u) == p:
            self._on_login(u)
        else:
            self._err.configure(text="✗  Invalid credentials")


# ═════════════════════════════════════════════
#  SIGNUP PAGE
# ═════════════════════════════════════════════
class SignupPage(ctk.CTkFrame):
    def __init__(self, parent, on_done, on_back):
        super().__init__(parent, fg_color=BG)
        self._on_done = on_done
        self._build(on_back)

    def _build(self, on_back):
        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.place(relx=0.5, rely=0.5, anchor="center")
        mk_label(wrap, "CREATE ACCOUNT",       ACCENT, F_H1).pack(anchor="w")
        mk_label(wrap, "Join the green revolution", MUTED, F_SMALL).pack(anchor="w", pady=(2, 22))
        self._fields = {}
        for lbl, ph, hidden in [("FULL NAME","full name",False),("USERNAME","choose username",False),
                                 ("EMAIL","email address",False),("PASSWORD","password",True),
                                 ("CONFIRM","confirm password",True)]:
            mk_label(wrap, lbl, MUTED, F_SMALL).pack(anchor="w")
            e = mk_entry(wrap, ph, show="●" if hidden else None, w=380)
            e.pack(pady=(3, 12))
            self._fields[lbl] = e
        self._err = mk_label(wrap, "", DANGER, F_SMALL)
        self._err.pack()
        mk_btn(wrap,   "▶  CREATE ACCOUNT", self._submit, w=380).pack(pady=(8, 10))
        mk_ghost(wrap, "◀  BACK TO LOGIN",  on_back,      w=380).pack()

    def _submit(self):
        u = self._fields["USERNAME"].get().strip()
        p = self._fields["PASSWORD"].get().strip()
        c = self._fields["CONFIRM"].get().strip()
        n = self._fields["FULL NAME"].get().strip()
        if not all([u, p, n]):   self._err.configure(text="✗  All fields required"); return
        if p != c:               self._err.configure(text="✗  Passwords don't match"); return
        if u in DUMMY_USERS:     self._err.configure(text="✗  Username taken"); return
        DUMMY_USERS[u] = p
        _save_users(DUMMY_USERS)   # ← persist to users.json
        messagebox.showinfo("EcoSphere",
                            f"Account created for {n}!\nPlease sign in with your new credentials.")
        self._on_done(u)


# ═════════════════════════════════════════════
#  RESULTS PANEL  — plain CTkFrame, shown in-app
# ═════════════════════════════════════════════
class ResultsPanel(ctk.CTkFrame):
    GRADE_COLOR = {"A": ACCENT, "B": TEAL, "C": WARN, "D": DANGER}
    GRADE_WORD  = {"A": "EXCELLENT", "B": "GOOD", "C": "MODERATE", "D": "HIGH RISK"}

    def __init__(self, parent, result, on_back):
        super().__init__(parent, fg_color="transparent")
        self._build(result, on_back)

    def _build(self, r, on_back):
        gc = self.GRADE_COLOR.get(r["eco_grade"], ACCENT)

        # ── top bar with back button ──────────
        topbar = ctk.CTkFrame(self, fg_color=CARD2, corner_radius=10)
        topbar.pack(fill="x", pady=(0, 10))
        ti = ctk.CTkFrame(topbar, fg_color="transparent")
        ti.pack(fill="x", padx=14, pady=10)
        mk_ghost(ti, "◀  BACK TO DASHBOARD", on_back, w=200).pack(side="left")
        mk_label(ti, "ANALYSIS RESULTS", ACCENT, F_H2).pack(side="right")

        # ── scrollable content ────────────────
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                        scrollbar_button_color=BORDER)
        scroll.pack(fill="both", expand=True)

        # HERO CARD
        hero = mk_card(scroll)
        hero.pack(fill="x", pady=(0, 10))
        hi = ctk.CTkFrame(hero, fg_color="transparent")
        hi.pack(padx=20, pady=22, fill="x")
        cols = ctk.CTkFrame(hi, fg_color="transparent")
        cols.pack(fill="x")

        # Emission
        lc = ctk.CTkFrame(cols, fg_color="transparent")
        lc.pack(side="left", expand=True)
        mk_label(lc, "MONTHLY EMISSION", MUTED, F_SMALL).pack()
        mk_label(lc, f"{r['predicted_emission']}", gc,
                 ("Courier New", 48, "bold")).pack()
        mk_label(lc, "kg  CO₂e", MUTED, F_SMALL).pack()

        ctk.CTkFrame(cols, width=1, fg_color=BORDER).pack(side="left", fill="y", padx=18, pady=4)

        # Grade
        mc = ctk.CTkFrame(cols, fg_color="transparent")
        mc.pack(side="left", expand=True)
        mk_label(mc, "ECO GRADE", MUTED, F_SMALL).pack()
        gb = ctk.CTkFrame(mc, fg_color=gc, corner_radius=16, width=76, height=76)
        gb.pack(pady=5); gb.pack_propagate(False)
        mk_label(gb, r["eco_grade"], WHITE,
                 ("Courier New", 40, "bold")).place(relx=0.5, rely=0.5, anchor="center")
        mk_label(mc, self.GRADE_WORD.get(r["eco_grade"], ""), gc, F_SMALL).pack()

        ctk.CTkFrame(cols, width=1, fg_color=BORDER).pack(side="left", fill="y", padx=18, pady=4)

        # Impact
        rc = ctk.CTkFrame(cols, fg_color="transparent")
        rc.pack(side="left", expand=True)
        mk_label(rc, "IMPACT LEVEL", MUTED, F_SMALL).pack()
        il_col = ACCENT if "Low" in r["impact_level"] else \
                 WARN if "Moderate" in r["impact_level"] else DANGER
        ib = ctk.CTkFrame(rc, fg_color=il_col, corner_radius=8)
        ib.pack(pady=6)
        mk_label(ib, f"  {r['impact_level'].upper()}  ",
                 WHITE, ("Courier New", 10, "bold")).pack(padx=8, pady=7)
        mk_label(rc, r["cluster_group"], MUTED, F_SMALL).pack()

        # STATS ROW
        sg = ctk.CTkFrame(scroll, fg_color="transparent")
        sg.pack(fill="x", pady=(0, 10))
        sg.columnconfigure((0, 1, 2), weight=1, uniform="s")
        for ci, (icon, val, sub, col) in enumerate([
            ("🎯", r["dominant_emission_source"], "Dominant Source",     WARN),
            ("💚", f"{r['carbon_saved']} kg",     "Carbon Saved",        ACCENT),
            ("⭐", f"{r['green_points']:,}",       "Green Points Earned", LIME),
        ]):
            sc = mk_card(sg)
            sc.grid(row=0, column=ci, padx=4, sticky="nsew")
            si = ctk.CTkFrame(sc, fg_color="transparent")
            si.pack(padx=14, pady=16)
            mk_label(si, icon, col, ("Courier New", 22)).pack()
            mk_label(si, val,  col, ("Courier New", 13, "bold")).pack(pady=(5, 2))
            mk_label(si, sub,  MUTED, F_SMALL).pack()

        # BREAKDOWN
        brk = mk_card(scroll)
        brk.pack(fill="x", pady=(0, 10))
        bki = ctk.CTkFrame(brk, fg_color="transparent")
        bki.pack(padx=18, pady=16, fill="x")
        mk_label(bki, "⚡  EMISSION BREAKDOWN", TEAL, F_H2).pack(anchor="w")
        divider(bki)
        for src, is_dom in [("🚗  Transport",   r["dominant_emission_source"] == "Transport"),
                             ("⚡  Electricity", r["dominant_emission_source"] == "Electricity"),
                             ("🛍  Shopping",    r["dominant_emission_source"] == "Shopping")]:
            row = ctk.CTkFrame(bki, fg_color=CARD2, corner_radius=8)
            row.pack(fill="x", pady=3)
            lf = ctk.CTkFrame(row, fg_color="transparent")
            lf.pack(side="left", padx=14, pady=10)
            mk_label(lf, src, WARN if is_dom else MUTED, F_MONO).pack(anchor="w")
            if is_dom:
                mk_label(lf, "● PRIMARY CONTRIBUTOR", WARN, F_SMALL).pack(anchor="w")
                tag = ctk.CTkFrame(row, fg_color=WARN, corner_radius=6)
                tag.pack(side="right", padx=14, pady=10)
                mk_label(tag, " DOMINANT ", WHITE, F_SMALL).pack(padx=6, pady=4)

        # SUGGESTIONS
        sug = mk_card(scroll)
        sug.pack(fill="x", pady=(0, 10))
        si2 = ctk.CTkFrame(sug, fg_color="transparent")
        si2.pack(padx=18, pady=16, fill="x")
        mk_label(si2, "💡  SMART SUGGESTIONS", TEAL, F_H2).pack(anchor="w")
        divider(si2)
        for tip in r["suggestions"]:
            row = ctk.CTkFrame(si2, fg_color=CARD2, corner_radius=8)
            row.pack(fill="x", pady=4)
            inner = ctk.CTkFrame(row, fg_color="transparent")
            inner.pack(padx=14, pady=10, fill="x")
            mk_label(inner, "◆", ACCENT, F_MONO).pack(side="left")
            mk_label(inner, f"  {tip}", BLACK, F_BODY,
                     wraplength=460, justify="left").pack(side="left", fill="x")


# ═════════════════════════════════════════════
#  SIDEBAR PANEL  — shown by default on dashboard
# ═════════════════════════════════════════════
class SidebarPanel(ctk.CTkFrame):
    TIPS = [
        "Switching to public transport cuts transport emissions by up to 70%.",
        "LED bulbs use 75% less energy than incandescent bulbs.",
        "Buying second-hand reduces shopping emissions significantly.",
        "Unplugging devices on standby can save up to 10% on electricity.",
        "A plant-based meal once a week can save 50 kg CO₂ per year.",
    ]

    def __init__(self, parent, history, points_ref, on_view_result):
        super().__init__(parent, fg_color="transparent")
        self._history       = history
        self._pts           = points_ref
        self._on_view       = on_view_result
        self._build()

    def _build(self):
        mk_label(self, "DASHBOARD", ACCENT, F_H1).pack(anchor="w", pady=(0, 14))

        # HISTORY CARD
        hc = mk_card(self)
        hc.pack(fill="x", pady=(0, 10))
        hci = ctk.CTkFrame(hc, fg_color="transparent")
        hci.pack(padx=16, pady=14, fill="x")
        hr = ctk.CTkFrame(hci, fg_color="transparent")
        hr.pack(fill="x")
        mk_label(hr, "📋", BLACK, ("Courier New", 18)).pack(side="left")
        mk_label(hr, "  HISTORY", TEAL, F_H2).pack(side="left")
        divider(hci)
        self._hist_frame = ctk.CTkScrollableFrame(hci, fg_color="transparent",
                                                   height=130, scrollbar_button_color=BORDER)
        self._hist_frame.pack(fill="x")
        self._hist_empty = mk_label(self._hist_frame, "Run an analysis to see history.",
                                    DIM, F_SMALL)
        self._hist_empty.pack(pady=16)

        # REWARDS CARD
        rc = mk_card(self)
        rc.pack(fill="x", pady=(0, 10))
        rci = ctk.CTkFrame(rc, fg_color="transparent")
        rci.pack(padx=16, pady=14, fill="x")
        rr = ctk.CTkFrame(rci, fg_color="transparent")
        rr.pack(fill="x")
        mk_label(rr, "⭐", BLACK, ("Courier New", 18)).pack(side="left")
        mk_label(rr, "  REWARDS", TEAL, F_H2).pack(side="left")
        divider(rci)
        self._pts_lbl = mk_label(rci, "——", DIM, ("Courier New", 36, "bold"))
        self._pts_lbl.pack()
        mk_label(rci, "GREEN POINTS", MUTED, F_SMALL).pack()

        # BADGE CARD
        bc = mk_card(self)
        bc.pack(fill="x", pady=(0, 10))
        bci = ctk.CTkFrame(bc, fg_color="transparent")
        bci.pack(padx=16, pady=14, fill="x")
        br = ctk.CTkFrame(bci, fg_color="transparent")
        br.pack(fill="x")
        mk_label(br, "🏆", BLACK, ("Courier New", 18)).pack(side="left")
        mk_label(br, "  BADGE LEVEL", TEAL, F_H2).pack(side="left")
        divider(bci)
        self._badge_lbl = mk_label(bci, "🌱  Beginner", BLACK, F_MED)
        self._badge_lbl.pack(pady=4)
        self._badge_sub = mk_label(bci, "Run your first analysis to unlock",
                                   DIM, F_SMALL)
        self._badge_sub.pack()

        # TIPS CARD
        tc = mk_card(self)
        tc.pack(fill="x")
        tci = ctk.CTkFrame(tc, fg_color="transparent")
        tci.pack(padx=16, pady=14, fill="x")
        tr = ctk.CTkFrame(tci, fg_color="transparent")
        tr.pack(fill="x")
        mk_label(tr, "💡", BLACK, ("Courier New", 18)).pack(side="left")
        mk_label(tr, "  QUICK TIP", TEAL, F_H2).pack(side="left")
        divider(tci)
        mk_label(tci, random.choice(self.TIPS), MUTED, F_DESC,
                 wraplength=300, justify="left").pack(anchor="w")

    def refresh(self):
        """Call this after every analysis to update all sidebar widgets."""
        pts = self._pts[0]

        # Points
        self._pts_lbl.configure(text=f"{pts:,}", text_color=ACCENT)

        # Badge
        if pts < 5000:
            self._badge_lbl.configure(text="🌱  Beginner")
            self._badge_sub.configure(text=f"Earn {5000-pts:,} more pts to level up",
                                      text_color=MUTED)
        elif pts < 20000:
            self._badge_lbl.configure(text="🌿  Eco Saver")
            self._badge_sub.configure(text=f"Earn {20000-pts:,} more pts to level up",
                                      text_color=MUTED)
        else:
            self._badge_lbl.configure(text="🌳  Carbon Champion")
            self._badge_sub.configure(text="Maximum level! You're a hero 🎉",
                                      text_color=LIME)

        # History rows
        for w in self._hist_frame.winfo_children():
            w.destroy()
        if not self._history:
            mk_label(self._hist_frame, "No analyses yet.", DIM, F_SMALL).pack(pady=16)
            return
        for rec in reversed(self._history[-6:]):
            r = rec["result"]
            gc = {"A": ACCENT, "B": TEAL, "C": WARN, "D": DANGER}.get(r["eco_grade"], BLACK)
            row = ctk.CTkFrame(self._hist_frame, fg_color=CARD2, corner_radius=6)
            row.pack(fill="x", pady=2)
            # Grade
            mk_label(row, r["eco_grade"], gc,
                     ("Courier New", 13, "bold")).pack(side="left", padx=8, pady=6)
            # Info
            inf = ctk.CTkFrame(row, fg_color="transparent")
            inf.pack(side="left", fill="y", pady=4)
            mk_label(inf, f"{r['predicted_emission']} kg", BLACK,
                     ("Courier New", 10, "bold")).pack(anchor="w")
            mk_label(inf, rec["ts"], MUTED,
                     ("Courier New", 9)).pack(anchor="w")
            # VIEW button — opens ResultsPanel inline
            ctk.CTkButton(
                row, text="VIEW", width=44, height=24,
                fg_color=CARD2, hover_color=BORDER,
                text_color=TEAL, font=("Courier New", 9, "bold"),
                corner_radius=6,
                command=lambda result=rec["result"]: self._on_view(result)
            ).pack(side="right", padx=6, pady=6)


# ═════════════════════════════════════════════
#  DASHBOARD
# ═════════════════════════════════════════════
class Dashboard(ctk.CTkFrame):
    INPUT_SPECS = [
        ("distance_km",
         "🚗  Daily Travel Distance", "km", "0 – 500",
         "Total km you travel daily using your primary transport mode."),
        ("transport_factor",
         "⚙  Transport Emission Factor", "", "0.0 – 0.3",
         "CO₂ per km.  Car (Petrol) ≈ 0.21  ·  Car (EV) ≈ 0.05  ·  Bus ≈ 0.089  ·  Train ≈ 0.041  ·  Bike/Walk = 0"),
        ("electricity_kwh",
         "⚡  Monthly Electricity Usage", "kWh", "0 – 2000",
         "Total electricity consumed this month. Check your utility bill for the exact figure."),
        ("shopping_amount",
         "🛍  Monthly Shopping Spend", "₹", "0 – 1,00,000",
         "Total money spent on all shopping categories combined this month."),
        ("shopping_factor",
         "♻  Shopping Emission Factor", "", "0.3 – 1.2",
         "Carbon impact per ₹ spent.  Fast Fashion ≈ 0.8  ·  Groceries ≈ 0.3  ·  Electronics ≈ 1.2  ·  Online Mixed ≈ 0.5"),
    ]

    def __init__(self, parent, username, on_logout, history, points_ref):
        super().__init__(parent, fg_color=BG)
        self._username  = username
        self._on_logout = on_logout
        self._history   = history
        self._pts       = points_ref
        self._entries   = {}
        self._busy      = False
        self._build()

    def _build(self):
        # ── NAV BAR ──────────────────────────
        nav = ctk.CTkFrame(self, fg_color=CARD, height=56, corner_radius=0,
                           border_width=1, border_color=BORDER)
        nav.pack(fill="x"); nav.pack_propagate(False)
        ni = ctk.CTkFrame(nav, fg_color="transparent")
        ni.pack(fill="both", expand=True, padx=22)
        mk_label(ni, "⬡ ECOSPHERE", ACCENT, F_MONO).pack(side="left", pady=16)
        mk_label(ni, "  Carbon Intelligence Platform", MUTED, F_SMALL).pack(side="left", pady=16)
        rn = ctk.CTkFrame(ni, fg_color="transparent")
        rn.pack(side="right", pady=10)
        mk_label(rn, f"● {self._username.upper()}", ACCENT, F_SMALL).pack(side="left", padx=14)
        mk_ghost(rn, "LOGOUT", self._logout, w=100).pack(side="left")

        # ── BODY (left form + right panel slot) ──
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=22, pady=16)
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        self._build_form(body)

        # Right panel container — sidebar and results swap inside here
        self._right_container = ctk.CTkFrame(body, fg_color="transparent")
        self._right_container.grid(row=0, column=1, sticky="nsew")

        # Build sidebar and results holder
        self._sidebar = SidebarPanel(
            self._right_container,
            self._history,
            self._pts,
            on_view_result=self._show_results
        )
        # Results panel placeholder — built fresh on each analysis
        self._results_panel = None

        # Show sidebar by default
        self._sidebar.pack(fill="both", expand=True)

    # ─── LEFT FORM ────────────────────────────
    def _build_form(self, parent):
        left = ctk.CTkFrame(parent, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        mk_label(left, "CARBON ANALYZER", ACCENT, F_H1).pack(anchor="w", pady=(0, 2))
        self._subtitle = mk_label(
            left,
            "Fill in your lifestyle data — results appear on the right",
            MUTED, F_SMALL)
        self._subtitle.pack(anchor="w", pady=(0, 14))

        scroll = ctk.CTkScrollableFrame(left, fg_color="transparent",
                                        scrollbar_button_color=BORDER)
        scroll.pack(fill="both", expand=True)

        for key, label, unit, rng, desc in self.INPUT_SPECS:
            card = mk_card(scroll)
            card.pack(fill="x", pady=5)
            ci = ctk.CTkFrame(card, fg_color="transparent")
            ci.pack(padx=18, pady=14, fill="x")
            top = ctk.CTkFrame(ci, fg_color="transparent")
            top.pack(fill="x")
            mk_label(top, label, BLACK, F_MONO).pack(side="left")
            if unit:
                mk_label(top, f"  ({unit})", MUTED, F_SMALL).pack(side="left")
            mk_label(top, f"Range: {rng}", TEAL, F_SMALL).pack(side="right")
            mk_label(ci, desc, MUTED, F_DESC,
                     wraplength=500, justify="left").pack(anchor="w", pady=(6, 10))
            e = mk_entry(ci, f"e.g. {rng.split('–')[0].strip()}", w=0)
            e.pack(fill="x")
            self._entries[key] = e

        self._analyze_btn = mk_btn(scroll, "▶  ANALYZE MY FOOTPRINT", self._run, w=0)
        self._analyze_btn.pack(fill="x", pady=(14, 4))
        self._status = mk_label(scroll, "", MUTED, F_SMALL)
        self._status.pack()

    # ─── SWAP HELPERS ─────────────────────────
    def _show_sidebar(self):
        """Hide results, show sidebar."""
        if self._results_panel:
            self._results_panel.pack_forget()
        self._sidebar.pack(fill="both", expand=True)

    def _show_results(self, result):
        """Hide sidebar, show results panel (built fresh each time)."""
        self._sidebar.pack_forget()
        if self._results_panel:
            self._results_panel.destroy()
        self._results_panel = ResultsPanel(
            self._right_container,
            result,
            on_back=self._show_sidebar
        )
        self._results_panel.pack(fill="both", expand=True)

    # ─── RUN ANALYSIS ─────────────────────────
    def _run(self):
        if self._busy: return
        try:
            data = {k: float(e.get()) for k, e in self._entries.items()}
        except ValueError:
            messagebox.showerror("Input Error", "Please fill all fields with valid numbers.")
            return

        self._busy = True
        self._analyze_btn.configure(text="⏳  ANALYZING...", state="disabled")
        self._status.configure(text="Running ML models, please wait...")

        def task():
            time.sleep(1.4)
            try:
                result = analyze_carbon(SimpleNamespace(**data))
                self.after(0, lambda: self._done(result))
            except Exception as ex:
                self.after(0, lambda: self._error(str(ex)))

        threading.Thread(target=task, daemon=True).start()

    def _done(self, result):
        self._busy = False
        self._analyze_btn.configure(text="▶  ANALYZE MY FOOTPRINT", state="normal")
        self._status.configure(
            text=f"✓  {result['predicted_emission']} kg CO₂  ·  Grade {result['eco_grade']}  ·  {result['impact_level']}")

        # Update data
        self._history.append({"result": result, "ts": time.strftime("%d %b  %H:%M")})
        self._pts[0] += result["green_points"]

        # Refresh sidebar data (even though it's hidden, so it's ready when user goes back)
        self._sidebar.refresh()

        # Show results inline on the right
        self._show_results(result)

    def _error(self, msg):
        self._busy = False
        self._analyze_btn.configure(text="▶  ANALYZE MY FOOTPRINT", state="normal")
        self._status.configure(text="")
        messagebox.showerror("Analysis Error", msg)

    def _logout(self):
        if messagebox.askyesno("Logout", "Log out of EcoSphere?"):
            self._on_logout()


# ═════════════════════════════════════════════
#  ROOT APP
# ═════════════════════════════════════════════
class EcoSphere(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("EcoSphere — Carbon Intelligence Platform")
        self.geometry("1200x760")
        self.minsize(960, 640)
        self.configure(fg_color=BG)
        self._history = []
        self._points  = [0]
        self._show_login()

    def _clear(self):
        for w in self.winfo_children(): w.destroy()

    def _show_login(self):
        self._clear()
        LoginPage(self, self._do_login, self._show_signup).pack(fill="both", expand=True)

    def _show_signup(self):
        self._clear()
        SignupPage(self, self._after_signup, self._show_login).pack(fill="both", expand=True)

    def _after_signup(self, _username):
        self._show_login()

    def _do_login(self, username):
        self._username = username
        self._show_dashboard()

    def _show_dashboard(self):
        self._clear()
        Dashboard(self, self._username, self._show_login,
                  self._history, self._points).pack(fill="both", expand=True)


if __name__ == "__main__":
    app = EcoSphere()
    app.mainloop()