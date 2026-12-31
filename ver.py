"""Panel en vivo, solo lectura. Ctrl+C lo cierra sin afectar las pruebas."""
import json, os, sys, time
from pathlib import Path
from comun import gpu

BASE = Path(__file__).parent


def ultima_accion(ruta):
    """Lo último que hizo el agente (lee solo el final del archivo)."""
    with open(ruta, "rb") as f:
        f.seek(max(0, ruta.stat().st_size - 200_000))
        lineas = f.read().decode("utf-8", "replace").splitlines()
    for linea in reversed(lineas):
        try:
            e = json.loads(linea)
        except ValueError:
            continue
        if e.get("type") == "stream_event":
            return "está escribiendo"
        if e.get("type") == "assistant":
            b = e["message"]["content"][-1]
            if b["type"] == "tool_use":
                return f"usó la herramienta {b['name']}"
            return "está pensando" if b["type"] == "thinking" else "escribió texto"
        if e.get("subtype") in ("thinking_tokens", "status"):
            return "está pensando" if e["subtype"] == "thinking_tokens" else "compactando el contexto"
    return "empezando"


while True:
    try:
        util, vram, temp = gpu()
        activos = [p for p in BASE.glob("resultados*/*/*") if p.is_dir() and not (p / "resultado.json").exists()]
        hechos = len(list(BASE.glob("resultados*/*/*/resultado.json")))
        if "--una" not in sys.argv:
            os.system("cls")
        print(f"PRUEBAS QWEN 4   {time.strftime('%H:%M:%S')}   terminadas: {hechos} de 50\n")
        print(f"GPU {util:.0f} %   VRAM {vram / 1024:.1f} GB   {temp:.0f} °C")
        print("Estado:", "TRABAJANDO" if util > 20 else "sin actividad en la GPU ahora")
        for p in activos:
            a = p / "agente.jsonl"
            if a.exists():
                inicio = (p / "agente.err.txt").stat().st_ctime
                print(f"\n{p.parent.parent.name} / {p.parent.name} / {p.name}")
                print(f"  lleva {(time.time() - inicio) / 60:.0f} min, el agente {ultima_accion(a)}")
                print(f"  última señal hace {time.time() - a.stat().st_mtime:.0f} s")
        avance = BASE / "progreso.txt"
        if avance.exists():
            print("\nÚltimos avisos:")
            print("\n".join(avance.read_text("utf-8", "replace").splitlines()[-6:]))
        afinados = sorted(BASE.glob("afinado*/*.json"), key=lambda x: x.stat().st_mtime)
        logs = sorted([*BASE.glob("logs*/server-*.log"), *BASE.glob("logs*/afinar-*.log"), *BASE.glob("logs*/medir-*.log")],
                      key=lambda x: x.stat().st_mtime)
        if afinados and logs and time.time() - max(logs[-1].stat().st_mtime, afinados[-1].stat().st_mtime) < 600 \
                and logs[-1].name.startswith("afinar-"):
            ctx = "128K" if logs[-1].parent.name.endswith("128k") else "64K"
            print(f"\nAFINANDO {ctx}: {logs[-1].stem[len('afinar-'):]}")
        if afinados:
            a = afinados[-1]
            print(f"\nAfinado {a.stem} ({'128K' if a.parent.name.endswith('128k') else '64K'}):")
            d = json.loads(a.read_text("utf-8"))
            for r in d["pruebas"]:
                print(f"  {r['config']:<22}" + (f"lee {r['lectura_tok_s']} tok/s, escribe {r['escritura_tok_s']} tok/s, "
                      f"memoria compartida {r.get('compartida_mib')} MiB" if r["ok"] else "falló"))
            if d.get("ganadora"):
                print(f"  ganadora: {d['ganadora']}")
        if logs:
            with open(logs[-1], "rb") as f:
                f.seek(max(0, logs[-1].stat().st_size - 100_000))
                lineas = f.read().decode("utf-8", "replace").splitlines()
            print("\nLog de llama (últimas 30 líneas):")
            for x in [x for x in lineas if " slot " in x][-30:]:
                print("  " + x.replace(" I slot ", " ")[:110])
    except Exception as e:
        print("No se pudo leer:", e)
    if "--una" in sys.argv:
        break
    time.sleep(5)
