"""
AtlasFlame Desktop OSD — Janela Flutuante Transparente (Tkinter) com identidade Obsidian/Flame.
"""

from __future__ import annotations

import queue
import threading

from atlasflame.core.pipeline import LiveSubtitleEvent


class DesktopSubtitleOverlay:
    def __init__(
        self,
        font_family: str = "DejaVu Sans",
        font_size: int = 20,
        opacity: float = 0.90,
        show_original: bool = True,
    ) -> None:
        self.font_family = font_family
        self.font_size = font_size
        self.opacity = opacity
        self.show_original = show_original
        self._events: queue.Queue[LiveSubtitleEvent] = queue.Queue()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def push_event(self, event: LiveSubtitleEvent) -> None:
        self._events.put(event)

    def start_background(self) -> bool:
        try:
            import tkinter as tk  # noqa: F401
        except Exception:
            return False
        self._thread = threading.Thread(target=self._run_tk, name="AtlasFlameOSD", daemon=True)
        self._thread.start()
        return True

    def stop(self) -> None:
        self._stop_event.set()

    def _run_tk(self) -> None:
        import tkinter as tk

        try:
            root = tk.Tk()
        except Exception as exc:
            print(f"[AtlasFlame OSD] Ambiente sem display gráfico ({exc}). Usando Terminal + Web Studio.")
            return

        root.title("AtlasFlame AI — Legendas PT-BR")
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        try:
            root.attributes("-alpha", self.opacity)
        except Exception:
            pass
        root.configure(bg="#090b10")

        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()
        win_w = min(1000, int(screen_w * 0.84))
        win_h = 132
        root.geometry(f"{win_w}x{win_h}+{(screen_w - win_w) // 2}+{screen_h - win_h - 68}")

        drag = {"x": 0, "y": 0}
        frame = tk.Frame(root, bg="#090b10", padx=18, pady=10, highlightbackground="#ff5a1f", highlightthickness=2)
        frame.pack(fill="both", expand=True)

        lbl_meta = tk.Label(
            frame,
            text="AtlasFlame AI (Ignis) — Aguardando fala... [Arraste para mover | Botão direito fecha]",
            fg="#fb923c",
            bg="#090b10",
            font=(self.font_family, 10, "bold"),
        )
        lbl_meta.pack(anchor="w")

        lbl_pt = tk.Label(
            frame,
            text="",
            fg="#ffffff",
            bg="#090b10",
            font=(self.font_family, self.font_size, "bold"),
            wraplength=win_w - 40,
            justify="center",
        )
        lbl_pt.pack(expand=True, fill="x", pady=(4, 2))

        lbl_orig = tk.Label(
            frame,
            text="",
            fg="#cbd5e1",
            bg="#090b10",
            font=(self.font_family, max(11, self.font_size - 7), "italic"),
            wraplength=win_w - 40,
            justify="center",
        )
        if self.show_original:
            lbl_orig.pack(fill="x")

        def start_drag(ev):
            drag["x"], drag["y"] = ev.x, ev.y

        def on_drag(ev):
            root.geometry(f"+{root.winfo_x() + ev.x - drag['x']}+{root.winfo_y() + ev.y - drag['y']}")

        for w in (frame, lbl_meta, lbl_pt, lbl_orig):
            w.bind("<Button-1>", start_drag)
            w.bind("<B1-Motion>", on_drag)
            w.bind("<Button-3>", lambda _e: root.destroy())

        def poll():
            if self._stop_event.is_set():
                root.destroy()
                return
            try:
                while True:
                    ev = self._events.get_nowait()
                    tag = "CACHE" if ev.from_cache else f"{ev.latency_ms:.1f}ms"
                    lbl_meta.config(
                        text=f"AtlasFlame | {ev.cue.src_lang.upper()} -> PT-BR | {ev.engine_name} ({tag}) | Q={ev.quality_score} | #{ev.cue.index}"
                    )
                    lbl_pt.config(text=ev.cue.text)
                    if self.show_original:
                        lbl_orig.config(text=ev.cue.original_text)
            except queue.Empty:
                pass
            root.after(60, poll)

        root.after(60, poll)
        root.mainloop()
