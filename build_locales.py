"""Gera as versões pré-renderizadas /pt-br/, /en/ e /es/ a partir de static/index.html.

Fonte única: static/index.html (pt-BR). As traduções cobrem título, metadados e
toda a interface visível da ferramenta. Seções ocultas (portal de anunciantes
desligado e administração) permanecem em português: não são conteúdo público.
Uso: python3 build_locales.py
"""
from pathlib import Path

BASE = "https://instagram-api-xd5f.onrender.com"
STATIC = Path(__file__).parent / "static"

LOCALES = {
    "pt-br": {"lang": "pt-BR", "og": "pt_BR"},
    "en": {"lang": "en", "og": "en_US"},
    "es": {"lang": "es", "og": "es_ES"},
}

# (pt-BR, en, es) — substituições exatas no HTML da ferramenta visível.
STRINGS = [
    ("SocialLink — Baixar vídeos e fotos de redes sociais",
     "SocialLink — Download videos and photos from social media",
     "SocialLink — Descargar videos y fotos de redes sociales"),
    ("Baixe vídeos, fotos e carrosséis do Instagram, TikTok, X, Facebook, Reddit e outras redes sociais. Cole o link, confira a prévia e baixe. Tudo num lugar só.",
     "Download videos, photos and carousels from Instagram, TikTok, X, Facebook, Reddit and other social networks. Paste the link, check the preview and download. Everything in one place.",
     "Descarga videos, fotos y carruseles de Instagram, TikTok, X, Facebook, Reddit y otras redes sociales. Pega el enlace, revisa la vista previa y descarga. Todo en un solo lugar."),
    ("Cole o link, confira a prévia e baixe vídeos, fotos e carrosséis das principais redes sociais. Tudo num lugar só.",
     "Paste the link, check the preview and download videos, photos and carousels from the main social networks. Everything in one place.",
     "Pega el enlace, revisa la vista previa y descarga videos, fotos y carruseles de las principales redes sociales. Todo en un solo lugar."),
    ("Cole o link, confira a prévia e baixe vídeos, fotos e carrosséis das principais redes sociais.",
     "Paste the link, check the preview and download videos, photos and carousels from the main social networks.",
     "Pega el enlace, revisa la vista previa y descarga videos, fotos y carruseles de las principales redes sociales."),
    ("Ferramenta para baixar vídeos, fotos e carrosséis das principais redes sociais a partir do link da publicação.",
     "Tool to download videos, photos and carousels from the main social networks using the post link.",
     "Herramienta para descargar videos, fotos y carruseles de las principales redes sociales desde el enlace de la publicación."),
    ("Ir direto para a ferramenta", "Skip to the tool", "Ir directo a la herramienta"),
    ("SocialLink, início", "SocialLink, home", "SocialLink, inicio"),
    ("Verificando", "Checking", "Verificando"),
    ("Ativar modo escuro", "Turn on dark mode", "Activar modo oscuro"),
    ('aria-label="Publicidade"', 'aria-label="Advertisement"', 'aria-label="Publicidad"'),
    (">Publicidade<", ">Advertisement<", ">Publicidad<"),
    ("Publicidade: AI Pill no YouTube", "Advertisement: AI Pill on YouTube", "Publicidad: AI Pill en YouTube"),
    ("IA sem enrolação, todos os dias.", "AI without the fluff, every day.", "IA sin rodeos, todos los días."),
    ("Conhecer o canal", "Visit the channel", "Conocer el canal"),
    ("As notícias de IA do dia, em uma pílula.", "The day's AI news, in one pill.", "Las noticias de IA del día, en una píldora."),
    ("Assistir no YouTube", "Watch on YouTube", "Ver en YouTube"),
    ("Cole o link. Baixe.", "Paste the link. Download.", "Pega el enlace. Descarga."),
    ('aria-label="Redes sociais"', 'aria-label="Social networks"', 'aria-label="Redes sociales"'),
    ("Tudo num <span class=\"gradient\">lugar só.</span>",
     "Everything in <span class=\"gradient\">one place.</span>",
     "Todo en <span class=\"gradient\">un solo lugar.</span>"),
    ('aria-label="Baixar"', 'aria-label="Download"', 'aria-label="Descargar"'),
    ("Cole o link aqui", "Paste the link here", "Pega el enlace aquí"),
    ("Limpar link", "Clear link", "Borrar enlace"),
    ("Colar\n", "Paste\n", "Pegar\n"),
    ('<span id="go-label">Baixar</span>', '<span id="go-label">Download</span>', '<span id="go-label">Descargar</span>'),
    ("Consultando a publicação…", "Checking the post…", "Consultando la publicación…"),
    ("Conteúdo localizado", "Content found", "Contenido localizado"),
    ("Miniatura da publicação encontrada", "Thumbnail of the post found", "Miniatura de la publicación encontrada"),
    ("Verifique a pré-visualização antes de iniciar o download.",
     "Check the preview before starting the download.",
     "Revisa la vista previa antes de iniciar la descarga."),
    ("Selecione as imagens", "Select the images", "Selecciona las imágenes"),
    (" Todas", " All", " Todas"),
    ("Legenda da publicação", "Post caption", "Texto de la publicación"),
    ("Copiar legenda", "Copy caption", "Copiar texto"),
    ("Texto completo da publicação", "Full text of the post", "Texto completo de la publicación"),
    ("Baixar arquivo", "Download file", "Descargar archivo"),
    ("Copiar link", "Copy link", "Copiar enlace"),
    ("Nova consulta", "New search", "Nueva consulta"),
    ("Desativar métricas de uso anônimas", "Turn off anonymous usage metrics", "Desactivar métricas de uso anónimas"),
    (">Administração<", ">Admin<", ">Administración<"),
    ("Utilizamos métricas agregadas de uso, sem armazenar links, legendas ou trajetórias individuais do cursor. O usuário é responsável pela utilização da ferramenta e pelo cumprimento das regras das plataformas e dos direitos de terceiros.",
     "We use aggregated usage metrics, without storing links, captions or individual cursor paths. Users are responsible for how they use the tool and for complying with platform rules and third-party rights.",
     "Utilizamos métricas agregadas de uso, sin almacenar enlaces, textos ni trayectorias individuales del cursor. El usuario es responsable del uso de la herramienta y del cumplimiento de las reglas de las plataformas y de los derechos de terceros."),
]

SELECTOR = """<nav class="lang-selector" aria-label="Language / Idioma">
        <a href="/pt-br/" hreflang="pt-BR" lang="pt-BR"{pt}>Português</a>
        <a href="/en/" hreflang="en" lang="en"{en}>English</a>
        <a href="/es/" hreflang="es" lang="es"{es}>Español</a>
      </nav>
      """

HREFLANG = "\n".join(
    [f'<link rel="alternate" hreflang="pt-BR" href="{BASE}/pt-br/">',
     f'<link rel="alternate" hreflang="en" href="{BASE}/en/">',
     f'<link rel="alternate" hreflang="es" href="{BASE}/es/">',
     f'<link rel="alternate" hreflang="x-default" href="{BASE}/">'])


def build(locale: str, source: str) -> str:
    meta = LOCALES[locale]
    html = source
    idx = {"pt-br": 0, "en": 1, "es": 2}[locale]
    if idx:
        for row in STRINGS:
            html = html.replace(row[0], row[idx])
    html = html.replace('<html lang="pt-BR"', f'<html lang="{meta["lang"]}"', 1)
    url = f"{BASE}/{locale}/"
    html = html.replace(f'<link rel="canonical" href="{BASE}/">',
                        f'<link rel="canonical" href="{url}">\n{HREFLANG}', 1)
    html = html.replace(f'<meta property="og:url" content="{BASE}/">',
                        f'<meta property="og:url" content="{url}">', 1)
    html = html.replace('<meta property="og:locale" content="pt_BR">',
                        f'<meta property="og:locale" content="{meta["og"]}">\n'
                        '<meta property="og:locale:alternate" content="pt_BR">\n'
                        '<meta property="og:locale:alternate" content="en_US">\n'
                        '<meta property="og:locale:alternate" content="es_ES">', 1)
    html = html.replace(f'"url":"{BASE}/"', f'"url":"{url}"', 1)
    html = html.replace('"inLanguage":"pt-BR"', f'"inLanguage":"{meta["lang"]}"', 1)
    selector = SELECTOR.format(
        pt=' aria-current="true"' if locale == "pt-br" else "",
        en=' aria-current="true"' if locale == "en" else "",
        es=' aria-current="true"' if locale == "es" else "")
    html = html.replace('<div class="header-actions">',
                        selector + '<div class="header-actions">', 1)
    return html


def main() -> None:
    source = (STATIC / "index.html").read_text(encoding="utf-8")
    for locale in LOCALES:
        out = STATIC / locale / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(build(locale, source), encoding="utf-8")
        print("gerado", out)


if __name__ == "__main__":
    main()
