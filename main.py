import json
import os
import subprocess
import threading
import platform
import math
import customtkinter as ctk


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# -----------------------------
# LOAD SETTINGS
# -----------------------------
with open("settings.json", "r", encoding="utf-8") as f:
    SETTINGS = json.load(f)

COL = SETTINGS["colors"]


# -----------------------------
# ICONS + COLORS
# -----------------------------
ICONS = [
    "⚡",
    "🚀",
    "🧠",
    "🔥",
    "🤖",
    "💾",
    "📡",
    "🧬",
    "🧪",
    "🎯",
    "💡",
    "📦",
    "🧩",
    "📊",
    "📈",
    "📉",
    "🔧",
    "📶",
    "🔋",
    "⚙️",
    "🧲",
    "🧿",
    "🪐",
    "🌌",
    "☄️",
    "🌟",
    "✨",
    "💥",
    "🧨",
    "🧯",
    "🧰",
    "🔬",
    "🔭",
    "📀",
    "💿",
    "📁",
    "📂",
    "🗂️",
    "🗃️",
    "🗄️",
    "📌",
    "📍",
    "🔗",
    "🧷",
    "🪛",
    "🧯",
]

COLORS = [
    "#3b82f6",
    "#22c55e",
    "#f97316",
    "#a855f7",
    "#ef4444",
    "#14b8a6",
    "#eab308",
    "#06b6d4",
    "#f43f5e",
    "#84cc16",
    "#6366f1",
    "#ec4899",
    "#10b981",
    "#f59e0b",
    "#0ea5e9",
    "#8b5cf6",
    "#ef4444",
    "#22d3ee",
    "#a3e635",
    "#fb7185",
    "#60a5fa",
    "#34d399",
    "#fbbf24",
    "#c084fc",
    "#fb923c",
    "#2dd4bf",
    "#a78bfa",
    "#f87171",
    "#4ade80",
    "#38bdf8",
    "#facc15",
    "#f472b6",
    "#22c55e",
    "#3b82f6",
    "#ef4444",
    "#14b8a6",
    "#eab308",
    "#06b6d4",
    "#f43f5e",
    "#84cc16",
    "#6366f1",
    "#ec4899",
    "#10b981",
    "#f59e0b",
    "#0ea5e9",
    "#8b5cf6",
    "#ef4444",
    "#22d3ee",
    "#a3e635",
    "#fb7185",
]


BORDER_IDLE = COL["border_idle"]
BORDER_RUN = COL["border_run"]
BORDER_ABORT = COL["border_abort"]


with open("scripts.json", "r", encoding="utf-8") as f:
    SCRIPTS = json.load(f)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.log_box = ctk.CTkTextbox(
            self,
            height=120,
            fg_color=COL["log_bg"],
            text_color=COL["log_text"],
            corner_radius=0,
        )
        self.log_box.pack(fill="x", side="bottom")
        self.log_box.insert("end", "Log ready...\n")
        self.log_box.configure(state="disabled")

        self.geometry("1100x750")
        self.title("")
        self.configure(fg_color=COL["app_bg"])

        self.processes = {}

        self.grid = ctk.CTkFrame(self, fg_color=COL["app_bg"])
        self.grid.pack(fill="both", expand=True)

        self.build()
        self.after(100, self.maximize_window)

    def maximize_window(self):
        if platform.system() == "Windows":
            self.state("zoomed")
        else:
            self.attributes("-zoomed", True)

    def log(self, msg):
        print(f"[LAUNCHER] {msg}", flush=True)
        self.log_box.configure(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    # -----------------------------
    # UI
    # -----------------------------
    def build(self):
        n = len(SCRIPTS)
        grid_size = max(2, math.ceil(math.sqrt(n)))
        cols = grid_size

        CARD_W = 240
        CARD_H = 170

        for c in range(cols):
            self.grid.grid_columnconfigure(c, weight=1)
        for r in range(cols):
            self.grid.grid_rowconfigure(r, weight=1)

        for i, script in enumerate(SCRIPTS):
            name = script["name"]
            icon = ICONS[i % len(ICONS)]
            color = COLORS[i % len(COLORS)]

            card = ctk.CTkFrame(
                self.grid,
                width=CARD_W,
                height=CARD_H,
                corner_radius=18,
                fg_color=COL["card_bg"],
                border_width=2,
                border_color=BORDER_IDLE,
            )
            card.grid(row=i // cols, column=i % cols, padx=5, pady=5, sticky="nsew")
            card.grid_propagate(False)

            # -----------------------------
            # CONTENT (fills card)
            # -----------------------------
            content = ctk.CTkFrame(card, fg_color="transparent")
            content.pack(expand=True, fill="both", padx=10, pady=10)

            content.grid_rowconfigure((0, 1, 2), weight=1)
            content.grid_columnconfigure(0, weight=1)

            # ICON
            icon_lbl = ctk.CTkLabel(
                content, text=icon, font=("Segoe UI", 28), text_color=color
            )
            icon_lbl.grid(row=0, column=0, sticky="s")

            # NAME
            name_lbl = ctk.CTkLabel(
                content,
                text=name,
                font=("Segoe UI", 12, "bold"),
                text_color="white",
            )
            name_lbl.grid(row=1, column=0, sticky="n")

            # STATUS
            status_lbl = ctk.CTkLabel(
                content,
                text="idle",
                font=("Segoe UI", 10),
                text_color=COL["status_idle"],
            )
            status_lbl.grid(row=2, column=0, sticky="n")

            # -----------------------------
            # 🔥 REAL SCALING
            # -----------------------------
            def update_scale(event, il=icon_lbl, nl=name_lbl, sl=status_lbl):
                w = event.width
                h = event.height

                scale = min(w / 240, h / 170)
                scale = max(0.5, min(scale, 2.0))

                # 🔥 ICON (lite mindre)
                il.configure(font=("Segoe UI", int(24 * scale)))

                # 🔥 BREAKPOINT (här styr du beteendet)
                if w < 80 or h < 80:
                    # small mode → endast ikon
                    nl.grid_remove()
                    sl.grid_remove()

                    il.grid_configure(sticky="nsew")  # centrera helt
                else:
                    # normal mode
                    nl.grid()
                    sl.grid()

                    il.grid_configure(sticky="s")

                    nl.configure(font=("Segoe UI", int(12 * scale), "bold"))
                    sl.configure(font=("Segoe UI", int(10 * scale)))

            card.bind("<Configure>", update_scale)

            def bind_run(event, s=script, st=status_lbl, c=card, col=color):
                self.on_click(s["name"], s, st, c, col)

            for w in (card, icon_lbl, name_lbl, status_lbl):
                w.bind("<Button-1>", bind_run)

    # -----------------------------
    # CLICK LOGIC
    # -----------------------------
    def on_click(self, name, script, status_lbl, card, color):
        if name in self.processes:
            self.abort(name, status_lbl, card)
        else:
            self.run(name, script, status_lbl, card, color)

    # -----------------------------
    # RUN
    # -----------------------------
    def run(self, name, script, status_lbl, card, color):
        if name in self.processes:
            return

        status_lbl.configure(text="running...")
        card.configure(border_color=BORDER_RUN)

        def stream_output(proc):
            for line in proc.stdout:
                if line:
                    self.log(f"[{name}] {line.rstrip()}")

        def task():
            path = script["path"]
            args = script.get("args", [])

            self.log(f"▶ START: {name} | args: {args}")

            proc = None

            try:
                if path.startswith("cmd:"):
                    cmd = path.replace("cmd:", "", 1)
                    if args:
                        cmd += " " + " ".join(args)

                    proc = subprocess.Popen(
                        cmd,
                        shell=True,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        text=True,
                        bufsize=1,
                    )

                elif path.startswith("ps:"):
                    cmd = path.replace("ps:", "", 1)
                    if args:
                        cmd += " " + " ".join(args)

                    proc = subprocess.Popen(
                        ["powershell", "-NoProfile", "-Command", cmd],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        text=True,
                        bufsize=1,
                    )

                elif path.startswith("bash:"):
                    cmd = path.replace("bash:", "", 1)
                    if args:
                        cmd += " " + " ".join(args)

                    proc = subprocess.Popen(
                        ["bash", "-c", cmd],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        text=True,
                        bufsize=1,
                    )

                else:
                    ext = os.path.splitext(path)[1].lower()

                    if ext == ".py":
                        cmd = ["python", path] + args
                    elif ext == ".sh":
                        cmd = ["bash", path] + args
                    elif ext == ".bat":
                        cmd = [path] + args
                    elif ext == ".ps1":
                        cmd = [
                            "powershell",
                            "-NoProfile",
                            "-ExecutionPolicy",
                            "Bypass",
                            "-File",
                            path,
                            *args,
                        ]
                    else:
                        cmd = [path] + args

                    proc = subprocess.Popen(
                        cmd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        text=True,
                        bufsize=1,
                    )

                self.processes[name] = proc

                threading.Thread(
                    target=stream_output, args=(proc,), daemon=True
                ).start()

                proc.wait()

                self.log(f"✔ DONE: {name}")

            except Exception as e:
                self.log(f"❌ ERROR: {name} | {e}")

            finally:
                self.processes.pop(name, None)
                self.after(0, lambda: self.reset(status_lbl, card))

        threading.Thread(target=task, daemon=True).start()

    # -----------------------------
    # ABORT
    # -----------------------------
    def abort(self, name, status_lbl, card):
        self.log(f"⛔ ABORT: {name}")
        proc = self.processes.get(name)

        status_lbl.configure(text="aborting...")
        card.configure(border_color=BORDER_ABORT)

        if proc:
            proc.terminate()
            self.processes.pop(name, None)

        self.after(300, lambda: self.reset(status_lbl, card))

    # -----------------------------
    # RESET
    # -----------------------------
    def reset(self, status_lbl, card):
        status_lbl.configure(text="idle", text_color=COL["status_idle"])
        card.configure(border_color=BORDER_IDLE)


if __name__ == "__main__":
    App().mainloop()
