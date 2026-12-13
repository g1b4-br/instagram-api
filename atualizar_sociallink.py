"""SocialLink — fluxo automatizado de atualização (um comando só).

Regra do Rodrigo (2026-12-12): ele não confere um milhão de línguas; a
revisão é nossa. NADA publica sem passar pelas TRÊS revisões, sempre:
  Revisão 1 — completude: chaves, placeholders, espaços, metadados,
              âncoras do template (texto que a tradução precisa substituir).
  Revisão 2 — qualidade de tradução e terminologia de busca por língua:
              texto não traduzido (igual ao pt-BR ou ao inglês), título/
              descrição de busca, alfabeto esperado da língua, resíduo E
              ortografia contra dicionário aberto da língua (ortografia.py;
              termo fora do dicionário sinaliza para leitura nossa e
              reprova até corrigir ou aceitar com registro).
  Revisão 3 — SEO/renderização (desenho vigente): URL única com canonical
              única e sem hreflang, língua de quem entra, direção RTL,
              seletor, sitemap raiz+tarefas; com --deploy/--verificar,
              também ao vivo no site.
Erro em qualquer revisão = não publica; corrige, roda de novo (re-revisão).

Uso:
  python3 atualizar_sociallink.py             # 3 revisões + testes (não publica)
  python3 atualizar_sociallink.py --deploy    # revisões + testes + push + verifica ao vivo
  python3 atualizar_sociallink.py --verificar # só revisão 3 ao vivo (checagem mensal)
  python3 atualizar_sociallink.py --sem-testes

Deploy = push dos arquivos-fonte para g1b4-br/instagram-api (main) pelo
conector GitHub; o Render faz auto-deploy. Sitemap e páginas são gerados
pelo servidor a partir de i18n.json, então regenerar = validar o dicionário
e as páginas renderizadas; não há arquivo de sitemap para editar à mão.
"""
import argparse
import json
import re
import subprocess
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
BASE = "https://instagram-api-xd5f.onrender.com"
OWNER, REPO, BRANCH = "g1b4-br", "instagram-api", "main"
DEPLOY_FILES = [
    "main.py", "build_locales.py", "atualizar_sociallink.py",
    "ortografia.py", "i18n.json", ".gitignore",
    "dicionarios/MANIFESTO.md", "dicionarios/CORRECOES.md",
    "dicionarios/REVISAO-ORTOGRAFIA.md", "dicionarios/termos-aceitos.json",
    "static/index.html", "static/app.js", "static/style.css",
    "render.yaml", "requirements.txt",
]
# Alfabeto esperado no título/h1 por língua (revisão 2). Línguas latinas
# ficam de fora: o controle delas é "não ficou igual ao pt-BR/inglês".
EXPECTED_SCRIPT = {
    "ar": "ARABIC", "fa": "ARABIC", "ur": "ARABIC", "ps": "ARABIC",
    "he": "HEBREW", "el": "GREEK", "ru": "CYRILLIC",
    "uk": "CYRILLIC", "bg": "CYRILLIC", "sr": "CYRILLIC", "mk": "CYRILLIC",
    "kk": "CYRILLIC", "mn": "CYRILLIC", "hy": "ARMENIAN", "ka": "GEORGIAN",
    "hi": "DEVANAGARI", "mr": "DEVANAGARI", "ne": "DEVANAGARI",
    "bn": "BENGALI", "as": "BENGALI", "pa": "GURMUKHI", "gu": "GUJARATI",
    "or": "ORIYA", "ta": "TAMIL", "te": "TELUGU", "kn": "KANNADA",
    "ml": "MALAYALAM", "si": "SINHALA", "th": "THAI", "lo": "LAO",
    "km": "KHMER", "my": "MYANMAR", "am": "ETHIOPIC",
    "zh-cn": "CJK", "zh-tw": "CJK", "ja": "CJK", "ko": "HANGUL",
}
RTL = {"ar", "he", "fa", "ur", "ps"}
# Chaves que podem legitimamente coincidir com o pt-BR (cognatos/marca).
SAME_AS_PT_OK = {"by", "all", "copied", "searching", "checkingStatus",
                 "adLabel", "networksAria", "home", "skip"}


def load():
    data = json.loads((ROOT / "i18n.json").read_text(encoding="utf-8"))
    return data["locales"]


# ---------------------------------------------------------------- revisão 1
def revisao1_completude(locales):
    erros, avisos = [], []
    base = locales["pt-br"]["strings"]
    base_keys = set(base)
    template = (ROOT / "static/index.html").read_text(encoding="utf-8")
    sys.path.insert(0, str(ROOT))
    from build_locales import DYNAMIC_KEYS, REPLACEMENTS

    for pt_text, key in REPLACEMENTS:
        if pt_text not in template:
            erros.append(f"template: âncora ausente p/ '{key}' "
                         f"({pt_text[:40]!r}...) — tradução não seria aplicada")
        real = {"networksAriaAttr": "networksAria", "adLabelAttr": "adLabel",
                "adLabelText": "adLabel", "adminText": "admin",
                "toolAriaAttr": "toolAria", "downloadBtnSpan": "downloadBtn",
                "pasteBtnText": "pasteBtn", "allText": "all"}.get(key, key)
        if real not in base_keys:
            erros.append(f"REPLACEMENTS usa chave inexistente '{key}'")
    for key in DYNAMIC_KEYS:
        if key not in base_keys:
            erros.append(f"DYNAMIC_KEYS usa chave inexistente '{key}'")

    hreflangs = {}
    for loc, meta in locales.items():
        s = meta.get("strings", {})
        for field in ("hreflang", "name", "og"):
            if not str(meta.get(field, "")).strip():
                erros.append(f"{loc}: metadado '{field}' vazio")
        hl = meta.get("hreflang", "")
        if hl in hreflangs:
            erros.append(f"{loc}: hreflang '{hl}' duplicado ({hreflangs[hl]})")
        hreflangs[hl] = loc
        if meta.get("dir", "ltr") not in ("ltr", "rtl"):
            erros.append(f"{loc}: dir inválido {meta.get('dir')!r}")
        if (loc in RTL) != (meta.get("dir") == "rtl"):
            erros.append(f"{loc}: direção RTL inconsistente")
        if set(s) != base_keys:
            erros.append(f"{loc}: chaves divergem "
                         f"(faltam {sorted(base_keys - set(s))}, "
                         f"sobram {sorted(set(s) - base_keys)})")
            continue
        for key, value in s.items():
            if not isinstance(value, str) or not value.strip():
                erros.append(f"{loc}.{key}: vazio")
                continue
            ph = sorted(re.findall(r"\{\w+\}", value))
            ph_base = sorted(re.findall(r"\{\w+\}", base[key]))
            if ph != ph_base:
                erros.append(f"{loc}.{key}: placeholders {ph} != pt-BR {ph_base}")
            if value != value.strip() and base[key] == base[key].strip():
                avisos.append(f"{loc}.{key}: espaço sobrando nas pontas")
            if "  " in value:
                avisos.append(f"{loc}.{key}: espaço duplo")
    return erros, avisos


# ---------------------------------------------------------------- revisão 2
def _script_of(text):
    scripts = set()
    for ch in text:
        if ch.isalpha():
            try:
                scripts.add(unicodedata.name(ch).split()[0])
            except ValueError:
                pass
    return scripts


def revisao2_qualidade(locales):
    erros, avisos = [], []
    pt = locales["pt-br"]["strings"]
    en = locales["en"]["strings"]
    for loc, meta in locales.items():
        s = meta["strings"]
        if set(s) != set(pt):
            continue  # completude é a revisão 1; aqui não quebra
        if loc not in ("pt-br", "pt-pt"):
            same = [k for k in s if s[k] == pt[k] and k not in SAME_AS_PT_OK]
            if len(same) > 3:
                erros.append(f"{loc}: {len(same)} textos iguais ao pt-BR "
                             f"(não traduzidos?): {same[:6]}")
        if loc not in ("en", "en-gb"):
            same_en = [k for k in s if s[k] == en[k]]
            if len(same_en) > 8:
                erros.append(f"{loc}: {len(same_en)} textos iguais ao inglês "
                             f"(fallback não traduzido?)")
        # Terminologia de busca: título com marca + termo de baixar na língua,
        # descrição em tamanho útil para o Google.
        if not s["title"].startswith("SocialLink"):
            erros.append(f"{loc}: título sem a marca SocialLink")
        if not 15 <= len(s["title"]) <= 90:
            avisos.append(f"{loc}: título com {len(s['title'])} caracteres")
        if not 50 <= len(s["metaDesc"]) <= 320:
            avisos.append(f"{loc}: metaDesc com {len(s['metaDesc'])} caracteres")
        for key in ("title", "metaDesc", "h1", "downloadBtn"):
            if re.search(r"(?i:lorem)|\bTODO\b|\bXXX\b|\{\{", s[key]):
                erros.append(f"{loc}.{key}: resíduo de rascunho")
        expected = EXPECTED_SCRIPT.get(loc)
        if expected:
            found = _script_of(s["title"] + s["h1"] + s["metaDesc"])
            ok = expected in found or (expected == "CJK" and
                                       found & {"CJK", "HIRAGANA", "KATAKANA"})
            if not ok:
                erros.append(f"{loc}: alfabeto esperado {expected} não "
                             f"encontrado no título/h1/descrição ({found})")
    import ortografia
    o_erros, o_avisos, sinalizados = ortografia.verificar(locales)
    ortografia.gravar_relatorio(sinalizados)
    return erros + o_erros, avisos + o_avisos


# ---------------------------------------------------------------- revisão 3
def revisao3_renderizacao(locales):
    """Desenho vigente (Rodrigo, 2026-12-12): URL única, língua de quem
    entra (cookie/navegador), canonical única, sem hreflang nem páginas
    por idioma; indexáveis são a raiz e as páginas por tarefa real."""
    erros, avisos = [], []
    sys.path.insert(0, str(ROOT))
    from build_locales import TASKS, render_all, render_all_tasks
    pages = render_all()
    n = len(locales)
    for loc, meta in locales.items():
        page = pages[loc]
        checks = [
            (f'<html lang="{meta["hreflang"]}" dir="{meta.get("dir", "ltr")}"'
             in page, "lang/dir"),
            (f'<link rel="canonical" href="{BASE}/">' in page,
             "canonical única"),
            ('hreflang=' not in page, "sem hreflang (desenho atual)"),
            (f'<meta property="og:locale" content="{meta["og"]}">' in page,
             "og:locale"),
            (f'"inLanguage":"{meta["hreflang"]}"' in page, "JSON-LD inLanguage"),
            (page.count("<option value=") >= n, "seletor de línguas"),
            ("window.SOCIALLINK_I18N=" in page, "mensagens dinâmicas"),
        ]
        for ok, label in checks:
            if not ok:
                erros.append(f"{loc}: renderização sem {label}")
        if loc != "pt-br" and "Cole o link. Baixe." in page:
            erros.append(f"{loc}: h1 ficou em português")
    for slug, page in render_all_tasks().items():
        if f'<link rel="canonical" href="{BASE}/{slug}/">' not in page:
            erros.append(f"tarefa {slug}: sem canonical própria")
    avisos.append(f"sitemap esperado: raiz + {len(TASKS)} tarefas")
    return erros, avisos


def _get(url, headers=None, timeout=60):
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.geturl(), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, url, e.read().decode("utf-8", "replace")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def revisao3_ao_vivo(locales, tentativas=1, espera=0):
    """Confere o site publicado. Render free pode demorar a acordar."""
    sys.path.insert(0, str(ROOT))
    from build_locales import TASKS
    opener = urllib.request.build_opener(_NoRedirect)
    erros = []
    for tentativa in range(tentativas):
        erros = []
        status, _, _ = _get(f"{BASE}/health")
        if status != 200:
            erros.append(f"/health -> {status}")
        status, _, sitemap = _get(f"{BASE}/sitemap.xml")
        urls = sitemap.count("<url>")
        if status != 200 or urls != len(TASKS) + 1:
            erros.append(f"sitemap -> {status}, {urls} URLs "
                         f"(esperado raiz + {len(TASKS)} tarefas)")
        if 'hreflang' in sitemap:
            erros.append("sitemap com hreflang (desenho atual é sem)")
        # Detecção na mesma URL: navegador árabe recebe lang=ar dir=rtl.
        status, _, page = _get(f"{BASE}/",
                               headers={"Accept-Language": "ar-EG,ar;q=0.9"})
        if status != 200 or '<html lang="ar" dir="rtl"' not in page:
            erros.append(f"detecção raiz ar -> {status}, sem lang/dir RTL")
        if f'<link rel="canonical" href="{BASE}/">' not in page:
            erros.append("raiz sem canonical única ao vivo")
        # URL antiga de idioma redireciona 301 para a raiz.
        req = urllib.request.Request(f"{BASE}/ja/")
        try:
            with opener.open(req, timeout=60) as r:
                status, location = r.status, r.headers.get("Location", "")
        except urllib.error.HTTPError as e:
            status, location = e.code, e.headers.get("Location", "")
        if status != 301 or not location.endswith("/"):
            erros.append(f"/ja/ antiga -> {status} {location!r} (esperado 301 /)")
        for slug in list(TASKS)[:3]:
            status, _, page = _get(f"{BASE}/{slug}/")
            if status != 200:
                erros.append(f"/{slug}/ -> {status}")
        if not erros:
            return []
        if tentativa + 1 < tentativas:
            time.sleep(espera)
    return erros


# ------------------------------------------------------------------- etapas
def rodar_testes():
    venv = ROOT.parent / ".venv/bin/python"
    python = str(venv) if venv.exists() else sys.executable
    r = subprocess.run([python, "-m", "pytest", "tests/", "-q"],
                       cwd=ROOT, capture_output=True, text=True)
    print(r.stdout.strip()[-500:] or r.stderr.strip()[-500:])
    return r.returncode == 0


def deploy(mensagem):
    paths_file = Path("/tmp/sociallink-deploy-paths.bin")
    paths_file.write_bytes(b"\0".join(p.encode() for p in DEPLOY_FILES) + b"\0")
    r = subprocess.run(
        ["/opt/hatch/bin/github", "push-files", "--owner", OWNER,
         "--repo", REPO, "--branch", BRANCH, "--message", mensagem,
         "--source-dir", str(ROOT), "--paths-file", str(paths_file)],
        capture_output=True, text=True)
    print((r.stdout + r.stderr).strip()[-1500:])
    return r.returncode == 0, r.stdout + r.stderr


def relatorio(nome, erros, avisos):
    status = "APROVADA" if not erros else "REPROVADA"
    print(f"\n{nome}: {status} ({len(erros)} erros, {len(avisos)} avisos)")
    for e in erros[:30]:
        print("  ERRO:", e)
    for a in avisos[:10]:
        print("  aviso:", a)
    return not erros


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--deploy", action="store_true",
                    help="publica depois das 3 revisões + testes")
    ap.add_argument("--verificar", action="store_true",
                    help="só a revisão 3 ao vivo (checagem mensal)")
    ap.add_argument("--sem-testes", action="store_true")
    ap.add_argument("--mensagem", default="SocialLink: atualizacao automatizada "
                    "(3 revisoes aprovadas)")
    args = ap.parse_args()
    locales = load()
    print(f"SocialLink: {len(locales)} línguas/variantes")

    if args.verificar:
        ok = relatorio("Revisão 3 ao vivo",
                       revisao3_ao_vivo(locales, tentativas=3, espera=20), [])
        return 0 if ok else 1

    ok = relatorio("Revisão 1 — completude", *revisao1_completude(locales))
    ok = relatorio("Revisão 2 — qualidade/terminologia",
                   *revisao2_qualidade(locales)) and ok
    ok = relatorio("Revisão 3 — SEO/renderização",
                   *revisao3_renderizacao(locales)) and ok
    if not ok:
        print("\nNÃO PUBLICOU: corrija os erros e rode de novo (re-revisão).")
        return 1
    if not args.sem_testes:
        print("\nTestes:")
        if not rodar_testes():
            print("NÃO PUBLICOU: testes falharam.")
            return 1
    if not args.deploy:
        print("\nTrês revisões aprovadas. Para publicar: --deploy")
        return 0
    print("\nPublicando (push -> Render auto-deploy)...")
    pushed, _ = deploy(args.mensagem)
    if not pushed:
        print("Deploy falhou no push; nada foi publicado por este fluxo.")
        return 1
    print("Verificando ao vivo (Render pode levar minutos)...")
    ok = relatorio("Revisão 3 ao vivo pós-deploy",
                   revisao3_ao_vivo(locales, tentativas=12, espera=30), [])
    print("\nPublicado e verificado." if ok else
          "\nPush feito, mas a verificação ao vivo ainda não passou — "
          "rode --verificar em alguns minutos.")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
