"""Copias sin nombre de modelo para calificar a ciegas."""
import random, shutil, string
from comun import *

CIEGO = Path(r"C:\AI\calificacion")

CRITERIOS = {
    "reto1-lluvia": ["Paisaje y lluvia creíble con salpicaduras", "Nieve creíble que se acumula", "Botón lluvia/nieve", "Controles de intensidad y viento", "Belleza y fluidez"],
    "reto2-serpiente": ["Flechas, crece al comer y no se da la vuelta", "Choque con pared y cuerpo, y volver a empezar", "Puntuación y mejor puntuación", "Pausa y control de velocidad", "Belleza y fluidez"],
    "reto1-fuegos": ["Cohetes con estela y explosiones", "Gravedad y chispas que se apagan", "Ciudad y reflejo en el agua", "Clic (al punto, origen al azar, máx. 45°) y botón Gran final", "Belleza y fluidez"],
    "reto2-acuario": ["4 especies reconocibles que nadan en grupo", "Algas, burbujas, luz, comida, cantidad y día/noche", "Suciedad a velocidad al azar y camarones que limpian", "Controles de camarones y de tiempo", "Belleza y fluidez"],
    "reto3-hexagono": (BASE / "prompts" / "reto3-criterios.txt").read_text("utf-8").strip().split(" · "),
}

assert not CIEGO.exists(), "ya preparado"
mapa = {}
for suf, ctx in (("", 65536), ("-128k", 131072)):
    for reto, (nombre, _) in RETOS_POR_CTX[ctx].items():
        paginas = sorted((BASE / f"resultados{suf}" / reto).iterdir())
        random.shuffle(paginas)
        destino = CIEGO / reto
        destino.mkdir(parents=True)
        (destino / "instruccion.txt").write_text((BASE / "prompts" / f"{reto}.txt").read_text("utf-8"), "utf-8")
        guardar(destino / "criterios.json", CRITERIOS[reto])
        for letra, origen in zip(string.ascii_uppercase, paginas):
            d = destino / letra
            d.mkdir()
            final = origen / "index.html"
            if final.exists():
                shutil.copy(final, d / "index.html")
                for n in (10, 20, 30):
                    s = origen / f"index-{n}min.html"
                    if s.exists() and s.read_bytes() != final.read_bytes():
                        shutil.copy(s, d / s.name)
            mapa[f"{reto}/{letra}"] = dict(modelo=origen.name, ruta=str(origen), contexto=ctx)
guardar(BASE / "mapa-ciego.json", mapa)
print(len(mapa), "paginas;", sum(1 for _ in CIEGO.rglob("*.html")), "html")
