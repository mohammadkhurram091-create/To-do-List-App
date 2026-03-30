import tkinter as tk
from tkinter import messagebox
import json, os, math, random, time
from datetime import datetime

# ── Persistence ────────────────────────────────────────────────────────────
DATA_FILE = "todos_beautiful.json"

def load_todos():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return []

def save_todos(todos):
    with open(DATA_FILE, "w") as f:
        json.dump(todos, f, indent=2)

# ── Palette ────────────────────────────────────────────────────────────────
C = {
    "bg_top":    "#0d0221",
    "bg_mid":    "#1a0533",
    "bg_bot":    "#0a1628",
    "card":      "#160d2e",
    "card2":     "#1e1040",
    "border":    "#3a1f6e",
    "accent1":   "#b06cff",
    "accent2":   "#ff6cb0",
    "accent3":   "#6cffde",
    "text":      "#f0e8ff",
    "muted":     "#7a6a9a",
    "done_txt":  "#4a3a6a",
    "red":       "#ff5c8a",
    "green":     "#5cffc8",
    "star":      "#ffe88a",
}

# ── Particle system ────────────────────────────────────────────────────────
class Particle:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.reset()

    def reset(self):
        self.x  = random.uniform(0, self.w)
        self.y  = random.uniform(0, self.h)
        self.r  = random.uniform(1, 3.5)
        self.vx = random.uniform(-0.3, 0.3)
        self.vy = random.uniform(-0.6, -0.1)
        self.alpha = random.uniform(0.3, 1.0)
        kind = random.random()
        if kind < 0.5:
            self.color = C["accent1"]
        elif kind < 0.75:
            self.color = C["accent2"]
        elif kind < 0.9:
            self.color = C["accent3"]
        else:
            self.color = C["star"]

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.alpha -= 0.003
        if self.y < -10 or self.alpha <= 0:
            self.reset()
            self.y = self.h + 5


# ── Main App ───────────────────────────────────────────────────────────────
class BeautifulTodo:
    def __init__(self, root):
        self.root = root
        self.root.title("✦ Beautiful Tasks")
        self.root.geometry("560x720")
        self.root.resizable(False, False)
        self.root.configure(bg=C["bg_top"])

        self.todos      = load_todos()
        self.filter_mode = "all"
        self.anim_t     = 0.0
        self.orbs       = self._make_orbs()

        W, H = 560, 720
        self.particles  = [Particle(W, H) for _ in range(90)]

        self._build_bg_canvas()
        self._build_ui()
        self._animate()

    # ── Orbs (slow-drifting glows) ─────────────────────────────────────────
    def _make_orbs(self):
        orbs = []
        data = [
            (120, 180, 180, C["accent1"], 0.0),
            (430, 320, 220, C["accent2"], 1.2),
            (260, 560, 160, C["accent3"], 2.4),
            (500, 100, 140, C["star"],    0.7),
        ]
        for x, y, r, col, phase in data:
            orbs.append({"bx": x, "by": y, "r": r, "col": col,
                          "phase": phase, "x": x, "y": y})
        return orbs

    # ── Background canvas ──────────────────────────────────────────────────
    def _build_bg_canvas(self):
        self.bg = tk.Canvas(self.root, width=560, height=720,
                            bd=0, highlightthickness=0, bg=C["bg_top"])
        self.bg.place(x=0, y=0)

        # Static deep gradient via stacked rectangles
        steps = 60
        for i in range(steps):
            t  = i / steps
            r1,g1,b1 = 13,2,33
            r2,g2,b2 = 10,22,40
            r = int(r1 + (r2-r1)*t)
            g = int(g1 + (g2-g1)*t)
            b = int(b1 + (b2-b1)*t)
            col = f"#{r:02x}{g:02x}{b:02x}"
            y0 = int(720 * i / steps)
            y1 = int(720 * (i+1) / steps)
            self.bg.create_rectangle(0, y0, 560, y1, fill=col, outline="")

        # Grid lines (subtle)
        for x in range(0, 560, 40):
            self.bg.create_line(x, 0, x, 720, fill="#1e0a3a", width=1)
        for y in range(0, 720, 40):
            self.bg.create_line(0, y, 560, y, fill="#1e0a3a", width=1)

        # Orb placeholder items (filled in animation)
        self.orb_items = []
        for orb in self.orbs:
            item = self.bg.create_oval(0,0,1,1, fill=orb["col"], outline="")
            self.orb_items.append(item)

        # Particle items
        self.part_items = []
        for p in self.particles:
            item = self.bg.create_oval(0,0,1,1, fill=p.color, outline="")
            self.part_items.append(item)

    # ── UI overlay ─────────────────────────────────────────────────────────
    def _build_ui(self):
        # Outer frame (transparent feel via matching bg)
        outer = tk.Frame(self.root, bg=C["bg_top"])
        outer.place(x=24, y=20, width=512, height=680)

        # ── Title bar
        title_bar = tk.Frame(outer, bg=C["bg_top"])
        title_bar.pack(fill="x", pady=(0, 14))

        tk.Label(title_bar, text="✦  BEAUTIFUL TASKS",
                 bg=C["bg_top"], fg=C["accent1"],
                 font=("Courier New", 13, "bold")).pack(side="left")

        self.count_lbl = tk.Label(title_bar, text="",
                                  bg=C["bg_top"], fg=C["muted"],
                                  font=("Courier New", 9))
        self.count_lbl.pack(side="right", pady=4)

        # ── Glowing input card
        inp_card = tk.Frame(outer, bg=C["card2"],
                            highlightthickness=1,
                            highlightbackground=C["accent1"])
        inp_card.pack(fill="x", pady=(0, 12), ipady=2)

        self.entry = tk.Entry(inp_card, bg=C["card2"], fg=C["text"],
                              insertbackground=C["accent1"],
                              relief="flat", bd=0, highlightthickness=0,
                              font=("Courier New", 12))
        self.entry.pack(side="left", fill="x", expand=True, padx=14, pady=10)
        self.entry.insert(0, "")
        self.entry.bind("<Return>", lambda e: self._add_todo())
        self.entry.bind("<FocusIn>",  lambda e: inp_card.configure(highlightbackground=C["accent2"]))
        self.entry.bind("<FocusOut>", lambda e: inp_card.configure(highlightbackground=C["accent1"]))
        self.entry.focus()

        add_btn = tk.Button(inp_card, text=" ＋ ", bg=C["accent1"], fg="#0d0221",
                            relief="flat", font=("Courier New", 13, "bold"),
                            cursor="hand2", bd=0, padx=10,
                            activebackground=C["accent2"],
                            activeforeground="#0d0221",
                            command=self._add_todo)
        add_btn.pack(side="right", padx=4, pady=4)

        # ── Filter tabs
        tab_row = tk.Frame(outer, bg=C["bg_top"])
        tab_row.pack(fill="x", pady=(0, 10))

        self.tab_btns = {}
        for lbl, mode, clr in [("◉ All","all",C["accent1"]),
                                ("◎ Active","active",C["accent3"]),
                                ("✔ Done","done",C["accent2"])]:
            b = tk.Button(tab_row, text=lbl, relief="flat", bd=0,
                          font=("Courier New", 9, "bold"), cursor="hand2",
                          padx=14, pady=6,
                          command=lambda m=mode: self._set_filter(m))
            b.pack(side="left", padx=3)
            self.tab_btns[mode] = (b, clr)
        self._style_tabs()

        # ── Separator with glow
        sep = tk.Frame(outer, bg=C["accent1"], height=1)
        sep.pack(fill="x", pady=(0, 8))

        # ── Scrollable list
        cf = tk.Frame(outer, bg=C["bg_top"])
        cf.pack(fill="both", expand=True)

        self.canvas2 = tk.Canvas(cf, bg=C["bg_top"], bd=0,
                                  highlightthickness=0, yscrollincrement=1)
        sb = tk.Scrollbar(cf, orient="vertical", command=self.canvas2.yview)
        self.canvas2.configure(yscrollcommand=sb.set)

        sb.pack(side="right", fill="y")
        self.canvas2.pack(side="left", fill="both", expand=True)

        self.list_frame = tk.Frame(self.canvas2, bg=C["bg_top"])
        self.cwin = self.canvas2.create_window((0,0), window=self.list_frame, anchor="nw")

        self.list_frame.bind("<Configure>", lambda e: self.canvas2.configure(
            scrollregion=self.canvas2.bbox("all")))
        self.canvas2.bind("<Configure>", lambda e: self.canvas2.itemconfig(
            self.cwin, width=e.width))
        self.canvas2.bind_all("<MouseWheel>",
            lambda e: self.canvas2.yview_scroll(int(-1*(e.delta/120)), "units"))

        # ── Footer
        ft = tk.Frame(outer, bg=C["bg_top"])
        ft.pack(fill="x", pady=(8, 0))

        tk.Button(ft, text="⌫  Clear Completed", bg=C["bg_top"], fg=C["red"],
                  relief="flat", font=("Courier New", 9), cursor="hand2",
                  activebackground=C["bg_top"], activeforeground=C["accent2"],
                  bd=0, command=self._clear_done).pack(side="right")

        self._refresh_list()

    # ── Animation loop ─────────────────────────────────────────────────────
    def _animate(self):
        self.anim_t += 0.02

        # Update orbs
        for i, orb in enumerate(self.orbs):
            ox = orb["bx"] + math.sin(self.anim_t * 0.5 + orb["phase"]) * 35
            oy = orb["by"] + math.cos(self.anim_t * 0.4 + orb["phase"]) * 25
            r  = orb["r"]
            # Soft glow via multiple concentric ovals (3 rings)
            # We only have 1 item per orb; redraw with stipple trick
            self.bg.coords(self.orb_items[i],
                           ox-r, oy-r, ox+r, oy+r)
            # Pulsing size
            pulse = 1 + 0.18 * math.sin(self.anim_t * 1.2 + orb["phase"])
            rp = r * pulse
            self.bg.coords(self.orb_items[i],
                           ox-rp, oy-rp, ox+rp, oy+rp)

        # Update particles
        for i, p in enumerate(self.particles):
            p.update()
            x0, y0 = p.x - p.r, p.y - p.r
            x1, y1 = p.x + p.r, p.y + p.r
            self.bg.coords(self.part_items[i], x0, y0, x1, y1)
            # Fade color by blending toward bg
            a = max(0, min(1, p.alpha))
            col = self._blend_hex(p.color, C["bg_top"], 1-a)
            self.bg.itemconfig(self.part_items[i], fill=col)

        self.root.after(30, self._animate)

    def _blend_hex(self, c1, c2, t):
        """Blend two hex colors. t=0 → c1, t=1 → c2"""
        r1,g1,b1 = int(c1[1:3],16), int(c1[3:5],16), int(c1[5:7],16)
        r2,g2,b2 = int(c2[1:3],16), int(c2[3:5],16), int(c2[5:7],16)
        r = int(r1 + (r2-r1)*t)
        g = int(g1 + (g2-g1)*t)
        b = int(b1 + (b2-b1)*t)
        return f"#{r:02x}{g:02x}{b:02x}"

    # ── Tabs ───────────────────────────────────────────────────────────────
    def _style_tabs(self):
        for mode, (btn, clr) in self.tab_btns.items():
            if mode == self.filter_mode:
                btn.configure(bg=clr, fg="#0d0221")
            else:
                btn.configure(bg=C["card"], fg=C["muted"])

    def _set_filter(self, mode):
        self.filter_mode = mode
        self._style_tabs()
        self._refresh_list()

    # ── CRUD ───────────────────────────────────────────────────────────────
    def _add_todo(self):
        text = self.entry.get().strip()
        if not text:
            return
        self.todos.insert(0, {
            "id":      int(time.time() * 1000),
            "text":    text,
            "done":    False,
            "created": datetime.now().strftime("%b %d · %H:%M"),
        })
        save_todos(self.todos)
        self.entry.delete(0, "end")
        self._refresh_list()

    def _toggle(self, tid):
        for t in self.todos:
            if t["id"] == tid:
                t["done"] = not t["done"]
                break
        save_todos(self.todos)
        self._refresh_list()

    def _delete(self, tid):
        self.todos = [t for t in self.todos if t["id"] != tid]
        save_todos(self.todos)
        self._refresh_list()

    def _clear_done(self):
        n = sum(1 for t in self.todos if t["done"])
        if n == 0:
            messagebox.showinfo("Nothing to clear", "No completed tasks found.")
            return
        if messagebox.askyesno("Clear Completed", f"Remove {n} completed task(s)?"):
            self.todos = [t for t in self.todos if not t["done"]]
            save_todos(self.todos)
            self._refresh_list()

    # ── List rendering ─────────────────────────────────────────────────────
    def _refresh_list(self):
        for w in self.list_frame.winfo_children():
            w.destroy()

        shown = [t for t in self.todos if
                 self.filter_mode == "all" or
                 (self.filter_mode == "active" and not t["done"]) or
                 (self.filter_mode == "done"   and t["done"])]

        active = sum(1 for t in self.todos if not t["done"])
        self.count_lbl.configure(
            text=f"{active} active  ·  {len(self.todos)} total")

        if not shown:
            msgs = {"all":    "No tasks yet — add one above! ✦",
                    "active": "All done! Great work ✔",
                    "done":   "Nothing completed yet."}
            tk.Label(self.list_frame, text=msgs[self.filter_mode],
                     bg=C["bg_top"], fg=C["muted"],
                     font=("Courier New", 10), pady=40).pack()
            return

        for todo in shown:
            self._render_row(todo)

    def _render_row(self, todo):
        accent = C["accent3"] if todo["done"] else C["accent1"]

        row = tk.Frame(self.list_frame, bg=C["card"],
                       highlightthickness=1,
                       highlightbackground=accent if not todo["done"] else C["border"])
        row.pack(fill="x", pady=4, ipady=6)

        # Left color bar
        bar = tk.Frame(row, bg=accent, width=4)
        bar.pack(side="left", fill="y", padx=(0,0))

        # Checkbox
        sym   = "✔" if todo["done"] else "◎"
        sym_c = C["green"] if todo["done"] else C["accent1"]
        ck = tk.Button(row, text=sym, bg=C["card"], fg=sym_c,
                       relief="flat", font=("Courier New", 15), bd=0,
                       cursor="hand2", padx=10,
                       activebackground=C["card2"],
                       activeforeground=C["accent2"],
                       command=lambda tid=todo["id"]: self._toggle(tid))
        ck.pack(side="left")

        # Text block
        tf = tk.Frame(row, bg=C["card"])
        tf.pack(side="left", fill="x", expand=True, padx=4)

        txt_c = C["done_txt"] if todo["done"] else C["text"]
        lbl = tk.Label(tf, text=todo["text"], bg=C["card"], fg=txt_c,
                       font=("Courier New", 11), anchor="w",
                       wraplength=320, justify="left")
        lbl.pack(anchor="w")

        if todo.get("created"):
            tk.Label(tf, text=todo["created"], bg=C["card"], fg=C["muted"],
                     font=("Courier New", 8), anchor="w").pack(anchor="w")

        # Delete
        del_b = tk.Button(row, text="✕", bg=C["card"], fg=C["muted"],
                          relief="flat", font=("Courier New", 11), bd=0,
                          cursor="hand2", padx=10,
                          activebackground=C["card2"],
                          activeforeground=C["red"],
                          command=lambda tid=todo["id"]: self._delete(tid))
        del_b.pack(side="right", padx=4)


# ── Entry point ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = BeautifulTodo(root)
    root.mainloop()