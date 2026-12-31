"""Las 5 pruebas con Haiku 5.5 (nube, cuenta del usuario) en las mismas condiciones que los locales."""
import os, shutil, subprocess, sys, time, uuid
from comun import *
from correr import resumen_stream

MODELO, CLAVE = "claude-haiku-5-5", "haiku55"


def entorno():
    e = {k: v for k, v in os.environ.items() if not k.upper().startswith(("ANTHROPIC", "CLAUDE"))}
    # sin CLAUDE.md, memoria, plugins ni ajustes personales, igual que los modelos locales
    e.update(CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", CLAUDE_CODE_DISABLE_CLAUDE_MDS="1")
    return e


def prueba(ctx, reto, nombre):
    res = BASE / f"resultados{'' if ctx == 65536 else f'-{ctx // 1024}k'}"
    destino = res / reto / CLAVE
    if (destino / "resultado.json").exists():
        return
    shutil.rmtree(destino, ignore_errors=True)
    destino.mkdir(parents=True)
    trabajo = TRABAJO / uuid.uuid4().hex[:8]
    trabajo.mkdir(parents=True)
    texto = (BASE / "prompts" / f"{reto}.txt").read_text("utf-8").strip()
    texto += f"\n\nTu carpeta de trabajo es {trabajo} y el archivo debe quedar en {trabajo / 'index.html'}."
    stream = destino / "agente.jsonl"
    t0 = time.time()
    visto, t_cambio, colgado, copias = None, t0, False, Copias(trabajo, t0)
    with open(stream, "wb") as out, open(destino / "agente.err.txt", "wb") as err:
        p = subprocess.Popen(
            [shutil.which("claude"), "-p", "--model", MODELO, "--effort", "xhigh",
             "--output-format", "stream-json", "--verbose", "--include-partial-messages",
             "--permission-mode", "acceptEdits", "--setting-sources", "project,local",
             "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence"],
            cwd=trabajo, env=entorno(), stdin=subprocess.PIPE, stdout=out, stderr=err)
        p.stdin.write(texto.encode("utf-8"))
        p.stdin.close()
        while p.poll() is None:
            copias.revisar()
            if stream.stat().st_size != visto:
                visto, t_cambio = stream.stat().st_size, time.time()
            if time.time() - t_cambio > INACTIVIDAD_MIN * 60:
                colgado = True
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
                p.wait(60)
                break
            time.sleep(5)
    total = time.time() - t0
    shutil.copytree(trabajo, destino, dirs_exist_ok=True)
    shutil.rmtree(trabajo, ignore_errors=True)
    agente = resumen_stream(stream)
    final = {}
    for linea in stream.read_text("utf-8", "replace").splitlines():
        try:
            ev = json.loads(linea)
        except ValueError:
            continue
        if ev.get("type") == "result":
            final = ev
    uso = final.get("usage") or {}
    tok = uso.get("output_tokens", 0)
    seg = final.get("duration_api_ms", 0) / 1000
    agotado = "Prompt is too long" in (agente["texto_final"] or "")
    datos = dict(
        modelo=CLAVE, reto=reto, nombre_reto=nombre, configuracion="nube", esfuerzo="xhigh",
        sin_actividad=colgado, tiempo_total_s=round(total, 1), tokens_escritos=tok,
        segundos_escribiendo=round(seg, 1), velocidad_tok_s=round(tok / seg, 2) if seg else None,
        tokens_leidos=sum(uso.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                                  "cache_read_input_tokens")),
        gpu_uso_promedio=None, vram_max_mib=None, temp_max_c=None, capas_gpu=None, contexto=None,
        termino=not colgado and p.returncode == 0, se_acabo_el_tiempo=False,
        creo_index=(destino / "index.html").exists(), falla_servidor=False, codigo_salida=p.returncode,
        fallido=agotado, motivo_fallo="se acabó el contexto" if agotado else None, **agente)
    datos.update(copias.guardar(destino))
    if final.get("is_error") or not tok:  # fallo de cuenta o de red: no cuenta como resultado
        guardar(destino / "error.json", datos)
        sys.exit(f"Haiku no respondió bien en {reto}: {agente['texto_final']}")
    guardar(destino / "resultado.json", datos)
    with open(BASE / "progreso.txt", "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%d/%m %H:%M')} [haiku] {reto}: {total / 60:.1f} min, {tok} tokens, "
                f"index={datos['creo_index']}\n")


despierto()
for ctx, retos in RETOS_POR_CTX.items():
    for reto, (nombre, _) in retos.items():
        prueba(ctx, reto, nombre)
