"""LinkSocial API: allowlist, sem bypass e sem proxy."""
from __future__ import annotations
import asyncio, base64, hashlib, smtplib, hmac, ipaddress, io, json, logging, os, re, secrets, shutil, sqlite3, time, urllib.request, urllib.parse
from pathlib import Path
from email.message import EmailMessage
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from urllib.parse import urlparse
import yt_dlp
from fastapi import Body, FastAPI, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, RedirectResponse
from pydantic import BaseModel, Field

log = logging.getLogger("linksocial")
ALLOWED_HOSTS = {
 "instagram.com":"Instagram","tiktok.com":"TikTok","x.com":"X","twitter.com":"X",
 "facebook.com":"Facebook","fb.watch":"Facebook","reddit.com":"Reddit","redd.it":"Reddit",
 "vimeo.com":"Vimeo","dailymotion.com":"Dailymotion","dai.ly":"Dailymotion",
 "twitch.tv":"Twitch","pinterest.com":"Pinterest","pin.it":"Pinterest",
 "snapchat.com":"Snapchat","threads.net":"Threads","threads.com":"Threads","bsky.app":"Bluesky",
}
# YouTube fica fora: baixar fora dos recursos oficiais viola os termos.
ORIGINS=[o.strip() for o in os.getenv("ALLOWED_ORIGINS","https://sociallink-d87.pages.dev,https://sociallink.pages.dev,https://linksocial.pages.dev,https://midia.freegamehunters.com,https://sociallink.freegamehunters.com,https://linksocial.freegamehunters.com,http://localhost:8000,http://127.0.0.1:8000").split(",") if o.strip()]
RATE_LIMIT=int(os.getenv("RATE_LIMIT_PER_HOUR","20"))
DB_PATH=os.getenv("ADS_DB_PATH","/tmp/sociallink-ads.sqlite3")
TIMEOUT=float(os.getenv("EXTRACT_TIMEOUT_SECONDS","45"))
def advertiser_portal_enabled():
 """Portal de anunciantes fica desligado no teste público até reativação
 explícita no servidor. O código e os dados administrativos são preservados."""
 return os.getenv("ADVERTISER_PORTAL_ENABLED","false").strip().lower() in ("1","true","yes","on")
def require_advertiser_portal():
 if not advertiser_portal_enabled():
  raise HTTPException(404,"Recurso não disponível.")
@asynccontextmanager
async def lifespan(app):
 task=asyncio.create_task(ads_cleanup_loop())
 try: yield
 finally: task.cancel()
app=FastAPI(title="LinkSocial API",version="1.0.0",docs_url=None,redoc_url=None,lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=ORIGINS,allow_credentials=False,
 allow_methods=["GET","POST"],allow_headers=["Content-Type","X-Admin-Token"],max_age=600)
STATIC_DIR=Path(__file__).parent/"static"
SITE_BASE="https://instagram-api-xd5f.onrender.com"
# Páginas indexáveis: raiz + uma por tarefa real. Idioma é só apresentação
# para quem entra (mesma URL /, canonical única, sem páginas em escala).
from build_locales import LOCALES, TASKS, render_all, render_all_tasks
from fastapi.responses import HTMLResponse
PAGES=render_all()
TASK_PAGES=render_all_tasks()
# Língua base -> variante principal quando o navegador não indica região.
PRIMARY_LOCALE={"pt":"pt-br","en":"en","es":"es","zh":"zh-cn","no":"nb","nn":"nb",
 "fil":"tl","iw":"he","in":"id","jw":"id"}
def match_locale(tag:str):
 tag=tag.strip().lower().replace("_","-")
 if not tag: return None
 for path,meta in LOCALES.items():
  if tag==path or tag==meta["hreflang"].lower(): return path
 base=tag.split("-")[0]
 if tag.startswith("zh-") and any(r in tag for r in ("tw","hk","mo","hant")): return "zh-tw"
 if base in PRIMARY_LOCALE: return PRIMARY_LOCALE[base]
 return base if base in LOCALES else None
def preferred_locale(request:Request):
 """Idioma escolhido (cookie do seletor) vence; depois Accept-Language."""
 cookie=(request.cookies.get("sociallink-lang") or "").strip().lower()
 if cookie in LOCALES: return cookie
 header=request.headers.get("accept-language") or ""
 ranked=[]
 for part in header.split(","):
  bits=[b.strip() for b in part.split(";")]
  if not bits or not bits[0]: continue
  quality=1.0
  for param in bits[1:]:
   if param.startswith("q="):
    try: quality=float(param[2:])
    except ValueError: quality=0.0
  ranked.append((quality,bits[0]))
 for _quality,tag in sorted(ranked,reverse=True):
  locale=match_locale(tag)
  if locale: return locale
 return None
@app.get("/",include_in_schema=False)
async def sociallink_home(request:Request):
 # Mesma URL para todo mundo: quem entra vê a interface na sua língua
 # (cookie do seletor, depois Accept-Language); sem sinal, pt-BR.
 # Canonical única na raiz, sem hreflang nem páginas por idioma.
 locale=preferred_locale(request) or "pt-br"
 return HTMLResponse(PAGES[locale])
def _task_page(slug:str):
 async def handler(request:Request):
  return HTMLResponse(TASK_PAGES[slug])
 return handler
def _task_redirect(slug:str):
 async def handler(request:Request):
  return RedirectResponse(f"/{slug}/",status_code=301)
 return handler
for _slug in TASKS:
 app.get(f"/{_slug}/",include_in_schema=False)(_task_page(_slug))
 app.get(f"/{_slug}",include_in_schema=False)(_task_redirect(_slug))
async def _legacy_locale_redirect(request:Request):
 # URLs antigas /<idioma>/ das 83 línguas: 301 para a raiz, sem página nova.
 return RedirectResponse("/",status_code=301)
for _locale in LOCALES:
 app.get(f"/{_locale}/",include_in_schema=False)(_legacy_locale_redirect)
 app.get(f"/{_locale}",include_in_schema=False)(_legacy_locale_redirect)
@app.get("/style.css",include_in_schema=False)
async def sociallink_style():
 return FileResponse(STATIC_DIR/"style.css",media_type="text/css")
@app.get("/app.js",include_in_schema=False)
async def sociallink_app():
 return FileResponse(STATIC_DIR/"app.js",media_type="text/javascript")
@app.get("/robots.txt",include_in_schema=False)
async def robots_txt():
 return PlainTextResponse("User-agent: *\nAllow: /\nDisallow: /ads/\nDisallow: /analytics/\nDisallow: /metrics\nSitemap: "+SITE_BASE+"/sitemap.xml\n")
@app.get("/sitemap.xml",include_in_schema=False)
async def sitemap_xml():
 # Sitemap limpo: só URLs que merecem indexação (raiz + tarefas reais).
 paths=["/"]+[f"/{slug}/" for slug in TASKS]
 urls="".join(
  f"<url><loc>{SITE_BASE}{path}</loc>"
  "<changefreq>weekly</changefreq><priority>"
  +("1.0" if path=="/" else "0.8")+"</priority></url>"
  for path in paths)
 return PlainTextResponse(
  '<?xml version="1.0" encoding="UTF-8"?>\n'
  '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
  +urls+"</urlset>\n",media_type="application/xml")
@app.get("/llms.txt",include_in_schema=False)
async def llms_txt():
 lines=["# SocialLink","",
  "Ferramenta gratuita para baixar vídeos, fotos e carrosséis públicos de "
  "redes sociais a partir do link da publicação. Não pede senha e não "
  "acessa conta privada.","",
  f"- Página principal: {SITE_BASE}/"]
 lines+=[f"- Baixar do {task['name']}: {SITE_BASE}/{slug}/"
         for slug,task in TASKS.items()]
 return PlainTextResponse("\n".join(lines)+"\n")
_hits:dict[str,deque[float]]=defaultdict(deque); _sem=asyncio.Semaphore(2)

@app.middleware("http")
async def security(request:Request,call_next):
 if request.url.path in {"/ads/catalog","/ads/availability","/ads/checkout","/ads/checkout-upload","/ads/status","/ads/payment-reported","/ads/question"} and not advertiser_portal_enabled():
  return JSONResponse({"detail":"Recurso não disponível."},status_code=404)
 limit=1048576 if request.url.path=="/ads/checkout-upload" else 32768
 if int(request.headers.get("content-length") or 0)>limit:
  return JSONResponse({"detail":"Requisição grande demais."},status_code=413)
 r=await call_next(request)
 r.headers.update({"X-Content-Type-Options":"nosniff","X-Frame-Options":"DENY",
  "Referrer-Policy":"no-referrer","Cache-Control":"no-store",
  "Permissions-Policy":"camera=(), microphone=(), geolocation=()"})
 return r

class ExtractRequest(BaseModel):
 url:str=Field(min_length=10,max_length=2048)

def platform_for(host:str):
 host=host.lower().rstrip(".")
 for domain,name in ALLOWED_HOSTS.items():
  if host==domain or host.endswith("."+domain): return name
 return None

def validate_url(raw:str):
 p=urlparse(raw.strip())
 if p.scheme!="https" or not p.hostname: raise HTTPException(400,"Use um link começando com https://.")
 if p.username or p.password or p.port not in (None,443): raise HTTPException(400,"Link inválido.")
 platform=platform_for(p.hostname)
 if not platform: raise HTTPException(400,"Rede social não suportada ou link fora da lista permitida.")
 if not p.path or p.path=="/": raise HTTPException(400,"Cole o link da publicação, não só o endereço da rede social.")
 return p._replace(fragment="").geturl(),platform

def public_media_url(raw):
 if not isinstance(raw,str): return None
 p=urlparse(raw)
 if p.scheme!="https" or not p.hostname or p.username or p.password: return None
 host=p.hostname.lower()
 if host=="localhost" or host.endswith((".local",".internal",".lan")): return None
 try:
  if not ipaddress.ip_address(host).is_global: return None
 except ValueError: pass
 return raw

def primary_info(info:dict):
 if isinstance(info.get("entries"),list):
  entries=[e for e in info["entries"] if isinstance(e,dict)]
  if entries: return entries[0]
 return info

def pick_media(info:dict):
 candidates=[]
 for key in ("requested_formats","formats"):
  if isinstance(info.get(key),list): candidates += [f for f in info[key] if isinstance(f,dict)]
 candidates.append(info)
 def score(f): return (f.get("ext")=="mp4",f.get("vcodec") not in (None,"none"),
  f.get("acodec") not in (None,"none"),int(f.get("height") or 0),int(f.get("tbr") or 0))
 for fmt in sorted(candidates,key=score,reverse=True):
  url=public_media_url(fmt.get("url"))
  if url: return url,fmt
 return None,None

def pick_thumbnail(info:dict):
 candidates=[]
 if isinstance(info.get("thumbnail"),str): candidates.append({"url":info["thumbnail"],"preference":1})
 if isinstance(info.get("thumbnails"),list): candidates += [t for t in info["thumbnails"] if isinstance(t,dict)]
 def score(t):
  try: w=int(t.get("width") or 0)
  except (TypeError,ValueError): w=0
  # prefere ~640px: nítida na prévia sem baixar a imagem gigante original
  return (0,-abs(w-640)) if w else (1,int(t.get("preference") or 0))
 for thumb in sorted(candidates,key=score,reverse=True):
  url=public_media_url(thumb.get("url"))
  if url and len(url)<=4096: return url
 return None

def build_items(info:dict):
 entries=[]
 if isinstance(info.get("entries"),list):
  entries=[e for e in info["entries"] if isinstance(e,dict)][:20]
 sources=entries or [info]
 items=[]
 for idx,entry in enumerate(sources,1):
  media,fmt=pick_media(entry)
  if not media: continue
  ext=str((fmt or {}).get("ext") or entry.get("ext") or "mp4").lower()
  if not re.fullmatch(r"[a-z0-9]{2,5}",ext): ext="mp4"
  kind="video" if ext in {"mp4","mov","webm","mkv"} else "image" if ext in {"jpg","jpeg","png","webp","gif"} else "media"
  thumb=pick_thumbnail(entry) or (media if kind=="image" else None)
  items.append({"index":idx,"download_url":media,"thumbnail_url":thumb,"ext":ext,"type":kind,"filename":f"sociallink-{idx}.{ext}"})
 return items

def extract_sync(url:str):
 opts={"quiet":True,"no_warnings":True,"noplaylist":False,"playlist_items":"1:20","socket_timeout":15,
  "retries":1,"extractor_retries":0,"format":"best[ext=mp4]/best",
  "max_filesize":500*1024*1024}  # sem cookiefile/login/senha/proxy
 with yt_dlp.YoutubeDL(opts) as ydl: return ydl.extract_info(url,download=False)

def rate_limit(request:Request):
 ip=request.client.host if request.client else "unknown"; now=time.monotonic(); bucket=_hits[ip]
 while bucket and bucket[0]<now-3600: bucket.popleft()
 if len(bucket)>=RATE_LIMIT: raise HTTPException(429,"Muitas tentativas. Aguarde um pouco e tente de novo.")
 bucket.append(now)

@app.get("/health")
def health(): return {"status":"ok","service":"LinkSocial"}
@app.get("/supported")
def supported(): return {"platforms":sorted(set(ALLOWED_HOSTS.values()))}

@app.post("/extract")
async def extract(payload:ExtractRequest,request:Request):
 url,platform=validate_url(payload.url); rate_limit(request)
 try:
  async with _sem:
   info=await asyncio.wait_for(asyncio.to_thread(extract_sync,url),timeout=TIMEOUT)
 except asyncio.TimeoutError:
  record_backend("extract_timeout",platform); raise HTTPException(504,"A rede social demorou demais para responder.")
 except Exception:
  record_backend("extract_error",platform); log.info("extract failed platform=%s",platform)
  raise HTTPException(422,"Não consegui acessar essa publicação. Confira o link ou tente novamente mais tarde.")
 raw=info if isinstance(info,dict) else {}
 items=build_items(raw)
 if not items:
  record_backend("extract_no_media",platform); raise HTTPException(422,"Nenhum arquivo de mídia foi encontrado nesse link.")
 media=items[0]["download_url"]
 info=primary_info(raw)
 # caption/title may live on parent for carousels
 for key in ("title","description","caption","uploader","channel"):
  if not info.get(key) and raw.get(key): info={**info,key:raw[key]}
 title=re.sub(r"\s+"," ",str(info.get("title") or "Conteúdo localizado")).strip()[:300]
 caption=str(info.get("description") or info.get("caption") or "").strip()[:10000]
 uploader=re.sub(r"\s+"," ",str(info.get("uploader") or info.get("channel") or "")).strip()[:120]
 record_backend("extract_success",platform); return {"download_url":media,"platform":platform,"title":title,"caption":caption,
  "thumbnail_url":items[0].get("thumbnail_url") or pick_thumbnail(info),"uploader":uploader,"filename":items[0]["filename"],"items":items,"is_carousel":len(items)>1}

@app.get("/download-file")
def removed_proxy():
 return JSONResponse({"detail":"Rota removida por segurança."},status_code=410)


# ---------------- Analytics privado/agregado + monitoramento ----------------
# Sem URL enviada, texto, IP bruto, replay de sessão ou teclas. Mouse vira grade agregada.
STARTED_AT=time.time()
ANALYTICS={"events":{},"clicks":{},"platforms":{},"errors":{},"backend":{},"heatmap":[[0]*12 for _ in range(8)],"scroll":{},"dwell_buckets":{},"sessions":set(),"last_event_at":None,"last_error_at":None}
EVENT_NAMES={"page_view","heartbeat","click","mouse_grid","scroll_depth","paste_attempt","paste_success","preview_start","preview_success","preview_error","download_click","copy_text","copy_link","abandon","client_error","advertise_view","advertise_start","checkout_created","status_online","status_offline"}
CLICK_TARGETS={"logo","theme","platform","paste","clear","preview","download","copy_text","copy_link","again","advertise","checkout","house_ad","other"}
_analytics_hits:dict[str,deque[float]]=defaultdict(deque)
def _inc(bucket,key,n=1): bucket[key]=bucket.get(key,0)+n
def _analytics_day(): return datetime.now(ZoneInfo("America/Sao_Paulo")).date().isoformat()
def _persist_analytics(rows,session_digest=None,backend_rows=()):
 """Persiste somente agregados diários no SQLite configurável (ADS_DB_PATH).
 Falha de métrica nunca deve derrubar o baixador."""
 try:
  db=ads_db()
  try:
   day=_analytics_day()
   if session_digest:
    db.execute("INSERT OR IGNORE INTO analytics_sessions(day,session_hash) VALUES (?,?)",(day,session_digest))
   for event,target,platform in rows:
    db.execute("""INSERT INTO analytics_daily(day,event,target,platform,count) VALUES (?,?,?,?,1)
     ON CONFLICT(day,event,target,platform) DO UPDATE SET count=count+1""",(day,event,target or "",platform or ""))
   for kind,platform in backend_rows:
    db.execute("""INSERT INTO backend_daily(day,kind,platform,count) VALUES (?,?,?,1)
     ON CONFLICT(day,kind,platform) DO UPDATE SET count=count+1""",(day,kind,platform or ""))
   db.commit()
  finally: db.close()
 except Exception:
  log.info("analytics persistence failed")
def record_backend(kind,platform=None):
 _inc(ANALYTICS["backend"],kind)
 if platform: _inc(ANALYTICS["platforms"],platform)
 if "error" in kind or "timeout" in kind: ANALYTICS["last_error_at"]=datetime.now(timezone.utc).isoformat()
 _persist_analytics([],backend_rows=[(kind,platform if platform in set(ALLOWED_HOSTS.values()) else "")])
def analytics_rate_limit(request:Request,limit=600):
 ip=request.client.host if request.client else "unknown"; now=time.monotonic(); bucket=_analytics_hits[ip]
 while bucket and bucket[0]<now-3600: bucket.popleft()
 if len(bucket)>=limit: raise HTTPException(429,"Muitas solicitações de métricas. Aguarde um pouco.")
 bucket.append(now)
class AnalyticsEvent(BaseModel):
 name:str=Field(max_length=40); target:str|None=Field(default=None,max_length=40)
 platform:str|None=Field(default=None,max_length=30); value:float|None=None
 x:int|None=None; y:int|None=None
class AnalyticsBatch(BaseModel):
 session:str=Field(min_length=8,max_length=80); events:list[AnalyticsEvent]=Field(max_length=60)
@app.post("/analytics/events")
def analytics_events(payload:AnalyticsBatch,request:Request):
 # rate limit próprio, sem guardar IP e sem consumir a cota do baixador
 analytics_rate_limit(request)
 digest=hashlib.sha256((_analytics_day()+payload.session).encode()).hexdigest()
 ANALYTICS["sessions"].add(digest); ANALYTICS["last_event_at"]=datetime.now(timezone.utc).isoformat()
 accepted=0; persisted=[]
 for e in payload.events:
  if e.name not in EVENT_NAMES: continue
  accepted+=1; _inc(ANALYTICS["events"],e.name)
  persisted.append((e.name,e.target if e.target in CLICK_TARGETS|{"api","network","timeout","unknown"} else "",e.platform if e.platform in set(ALLOWED_HOSTS.values()) else ""))
  if e.name=="click": _inc(ANALYTICS["clicks"],e.target if e.target in CLICK_TARGETS else "other")
  if e.platform in set(ALLOWED_HOSTS.values()): _inc(ANALYTICS["platforms"],e.platform)
  if e.name=="mouse_grid" and e.x is not None and e.y is not None:
   ANALYTICS["heatmap"][max(0,min(7,e.y))][max(0,min(11,e.x))]+=1
  if e.name=="scroll_depth" and e.value is not None: _inc(ANALYTICS["scroll"],str(int(max(0,min(100,e.value))//25*25)))
  if e.name=="heartbeat" and e.value is not None:
   b="<10s" if e.value<10 else "10-30s" if e.value<30 else "30-60s" if e.value<60 else "1-3min" if e.value<180 else "3min+"; _inc(ANALYTICS["dwell_buckets"],b)
  if e.name in {"client_error","preview_error"}:
   _inc(ANALYTICS["errors"],e.target if e.target in CLICK_TARGETS|{"api","network","timeout","unknown"} else "unknown")
   ANALYTICS["last_error_at"]=ANALYTICS["last_event_at"]
 _persist_analytics(persisted,session_digest=digest)
 return {"accepted":accepted}
def require_admin(token:str|None):
 expected=os.getenv("ADMIN_REPORT_TOKEN","")
 if not expected: raise HTTPException(503,"Relatório administrativo ainda não configurado.")
 if not token or not hmac.compare_digest(token,expected): raise HTTPException(401,"Não autorizado.")
@app.get("/analytics/report")
def analytics_report(x_admin_token:str|None=Header(default=None)):
 require_admin(x_admin_token)
 # Totais persistidos têm precedência; memória cobre apenas o processo atual.
 db=ads_db()
 try:
  daily_rows=list(db.execute("SELECT day,event,target,platform,count FROM analytics_daily ORDER BY day,event,target,platform"))
  session_rows=list(db.execute("SELECT day,COUNT(*) n FROM analytics_sessions GROUP BY day ORDER BY day"))
  backend_rows=list(db.execute("SELECT day,kind,platform,count FROM backend_daily ORDER BY day,kind,platform"))
 finally: db.close()
 ev={}; clicks={}; platforms={}; by_day={}
 for r in daily_rows:
  ev[r["event"]]=ev.get(r["event"],0)+r["count"]
  if r["event"]=="click" and r["target"]: clicks[r["target"]]=clicks.get(r["target"],0)+r["count"]
  if r["platform"]: platforms[r["platform"]]=platforms.get(r["platform"],0)+r["count"]
  day=by_day.setdefault(r["day"],{"events":{},"sessions":0,"backend":{}})
  day["events"][r["event"]]=day["events"].get(r["event"],0)+r["count"]
 sessions_by_day={r["day"]:r["n"] for r in session_rows}
 for day,n in sessions_by_day.items(): by_day.setdefault(day,{"events":{},"sessions":0,"backend":{}})["sessions"]=n
 backend={}
 for r in backend_rows:
  backend[r["kind"]]=backend.get(r["kind"],0)+r["count"]
  day=by_day.setdefault(r["day"],{"events":{},"sessions":0,"backend":{}})
  day["backend"][r["kind"]]=day["backend"].get(r["kind"],0)+r["count"]
 if not ev: ev=ANALYTICS["events"]; clicks=ANALYTICS["clicks"]; platforms=ANALYTICS["platforms"]; backend=ANALYTICS["backend"]
 starts=ev.get("preview_start",0); success=ev.get("preview_success",0); downloads=ev.get("download_click",0)
 return {"generated_at":datetime.now(timezone.utc).isoformat(),"uptime_seconds":round(time.time()-STARTED_AT),
 "advertiser_portal_enabled":advertiser_portal_enabled(),
 "visits":ev.get("page_view",0),"sessions":sum(sessions_by_day.values()) or len(ANALYTICS["sessions"]),
 "sessions_today_approx":sessions_by_day.get(_analytics_day(),len(ANALYTICS["sessions"])),
 "sessions_by_day":sessions_by_day,"by_day":by_day,
 "events":ev,"clicks":clicks,"platforms":platforms,
 "funnel":{"page_views":ev.get("page_view",0),"paste_success":ev.get("paste_success",0),"preview_start":starts,"preview_success":success,"download_click":downloads,
 "preview_success_rate":round(success/starts,4) if starts else None,"download_rate":round(downloads/success,4) if success else None,"abandonments":ev.get("abandon",0)},
 "dwell_buckets":ANALYTICS["dwell_buckets"],"scroll_depth":ANALYTICS["scroll"],"mouse_heatmap_12x8":ANALYTICS["heatmap"],
 "client_errors":ANALYTICS["errors"],"backend":backend,"last_event_at":ANALYTICS["last_event_at"],"last_error_at":ANALYTICS["last_error_at"],
 "privacy":"agregado; sem link enviado, texto, IP bruto, replay ou teclas; sessões com hash diário",
 "persistence":"agregados diários e sessões com hash no SQLite de ADS_DB_PATH; no Render gratuito, /tmp pode zerar em reinício/deploy, portanto é medição de teste, não prova definitiva"}
@app.get("/metrics")
def public_metrics():
 # Somente totais agregados do teste; nenhum dado de anunciante ou visitante.
 db=ads_db()
 try:
  ev={r["event"]:r["n"] for r in db.execute("SELECT event,SUM(count) n FROM analytics_daily GROUP BY event")}
  sessions=db.execute("SELECT COUNT(*) n FROM analytics_sessions").fetchone()["n"]
  backend={r["kind"]:r["n"] for r in db.execute("SELECT kind,SUM(count) n FROM backend_daily GROUP BY kind")}
  ads={}
  for r in db.execute("SELECT space,event_type AS type,COUNT(*) n FROM ad_events WHERE code LIKE 'HOUSE-%' GROUP BY space,type"):
   ads.setdefault(r["space"],{})[r["type"]]=r["n"]
 finally: db.close()
 if not ev: ev=ANALYTICS["events"]
 return {"visits":ev.get("page_view",0),"sessions":sessions or len(ANALYTICS["sessions"]),
 "downloads_started":ev.get("preview_start",0),"previews_success":ev.get("preview_success",0),
 "download_clicks":ev.get("download_click",0),"backend":backend,"house_ads":ads,
 "note":"medição agregada do teste gratuito; pode zerar em reinício/deploy do Render free"}
@app.get("/status")
def status():
 return {"status":"ok","service":"SocialLink","uptime_seconds":round(time.time()-STARTED_AT),
 "extract_success":ANALYTICS["backend"].get("extract_success",0),"extract_errors":ANALYTICS["backend"].get("extract_error",0)+ANALYTICS["backend"].get("extract_timeout",0),
 "last_error_at":ANALYTICS["last_error_at"]}

# ---------------- Anuncie aqui: inventário, preço e checkout automático ----------------
# Tabela fixa SocialLink Brasil. Só estes formatos/tamanhos são aceitos, para a
# banner nunca distorcer, cobrir a ferramenta ou comprometer a apresentação do site.
AD_COUNTRY="BR"
AD_SPACES={
 "inferior":{"label":"Banner inferior","sizes":{"desktop":"728x90","mobile":"320x100"},
  "prices_brl":{1:149,2:269,3:359,4:429},"max_kb":{"desktop":150,"mobile":75}},
 "lateral":{"label":"Banner lateral (desktop)","sizes":{"desktop":"160x600"},
  "prices_brl":{1:199,2:359,3:479,4:569},"max_kb":{"desktop":150}},
 "pacote":{"label":"Pacote: banner inferior + lateral","sizes":{"desktop":"728x90 + 160x600","mobile":"320x100"},
  "prices_brl":{1:299,2:539,3:719,4:859},"max_kb":{"desktop":150,"mobile":75}},
}
AD_FORMATS=["JPG","PNG","WebP","GIF animado"]
# Janela de início: anúncio avulso só ocupa datas próximas; o pacote pode
# reservar mais à frente, e o pacote grande (3 ou 4 semanas) tem a janela maior.
AD_SINGLE_START_OPTIONS=2
AD_PACKAGE_START_OPTIONS=4
AD_LARGE_PACKAGE_START_OPTIONS=8
AD_CALENDAR_WEEKS=AD_LARGE_PACKAGE_START_OPTIONS+3
AD_REVIEW_HOLD_HOURS=48
AD_REVIEW_TARGET_HOURS=48
AD_PAYMENT_TOLERANCE_HOURS=48
def ads_db():
 Path(DB_PATH).parent.mkdir(parents=True,exist_ok=True)
 db=sqlite3.connect(DB_PATH); db.row_factory=sqlite3.Row
 db.execute("""CREATE TABLE IF NOT EXISTS reservations(
 id TEXT PRIMARY KEY, code TEXT UNIQUE, email_hash TEXT, company TEXT, country TEXT, space TEXT,
 start_date TEXT, weeks INTEGER, total_brl REAL, status TEXT, creative_url TEXT, landing_url TEXT,
 payment_url TEXT, created_at TEXT, expires_at TEXT, creative_mobile_url TEXT, advertiser_email TEXT, contact_name TEXT, items_json TEXT, creative_files_json TEXT)""")
 cols={r[1] for r in db.execute("PRAGMA table_info(reservations)")}
 if "total_usd" in cols and "total_brl" not in cols: db.execute("ALTER TABLE reservations RENAME COLUMN total_usd TO total_brl")
 if "creative_mobile_url" not in cols: db.execute("ALTER TABLE reservations ADD COLUMN creative_mobile_url TEXT")
 if "advertiser_email" not in cols: db.execute("ALTER TABLE reservations ADD COLUMN advertiser_email TEXT")
 for col in ("contact_name","items_json","creative_files_json","approved_at","paid_at","pix_sent_at","payment_reported_at","activated_at","payment_provider","payment_external_id","campaign_extension_seconds","compensation_pending_seconds","compensation_status"):
  if col not in cols: db.execute(f"ALTER TABLE reservations ADD COLUMN {col} TEXT")
 db.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_reservations_payment_external ON reservations(payment_external_id) WHERE payment_external_id IS NOT NULL")
 db.execute("""CREATE TABLE IF NOT EXISTS questions(
 id TEXT PRIMARY KEY, code TEXT UNIQUE, contact_name TEXT, email TEXT, subject TEXT,
 message TEXT, status TEXT, created_at TEXT)""")
 qcols={r[1] for r in db.execute("PRAGMA table_info(questions)")}
 for col in ("reservation_code","advertiser_status","cross_reference"):
  if col not in qcols: db.execute(f"ALTER TABLE questions ADD COLUMN {col} TEXT")
 db.execute("""CREATE TABLE IF NOT EXISTS payment_events(
  id INTEGER PRIMARY KEY AUTOINCREMENT,provider TEXT NOT NULL,external_event_id TEXT NOT NULL,
  external_payment_id TEXT,code TEXT,payload_json TEXT NOT NULL,received_at TEXT NOT NULL,
  processed_at TEXT,status TEXT NOT NULL DEFAULT 'received',UNIQUE(provider,external_event_id))""")
 db.execute("""CREATE TABLE IF NOT EXISTS email_outbox(
 id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT, kind TEXT, dedupe_key TEXT UNIQUE,
 recipient TEXT, reason TEXT, status TEXT, attempts INTEGER DEFAULT 0,
 last_error TEXT, created_at TEXT, sent_at TEXT)""")
 db.execute("""CREATE TABLE IF NOT EXISTS ad_events(
 id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT, space TEXT, event_type TEXT,
 day TEXT, created_at TEXT, nonce_hash TEXT UNIQUE)""")
 db.execute("CREATE INDEX IF NOT EXISTS idx_ad_events_code_day ON ad_events(code,day,event_type)")
 db.execute("CREATE INDEX IF NOT EXISTS idx_ad_events_code_space ON ad_events(code,space,event_type)")
 db.execute("""CREATE TABLE IF NOT EXISTS analytics_daily(
 day TEXT NOT NULL,event TEXT NOT NULL,target TEXT NOT NULL DEFAULT '',platform TEXT NOT NULL DEFAULT '',count INTEGER NOT NULL DEFAULT 0,
 PRIMARY KEY(day,event,target,platform))""")
 db.execute("""CREATE TABLE IF NOT EXISTS analytics_sessions(
 day TEXT NOT NULL,session_hash TEXT NOT NULL,PRIMARY KEY(day,session_hash))""")
 db.execute("""CREATE TABLE IF NOT EXISTS backend_daily(
 day TEXT NOT NULL,kind TEXT NOT NULL,platform TEXT NOT NULL DEFAULT '',count INTEGER NOT NULL DEFAULT 0,
 PRIMARY KEY(day,kind,platform))""")
 db.execute("""CREATE TABLE IF NOT EXISTS cells(
 space TEXT, country TEXT, week_start TEXT, reservation_id TEXT,
 PRIMARY KEY(space,country,week_start))""")
 return db
def monday(d:date): return d-timedelta(days=d.weekday())
def next_weeks(n=6):
 first=monday(date.today()+timedelta(days=7)); return [first+timedelta(days=7*i) for i in range(n)]
def price_brl(space,weeks):
 if space not in AD_SPACES or weeks not in (1,2,3,4): raise HTTPException(400,"Selecione um formato da tabela e um período de 1 a 4 semanas, no máximo um mês.")
 return AD_SPACES[space]["prices_brl"][weeks]
def release_expired_holds(db,now=None):
 """Libera células de solicitações pendentes cujo prazo de retenção venceu.
 Assim, uma solicitação não aprovada/paga não bloqueia o inventário para sempre."""
 now_iso=(now or datetime.now(timezone.utc)).isoformat()
 expired=list(db.execute(
  "SELECT * FROM reservations WHERE status IN ('pending_review','pending_payment') AND payment_reported_at IS NULL AND expires_at IS NOT NULL AND expires_at<?",(now_iso,)))
 for row in expired:
  db.execute("DELETE FROM cells WHERE reservation_id=?",(row["id"],))
  db.execute("UPDATE reservations SET status='expired' WHERE id=?",(row["id"],))
  enqueue_ad_email(db,row,"expiry_no_decision" if row["status"]=="pending_review" else "expiry_no_payment")
 enqueue_online_campaign_emails(db)
 enqueue_finished_campaign_reports(db)
 return len(expired)
def occupied(db,space,country,week):
 if space=="pacote":
  return bool(occupied(db,"inferior",country,week) or occupied(db,"lateral",country,week))
 week_start=datetime(week.year,week.month,week.day,tzinfo=ZoneInfo("America/Sao_Paulo"))
 week_end=week_start+timedelta(days=7)
 for row in db.execute("SELECT * FROM reservations WHERE status IN ('paid','published')"):
  start_at=ad_campaign_start_at(row)
  if not start_at: continue
  for item in ad_items_of(row):
   physical=("inferior","lateral") if item.get("space")=="pacote" else (item.get("space"),)
   if space not in physical: continue
   item_end=start_at+timedelta(days=7*int(item.get("weeks",0)),seconds=int(row["campaign_extension_seconds"] or 0))
   if start_at<week_end and week_start<item_end: return True
 now_iso=datetime.now(timezone.utc).isoformat()
 return db.execute("""SELECT 1 FROM cells c JOIN reservations r ON r.id=c.reservation_id
  WHERE c.space=? AND c.country=? AND c.week_start=?
  AND NOT (r.status IN ('pending_review','pending_payment') AND r.payment_reported_at IS NULL AND r.expires_at<?)""",
  (space,AD_COUNTRY,week.isoformat(),now_iso)).fetchone() is not None
def validate_ad_items(items):
 if not items: raise HTTPException(400,"Selecione ao menos um formato e período na tabela.")
 spaces=[i.space for i in items]
 if len(spaces)!=len(set(spaces)): raise HTTPException(400,"Selecione apenas um período para cada formato.")
 if "pacote" in spaces and len(spaces)>1: raise HTTPException(400,"O pacote inferior + lateral não é cumulativo com os formatos avulsos.")
 return [{"space":i.space,"weeks":i.weeks,"total_brl":price_brl(i.space,i.weeks)} for i in items]
def parse_ad_items_param(raw):
 """Formato da consulta de disponibilidade: inferior:2,lateral:3."""
 if not raw: return validate_ad_items([AdItem(space="inferior",weeks=1)])
 try:
  parsed=[]
  for part in raw.split(","):
   space,weeks=part.strip().split(":",1); parsed.append(AdItem(space=space,weeks=int(weeks)))
 except Exception:
  raise HTTPException(400,"Informe a seleção no formato inferior:2,lateral:3.")
 return validate_ad_items(parsed)
def ad_booking_horizon(items):
 """Quantidade de datas de início oferecidas para a seleção.
 Formatos avulsos (mesmo combinados) ficam nas datas próximas; pacote de
 1–2 semanas alcança 4 datas e pacote grande, de 3–4 semanas, alcança 8."""
 if any(item["space"]!="pacote" for item in items): return AD_SINGLE_START_OPTIONS
 return AD_LARGE_PACKAGE_START_OPTIONS if items[0]["weeks"]>=3 else AD_PACKAGE_START_OPTIONS
def ad_start_options(db,items):
 """Datas de início possíveis para a seleção atual.
 A veiculação começa às segundas-feiras; cada formato ocupa as suas semanas
 no inventário e a data só é oferecida se todo o período estiver livre."""
 options=[]
 for start in next_weeks(ad_booking_horizon(items)):
  conflicts=[]; periods=[]
  for item in items:
   end=start+timedelta(days=7*item["weeks"]-1)
   periods.append({"space":item["space"],"weeks":item["weeks"],
    "start_date":start.isoformat(),"end_date":end.isoformat()})
   # No pacote, detalha qual espaço físico bloqueia a data (inferior e/ou
   # lateral), para o menu mostrar o cruzamento completo sem ambiguidade.
   physical_spaces=("inferior","lateral") if item["space"]=="pacote" else (item["space"],)
   for i in range(item["weeks"]):
    week=start+timedelta(days=7*i)
    for physical_space in physical_spaces:
     if occupied(db,physical_space,AD_COUNTRY,week):
      conflicts.append({"space":physical_space,"week_start":week.isoformat()})
  options.append({"start_date":start.isoformat(),
   "end_date":(start+timedelta(days=7*max(i["weeks"] for i in items)-1)).isoformat(),
   "available":not conflicts,"conflicts":conflicts,"periods":periods})
 return options
@app.get("/ads/catalog")
def ads_catalog():
 require_advertiser_portal()
 return {"country":AD_COUNTRY,"currency":"BRL",
 "spaces":[{"code":k,"label":v["label"],"sizes":v["sizes"],"max_kb":v["max_kb"],
   "prices_brl":{str(w):p for w,p in v["prices_brl"].items()}} for k,v in AD_SPACES.items()],
 "weeks":[d.isoformat() for d in next_weeks(AD_LARGE_PACKAGE_START_OPTIONS)],"calendar_weeks":[d.isoformat() for d in next_weeks(AD_CALENDAR_WEEKS)],
 "rules":{"weeks":[1,2,3,4],"max_weeks":4,"fixed_table":True,"formats":AD_FORMATS,"one_advertiser_per_cell":True,
  "creative":"dimensões especificadas na tabela; JPG/PNG/WebP/GIF animado; sem scripts, iframes, áudio, expansão ou botões enganosos; vídeo ainda não aceito nesta etapa",
  "booking_start_options":{"single_format":AD_SINGLE_START_OPTIONS,"package_1_2_weeks":AD_PACKAGE_START_OPTIONS,"large_package_3_4_weeks":AD_LARGE_PACKAGE_START_OPTIONS},"creative_required_with_request":True,"creative_upload":True,"max_weeks_per_format":4,"multiple_formats":True,"review_hold_hours":AD_REVIEW_HOLD_HOURS,"review_target_hours":AD_REVIEW_TARGET_HOURS,"payment_tolerance_hours":AD_PAYMENT_TOLERANCE_HOURS,"expired_reservation_releases_inventory":True,"flow":"solicitação com banner -> análise -> instruções de pagamento via Pix por e-mail -> pagamento confirmado -> banner liberado para veiculação"}}
@app.get("/ads/availability")
def ads_availability(country:str="BR",items:str|None=None):
 require_advertiser_portal()
 if country!=AD_COUNTRY: raise HTTPException(400,"A tabela de valores vigente é válida somente para veiculação no Brasil.")
 selection=parse_ad_items_param(items)
 db=ads_db(); release_expired_holds(db); db.commit(); out=[]
 for week in next_weeks(AD_CALENDAR_WEEKS):
  out.append({"week_start":week.isoformat(),"spaces":{sp:("taken" if occupied(db,sp,country,week) else "free") for sp in AD_SPACES},
   "prices_brl":{sp:price_brl(sp,1) for sp in AD_SPACES}})
 starts=ad_start_options(db,selection); db.close()
 return {"country":AD_COUNTRY,"currency":"BRL","calendar":out,"selection":selection,
  "start_options":starts,
  "booking_window":{"starts_on":"monday","start_option_count":len(starts),"start_dates":[o["start_date"] for o in starts],"policy":{"single_format":AD_SINGLE_START_OPTIONS,"package_1_2_weeks":AD_PACKAGE_START_OPTIONS,"large_package_3_4_weeks":AD_LARGE_PACKAGE_START_OPTIONS},"review_hold_hours":AD_REVIEW_HOLD_HOURS,"payment_tolerance_hours":AD_PAYMENT_TOLERANCE_HOURS}}
class AdItem(BaseModel):
 space:str; weeks:int=Field(ge=1,le=4)
class AdCheckout(BaseModel):
 contact_name:str=Field(min_length=2,max_length=120)
 company:str=Field(default="",max_length=120); email:str=Field(min_length=5,max_length=160)
 country:str="BR"; space:str|None=None; start_date:str; weeks:int|None=Field(default=None,ge=1,le=4)
 items:list[AdItem]|None=None
 creative_url:str|None=Field(default=None,max_length=500); creative_mobile_url:str|None=Field(default=None,max_length=500)
 creative_lateral_url:str|None=Field(default=None,max_length=500); landing_url:str|None=Field(default=None,max_length=500)
 accept_rules:bool=False
def normalize_ad_items(payload):
 items=payload.items or ([AdItem(space=payload.space,weeks=payload.weeks)] if payload.space and payload.weeks else [])
 return validate_ad_items(items)
def ad_requirements(items):
 spaces={i["space"] for i in items}
 return {"desktop":bool(spaces&{"inferior","pacote"}),"mobile":bool(spaces&{"inferior","pacote"}),
         "lateral":bool(spaces&{"lateral","pacote"})}
AD_UPLOAD_SPECS={"desktop":(728,90,150,"Banner inferior (desktop)"),"mobile":(320,100,75,"Banner inferior (dispositivos móveis)"),
 "lateral":(160,600,150,"Banner lateral")}
AD_UPLOAD_DIR=Path(os.getenv("ADS_UPLOAD_DIR","/tmp/sociallink-ads-uploads"))
def validate_creative_file(kind,data):
 width,height,max_kb,label=AD_UPLOAD_SPECS[kind]
 if len(data)>max_kb*1024: raise HTTPException(400,f"{label}: o arquivo excede o tamanho máximo de {max_kb} KB.")
 try:
  from PIL import Image
  with Image.open(io.BytesIO(data)) as im:
   fmt=im.format; im.verify()
  with Image.open(io.BytesIO(data)) as im: size=im.size; animated=bool(getattr(im,"is_animated",False))
 except Exception: raise HTTPException(400,f"{label}: envie um arquivo de imagem válido em JPG, PNG, WebP ou GIF animado.")
 if fmt not in ("JPEG","PNG","WEBP","GIF"): raise HTTPException(400,f"{label}: formato não aceito. Envie JPG, PNG, WebP ou GIF animado; vídeo ainda não é aceito nesta etapa.")
 if size!=(width,height): raise HTTPException(400,f"{label}: dimensões incorretas ({size[0]}×{size[1]}). O padrão é {width}×{height}.")
 return {"format":fmt,"animated":animated,"width":width,"height":height,"bytes":len(data),
         "extension":{"JPEG":".jpg","PNG":".png","WEBP":".webp","GIF":".gif"}[fmt],
         "content_type":{"JPEG":"image/jpeg","PNG":"image/png","WEBP":"image/webp","GIF":"image/gif"}[fmt]}
def https_url(raw):
 p=urlparse(raw); return p.scheme=="https" and bool(p.hostname) and not p.username and not p.password
def notify_ad_request(code,contact_name,company,email,country,items,start,total,creative_url,creative_mobile_url,landing_url,creative_files=None,status="pending_review"):
 """Avisa internamente sem revelar o endereço do Rodrigo no site/código.
 Prioridade: webhook de automação do Muse; alternativa SMTP com destinatário só em variável secreta."""
 payload={"type":"sociallink_ad_request","code":code,"contact_name":contact_name,"company":company,"advertiser_email":email,"country":country,"items":items,
  "start_date":str(start),"total_brl":total,"currency":"BRL","status":status,
  "creative_url":creative_url,"creative_mobile_url":creative_mobile_url,"landing_url":landing_url,"creative_files":creative_files or {},
  "manage":"Muse: consultar /ads/report com ADMIN_REPORT_TOKEN"}
 webhook=os.getenv("AD_NOTIFICATION_WEBHOOK_URL","")
 if webhook:
  try:
   req=urllib.request.Request(webhook,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+os.getenv("AD_NOTIFICATION_WEBHOOK_TOKEN","")})
   with urllib.request.urlopen(req,timeout=10): return "webhook"
  except Exception: log.info("ad notification webhook failed")
 recipient=os.getenv("AD_NOTIFY_EMAIL",""); host=os.getenv("SMTP_HOST","")
 if recipient and host:
  try:
   msg=EmailMessage();msg["Subject"]=f"[SocialLink] Novo pedido de anúncio {code}"
   msg["From"]=os.getenv("SMTP_FROM","sociallink@localhost");msg["To"]=recipient
   msg.set_content("Novo pedido de anúncio no SocialLink.\n\n"+json.dumps(payload,ensure_ascii=False,indent=2)+"\n\nO Muse gerencia e agiliza pelo relatório administrativo.")
   with smtplib.SMTP(host,int(os.getenv("SMTP_PORT","587")),timeout=15) as smtp:
    if os.getenv("SMTP_STARTTLS","1")=="1": smtp.starttls()
    if os.getenv("SMTP_USER"): smtp.login(os.getenv("SMTP_USER"),os.getenv("SMTP_PASSWORD",""))
    smtp.send_message(msg)
   return "email"
  except Exception: log.info("ad notification email failed")
 return "not_configured"
def notify_payment_reported(row,reported_at,activation_deadline):
 """Aviso interno para conferência manual do Pix; não confirma pagamento."""
 payload={"type":"sociallink_payment_reported","code":row["code"],
  "contact_name":row["contact_name"],"company":row["company"],
  "advertiser_email":row["advertiser_email"],"total_brl":row["total_brl"],
  "payment_reported_at":reported_at,"activation_deadline":activation_deadline,
  "manage":"Conferir o Pix e confirmar/ativar na área administrativa ou /ads/report com ADMIN_REPORT_TOKEN"}
 webhook=os.getenv("AD_NOTIFICATION_WEBHOOK_URL","")
 if webhook:
  try:
   req=urllib.request.Request(webhook,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+os.getenv("AD_NOTIFICATION_WEBHOOK_TOKEN","")})
   with urllib.request.urlopen(req,timeout=10): return "webhook"
  except Exception: log.info("payment reported webhook failed")
 recipient=os.getenv("AD_NOTIFY_EMAIL",""); host=os.getenv("SMTP_HOST","")
 if recipient and host:
  try:
   msg=EmailMessage();msg["Subject"]=f"[SocialLink] Pagamento informado — {row['code']}"
   msg["From"]=os.getenv("SMTP_FROM","sociallink@localhost");msg["To"]=recipient
   msg.set_content("Pagamento via Pix informado pelo anunciante. Conferir o recebimento antes de confirmar e ativar.\n\n"+json.dumps(payload,ensure_ascii=False,indent=2))
   with smtplib.SMTP(host,int(os.getenv("SMTP_PORT","587")),timeout=15) as smtp:
    if os.getenv("SMTP_STARTTLS","1")=="1": smtp.starttls()
    if os.getenv("SMTP_USER"): smtp.login(os.getenv("SMTP_USER"),os.getenv("SMTP_PASSWORD",""))
    smtp.send_message(msg)
   return "email"
  except Exception: log.info("payment reported email failed")
 return "not_configured"
def create_payment_link(reservation_id,total,email):
 """Automático quando provedor estiver configurado; nunca expõe contato do Rodrigo.
 Stripe Checkout via API HTTP, sem SDK. Sem chave, retorna None e a reserva fica pendente."""
 key=os.getenv("STRIPE_SECRET_KEY","")
 if not key: return None
 data=urllib.parse.urlencode({
  "mode":"payment","success_url":os.getenv("AD_SUCCESS_URL","https://sociallink.pages.dev/?anuncio=sucesso"),
  "cancel_url":os.getenv("AD_CANCEL_URL","https://sociallink.pages.dev/?anuncio=cancelado"),
  "customer_email":email,"client_reference_id":reservation_id,
  "line_items[0][quantity]":"1","line_items[0][price_data][currency]":"brl",
  "line_items[0][price_data][unit_amount]":str(round(total*100)),
  "line_items[0][price_data][product_data][name]":"SocialLink — espaço publicitário"}).encode()
 req=urllib.request.Request("https://api.stripe.com/v1/checkout/sessions",data=data,headers={"Authorization":"Bearer "+key})
 with urllib.request.urlopen(req,timeout=15) as r: return json.load(r).get("url")
# ---------------- E-mails automáticos ao anunciante (outbox) ----------------
# Aprovação/recusa continuam decisão da administração. O sistema só comunica
# a decisão já tomada, com deduplicação e sem expor endereço interno.
def ad_order_summary(row):
 items=ad_items_of(row)
 try: start=date.fromisoformat(row["start_date"])
 except Exception: start=None
 lines=[]
 for item in items:
  label=AD_SPACES.get(item.get("space"),{}).get("label",item.get("space"))
  if start:
   end=start+timedelta(days=7*int(item.get("weeks",0))-1,seconds=int(row["campaign_extension_seconds"] or 0))
   lines.append(f"- {label}: {item.get('weeks')} semana(s), de {start.strftime('%d/%m/%Y')} a {end.strftime('%d/%m/%Y')}")
  else: lines.append(f"- {label}: {item.get('weeks')} semana(s)")
 total=f"R$ {float(row['total_brl']):,.2f}".replace(",","X").replace(".",",").replace("X",".")
 extension=int(row["campaign_extension_seconds"] or 0)
 extension_line=(f"\nProrrogação do término por atraso na ativação: {ad_format_duration_pt(extension)}. "
  "O período acima já considera o término efetivo prorrogado." if extension else "")
 return (f"Código da solicitação: {row['code']}\n"
  f"Anunciante: {row['contact_name'] or ''}"+(f" ({row['company']})" if row["company"] else "")+"\n"
  "Formato(s) e período de veiculação:\n"+"\n".join(lines)+extension_line+f"\nValor total: {total}")
def ad_email_content(kind,row,reason=None,db=None):
 summary=ad_order_summary(row)
 if kind=="receipt":
  body=("Prezado(a),\n\nRecebemos a sua solicitação de publicidade no SocialLink e o arquivo do banner enviado. "
   "O anúncio está em análise e a vaga selecionada permanece reservada durante esse período.\n\n"+summary+"\n\n"
   "Regras da contratação:\n"
   "- Após o envio, o anúncio ficará sujeito à análise por até 48 horas, período em que a vaga selecionada permanecerá reservada.\n"
   "- Caso o anúncio seja aprovado, enviaremos ao e-mail registrado o comprovante de aprovação e as instruções de pagamento via Pix. "
   "A vaga permanecerá reservada por mais 48 horas para a confirmação do pagamento.\n"
   "- Após o pagamento via Pix, informe o pagamento na área “Acompanhar solicitação”. A confirmação do pagamento e a ativação do anúncio serão realizadas em até 24 horas contadas desse aviso, após a conferência do recebimento. Confirmado o pagamento, o banner será liberado para veiculação no período reservado. Se a confirmação e a ativação ocorrerem depois do início contratado por atraso da operação, o término da veiculação será prorrogado pelo tempo correspondente, conforme as regras de compensação informadas no acompanhamento.\n"
   "- Ao término do período de veiculação escolhido, o relatório final de desempenho, com impressões, cliques e CTR, "
   "será enviado automaticamente para o e-mail registrado na solicitação.\n"
   "- Se o anúncio não for aprovado ou o pagamento não for confirmado no prazo, a reserva será cancelada, "
   "o período será liberado e a comunicação será enviada por e-mail.\n\n"
   f"Para acompanhar o andamento, utilize a área \"Acompanhar solicitação\" do site, informando o código {row['code']} "
   "e o mesmo e-mail registrado nesta solicitação. Não é necessário criar conta ou senha.\n\nSocialLink")
  return f"[SocialLink] Solicitação {row['code']} recebida e em análise",body
 if kind=="approval":
  pix_key=os.getenv("AD_PIX_KEY",""); extra=os.getenv("AD_PIX_INSTRUCTIONS","")
  body=("Prezado(a),\n\nA sua solicitação de publicidade no SocialLink foi aprovada. "
   "Segue o comprovante da aprovação:\n\n"+summary+"\n\n"
   f"Instruções de pagamento via Pix:\nChave Pix: {pix_key}\n"
   +(extra+"\n" if extra else "")
   +"O pagamento deverá ser confirmado em até 48 horas contadas do envio deste e-mail. "
   "Vencido esse prazo sem confirmação, a reserva será cancelada e o período liberado.\n"
   "Após o pagamento via Pix, informe o pagamento na área “Acompanhar solicitação”. A confirmação do pagamento e a ativação do anúncio serão realizadas em até 24 horas contadas desse aviso, após a conferência do recebimento. Após a confirmação do pagamento, o banner será liberado para veiculação no período reservado. "
   "Ao término do período de veiculação escolhido, o relatório final de desempenho, com impressões, cliques e CTR, será enviado automaticamente para o e-mail registrado na solicitação.\n\n"
   f"Acompanhe a solicitação na área \"Acompanhar solicitação\" do site, com o código {row['code']} e o e-mail cadastrado.\n\nSocialLink")
  return f"[SocialLink] Solicitação {row['code']} aprovada — comprovante e instruções de pagamento",body
 if kind=="payment_confirmed":
  start_at=ad_campaign_start_at(row); end_at=ad_campaign_end_exclusive_at(row)
  when=(f"Período de veiculação: de {start_at.strftime('%d/%m/%Y às %H:%M')} "
   f"a {(end_at-timedelta(seconds=1)).strftime('%d/%m/%Y às %H:%M')} (horário de Brasília).\n" if start_at and end_at else "")
  body=("Prezado(a),\n\nO pagamento da sua solicitação de publicidade no SocialLink foi confirmado.\n\n"
   +summary+"\n\n"+when+
   "O banner será veiculado no período contratado. Quando a veiculação começar, você receberá um aviso por e-mail.\n\n"
   f"Para acompanhar a situação, as impressões, os cliques e o CTR, utilize a área \"Acompanhar solicitação\" do site, "
   f"informando o código {row['code']} e o mesmo e-mail registrado nesta solicitação. "
   "Não é necessário criar conta ou senha. Ao término do período, o relatório final será enviado automaticamente para este e-mail.\n\nSocialLink")
  return f"[SocialLink] Pagamento confirmado — solicitação {row['code']}",body
 if kind=="campaign_online":
  start_at=ad_campaign_start_at(row); end_at=ad_campaign_end_exclusive_at(row)
  when=(f"Início da veiculação: {start_at.strftime('%d/%m/%Y às %H:%M')} (horário de Brasília).\n"
   f"Término da veiculação: {(end_at-timedelta(seconds=1)).strftime('%d/%m/%Y às %H:%M')} (horário de Brasília).\n" if start_at and end_at else "")
  body=("Prezado(a),\n\nO seu anúncio já está online no SocialLink.\n\n"+summary+"\n\n"+when+"\n"
   f"Na área \"Acompanhar solicitação\" do site, informando o código {row['code']} e o mesmo e-mail registrado nesta solicitação, "
   "você pode consultar o tempo de veiculação, as impressões, os cliques e o CTR. Não é necessário criar conta ou senha. "
   "Ao término do período contratado, o relatório final de desempenho será enviado automaticamente para este e-mail.\n\nSocialLink")
  return f"[SocialLink] Seu anúncio está online — {row['code']}",body
 if kind=="final_report":
  perf=ad_performance(db,row["code"]) if db is not None else {"impressions":0,"clicks":0,"ctr_percent":None,"by_space":{},"by_day":{}}
  def fmt(v):
   return f"{int(v):,}".replace(",",".")
  def ctr(v):
   return "—" if v is None else f"{v:.2f}%".replace(".",",")
  space_lines=[]
  for space,label in (("inferior","Banner inferior"),("lateral","Banner lateral")):
   data=perf.get("by_space",{}).get(space,{})
   if data.get("impressions") or data.get("clicks"):
    space_lines.append(f"- {label}: {fmt(data.get('impressions',0))} impressões, {fmt(data.get('clicks',0))} cliques, CTR de {ctr(data.get('ctr_percent'))}")
  day_lines=[]
  for day,data in sorted(perf.get("by_day",{}).items()):
   try: label=date.fromisoformat(day).strftime("%d/%m/%Y")
   except Exception: label=day
   day_lines.append(f"- {label}: {fmt(data.get('impressions',0))} impressões, {fmt(data.get('clicks',0))} cliques, CTR de {ctr(data.get('ctr_percent'))}")
  body=("Prezado(a),\n\nA veiculação do seu anúncio no SocialLink foi encerrada. "
   "Segue o relatório final de desempenho:\n\n"+summary+"\n\n"
   f"Resultado total: {fmt(perf.get('impressions',0))} impressões, {fmt(perf.get('clicks',0))} cliques e CTR de {ctr(perf.get('ctr_percent'))}.\n"
   +(("\nDesempenho por espaço:\n"+"\n".join(space_lines)+"\n") if space_lines else "")
   +(("\nDesempenho por dia:\n"+"\n".join(day_lines)+"\n") if day_lines else "")
   +"\nMetodologia de medição: a impressão é contabilizada quando pelo menos 50% do banner permanece visível por 1 segundo contínuo; "
   "o clique é contabilizado uma única vez por acesso válido ao link do anúncio. Acessos repetidos pelo mesmo registro e robôs evidentes não são contabilizados. "
   "O CTR corresponde aos cliques divididos pelas impressões.\n\n"
   f"O desempenho também pode ser consultado na área \"Acompanhar solicitação\" do site, com o código {row['code']} e o e-mail cadastrado. "
   "Para uma nova veiculação, envie uma nova solicitação, sujeita à disponibilidade.\n\nSocialLink")
  return f"[SocialLink] Relatório final da veiculação {row['code']}",body
 if kind=="rejection":
  body=("Prezado(a),\n\nA sua solicitação de publicidade no SocialLink não foi aprovada.\n\n"+summary+"\n"
   +(f"\nMotivo: {reason}\n" if reason else "")
   +"\nO período reservado foi liberado. Uma nova solicitação poderá ser enviada com o banner ajustado, "
   "sujeita à disponibilidade.\n\nSocialLink")
  return f"[SocialLink] Solicitação {row['code']} não aprovada",body
 if kind=="expiry_no_decision":
  body=("Prezado(a),\n\nA sua solicitação de publicidade no SocialLink foi encerrada por decurso do prazo de análise, "
   "e o período reservado foi liberado.\n\n"+summary+"\n\n"
   "Uma nova solicitação poderá ser enviada, sujeita à disponibilidade.\n\nSocialLink")
  return f"[SocialLink] Solicitação {row['code']} encerrada e período liberado",body
 body=("Prezado(a),\n\nO pagamento da sua solicitação de publicidade no SocialLink não foi identificado dentro do prazo de 48 horas. "
  "A reserva foi cancelada e o período liberado.\n\n"+summary+"\n\n"
  "Uma nova solicitação poderá ser enviada, sujeita à disponibilidade.\n\nSocialLink")
 return f"[SocialLink] Reserva {row['code']} cancelada por falta de pagamento",body
def enqueue_ad_email(db,row,kind,reason=None):
 cur=db.execute("""INSERT OR IGNORE INTO email_outbox(code,kind,dedupe_key,recipient,reason,status,attempts,created_at)
  VALUES (?,?,?,?,?,'queued',0,?)""",
  (row["code"],kind,f"{row['code']}:{kind}",row["advertiser_email"],reason,
   datetime.now(timezone.utc).isoformat()))
 return cur.rowcount>0
def enqueue_online_campaign_emails(db,now=None):
 """Quando a veiculação paga começa, enfileira uma única vez o aviso de
 anúncio online. Campanha agendada ou encerrada não recebe esse aviso."""
 queued=0
 for row in list(db.execute("SELECT * FROM reservations WHERE status IN ('paid','published')")):
  if ad_derived_status(row,now=now)=="online" and enqueue_ad_email(db,row,"campaign_online"): queued+=1
 return queued
def enqueue_finished_campaign_reports(db,today=None):
 """Ao fim da veiculação paga, enfileira uma única vez o relatório final
 para o e-mail cadastrado do anunciante."""
 queued=0
 for row in list(db.execute("SELECT * FROM reservations WHERE status IN ('paid','published')")):
  if ad_campaign_finished(row,today=today) and enqueue_ad_email(db,row,"final_report"): queued+=1
 return queued
def ad_send_email(recipient,subject,body,attachment_path=None):
 """Retorna 'sent', 'not_configured' ou levanta exceção sanitizada pelo chamador."""
 host=os.getenv("SMTP_HOST","")
 if host:
  msg=EmailMessage(); msg["Subject"]=subject
  msg["From"]=os.getenv("SMTP_FROM","sociallink@localhost"); msg["To"]=recipient
  msg.set_content(body)
  if attachment_path and Path(attachment_path).is_file():
   data=Path(attachment_path).read_bytes()
   suffix=Path(attachment_path).suffix.lstrip(".").lower()
   if suffix=="csv": maintype,subtype=("text","csv")
   else: maintype,subtype=("image",suffix.replace("jpg","jpeg") or "png")
   msg.add_attachment(data,maintype=maintype,subtype=subtype,filename=Path(attachment_path).name)
  with smtplib.SMTP(host,int(os.getenv("SMTP_PORT","587")),timeout=15) as smtp:
   if os.getenv("SMTP_STARTTLS","1")=="1": smtp.starttls()
   if os.getenv("SMTP_USER"): smtp.login(os.getenv("SMTP_USER"),os.getenv("SMTP_PASSWORD",""))
   smtp.send_message(msg)
  return "sent"
 webhook=os.getenv("AD_NOTIFICATION_WEBHOOK_URL","")
 if webhook:
  payload={"type":"sociallink_advertiser_email","to":recipient,"subject":subject,"body":body}
  if attachment_path and Path(attachment_path).is_file() and Path(attachment_path).suffix.lower()==".csv":
   payload["attachment_filename"]=Path(attachment_path).name
   payload["attachment_csv"]=Path(attachment_path).read_text(encoding="utf-8")
  req=urllib.request.Request(webhook,data=json.dumps(payload).encode(),
   headers={"Content-Type":"application/json","Authorization":"Bearer "+os.getenv("AD_NOTIFICATION_WEBHOOK_TOKEN","")})
  with urllib.request.urlopen(req,timeout=10): return "sent"
 return "not_configured"
def process_email_outbox(db):
 """Envia e-mails pendentes. O prazo de pagamento só começa no envio efetivo
 das instruções de aprovação; sem provedor/chave Pix, nada é fingido."""
 sent=0
 rows=list(db.execute("SELECT * FROM email_outbox WHERE status IN ('queued','failed','not_configured') ORDER BY id"))
 for entry in rows:
  row=db.execute("SELECT * FROM reservations WHERE code=?",(entry["code"],)).fetchone()
  if not row: continue
  if entry["kind"]=="approval" and not os.getenv("AD_PIX_KEY",""):
   db.execute("UPDATE email_outbox SET status='not_configured',last_error='pix_key_not_configured' WHERE id=?",(entry["id"],))
   continue
  subject,body=ad_email_content(entry["kind"],row,entry["reason"],db=db)
  attachment=None
  if entry["kind"]=="final_report":
   attachment=ad_final_report_csv(db,row)
  if entry["kind"]=="approval" and row["creative_files_json"]:
   try:
    files=json.loads(row["creative_files_json"])
    for kind in ("desktop","mobile","lateral"):
     if files.get(kind,{}).get("path"): attachment=files[kind]["path"]; break
   except Exception: attachment=None
  try:
   result=ad_send_email(entry["recipient"],subject,body,attachment)
  except Exception as exc:
   db.execute("UPDATE email_outbox SET status='failed',attempts=attempts+1,last_error=? WHERE id=?",
    (type(exc).__name__,entry["id"])); continue
  if result=="not_configured":
   db.execute("UPDATE email_outbox SET status='not_configured',last_error='email_provider_not_configured' WHERE id=?",(entry["id"],))
   continue
  now=datetime.now(timezone.utc)
  db.execute("UPDATE email_outbox SET status='sent',attempts=attempts+1,sent_at=?,last_error=NULL WHERE id=?",
   (now.isoformat(),entry["id"])); sent+=1
  if entry["kind"]=="approval" and row["status"]=="pending_payment" and not row["pix_sent_at"]:
   deadline=(now+timedelta(hours=AD_PAYMENT_TOLERANCE_HOURS)).isoformat()
   db.execute("UPDATE reservations SET pix_sent_at=?,expires_at=? WHERE id=?",(now.isoformat(),deadline,row["id"]))
 return sent

def create_ad_reservation(payload,creative_files_data=None):
 """Registra a solicitação com banner para análise. Não simula pagamento:
 aprovado o banner, as instruções via Pix são enviadas ao e-mail informado;
 confirmado o pagamento, o banner é liberado para veiculação."""
 if not payload.accept_rules: raise HTTPException(400,"É necessário aceitar as regras de veiculação do anúncio.")
 if len(payload.contact_name.strip())<2: raise HTTPException(400,"Informe o nome completo do responsável.")
 if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",payload.email): raise HTTPException(400,"O e-mail informado é inválido.")
 for url in (payload.creative_url,payload.creative_mobile_url,payload.creative_lateral_url,payload.landing_url):
  if url and not https_url(url): raise HTTPException(400,"Informe URLs HTTPS para a página de destino.")
 try: start=date.fromisoformat(payload.start_date)
 except ValueError: raise HTTPException(400,"A data de início informada é inválida.")
 if payload.country!=AD_COUNTRY: raise HTTPException(400,"A tabela de valores vigente é válida somente para veiculação no Brasil.")
 items=normalize_ad_items(payload)
 if start not in next_weeks(ad_booking_horizon(items)):
  raise HTTPException(400,"A data de início está fora da janela de reserva deste formato. Selecione uma data disponível no calendário.")
 total=sum(i["total_brl"] for i in items); req=ad_requirements(items)
 creative_files={}
 if creative_files_data is not None:
  for kind,required in req.items():
   data=creative_files_data.get(kind)
   if required and not data: raise HTTPException(400,f"Envie o arquivo do {AD_UPLOAD_SPECS[kind][3].lower()} para análise.")
   if data: creative_files[kind]=validate_creative_file(kind,data)
 else:
  if req["desktop"] and not (payload.creative_url or "").strip(): raise HTTPException(400,"Envie o arquivo do banner inferior (desktop) para análise.")
  if req["mobile"] and not (payload.creative_mobile_url or "").strip(): raise HTTPException(400,"Envie o arquivo do banner inferior (dispositivos móveis) para análise.")
  if req["lateral"] and not (payload.creative_lateral_url or "").strip() and not (payload.creative_url or "").strip():
   raise HTTPException(400,"Envie o arquivo do banner lateral para análise.")
 if not (payload.landing_url or "").strip(): raise HTTPException(400,"Informe a URL de destino do anúncio.")
 rid=secrets.token_hex(12); _raw=secrets.token_hex(8).upper(); code="SL-"+"-".join(_raw[i:i+4] for i in range(0,16,4))
 email_hash=hashlib.sha256(payload.email.strip().lower().encode()).hexdigest()
 saved_dir=None
 if creative_files_data:
  saved_dir=AD_UPLOAD_DIR/code; saved_dir.mkdir(parents=True,exist_ok=True)
  for kind,meta in creative_files.items():
   filename=kind+meta["extension"]; (saved_dir/filename).write_bytes(creative_files_data[kind])
   meta["filename"]=filename; meta["path"]=str(saved_dir/filename)
 db=ads_db()
 try:
  db.execute("BEGIN IMMEDIATE")
  release_expired_holds(db)
  for item in items:
   weeks=[start+timedelta(days=7*i) for i in range(item["weeks"])]
   if any(occupied(db,item["space"],payload.country,w) for w in weeks):
    raise HTTPException(409,"Um dos espaços selecionados já está reservado em uma das semanas do período escolhido.")
  expires=datetime.now(timezone.utc)+timedelta(hours=AD_REVIEW_HOLD_HOURS)
  db.execute("""INSERT INTO reservations(id,code,email_hash,company,country,space,start_date,weeks,total_brl,status,creative_url,landing_url,payment_url,created_at,expires_at,creative_mobile_url,advertiser_email,contact_name,items_json,creative_files_json)
   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
   (rid,code,email_hash,payload.company.strip(),AD_COUNTRY,"+".join(i["space"] for i in items),start.isoformat(),
    max(i["weeks"] for i in items),total,"pending_review",payload.creative_url,payload.landing_url,None,
    datetime.now(timezone.utc).isoformat(),expires.isoformat(),payload.creative_mobile_url,
    payload.email.strip().lower(),payload.contact_name.strip(),json.dumps(items),json.dumps(creative_files)))
  for item in items:
   physical=["inferior","lateral"] if item["space"]=="pacote" else [item["space"]]
   for sp in physical:
    for i in range(item["weeks"]):
     db.execute("INSERT INTO cells VALUES (?,?,?,?)",(sp,AD_COUNTRY,(start+timedelta(days=7*i)).isoformat(),rid))
  enqueue_ad_email(db,{"code":code,"advertiser_email":payload.email.strip().lower()},"receipt")
  db.commit()
 except Exception:
  db.rollback()
  if saved_dir: shutil.rmtree(saved_dir,ignore_errors=True)
  raise
 finally: db.close()
 db=ads_db(); process_email_outbox(db); db.commit()
 receipt_row=db.execute("SELECT status FROM email_outbox WHERE code=? AND kind='receipt'",(code,)).fetchone(); db.close()
 notification=notify_ad_request(code,payload.contact_name.strip(),payload.company.strip(),payload.email.strip().lower(),
  AD_COUNTRY,items,start,total,payload.creative_url,payload.creative_mobile_url,payload.landing_url,creative_files)
 return {"code":code,"status":"pending_review","items":items,"weeks":max(i["weeks"] for i in items),"total_brl":total,"currency":"BRL",
  "start_date":start.isoformat(),"payment_url":None,"review_deadline":expires.isoformat(),"review_hold_hours":AD_REVIEW_HOLD_HOURS,"payment_tolerance_hours":AD_PAYMENT_TOLERANCE_HOURS,
  "creative_files":{k:{x:v for x,v in m.items() if x!="path"} for k,m in creative_files.items()},
  "receipt_email_status":receipt_row["status"] if receipt_row else None,
  "next_step":"A confirmação de recebimento, com as regras da contratação e as instruções de acompanhamento, será enviada para o e-mail registrado. Após o envio, o anúncio ficará sujeito à análise por até 48 horas, período em que a vaga selecionada permanecerá reservada. Caso seja aprovado, enviaremos ao e-mail informado o comprovante de aprovação e as instruções de pagamento via Pix, e a vaga permanecerá reservada por mais 48 horas para a confirmação do pagamento. Após o pagamento via Pix, informe o pagamento na área “Acompanhar solicitação”. A confirmação do pagamento e a ativação do anúncio serão realizadas em até 24 horas contadas desse aviso, após a conferência do recebimento. Confirmado o pagamento, o banner será liberado para veiculação no período reservado. Se a confirmação e a ativação ocorrerem depois do início contratado por atraso da operação, o término da veiculação será prorrogado pelo tempo correspondente, conforme as regras de compensação informadas no acompanhamento. Ao término do período de veiculação escolhido, o relatório final de desempenho, com impressões, cliques e CTR, será enviado automaticamente para o e-mail registrado na solicitação. Se o anúncio não for aprovado ou o pagamento não for confirmado no prazo, a reserva será cancelada, o período será liberado e a comunicação será enviada por e-mail.",
  "notification":notification}
@app.post("/ads/checkout")
def ads_checkout(payload:AdCheckout,request:Request):
 require_advertiser_portal(); rate_limit(request); return create_ad_reservation(payload)
@app.post("/ads/checkout-upload")
async def ads_checkout_upload(request:Request,contact_name:str=Form(...),company:str=Form(""),email:str=Form(...),
 country:str=Form("BR"),start_date:str=Form(...),items_json:str=Form(...),landing_url:str=Form(...),
 accept_rules:bool=Form(False),creative_desktop:UploadFile|None=File(None),
 creative_mobile:UploadFile|None=File(None),creative_lateral:UploadFile|None=File(None)):
 require_advertiser_portal(); rate_limit(request)
 try: items=[AdItem(**i) for i in json.loads(items_json)]
 except Exception: raise HTTPException(400,"Selecione o formato e o período na tabela.")
 payload=AdCheckout(contact_name=contact_name,company=company,email=email,country=country,
  start_date=start_date,items=items,landing_url=landing_url,accept_rules=accept_rules)
 files={}
 for kind,upload in (("desktop",creative_desktop),("mobile",creative_mobile),("lateral",creative_lateral)):
  if upload is not None and upload.filename:
   data=await upload.read(AD_UPLOAD_SPECS[kind][2]*1024+1)
   if data: files[kind]=data
 return create_ad_reservation(payload,files)
class AdStatus(BaseModel): code:str=Field(max_length=30); email:str=Field(max_length=160)
_ad_status_hits:dict[str,deque[float]]=defaultdict(deque)
def normalize_ad_code(value):
 code=re.sub(r"\s+","",str(value or "")).upper()
 raw=code[2:].replace("-","") if code.startswith("SL") else ""
 if re.fullmatch(r"[0-9A-F]{16}",raw): return "SL-"+"-".join(raw[i:i+4] for i in range(0,16,4))
 return code
def ad_status_rate_limit(request:Request,limit=30):
 ip=request.client.host if request.client else "unknown"; now=time.monotonic(); bucket=_ad_status_hits[ip]
 while bucket and bucket[0]<now-3600: bucket.popleft()
 if len(bucket)>=limit: raise HTTPException(429,"Muitas consultas. Aguarde um pouco e tente de novo.")
 bucket.append(now)
@app.post("/ads/status")
def ads_status(payload:AdStatus,request:Request):
 require_advertiser_portal(); ad_status_rate_limit(request)
 db=ads_db(); release_expired_holds(db); db.commit(); row=db.execute("SELECT * FROM reservations WHERE code=?",(normalize_ad_code(payload.code),)).fetchone()
 performance=ad_performance(db,row["code"]) if row else None; db.close()
 if not row or not hmac.compare_digest(row["email_hash"],hashlib.sha256(payload.email.strip().lower().encode()).hexdigest()):
  raise HTTPException(404,"Solicitação não encontrada.")
 derived=ad_derived_status(row); finished=derived=="finished"
 return {"code":row["code"],"status":derived,"derived_status":derived,"stored_status":row["status"],
 "campaign_finished":finished,**ad_schedule_payload(row),"country":row["country"],"space":row["space"],
 "items":json.loads(row["items_json"]) if row["items_json"] else [{"space":row["space"],"weeks":row["weeks"],"total_brl":row["total_brl"]}],
 "start_date":row["start_date"],"weeks":row["weeks"],"total_brl":row["total_brl"],"currency":"BRL","payment_url":row["payment_url"],"expires_at":row["expires_at"],"payment_deadline":row["expires_at"] if row["status"]=="pending_payment" else None,"payment_tolerance_hours":AD_PAYMENT_TOLERANCE_HOURS,"performance":performance}
@app.post("/ads/payment-reported")
def ads_payment_reported(payload:AdStatus,request:Request):
 """Registra o aviso do anunciante e inicia o prazo formal de 24 horas
 para conferência, confirmação e ativação manual. Não confirma o Pix."""
 require_advertiser_portal(); ad_status_rate_limit(request)
 db=ads_db(); first_report=False; notification=None
 try:
  db.execute("BEGIN IMMEDIATE"); release_expired_holds(db)
  row=db.execute("SELECT * FROM reservations WHERE code=?",(normalize_ad_code(payload.code),)).fetchone()
  if not row or not hmac.compare_digest(row["email_hash"],hashlib.sha256(payload.email.strip().lower().encode()).hexdigest()):
   raise HTTPException(404,"Solicitação não encontrada.")
  if row["status"] not in ("pending_payment","paid","published"):
   raise HTTPException(409,"O pagamento só pode ser informado após a aprovação da solicitação.")
  if row["status"]=="pending_payment" and not row["payment_reported_at"]:
   reported_at=datetime.now(timezone.utc).isoformat()
   db.execute("UPDATE reservations SET payment_reported_at=? WHERE id=? AND payment_reported_at IS NULL",(reported_at,row["id"]))
   first_report=True
  db.commit()
  fresh=db.execute("SELECT * FROM reservations WHERE id=?",(row["id"],)).fetchone()
  schedule=ad_schedule_payload(fresh)
  if first_report:
   notification=notify_payment_reported(fresh,schedule["payment_reported_at"],schedule["activation_deadline"])
  derived=ad_derived_status(fresh)
  return {"code":fresh["code"],"status":derived,"derived_status":derived,"stored_status":fresh["status"],
   **schedule,"notification":notification}
 except Exception:
  db.rollback(); raise
 finally: db.close()
def ad_format_duration_pt(seconds):
 seconds=max(0,int(seconds)); days,rem=divmod(seconds,86400); hours,rem=divmod(rem,3600); minutes,secs=divmod(rem,60)
 parts=[]
 if days: parts.append(f"{days} dia(s)")
 if hours: parts.append(f"{hours} hora(s)")
 if minutes: parts.append(f"{minutes} minuto(s)")
 if secs or not parts: parts.append(f"{secs} segundo(s)")
 return " e ".join(parts) if len(parts)<=2 else ", ".join(parts[:-1])+" e "+parts[-1]
def ad_compensable_delay_seconds(row,activated_at):
 """Atraso imputável à operação: aviso até o início compensa desde o início;
 aviso depois do início só compensa o excesso além das 24 horas do aviso."""
 if not row["payment_reported_at"]: return 0
 start_at=ad_campaign_start_at(row)
 if not start_at: return 0
 reported=datetime.fromisoformat(row["payment_reported_at"].replace("Z","+00:00"))
 if reported.tzinfo is None: reported=reported.replace(tzinfo=timezone.utc)
 reported=reported.astimezone(AD_TZ); activated=activated_at.astimezone(AD_TZ)
 reference=start_at if reported<=start_at else reported+timedelta(hours=24)
 return max(0,int((activated-reference).total_seconds()))
def ad_extension_conflict(db,row,extension_seconds):
 """True se prorrogar ocuparia espaço já reservado por outra solicitação
 pendente ou confirmada, sem sobrepor campanhas silenciosamente."""
 if extension_seconds<=0: return False
 start_at=ad_campaign_start_at(row); original_end=ad_campaign_original_end_exclusive_at(row)
 if not start_at or not original_end: return False
 extension_end=original_end+timedelta(seconds=extension_seconds)
 own_spaces=set()
 for item in ad_items_of(row):
  own_spaces.update(("inferior","lateral") if item.get("space")=="pacote" else (item.get("space"),))
 for other in db.execute("SELECT * FROM reservations WHERE id<>? AND status IN ('pending_review','pending_payment','paid','published')",(row["id"],)):
  other_start=ad_campaign_start_at(other)
  if not other_start: continue
  for item in ad_items_of(other):
   physical=("inferior","lateral") if item.get("space")=="pacote" else (item.get("space"),)
   if not own_spaces.intersection(physical): continue
   other_end=other_start+timedelta(days=7*int(item.get("weeks",0)),
    seconds=int(other["campaign_extension_seconds"] or 0) if other["status"] in ("paid","published") else 0)
   if other_start<extension_end and original_end<other_end: return True
 return False
def persist_payment_event(db,provider,external_event_id,payload,external_payment_id=None,code=None):
 """Arquitetura do futuro webhook Pix: validar assinatura no provedor,
 persistir o evento de forma idempotente e responder rapidamente; depois
 processar pela mesma apply_payment_confirmation, sem depender da hospedagem."""
 cur=db.execute("""INSERT OR IGNORE INTO payment_events(provider,external_event_id,external_payment_id,code,payload_json,received_at)
  VALUES(?,?,?,?,?,?)""",(provider,external_event_id,external_payment_id,code,json.dumps(payload,ensure_ascii=False),datetime.now(timezone.utc).isoformat()))
 return cur.rowcount==1
def apply_payment_confirmation(db,row,now=None,provider=None,external_id=None):
 """Transição única de confirmação/ativação, reutilizável pela administração
 e, futuramente, por webhook autenticado de provedor Pix. Idempotente pelo
 código da solicitação e pelo ID externo do pagamento, quando informado."""
 now=now or datetime.now(timezone.utc)
 if external_id:
  other=db.execute("SELECT code FROM reservations WHERE payment_external_id=? AND id<>?",(external_id,row["id"])).fetchone()
  if other: raise HTTPException(409,"Pagamento já associado a outra solicitação.")
 if row["status"]=="pending_payment":
  compensable=ad_compensable_delay_seconds(row,now)
  conflict=ad_extension_conflict(db,row,compensable)
  extension=0 if conflict else compensable
  pending=compensable if conflict else 0
  compensation_status="pending_conflict" if conflict else ("granted" if extension else "none")
  db.execute("""UPDATE reservations SET status='paid',paid_at=?,activated_at=?,expires_at=NULL,
   payment_provider=COALESCE(?,payment_provider),payment_external_id=COALESCE(?,payment_external_id),
   campaign_extension_seconds=?,compensation_pending_seconds=?,compensation_status=?
   WHERE id=?""",(now.isoformat(),now.isoformat(),provider,external_id,extension,pending,compensation_status,row["id"]))
 elif row["status"] in ("paid","published"):
  db.execute("""UPDATE reservations SET paid_at=COALESCE(paid_at,?),activated_at=COALESCE(activated_at,?),
   payment_provider=COALESCE(payment_provider,?),payment_external_id=COALESCE(payment_external_id,?)
   WHERE id=?""",(now.isoformat(),now.isoformat(),provider,external_id,row["id"]))
 else:
  raise HTTPException(409,"O pagamento só pode ser confirmado após a aprovação e dentro do prazo de 48 horas do envio das instruções.")
 paid_row=db.execute("SELECT * FROM reservations WHERE id=?",(row["id"],)).fetchone()
 enqueue_ad_email(db,paid_row,"payment_confirmed")
 if ad_derived_status(paid_row)=="online": enqueue_ad_email(db,paid_row,"campaign_online")
 return paid_row
def ad_reservation_action(code,action,reason=None):
 """Transições administrativas da reserva, sempre em transação exclusiva.
 Aprovar gera o e-mail com comprovante e Pix; o prazo de 48 horas corre do envio; confirmar o pagamento
 trava o inventário; rejeitar ou expirar remove as células e libera a vaga."""
 db=ads_db()
 try:
  db.execute("BEGIN IMMEDIATE")
  release_expired_holds(db)
  row=db.execute("SELECT * FROM reservations WHERE code=?",(code.strip().upper(),)).fetchone()
  if not row: raise HTTPException(404,"Solicitação não encontrada.")
  now=datetime.now(timezone.utc); status=row["status"]; expires_at=row["expires_at"]
  if action=="approve":
   if status=="pending_review":
    # Prazo de pagamento só começa no envio efetivo das instruções (outbox).
    expires_at=None
    db.execute("UPDATE reservations SET status='pending_payment',approved_at=?,expires_at=NULL WHERE id=?",
     (now.isoformat(),row["id"])); status="pending_payment"
    enqueue_ad_email(db,row,"approval")
   elif status!="pending_payment":
    raise HTTPException(409,"A solicitação não está aguardando análise.")
  elif action=="confirm-payment":
   paid_row=apply_payment_confirmation(db,row,now=now,provider="manual")
   status=paid_row["status"]; expires_at=None
  elif action=="reject":
   if status in ("pending_review","pending_payment"):
    db.execute("DELETE FROM cells WHERE reservation_id=?",(row["id"],))
    db.execute("UPDATE reservations SET status='rejected',expires_at=NULL WHERE id=?",(row["id"],))
    status="rejected"; expires_at=None; enqueue_ad_email(db,row,"rejection",reason)
   elif status!="rejected":
    raise HTTPException(409,"A solicitação não pode ser rejeitada neste estado.")
  else: raise HTTPException(400,"Ação inválida.")
  db.commit()
  process_email_outbox(db); db.commit()
  fresh=db.execute("SELECT * FROM reservations WHERE id=?",(row["id"],)).fetchone()
  if fresh: expires_at=fresh["expires_at"]; status=fresh["status"]
  derived=ad_derived_status(fresh) if fresh else status
  email_row=db.execute("SELECT status FROM email_outbox WHERE code=? ORDER BY id DESC LIMIT 1",(row["code"],)).fetchone()
  return {"code":row["code"],"status":derived,"derived_status":derived,"stored_status":status,
   **(ad_schedule_payload(fresh) if fresh else {}),
   "expires_at":expires_at,"email_status":email_row["status"] if email_row else None,
   "payment_deadline":expires_at if status=="pending_payment" else None,
   "payment_tolerance_hours":AD_PAYMENT_TOLERANCE_HOURS}
 except Exception:
  db.rollback(); raise
 finally: db.close()
@app.post("/ads/reservations/{code}/approve")
def ads_approve(code:str,x_admin_token:str|None=Header(default=None)):
 require_admin(x_admin_token); return ad_reservation_action(code,"approve")
@app.post("/ads/reservations/{code}/confirm-payment")
def ads_confirm_payment(code:str,x_admin_token:str|None=Header(default=None)):
 require_admin(x_admin_token); return ad_reservation_action(code,"confirm-payment")
@app.post("/ads/reservations/{code}/reject")
def ads_reject(code:str,payload:dict|None=Body(default=None),x_admin_token:str|None=Header(default=None)):
 require_admin(x_admin_token)
 reason=str((payload or {}).get("reason") or "").strip()[:300] or None
 return ad_reservation_action(code,"reject",reason)
@app.post("/ads/cleanup")
def ads_cleanup(x_admin_token:str|None=Header(default=None)):
 """Rotina para agendador externo: expira reservas vencidas e libera vagas."""
 require_admin(x_admin_token); db=ads_db()
 try:
  db.execute("BEGIN IMMEDIATE"); released=release_expired_holds(db); db.commit()
  sent=process_email_outbox(db); db.commit()
  reports=list(db.execute("SELECT status,COUNT(*) n FROM email_outbox WHERE kind='final_report' GROUP BY status"))
  online=list(db.execute("SELECT status,COUNT(*) n FROM email_outbox WHERE kind='campaign_online' GROUP BY status"))
 finally: db.close()
 return {"released_reservations":released,"emails_sent":sent,
  "campaign_online_emails":{r["status"]:r["n"] for r in online},
  "final_reports":{r["status"]:r["n"] for r in reports}}
async def ads_cleanup_loop():
 while True:
  await asyncio.sleep(60)
  try:
   db=ads_db()
   try:
    db.execute("BEGIN IMMEDIATE"); release_expired_holds(db); db.commit(); process_email_outbox(db); db.commit()
   finally: db.close()
  except Exception: log.info("ad reservation cleanup failed")
@app.get("/ads/report")
def ads_report(x_admin_token:str|None=Header(default=None)):
 require_admin(x_admin_token); db=ads_db(); release_expired_holds(db); db.commit()
 rows=[]
 for r in db.execute("SELECT code,contact_name,company,advertiser_email,country,space,start_date,weeks,total_brl,status,creative_url,creative_mobile_url,landing_url,created_at,expires_at,approved_at,paid_at,payment_reported_at,activated_at,payment_provider,campaign_extension_seconds,compensation_pending_seconds,compensation_status,items_json,creative_files_json FROM reservations ORDER BY created_at DESC LIMIT 100"):
  row=dict(r); row["items"]=json.loads(row.pop("items_json")) if row.get("items_json") else []
  row["creative_files"]={k:{x:v for x,v in m.items() if x!="path"} for k,m in (json.loads(row.pop("creative_files_json")) if row.get("creative_files_json") else {}).items()}
  row["performance"]=ad_performance(db,row["code"])
  row["derived_status"]=ad_derived_status(r)
  row["campaign_finished"]=row["derived_status"]=="finished"
  row.update(ad_schedule_payload(r))
  rows.append(row)
 outbox=[dict(r) for r in db.execute("SELECT code,kind,status,attempts,last_error,created_at,sent_at FROM email_outbox ORDER BY id DESC LIMIT 100")]
 house_ads=[{**{k:v for k,v in ad.items() if k!="destination_url"},"destination_url":ad["destination_url"],
  "performance":ad_performance(db,ad["code"])} for ad in HOUSE_ADS.values()] if 'HOUSE_ADS' in globals() else []
 db.close(); return {"advertiser_portal_enabled":advertiser_portal_enabled(),"house_ads":house_ads,
  "reservations":rows,"email_outbox":outbox,"persistence":"SQLite local; no Render gratuito pode zerar em reinício/deploy até conectar banco persistente"}

# ---------------- Veiculação e medição de impressões/cliques ----------------
# Padrão consagrado dos ad servers (zonas, campanha vigente, token assinado,
# impressão visível, clique via redirect próprio), sem servidor/banco extra:
# eventos ficam no mesmo SQLite, sem IP bruto, cookie ou dado do visitante.
AD_TZ=ZoneInfo("America/Sao_Paulo")
AD_TOKEN_TTL_SECONDS=1800
_AD_EPHEMERAL_SECRET=secrets.token_bytes(32)
_ad_hits:dict[str,deque[float]]=defaultdict(deque)
AD_BOT_RE=re.compile(r"bot|crawler|spider|headless|phantom|slurp|bingpreview|facebookexternalhit|whatsapp|telegrambot|discordbot|python-requests|curl/|wget/",re.I)
def ad_today(): return datetime.now(AD_TZ).date()
def ad_tracking_secret():
 env=os.getenv("AD_TRACKING_SECRET","")
 return env.encode() if env else _AD_EPHEMERAL_SECRET
def ad_rate_limit(request:Request,limit=240):
 ip=request.client.host if request.client else "unknown"; now=time.monotonic(); bucket=_ad_hits[ip]
 while bucket and bucket[0]<now-3600: bucket.popleft()
 if len(bucket)>=limit: raise HTTPException(429,"Muitas solicitações. Aguarde um pouco e tente de novo.")
 bucket.append(now)
def ad_is_bot(request:Request): return bool(AD_BOT_RE.search(request.headers.get("user-agent","")))
def ad_make_token(code,space):
 payload={"c":code,"s":space,"n":secrets.token_hex(16),"exp":int(time.time())+AD_TOKEN_TTL_SECONDS}
 body=base64.urlsafe_b64encode(json.dumps(payload,separators=(",",":")).encode()).decode().rstrip("=")
 sig=hmac.new(ad_tracking_secret(),body.encode(),hashlib.sha256).hexdigest()
 return f"{body}.{sig}"
def ad_parse_token(token):
 try:
  body,sig=token.split(".",1)
  expected=hmac.new(ad_tracking_secret(),body.encode(),hashlib.sha256).hexdigest()
  if not hmac.compare_digest(sig,expected): return None
  payload=json.loads(base64.urlsafe_b64decode(body+"="*(-len(body)%4)))
  if payload.get("s") not in ("inferior","lateral") or not payload.get("c") or not payload.get("n"): return None
  if int(payload.get("exp",0))<int(time.time()): return None
  return payload
 except Exception: return None
def ad_items_of(row):
 try: items=json.loads(row["items_json"]) if row["items_json"] else []
 except Exception: items=[]
 return items or [{"space":row["space"],"weeks":row["weeks"],"total_brl":row["total_brl"]}]
def ad_campaign_start_at(row):
 try: start=date.fromisoformat(row["start_date"])
 except Exception: return None
 return datetime(start.year,start.month,start.day,tzinfo=AD_TZ)
def ad_campaign_original_end_exclusive_at(row):
 start_at=ad_campaign_start_at(row)
 if not start_at: return None
 ends=[start_at+timedelta(days=7*int(item.get("weeks",0))) for item in ad_items_of(row)]
 return max(ends) if ends else None
def ad_campaign_end_exclusive_at(row):
 original=ad_campaign_original_end_exclusive_at(row)
 if not original: return None
 return original+timedelta(seconds=int(row["campaign_extension_seconds"] or 0))
def ad_derived_status(row,now=None):
 if row["status"]=="pending_payment" and row["payment_reported_at"]: return "payment_reported"
 if row["status"] not in ("paid","published"): return row["status"]
 start_at=ad_campaign_start_at(row); end_at=ad_campaign_end_exclusive_at(row)
 if not start_at or not end_at: return "paid_scheduled"
 current=now or datetime.now(AD_TZ)
 if current.tzinfo is None: current=current.replace(tzinfo=timezone.utc)
 current=current.astimezone(AD_TZ)
 if current<start_at: return "paid_scheduled"
 if current<end_at: return "online"
 return "finished"
def _ad_iso_sp(value):
 if not value: return None
 try:
  parsed=datetime.fromisoformat(str(value).replace("Z","+00:00"))
 except Exception: return value
 if parsed.tzinfo is None: parsed=parsed.replace(tzinfo=timezone.utc)
 return parsed.astimezone(AD_TZ).isoformat()
def ad_schedule_payload(row,now=None):
 start_at=ad_campaign_start_at(row); end_at=ad_campaign_end_exclusive_at(row)
 current=now or datetime.now(AD_TZ)
 if current.tzinfo is None: current=current.replace(tzinfo=timezone.utc)
 return {"server_time":current.astimezone(AD_TZ).isoformat(),"timezone":"America/Sao_Paulo",
  "campaign_start_at":start_at.isoformat() if start_at else None,
  "campaign_end_at":end_at.isoformat() if end_at else None,
  "campaign_original_end_at":ad_campaign_original_end_exclusive_at(row).isoformat() if ad_campaign_original_end_exclusive_at(row) else None,
  "campaign_end_date":(end_at-timedelta(seconds=1)).date().isoformat() if end_at else None,
  "campaign_extension_seconds":int(row["campaign_extension_seconds"] or 0),
  "compensation_pending_seconds":int(row["compensation_pending_seconds"] or 0),
  "compensation_status":row["compensation_status"] or "none",
  "review_deadline":_ad_iso_sp(row["expires_at"]) if row["status"]=="pending_review" else None,
  "payment_deadline_at":_ad_iso_sp(row["expires_at"]) if row["status"]=="pending_payment" else None,
  "payment_reported_at":_ad_iso_sp(row["payment_reported_at"]),
  "activation_deadline":_ad_iso_sp((datetime.fromisoformat(row["payment_reported_at"].replace("Z","+00:00"))+timedelta(hours=24)).isoformat()) if row["payment_reported_at"] else None,
  "paid_at":_ad_iso_sp(row["paid_at"]),"activated_at":_ad_iso_sp(row["activated_at"])}
def ad_campaign_end(row):
 try: start=date.fromisoformat(row["start_date"])
 except Exception: return None
 ends=[start+timedelta(days=7*int(item.get("weeks",0))-1,seconds=int(row["campaign_extension_seconds"] or 0)) for item in ad_items_of(row)]
 return max(ends) if ends else None
def ad_campaign_finished(row,today=None):
 if row["status"] not in ("paid","published"): return False
 end=ad_campaign_end(row)
 return bool(end and (today or ad_today())>end)
def ad_final_report_csv(db,row):
 """CSV diário do relatório final, gerado no envio a partir dos eventos."""
 perf=ad_performance(db,row["code"])
 path=Path(os.getenv("ADS_UPLOAD_DIR","/tmp/sociallink-ads-uploads"))/f"sociallink-relatorio-{row['code']}.csv"
 path.parent.mkdir(parents=True,exist_ok=True)
 lines=["data;impressoes;cliques;ctr_percentual"]
 for day,data in sorted(perf.get("by_day",{}).items()):
  ctr="" if data.get("ctr_percent") is None else str(data["ctr_percent"]).replace(".",",")
  lines.append(f"{day};{data.get('impressions',0)};{data.get('clicks',0)};{ctr}")
 lines.append(f"total;{perf.get('impressions',0)};{perf.get('clicks',0)};{'' if perf.get('ctr_percent') is None else str(perf['ctr_percent']).replace('.',',')}")
 path.write_text("\n".join(lines)+"\n",encoding="utf-8-sig")
 return str(path)
def ad_campaign_active(row,space,today=None):
 """Pago/publicado e dentro do período contratado, já com prorrogação."""
 if row["status"] not in ("paid","published"): return False
 start_at=ad_campaign_start_at(row)
 if not start_at: return False
 for item in ad_items_of(row):
  physical=("inferior","lateral") if item.get("space")=="pacote" else (item.get("space"),)
  if space not in physical: continue
  item_end=start_at+timedelta(days=7*int(item.get("weeks",0)),seconds=int(row["campaign_extension_seconds"] or 0))
  if today is not None:
   if start_at.date()<=today<(item_end-timedelta(seconds=1)).date()+timedelta(days=1): return True
  elif start_at<=datetime.now(AD_TZ)<item_end: return True
 return False
def ad_creative_paths(row,space):
 files={}
 try: files=json.loads(row["creative_files_json"]) if row["creative_files_json"] else {}
 except Exception: files={}
 code=row["code"]
 def uploaded(kind): return f"/ads/public-creative/{code}/{kind}" if kind in files else None
 if space=="inferior":
  return {"desktop":uploaded("desktop") or row["creative_url"],
          "mobile":uploaded("mobile") or row["creative_mobile_url"] or uploaded("desktop") or row["creative_url"]}
 return {"desktop":uploaded("lateral") or row["creative_url"]}
HOUSE_ADS={
 "inferior":{"code":"HOUSE-AI-PILL-INFERIOR","space":"inferior","kind":"house",
  "brand":"AI Pill","headline":"As notícias de IA do dia, em uma pílula.",
  "cta":"Assistir no YouTube","destination_url":"https://www.youtube.com/@AIPill"},
 "lateral":{"code":"HOUSE-AI-PILL-LATERAL","space":"lateral","kind":"house",
  "brand":"AI Pill","headline":"IA sem enrolação, todos os dias.",
  "cta":"Conhecer o canal","destination_url":"https://www.youtube.com/@AIPill"},
}
HOUSE_AD_BY_CODE={v["code"]:v for v in HOUSE_ADS.values()}
def house_ad_payload(space):
 ad=dict(HOUSE_ADS[space]); token=ad_make_token(ad["code"],space)
 ad["impression_token"]=token
 ad["click_path"]="/ads/click?token="+urllib.parse.quote(token)
 return ad
@app.get("/ads/active")
def ads_active(request:Request):
 ad_rate_limit(request,limit=600)
 db=ads_db(); release_expired_holds(db); db.commit()
 rows=list(db.execute("SELECT * FROM reservations WHERE status IN ('paid','published') ORDER BY paid_at DESC,created_at DESC"))
 db.close(); ads={}
 for space in ("inferior","lateral"):
  for row in rows:
   if not ad_campaign_active(row,space): continue
   images=ad_creative_paths(row,space)
   if not images.get("desktop"): continue
   token=ad_make_token(row["code"],space)
   ads[space]={"code":row["code"],"space":space,"kind":"paid","images":images,
    "impression_token":token,"click_path":"/ads/click?token="+urllib.parse.quote(token)}
   break
  if space not in ads: ads[space]=house_ad_payload(space)
 return {"ads":ads,"advertiser_portal_enabled":advertiser_portal_enabled()}
def ad_record_event(payload,event_type,request):
 if ad_is_bot(request): return False
 db=ads_db()
 try:
  if payload["c"] in HOUSE_AD_BY_CODE:
   if HOUSE_AD_BY_CODE[payload["c"]]["space"]!=payload["s"]: return False
  else:
   row=db.execute("SELECT * FROM reservations WHERE code=?",(payload["c"],)).fetchone()
   if not row or not ad_campaign_active(row,payload["s"]): return False
  nonce_hash=hashlib.sha256((event_type+":"+payload["n"]).encode()).hexdigest()
  now=datetime.now(AD_TZ)
  try:
   db.execute("INSERT INTO ad_events(code,space,event_type,day,created_at,nonce_hash) VALUES (?,?,?,?,?,?)",
    (payload["c"],payload["s"],event_type,now.date().isoformat(),now.isoformat(),nonce_hash))
   db.commit(); return True
  except sqlite3.IntegrityError:
   db.rollback(); return False
 finally: db.close()
class AdImpression(BaseModel): token:str=Field(max_length=500)
@app.post("/ads/impression")
def ads_impression(payload:AdImpression,request:Request):
 ad_rate_limit(request)
 parsed=ad_parse_token(payload.token)
 if not parsed: raise HTTPException(400,"Token inválido ou expirado.")
 return {"counted":ad_record_event(parsed,"impression",request)}
@app.get("/ads/click")
def ads_click(token:str,request:Request):
 ad_rate_limit(request)
 parsed=ad_parse_token(token)
 if not parsed: raise HTTPException(400,"Link inválido ou expirado.")
 house=HOUSE_AD_BY_CODE.get(parsed["c"])
 if house:
  if house["space"]!=parsed["s"]: raise HTTPException(400,"Link inválido ou expirado.")
  ad_record_event(parsed,"click",request)
  return RedirectResponse(house["destination_url"],status_code=302)
 db=ads_db(); row=db.execute("SELECT * FROM reservations WHERE code=?",(parsed["c"],)).fetchone(); db.close()
 if not row or not row["landing_url"] or not https_url(row["landing_url"]):
  raise HTTPException(400,"Link inválido ou expirado.")
 ad_record_event(parsed,"click",request)
 return RedirectResponse(row["landing_url"],status_code=302)
@app.get("/ads/public-creative/{code}/{kind}")
def ads_public_creative(code:str,kind:str,request:Request):
 """Arquivo público somente com campanha paga e vigente no espaço do arquivo."""
 ad_rate_limit(request,limit=600)
 if kind not in AD_UPLOAD_SPECS: raise HTTPException(404,"Arquivo não encontrado.")
 space="lateral" if kind=="lateral" else "inferior"
 db=ads_db(); row=db.execute("SELECT * FROM reservations WHERE code=?",(code.strip().upper(),)).fetchone(); db.close()
 if not row or not ad_campaign_active(row,space) or not row["creative_files_json"]:
  raise HTTPException(404,"Arquivo não encontrado.")
 meta=json.loads(row["creative_files_json"]).get(kind)
 if not meta or not Path(meta.get("path","")).is_file(): raise HTTPException(404,"Arquivo não encontrado.")
 return FileResponse(meta["path"],media_type=meta["content_type"],filename=meta["filename"])
def ad_performance(db,code):
 def agg(rows):
  imp=sum(r["n"] for r in rows if r["event_type"]=="impression")
  clk=sum(r["n"] for r in rows if r["event_type"]=="click")
  return {"impressions":imp,"clicks":clk,
   "ctr":round(clk/imp,4) if imp else None,
   "ctr_percent":round(clk/imp*100,2) if imp else None}
 total=agg(list(db.execute("SELECT event_type,COUNT(*) n FROM ad_events WHERE code=? GROUP BY event_type",(code,))))
 by_space={}
 for space in ("inferior","lateral"):
  by_space[space]=agg(list(db.execute(
   "SELECT event_type,COUNT(*) n FROM ad_events WHERE code=? AND space=? GROUP BY event_type",(code,space))))
 days={}
 for r in db.execute("SELECT day,event_type,COUNT(*) n FROM ad_events WHERE code=? GROUP BY day,event_type ORDER BY day",(code,)):
  days.setdefault(r["day"],[]).append(r)
 return {**total,"by_space":by_space,"by_day":{d:agg(rs) for d,rs in days.items()}}

class AdQuestion(BaseModel):
 contact_name:str=Field(min_length=2,max_length=120); email:str=Field(min_length=5,max_length=160)
 subject:str=Field(min_length=3,max_length=160); message:str=Field(min_length=5,max_length=3000)
def question_cross_reference(db,email):
 """Localiza internamente quem pergunta pelo e-mail já usado numa solicitação.
 Não é conta nem registro de usuário; nada disso é revelado a quem pergunta."""
 email=email.strip().lower()
 rows=list(db.execute("SELECT code,status FROM reservations WHERE advertiser_email=? ORDER BY created_at DESC",(email,)))
 if rows:
  return None,"identified_by_email","Solicitação(ões) localizada(s) pelo e-mail: "+", ".join(f"{r['code']} ({r['status']})" for r in rows[:5])
 return None,"not_identified","Nenhuma solicitação localizada para o e-mail informado"
def notify_question(code,contact_name,email,subject,message,reservation_code=None,advertiser_status=None,cross_reference=None):
 """Encaminha a dúvida internamente ao e-mail do Rodrigo (destinatário somente
 em variável secreta) ou ao webhook de automação, sem expor endereço no site."""
 payload={"type":"sociallink_ad_question","code":code,"contact_name":contact_name,
  "advertiser_email":email,"subject":subject,"message":message,
  "reservation_code":reservation_code,"advertiser_status":advertiser_status,
  "cross_reference":cross_reference,
  "manage":"Muse: responder ao e-mail informado; consultar /ads/questions com ADMIN_REPORT_TOKEN"}
 webhook=os.getenv("AD_NOTIFICATION_WEBHOOK_URL","")
 if webhook:
  try:
   req=urllib.request.Request(webhook,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json","Authorization":"Bearer "+os.getenv("AD_NOTIFICATION_WEBHOOK_TOKEN","")})
   with urllib.request.urlopen(req,timeout=10): return "webhook"
  except Exception: log.info("question notification webhook failed")
 recipient=os.getenv("AD_NOTIFY_EMAIL",""); host=os.getenv("SMTP_HOST","")
 if recipient and host:
  try:
   msg=EmailMessage();msg["Subject"]=f"[SocialLink] Dúvida sobre publicidade {code}: {subject}"
   msg["From"]=os.getenv("SMTP_FROM","sociallink@localhost");msg["To"]=recipient;msg["Reply-To"]=email
   msg.set_content(f"Dúvida sobre publicidade no SocialLink.\n\nNome: {contact_name}\nE-mail: {email}\nAssunto: {subject}\n\n{message}\n\nCódigo da dúvida: {code}\nReferência cruzada interna: {cross_reference or 'não localizada'}")
   with smtplib.SMTP(host,int(os.getenv("SMTP_PORT","587")),timeout=15) as smtp:
    if os.getenv("SMTP_STARTTLS","1")=="1": smtp.starttls()
    if os.getenv("SMTP_USER"): smtp.login(os.getenv("SMTP_USER"),os.getenv("SMTP_PASSWORD",""))
    smtp.send_message(msg)
   return "email"
  except Exception: log.info("question notification email failed")
 return "not_configured"
@app.post("/ads/question")
def ads_question(payload:AdQuestion,request:Request):
 require_advertiser_portal(); rate_limit(request)
 if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",payload.email): raise HTTPException(400,"O e-mail informado é inválido.")
 code="SL-D-"+secrets.token_hex(4).upper(); qid=secrets.token_hex(12)
 db=ads_db()
 try:
  reservation_code,advertiser_status,cross_reference=question_cross_reference(
   db,payload.email)
  db.execute("""INSERT INTO questions(id,code,contact_name,email,subject,message,status,created_at,
   reservation_code,advertiser_status,cross_reference) VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
   (qid,code,payload.contact_name.strip(),payload.email.strip().lower(),payload.subject.strip(),
    payload.message.strip(),"open",datetime.now(timezone.utc).isoformat(),
    reservation_code,advertiser_status,cross_reference)); db.commit()
 finally: db.close()
 notification=notify_question(code,payload.contact_name.strip(),payload.email.strip().lower(),
  payload.subject.strip(),payload.message.strip(),reservation_code,advertiser_status,cross_reference)
 return {"code":code,"status":"open","notification":notification,
  "next_step":"A resposta será encaminhada ao e-mail informado."}
@app.get("/ads/questions")
def ads_questions(x_admin_token: str|None=Header(None)):
 require_admin(x_admin_token); db=ads_db()
 rows=[dict(r) for r in db.execute("SELECT code,contact_name,email,subject,message,status,created_at,reservation_code,advertiser_status,cross_reference FROM questions ORDER BY created_at DESC LIMIT 100")]
 db.close(); return {"questions":rows}
@app.get("/ads/creative/{code}/{kind}")
def ads_creative(code:str,kind:str,x_admin_token: str|None=Header(None)):
 """Arquivo do banner enviado pelo anunciante, acessível somente à administração."""
 require_admin(x_admin_token)
 if kind not in AD_UPLOAD_SPECS: raise HTTPException(404,"Arquivo não encontrado.")
 db=ads_db(); row=db.execute("SELECT creative_files_json FROM reservations WHERE code=?",(code.strip().upper(),)).fetchone(); db.close()
 if not row or not row["creative_files_json"]: raise HTTPException(404,"Arquivo não encontrado.")
 meta=json.loads(row["creative_files_json"]).get(kind)
 if not meta or not Path(meta.get("path","")).is_file(): raise HTTPException(404,"Arquivo não encontrado.")
 return FileResponse(meta["path"],media_type=meta["content_type"],filename=meta["filename"])
