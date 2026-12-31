# Claude Code con modelos locales en una laptop

Pruebas de **Qwen 4** y otros modelos usando Claude Code como agente, todo en una laptop. Cada modelo tuvo que
crear 5 páginas visuales (un solo `index.html`, sin librerías ni internet). Como referencia en la nube se usó Claude Haiku 5.5.

Canal: **Un Poco de Tecnología**.

**Contenido:** [Proceso](#cómo-fue-el-proceso) · [Retos](#los-5-retos) · [Resultados](#resultados) · [Descargas](#descargas) · [Cómo repetirlo](#antes-de-correr-ajusta-las-rutas) · [Archivos](#qué-hay-en-el-repo)

## Cómo fue el proceso

```text
Preparar → Afinar → Probar → Repetir fallos → Calificar a ciegas → Comparar
```

Claude Code dirigió todo desde la nube. El evaluado era otra instancia de Claude Code conectada a cada modelo local.

1. **Preparar (28/12).** Se compiló llama.cpp, se escribieron las 5 instrucciones y se cerraron programas
   para liberar memoria. Cada prueba arranca en una carpeta vacía.
2. **Afinar (28/12).** Cada modelo se probó con varias configuraciones y se eligió la más rápida sin usar
   memoria compartida de la GPU.
3. **Probar (28 y 29/12).** Un modelo a la vez, un intento por reto: ISTA-DASLab, Q4, Qwen3.6, Gemma 4 y los chicos;
   después Haiku 5.5 en la nube y al final la Q3 de Unsloth v3.5, recién publicada.
4. **Repetir fallos del entorno (29/12).** Permisos de carpeta, una plantilla de chat incompatible y una
   herramienta que pedía aprobación manual. El 9B completo se canceló por lento.
5. **La laptop se frenó (29/12).** Bajó a 20–30 tok/s. Tras reiniciar se recuperó y se repitieron las dos pruebas
   afectadas de Unsloth. No se identificó la causa.
6. **Calificar a ciegas (30/12).** Otra instancia de Claude recibió las 50 páginas con letras al azar, las usó en
   el navegador y puso de 0 a 20 en cinco criterios.
7. **Comparar.** Se juntaron métricas, notas y capturas en una página.

El detalle de cada paso está en [`PROCESO.md`](PROCESO.md) y la bitácora con horas en
[`registro-avisos.txt`](registro-avisos.txt).

## Los 5 retos

| Reto | Contexto | Qué pide | Instrucción |
|---|---|---|---|
| Lluvia y nieve | 64K | Cambiar entre ambas, salpicaduras, nieve que se acumula, controles | [ver](prompts/reto1-lluvia.txt) |
| Serpiente | 64K | El juego completo con récord, pausa y velocidad | [ver](prompts/reto2-serpiente.txt) |
| Fuegos artificiales | 128K | Ciudad junto al agua, reflejos, cohetes al hacer clic, gran final | [ver](prompts/reto1-fuegos.txt) |
| Acuario vivo | 128K | Peces en grupo, comida, día y noche, suciedad y camarones | [ver](prompts/reto2-acuario.txt) |
| Pelotas en un hexágono | 128K | Hexágono que gira, gravedad, choques sin traslaparse, controles | [ver](prompts/reto3-hexagono.txt) |

Reglas: un intento, sin ayuda, esfuerzo `xhigh`, sin skills, MCP ni memoria, sin límite de tiempo
(se corta tras 10 minutos sin actividad).

## Equipo

RTX 4060 Laptop de 8 GB · 31.7 GB de RAM · i7-13700HX · Windows 11.

## Resultados

Calidad sobre 100, calificada a ciegas por Claude.

| Modelo | Lluvia | Serpiente | Fuegos | Acuario | Hexágono | **Promedio** | Tiempo total | Tok/s |
|---|---|---|---|---|---|---|---|---|
| Qwen4 35B Q4 (Unsloth) | 89 | 96 | 91 | 89 | 96 | **92.2** | 282 min | 25.2 |
| Claude Haiku 5.5 (nube) | 88 | 95 | 94 | 88 | 87 | **90.4** | 27 min | no comparable |
| Qwen4 35B Q3 (Unsloth v3.5) | 95 | 96 | 70 | 89* | 96* | **89.2** | 150 min | 42.5 |
| Qwen3.6 35B Q3 | 78 | 91 | 74 | 70 | 82 | **79.0** | 22 min | 37.7 |
| Qwen4 35B Q3 (ISTA-DASLab) | 85 | 96 | 49 | 91 | 14 | **67.0** | 157 min | 46.5 |
| Gemma 4 26B IQ4 | 60 | 79 | 58 | 50 | 18 | **53.0** | 105 min | 32.3 |
| Qwen3.5 9B Q8 | 18 | 54 | 10 | 0 | 22 | **20.8** | 32 min | 19.6 |
| Qwen3.5 4B Q8 | 30 | 29 | 41 | 0 | 0 | **20.0** | 16 min | 78.7 |
| Qwen3.5 2B BF16 | 0 | 46 | 2 | 0 | 5 | **10.6** | 5 min | 90.4 |
| Qwen3.5 4B BF16 | 2 | 5 | 0 | 39 | 0 | **9.2** | 47 min | 10.1 |

\* Segundo intento (ver abajo).

### Cómo leerlos

- **Un solo intento por reto.** Hay azar: diferencias de pocos puntos no deciden un ganador.
- **La calificación es la opinión de una IA.** El calificador vio las páginas con letras al azar, sin saber qué modelo las hizo.
- **Unsloth v3.5 repitió el acuario y el hexágono** porque la primera corrida salió con la laptop frenada
  (29.96 y 20.89 tok/s). Solo se calificó la repetición; los demás tuvieron un intento.
- **Fuegos de ISTA-DASLab** (49) quedó marcado como dudoso: las chispas casi no se ven.
- **El hexágono de Qwen3.5 4B Q8 congela el navegador.** No lo abras.
- **Se repitieron pruebas por fallos del entorno, no del modelo:** intentos de guardar fuera de su carpeta, una
  plantilla de chat que rechazaba a Claude Code y una herramienta que pedía aprobación manual.
  El detalle está en [`notas-reintentos.json`](notas-reintentos.json).
- **Haiku corre en la nube:** su velocidad incluye la red y su lista de herramientas difiere un poco.

### Ver las páginas funcionando

Clona el repo y abre `resultados/index.html` en el navegador. Ahí están las 50 páginas, capturas, las versiones
a los 10, 20 y 30 minutos, los comentarios por criterio y la configuración de cada modelo.
La calificación empieza oculta: botón **Mostrar calificación**.

## Descargas

### Programas

| Qué | Versión usada | Link |
|---|---|---|
| llama.cpp | build 13085, commit `aa16847d7`, compilado con CUDA | <https://github.com/ggml-org/llama.cpp> |
| llama.cpp ya compilado | cualquiera reciente (no probado aquí) | <https://github.com/ggml-org/llama.cpp/releases> |
| CUDA Toolkit (solo para compilar) | | <https://developer.nvidia.com/cuda-downloads> |
| Claude Code | 2.1.358 | <https://code.claude.com/docs> |
| Python | 3.14 | <https://www.python.org/downloads/> |

Compilar llama.cpp (con Visual Studio y CUDA instalados):

```powershell
git clone https://github.com/ggml-org/llama.cpp C:\AI\llama.cpp-src
cd C:\AI\llama.cpp-src
git checkout aa16847d7
cmake -B build-rpc-cuda -DGGML_CUDA=ON -DGGML_RPC=ON
cmake --build build-rpc-cuda --config Release
```

Claude Code: `npm install -g @anthropic-ai/claude-code@2.1.358`

### Modelos

Los pesos no van en el repo. Cada link descarga el archivo exacto que se probó.

| Modelo | Peso | Descarga |
|---|---|---|
| Qwen4 35B IQ3_XXS ISTA-DASLab | 15.5 GB | [archivo](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/resolve/main/Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf) |
| Qwen4 35B UD-IQ3_XXS Unsloth v3.5 | 17.3 + 11.5 GB | [parte 1](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/main/UD-IQ3_XXS/Qwen4-35B-A3B-UD-IQ3_XXS-00001-of-00002.gguf) · [parte 2](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/main/UD-IQ3_XXS/Qwen4-35B-A3B-UD-IQ3_XXS-00002-of-00002.gguf) |
| Qwen4 35B Q4_K_XL Unsloth (anterior a v3.5) | 24.7 + 11.5 GB | [parte 1](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/3260a77d6f04ad2a5b227b1915b6a1d148140fad/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf) · [parte 2](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/3260a77d6f04ad2a5b227b1915b6a1d148140fad/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00002-of-00002.gguf) |
| Tabla n-gram BF16 (para todo Qwen4) | 41 GB | [archivo](https://huggingface.co/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/resolve/main/ngram/Qwen4-35B-A3B-ngram-BF16.gguf) |
| Qwen3.6 35B UD-Q3_K_S | 15.4 GB | [archivo](https://huggingface.co/unsloth/Qwen3.6-35B-A3B-GGUF/resolve/main/Qwen3.6-35B-A3B-UD-Q3_K_S.gguf) |
| Gemma 4 26B UD-IQ4_XS | 13.6 GB | [archivo](https://huggingface.co/unsloth/gemma-4-26B-A4B-it-GGUF/resolve/main/gemma-4-26B-A4B-it-UD-IQ4_XS.gguf) |
| Qwen3.5 2B BF16 | 3.9 GB | [archivo](https://huggingface.co/unsloth/Qwen3.5-2B-MTP-GGUF/resolve/main/Qwen3.5-2B-BF16.gguf) |
| Qwen3.5 4B Q8 | 4.6 GB | [archivo](https://huggingface.co/unsloth/Qwen3.5-4B-MTP-GGUF/resolve/main/Qwen3.5-4B-Q8_0.gguf) |
| Qwen3.5 4B BF16 (sin MTP) | 8.4 GB | [archivo](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/resolve/main/Qwen3.5-4B-BF16.gguf) |
| Qwen3.5 9B Q8 | 9.8 GB | [archivo](https://huggingface.co/unsloth/Qwen3.5-9B-MTP-GGUF/resolve/main/Qwen3.5-9B-Q8_0.gguf) |

**La Q4 cambió de nombre:** se descarga como `...-UD-Q4_K_XL-...` y aquí se llama `...-Q4_K_XL-...`.
Renombra las dos partes o cambia la ruta en `comun.py` y en los comandos.

### Qué es cada archivo de Qwen 4

- **Parte `00001-of-00002`:** el modelo, ya con el MTP (adivina las siguientes palabras; si atina, ahorra tiempo).
- **Parte `00002-of-00002` (Unsloth):** la tabla n-gram comprimida que trae Unsloth. Con `--ple` no se usa,
  porque se carga la BF16.
- **Tabla n-gram BF16:** tabla de consulta que se queda en disco.
- **`mmproj`:** solo para imágenes. No se usó en las pruebas.

## Antes de correr: ajusta las rutas

Los scripts y los comandos usan **mis rutas**. Cámbialas por las tuyas:

| Qué | Ruta usada | Dónde se cambia |
|---|---|---|
| Este proyecto | `C:\AI\pruebas-qwen4` | `BASE` en `comun.py`, `comandos.py`, `estado.py`, `ver-log.ps1` |
| Modelos | `C:\AI\models` (n-gram en `ngram\`, Q4 en `Qwen4-35B-A3B\Q4_K_XL\`, Q3 en `Qwen4-35B-A3B\UD3.5-IQ3_XXS\`) | `MODELS` y `MODELOS` en `comun.py` |
| llama-server | `C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe` | `SERVER` en `comun.py` |
| Carpeta de trabajo del agente | `C:\AI\trabajo-agente` | `TRABAJO` en `comun.py` |
| Calificación | `C:\AI\calificacion` | `CIEGO` en `preparar.py` y `pagina.py` |

Lo más fácil es clonar el repo en `C:\AI\pruebas-qwen4`.

También ajusta según tu equipo `--moe-cache-mib`, `--n-cpu-moe`, `-ngl`, `-t` y `-c`: están afinados para 8 GB de VRAM.
`afinar.py` prueba varias configuraciones y elige la más rápida.

## Correr las pruebas

**Los comandos para levantar cada modelo, Claude Code a mano y los prompts están en
[`COMANDOS-MODELOS.md`](COMANDOS-MODELOS.md).**

Automático, desde la carpeta del proyecto:

```powershell
python afinar.py qwen36                    # busca la configuración más rápida
python correr.py qwen36 reto1-lluvia       # corre un reto
$env:CTX='131072'                          # para los retos de 128K
python afinar.py qwen36
python correr.py qwen36 reto3-hexagono
```

Los scripts solo usan la biblioteca estándar de Python.

Si repites las pruebas en esta copia, guarda antes `resultados` y `resultados-128k`: ya traen los míos.

## Qué hay en el repo

| Carpeta o archivo | Contenido |
|---|---|
| `resultados/`, `resultados-128k/` | Páginas creadas, métricas de cada prueba (`resultado.json`) y la página comparativa |
| `calificacion/` | Notas por criterio (`notas.json`) y criterios de cada reto |
| `mapa-ciego.json` | Qué letra correspondía a cada modelo |
| `prompts/` | Las instrucciones exactas |
| `afinado/`, `afinado-128k/` | Configuraciones probadas y su velocidad |
| `comun.py`, `correr.py`, `afinar.py`, `todo.py`, `lanzar.py`, `haiku.py` | Levantar modelos y correr pruebas |
| `ver.py`, `consola.py`, `ver-log.ps1`, `estado.py` | Ver el avance |
| `preparar.py`, `pagina.py`, `comandos.py` | Copias ciegas, página de resultados y lista de comandos |
| `plantilla-qwen35.jinja` | Plantilla de chat corregida para Qwen3.5 4B BF16 |

No se incluyen los pesos ni los registros del agente.
