"""Prueba las configuraciones de un modelo y guarda la más rápida.
Uso: python afinar.py <modelo> [--humo]"""
import random, sys, time
from comun import *

PALABRAS = ("rio nube faro campo luna piedra vela norte tren mapa bosque sal puente cobre ola "
            "trigo llave sombra barco lirio horno plaza nieve toro espejo cable fruta duna").split()


def peticion(n_relleno, max_tokens):
    relleno = " ".join(random.choice(PALABRAS) for _ in range(n_relleno))
    msg = (f"Notas sueltas, ignóralas: {relleno}\n\nAhora escribe en JavaScript una animación en canvas "
           f"de partículas con gravedad. Variante {random.randint(0, 10**9)}.")
    t0 = time.time()
    r = json.loads(http("/v1/chat/completions", {"model": "local", "max_tokens": max_tokens,
                        "cache_prompt": False, "messages": [{"role": "user", "content": msg}]}))
    return r["timings"], round(time.time() - t0, 1)


def probar(clave, nombre, cfg, humo):
    out = dict(config=nombre, comando=comando(clave, cfg)[1:])
    try:
        with Servidor(clave, cfg, LOGS / f"afinar-{clave}-{nombre}.log") as s:
            out.update(carga_s=s.carga_s, capas_gpu=s.capas_gpu())
            if humo:
                t, _ = peticion(50, 40)
                out.update(ok=True, tok_s=round(t["predicted_per_second"], 1))
                return out
            peticion(4200, 600)  # se descarta
            med = [peticion(4200, 600)[0] for _ in range(2)]
            util, vram, temp = gpu()
            out["compartida_mib"] = compartida_mib(s.p.pid)
            lee = sum(t["prompt_n"] for t in med) / sum(t["prompt_ms"] for t in med) * 1000
            escribe = sum(t["predicted_n"] for t in med) / sum(t["predicted_ms"] for t in med) * 1000
            out.update(ok=True, tokens_prompt=med[-1]["prompt_n"], lectura_tok_s=round(lee, 1),
                       escritura_tok_s=round(escribe, 1), vram_mib=vram,
                       segundos_6000_600=round(6000 / lee + 600 / escribe, 1))
    except Exception as e:
        out.update(ok=False, error=str(e)[:300])
    return out


if __name__ == "__main__":
    despierto()
    clave, humo = sys.argv[1], "--humo" in sys.argv
    cfgs = configuraciones(clave)
    if humo:
        nombre, cfg = next(iter(cfgs.items()))
        r = probar(clave, nombre, cfg, True)
        r.pop("comando")
        print(clave, r, flush=True)
        sys.exit(0 if r["ok"] else 1)
    ruta = AFINADO / f"{clave}.json"
    datos = leer(ruta, {"pruebas": []})
    for nombre, cfg in cfgs.items():
        if any(p["config"] == nombre for p in datos["pruebas"]):
            continue
        r = probar(clave, nombre, cfg, False)
        datos["pruebas"].append(r)
        guardar(ruta, datos)
        print({k: v for k, v in r.items() if k != "comando"}, flush=True)
    buenas = [p for p in datos["pruebas"] if p["ok"]]
    if not buenas:
        sys.exit("Ninguna configuración funcionó")
    g = elegir(buenas)
    datos["ganadora"] = g["config"]
    guardar(ruta, datos)
    from comandos import generar
    generar()
    print("GANADORA", clave, g["config"], g["lectura_tok_s"], g["escritura_tok_s"], flush=True)
