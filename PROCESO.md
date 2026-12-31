# Proceso seguido

Claude Code (en la nube) dirigió todo: levantó cada modelo, lanzó al agente, midió, revisó y armó la página.
El agente que se evaluaba era **otra** instancia de Claude Code conectada al modelo local. Se corrió un modelo
a la vez. El registro con fecha y hora de cada paso está en [`registro-avisos.txt`](registro-avisos.txt).

## 1. Preparación

- Motor: llama.cpp compilado con CUDA. Agente: Claude Code 2.1.358.
- Instrucciones de cada reto escritas como objetivo y resultado esperado, sin decir cómo programarlo.
- El agente trabaja en una carpeta nueva y vacía por prueba, fuera del proyecto.
- Sin skills, MCP ni memoria; con las herramientas propias de Claude Code y esfuerzo `xhigh`.
- Se cerraron programas innecesarios para liberar RAM y VRAM.

## 2. Afinado de cada modelo (`afinar.py`)

1. Se prueban varias configuraciones: cuánto se guarda en VRAM (`--moe-cache-mib`), con y sin MTP, o `--fit`
   en los modelos densos.
2. En cada una se manda un texto largo y se piden 600 tokens. La primera medición se descarta y se promedian dos.
3. Gana la que menos tarda en leer 6000 tokens y escribir 600, sin usar 1500 MiB o más de memoria
   compartida de la GPU.

Se afinó por separado para 64K y 128K de contexto (la Q3 de Unsloth v3.5, con solo tres configuraciones).

## 3. Cada prueba (`correr.py`)

Claude Code se lanza así, apuntando a `llama-server`:

```text
claude -p --model local --effort xhigh --output-format stream-json --verbose
  --include-partial-messages --permission-mode acceptEdits --strict-mcp-config
  --disable-slash-commands --no-session-persistence
```

- Se le pasa la instrucción y la ruta donde debe dejar `index.html`.
- Sin límite de tiempo; se corta a los 10 minutos sin actividad.
- Se guarda `index.html` a los 10, 20 y 30 minutos, además del final.
- Se miden tiempo, tokens, tok/s, VRAM, uso y temperatura de la GPU (`resultado.json`).

## 4. Orden en que se hizo

| Cuándo | Qué |
|---|---|
| 28/12 | Afinado y primeras pruebas |
| 28–29/12 (noche) | ISTA-DASLab, Q4, Qwen3.6, Gemma 4 y los modelos chicos |
| 29/12 mañana | Repeticiones por fallos del entorno; se agregó Qwen3.5 9B Q8 |
| 29/12 mediodía | Haiku 5.5 en la nube (`haiku.py`) |
| 29/12 tarde | Se agregó la Q3 de Unsloth v3.5, publicada el 28/12 |
| 29/12 noche | Repetición del acuario y el hexágono de Unsloth |
| 30/12 | Calificación a ciegas y página de resultados |

## 5. Problemas y qué se hizo

| Problema | Qué se hizo |
|---|---|
| Qwen3.6 y 4B Q8 quisieron guardar fuera de su carpeta (lluvia) | Se repitió indicando dónde guardar |
| El 4B BF16 no escribió nada: su plantilla de chat rechazaba a Claude Code | Plantilla corregida y se repitieron sus pruebas |
| El 4B BF16 pidió una herramienta que exige aprobación manual (fuegos) | Se repitió |
| El 9B BF16 escribía entre 4 y 9 tok/s | Se canceló; no se incluye |
| La laptop se frenó (de unos 45–50 a 20–30 tok/s) | Ver abajo |

**La laptop frenada.** Las primeras corridas de Unsloth v3.5 en acuario y hexágono salieron a 29.96 y 20.89 tok/s.
Una medición corta confirmó que ISTA-DASLab también había bajado (29.3 tok/s), así que no era cosa del modelo.
Después de reiniciar y cerrar programas volvió a 48.9 (ISTA) y 48.4 (Unsloth). No se identificó la causa.
Se repitieron las dos pruebas, con un vigilante que las cortaba si bajaban de 30 tok/s durante 5 minutos,
y en la comparación cuentan las repeticiones.

## 6. Calificación a ciegas

1. `preparar.py` copió las 50 páginas con letras al azar, sin nombre de modelo.
2. Otra instancia de Claude, sin acceso al resto del proyecto, las abrió en un navegador sin red,
   usó cada control y anotó errores y FPS.
3. Puso de 0 a 20 en cinco criterios por reto.
4. La correspondencia letra-modelo (`mapa-ciego.json`) se cruzó al armar la página.

La instrucción exacta que recibió está en
[`calificacion/instruccion-al-calificador.md`](calificacion/instruccion-al-calificador.md).
En la serpiente usó un bot que leía el estado del juego en las copias.

## 7. Página de resultados (`pagina.py`)

Junta métricas, notas y capturas en `resultados/index.html`. Se comprobó en el navegador que cargara sin errores
y se bloqueó la página del 4B Q8 que congela el navegador.

## Límites de estas pruebas

- Un intento por reto.
- Una sola laptop, con velocidad que puede variar según temperatura y programas abiertos.
- La calidad es el juicio de una IA; las versiones intermedias se revisaron más rápido.
- Haiku 5.5 no se compara en velocidad ni en uso de GPU.
