"""Como a mano: una consola con llama-server y otra con Claude Code interactivo.
Uso: python lanzar.py <modelo> <reto>   (Ctrl+C aquí cuando el agente termine)"""
import json, shutil, subprocess, sys, time
from comun import *
from correr import entorno, prompts, CONFIG_AGENTE
from estado import generar

NUEVA = subprocess.CREATE_NEW_CONSOLE
clave, reto = sys.argv[1], sys.argv[2]
texto = prompts()[reto]
afinado = leer(AFINADO / f"{clave}.json")
mejor = elegir(afinado["pruebas"])
if "--esperar" in sys.argv:
    print(f"Esperando a que se cierre la prueba actual (puerto {PUERTO}). Después lanzo {clave} {reto}.")
    while puerto_ocupado():
        time.sleep(10)
    time.sleep(30)  # descanso y margen por si es un reinicio
    while puerto_ocupado():
        time.sleep(10)
if puerto_ocupado():
    sys.exit("Ya hay un llama-server en el puerto 8081. Ciérralo y vuelve a lanzar.")

despierto()
CONFIG_AGENTE.mkdir(exist_ok=True)
trabajo = TRABAJO / f"{reto}--{clave}--{time.strftime('%m%d-%H%M%S')}"
trabajo.mkdir(parents=True)  # falla si ya existe: siempre vacía
server = subprocess.Popen([SERVER] + mejor["comando"], creationflags=NUEVA)
try:
    print("Cargando el modelo...")
    while True:
        if server.poll() is not None:
            sys.exit("llama-server se cerró al cargar.")
        try:
            http("/health", timeout=2)
            break
        except Exception:
            time.sleep(1)
    antes = metricas()
    subprocess.Popen([shutil.which("claude"), "--model", "local", "--effort", MODELOS[clave]["esfuerzo"],
                      "--permission-mode", "acceptEdits", "--strict-mcp-config",
                      "--disable-slash-commands", texto],
                     cwd=trabajo, env=entorno(), creationflags=NUEVA)
    t0 = ultima = time.time()
    muestras, visto, t_cambio = [], None, t0
    copias = Copias(trabajo, t0)
    print(f"Carpeta del agente: {trabajo}\nCuando termine, pulsa Ctrl+C AQUÍ.\n")
    try:
        while server.poll() is None:
            time.sleep(5)
            copias.revisar()
            try:
                ocupado = any(s.get("is_processing") for s in json.loads(http("/slots", timeout=10)))
                m = metricas()
                muestras.append(gpu())
            except Exception:
                continue
            if ocupado:
                ultima = time.time()
            chats = CONFIG_AGENTE.glob(f"projects/*{trabajo.name}/*.jsonl")
            ahora = (sum(c.stat().st_size for c in chats), pulso())
            if ahora != visto:
                visto, t_cambio = ahora, time.time()
            quieto = (time.time() - t_cambio) / 60
            if quieto > INACTIVIDAD_MIN:  # solo avisa: tú decides si cerrarla
                print(f"\n*** Nada nuevo de Claude ni de llama hace {quieto:.0f} min: revisa si falló ***")
            tok = m["tokens_predicted_total"] - antes["tokens_predicted_total"]
            seg = m["tokens_predicted_seconds_total"] - antes["tokens_predicted_seconds_total"]
            print(f"\r{(time.time() - t0) / 60:5.1f} min | {tok / seg if seg else 0:5.1f} tok/s | {int(tok)} tokens | "
                  f"{'trabajando' if ocupado else 'en espera '} | index.html: "
                  f"{'sí' if (trabajo / 'index.html').exists() else 'no'}   ", end="", flush=True)
    except KeyboardInterrupt:
        pass

    despues = metricas()
    tok = despues["tokens_predicted_total"] - antes["tokens_predicted_total"]
    seg = despues["tokens_predicted_seconds_total"] - antes["tokens_predicted_seconds_total"]
    destino = RES / reto / clave
    shutil.rmtree(destino, ignore_errors=True)
    shutil.copytree(trabajo, destino)
    extra = copias.guardar(destino)
    guardar(destino / "resultado.json", dict(
        **extra,
        modelo=clave, reto=reto, configuracion=mejor["config"], contexto=CTX, modo="interactivo",
        tiempo_total_s=round(ultima - t0, 1), tokens_escritos=int(tok),
        velocidad_tok_s=round(tok / seg, 2) if seg else None,
        gpu_uso_promedio=round(sum(x[0] for x in muestras) / len(muestras), 1) if muestras else None,
        vram_max_mib=max((x[1] for x in muestras), default=None),
        creo_index=(destino / "index.html").exists(), se_acabo_el_tiempo=False,
        falla_servidor=False, texto_final=None))
    generar()
    print(f"\n\nTiempo de trabajo: {(ultima - t0) / 60:.1f} min | {tok / seg if seg else 0:.1f} tok/s")
    print(f"Guardado en {destino}")
finally:
    if server.poll() is None:
        server.kill()  # solo el que abrió este script
