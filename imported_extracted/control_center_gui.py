"""
AtlasFlame Control Center GUI (Tkinter) — Controle visual completo sem terminal.
"""

from __future__ import annotations

import webbrowser
from datetime import datetime
from pathlib import Path

from atlasflame.core.config_manager import ConfigManager
from atlasflame.core.pipeline import LiveSubtitleEvent
from atlasflame.core.subtitle_io import (
    LiveSubtitleWriter,
    SubtitleCue,
    SubtitleQualityController,
    parse_srt_or_vtt,
    save_subtitles,
)
from atlasflame.ui.desktop_overlay import DesktopSubtitleOverlay
from atlasflame.ui.web_server import AtlasFlameWebStudio


def launch_control_center(cm: ConfigManager, build_orch_fn, base_dir: Path) -> None:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    cfg = cm.get()
    root = tk.Tk()
    root.title("AtlasFlame AI v1.0 (Ignis) — Central de Tradução & Legendas em Tempo Real")
    root.geometry("960x660")
    root.configure(bg="#090b10")

    state = {"server": None, "overlay": None, "orch": None, "writer": None, "port": cfg["ui"].get("web_port", 8765)}

    top = tk.Frame(root, bg="#131722", padx=16, pady=12)
    top.pack(fill="x")
    tk.Label(
        top,
        text="ATLASFLAME AI v1.0  •  Motor Neural Ignis + Híbrido Multilíngue",
        bg="#131722",
        fg="#ff5a1f",
        font=("DejaVu Sans", 13, "bold"),
    ).pack(side="left")
    lbl_status = tk.Label(top, text="PARADO", bg="#7f1d1d", fg="#ffffff", padx=10, pady=3, font=("DejaVu Sans", 9, "bold"))
    lbl_status.pack(side="right")

    bar = tk.Frame(root, bg="#090b10", padx=14, pady=10)
    bar.pack(fill="x")

    tk.Label(bar, text="Perfil:", bg="#090b10", fg="#e2e8f0").grid(row=0, column=0, padx=4)
    profile_var = tk.StringVar(value=cm.active_profile)
    ttk.Combobox(bar, textvariable=profile_var, values=list(cm.list_profiles().keys()), width=20, state="readonly").grid(row=0, column=1, padx=4)

    tk.Label(bar, text="Motor:", bg="#090b10", fg="#e2e8f0").grid(row=0, column=2, padx=6)
    engine_var = tk.StringVar(value="auto")
    ttk.Combobox(bar, textvariable=engine_var, values=["auto", "consensus", "atlasflame_neural", "nllb", "hunyuan", "llm"], width=16, state="readonly").grid(row=0, column=3, padx=4)

    tk.Label(bar, text="Idioma:", bg="#090b10", fg="#e2e8f0").grid(row=0, column=4, padx=6)
    lang_var = tk.StringVar(value="auto")
    ttk.Combobox(bar, textvariable=lang_var, values=["auto", "en", "zh", "zh-tw", "ja", "ko", "es", "fr", "de", "ru"], width=8, state="readonly").grid(row=0, column=5, padx=4)

    log_box = tk.Text(root, bg="#0d111a", fg="#f1f5f9", height=16, font=("DejaVu Sans Mono", 10), padx=10, pady=8)
    log_box.pack(fill="both", expand=True, padx=14, pady=6)

    def log(msg: str) -> None:
        log_box.insert("end", msg + "\n")
        log_box.see("end")

    def start_studio():
        if state["server"]:
            messagebox.showinfo("AtlasFlame", "O estúdio já está online.")
            return
        eff = cm.apply_profile(profile_var.get())
        orch = build_orch_fn(eff, engine_var.get(), None)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_dir = base_dir / eff["subtitles"]["output_dir"]
        writer = LiveSubtitleWriter(
            out_dir / f"atlasflame_gui_{stamp}.srt",
            out_dir / f"atlasflame_gui_{stamp}.vtt",
            out_dir / f"atlasflame_gui_{stamp}.ass",
            out_dir / f"atlasflame_gui_{stamp}.bilingual.srt",
        )
        server = AtlasFlameWebStudio(
            writer=writer,
            orchestrator=orch,
            config_manager=cm,
            catalog_path=base_dir / "atlasflame" / "catalog" / "catalog_repositorios.json",
            host="0.0.0.0",
            port=int(eff["ui"].get("web_port", 8765)),
        )
        port = server.start()
        overlay = DesktopSubtitleOverlay(show_original=True)
        overlay.start_background()
        state.update({"server": server, "overlay": overlay, "orch": orch, "writer": writer, "port": port})
        lbl_status.config(text=f"ONLINE :{port}", bg="#15803d")
        log(f"[AtlasFlame ONLINE] http://localhost:{port} | Perfil={profile_var.get()} | Motor={engine_var.get()}")

    def stop_studio():
        if state["overlay"]:
            state["overlay"].stop()
        if state["server"]:
            state["server"].stop()
        if state["orch"] and state["orch"].cache:
            state["orch"].cache.close()
        state.update({"server": None, "overlay": None, "orch": None, "writer": None})
        lbl_status.config(text="PARADO", bg="#7f1d1d")
        log("[AtlasFlame] Serviços encerrados.")

    def translate_srt_dialog():
        path = filedialog.askopenfilename(title="Abrir .SRT ou .VTT", filetypes=[("Legendas", "*.srt *.vtt")])
        if not path:
            return
        orch = state["orch"] or build_orch_fn(cm.get(), engine_var.get(), None)
        p = Path(path)
        cues = parse_srt_or_vtt(p.read_text(encoding="utf-8"))
        resps = orch.translate_batch_concurrent([(c.text, lang_var.get()) for c in cues])
        raw = [SubtitleCue(i, c.start_ms, c.end_ms, r.translated_text, c.text, r.src_lang) for i, (c, r) in enumerate(zip(cues, resps), 1)]
        clean, rep = SubtitleQualityController().process(raw)
        out_base = p.with_name(f"{p.stem}.atlasflame.pt-BR")
        save_subtitles(clean, out_base.with_suffix(".srt"), out_base.with_suffix(".vtt"), out_base.with_suffix(".ass"))
        log(f"[SRT/VTT/ASS OK] {rep.total_cues} blocos | CPS médio={rep.avg_cps} -> {out_base.with_suffix('.srt')}")

    btns = tk.Frame(root, bg="#090b10", padx=14, pady=6)
    btns.pack(fill="x")
    tk.Button(btns, text="Iniciar AtlasFlame Studio + Overlay", bg="#ff5a1f", fg="#fff", font=("DejaVu Sans", 9, "bold"), command=start_studio).pack(side="left", padx=4)
    tk.Button(btns, text="Abrir Web Studio", bg="#1e293b", fg="#fff", command=lambda: webbrowser.open(f"http://localhost:{state['port']}")).pack(side="left", padx=4)
    tk.Button(btns, text="Traduzir .SRT / .VTT", bg="#1e293b", fg="#fff", command=translate_srt_dialog).pack(side="left", padx=4)
    tk.Button(btns, text="Parar", bg="#991b1b", fg="#fff", command=stop_studio).pack(side="right", padx=4)

    quick = tk.Frame(root, bg="#131722", padx=14, pady=10)
    quick.pack(fill="x", padx=14, pady=(0, 12))
    entry = tk.Entry(quick, bg="#090b10", fg="#fff", insertbackground="#ff5a1f", font=("DejaVu Sans", 11))
    entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

    def send_now(_ev=None):
        txt = entry.get().strip()
        if not txt:
            return
        if not state["server"]:
            start_studio()
        resp = state["orch"].translate(txt, src_lang=lang_var.get())
        cue = state["writer"].add_cue(0, 3200, resp.translated_text, txt, resp.src_lang)
        ev = LiveSubtitleEvent(cue, resp.engine_name, resp.latency_ms, resp.from_cache, quality_score=resp.quality_score)
        state["server"].push_event(ev)
        if state["overlay"]:
            state["overlay"].push_event(ev)
        log(f"[{resp.src_lang.upper()}->PT | {resp.engine_name} | {resp.latency_ms:.1f}ms] {resp.translated_text}")
        entry.delete(0, "end")

    entry.bind("<Return>", send_now)
    tk.Button(quick, text="Traduzir", bg="#f59e0b", fg="#090b10", font=("DejaVu Sans", 9, "bold"), command=send_now).pack(side="right")

    root.protocol("WM_DELETE_WINDOW", lambda: (stop_studio(), root.destroy()))
    log("AtlasFlame AI v1.0 (Ignis) pronto. Inicie o Estúdio ou digite uma frase em qualquer idioma.")
    root.mainloop()
