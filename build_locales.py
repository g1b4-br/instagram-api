"""SocialLink i18n: dicionário central (i18n.json) -> páginas pré-renderizadas.

Fonte única de texto: static/index.html (pt-BR) + i18n.json (todas as línguas).
O servidor (main.py) chama render_all() na subida e serve o HTML pronto de
cada idioma em /<idioma>/ — indexável, com canonical/hreflang próprios.
Uso manual: python3 build_locales.py  (grava static/<idioma>/index.html)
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


def hreflang_links() -> str:
    links = [
        f'<link rel="alternate" hreflang="{meta["hreflang"]}" href="{BASE}/{path}/">'
        for path, meta in LOCALES.items()
    ]
    links.append(f'<link rel="alternate" hreflang="x-default" href="{BASE}/">')
    return "\n".join(links)


def selector(current: str) -> str:
    options = []
    for path, meta in sorted(LOCALES.items(), key=lambda item: item[1]["name"].lower()):
        selected = " selected" if path == current else ""
        options.append(
            f'<option value="/{path}/" lang="{meta["hreflang"]}"{selected}>'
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
    url = f"{BASE}/{locale}/"
    page = page.replace(
        f'<link rel="canonical" href="{BASE}/">',
        f'<link rel="canonical" href="{url}">\n{hreflang_links()}', 1)
    page = page.replace(
        f'<meta property="og:url" content="{BASE}/">',
        f'<meta property="og:url" content="{url}">', 1)
    page = page.replace(
        '<meta property="og:locale" content="pt_BR">',
        f'<meta property="og:locale" content="{meta["og"]}">', 1)
    page = page.replace(f'"url":"{BASE}/"', f'"url":"{url}"', 1)
    page = page.replace(
        '"inLanguage":"pt-BR"', f'"inLanguage":"{meta["hreflang"]}"', 1)
    page = page.replace(
        '<div class="header-actions">',
        selector(locale) + '<div class="header-actions">', 1)
    dynamic = {key: strings[key] for key in DYNAMIC_KEYS}
    page = page.replace(
        '<script src="/app.js" defer></script>',
        "<script>window.SOCIALLINK_I18N="
        + json.dumps(dynamic, ensure_ascii=False)
        + ';</script>\n<script src="/app.js" defer></script>', 1)
    return page


def render_all() -> dict:
    source = (STATIC / "index.html").read_text(encoding="utf-8")
    return {locale: render(locale, source) for locale in LOCALES}


def main() -> None:
    for locale, page in render_all().items():
        out = STATIC / locale / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")
        print("gerado", out)


if __name__ == "__main__":
    main()
