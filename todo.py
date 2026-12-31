"""Corre las dos rondas completas (64K y 128K) sin supervisión. Reanudable."""
import os, subprocess, sys, time
from comun import BASE, ORDEN, despierto, leer

despierto()


def anota(t):
    linea = f"{time.strftime('%d/%m %H:%M')} {t}"
    print(linea, flush=True)
    with open(BASE / "progreso.txt", "a", encoding="utf-8") as f:
        f.write(linea + "\n")


def paso(script, clave, ctx):
    p = subprocess.Popen([sys.executable, "-u", script, clave], cwd=BASE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, env=dict(os.environ, CTX=str(ctx), PYTHONIOENCODING="utf-8"),
                         text=True, encoding="utf-8", errors="replace")
    for linea in p.stdout:
        anota(f"[{ctx // 1024}k] {linea.rstrip()}")
    return p.wait() == 0


# 1) afinar todos los modelos, en 64K y 128K
for ctx in (65536, 131072):
    for clave in ORDEN:
        if not paso("afinar.py", clave, ctx):
            anota(f"[{ctx // 1024}k] ERROR al afinar {clave}")
        # regla del usuario: si el 9B no pasa de 25 tok/s escribiendo, lo reemplaza el 4B
        if clave == "qwen35-9b" and ctx == 65536:
            d = leer(BASE / "afinado" / f"{clave}.json") or {}
            v = max((p["escritura_tok_s"] for p in d.get("pruebas", []) if p["config"] == d.get("ganadora")), default=0)
            if v <= 25:
                anota(f"9B a {v} tok/s: se cambia por el 4B")
                ORDEN[ORDEN.index(clave)] = "qwen35-4b"
                if not paso("afinar.py", "qwen35-4b", ctx):
                    anota("ERROR al afinar qwen35-4b")
for ctx in (65536, 131072):  # el 4B completo se afina ya; sus pruebas van al final
    paso("afinar.py", "qwen35-4b", ctx)
anota("AFINADO COMPLETO")

# 2) pruebas
for ctx in (65536, 131072):
    for clave in ORDEN:
        for intento in (1, 2):
            if paso("afinar.py", clave, ctx) and paso("correr.py", clave, ctx):
                break
            anota(f"[{ctx // 1024}k] ERROR {clave}, intento {intento}")
            time.sleep(60)
        time.sleep(60)  # descanso entre modelos
# 3) al final de todo: el 4B sin cuantizar, en las dos rondas
for ctx in (65536, 131072):
    for intento in (1, 2):
        if paso("afinar.py", "qwen35-4b", ctx) and paso("correr.py", "qwen35-4b", ctx):
            break
        anota(f"[{ctx // 1024}k] ERROR qwen35-4b, intento {intento}")
        time.sleep(60)
anota("TODO TERMINADO")
