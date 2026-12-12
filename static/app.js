
const $=id=>document.getElementById(id);
/* Idioma da página pré-renderizada (/pt-br/, /en/, /es/). */
const LANG=(document.documentElement.lang||"pt-BR").toLowerCase().startsWith("en")?"en":(document.documentElement.lang||"").toLowerCase().startsWith("es")?"es":"pt";
const I18N={
 en:{incomplete:"That address does not look complete",https:"Enter an address starting with https://",badData:"That link contains data that is not accepted",unsupported:"Social network not supported",missingPost:" detected — the post link is missing",ready:" detected · ready to check",searching:"Searching…",download:"Download",checking:"Checking the post…",slow:"The server may take a few moments to respond…",copied:"Copied",manualCopy:"Manual copy needed",pasted:"Link pasted",pastedNext:"Select “Download” to continue.",pasteKeys:"Paste with the keyboard",pasteDenied:"The browser did not allow automatic clipboard reading. Select the field and use Paste or press Ctrl+V.",dlSelected:n=>`Download selected (${n})`,selectOne:"Select at least one image",dlFile:"Download file",selectImages:n=>`Select the images (${n})`,imageOf:n=>`Image ${n} of the post`,selectImage:n=>`Select image ${n}`,downloading:"Downloading",dlOne:"Download of the selected image started.",dlMany:n=>`Downloading ${n} images, one at a time. If the browser asks, allow multiple downloads.`,linkCopiedBody:"The direct file address was copied.",linkCopied:"Link copied",noText:"No text",noCaption:"This post has no caption to copy.",captionCopiedBody:"The full post caption was copied.",captionCopied:"Caption copied",light:"Turn on light mode",dark:"Turn on dark mode",metricsOff:"Metrics turned off",unstable:"Instability detected",checkLink:"Check the link",noAccess:"That post could not be accessed.",noSafe:"The response did not include a safe download address.",verifyTitle:"Check before downloading",by:"by ",verifyDetail:"Check the thumbnail and caption of the post.",noCaptionPh:"This post has no caption.",previewReady:"Preview available",previewMany:"Select the images you want or keep “All” selected.",previewOne:"Check the thumbnail and caption. If it matches the post you want, select “Download file”.",timeout:"The request timed out. Try again in a few moments.",failed:"The search could not be completed.",notFound:"Content could not be located",notFoundHint:" Check that the address is the post, not the profile."},
 es:{incomplete:"La dirección indicada no parece estar completa",https:"Indica una dirección que empiece con https://",badData:"Ese enlace contiene datos que no se aceptan",unsupported:"Red social no compatible",missingPost:" detectado — falta el enlace de la publicación",ready:" detectado · listo para consultar",searching:"Buscando…",download:"Descargar",checking:"Consultando la publicación…",slow:"El servidor puede tardar unos instantes en responder…",copied:"Copiado",manualCopy:"Copia manual necesaria",pasted:"Enlace pegado",pastedNext:"Selecciona “Descargar” para continuar.",pasteKeys:"Pega con el teclado",pasteDenied:"El navegador no autorizó la lectura automática del portapapeles. Selecciona el campo y usa Pegar o presiona Ctrl+V.",dlSelected:n=>`Descargar seleccionadas (${n})`,selectOne:"Selecciona al menos una imagen",dlFile:"Descargar archivo",selectImages:n=>`Selecciona las imágenes (${n})`,imageOf:n=>`Imagen ${n} de la publicación`,selectImage:n=>`Seleccionar imagen ${n}`,downloading:"Descargando",dlOne:"Descarga de la imagen seleccionada iniciada.",dlMany:n=>`Descargando ${n} imágenes, una por vez. Si el navegador pregunta, permite varias descargas.`,linkCopiedBody:"La dirección directa del archivo fue copiada.",linkCopied:"Enlace copiado",noText:"Sin texto",noCaption:"Esta publicación no contiene texto para copiar.",captionCopiedBody:"El texto completo de la publicación fue copiado.",captionCopied:"Texto copiado",light:"Activar modo claro",dark:"Activar modo oscuro",metricsOff:"Métricas desactivadas",unstable:"Inestabilidad detectada",checkLink:"Revisa el enlace",noAccess:"No fue posible acceder a esa publicación.",noSafe:"La respuesta no trajo una dirección segura de descarga.",verifyTitle:"Revisa antes de descargar",by:"por ",verifyDetail:"Revisa la miniatura y el texto de la publicación.",noCaptionPh:"Esta publicación no contiene texto.",previewReady:"Vista previa disponible",previewMany:"Selecciona las imágenes deseadas o mantén la opción “Todas” seleccionada.",previewOne:"Revisa la miniatura y el texto. Si corresponde a la publicación deseada, selecciona “Descargar archivo”.",timeout:"La consulta superó el tiempo límite. Inténtalo de nuevo en unos instantes.",failed:"No fue posible completar la búsqueda.",notFound:"No fue posible localizar el contenido",notFoundHint:" Verifica que la dirección corresponda a la publicación, no al perfil."},
 pt:{incomplete:"O endereço informado não parece estar completo",https:"Informe um endereço iniciado por https://",badData:"Esse link contém dados que não são aceitos",unsupported:"Rede social não suportada",missingPost:" detectado — falta o link da publicação",ready:" detectado · pronto para consulta",searching:"Buscando…",download:"Baixar",checking:"Consultando a publicação…",slow:"O servidor pode levar alguns instantes para responder…",copied:"Copiado",manualCopy:"Cópia manual necessária",pasted:"Link colado",pastedNext:"Selecione “Baixar” para continuar.",pasteKeys:"Cole com o teclado",pasteDenied:"O navegador não autorizou a leitura automática da área de transferência. Selecione o campo e utilize a opção Colar ou pressione Ctrl+V.",dlSelected:n=>`Baixar selecionadas (${n})`,selectOne:"Selecione ao menos uma imagem",dlFile:"Baixar arquivo",selectImages:n=>`Selecione as imagens (${n})`,imageOf:n=>`Imagem ${n} da publicação`,selectImage:n=>`Selecionar imagem ${n}`,downloading:"Baixando",dlOne:"Download da imagem selecionada iniciado.",dlMany:n=>`Baixando ${n} imagens, uma por vez. Se o navegador perguntar, permita vários downloads.`,linkCopiedBody:"O endereço direto do arquivo foi copiado.",linkCopied:"Link copiado",noText:"Sem texto",noCaption:"Esta publicação não contém legenda para copiar.",captionCopiedBody:"A legenda completa da publicação foi copiada.",captionCopied:"Legenda copiada",light:"Ativar modo claro",dark:"Ativar modo escuro",metricsOff:"Métricas desativadas",unstable:"Instabilidade detectada",checkLink:"Confira o link",noAccess:"Não foi possível acessar essa publicação.",noSafe:"A resposta não trouxe um endereço seguro de download.",verifyTitle:"Verifique antes de baixar",by:"por ",verifyDetail:"Verifique a miniatura e a legenda da publicação.",noCaptionPh:"Esta publicação não contém legenda.",previewReady:"Pré-visualização disponível",previewMany:"Selecione as imagens desejadas ou mantenha a opção “Todas” selecionada.",previewOne:"Verifique a miniatura e a legenda. Se corresponder à publicação desejada, selecione “Baixar arquivo”.",timeout:"A consulta excedeu o tempo limite. Tente novamente em alguns instantes.",failed:"Não foi possível concluir a busca.",notFound:"Não foi possível localizar o conteúdo",notFoundHint:" Verifique se o endereço corresponde à publicação, e não ao perfil."}
};
const T=I18N[LANG];
document.querySelectorAll(".lang-selector a").forEach(a=>a.addEventListener("click",()=>{try{localStorage.setItem("sociallink-lang",a.getAttribute("hreflang"))}catch(e){}document.cookie="sociallink-lang="+a.getAttribute("hreflang")+";path=/;max-age=31536000;samesite=lax"}));

/* Teste público: portal de anunciantes preservado, mas oculto e inacessível.
   Para reativar depois da migração, altere para true E ligue
   ADVERTISER_PORTAL_ENABLED=true no backend. */
const ADVERTISER_PORTAL_ENABLED=false;
const API_URL=(location.hostname==="localhost"||location.hostname==="127.0.0.1")?"http://localhost:8000":"https://instagram-api-xd5f.onrender.com";
function applyAdvertiserPortalVisibility(){
 const portal=$("anuncie");
 if(!portal)return;
 portal.hidden=!ADVERTISER_PORTAL_ENABLED;
 portal.setAttribute("aria-hidden",String(!ADVERTISER_PORTAL_ENABLED));
 if("inert" in portal)portal.inert=!ADVERTISER_PORTAL_ENABLED;
 if(!ADVERTISER_PORTAL_ENABLED&&["#anuncie","#acompanhar-solicitacao"].includes(location.hash)){
  history.replaceState(null,"",location.pathname+location.search);
 }
}
applyAdvertiserPortalVisibility();
addEventListener("hashchange",applyAdvertiserPortalVisibility);
const PLATFORMS=[
 ["Instagram","instagram.com","https://www.instagram.com/reel/..."],
 ["TikTok","tiktok.com","https://www.tiktok.com/@usuario/video/..."],
 ["X","x.com","https://x.com/usuario/status/..."],
 ["Facebook","facebook.com","https://www.facebook.com/.../videos/..."],
 ["Reddit","reddit.com","https://www.reddit.com/r/.../comments/..."],
 ["Vimeo","vimeo.com","https://vimeo.com/..."],
 ["Dailymotion","dailymotion.com","https://www.dailymotion.com/video/..."],
 ["Twitch","twitch.tv","https://www.twitch.tv/videos/..."],
 ["Pinterest","pinterest.com","https://www.pinterest.com/pin/..."],
 ["Snapchat","snapchat.com","https://www.snapchat.com/..."],
 ["Threads","threads.net","https://www.threads.net/@usuario/post/..."],
 ["Bluesky","bsky.app","https://bsky.app/profile/.../post/..."]
];

const ICONS={
"Instagram":['linear-gradient(45deg,#f9ce34,#ee2a7b 55%,#6228d7)','<rect x="3.5" y="3.5" width="17" height="17" rx="5" fill="none" stroke="currentColor" stroke-width="2.2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2.2"/><circle cx="17.2" cy="6.8" r="1.4" fill="currentColor"/>'],
"TikTok":['#111','<path fill="currentColor" d="M19.59 6.69a4.83 4.83 0 0 1-3.77-4.25V2h-3.45v13.67a2.89 2.89 0 0 1-5.2 1.74 2.89 2.89 0 0 1 2.31-4.64 2.93 2.93 0 0 1 .88.13V9.4a6.84 6.84 0 0 0-1-.05A6.33 6.33 0 0 0 5 20.1a6.34 6.34 0 0 0 10.86-4.43v-7a8.16 8.16 0 0 0 4.77 1.52v-3.4a4.85 4.85 0 0 1-1-.1Z"/>'],
"X":['#111','<path fill="currentColor" d="M4 3h4.5l4 5.7L17.3 3H21l-6.8 8.5L21.4 21h-4.5l-4.4-6.2L7.1 21H3.4l7.3-9.1L4 3Z"/>'],
"Facebook":['#1877f2','<path fill="currentColor" d="M14.2 8.2h2.6V4.6h-2.6A4.6 4.6 0 0 0 9.6 9.2v2H7v3.6h2.6V21h3.6v-6.2h2.7l.4-3.6h-3.1V9.3c0-.6.4-1.1 1-1.1Z"/>'],
"Reddit":['#ff4500','<circle cx="12" cy="13.5" r="6.8" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="9.6" cy="12.8" r="1.25" fill="currentColor"/><circle cx="14.4" cy="12.8" r="1.25" fill="currentColor"/><path d="M9.2 16.2c1.7 1.1 3.9 1.1 5.6 0" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/><path d="M12.5 6.9 15 3.8h3.2" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/><circle cx="19.4" cy="3.8" r="1.5" fill="currentColor"/>'],
"Vimeo":['#162221','<path fill="#1ab7ea" d="M4 6.5 8.6 18c.5 1.4 1.5 2 2.9 1.2C15.6 16.7 20 11.4 20 7.6 20 5 18.4 3.7 16 4.1c-1.7.3-3.4 1.6-4.9 3.7l1.9 1c.8-1.2 1.7-1.9 2.6-1.9.8 0 1.1.6.9 1.9-.3 2.1-2.1 5-3.9 6.4-.7.5-1.2.3-1.6-.6L8.9 6.5H4Z"/>'],
"Dailymotion":['#111','<text x="12" y="18.5" text-anchor="middle" font-size="19" font-weight="900" fill="currentColor" font-family="inherit">d</text>'],
"Twitch":['#9146ff','<path fill="currentColor" d="M5.2 3h15.3v11.2l-4 4h-5.1l-2.2 3H6.6v-3H3.8V6.4L5.2 3Z"/><path fill="#9146ff" d="M10 7.2h2.2v5H10zM15.4 7.2h2.2v5h-2.2z"/>'],
"Pinterest":['#e60023','<text x="12" y="18.5" text-anchor="middle" font-size="18" font-weight="900" font-style="italic" fill="currentColor" font-family="Georgia,serif">P</text>'],
"Snapchat":['#fffc00','<path fill="#111" d="M12 3.2c3 0 5 2.2 5 5.4 0 1.4.2 2.8.7 3.7.4.8 1.4 1 2 .6.5-.3 1.2.1 1 1-.2.8-1.2 1.3-2.1 1.7.3.8 1 1.3 1.9 1.6.4.2.4.9-.1 1.1-1 .5-2.3.5-3.4.1-.6-.2-1.2-.1-1.7.4-.7.7-1.5 1-2.3 1s-1.6-.3-2.3-1c-.5-.5-1.1-.6-1.7-.4-1.1.4-2.4.4-3.4-.1-.5-.2-.5-.9-.1-1.1.9-.3 1.6-.8 1.9-1.6-.9-.4-1.9-.9-2.1-1.7-.2-.9.5-1.3 1-1 .6.4 1.6.2 2-.6.5-.9.7-2.3.7-3.7 0-3.2 2-5.4 5-5.4Z"/>'],
"Threads":['#111','<text x="12" y="18" text-anchor="middle" font-size="17" font-weight="900" fill="currentColor" font-family="inherit">@</text>'],
"Bluesky":['#0285ff','<path fill="currentColor" d="M12 10.2C10.6 7.4 7.7 4.9 4.3 4c-.6 3.9.4 8.2 3.4 10.1-1.6.3-3-.2-4.2-1.2C4.7 16.6 8.2 19 12 19s7.3-2.4 8.5-6.1c-1.2 1-2.6 1.5-4.2 1.2 3-1.9 4-6.2 3.4-10.1-3.4.9-6.3 3.4-7.7 6.2Z"/>']
};
const EXTRA_HOSTS={"twitter.com":"X","fb.watch":"Facebook","redd.it":"Reddit","dai.ly":"Dailymotion","pin.it":"Pinterest","threads.com":"Threads"};
const form=$("form"),urlInput=$("url"),go=$("go"),goLabel=$("go-label");
const message=$("message"),result=$("result"),download=$("download"),detected=$("detected");
let busy=false,elapsedTimer=null,wakeTimer=null;

function platformFor(host){
  host=host.toLowerCase().replace(/\.$/,"");
  for(const [name,domain] of PLATFORMS) if(host===domain||host.endsWith("."+domain)) return name;
  for(const [domain,name] of Object.entries(EXTRA_HOSTS)) if(host===domain||host.endsWith("."+domain)) return name;
  return null;
}
function inspect(raw){
  const value=raw.trim();
  if(!value) return {state:"empty",text:""};
  let parsed;
  try{parsed=new URL(value)}catch(e){return {state:"invalid",text:T.incomplete}}
  if(parsed.protocol!=="https:") return {state:"invalid",text:T.https};
  if(parsed.username||parsed.password||(parsed.port&&parsed.port!=="443")) return {state:"invalid",text:T.badData};
  const platform=platformFor(parsed.hostname);
  if(!platform) return {state:"invalid",text:T.unsupported};
  if(!parsed.pathname||parsed.pathname==="/") return {state:"invalid",platform,text:platform+T.missingPost};
  return {state:"valid",platform,text:platform+T.ready};
}
function refreshField(){
  const info=inspect(urlInput.value);
  detected.textContent=info.text;$("field-meta").hidden=!info.text;
  detected.style.color=info.state==="valid"?"var(--cyan)":info.state==="invalid"?"var(--danger)":"var(--muted)";
  urlInput.setAttribute("aria-invalid",info.state==="invalid"?"true":"false");
  $("clear").hidden=!urlInput.value;
  document.querySelectorAll(".logo-btn").forEach(chip=>chip.setAttribute("aria-pressed",chip.dataset.platform===info.platform?"true":"false"));
  return info;
}
function showMessage(kind,title,text){
  message.className="message show "+kind;
  message.innerHTML="";
  const strong=document.createElement("strong");strong.textContent=title;
  const span=document.createElement("span");span.textContent=text;
  message.append(strong,span);
}
function clearMessage(){message.className="message";message.textContent=""}
function setBusy(value){
  busy=value;go.disabled=value;go.classList.toggle("is-busy",value);$("paste").disabled=value;urlInput.readOnly=value;
  form.setAttribute("aria-busy",value?"true":"false");
  $("progress").classList.toggle("active",value);
  goLabel.textContent=value?T.searching:T.download;
  if(value){
    const started=Date.now();$("elapsed").textContent="0s";
    $("progress-label").textContent=T.checking;
    elapsedTimer=setInterval(()=>{$("elapsed").textContent=Math.floor((Date.now()-started)/1000)+"s"},500);
    wakeTimer=setTimeout(()=>{$("progress-label").textContent=T.slow},4500);
  }else{
    clearInterval(elapsedTimer);clearTimeout(wakeTimer);
  }
}
let toastTimer=null;
function showToast(text){
  const toast=$("toast");
  toast.textContent="✓ "+text;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer=setTimeout(()=>toast.classList.remove("show"),2200);
}
async function copyText(text,success,title=T.copied){
  try{await navigator.clipboard.writeText(text);clearMessage();showToast(title);return true}
  catch(e){showMessage("info",T.manualCopy,text);return false}
}

const platformsBox=$("platforms");
for(const [name,,example] of PLATFORMS){
  const [bg,svg]=ICONS[name];
  const btn=document.createElement("button");
  btn.type="button";btn.className="logo-btn";btn.dataset.platform=name;
  btn.setAttribute("aria-pressed","false");btn.setAttribute("aria-label",name);btn.title=name;
  btn.style.background=bg;
  btn.innerHTML='<svg viewBox="0 0 24 24" aria-hidden="true">'+svg+'</svg>';
  btn.addEventListener("click",()=>{
    urlInput.placeholder=example;
    document.querySelectorAll(".logo-btn").forEach(c=>c.setAttribute("aria-pressed",c===btn?"true":"false"));
    urlInput.focus();urlInput.scrollIntoView({behavior:"smooth",block:"center"});
  });
  platformsBox.appendChild(btn);
}

urlInput.addEventListener("input",()=>{clearMessage();result.classList.remove("show");refreshField()});
$("clear").addEventListener("click",()=>{urlInput.value="";result.classList.remove("show");clearMessage();refreshField();urlInput.focus()});
$("paste").addEventListener("click",async()=>{
  track("paste_attempt");clearMessage();
  try{
    const text=await navigator.clipboard.readText();
    if(!text.trim()) throw new Error("empty");
    urlInput.value=text.trim();refreshField();urlInput.focus();track("paste_success",{platform:inspect(text.trim()).platform||undefined});
    showMessage("info",T.pasted,T.pastedNext);
  }catch(e){
    urlInput.focus();
    showMessage("info",T.pasteKeys,T.pasteDenied);
  }
});

let currentItems=[];
function selectedItems(){return [...document.querySelectorAll(".carousel-check:checked")].map(c=>currentItems[Number(c.dataset.idx)]).filter(Boolean)}
function syncSelection(){
  const checks=[...document.querySelectorAll(".carousel-check")];
  const sel=selectedItems();
  const all=$("select-all");
  all.checked=checks.length>0&&sel.length===checks.length;
  all.indeterminate=sel.length>0&&sel.length<checks.length;
  if(currentItems.length>1){
    $("download-label").textContent=sel.length?T.dlSelected(sel.length):T.selectOne;
    download.classList.toggle("is-disabled",!sel.length);
    if(sel.length) download.href=sel[0].download_url;
  }
}
function renderCarousel(items){
  currentItems=Array.isArray(items)?items.filter(i=>i&&String(i.download_url||"").startsWith("https://")):[];
  const box=$("carousel"),grid=$("carousel-grid");grid.innerHTML="";
  if(currentItems.length<=1){box.hidden=true;$("download-label").textContent=T.dlFile;download.classList.remove("is-disabled");return}
  $("carousel-title").textContent=T.selectImages(currentItems.length);
  currentItems.forEach((item,idx)=>{
    const label=document.createElement("label");label.className="carousel-item";
    const img=document.createElement("img");img.alt=T.imageOf(idx+1);img.loading="lazy";img.decoding="async";img.fetchPriority="low";img.referrerPolicy="no-referrer";
    img.src=(item.thumbnail_url&&String(item.thumbnail_url).startsWith("https://"))?item.thumbnail_url:item.download_url;
    img.onerror=()=>{img.style.opacity=".25"};
    const check=document.createElement("input");check.type="checkbox";check.className="circle-check carousel-check";check.checked=true;check.dataset.idx=idx;check.setAttribute("aria-label",T.selectImage(idx+1));
    check.addEventListener("change",syncSelection);
    const num=document.createElement("span");num.className="num";num.textContent=String(idx+1);
    label.append(img,check,num);grid.appendChild(label);
  });
  box.hidden=false;syncSelection();
}
$("select-all").addEventListener("change",e=>{
  document.querySelectorAll(".carousel-check").forEach(c=>c.checked=e.target.checked);syncSelection();
});
download.addEventListener("click",async e=>{downloaded=true;track("download_click");
  if(currentItems.length<=1) return;
  e.preventDefault();
  const sel=selectedItems();if(!sel.length) return;
  showMessage("info",T.downloading,sel.length===1?T.dlOne:T.dlMany(sel.length));
  for(const item of sel){
    const a=document.createElement("a");a.href=item.download_url;a.target="_blank";a.rel="noopener noreferrer";a.download=item.filename||"sociallink";
    document.body.appendChild(a);a.click();a.remove();
    await new Promise(r=>setTimeout(r,800));
  }
});
$("copy-result").addEventListener("click",()=>{track("copy_link");return copyText(download.href,T.linkCopiedBody,T.linkCopied)});
$("copy-caption").addEventListener("click",async()=>{track("copy_text");
  const text=$("caption-text").value;
  if(!text){showMessage("info",T.noText,T.noCaption);return}
  const ok=await copyText(text,T.captionCopiedBody,T.captionCopied);
  if(!ok){$("caption-text").focus();$("caption-text").select()}
});
$("again").addEventListener("click",()=>{
  result.classList.remove("show");urlInput.value="";clearMessage();refreshField();urlInput.focus();
});
function syncThemeButton(){
  const dark=document.documentElement.dataset.theme==="dark";
  const label=dark?T.light:T.dark;
  $("theme").setAttribute("aria-pressed",dark?"true":"false");
  $("theme").setAttribute("aria-label",label);
  $("theme").title=label;
}
$("theme").addEventListener("click",()=>{
  const next=document.documentElement.dataset.theme==="dark"?"light":"dark";
  document.documentElement.dataset.theme=next;
  syncThemeButton();
  try{localStorage.setItem("sociallink-theme",next)}catch(e){}
});
syncThemeButton();
refreshField();


/* Analytics próprio, agregado e com saída fácil. Nunca envia link, texto, teclas ou replay. */
const analyticsOff=()=>{try{return localStorage.getItem("sociallink-analytics")==="off"}catch(e){return false}};
const sessionId=(()=>{try{let v=sessionStorage.getItem("sociallink-session");if(!v){v=Math.random().toString(36).slice(2)+Date.now().toString(36);sessionStorage.setItem("sociallink-session",v)}return v}catch(e){return "session-"+Date.now()}})();
let eventQueue=[],startedAt=Date.now(),previewStarted=false,downloaded=false,maxScroll=0,lastMouse=0;
function track(name,props={}){if(analyticsOff())return;eventQueue.push({name,...props});if(eventQueue.length>=25)flushAnalytics()}
function flushAnalytics(useBeacon=false){
 if(!eventQueue.length||analyticsOff())return;
 const body=JSON.stringify({session:sessionId,events:eventQueue.splice(0,60)});
 try{
  if(useBeacon&&navigator.sendBeacon){navigator.sendBeacon(API_URL+"/analytics/events",new Blob([body],{type:"application/json"}));return}
  fetch(API_URL+"/analytics/events",{method:"POST",headers:{"Content-Type":"application/json"},body,keepalive:true}).catch(()=>{});
 }catch(e){}
}
setInterval(()=>{track("heartbeat",{value:Math.round((Date.now()-startedAt)/1000)});flushAnalytics()},30000);
track("page_view");
document.addEventListener("click",e=>{
 const el=e.target.closest("button,a");if(!el)return;
 let target="other";
 if(el.id==="theme")target="theme";else if(el.classList.contains("logo-btn"))target="platform";
 else if(el.id==="paste")target="paste";else if(el.id==="clear")target="clear";
 else if(el.id==="go")target="preview";else if(el.id==="download")target="download";
 else if(el.id==="copy-caption")target="copy_text";else if(el.id==="copy-result")target="copy_link";
 else if(el.id==="again")target="again";else if(el.hasAttribute("data-advertise"))target="advertise";else if(el.hasAttribute("data-house-ad"))target="house_ad";
 track("click",{target});
});
document.addEventListener("pointermove",e=>{
 const now=Date.now();if(now-lastMouse<1200)return;lastMouse=now;
 track("mouse_grid",{x:Math.min(11,Math.floor(e.clientX/innerWidth*12)),y:Math.min(7,Math.floor(e.clientY/innerHeight*8))});
},{passive:true});
addEventListener("scroll",()=>{
 const h=document.documentElement;const pct=h.scrollHeight>innerHeight?Math.round(scrollY/(h.scrollHeight-innerHeight)*100):100;
 if(pct>=maxScroll+25){maxScroll=pct;track("scroll_depth",{value:pct})}
},{passive:true});
addEventListener("error",()=>track("client_error",{target:"unknown"}));
addEventListener("unhandledrejection",()=>track("client_error",{target:"api"}));
document.addEventListener("visibilitychange",()=>{if(document.visibilityState==="hidden"){track("heartbeat",{value:Math.round((Date.now()-startedAt)/1000)});flushAnalytics(true)}});
addEventListener("pagehide",()=>{if(previewStarted&&!downloaded)track("abandon");track("heartbeat",{value:Math.round((Date.now()-startedAt)/1000)});flushAnalytics(true)});
$("analytics-optout").addEventListener("click",()=>{
 try{localStorage.setItem("sociallink-analytics","off")}catch(e){} eventQueue=[];showToast(T.metricsOff);
});
async function checkStatus(){
 const pill=$("service-status");
 try{const r=await fetch(API_URL+"/status",{cache:"no-store"});if(!r.ok)throw 0;const d=await r.json();
  pill.className="status-pill online";pill.querySelector("span").textContent="Online";track("status_online");
 }catch(e){pill.className="status-pill offline";pill.querySelector("span").textContent=T.unstable;track("status_offline")}
}
checkStatus();setInterval(checkStatus,60000);

/* Publicidade: matriz formato x período (1 a 4 semanas), valor automático e upload do banner. */
let adCatalog=null,adStartDates=null,selectedStartDate=null,availabilitySeq=0,adCalendar=null,adAvailabilityKnown=false;
const AD_PRICES={inferior:{1:149,2:269,3:359,4:429},lateral:{1:199,2:359,3:479,4:569},pacote:{1:299,2:539,3:719,4:859}};
const AD_LABELS={inferior:"Banner inferior",lateral:"Banner lateral (desktop)",pacote:"Pacote: banner inferior + lateral"};
const AD_SIZES={inferior:"728×90 + 320×100",lateral:"160×600",pacote:"728×90 + 320×100 + 160×600"};
const adSelection=new Map([["inferior",1]]);
const money=v=>"R$ "+Number(v).toLocaleString("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2});
function adPrice(space,weeks){const c=adCatalog?.spaces?.find(s=>s.code===space);return c?.prices_brl?.[weeks]??AD_PRICES[space][weeks]}
function cellBookingHorizon(space,weeks){return space!=="pacote"?2:weeks>=3?8:4}
function selectionBookingHorizon(items){return items.some(i=>i.space!=="pacote")?2:items[0].weeks>=3?8:4}
function cellAvailability(space,weeks){
 if(!adAvailabilityKnown||!Array.isArray(adCalendar)||adCalendar.length<11)
  return {count:null,label:"a confirmar",detail:"disponibilidade a confirmar",className:"unknown"};
 let count=0;
 for(let start=0;start<cellBookingHorizon(space,weeks);start++){
  let free=true;
  for(let i=0;i<weeks;i++) if(adCalendar[start+i]?.spaces?.[space]!=="free"){free=false;break}
  if(free)count++;
 }
 return count
  ?{count,label:`${count} ${count===1?"livre":"livres"}`,detail:`${count} ${count===1?"data de início livre":"datas de início livres"}`,className:"free"}
  :{count:0,label:"sem vaga",detail:"sem datas de início livres",className:"taken"};
}
function updateCellAvailability(){
 document.querySelectorAll(".ad-cell").forEach(b=>{
  const space=b.dataset.space,weeks=Number(b.dataset.weeks),a=cellAvailability(space,weeks),badge=b.querySelector(".ad-cell-availability");
  if(badge){badge.textContent=a.label;badge.className=`ad-cell-availability ${a.className}`}
  b.setAttribute("aria-label",`${AD_LABELS[space]}, ${weeks} semana${weeks>1?"s":""}, ${money(adPrice(space,weeks))}, ${a.detail}`);
 });
}
function setAvailabilityMenu(open){
 $("ad-availability-menu").classList.toggle("open",open);
 $("ad-availability-panel").hidden=!open;
 $("ad-availability-toggle").setAttribute("aria-expanded",String(open));
}
function renderAdMatrix(){
 $("ad-matrix-body").innerHTML=Object.keys(AD_PRICES).map(space=>
  `<tr><th scope="row">${AD_LABELS[space]}<br><small>${AD_SIZES[space]}</small></th>`+
  [1,2,3,4].map(w=>{const a=cellAvailability(space,w);return `<td><button type="button" class="ad-cell" data-space="${space}" data-weeks="${w}" aria-pressed="${adSelection.get(space)===w}" aria-controls="ad-availability-panel" aria-label="${AD_LABELS[space]}, ${w} semana${w>1?"s":""}, ${money(adPrice(space,w))}, ${a.detail}">R$ ${adPrice(space,w).toLocaleString("pt-BR")}<small>${w} sem.</small><span class="ad-cell-availability ${a.className}">${a.label}</span></button></td>`}).join("")+"</tr>").join("");
 document.querySelectorAll(".ad-cell").forEach(b=>b.addEventListener("click",()=>{
  const space=b.dataset.space,weeks=Number(b.dataset.weeks);
  if(adSelection.get(space)===weeks){ if(adSelection.size>1) adSelection.delete(space); }
  else{
   if(space==="pacote"){adSelection.delete("inferior");adSelection.delete("lateral")}
   else adSelection.delete("pacote");
   adSelection.set(space,weeks);
  }
  setAvailabilityMenu(true);
  updateAdPrice();
  document.querySelector(`.ad-cell[data-space="${space}"][data-weeks="${weeks}"]`)?.focus({preventScroll:true});
 }));
}
function selectedAdItems(){return [...adSelection.entries()].map(([space,weeks])=>({space,weeks,total_brl:adPrice(space,weeks)}))}
function updateAdPrice(refresh=true){
 renderAdMatrix();
 const items=selectedAdItems(),total=items.reduce((a,i)=>a+i.total_brl,0),totalEl=$("ad-total");
 totalEl.textContent=money(total);
 totalEl.classList.remove("bump");void totalEl.offsetWidth;totalEl.classList.add("bump");
 $("ad-summary").innerHTML=items.map(i=>`<li>${AD_LABELS[i.space]} · ${i.weeks} semana${i.weeks>1?"s":""}${i.weeks===4?" (1 mês)":""} · ${money(i.total_brl)}</li>`).join("");
 const horizon=selectionBookingHorizon(items);
 $("ad-availability-selection").textContent=items.map(i=>`${AD_LABELS[i.space]} · ${i.weeks} sem.`).join(" + ")
  +(items.some(i=>i.space==="pacote")?" — inferior e lateral verificados em conjunto":" — disponibilidade cruzada da seleção completa")
  +` · início em até ${horizon} ${horizon===2?"datas próximas":"datas"}`;
 const spaces=new Set(items.map(i=>i.space));
 const needsInferior=spaces.has("inferior")||spaces.has("pacote");
 const needsLateral=spaces.has("lateral")||spaces.has("pacote");
 $("upload-desktop-wrap").hidden=!needsInferior;$("creative-desktop").required=needsInferior;
 $("upload-mobile-wrap").hidden=!needsInferior;$("creative-mobile").required=needsInferior;
 $("upload-lateral-wrap").hidden=!needsLateral;$("creative-lateral").required=needsLateral;
 if(refresh) refreshAvailability();
}
function localISODate(d){return [d.getFullYear(),String(d.getMonth()+1).padStart(2,"0"),String(d.getDate()).padStart(2,"0")].join("-")}
function adWeeks(count=4){const monday=new Date();monday.setHours(12,0,0,0);monday.setDate(monday.getDate()-((monday.getDay()+6)%7)+7);
 return Array.from({length:count},(_,i)=>{const d=new Date(monday);d.setDate(d.getDate()+7*i);return localISODate(d)})}
function formatAdDate(iso){const p=Object.fromEntries(new Intl.DateTimeFormat("pt-BR",{weekday:"short",day:"2-digit",month:"short",year:"numeric"}).formatToParts(new Date(iso+"T12:00:00")).map(x=>[x.type,x.value]));return `${p.weekday} ${p.day} ${p.month} ${p.year}`}
function fallbackStartOptions(){
 const items=selectedAdItems(),maxWeeks=Math.max(...items.map(i=>i.weeks));
 return adWeeks(selectionBookingHorizon(items)).map(start=>{
  const end=new Date(start+"T12:00:00");end.setDate(end.getDate()+7*maxWeeks-1);
  return {start_date:start,end_date:localISODate(end),available:true,unknown:true,
   periods:items.map(i=>{const e=new Date(start+"T12:00:00");e.setDate(e.getDate()+7*i.weeks-1);
    return {space:i.space,weeks:i.weeks,start_date:start,end_date:localISODate(e)}})};
 });
}
function renderStartOptions(options,known=true){
 const available=options.filter(o=>o.available);
 if(!available.some(o=>o.start_date===selectedStartDate)) selectedStartDate=available[0]?.start_date||null;
 $("ad-start-options").innerHTML=options.map(o=>{
  const conflicts=[...new Map((o.conflicts||[]).map(c=>[`${c.space}:${c.week_start}`,c])).values()];
  const conflictText=conflicts.length?`<small class="start-conflicts">Conflito: ${conflicts.map(c=>`${AD_LABELS[c.space]||c.space} · semana de ${formatAdDate(c.week_start)}`).join("; ")}</small>`:"";
  return `<label class="start-option"><input type="radio" name="start_date" value="${o.start_date}" ${o.available?"":"disabled"} ${o.start_date===selectedStartDate?"checked":""} required><span><strong>${formatAdDate(o.start_date)}</strong><small>até ${formatAdDate(o.end_date)}</small>${conflictText}</span><span class="start-status ${o.unknown?"unknown":o.available?"free":"taken"}">${o.unknown?"A confirmar":o.available?"Disponível":"Reservado"}</span></label>`;
 }).join("");
 document.querySelectorAll('input[name="start_date"]').forEach(r=>r.addEventListener("change",()=>{
  selectedStartDate=r.value;renderPeriodSummary(options);
 }));
 $("ad-availability-note").textContent=!available.length
  ?"Nenhuma data disponível para a seleção atual. Altere o formato ou o período."
  :known?"Datas cruzadas para todos os formatos e semanas selecionados."
  :"Disponibilidade a confirmar no envio da solicitação.";
 $("ad-submit").disabled=!available.length;
 renderPeriodSummary(options);
}
function renderPeriodSummary(options){
 const option=options.find(o=>o.start_date===selectedStartDate);
 $("ad-period-summary").textContent=option
  ?"Período selecionado: "+option.periods.map(p=>`${AD_LABELS[p.space]} de ${formatAdDate(p.start_date)} a ${formatAdDate(p.end_date)}`).join("; ")+"."
  :"";
}
async function refreshAvailability(){
 const seq=++availabilitySeq;
 const items=selectedAdItems().map(i=>`${i.space}:${i.weeks}`).join(",");
 try{
  const r=await fetch(API_URL+"/ads/availability?country=BR&items="+encodeURIComponent(items),{cache:"no-store"});
  if(!r.ok)throw new Error("availability");
  const data=await r.json();
  if(seq!==availabilitySeq)return;
  adCalendar=Array.isArray(data.calendar)?data.calendar:null;adAvailabilityKnown=true;updateCellAvailability();
  renderStartOptions(data.start_options||[],true);
 }catch(e){
  if(seq!==availabilitySeq)return;
  adCalendar=null;adAvailabilityKnown=false;updateCellAvailability();
  renderStartOptions(fallbackStartOptions(),false);
 }
}
async function loadAds(){
 try{adCatalog=await (await fetch(API_URL+"/ads/catalog")).json();
  if(adCatalog.weeks?.length)adStartDates=adCatalog.weeks;
 }catch(e){adCatalog=null}
 await refreshAvailability();
}
async function refreshAds(){await refreshAvailability()}
const UPLOADS={
 desktop:{input:"creative-desktop",preview:"preview-desktop",meta:"meta-desktop",width:728,height:90,maxKb:150,label:"Banner inferior (desktop)"},
 mobile:{input:"creative-mobile",preview:"preview-mobile",meta:"meta-mobile",width:320,height:100,maxKb:75,label:"Banner inferior (dispositivos móveis)"},
 lateral:{input:"creative-lateral",preview:"preview-lateral",meta:"meta-lateral",width:160,height:600,maxKb:150,label:"Banner lateral"}
};
async function validateUpload(kind){
 const cfg=UPLOADS[kind],input=$(cfg.input),file=input.files[0],meta=$(cfg.meta),img=$(cfg.preview);
 if(!file){meta.textContent="Nenhum arquivo selecionado.";img.hidden=true;return !input.required}
 if(!["image/jpeg","image/png","image/webp","image/gif"].includes(file.type)) throw new Error(`${cfg.label}: envie um arquivo JPG, PNG, WebP ou GIF animado. Vídeo ainda não é aceito nesta etapa.`);
 if(file.size>cfg.maxKb*1024) throw new Error(`${cfg.label}: o arquivo excede o tamanho máximo de ${cfg.maxKb} KB.`);
 const url=URL.createObjectURL(file);
 try{
  const bmp=await createImageBitmap(file);
  meta.textContent=`${file.name} · ${bmp.width}×${bmp.height} · ${Math.ceil(file.size/1024)} KB`;
  img.src=url;img.hidden=false;
  if(bmp.width!==cfg.width||bmp.height!==cfg.height) throw new Error(`${cfg.label}: dimensões incorretas (${bmp.width}×${bmp.height}). O padrão é ${cfg.width}×${cfg.height}.`);
 }catch(e){ if(e instanceof Error&&e.message.includes("dimensões")) throw e; throw new Error(`${cfg.label}: não foi possível ler a imagem enviada.`); }
 return true;
}
for(const kind of Object.keys(UPLOADS)){
 $(UPLOADS[kind].input).addEventListener("change",async()=>{
  const box=$("ad-message");
  try{await validateUpload(kind);box.className="message"}
  catch(e){box.className="message show error";box.textContent=e.message}
 });
}
$("ad-availability-toggle").addEventListener("click",()=>setAvailabilityMenu($("ad-availability-panel").hidden));
if(ADVERTISER_PORTAL_ENABLED)updateAdPrice(false);
document.querySelectorAll("[data-advertise]").forEach(b=>b.addEventListener("click",()=>{if(!ADVERTISER_PORTAL_ENABLED)return;track("advertise_view");$("anuncie").scrollIntoView({behavior:"smooth"})}));
$("ad-form").addEventListener("submit",async e=>{
 e.preventDefault();if(!ADVERTISER_PORTAL_ENABLED)return;track("advertise_start");
 const box=$("ad-message");
 try{for(const kind of Object.keys(UPLOADS)) await validateUpload(kind)}
 catch(err){box.className="message show error";box.textContent=err.message;return}
 if(!selectedStartDate){box.className="message show error";box.textContent="Selecione uma data de início disponível.";return}
 const fd=new FormData(e.target);
 fd.set("items_json",JSON.stringify(selectedAdItems().map(({space,weeks})=>({space,weeks}))));
 fd.set("country","BR");fd.set("accept_rules",fd.has("accept_rules")?"true":"false");
 for(const kind of Object.keys(UPLOADS)){const input=$(UPLOADS[kind].input);if(input.disabled||!input.files[0])fd.delete(input.name)}
 box.className="message show info";box.textContent="Enviando solicitação e arquivo do banner…";
 try{
  const r=await fetch(API_URL+"/ads/checkout-upload",{method:"POST",body:fd});
  const d=await r.json().catch(()=>({}));if(!r.ok)throw new Error(d.detail||"Não foi possível registrar a solicitação.");
  track("checkout_created");
  box.innerHTML=`<strong>Solicitação ${d.code} registrada</strong><span>Valor total ${money(d.total_brl)}. ${d.next_step} <a class="ad-tracking-link" href="#acompanhar-solicitacao">Acompanhar andamento</a></span>`;
  const tracking=$("ad-status-form");tracking.elements.code.value=d.code||"";tracking.elements.email.value=fd.get("email")||"";
  refreshAds();
 }catch(err){box.className="message show error";box.textContent=err.message;refreshAvailability()}
});
let statusTimer=null,statusServerOffset=0,statusData=null;
function formatDuration(ms){
 const total=Math.max(0,Math.floor(ms/1000)),d=Math.floor(total/86400),h=Math.floor(total%86400/3600),m=Math.floor(total%3600/60),sec=total%60;
 const pad=n=>String(n).padStart(2,"0");
 return d?`${d}d ${pad(h)}h ${pad(m)}m ${pad(sec)}s`:`${pad(h)}h ${pad(m)}m ${pad(sec)}s`;
}
function statusPhaseText(d){
 const now=Date.now()+statusServerOffset;
 const at=v=>v?new Date(v).getTime():null;
 const when=v=>v?new Date(v).toLocaleString("pt-BR"):"";
 if(d.status==="pending_review"&&d.review_deadline)return `Tempo restante para concluir a análise: ${formatDuration(at(d.review_deadline)-now)} · análise até ${when(d.review_deadline)}`;
 if(d.status==="payment_reported"&&d.activation_deadline)return `Pagamento informado. Tempo restante para confirmação e ativação: ${formatDuration(at(d.activation_deadline)-now)} · prazo até ${when(d.activation_deadline)}`;
 if(d.status==="pending_payment"){
  const deadline=d.payment_deadline_at||d.payment_deadline;
  return deadline?`Tempo restante para pagamento via Pix: ${formatDuration(at(deadline)-now)} · prazo até ${when(deadline)}`:"Aguardando o envio das instruções de pagamento via Pix.";
 }
 if(d.status==="paid_scheduled"&&d.campaign_start_at)return `Pagamento confirmado. O anúncio entra no ar em ${formatDuration(at(d.campaign_start_at)-now)} · início em ${when(d.campaign_start_at)}`;
 if(d.status==="online"&&d.campaign_start_at&&d.campaign_end_at)return `Anúncio online há ${formatDuration(now-at(d.campaign_start_at))} · tempo restante de veiculação: ${formatDuration(at(d.campaign_end_at)-now)}`;
 if(d.status==="finished"&&d.campaign_end_at)return `Veiculação encerrada em ${when(new Date(at(d.campaign_end_at)-1000).toISOString())}.`;
 return "";
}
function updateStatusTimer(){
 const el=document.querySelector("[data-live-phase]");
 if(el&&statusData)el.textContent=statusPhaseText(statusData);
}
$("ad-status-form").addEventListener("submit",async e=>{
 e.preventDefault();if(!ADVERTISER_PORTAL_ENABLED)return;const payload=Object.fromEntries(new FormData(e.target).entries());payload.code=String(payload.code||"").trim().toUpperCase();payload.email=String(payload.email||"").trim().toLowerCase();e.target.elements.code.value=payload.code;const box=$("ad-status-message");box.className="message show info";box.textContent="Consultando andamento…";
 try{const r=await fetch(API_URL+"/ads/status",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});const d=await r.json();if(!r.ok)throw new Error(d.detail||"Solicitação não encontrada.");
  statusData=d;statusServerOffset=d.server_time?new Date(d.server_time).getTime()-Date.now():0;
  if(statusTimer)clearInterval(statusTimer);
 const statusLabel={pending_review:"banner em análise",pending_payment:"aguardando pagamento via Pix",payment_reported:"pagamento informado · aguardando confirmação e ativação",paid_scheduled:"pagamento confirmado · aguardando início",paid:"pagamento confirmado",published:"anúncio online",online:"anúncio online",finished:"veiculação encerrada",expired:"reserva expirada e período liberado",rejected:"solicitação não aprovada"}[d.status]||d.status;
  const fmtDate=v=>v?new Date(v+"T12:00:00").toLocaleDateString("pt-BR"):"";
  const itemLines=(d.items||[]).map(i=>{const start=d.start_date?new Date(d.start_date+"T12:00:00"):null;const end=start?new Date(start.getTime()+(7*i.weeks-1)*86400000):null;return `<span>${AD_LABELS[i.space]||i.space} · ${i.weeks} semana(s)${start?` · ${fmtDate(d.start_date)} a ${end.toLocaleDateString("pt-BR")}`:""}</span>`}).join("");
  const perf=d.performance;const num=v=>Number(v||0).toLocaleString("pt-BR");const ctr=v=>v==null?"—":Number(v).toLocaleString("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2})+"%";
  const showPerf=perf&&(perf.impressions||perf.clicks||["paid_scheduled","paid","published","online","finished"].includes(d.status));
  const spaceLines=showPerf?Object.entries(perf.by_space||{}).filter(([,v])=>v.impressions||v.clicks).map(([space,v])=>`<span>${AD_LABELS[space]||space}: ${num(v.impressions)} impressões · ${num(v.clicks)} cliques · CTR ${ctr(v.ctr_percent)}</span>`).join(""):"";
  const dayEntries=showPerf?Object.entries(perf.by_day||{}).sort(([a],[b])=>a.localeCompare(b)):[];
  const dayLines=dayEntries.map(([day,v])=>`<span>${fmtDate(day)}: ${num(v.impressions)} impressões · ${num(v.clicks)} cliques · CTR ${ctr(v.ctr_percent)}</span>`).join("");
  const compensation=d.campaign_extension_seconds?`<span>Prorrogação do término por atraso na ativação: ${formatDuration(d.campaign_extension_seconds*1000)}. Término efetivo: ${new Date(new Date(d.campaign_end_at).getTime()-1000).toLocaleString("pt-BR")}.</span>`:(d.compensation_pending_seconds?`<span>Compensação de ${formatDuration(d.compensation_pending_seconds*1000)} pendente de decisão administrativa por conflito de período.</span>`:"");
  const perfText=showPerf?`<span><strong>Desempenho da veiculação</strong></span><span>Total: ${num(perf.impressions)} impressões · ${num(perf.clicks)} cliques · CTR ${ctr(perf.ctr_percent)}</span>${spaceLines}${dayLines?`<details><summary>Desempenho por dia</summary>${dayLines}</details>`:""}`:"";
 const reportButton=d.status==="pending_payment"?`<div class="admin-actions"><button class="btn btn-primary" type="button" id="report-payment">Informar pagamento realizado</button></div>`:"";
 box.className="message show info ad-status-panel";box.innerHTML=`<strong>${escapeHtml(d.code)}: ${statusLabel}</strong>${itemLines}<span>Valor total: ${money(d.total_brl)}</span><span class="live-timer" data-live-phase>${escapeHtml(statusPhaseText(d))}</span>${reportButton}${compensation}${perfText}`;
  updateStatusTimer();statusTimer=setInterval(updateStatusTimer,1000);
 }catch(err){box.className="message show error";box.textContent=err.message}
});
$("ad-status-message").addEventListener("click",async e=>{
 const button=e.target.closest("#report-payment");if(!button)return;
 const form=$("ad-status-form");
 const payload={code:String(form.elements.code.value||"").trim().toUpperCase(),email:String(form.elements.email.value||"").trim().toLowerCase()};
 button.disabled=true;button.textContent="Registrando aviso de pagamento…";
 try{
  const r=await fetch(API_URL+"/ads/payment-reported",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
  const d=await r.json().catch(()=>({}));if(!r.ok)throw new Error(d.detail||"Não foi possível registrar o aviso de pagamento.");
  form.requestSubmit();
 }catch(err){button.disabled=false;button.textContent="Informar pagamento realizado";alert(err.message)}
});
$("ad-question-form").addEventListener("submit",async e=>{
 e.preventDefault();if(!ADVERTISER_PORTAL_ENABLED)return;const payload=Object.fromEntries(new FormData(e.target).entries());const box=$("ad-question-message");
 box.className="message show info";box.textContent="Enviando dúvida…";
 try{const r=await fetch(API_URL+"/ads/question",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
  const d=await r.json().catch(()=>({}));if(!r.ok)throw new Error(d.detail||"Não foi possível enviar a dúvida.");
  box.innerHTML=`<strong>Dúvida registrada</strong><span>${d.next_step}</span>`;e.target.reset();
 }catch(err){box.className="message show error";box.textContent=err.message}
});

/* Administração: token somente na sessão do navegador; nenhum dado é
   exibido antes de o servidor validar o token. */
function escapeHtml(value){
 return String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
const ADMIN_TOKEN_KEY="sociallink_admin_token";
const ADMIN_STATUS_LABELS={pending_review:"Banner em análise",pending_payment:"Aguardando pagamento via Pix",payment_reported:"Pagamento informado · confirmar e ativar",paid_scheduled:"Pagamento confirmado · aguardando início",paid:"Pagamento confirmado",published:"Anúncio online",online:"Anúncio online",finished:"Veiculação encerrada",expired:"Reserva expirada",rejected:"Não aprovada"};
function adminToken(){return sessionStorage.getItem(ADMIN_TOKEN_KEY)||""}
function showAdminArea(){
 const area=$("administracao");area.hidden=false;
 const saved=adminToken();if(saved)$("admin-token").value=saved;
 area.scrollIntoView({behavior:"smooth"});
 if(saved)loadAdmin();
}
async function adminFetch(path,options={}){
 const headers={...(options.headers||{}),"X-Admin-Token":adminToken()};
 if(options.body)headers["Content-Type"]="application/json";
 const r=await fetch(API_URL+path,{...options,headers});
 const d=await r.json().catch(()=>({}));
 if(!r.ok)throw new Error(d.detail||"Não foi possível concluir a operação administrativa.");
 return d;
}
function adminDateTime(v){return v?new Date(v).toLocaleString("pt-BR"):"—"}
function adminReservationCard(r){
 const derived=r.derived_status||r.status;
 const items=(r.items||[]).map(i=>`${AD_LABELS[i.space]||i.space} · ${i.weeks} semana(s)`).join(" + ");
 const perf=r.performance||{};
 const deadline=r.review_deadline?`<p>Prazo da análise: ${escapeHtml(adminDateTime(r.review_deadline))}</p>`:(r.payment_deadline_at?`<p>Prazo do Pix: ${escapeHtml(adminDateTime(r.payment_deadline_at))}</p>`:"");
 const paymentReported=r.payment_reported_at?`<p><strong>Pagamento informado em:</strong> ${escapeHtml(adminDateTime(r.payment_reported_at))}</p><p class="live-timer" data-admin-activation-deadline="${escapeHtml(r.activation_deadline||"")}">Tempo restante para confirmação e ativação: —</p>`:"";
 const activation=r.activated_at?`<p><strong>Confirmação/ativação registrada em:</strong> ${escapeHtml(adminDateTime(r.activated_at))}</p>`:"";
 const compensation=r.campaign_extension_seconds?`<p><strong>Atraso compensado:</strong> ${escapeHtml(formatDuration(r.campaign_extension_seconds*1000))} · término efetivo prorrogado.</p>`:(r.compensation_pending_seconds?`<p><strong>Compensação pendente por conflito de inventário:</strong> ${escapeHtml(formatDuration(r.compensation_pending_seconds*1000))}. Decisão administrativa necessária; nenhuma campanha foi sobreposta.</p>`:"");
 const schedule=r.campaign_start_at?`<p>Veiculação: ${escapeHtml(adminDateTime(r.campaign_start_at))} a ${escapeHtml(adminDateTime(new Date(new Date(r.campaign_end_at).getTime()-1000).toISOString()))}</p>`:"";
 let actions="";
 if(r.status==="pending_review"){
  actions=`<div class="admin-actions"><button class="btn btn-primary" type="button" data-admin-action="approve" data-code="${escapeHtml(r.code)}">Aprovar</button></div>
  <div class="admin-reject"><label>Motivo da recusa (opcional)<input type="text" maxlength="300" data-reject-reason placeholder="Motivo informado ao anunciante"></label><button class="btn btn-secondary" type="button" data-admin-action="reject" data-code="${escapeHtml(r.code)}">Recusar</button></div>`;
 }else if(r.status==="pending_payment"){
  actions=`<div class="admin-actions"><button class="btn btn-primary" type="button" data-admin-action="confirm-payment" data-code="${escapeHtml(r.code)}">Confirmar pagamento</button></div>
  <div class="admin-reject"><label>Motivo da recusa (opcional)<input type="text" maxlength="300" data-reject-reason placeholder="Motivo informado ao anunciante"></label><button class="btn btn-secondary" type="button" data-admin-action="reject" data-code="${escapeHtml(r.code)}">Recusar</button></div>`;
 }
 return `<article class="admin-card" data-admin-card="${escapeHtml(r.code)}">
  <span class="admin-badge">${escapeHtml(ADMIN_STATUS_LABELS[derived]||derived)}</span>
  <h4>${escapeHtml(r.code)}</h4>
  <p><strong>Anunciante:</strong> ${escapeHtml(r.contact_name||"—")}${r.company?` (${escapeHtml(r.company)})`:""}</p>
  <p><strong>E-mail registrado:</strong> ${escapeHtml(r.advertiser_email||"—")}</p>
  <p><strong>Formato e período:</strong> ${escapeHtml(items||r.space||"—")}</p>
  ${schedule}<p><strong>Valor total:</strong> ${escapeHtml(money(r.total_brl))}</p>${deadline}${paymentReported}${activation}${compensation}
  <p><strong>Desempenho:</strong> ${Number(perf.impressions||0).toLocaleString("pt-BR")} impressões · ${Number(perf.clicks||0).toLocaleString("pt-BR")} cliques · CTR ${perf.ctr_percent==null?"—":Number(perf.ctr_percent).toLocaleString("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2})+"%"}</p>
  ${actions}</article>`;
}
function adminQuestionCard(q){
 const labels={identified_by_email:"Identificada pelo e-mail",identified_by_code_and_email:"Identificada pelo e-mail",not_identified:"Sem solicitação localizada",code_email_mismatch:"E-mail sem solicitação correspondente"};
 return `<article class="admin-card"><span class="admin-badge">${escapeHtml(labels[q.advertiser_status]||"Referência cruzada")}</span>
  <h4>${escapeHtml(q.subject||"Dúvida")}</h4>
  <p><strong>Nome:</strong> ${escapeHtml(q.contact_name||"—")} · <strong>E-mail:</strong> ${escapeHtml(q.email||"—")}</p>
  <p>${escapeHtml(q.message||"")}</p>
  <p><strong>Referência cruzada:</strong> ${escapeHtml(q.cross_reference||"Nenhuma solicitação localizada para o e-mail informado")}</p>
  <p><strong>Recebida em:</strong> ${escapeHtml(adminDateTime(q.created_at))}</p></article>`;
}
let adminTimer=null;
function updateAdminTimers(){
 document.querySelectorAll("[data-admin-activation-deadline]").forEach(el=>{
  const deadline=el.dataset.adminActivationDeadline;
  el.textContent=deadline?`Tempo restante para confirmação e ativação: ${formatDuration(new Date(deadline).getTime()-Date.now())} · prazo até ${new Date(deadline).toLocaleString("pt-BR")}`:"";
 });
}
function adminMetricsHtml(analytics,report){
 const num=v=>Number(v||0).toLocaleString("pt-BR");
 const ctr=v=>v==null?"—":Number(v).toLocaleString("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:2})+"%";
 const funnel=analytics?.funnel||{},backend=analytics?.backend||{};
 const house=(report?.house_ads||[]).map(ad=>{
  const perf=ad.performance||{};
  const days=Object.entries(perf.by_day||{}).sort(([a],[b])=>a.localeCompare(b)).map(([day,v])=>`<p>${escapeHtml(day)}: ${num(v.impressions)} impressões · ${num(v.clicks)} cliques · CTR ${ctr(v.ctr_percent)}</p>`).join("");
  return `<article class="admin-card"><span class="admin-badge">Propaganda própria</span><h4>${escapeHtml(ad.brand||"AI Pill")} · ${escapeHtml(AD_LABELS[ad.space]||ad.space)}</h4><p><strong>${num(perf.impressions)} impressões · ${num(perf.clicks)} cliques · CTR ${ctr(perf.ctr_percent)}</strong></p>${days}</article>`;
 }).join("");
 const dayRows=Object.entries(analytics?.by_day||{}).sort(([a],[b])=>a.localeCompare(b)).map(([day,v])=>{
  const ev=v.events||{},be=v.backend||{};
  return `<p><strong>${escapeHtml(day)}:</strong> ${num(ev.page_view)} visitas · ${num(v.sessions)} sessões · ${num(ev.preview_start)} consultas · ${num(be.extract_success)} sucessos · ${num((be.extract_error||0)+(be.extract_timeout||0))} falhas · ${num(ev.download_click)} cliques de download</p>`;
 }).join("");
 return `<article class="admin-card"><span class="admin-badge">Acessos e uso</span><h4>Resumo do teste</h4>
  <p><strong>${num(analytics?.visits)} visitas · ${num(analytics?.sessions)} sessões</strong></p>
  <p>Consultas iniciadas: ${num(funnel.preview_start)} · prévias com sucesso: ${num(funnel.preview_success)} · cliques de download: ${num(funnel.download_click)}</p>
  <p>Baixador no servidor: ${num(backend.extract_success)} sucessos · ${num((backend.extract_error||0)+(backend.extract_timeout||0))} falhas</p>
  ${dayRows}<p>${escapeHtml(analytics?.persistence||"")}</p></article>${house}`;
}
async function loadAdmin(){
 const box=$("admin-message");box.className="message show info";box.textContent="Carregando informações administrativas…";
 try{
  const [report,questions,analytics]=await Promise.all([adminFetch("/ads/report"),adminFetch("/ads/questions"),adminFetch("/analytics/report")]);
  $("admin-metrics").innerHTML=adminMetricsHtml(analytics,report);
  const ordered=[...(report.reservations||[])].sort((a,b)=>{
   const rank=r=>(r.derived_status||r.status)==="payment_reported"?0:1;
   return rank(a)-rank(b)||String(a.activation_deadline||"9999").localeCompare(String(b.activation_deadline||"9999"));
  });
  $("admin-reservations").innerHTML=ordered.length?ordered.map(adminReservationCard).join(""):'<p class="admin-empty">Nenhuma solicitação registrada.</p>';
  updateAdminTimers();
  $("admin-questions").innerHTML=(questions.questions||[]).length?questions.questions.map(adminQuestionCard).join(""):'<p class="admin-empty">Nenhuma dúvida recebida.</p>';
  $("admin-content").hidden=false;$("admin-refresh").hidden=false;$("admin-logout").hidden=false;
  if(adminTimer)clearInterval(adminTimer);adminTimer=setInterval(updateAdminTimers,1000);
  box.className="message show info";box.textContent="Informações administrativas atualizadas.";
 }catch(err){
  sessionStorage.removeItem(ADMIN_TOKEN_KEY);
  $("admin-content").hidden=true;$("admin-refresh").hidden=true;$("admin-logout").hidden=true;
  $("admin-reservations").innerHTML="";$("admin-questions").innerHTML="";$("admin-metrics").innerHTML="";
  box.className="message show error";box.textContent=err.message;
 }
}
$("admin-link").addEventListener("click",e=>{e.preventDefault();history.replaceState(null,"","#administracao");showAdminArea()});
if(location.hash==="#administracao")showAdminArea();
$("admin-login-form").addEventListener("submit",e=>{
 e.preventDefault();
 const token=$("admin-token").value.trim();if(!token)return;
 sessionStorage.setItem(ADMIN_TOKEN_KEY,token);loadAdmin();
});
$("admin-refresh").addEventListener("click",loadAdmin);
$("admin-logout").addEventListener("click",()=>{
 sessionStorage.removeItem(ADMIN_TOKEN_KEY);$("admin-token").value="";
 $("admin-content").hidden=true;$("admin-refresh").hidden=true;$("admin-logout").hidden=true;
 $("admin-reservations").innerHTML="";$("admin-questions").innerHTML="";$("admin-metrics").innerHTML="";
 const box=$("admin-message");box.className="message show info";box.textContent="Sessão administrativa encerrada.";
});
$("admin-reservations").addEventListener("click",async e=>{
 const button=e.target.closest("[data-admin-action]");if(!button)return;
 const action=button.dataset.adminAction,code=button.dataset.code;
 const card=button.closest("[data-admin-card]");
 const reason=card?.querySelector("[data-reject-reason]")?.value.trim()||"";
 const labels={approve:"aprovar esta solicitação","confirm-payment":"confirmar o pagamento desta solicitação",reject:"recusar esta solicitação"};
 if(!confirm(`Confirma ${labels[action]}?`))return;
 button.disabled=true;const box=$("admin-message");box.className="message show info";box.textContent="Registrando decisão administrativa…";
 try{
  await adminFetch(`/ads/reservations/${encodeURIComponent(code)}/${action}`,{
   method:"POST",body:action==="reject"?JSON.stringify({reason:reason||null}):undefined});
  await loadAdmin();
  box.className="message show info";box.textContent="Decisão registrada e comunicações automáticas processadas.";
 }catch(err){button.disabled=false;box.className="message show error";box.textContent=err.message}
});

/* Veiculação: campanha paga vigente tem prioridade; sem campanha ativa,
   entra propaganda própria mensurável. Impressão só conta com o espaço
   realmente visível (pelo menos metade, por um segundo). */
function adImageUrl(path){return path&&path.startsWith("/")?API_URL+path:path}
function renderActiveAd(space,ad){
 const slot=document.querySelector(`[data-ad-slot="${space==="lateral"?"lateral-desktop":"inferior"}"]`);
 if(!slot||!ad)return;
 const link=document.createElement("a");
 link.href=API_URL+ad.click_path;link.target="_blank";link.rel="sponsored noopener";
 if(ad.kind==="house"){
  link.className="house-ad";link.dataset.houseAd=space;
  link.setAttribute("aria-label",`Publicidade: ${ad.brand||"AI Pill"} no YouTube`);
  const brand=document.createElement("span");brand.className="house-ad-brand";brand.textContent=ad.brand||"AI Pill";
  const copy=document.createElement("span");copy.className="house-ad-copy";
  const headline=document.createElement("strong");headline.textContent=ad.headline||"";
  const cta=document.createElement("span");cta.textContent=ad.cta||"Conhecer";
  copy.append(headline,cta);link.append(brand,copy);
 }else{
  link.setAttribute("aria-label","Publicidade");
  const picture=document.createElement("picture");
  if(space==="inferior"&&ad.images?.mobile){
   const source=document.createElement("source");
   source.media="(max-width:620px)";source.srcset=adImageUrl(ad.images.mobile);picture.appendChild(source);
  }
  const img=document.createElement("img");
  img.src=adImageUrl(ad.images?.desktop);img.alt="";img.loading="lazy";img.decoding="async";
  picture.appendChild(img);link.appendChild(picture);
 }
 slot.replaceChildren(link);slot.classList.add("live");
 let timer=null,sent=false;
 const send=()=>{if(sent)return;sent=true;
  fetch(API_URL+"/ads/impression",{method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({token:ad.impression_token}),keepalive:true}).catch(()=>{})};
 if("IntersectionObserver" in window){
  const observer=new IntersectionObserver(entries=>{
   for(const entry of entries){
    if(entry.isIntersecting&&entry.intersectionRatio>=0.5){
     if(!timer)timer=setTimeout(()=>{observer.disconnect();send()},1000);
    }else if(timer){clearTimeout(timer);timer=null}
   }},{threshold:[0.5]});
  observer.observe(slot);
 }
}
async function loadActiveAds(){
 try{
  const r=await fetch(API_URL+"/ads/active",{cache:"no-store"});
  if(!r.ok)return;const data=await r.json();
  renderActiveAd("inferior",data.ads?.inferior);
  renderActiveAd("lateral",data.ads?.lateral);
 }catch(e){}
}

if(ADVERTISER_PORTAL_ENABLED)loadAds();loadActiveAds();

form.addEventListener("submit",async event=>{
  event.preventDefault();
  if(busy) return;
  clearMessage();result.classList.remove("show");
  const info=refreshField();
  if(info.state!=="valid"){
    showMessage("error",T.checkLink,info.text+".");
    urlInput.focus();return;
  }
  previewStarted=true;track("preview_start",{platform:info.platform});setBusy(true);
  const controller=new AbortController();
  const timeout=setTimeout(()=>controller.abort(),75000);
  try{
    const response=await fetch(API_URL+"/extract",{
      method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({url:urlInput.value.trim()}),
      signal:controller.signal
    });
    const data=await response.json().catch(()=>({}));
    if(!response.ok) throw new Error(data.detail||T.noAccess);
    if(!data.download_url||!String(data.download_url).startsWith("https://")) throw new Error(T.noSafe);
    download.href=data.download_url;
    renderCarousel(data.items);
    $("result-title").textContent=T.verifyTitle;
    $("result-detail").textContent=[data.title,data.uploader?T.by+data.uploader:""].filter(Boolean).join(" · ")||T.verifyDetail;
    const preview=$("preview"),previewImg=$("preview-img");
    if(currentItems.length>1){preview.hidden=true;previewImg.removeAttribute("src")}else if(data.thumbnail_url&&String(data.thumbnail_url).startsWith("https://")){
      previewImg.classList.remove("loaded");previewImg.onload=()=>previewImg.classList.add("loaded");previewImg.onerror=()=>{preview.hidden=true};
      previewImg.src=data.thumbnail_url;preview.hidden=false;
    }else{preview.hidden=true;previewImg.removeAttribute("src")}
    $("caption-text").value=data.caption||"";
    $("caption-text").placeholder=T.noCaptionPh;
    $("copy-caption").disabled=!data.caption;
    track("preview_success",{platform:info.platform});result.classList.add("show");
    showMessage("info",T.previewReady,currentItems.length>1?T.previewMany:T.previewOne);
    result.focus({preventScroll:false});
  }catch(error){
    const text=error.name==="AbortError"
      ?T.timeout
      :(error.message||T.failed);
    track("preview_error",{target:error.name==="AbortError"?"timeout":"api",platform:info.platform});showMessage("error",T.notFound,text+T.notFoundHint);
  }finally{
    clearTimeout(timeout);setBusy(false);
  }
});
