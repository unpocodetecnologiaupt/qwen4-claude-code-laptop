"""Configuración de los modelos y manejo de llama-server."""
import ctypes, json, os, re, subprocess, time, urllib.request
from pathlib import Path

BASE = Path(r"C:\AI\pruebas-qwen4")
CTX = int(os.environ.get("CTX", "65536"))
SUF = "" if CTX == 65536 else f"-{CTX // 1024}k"
RES = BASE / f"resultados{SUF}"
AFINADO = BASE / f"afinado{SUF}"
LOGS = BASE / f"logs{SUF}"
TRABAJO = Path(r"C:\AI\trabajo-agente")  # fuera de BASE y del perfil de usuario
MODELS = Path(r"C:\AI\models")
SERVER = r"C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe"
PUERTO = 8081
URL = f"http://127.0.0.1:{PUERTO}"

_RETOS_64 = {
    "reto1-lluvia": ("Lluvia y nieve", 60),
    "reto2-serpiente": ("Serpiente", 60),
}
_RETOS_128 = {
    "reto1-fuegos": ("Fuegos artificiales", 60),
    "reto2-acuario": ("Acuario vivo", 90),
    "reto3-hexagono": ("Pelotas en un hexagono", 60),
}
RETOS_POR_CTX = {65536: _RETOS_64, 131072: _RETOS_128}
RETOS = RETOS_POR_CTX[CTX]

ORDEN = ["qwen4-q3-ista-daslab", "qwen4-q4-unsloth", "qwen36", "gemma4", "qwen35-2b", "qwen35-4b-q8"]

MODELOS = {
    "qwen4-q3-ista-daslab": dict(familia="qwen4", archivo=MODELS / "Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf",
                     temp=1.0, top_p=0.95, top_k=20, esfuerzo="xhigh"),
    "qwen4-q4-unsloth": dict(familia="qwen4", archivo=MODELS / r"Qwen4-35B-A3B\Q4_K_XL\Qwen4-35B-A3B-Q4_K_XL-00001-of-00002.gguf",
                     temp=1.0, top_p=0.95, top_k=20, esfuerzo="xhigh"),
    "qwen4-q3-unsloth35": dict(familia="qwen4", archivo=MODELS / r"Qwen4-35B-A3B\UD3.5-IQ3_XXS\Qwen4-35B-A3B-UD-IQ3_XXS-00001-of-00002.gguf",
                          temp=1.0, top_p=0.95, top_k=20, esfuerzo="xhigh"),
    "qwen36": dict(familia="moe", archivo=MODELS / "Qwen3.6-35B-A3B-UD-Q3_K_S.gguf",
                   temp=0.6, top_p=0.95, top_k=20, esfuerzo="xhigh"),
    "gemma4": dict(familia="moe", archivo=MODELS / "gemma-4-26B-A4B-it-UD-IQ4_XS.gguf",
                   temp=1.0, top_p=0.95, top_k=64, esfuerzo="xhigh"),
    "qwen35-2b": dict(familia="denso", archivo=MODELS / "Qwen3.5-2B-BF16.gguf",
                      temp=0.6, top_p=0.95, top_k=20, esfuerzo="xhigh"),
    "qwen35-4b-q8": dict(familia="denso", archivo=MODELS / "Qwen3.5-4B-Q8_0.gguf",
                         temp=0.6, top_p=0.95, top_k=20, esfuerzo="xhigh"),
    "qwen35-4b": dict(familia="denso", archivo=MODELS / "Qwen3.5-4B-BF16.gguf",
                      temp=0.6, top_p=0.95, top_k=20, esfuerzo="xhigh"),
    "qwen35-9b-q8": dict(familia="denso", archivo=MODELS / "Qwen3.5-9B-Q8_0.gguf",
                         temp=0.6, top_p=0.95, top_k=20, esfuerzo="xhigh"),
    "qwen35-9b": dict(familia="denso", archivo=MODELS / "Qwen3.5-9B-BF16.gguf",
                      temp=0.6, top_p=0.95, top_k=20, esfuerzo="xhigh"),
}


def configuraciones(clave):
    """Variantes a comparar. La primera es la de referencia."""
    f = MODELOS[clave]["familia"]
    if f == "denso":
        return {f"fit{t}{'' if mtp else '-sin-mtp'}": dict(tipo="fit", fit=t, mtp=mtp)
                for t in (512, 1024, 256) for mtp in (True, False)}
    c = {"referencia": dict(tipo="ref", cache=3000, mtp=f == "qwen4")}
    for cache in (3400, 3800):  # la configuración del usuario con más caché en VRAM
        c[f"referencia{cache}"] = dict(tipo="ref", cache=cache, mtp=f == "qwen4")
    for cache in (3000, 3400, 3800):
        c[f"manual{cache}"] = dict(tipo="manual", cache=cache, mtp=f == "qwen4")
    if clave == "qwen4-q3-unsloth35":  # afinado corto: la ganadora de la otra Q3 y sus dos vecinas
        return {n: c[n] for n in ("referencia3400", "referencia", "referencia3800")}
    if f == "qwen4":
        c["referencia-sin-mtp"] = dict(tipo="ref", cache=3000, mtp=False)
        c["manual3800-sin-mtp"] = dict(tipo="manual", cache=3800, mtp=False)
    return c


def comando(clave, cfg):
    m = MODELOS[clave]
    f = m["familia"]
    a = [SERVER, "-m", str(m["archivo"])]
    if f == "qwen4":
        a += ["--ple", str(MODELS / r"ngram\Qwen4-35B-A3B-ngram-BF16.gguf"),
              "--lazy-mode", "on", "-ot", "per_layer_token_embd=CPU"]
    if cfg["tipo"] == "ref":
        a += ["-ngl", "99"] + (["--n-cpu-moe", "40"] if f == "qwen4" else ["--cpu-moe"])
        a += ["--moe-cache-mib", str(cfg["cache"]), "--load-mode", "mmap", "-b", "1024", "-ub", "512"]
    elif cfg["tipo"] == "manual":
        # --load-mode none solo si el modelo cabe en RAM con ~4 GB de margen
        modo = "none" if cabe_en_ram(clave) else "mmap"
        a += ["-ngl", "99", "-cmoe", "--load-mode", modo, "--moe-cache-mib", str(cfg["cache"]),
              "-b", "2048", "-ub", "2048", "-t", "8", "-tb", "8"]
    else:
        a += ["--fit", "on", "--fit-target", str(cfg["fit"]), "-b", "512", "-ub", "512"]
    a += ["-fa", "on", "-c", str(CTX), "--cache-type-k", "q4_0", "--cache-type-v", "q4_0",
          "--cache-ram", "2048", "-np", "1"]
    if cfg["mtp"]:
        a += ["--spec-type", "draft-mtp", "--spec-draft-n-max", "3"]
        if f == "qwen4":
            a += ["--spec-draft-n-ubatch", "32"]
    a += ["--temp", str(m["temp"]), "--top-p", str(m["top_p"]), "--top-k", str(m["top_k"]),
          "--min-p", "0.0", "--presence-penalty", "0.0", "--repeat-penalty", "1.0"]
    a += ["--reasoning-effort", "xhigh"] if f == "qwen4" else ["--reasoning", "on", "--reasoning-effort", "xhigh"]
    a += ["-lv", "4", "--metrics", "--alias", "local", "--host", "127.0.0.1", "--port", str(PUERTO)]
    return a


class _Mem(ctypes.Structure):
    _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
        (n, ctypes.c_ulonglong) for n in ("total", "libre", "tp", "ap", "tv", "av", "ax")]


def ram_libre_gb():
    m = _Mem()
    m.l = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.libre / 2**30


def cabe_en_ram(clave):
    p = MODELOS[clave]["archivo"]
    partes = p.parent.glob(p.name.replace("00001-of", "*-of")) if "00001-of" in p.name else [p]
    return sum(x.stat().st_size for x in partes) / 2**30 + 4 <= ram_libre_gb()


def http(ruta, datos=None, timeout=900):
    req = urllib.request.Request(URL + ruta, data=json.dumps(datos).encode() if datos else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def puerto_ocupado():
    try:
        http("/health", timeout=2)
        return True
    except urllib.error.HTTPError:
        return True
    except Exception:
        return False


class Servidor:
    def __init__(self, clave, cfg, log, args=None):
        self.args = args or comando(clave, cfg)
        if clave == "qwen35-4b":  # su archivo trae una plantilla que rechaza a Claude Code
            self.args = self.args + ["--chat-template-file", str(BASE / "plantilla-qwen35.jinja")]
        self.log = Path(log)

    def __enter__(self):
        if puerto_ocupado():
            raise RuntimeError(f"El puerto {PUERTO} ya está ocupado")
        self.log.parent.mkdir(parents=True, exist_ok=True)
        self.f = open(self.log, "w", encoding="utf-8", errors="replace")
        self.p = subprocess.Popen(self.args, stdout=self.f, stderr=subprocess.STDOUT)
        t0 = time.time()
        try:
            while time.time() - t0 < 600:
                if self.p.poll() is not None:
                    raise RuntimeError(f"llama-server se cerró (código {self.p.returncode}); ver {self.log}")
                if ram_libre_gb() < 1.0:
                    raise RuntimeError("Sin RAM libre durante la carga")
                try:
                    http("/health", timeout=2)
                    self.carga_s = round(time.time() - t0, 1)
                    return self
                except Exception:
                    time.sleep(1)
            raise RuntimeError("La carga tardó más de 10 min")
        except BaseException:
            self.__exit__()
            raise

    def __exit__(self, *a):
        if self.p.poll() is None:
            self.p.kill()  # solo el proceso que arrancamos
            self.p.wait(60)
        self.f.close()
        time.sleep(5)

    def vivo(self):
        return self.p.poll() is None

    def capas_gpu(self):
        t = self.log.read_text("utf-8", "replace")
        m = re.findall(r"offloaded (\d+/\d+) layers to GPU", t)
        return m[0] if m else None


def metricas():
    t = http("/metrics", timeout=30)
    def v(n):
        m = re.search(rf"^llamacpp:{n} ([\d.e+]+)", t, re.M)
        return float(m.group(1)) if m else 0.0
    return {n: v(n) for n in ("tokens_predicted_total", "tokens_predicted_seconds_total",
                              "prompt_tokens_total", "prompt_seconds_total")}


def gpu():
    s = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,temperature.gpu",
                        "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout
    return [float(x) for x in s.strip().split(",")]


def compartida_mib(pid):
    """Memoria compartida de GPU que usa un proceso (contador de Windows)."""
    s = subprocess.run(["powershell", "-NoProfile", "-Command",
                        f"((Get-Counter '\\GPU Process Memory(pid_{pid}_*)\\Shared Usage').CounterSamples"
                        "|Measure-Object CookedValue -Sum).Sum"], capture_output=True, text=True).stdout.strip()
    try:
        return round(float(s.replace(",", ".")) / 2**20)
    except ValueError:
        return None


def elegir(pruebas):
    """La más rápida sin usar memoria compartida de la GPU (regla del usuario)."""
    buenas = [p for p in pruebas if p["ok"]]
    sin = [p for p in buenas if (p.get("compartida_mib") or 0) < 1500]
    return min(sin or buenas, key=lambda p: p["segundos_6000_600"])


INACTIVIDAD_MIN = 10  # sin nada nuevo de Claude ni de llama: la prueba se da por muerta


def pulso():
    """Cambia mientras el modelo avanza. Si el servidor no contesta, se queda fijo."""
    try:
        return http("/slots", timeout=10) + str(metricas())
    except Exception:
        return "sin respuesta"


class Copias:
    """Guarda index.html a los 10, 20 y 30 min y anota cuándo apareció por primera vez."""
    def __init__(self, trabajo, t0):
        self.index, self.t0, self.faltan = Path(trabajo) / "index.html", t0, [10, 20, 30]
        self.primera_min, self.hechas = None, {}

    def revisar(self):
        m = (time.time() - self.t0) / 60
        if self.primera_min is None and self.index.exists():
            self.primera_min = round(m, 1)
        while self.faltan and m >= self.faltan[0]:
            n = self.faltan.pop(0)
            self.hechas[n] = self.index.read_bytes() if self.index.exists() else None

    def guardar(self, destino):
        for n, contenido in self.hechas.items():
            if contenido is not None:
                (Path(destino) / f"index-{n}min.html").write_bytes(contenido)
        return dict(primera_version_min=self.primera_min,
                    copias={f"{n}min": c is not None for n, c in self.hechas.items()})


def despierto():
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)


def guardar(ruta, datos):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), "utf-8")


def leer(ruta, defecto=None):
    ruta = Path(ruta)
    return json.loads(ruta.read_text("utf-8")) if ruta.exists() else defecto
