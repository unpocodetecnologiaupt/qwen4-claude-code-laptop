"""Escribe ESTADO.md: qué pruebas acabaron, cuáles faltan y qué lanzar."""
import time
from comun import BASE, ORDEN, RETOS_POR_CTX, leer

RONDAS = ((64, ""), (128, "-128k"))


def generar():
    pasos = [(c, s, m, r) for c, s in RONDAS for m in ORDEN for r in RETOS_POR_CTX[c * 1024]]
    pasos += [(c, s, "qwen35-4b", r) for c, s in RONDAS for r in RETOS_POR_CTX[c * 1024]]  # van al final
    pasos += [(c, s, m, r) for m in ("qwen35-9b-q8", "haiku55", "qwen4-q3-unsloth35") for c, s in RONDAS
              for r in RETOS_POR_CTX[c * 1024]]
    filas, pendientes, hechas = [], [], 0
    for ctx, suf, m, reto in pasos:
        d = leer(BASE / f"resultados{suf}" / reto / m / "resultado.json")
        if not d or d.get("falla_servidor"):
            estado = "pendiente"
            pendientes.append((ctx, m, reto))
        else:
            hechas += 1
            agotado = "Prompt is too long" in (d.get("texto_final") or "")
            estado = ("FALLIDA: se quedó sin actividad" if d.get("sin_actividad") else
                      "FALLIDA: se acabó el contexto" if agotado else
                      "FALLIDA: se acabó el tiempo" if d["se_acabo_el_tiempo"] else
                      "lista" if d["creo_index"] else "FALLIDA: no creó index.html")
            estado += f" ({d['tiempo_total_s'] / 60:.0f} min, {d['velocidad_tok_s']} tok/s)"
        filas.append(f"| {len(filas) + 1} | {ctx}K | {m} | {reto} | {estado} |")

    md = ["# Estado de las pruebas Qwen 4", "",
          f"Actualizado: {time.strftime('%d/%m %H:%M')} · Terminadas: {hechas} de {len(pasos)}", "",
          "## Qué lanzar"]
    if pendientes:
        ctx, m, reto = pendientes[0]
        md += [f"Siguiente o en curso: {m}, {reto}, {ctx}K.", "",
               "Primero mira si ya está corriendo (si el panel dice TRABAJANDO, no lances nada):", "",
               r"    C:\AI\pruebas-qwen4\.venv\Scripts\python.exe C:\AI\pruebas-qwen4\ver.py", "",
               "Si no está corriendo, esto sigue con todo lo pendiente y salta lo ya hecho:", "",
               r"    Start-Process C:\AI\pruebas-qwen4\.venv\Scripts\python.exe -ArgumentList '-u','ud35.py' -WorkingDirectory C:\AI\pruebas-qwen4"]
    else:
        md += ["Nada: las pruebas locales están completas."]
    md += ["", "Después (necesita Claude): calificación a ciegas (en espera) y página de resultados.",
           "El 9B completo (BF16) se canceló por lento y no se incluye.", "",
           "## Todas las pruebas", "", "| # | Contexto | Modelo | Reto | Estado |", "|---|---|---|---|---|"] + filas
    (BASE / "ESTADO.md").write_text("\n".join(md) + "\n", "utf-8-sig")


if __name__ == "__main__":
    generar()
