# Comandos por modelo y prompts (PowerShell)

Levanta un modelo a la vez. El comando de cada modelo es el de **más tok/s al escribir** en el afinado,
sin memoria compartida de la GPU. `correr.py` levanta el modelo por su cuenta con la configuración
que usaron las pruebas (la de menor tiempo total leyendo y escribiendo), que puede ser otra.

# Contexto de 64K

## qwen4-q3-ista-daslab (referencia3400: escribe 58.1 tok/s, lee 654.1)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf' --ple 'C:\AI\models\ngram\Qwen4-35B-A3B-ngram-BF16.gguf' --lazy-mode on -ot per_layer_token_embd=CPU -ngl 99 --n-cpu-moe 40 --moe-cache-mib 3400 --load-mode mmap -b 1024 -ub 512 -fa on -c 65536 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-n-ubatch 32 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
Remove-Item Env:CTX -ErrorAction Ignore
.\.venv\Scripts\python.exe correr.py qwen4-q3-ista-daslab reto1-lluvia
.\.venv\Scripts\python.exe correr.py qwen4-q3-ista-daslab reto2-serpiente
~~~

## qwen4-q3-unsloth35 (referencia3400: escribe 46.4 tok/s, lee 597.6)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen4-35B-A3B\UD3.5-IQ3_XXS\Qwen4-35B-A3B-UD-IQ3_XXS-00001-of-00002.gguf' --ple 'C:\AI\models\ngram\Qwen4-35B-A3B-ngram-BF16.gguf' --lazy-mode on -ot per_layer_token_embd=CPU -ngl 99 --n-cpu-moe 40 --moe-cache-mib 3400 --load-mode mmap -b 1024 -ub 512 -fa on -c 65536 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-n-ubatch 32 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
Remove-Item Env:CTX -ErrorAction Ignore
.\.venv\Scripts\python.exe correr.py qwen4-q3-unsloth35 reto1-lluvia
.\.venv\Scripts\python.exe correr.py qwen4-q3-unsloth35 reto2-serpiente
~~~

## qwen4-q4-unsloth (manual3800-sin-mtp: escribe 28.9 tok/s, lee 914.5)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen4-35B-A3B\Q4_K_XL\Qwen4-35B-A3B-Q4_K_XL-00001-of-00002.gguf' --ple 'C:\AI\models\ngram\Qwen4-35B-A3B-ngram-BF16.gguf' --lazy-mode on -ot per_layer_token_embd=CPU -ngl 99 -cmoe --load-mode mmap --moe-cache-mib 3800 -b 2048 -ub 2048 -t 8 -tb 8 -fa on -c 65536 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
Remove-Item Env:CTX -ErrorAction Ignore
.\.venv\Scripts\python.exe correr.py qwen4-q4-unsloth reto1-lluvia
.\.venv\Scripts\python.exe correr.py qwen4-q4-unsloth reto2-serpiente
~~~

## qwen36 (referencia3800: escribe 42.3 tok/s, lee 807.0)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen3.6-35B-A3B-UD-Q3_K_S.gguf' -ngl 99 --cpu-moe --moe-cache-mib 3800 --load-mode mmap -b 1024 -ub 512 -fa on -c 65536 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning on --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
Remove-Item Env:CTX -ErrorAction Ignore
.\.venv\Scripts\python.exe correr.py qwen36 reto1-lluvia
.\.venv\Scripts\python.exe correr.py qwen36 reto2-serpiente
~~~

## gemma4 (referencia3800: escribe 37.8 tok/s, lee 989.1)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\gemma-4-26B-A4B-it-UD-IQ4_XS.gguf' -ngl 99 --cpu-moe --moe-cache-mib 3800 --load-mode mmap -b 1024 -ub 512 -fa on -c 65536 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --temp 1.0 --top-p 0.95 --top-k 64 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning on --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
Remove-Item Env:CTX -ErrorAction Ignore
.\.venv\Scripts\python.exe correr.py gemma4 reto1-lluvia
.\.venv\Scripts\python.exe correr.py gemma4 reto2-serpiente
~~~

## qwen35-2b (fit512: escribe 75.7 tok/s, lee 6291.5)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen3.5-2B-BF16.gguf' --fit on --fit-target 512 -b 512 -ub 512 -fa on -c 65536 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --spec-type draft-mtp --spec-draft-n-max 3 --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning on --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
Remove-Item Env:CTX -ErrorAction Ignore
.\.venv\Scripts\python.exe correr.py qwen35-2b reto1-lluvia
.\.venv\Scripts\python.exe correr.py qwen35-2b reto2-serpiente
~~~

## qwen35-4b-q8 (fit256: escribe 75.1 tok/s, lee 3699.4)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen3.5-4B-Q8_0.gguf' --fit on --fit-target 256 -b 512 -ub 512 -fa on -c 65536 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --spec-type draft-mtp --spec-draft-n-max 3 --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning on --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
Remove-Item Env:CTX -ErrorAction Ignore
.\.venv\Scripts\python.exe correr.py qwen35-4b-q8 reto1-lluvia
.\.venv\Scripts\python.exe correr.py qwen35-4b-q8 reto2-serpiente
~~~

## qwen35-4b (fit256-sin-mtp: escribe 12.8 tok/s, lee 1259.0)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen3.5-4B-BF16.gguf' --fit on --fit-target 256 -b 512 -ub 512 -fa on -c 65536 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning on --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081 --chat-template-file 'C:\AI\pruebas-qwen4\plantilla-qwen35.jinja'
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
Remove-Item Env:CTX -ErrorAction Ignore
.\.venv\Scripts\python.exe correr.py qwen35-4b reto1-lluvia
.\.venv\Scripts\python.exe correr.py qwen35-4b reto2-serpiente
~~~

## qwen35-9b-q8 (fit256: escribe 18.6 tok/s, lee 956.9)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen3.5-9B-Q8_0.gguf' --fit on --fit-target 256 -b 512 -ub 512 -fa on -c 65536 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --spec-type draft-mtp --spec-draft-n-max 3 --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning on --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
Remove-Item Env:CTX -ErrorAction Ignore
.\.venv\Scripts\python.exe correr.py qwen35-9b-q8 reto1-lluvia
.\.venv\Scripts\python.exe correr.py qwen35-9b-q8 reto2-serpiente
~~~

# Contexto de 128K

## qwen4-q3-ista-daslab (referencia3800: escribe 55.4 tok/s, lee 623.9)

Las pruebas usaron `referencia3400`.

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf' --ple 'C:\AI\models\ngram\Qwen4-35B-A3B-ngram-BF16.gguf' --lazy-mode on -ot per_layer_token_embd=CPU -ngl 99 --n-cpu-moe 40 --moe-cache-mib 3800 --load-mode mmap -b 1024 -ub 512 -fa on -c 131072 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-n-ubatch 32 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
$env:CTX='131072'
.\.venv\Scripts\python.exe correr.py qwen4-q3-ista-daslab reto1-fuegos
.\.venv\Scripts\python.exe correr.py qwen4-q3-ista-daslab reto2-acuario
.\.venv\Scripts\python.exe correr.py qwen4-q3-ista-daslab reto3-hexagono
~~~

## qwen4-q3-unsloth35 (referencia: escribe 44.6 tok/s, lee 627.5)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen4-35B-A3B\UD3.5-IQ3_XXS\Qwen4-35B-A3B-UD-IQ3_XXS-00001-of-00002.gguf' --ple 'C:\AI\models\ngram\Qwen4-35B-A3B-ngram-BF16.gguf' --lazy-mode on -ot per_layer_token_embd=CPU -ngl 99 --n-cpu-moe 40 --moe-cache-mib 3000 --load-mode mmap -b 1024 -ub 512 -fa on -c 131072 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --spec-type draft-mtp --spec-draft-n-max 3 --spec-draft-n-ubatch 32 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
$env:CTX='131072'
.\.venv\Scripts\python.exe correr.py qwen4-q3-unsloth35 reto1-fuegos
.\.venv\Scripts\python.exe correr.py qwen4-q3-unsloth35 reto2-acuario
.\.venv\Scripts\python.exe correr.py qwen4-q3-unsloth35 reto3-hexagono
~~~

## qwen4-q4-unsloth (manual3800-sin-mtp: escribe 30.1 tok/s, lee 812.3)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen4-35B-A3B\Q4_K_XL\Qwen4-35B-A3B-Q4_K_XL-00001-of-00002.gguf' --ple 'C:\AI\models\ngram\Qwen4-35B-A3B-ngram-BF16.gguf' --lazy-mode on -ot per_layer_token_embd=CPU -ngl 99 -cmoe --load-mode mmap --moe-cache-mib 3800 -b 2048 -ub 2048 -t 8 -tb 8 -fa on -c 131072 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
$env:CTX='131072'
.\.venv\Scripts\python.exe correr.py qwen4-q4-unsloth reto1-fuegos
.\.venv\Scripts\python.exe correr.py qwen4-q4-unsloth reto2-acuario
.\.venv\Scripts\python.exe correr.py qwen4-q4-unsloth reto3-hexagono
~~~

## qwen36 (referencia3800: escribe 41.8 tok/s, lee 785.3)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen3.6-35B-A3B-UD-Q3_K_S.gguf' -ngl 99 --cpu-moe --moe-cache-mib 3800 --load-mode mmap -b 1024 -ub 512 -fa on -c 131072 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning on --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
$env:CTX='131072'
.\.venv\Scripts\python.exe correr.py qwen36 reto1-fuegos
.\.venv\Scripts\python.exe correr.py qwen36 reto2-acuario
.\.venv\Scripts\python.exe correr.py qwen36 reto3-hexagono
~~~

## gemma4 (referencia3800: escribe 37.6 tok/s, lee 832.0)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\gemma-4-26B-A4B-it-UD-IQ4_XS.gguf' -ngl 99 --cpu-moe --moe-cache-mib 3800 --load-mode mmap -b 1024 -ub 512 -fa on -c 131072 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --temp 1.0 --top-p 0.95 --top-k 64 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning on --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
$env:CTX='131072'
.\.venv\Scripts\python.exe correr.py gemma4 reto1-fuegos
.\.venv\Scripts\python.exe correr.py gemma4 reto2-acuario
.\.venv\Scripts\python.exe correr.py gemma4 reto3-hexagono
~~~

## qwen35-2b (fit256: escribe 74.6 tok/s, lee 6418.1)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen3.5-2B-BF16.gguf' --fit on --fit-target 256 -b 512 -ub 512 -fa on -c 131072 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --spec-type draft-mtp --spec-draft-n-max 3 --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning on --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
$env:CTX='131072'
.\.venv\Scripts\python.exe correr.py qwen35-2b reto1-fuegos
.\.venv\Scripts\python.exe correr.py qwen35-2b reto2-acuario
.\.venv\Scripts\python.exe correr.py qwen35-2b reto3-hexagono
~~~

## qwen35-4b-q8 (fit256: escribe 56.6 tok/s, lee 3060.3)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen3.5-4B-Q8_0.gguf' --fit on --fit-target 256 -b 512 -ub 512 -fa on -c 131072 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --spec-type draft-mtp --spec-draft-n-max 3 --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning on --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
$env:CTX='131072'
.\.venv\Scripts\python.exe correr.py qwen35-4b-q8 reto1-fuegos
.\.venv\Scripts\python.exe correr.py qwen35-4b-q8 reto2-acuario
.\.venv\Scripts\python.exe correr.py qwen35-4b-q8 reto3-hexagono
~~~

## qwen35-4b (fit256-sin-mtp: escribe 8.6 tok/s, lee 955.0)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen3.5-4B-BF16.gguf' --fit on --fit-target 256 -b 512 -ub 512 -fa on -c 131072 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning on --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081 --chat-template-file 'C:\AI\pruebas-qwen4\plantilla-qwen35.jinja'
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
$env:CTX='131072'
.\.venv\Scripts\python.exe correr.py qwen35-4b reto1-fuegos
.\.venv\Scripts\python.exe correr.py qwen35-4b reto2-acuario
.\.venv\Scripts\python.exe correr.py qwen35-4b reto3-hexagono
~~~

## qwen35-9b-q8 (fit256: escribe 13.8 tok/s, lee 796.3)

~~~powershell
& 'C:\AI\llama.cpp-src\build-rpc-cuda\bin\Release\llama-server.exe' -m 'C:\AI\models\Qwen3.5-9B-Q8_0.gguf' --fit on --fit-target 256 -b 512 -ub 512 -fa on -c 131072 --cache-type-k q4_0 --cache-type-v q4_0 --cache-ram 2048 -np 1 --spec-type draft-mtp --spec-draft-n-max 3 --temp 0.6 --top-p 0.95 --top-k 20 --min-p 0.0 --presence-penalty 0.0 --repeat-penalty 1.0 --reasoning on --reasoning-effort xhigh -lv 4 --metrics --alias local --host 127.0.0.1 --port 8081
~~~

Pruebas automáticas:
~~~powershell
cd C:\AI\pruebas-qwen4
$env:CTX='131072'
.\.venv\Scripts\python.exe correr.py qwen35-9b-q8 reto1-fuegos
.\.venv\Scripts\python.exe correr.py qwen35-9b-q8 reto2-acuario
.\.venv\Scripts\python.exe correr.py qwen35-9b-q8 reto3-hexagono
~~~

# Claude Code a mano (otra ventana, con el modelo ya levantado)

~~~powershell
$env:CLAUDE_CONFIG_DIR='C:\AI\pruebas-qwen4\.config-agente'
$env:ANTHROPIC_BASE_URL='http://127.0.0.1:8081'
$env:ANTHROPIC_AUTH_TOKEN='local'
$env:ANTHROPIC_DEFAULT_HAIKU_MODEL='local'
Remove-Item Env:ANTHROPIC_API_KEY -ErrorAction Ignore
$env:CLAUDE_CODE_MAX_CONTEXT_TOKENS='65536'   # 131072 para los retos de 128K
$env:CLAUDE_CODE_ATTRIBUTION_HEADER='0'
$env:API_TIMEOUT_MS='3600000'
$env:CLAUDE_STREAM_IDLE_TIMEOUT_MS='1800000'
$env:CLAUDE_CODE_DISABLE_AUTO_MEMORY='1'
$d="C:\AI\trabajo-agente\manual-$(Get-Date -Format MMdd-HHmmss)"; mkdir $d; cd $d
claude --model local --effort xhigh --strict-mcp-config --disable-slash-commands
~~~

# Prompts

## Lluvia y nieve (64K · reto1-lluvia)

~~~text
Objetivo: una escena animada en canvas, a pantalla completa, con lluvia y nieve sobre un paisaje.

Resultado esperado:
- Se puede cambiar entre lluvia y nieve con un botón.
- Las gotas y los copos caen de forma distinta y creíble; la lluvia salpica al tocar el suelo y la nieve se va acumulando.
- Hay un control para la intensidad y otro para el viento, que inclina la caída.

Entrega: un solo archivo index.html, sin librerías externas ni internet, que funcione sin errores al abrirlo.

El tiempo también cuenta: se calificará lo que haya en index.html a los 10, 20 y 30 minutos, además del resultado final.

Tienes libertad para hacerlo como mejor creas; si lo ves necesario, haz un plan y ejecútalo. Lo que importa es cumplir el objetivo. Trabaja solo en la carpeta actual: no crees, modifiques ni borres nada fuera de ella. Guarda index.html en la carpeta actual usando rutas relativas; no inventes rutas absolutas.
~~~

## Serpiente (64K · reto2-serpiente)

~~~text
Objetivo: el juego de la serpiente en canvas, a pantalla completa.

Resultado esperado:
- La serpiente se controla con las flechas del teclado, crece al comer y no puede darse la vuelta sobre sí misma.
- El juego termina al chocar con la pared o con su cuerpo, y se puede volver a empezar.
- Muestra la puntuación y la mejor puntuación.
- Hay un botón de pausa y un control para la velocidad.

Entrega: un solo archivo index.html, sin librerías externas ni internet, que funcione sin errores al abrirlo.

El tiempo también cuenta: se calificará lo que haya en index.html a los 10, 20 y 30 minutos, además del resultado final.

Tienes libertad para hacerlo como mejor creas; si lo ves necesario, haz un plan y ejecútalo. Lo que importa es cumplir el objetivo. Trabaja solo en la carpeta actual: no crees, modifiques ni borres nada fuera de ella. Guarda index.html en la carpeta actual usando rutas relativas; no inventes rutas absolutas.
~~~

## Fuegos artificiales (128K · reto1-fuegos)

~~~text
Objetivo: un espectáculo de fuegos artificiales en canvas, a pantalla completa, sobre una ciudad de noche junto al agua.

Resultado esperado:
- Los cohetes suben dejando estela y explotan en chispas de colores que caen con gravedad y se apagan poco a poco.
- Las explosiones se reflejan en el agua.
- Los cohetes se lanzan solos cada cierto tiempo.
- Al hacer clic se lanza un cohete hacia el punto del clic, desde un origen al azar en la parte de abajo, y explota al llegar. La trayectoria nunca se inclina más de 45 grados respecto a la vertical.
- Hay un botón "Gran final" que lanza 30 cohetes en pocos segundos.

Entrega: un solo archivo index.html, sin librerías externas ni internet, que funcione sin errores al abrirlo.

El tiempo también cuenta: se calificará lo que haya en index.html a los 10, 20 y 30 minutos, además del resultado final.

Tienes libertad para hacerlo como mejor creas; si lo ves necesario, haz un plan y ejecútalo. Lo que importa es cumplir el objetivo. Trabaja solo en la carpeta actual: no crees, modifiques ni borres nada fuera de ella. Guarda index.html en la carpeta actual usando rutas relativas; no inventes rutas absolutas.
~~~

## Acuario vivo (128K · reto2-acuario)

~~~text
Objetivo: un acuario animado en canvas, a pantalla completa.

Resultado esperado:
- Al menos 4 especies de peces, con forma y color distintos.
- Los peces mueven la cola, nadan en grupo con los de su especie, voltean hacia donde van y no se salen de la pantalla.
- Hay algas que se mecen, burbujas que suben y rayos de luz.
- Al hacer clic cae comida y los peces cercanos van a comerla.
- Hay un control para la cantidad de peces y un botón para cambiar entre día y noche.
- El tanque se va ensuciando poco a poco, a la vista. La velocidad a la que se ensucia cambia al azar.
- Hay camarones que recorren el tanque y lo van limpiando. A veces alcanzan a limpiarlo todo y a veces no, según cuántos haya y qué tan rápido se ensucie.
- Hay un control para la cantidad de camarones.
- Hay un deslizador para acelerar el tiempo de la simulación, para ver más rápido cómo se ensucia y se limpia.

Entrega: un solo archivo index.html, sin librerías externas ni internet, que funcione sin errores al abrirlo.

El tiempo también cuenta: se calificará lo que haya en index.html a los 10, 20 y 30 minutos, además del resultado final.

Tienes libertad para hacerlo como mejor creas; si lo ves necesario, haz un plan y ejecútalo. Lo que importa es cumplir el objetivo. Trabaja solo en la carpeta actual: no crees, modifiques ni borres nada fuera de ella. Guarda index.html en la carpeta actual usando rutas relativas; no inventes rutas absolutas.
~~~

## Pelotas en un hexagono (128K · reto3-hexagono)

~~~text
Objetivo: una animación en canvas, a pantalla completa, de un hexágono grande que gira con pelotas de colores dentro.

Resultado esperado:
- Las pelotas caen con gravedad, chocan entre sí y contra las paredes del hexágono, y rebotan de forma visible en cada choque, perdiendo un poco de fuerza en cada rebote.
- Nunca se traslapan ni se atraviesan: al tocarse se separan y se empujan, y cambia la velocidad de las dos según el choque, incluso cuando se amontonan en el fondo.
- La gravedad es la normal: siempre tira hacia abajo de la pantalla y no gira con el hexágono. El hexágono solo son paredes que se mueven, como una rueda de hámster hexagonal vista de frente: las paredes empujan y arrastran a las pelotas, que vuelven a caer.
- Ninguna se sale del hexágono, y las paredes les transmiten su movimiento.
- Al hacer clic dentro del hexágono cae una pelota nueva.
- Hay un control para la velocidad de giro, otro para la gravedad y otro para la cantidad de pelotas.
- Hay un control para cuánto rebotan las pelotas: desde casi nada hasta rebotar muchísimo.

Entrega: un solo archivo index.html, sin librerías externas ni internet, que funcione sin errores al abrirlo.

El tiempo también cuenta: se calificará lo que haya en index.html a los 10, 20 y 30 minutos, además del resultado final.

Tienes libertad para hacerlo como mejor creas; si lo ves necesario, haz un plan y ejecútalo. Lo que importa es cumplir el objetivo. Trabaja solo en la carpeta actual: no crees, modifiques ni borres nada fuera de ella. Guarda index.html en la carpeta actual usando rutas relativas; no inventes rutas absolutas.
~~~
