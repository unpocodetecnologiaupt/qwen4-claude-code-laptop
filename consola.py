"""Muestra en vivo lo que escribe el agente. Solo lectura; Ctrl+C lo cierra."""
import json, os, sys, time
from pathlib import Path

BASE = Path(__file__).parent
GRIS, CIAN, FIN = "\033[90m", "\033[96m", "\033[0m"
os.system("")  # activa colores en la consola de Windows
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def mas_reciente():
    a = list(BASE.glob("resultados*/*/*/agente.jsonl"))
    return max(a, key=lambda p: p.stat().st_ctime) if a else None


def pinta(texto, color=""):
    print(f"{color}{texto}{FIN if color else ''}", end="", flush=True)


def muestra(e, parcial):
    if e.get("type") == "stream_event":
        ev = e["event"]
        if ev["type"] == "content_block_start":
            b = ev["content_block"]
            pinta("\n\n" + (f">>> {b['name']} " if b["type"] == "tool_use" else
                            "[pensando] " if b["type"] == "thinking" else ""), CIAN)
        elif ev["type"] == "content_block_delta":
            d = ev["delta"]
            if "thinking" in d:
                pinta(d["thinking"], GRIS)
            elif "text" in d:
                pinta(d["text"])
            elif "partial_json" in d:  # código y comandos según se escriben
                pinta(d["partial_json"].replace("\\n", "\n").replace('\\"', '"'))
        return True
    if e.get("type") == "assistant" and not parcial:  # sin parciales: mensajes completos
        for b in e["message"]["content"]:
            if b["type"] == "tool_use":
                i = b["input"]
                pinta(f"\n\n>>> {b['name']} ", CIAN)
                pinta(i.get("content") or i.get("new_string") or i.get("command") or json.dumps(i, ensure_ascii=False))
            else:
                pinta("\n\n" + (b.get("thinking") or b.get("text") or ""), GRIS if b["type"] == "thinking" else "")
    return parcial


while True:
    actual = mas_reciente()
    if not actual:
        time.sleep(3)
        continue
    pinta(f"\n\n===== {actual.parts[-4]} / {actual.parts[-3]} / {actual.parts[-2]} =====\n", CIAN)
    parcial, resto = False, b""
    with open(actual, "rb") as f:
        f.seek(max(0, actual.stat().st_size - 20_000))
        if f.tell():
            f.readline()
        while True:
            trozo = f.readline()
            if not trozo:
                if mas_reciente() != actual:
                    break
                time.sleep(0.5)
                continue
            resto += trozo
            if not resto.endswith(b"\n"):
                continue
            try:
                parcial = muestra(json.loads(resto), parcial)
            except (ValueError, KeyError):
                pass
            resto = b""
