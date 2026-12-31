"""Crea resultados\\index.html. Se puede relanzar: toma las notas que haya."""
import html, json, shutil, time
from comun import *

CIEGO = Path(r"C:\AI\calificacion")
NOMBRES = {
    "qwen4-q3-ista-daslab": "Qwen4 35B · Q3 ISTA-DASLab", "qwen4-q3-unsloth35": "Qwen4 35B · Q3 Unsloth v3.5",
    "qwen4-q4-unsloth": "Qwen4 35B · Q4 Unsloth", "qwen36": "Qwen3.6 35B · Q3", "gemma4": "Gemma 4 26B · IQ4",
    "qwen35-2b": "Qwen3.5 2B · BF16", "qwen35-4b-q8": "Qwen3.5 4B · Q8", "qwen35-4b": "Qwen3.5 4B · BF16",
    "qwen35-9b-q8": "Qwen3.5 9B · Q8", "haiku55": "Claude Haiku 5.5 (nube)",
}
RETOS_T = [(c, r, n) for c in (64, 128) for r, (n, _) in RETOS_POR_CTX[c * 1024].items()]
suf = lambda c: "" if c == 64 else f"-{c}k"
e = html.escape


def datos():
    notas = leer(CIEGO / "notas.json", {}) or {}
    mapa = leer(BASE / "mapa-ciego.json", {}) or {}
    por = {(v["modelo"], k.split("/")[0]): k for k, v in mapa.items()}
    avisos = leer(BASE / "notas-reintentos.json", [])
    filas = []
    for ctx, reto, nombre in RETOS_T:
        for m in NOMBRES:
            d = leer(BASE / f"resultados{suf(ctx)}" / reto / m / "resultado.json")
            if not d:
                continue
            base = f"{reto}/{m}/" if ctx == 64 else f"../resultados-128k/{reto}/{m}/"
            carpeta = BASE / f"resultados{suf(ctx)}" / reto / m
            clave = por.get((m, reto))
            cap = None
            if clave:
                origen = CIEGO / "capturas" / f"{clave}.png"
                if origen.exists():
                    cap = f"capturas/{reto}-{m}.png"
                    (BASE / "resultados" / "capturas").mkdir(exist_ok=True)
                    shutil.copy(origen, BASE / "resultados" / cap)
            nube = m == "haiku55"
            filas.append(dict(
                m=m, reto=reto, ctx=ctx, min=d["tiempo_total_s"] / 60, toks=d["tokens_escritos"],
                seg=d["segundos_escribiendo"], vel=d["velocidad_tok_s"],
                vram=None if nube else d["vram_max_mib"], gpu=None if nube else d["gpu_uso_promedio"],
                pagina=base + "index.html" if d["creo_index"] else None, bloquea=(m, reto) == ("qwen35-4b-q8", "reto3-hexagono"), captura=cap,
                versiones={str(n): base + f"index-{n}min.html" for n in (10, 20, 30)
                           if (carpeta / f"index-{n}min.html").exists()},
                nota=notas.get(clave) if clave else None,
                avisos=[a["nota"] for a in avisos if a["modelo"] == m and a["reto"] == reto and a["contexto"] == ctx]))
    return filas


def configuraciones_usadas():
    out = []
    for m, nombre in NOMBRES.items():
        if m == "haiku55":
            continue
        for ctx in (64, 128):
            d = leer(BASE / f"afinado{suf(ctx)}" / f"{m}.json")
            ruta = next((BASE / f"resultados{suf(ctx)}").glob(f"*/{m}/resultado.json"), None)
            if not d or not ruta:
                continue
            cfg = leer(ruta)["configuracion"]
            p = next(p for p in d["pruebas"] if p["config"] == cfg)
            out.append(dict(modelo=nombre, ctx=ctx, capas=p.get("capas_gpu"), lee=p["lectura_tok_s"],
                            escribe=p["escritura_tok_s"], mtp="sí" if "draft-mtp" in p["comando"] else "no"))
    return out


PLANTILLA = r"""<!doctype html><html lang="es"><meta charset="utf-8"><title>Resultados</title>
<style>
:root{--c:#33e6ff;--m:#ff3fd8;--v:#b06bff}
body{margin:0;background:#05040c;color:#eef;font:20px/1.45 system-ui,Segoe UI,sans-serif;padding:0 28px 60px}
h1{font-size:44px;color:var(--c);margin:28px 0 4px}h2{color:var(--m);font-size:32px;margin:44px 0 10px}
.barra{position:sticky;top:0;background:#05040cee;padding:12px 0;z-index:5;display:flex;flex-wrap:wrap;gap:8px;align-items:center}
button,a.b{background:#15122a;color:#eef;border:1px solid var(--v);border-radius:8px;padding:8px 14px;font:inherit;font-size:17px;cursor:pointer;text-decoration:none}
button.si{background:var(--v);color:#05040c}button.no{opacity:.35}
table{border-collapse:collapse;width:100%}th,td{border-bottom:1px solid #2a2550;padding:9px 12px;text-align:right}
th{color:var(--v);cursor:pointer}td:first-child,th:first-child{text-align:left}td.mejor{color:var(--c);font-weight:700}
.rej{display:grid;grid-template-columns:repeat(auto-fill,minmax(400px,1fr));gap:18px}
.tar{background:#0e0b1f;border:1px solid #2a2550;border-radius:12px;padding:12px}
.tar h3{margin:0 0 8px;font-size:21px;color:var(--c)}
.vista{aspect-ratio:16/9;background:#000;position:relative;overflow:hidden;border-radius:8px}
.vista img{width:100%;height:100%;object-fit:cover}
.vista iframe{width:1280px;height:720px;border:0;transform-origin:0 0;position:absolute;left:0;top:0}
.vacio{display:flex;align-items:center;justify-content:center;height:100%;color:#776}
.dato{color:#aab;font-size:17px;margin:8px 0}.nota{color:var(--m);font-size:15px}
.puntos div{display:flex;justify-content:space-between;font-size:16px;border-bottom:1px dotted #2a2550}
.total{font-size:30px;color:var(--c);font-weight:700}
body:not(.calif) .puntos,body:not(.calif) .cal{display:none}
pre{white-space:pre-wrap;background:#0e0b1f;padding:14px;border-radius:10px;font-size:16px}
</style>
<h1>Claude Code con modelos locales en una laptop</h1>
<div class="dato">RTX 4060 Laptop 8 GB · 31.7 GB de RAM · i7-13700HX · llama.cpp · un intento por reto</div>
<div class="barra"><button id="bcal">Mostrar calificación</button><span id="filtros"></span></div>
<div id="app"></div>
<script>
const D=__DATOS__;
const $=(t,a={},h='')=>{const x=document.createElement(t);Object.assign(x,a);x.innerHTML=h;return x};
const ver=new Set(Object.keys(D.nombres)),app=document.getElementById('app');
const n=(v,d=0)=>v==null?'sin dato':Number(v).toLocaleString('es-MX',{maximumFractionDigits:d,minimumFractionDigits:d});
const prom=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:null;
let orden=null;
document.getElementById('bcal').onclick=function(){const s=document.body.classList.toggle('calif');this.textContent=(s?'Ocultar':'Mostrar')+' calificación';tabla()};
for(const [m,nom] of Object.entries(D.nombres)){const b=$('button',{className:'si'},nom);b.onclick=()=>{ver.has(m)?ver.delete(m):ver.add(m);b.className=ver.has(m)?'si':'no';pintar()};filtros.append(b,' ')}
function resumen(){return [...ver].map(m=>{const f=D.filas.filter(x=>x.m===m),c=f.filter(x=>x.nota);
 return {m,cal:c.length===5?prom(c.map(x=>x.nota.total)):null,min:f.reduce((a,x)=>a+x.min,0),
 vel:m==='haiku55'?null:f.reduce((a,x)=>a+x.toks,0)/f.reduce((a,x)=>a+x.seg,0),
 vram:Math.max(...f.map(x=>x.vram||0))/1024||null,gpu:prom(f.filter(x=>x.gpu!=null).map(x=>x.gpu))}})}
function tabla(){const t=document.getElementById('general');if(!t)return;const cal=document.body.classList.contains('calif');
 const cols=[['cal','Calidad /100',1,1],['min','Tiempo total (min)',-1,0],['vel','Velocidad (tok/s)',1,1],['vram','VRAM máx. (GB)',-1,1],['gpu','Uso de GPU (%)',0,0]].filter(c=>cal||c[0]!=='cal');
 let r=resumen();if(orden){const s=cols.find(c=>c[0]===orden);if(s)r.sort((a,b)=>((b[orden]??-1e9)-(a[orden]??-1e9))*(s[2]||1))}
 const mejor={};for(const [k,,d] of cols){const v=r.map(x=>x[k]).filter(x=>x!=null);if(d&&v.length)mejor[k]=d>0?Math.max(...v):Math.min(...v)}
 t.innerHTML='<tr><th>Modelo</th>'+cols.map(c=>`<th data-k="${c[0]}">${c[1]}</th>`).join('')+'</tr>'+r.map(x=>`<tr><td>${D.nombres[x.m]}</td>`+cols.map(([k,,,d])=>`<td class="${x[k]!=null&&x[k]===mejor[k]?'mejor':''}">${n(x[k],d)}</td>`).join('')+'</tr>').join('');
 t.querySelectorAll('th[data-k]').forEach(h=>h.onclick=()=>{orden=h.dataset.k;tabla()})}
function escala(v){const f=v.querySelector('iframe');if(f)f.style.transform=`scale(${v.clientWidth/1280})`}
function correr(v,url){v.innerHTML='';v.append($('iframe',{src:url}));escala(v)}
function pintar(){app.innerHTML='<h2>Tabla general</h2><table id="general"></table><div class="dato">Haiku 5.5 corre en la nube: su velocidad y su uso de GPU no se comparan.</div>';tabla();
 for(const [ctx,reto,nombre] of D.retos){app.append($('h2',{},`${nombre} <small class="dato">contexto ${ctx}K</small>`));
  app.append($('details',{},`<summary>Ver la instrucción</summary><pre>${D.prompts[reto].replace(/</g,'&lt;')}</pre>`));
  const rej=$('div',{className:'rej'}),bt=$('button',{},'▶ Ver todas funcionando'),p=$('p');p.append(bt);app.append(p,rej);
  let on=false;const vivas=[];
  bt.onclick=()=>{on=!on;bt.textContent=on?'■ Detener':'▶ Ver todas funcionando';vivas.forEach(([v,url,quieta])=>on?correr(v,url):v.innerHTML=quieta)};
  for(const x of D.filas.filter(x=>x.reto===reto&&x.ctx===ctx&&ver.has(x.m))){
   const t=$('div',{className:'tar'},`<h3>${D.nombres[x.m]}</h3>`),v=$('div',{className:'vista'});
   const quieta=x.captura?`<img src="${x.captura}" loading="lazy">`:'<div class="vacio">pulsa ▶ para verla</div>';v.innerHTML=quieta;t.append(v);
   if(x.bloquea)t.append($('div',{className:'nota'},'⚠ Esta página congela el navegador: no se abre aquí.'));
   else if(x.pagina){vivas.push([v,x.pagina,quieta]);const d=$('p'),b=$('button',{},'▶ Probar');b.onclick=()=>correr(v,x.pagina);
    d.append(b,' ',$('a',{className:'b',href:x.pagina,target:'_blank'},'⛶ Pantalla completa'));
    for(const [m,u] of Object.entries(x.versiones))d.append(' ',$('a',{className:'b',href:u,target:'_blank'},`min ${m}`));t.append(d)}
   t.append($('div',{className:'dato'},`⏱ ${n(x.min)} min · ${x.m==='haiku55'?'nube':n(x.vel,1)+' tok/s'} · ${n(x.toks)} tokens`));
   for(const a of x.avisos)t.append($('div',{className:'nota'},'↻ '+a));
   if(x.nota){const c=x.nota,inter=Object.entries(c.intermedias||{}).map(([k,v])=>`${k}: ${v.total}`).join(' · ');
    t.append($('div',{className:'puntos'},`<div class="total">${c.total} / 100</div>`+D.criterios[reto].map((k,i)=>`<div><span>${k}</span><b>${c.puntos[i]}</b></div>`).join('')+(inter?`<p class="dato">Versiones intermedias → ${inter}</p>`:'')+`<p>${c.comentario.replace(/</g,'&lt;')}</p>`))}
   else t.append($('div',{className:'cal dato'},'Calificación: pendiente'));
   rej.append(t)}}
 app.append($('h2',{},'Configuración usada por cada modelo'),$('table',{},'<tr><th>Modelo</th><th>Contexto</th><th>Capas en GPU</th><th>MTP</th><th>Lee tok/s</th><th>Escribe tok/s</th></tr>'+D.config.map(c=>`<tr><td>${c.modelo}</td><td>${c.ctx}K</td><td>${c.capas||'sin dato'}</td><td>${c.mtp}</td><td>${n(c.lee)}</td><td>${n(c.escribe,1)}</td></tr>`).join('')),
  $('p',{className:'dato'},'La calidad la calificó Claude a ciegas: vio las páginas con letras al azar, sin saber qué modelo las hizo. Es la opinión de una IA.'))}
addEventListener('resize',()=>document.querySelectorAll('.vista').forEach(escala));
pintar();
</script></html>"""


def generar():
    crit = {r: leer(CIEGO / r / "criterios.json") for _, r, _ in RETOS_T}
    d = dict(nombres=NOMBRES, filas=datos(), retos=RETOS_T, criterios=crit, config=configuraciones_usadas(),
             prompts={r: (BASE / "prompts" / f"{r}.txt").read_text("utf-8").strip() for _, r, _ in RETOS_T})
    salida = BASE / "resultados" / "index.html"
    salida.write_text(PLANTILLA.replace("__DATOS__", json.dumps(d, ensure_ascii=False).replace("</", "<\\/")), "utf-8")
    print(salida, len(d["filas"]), "filas,", sum(bool(x["nota"]) for x in d["filas"]), "calificadas")
    for m in NOMBRES:
        f = [x for x in d["filas"] if x["m"] == m]
        c = [x["nota"]["total"] for x in f if x["nota"]]
        v = "nube" if m == "haiku55" else f"{sum(x['toks'] for x in f) / sum(x['seg'] for x in f):.1f}"
        print(f"{m}: {len(f)} pruebas, {sum(x['min'] for x in f):.0f} min, {v} tok/s" +
              (f", calidad {sum(c) / len(c):.1f} ({len(c)})" if c else ""))


if __name__ == "__main__":
    generar()
