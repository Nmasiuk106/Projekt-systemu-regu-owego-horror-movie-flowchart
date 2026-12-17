"""Tkinter GUI. Knows nothing about horror movies: shows whatever CLIPS asks for,
using display texts from resources/texts.<lang>.json."""
import json
import tkinter as tk
from tkinter import ttk
from app.engine import Engine, ROOT


class App(tk.Tk):
    def __init__(self, lang="en"):
        super().__init__()
        path = ROOT / "resources" / f"texts.{lang}.json"
        self.t = json.loads(path.read_text(encoding="utf-8"))
        self.engine = Engine()
        self.title(self.t["ui"]["window-title"])
        self.geometry("820x520")
        self.history = []
        self._build()
        self._show()

    def _build(self):
        main = ttk.Frame(self, padding=12); main.pack(fill="both", expand=True)
        side = ttk.LabelFrame(main, text=self.t["ui"]["your-answers"], padding=6)
        side.pack(side="right", fill="y", padx=(12, 0))
        self.log = tk.Listbox(side, width=34, height=20); self.log.pack(fill="y", expand=True)
        self.body = ttk.Frame(main); self.body.pack(side="left", fill="both", expand=True)

    def _clear(self):
        for w in self.body.winfo_children():
            w.destroy()

    def _show(self):
        self._clear()
        q = self.engine.current_question()
        if q is None:
            return self._show_result()
        qt = self.t["questions"].get(q["id"], {"text": q["id"], "options": {}})
        ttk.Label(self.body, text=qt["text"], font=("TkDefaultFont", 14, "bold"),
                  wraplength=460, justify="left").pack(anchor="w", pady=(0, 4))
        multi = q["type"] == "multi"
        ttk.Label(self.body, text=self.t["ui"]["hint-multi" if multi else "hint-single"]).pack(anchor="w", pady=(0, 10))
        if multi:   # checkboxes for multiple choice
            self.vars = {o: tk.BooleanVar() for o in q["options"]}
            for o in q["options"]:
                ttk.Checkbutton(self.body, text=qt["options"].get(o, o), variable=self.vars[o]).pack(anchor="w", pady=2)
        else:       # radio buttons for single choice (no dropdowns)
            self.var = tk.StringVar()
            for o in q["options"]:
                ttk.Radiobutton(self.body, text=qt["options"].get(o, o), value=o,
                                variable=self.var, command=lambda: self.next_btn.state(["!disabled"])
                                ).pack(anchor="w", pady=2)
        self.next_btn = ttk.Button(self.body, text=self.t["ui"]["next"], command=lambda: self._submit(q, qt, multi))
        self.next_btn.pack(anchor="e", pady=16, side="bottom")
        if not multi:
            self.next_btn.state(["disabled"])

    def _submit(self, q, qt, multi):
        values = [o for o, v in self.vars.items() if v.get()] if multi else [self.var.get()]
        if not values or not values[0]:
            return
        self.engine.answer(q["id"], values)
        self.log.insert("end", f'{qt["text"]} → ' + ", ".join(qt["options"].get(v, v) for v in values))
        self._show()

    def _show_result(self):
        ttk.Label(self.body, text=self.t["ui"]["result-heading"], font=("TkDefaultFont", 12)).pack(anchor="w")
        for m in self.engine.recommendations():
            ttk.Label(self.body, text=self.t["movies"].get(m, m), font=("TkDefaultFont", 24, "bold"),
                      wraplength=460).pack(anchor="w", pady=20)
        ttk.Button(self.body, text=self.t["ui"]["restart"], command=self._restart).pack(anchor="e", side="bottom")

    def _restart(self):
        self.engine.reset(); self.log.delete(0, "end"); self._show()
