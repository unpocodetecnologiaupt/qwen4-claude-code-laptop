"""Levanta un modelo con su configuración ganadora y corre los 4 retos.
Se puede relanzar: salta los retos ya hechos. Uso: python correr.py <modelo>"""
import os, re, shutil, subprocess, sys, threading, time, uuid
from comun import *

CONFIG_AGENTE = BASE / ".config-agente"


def prompts():
    """Objetivo y salida esperada de cada reto."""
    return {r: (BASE / "prompts" / f"{r}.txt").read_text("utf-8").strip() for r in RETOS}


def entorno():
    e = {k: v for k, v in os.environ.items() if not k.upper().startswith(("ANTHROPIC", "CLAUDE"))}
    e.update(CLAUDE_CONFIG_DIR=str(CONFIG_AGENTE), ANTHROPIC_BASE_URL=URL, ANTHROPIC_AUTH_TOKEN="local",
             ANTHROPIC_DEFAULT_HAIKU_MODEL="local", CLAUDE_CODE_ATTRIBUTION_HEADER="0",
             CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", CLAUDE_CODE_MAX_CONTEXT_TOKENS=str(CTX),
             API_TIMEOUT_MS="3600000", CLAUDE_STREAM_IDLE_TIMEOUT_MS="1800000")
    return e


def muestrear(fin, datos):
    while not fin.wait(3):
        try:
            datos.append(gpu())
        except Exception:
            pass


def resumen_stream(ruta):
    r = {"turnos": None, "resultado_agente": None, "herramientas": {}, "texto_final": None}
    for linea in ruta.read_text("utf-8", "replace").splitlines():
        try:
            ev = json.loads(linea)
        except ValueError:
            continue
        if ev.get("type") == "assistant":
            for b in ev["message"].get("content", []):
                if b.get("type") == "tool_use":
                    r["herramientas"][b["name"]] = r["herramientas"].get(b["name"], 0) + 1
        if ev.get("type") == "result":
            r.update(turnos=ev.get("num_turns"), resultado_agente=ev.get("subtype"),
                     texto_final=(ev.get("result") or "")[:1500])
    return r


def correr_reto(clave, reto, texto, srv, cfg_nombre):
    nombre = RETOS[reto][0]
    destino = RES / reto / clave
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    trabajo = TRABAJO / uuid.uuid4().hex[:8]
    trabajo.mkdir(parents=True)
    stream, errores = destino / "agente.jsonl", destino / "agente.err.txt"

    antes, muestras, fin = metricas(), [], threading.Event()
    hilo = threading.Thread(target=muestrear, args=(fin, muestras), daemon=True)
    hilo.start()
    t0 = time.time()
    colgado, visto, t_cambio, t_log = False, None, time.time(), 0
    copias = Copias(trabajo, t0)
    with open(stream, "wb") as out, open(errores, "wb") as err:
        p = subprocess.Popen(
            [shutil.which("claude"), "-p", "--model", "local", "--effort", MODELOS[clave]["esfuerzo"],
             "--output-format", "stream-json", "--verbose", "--include-partial-messages", "--permission-mode", "acceptEdits",
             "--strict-mcp-config",
             "--disable-slash-commands", "--no-session-persistence"],
            cwd=trabajo, env=entorno(), stdin=subprocess.PIPE, stdout=out, stderr=err)
        texto += f"\n\nTu carpeta de trabajo es {trabajo} y el archivo debe quedar en {trabajo / 'index.html'}."
        p.stdin.write(texto.encode("utf-8"))
        p.stdin.close()
        while p.poll() is None:
            copias.revisar()
            ahora = (stream.stat().st_size, pulso())
            if ahora != visto:
                visto, t_cambio = ahora, time.time()
            quieto = time.time() - t_cambio
            colgado = quieto > INACTIVIDAD_MIN * 60
            if time.time() - t_log >= 30 or colgado:
                t_log = time.time()
                with open(destino / "actividad.log", "a", encoding="utf-8") as f:
                    f.write(f"{time.strftime('%H:%M:%S')} salida_claude={ahora[0]} bytes, "
                            f"llama={'sin respuesta' if ahora[1] == 'sin respuesta' else 'responde'}, "
                            f"sin novedad hace {quieto:.0f} s\n")
            if colgado or not srv.vivo():
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
                p.wait(60)
                break
            time.sleep(10)
    total = time.time() - t0
    fin.set()
    hilo.join()

    falla_servidor = not srv.vivo()
    despues = metricas() if not falla_servidor else antes
    tok = despues["tokens_predicted_total"] - antes["tokens_predicted_total"]
    seg = despues["tokens_predicted_seconds_total"] - antes["tokens_predicted_seconds_total"]

    shutil.copytree(trabajo, destino, dirs_exist_ok=True)
    shutil.rmtree(trabajo, ignore_errors=True)
    agente = resumen_stream(stream)
    datos = dict(
        modelo=clave, reto=reto, nombre_reto=nombre, configuracion=cfg_nombre,
        esfuerzo=MODELOS[clave]["esfuerzo"], sin_actividad=colgado,
        tiempo_total_s=round(total, 1), tokens_escritos=int(tok), segundos_escribiendo=round(seg, 1),
        velocidad_tok_s=round(tok / seg, 2) if seg else None,
        tokens_leidos=int(despues["prompt_tokens_total"] - antes["prompt_tokens_total"]),
        gpu_uso_promedio=round(sum(m[0] for m in muestras) / len(muestras), 1) if muestras else None,
        vram_max_mib=max((m[1] for m in muestras), default=None),
        temp_max_c=max((m[2] for m in muestras), default=None),
        capas_gpu=srv.capas_gpu(), contexto=CTX, termino=not colgado and p.returncode == 0,
        se_acabo_el_tiempo=False, creo_index=(destino / "index.html").exists(),
        falla_servidor=falla_servidor, codigo_salida=p.returncode, **agente)
    agotado = "Prompt is too long" in (agente["texto_final"] or "")
    datos.update(fallido=agotado, motivo_fallo="se acabó el contexto" if agotado else None)
    datos.update(copias.guardar(destino))
    guardar(destino / "resultado.json", datos)
    from estado import generar
    generar()
    print(f"{clave} {reto}: {total/60:.1f} min, {datos['velocidad_tok_s']} tok/s, {int(tok)} tokens, "
          f"index={datos['creo_index']}, termino={datos['termino']}, agente={agente['resultado_agente']}, "
          f"turnos={agente['turnos']}" + (" *** TEST FALLIDO: se acabó el contexto ***" if agotado else ""), flush=True)
    return datos


def reintentar_por_permisos(textos):
    """Repite (máx. 2 veces) las pruebas sin index.html porque se les negó escribir."""
    for ruta in sorted(RES.glob("*/*/resultado.json")):
        reto, m = ruta.parts[-3], ruta.parts[-2]
        d = leer(ruta)
        log = ruta.with_name("agente.jsonl")
        if d["creo_index"] or reto not in RETOS or not log.exists():
            continue
        if "requested permissions to write" not in log.read_text("utf-8", "replace"):
            continue
        guardados = LOGS / "reintentos"
        previos = len(list(guardados.glob(f"{reto}--{m}--*")))
        if previos >= 2:
            continue
        guardados.mkdir(parents=True, exist_ok=True)
        afinado = leer(AFINADO / f"{m}.json")
        nombre = elegir(afinado["pruebas"])["config"]
        args = [SERVER] + next(p["comando"] for p in afinado["pruebas"] if p["config"] == nombre)
        print(f"{m} {reto}: falló por permisos, reintento {previos + 1}", flush=True)
        with Servidor(m, None, LOGS / f"server-{m}-{int(time.time())}.log", args) as srv:
            shutil.move(str(ruta.parent), guardados / f"{reto}--{m}--{int(time.time())}")
            nuevo = correr_reto(m, reto, textos[reto], srv, nombre)
            nuevo["reintentos"] = previos + 1
            guardar(RES / reto / m / "resultado.json", nuevo)


if __name__ == "__main__":
    despierto()
    clave = sys.argv[1]
    afinado = leer(AFINADO / f"{clave}.json")
    cfg_nombre = afinado["ganadora"] = elegir(afinado["pruebas"])["config"]
    guardar(AFINADO / f"{clave}.json", afinado)
    cfg = None
    args = [SERVER] + next(p["comando"] for p in afinado["pruebas"] if p["config"] == cfg_nombre)
    CONFIG_AGENTE.mkdir(exist_ok=True)
    textos = prompts()
    reintentar_por_permisos(textos)
    from estado import generar
    generar()
    pendientes = [r for r in RETOS
                  if (leer(RES / r / clave / "resultado.json") or {"falla_servidor": True})["falla_servidor"]]
    if len(sys.argv) > 2:  # una sola prueba, aunque ya esté hecha
        assert sys.argv[2] in RETOS, f"Reto desconocido; usa uno de {list(RETOS)}"
        pendientes = [sys.argv[2]]
    if pendientes:
        with Servidor(clave, cfg, LOGS / f"server-{clave}-{int(time.time())}.log", args) as srv:
            for reto in pendientes:
                d = correr_reto(clave, reto, textos[reto], srv, cfg_nombre)
                if d["falla_servidor"]:
                    sys.exit(f"El servidor se cayó en {reto}; relanzar para repetirlo")
                if d["tokens_escritos"] == 0:
                    sys.exit(f"Ningún token llegó del servidor en {reto}; revisar {RES / reto / clave}")
    print("LISTO", clave, flush=True)
