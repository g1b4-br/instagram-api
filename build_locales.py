"""SocialLink: página principal forte + páginas por tarefa real.

Decisão do Rodrigo (2026-12-12): tirar as 83 línguas como páginas indexáveis
separadas. A detecção de idioma continua só para quem entra: a mesma URL /
é servida na língua do navegador/cookie, com canonical única e sem hreflang,
para não gerar páginas em escala. As páginas indexáveis são a raiz e uma por
tarefa real (rede que já funciona), em pt-BR, ligadas por links internos.
"""
import html as html_lib
import json
from pathlib import Path

BASE = "https://instagram-api-xd5f.onrender.com"
ROOT = Path(__file__).parent
STATIC = ROOT / "static"
DATA = json.loads((ROOT / "i18n.json").read_text(encoding="utf-8"))
LOCALES = DATA["locales"]  # path -> {hreflang, name, og, dir, strings}

# Chaves dinâmicas (mensagens do app.js); o restante é interface/SEO do HTML.
DYNAMIC_KEYS = [
    "incomplete", "https", "badData", "unsupported", "missingPost", "ready",
    "searching", "download", "checking", "slow", "copied", "manualCopy",
    "pasted", "pastedNext", "pasteKeys", "pasteDenied", "dlSelected",
    "selectOne", "dlFile", "selectImagesN", "imageOf", "selectImage",
    "downloading", "dlOne", "dlMany", "linkCopiedBody", "linkCopied",
    "noText", "noCaption", "captionCopiedBody", "captionCopied", "light",
    "dark", "metricsOff", "unstable", "checkLink", "noAccess", "noSafe",
    "verifyTitle", "by", "verifyDetail", "noCaptionPh", "previewReady",
    "previewMany", "previewOne", "timeout", "failed", "notFound",
    "notFoundHint",
]

# (texto exato no template pt-BR, chave) — do mais longo para o mais curto,
# para nenhuma substituição curta comer parte de uma longa.
REPLACEMENTS = [
    ("Utilizamos métricas agregadas de uso, sem armazenar links, legendas ou trajetórias individuais do cursor. O usuário é responsável pela utilização da ferramenta e pelo cumprimento das regras das plataformas e dos direitos de terceiros.", "footerNote"),
    ("Baixe vídeos, fotos e carrosséis do Instagram, TikTok, X, Facebook, Reddit e outras redes sociais. Cole o link, confira a prévia e baixe. Tudo num lugar só.", "metaDesc"),
    ("Cole o link, confira a prévia e baixe vídeos, fotos e carrosséis das principais redes sociais. Tudo num lugar só.", "ogDesc"),
    ("Cole o link, confira a prévia e baixe vídeos, fotos e carrosséis das principais redes sociais.", "twitterDesc"),
    ("Ferramenta para baixar vídeos, fotos e carrosséis das principais redes sociais a partir do link da publicação.", "schemaDesc"),
    ("SocialLink — Baixar vídeos e fotos de redes sociais", "title"),
    ("Verifique a pré-visualização antes de iniciar o download.", "previewCaption"),
    ("Desativar métricas de uso anônimas", "metricsOffBtn"),
    ("Miniatura da publicação encontrada", "thumbAlt"),
    ("Texto completo da publicação", "captionAria"),
    ("IA sem enrolação, todos os dias.", "adCopy1"),
    ("As notícias de IA do dia, em uma pílula.", "adCopy2"),
    ("Publicidade: AI Pill no YouTube", "adAria"),
    ("Ir direto para a ferramenta", "skip"),
    ("Consultando a publicação…", "checkingPost"),
    ("Conteúdo localizado", "foundTitle"),
    ("Selecione as imagens", "selectImages"),
    ("Legenda da publicação", "captionLabel"),
    ("Ativar modo escuro", "darkMode"),
    ("Cole o link. Baixe.", "h1"),
    ('aria-label="Redes sociais"', "networksAriaAttr"),
    ("SocialLink, início", "home"),
    ("Conhecer o canal", "adCta1"),
    ("Assistir no YouTube", "adCta2"),
    ("Cole o link aqui", "pasteLabel"),
    ("Copiar legenda", "copyCaption"),
    ("Baixar arquivo", "downloadFile"),
    ("Nova consulta", "newSearch"),
    ("Limpar link", "clearLink"),
    ('aria-label="Publicidade"', "adLabelAttr"),
    (">Publicidade<", "adLabelText"),
    (">Administração<", "adminText"),
    ("Copiar link", "copyLink"),
    ("Verificando", "checkingStatus"),
    ('aria-label="Baixar"', "toolAriaAttr"),
    ('<span id="go-label">Baixar</span>', "downloadBtnSpan"),
    ("Colar\n", "pasteBtnText"),
    (" Todas", "allText"),
]


def _esc(value: str) -> str:
    return html_lib.escape(value, quote=True)


def _replacement(key: str, strings: dict) -> str:
    if key == "networksAriaAttr":
        return f'aria-label="{_esc(strings["networksAria"])}"'
    if key == "adLabelAttr":
        return f'aria-label="{_esc(strings["adLabel"])}"'
    if key == "adLabelText":
        return f'>{_esc(strings["adLabel"])}<'
    if key == "adminText":
        return f'>{_esc(strings["admin"])}<'
    if key == "toolAriaAttr":
        return f'aria-label="{_esc(strings["toolAria"])}"'
    if key == "downloadBtnSpan":
        return f'<span id="go-label">{_esc(strings["downloadBtn"])}</span>'
    if key == "pasteBtnText":
        return f'{_esc(strings["pasteBtn"])}\n'
    if key == "allText":
        return f' {_esc(strings["all"])}'
    return _esc(strings[key])


def selector(current: str) -> str:
    options = []
    for path, meta in sorted(LOCALES.items(), key=lambda item: item[1]["name"].lower()):
        selected = " selected" if path == current else ""
        options.append(
            f'<option value="{path}" lang="{meta["hreflang"]}"{selected}>'
            f'{_esc(meta["name"])}</option>'
        )
    return (
        '<nav class="lang-selector">'
        '<select id="lang-select" aria-label="Language / Idioma">'
        + "".join(options)
        + "</select></nav>\n      "
    )


def render(locale: str, source: str) -> str:
    meta = LOCALES[locale]
    strings = meta["strings"]
    page = source
    if locale != "pt-br":
        for pt_text, key in REPLACEMENTS:
            page = page.replace(pt_text, _replacement(key, strings))
        page = page.replace(
            'Tudo num <span class="gradient">lugar só.</span>',
            f'{_esc(strings["taglinePre"])} '
            f'<span class="gradient">{_esc(strings["taglineGradient"])}</span>',
        )
    direction = meta.get("dir", "ltr")
    page = page.replace(
        '<html lang="pt-BR"',
        f'<html lang="{meta["hreflang"]}" dir="{direction}"', 1)
    url = f"{BASE}/"
    # Canonical única: idioma é apresentação para quem entra, não página nova.
    page = page.replace(
        f'<meta property="og:url" content="{BASE}/">',
        f'<meta property="og:url" content="{url}">', 1)
    page = page.replace(
        '<meta property="og:locale" content="pt_BR">',
        f'<meta property="og:locale" content="{meta["og"]}">', 1)

    page = page.replace(
        '"inLanguage":"pt-BR"', f'"inLanguage":"{meta["hreflang"]}"', 1)
    page = page.replace(
        '<div class="header-actions">',
        selector(locale) + '<div class="header-actions">', 1)
    if locale == "pt-br":
        page = page.replace("<footer>", task_links_section() + "<footer>", 1)
    dynamic = {key: strings[key] for key in DYNAMIC_KEYS}
    page = page.replace(
        '<script src="/app.js" defer></script>',
        "<script>window.SOCIALLINK_I18N="
        + json.dumps(dynamic, ensure_ascii=False)
        + ';</script>\n<script src="/app.js" defer></script>', 1)
    return page


# --- Páginas por tarefa real (indexáveis, pt-BR) ---
# Uma por rede que já funciona de verdade na ferramenta. Texto próprio e
# honesto: o que faz, o que não faz, perguntas reais visíveis.
TASKS = {
    "baixar-instagram": {
        "name": "Instagram",
        "title": "Baixar vídeos e fotos do Instagram — SocialLink",
        "desc": "Baixe vídeos, fotos e carrosséis públicos do Instagram a partir do link da publicação. Cole o link, confira a prévia e baixe, sem instalar nada.",
        "h1": "Baixar do Instagram",
        "intro": "Cole o link de uma publicação pública do Instagram e o SocialLink localiza o vídeo, a foto ou as imagens do carrossel para você baixar. Funciona com reels, vídeos do feed e fotos, sempre a partir do link da publicação.",
        "limits": "Não funciona com conta privada, stories que exigem login nem conteúdo que a plataforma só entrega para quem está conectado. O SocialLink não pede sua senha e não entra na sua conta: só lê o que a publicação pública já expõe.",
        "faq": [
            ("Preciso entrar na minha conta do Instagram?", "Não. Você só cola o link público da publicação. Nunca pedimos senha."),
            ("Dá para baixar carrossel inteiro?", "Sim. Quando a publicação tem várias imagens, você escolhe quais baixar ou baixa todas."),
            ("Por que um link não funcionou?", "Conta privada, publicação apagada ou conteúdo que exige login não é acessível sem a sua conta, e nós não contornamos isso."),
        ],
    },
    "baixar-tiktok": {
        "name": "TikTok",
        "title": "Baixar vídeos do TikTok — SocialLink",
        "desc": "Baixe vídeos públicos do TikTok a partir do link. Cole o link, confira a prévia e baixe o arquivo, sem instalar aplicativo.",
        "h1": "Baixar do TikTok",
        "intro": "Cole o link de um vídeo público do TikTok e baixe o arquivo direto no seu aparelho. Serve para guardar um vídeo que você quer rever offline ou usar como referência, sempre respeitando os direitos de quem publicou.",
        "limits": "Vídeo de conta privada ou removido pelo autor não é acessível. O arquivo baixado é o que a plataforma entrega publicamente; não removemos marca d'água nem alteramos o vídeo.",
        "faq": [
            ("O vídeo vem com marca d'água?", "Vem como a plataforma entrega publicamente. Não editamos o arquivo."),
            ("Preciso de aplicativo?", "Não. É só colar o link nesta página, no celular ou no computador."),
            ("Posso baixar vídeo de conta privada?", "Não. Sem acesso público, a ferramenta não alcança o vídeo, e não pedimos seu login."),
        ],
    },
    "baixar-x": {
        "name": "X",
        "title": "Baixar vídeos e fotos do X — SocialLink",
        "desc": "Baixe vídeos e fotos de publicações públicas do X (antigo Twitter) a partir do link do post. Cole, confira a prévia e baixe.",
        "h1": "Baixar do X",
        "intro": "Cole o link de um post público do X com vídeo ou foto e baixe o arquivo. Útil para guardar um vídeo que está circulando sem depender de a publicação continuar no ar.",
        "limits": "Post de conta protegida, apagado ou que exige login não é acessível. Não pedimos sua conta nem contornamos a proteção de quem publica.",
        "faq": [
            ("Funciona com link do antigo Twitter?", "Sim, links twitter.com e x.com são aceitos."),
            ("Dá para baixar só a foto do post?", "Sim. A prévia mostra o conteúdo localizado e você baixa o arquivo correspondente."),
            ("Preciso ter conta no X?", "Não para post público. Só colar o link."),
        ],
    },
    "baixar-facebook": {
        "name": "Facebook",
        "title": "Baixar vídeos do Facebook — SocialLink",
        "desc": "Baixe vídeos públicos do Facebook a partir do link da publicação. Cole o link, confira a prévia e baixe, sem programa instalado.",
        "h1": "Baixar do Facebook",
        "intro": "Cole o link de um vídeo público do Facebook, de página ou perfil aberto, e baixe o arquivo. Bom para guardar um vídeo de página que você acompanha e quer rever sem abrir a rede social.",
        "limits": "Vídeo restrito a amigos, grupo fechado ou que exige login não é acessível. A ferramenta não entra na sua conta e não contorna a privacidade de quem publicou.",
        "faq": [
            ("Funciona com vídeo de página pública?", "Sim, desde que o vídeo esteja público no link colado."),
            ("E vídeo de grupo fechado?", "Não. Grupo fechado exige acesso de membro, e nós não usamos o seu login."),
            ("Preciso instalar alguma coisa?", "Não. Funciona direto no navegador."),
        ],
    },
    "baixar-reddit": {
        "name": "Reddit",
        "title": "Baixar vídeos e imagens do Reddit — SocialLink",
        "desc": "Baixe vídeos e imagens de posts públicos do Reddit a partir do link. Cole o link do post, confira a prévia e baixe.",
        "h1": "Baixar do Reddit",
        "intro": "Cole o link de um post público do Reddit com vídeo ou imagem e baixe o arquivo. Serve para guardar aquele vídeo de comunidade que some no meio do feed.",
        "limits": "Post em comunidade privada, removido ou que exige login não é acessível. Não pedimos sua conta do Reddit nem contornamos regras de comunidade.",
        "faq": [
            ("Funciona com vídeo hospedado no Reddit?", "Sim, quando o post público expõe o arquivo no link."),
            ("E imagem de post?", "Também. A prévia mostra o conteúdo e você baixa o arquivo."),
            ("Preciso de conta no Reddit?", "Não para post público."),
        ],
    },
}


def task_links_section(current: str = "") -> str:
    items = "".join(
        f'<li><a href="/{slug}/">Baixar do {task["name"]}</a></li>'
        for slug, task in TASKS.items() if slug != current)
    return ('<nav class="task-links" aria-label="Ferramentas por rede social">'
            "<h2>Baixar por rede social</h2><ul>" + items + "</ul></nav>\n")


def render_task(slug: str, source: str) -> str:
    task = TASKS[slug]
    url = f"{BASE}/{slug}/"
    page = source
    page = page.replace("SocialLink — Baixar vídeos e fotos de redes sociais",
                        task["title"])
    page = page.replace(
        "Baixe vídeos, fotos e carrosséis do Instagram, TikTok, X, Facebook, Reddit e outras redes sociais. Cole o link, confira a prévia e baixe. Tudo num lugar só.",
        task["desc"])
    page = page.replace(
        "Cole o link, confira a prévia e baixe vídeos, fotos e carrosséis das principais redes sociais. Tudo num lugar só.",
        task["desc"])
    page = page.replace(
        "Cole o link, confira a prévia e baixe vídeos, fotos e carrosséis das principais redes sociais.",
        task["desc"])
    page = page.replace(
        "Ferramenta para baixar vídeos, fotos e carrosséis das principais redes sociais a partir do link da publicação.",
        task["desc"])
    page = page.replace(f'<link rel="canonical" href="{BASE}/">',
                        f'<link rel="canonical" href="{url}">', 1)
    page = page.replace(f'<meta property="og:url" content="{BASE}/">',
                        f'<meta property="og:url" content="{url}">', 1)
    page = page.replace(f'"url":"{BASE}/"', f'"url":"{url}"', 1)
    page = page.replace('<h1 id="titulo">Cole o link. Baixe.</h1>',
                        f'<h1 id="titulo">{_esc(task["h1"])}</h1>', 1)
    faq_items = "".join(
        f"<h3>{_esc(q)}</h3><p>{_esc(a)}</p>" for q, a in task["faq"])
    section = (
        '<section class="task-info">'
        f"<h2>Como funciona</h2><p>{_esc(task['intro'])}</p>"
        "<ol><li>Copie o link da publicação na rede social.</li>"
        "<li>Cole o link no campo acima e toque em Baixar.</li>"
        "<li>Confira a prévia e baixe o arquivo.</li></ol>"
        f"<h2>O que não funciona</h2><p>{_esc(task['limits'])}</p>"
        f"<h2>Perguntas frequentes</h2>{faq_items}</section>\n")
    page = page.replace('<aside class="ad-slot ad-bottom"',
                        section + '<aside class="ad-slot ad-bottom"', 1)
    page = page.replace("<footer>", task_links_section(slug) + "<footer>", 1)
    faq_schema = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in task["faq"]],
    }
    page = page.replace(
        "</head>",
        '<script type="application/ld+json">'
        + json.dumps(faq_schema, ensure_ascii=False)
        + "</script>\n</head>", 1)
    # Seletor de idioma continua para quem entra; escolher volta para a raiz.
    page = page.replace(
        '<div class="header-actions">',
        selector("pt-br") + '<div class="header-actions">', 1)
    dynamic = {key: LOCALES["pt-br"]["strings"][key] for key in DYNAMIC_KEYS}
    page = page.replace(
        '<script src="/app.js" defer></script>',
        "<script>window.SOCIALLINK_I18N="
        + json.dumps(dynamic, ensure_ascii=False)
        + ';</script>\n<script src="/app.js" defer></script>', 1)
    return page


def render_all_tasks() -> dict:
    source = (STATIC / "index.html").read_text(encoding="utf-8")
    return {slug: render_task(slug, source) for slug in TASKS}


def render_all() -> dict:
    source = (STATIC / "index.html").read_text(encoding="utf-8")
    return {locale: render(locale, source) for locale in LOCALES}


def main() -> None:
    # Só as páginas indexáveis: raiz pt-BR e tarefas. Idioma é apresentação.
    pages = {"": render("pt-br", (STATIC / "index.html").read_text(encoding="utf-8"))}
    pages.update(render_all_tasks())
    for slug, page in pages.items():
        out = STATIC / slug / "index.html" if slug else STATIC / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        if slug:
            out.write_text(page, encoding="utf-8")
        print("gerado", out)


if __name__ == "__main__":
    main()
