"""Escribe COMANDOS-MODELOS.md: por modelo, el comando más veloz (tok/s), las pruebas y los prompts."""
from comun import BASE, MODELOS, RETOS_POR_CTX, SERVER, leer

ORDEN_MD = ["qwen4-q3-ista-daslab", "qwen4-q3-unsloth35", "qwen4-q4-unsloth", "qwen36", "gemma4",
            "qwen35-2b", "qwen35-4b-q8", "qwen35-4b", "qwen35-9b-q8"]


def mas_veloz(pruebas):
    """La que más tok/s escribe, sin usar la memoria compartida de la GPU."""
    buenas = [p for p in pruebas if p["ok"]]
    sin = [p for p in buenas if (p.get("compartida_mib") or 0) < 1500]
    return max(sin or buenas, key=lambda p: p["escritura_tok_s"])


def generar():
    md = ["# Comandos por modelo y prompts (PowerShell)", "",
          "Levanta un modelo a la vez. El comando de cada modelo es el de **más tok/s al escribir** en el afinado,",
          "sin memoria compartida de la GPU. `correr.py` levanta el modelo por su cuenta con la configuración",
          "que usaron las pruebas (la de menor tiempo total leyendo y escribiendo), que puede ser otra."]
    for ctx, suf in ((64, ""), (128, "-128k")):
        md += ["", f"# Contexto de {ctx}K"]
        for m in ORDEN_MD:
            d = leer(BASE / f"afinado{suf}" / f"{m}.json")
            if not d or not any(p["ok"] for p in d["pruebas"]):
                md += ["", f"## {m}: falta afinar"]
                continue
            g = mas_veloz(d["pruebas"])
            args = list(g["comando"])
            if m == "qwen35-4b":
                args += ["--chat-template-file", str(BASE / "plantilla-qwen35.jinja")]
            args = " ".join(f"'{a}'" if "\\" in a else a for a in args)
            usada = d.get("ganadora")
            md += ["", f"## {m} ({g['config']}: escribe {g['escritura_tok_s']} tok/s, lee {g['lectura_tok_s']})"]
            if usada and usada != g["config"]:
                md += ["", f"Las pruebas usaron `{usada}`."]
            md += ["", "~~~powershell", f"& '{SERVER}' {args}", "~~~", "", "Pruebas automáticas:", "~~~powershell",
                   r"cd C:\AI\pruebas-qwen4",
                   "$env:CTX='131072'" if ctx == 128 else "Remove-Item Env:CTX -ErrorAction Ignore"]
            md += [rf".\.venv\Scripts\python.exe correr.py {m} {r}" for r in RETOS_POR_CTX[ctx * 1024]]
            md += ["~~~"]
    md += ["", "# Claude Code a mano (otra ventana, con el modelo ya levantado)", "", "~~~powershell",
           r"$env:CLAUDE_CONFIG_DIR='C:\AI\pruebas-qwen4\.config-agente'",
           "$env:ANTHROPIC_BASE_URL='http://127.0.0.1:8081'", "$env:ANTHROPIC_AUTH_TOKEN='local'",
           "$env:ANTHROPIC_DEFAULT_HAIKU_MODEL='local'", "Remove-Item Env:ANTHROPIC_API_KEY -ErrorAction Ignore",
           "$env:CLAUDE_CODE_MAX_CONTEXT_TOKENS='65536'   # 131072 para los retos de 128K",
           "$env:CLAUDE_CODE_ATTRIBUTION_HEADER='0'", "$env:API_TIMEOUT_MS='3600000'",
           "$env:CLAUDE_STREAM_IDLE_TIMEOUT_MS='1800000'", "$env:CLAUDE_CODE_DISABLE_AUTO_MEMORY='1'",
           r'$d="C:\AI\trabajo-agente\manual-$(Get-Date -Format MMdd-HHmmss)"; mkdir $d; cd $d',
           "claude --model local --effort xhigh --strict-mcp-config --disable-slash-commands", "~~~", "",
           "# Prompts"]
    for ctx in (64, 128):
        for r, (nombre, _) in RETOS_POR_CTX[ctx * 1024].items():
            md += ["", f"## {nombre} ({ctx}K · {r})", "", "~~~text",
                   (BASE / "prompts" / f"{r}.txt").read_text("utf-8").strip(), "~~~"]
    (BASE / "COMANDOS-MODELOS.md").write_text("\n".join(md) + "\n", "utf-8-sig")


if __name__ == "__main__":
    generar()
