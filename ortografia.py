"""Revisão 2 (ortografia): dicionários abertos Hunspell por língua.

Base: dicionários do LibreOffice e da coleção wooorm/dictionaries
(ambos abertos; licença de cada dicionário fica no repositório de origem,
registrada em dicionarios/MANIFESTO.md). O motor é o Hunspell nativo (libhunspell da máquina) e, sem ele, o
spylls (Hunspell em Python puro, mais lento). É só ferramenta de
revisão — não entra no site nem no requirements de produção.

Regra: palavra fora do dicionário da língua é sinalizada para leitura
humana nossa. Ou é erro de tradução (corrige em i18n.json e registra em
dicionarios/CORRECOES.md), ou é termo legítimo (marca, rede social,
termo técnico) e entra em dicionarios/termos-aceitos.json com o motivo.
Termo sinalizado e não resolvido reprova a revisão 2: não publica.

Os arquivos .dic/.aff ficam em cache local (dicionarios/cache/, fora do
Git: são dezenas de MB). O que vai para o repositório é o manifesto com
a fonte de cada dicionário, os termos aceitos e o registro de correções —
o repertório reproduzível. Baixar de novo: python3 ortografia.py --baixar
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
DIC_DIR = ROOT / "dicionarios"
CACHE = DIC_DIR / "cache"
LO = "https://raw.githubusercontent.com/LibreOffice/dictionaries/master"
WO = "https://raw.githubusercontent.com/wooorm/dictionaries/main/dictionaries"

# locale -> (fonte, caminho sem extensão) ; .dic e .aff no mesmo lugar.
DICIONARIOS = {
    "pt-br": (LO, "pt_BR/pt_BR"), "pt-pt": (LO, "pt_PT/pt_PT"),
    "en": (LO, "en/en_US"), "en-gb": (LO, "en/en_GB"),
    "es": (LO, "es/es_ES"), "es-mx": (LO, "es/es_MX"),
    "fr": (LO, "fr_FR/dictionaries/fr"), "de": (LO, "de/de_DE_frami"),
    "it": (LO, "it_IT/it_IT"), "nl": (LO, "nl_NL/nl_NL"),
    "pl": (LO, "pl_PL/pl_PL"), "ru": (LO, "ru_RU/ru_RU"),
    "uk": (LO, "uk_UA/uk_UA"), "tr": (LO, "tr_TR/tr_TR"),
    "el": (LO, "el_GR/el_GR"), "ar": (LO, "ar/ar"),
    "he": (LO, "he_IL/he_IL"), "fa": (LO, "fa_IR/fa-IR"),
    "hi": (LO, "hi_IN/hi_IN"), "bn": (LO, "bn_BD/bn_BD"),
    "pa": (LO, "pa_IN/pa_IN"), "mr": (LO, "mr_IN/mr_IN"),
    "te": (LO, "te_IN/te_IN"), "ta": (LO, "ta_IN/ta_IN"),
    "gu": (LO, "gu_IN/gu_IN"), "kn": (LO, "kn_IN/kn_IN"),
    "ne": (LO, "ne_NP/ne_NP"), "si": (LO, "si_LK/si_LK"),
    "or": (LO, "or_IN/or_IN"), "as": (LO, "as_IN/as_IN"),
    "ko": (LO, "ko_KR/ko_KR"), "id": (LO, "id/id_ID"),
    "vi": (LO, "vi/vi_VN"), "sw": (LO, "sw_TZ/sw_TZ"),
    "cs": (LO, "cs_CZ/cs_CZ"), "sk": (LO, "sk_SK/sk_SK"),
    "hu": (LO, "hu_HU/hu_HU"), "ro": (LO, "ro/ro_RO"),
    "bg": (LO, "bg_BG/bg_BG"), "sr": (LO, "sr/sr"),
    "hr": (LO, "hr_HR/hr_HR"), "bs": (LO, "bs_BA/bs_BA"),
    "sl": (LO, "sl_SI/sl_SI"), "sq": (LO, "sq_AL/sq_AL"),
    "da": (LO, "da_DK/da_DK"), "sv": (LO, "sv_SE/dictionaries/sv_SE"),
    "nb": (LO, "no/nb_NO"), "et": (LO, "et_EE/et_EE"),
    "lv": (LO, "lv_LV/lv_LV"), "lt": (LO, "lt_LT/lt"),
    "ca": (LO, "ca/dictionaries/ca"), "gl": (LO, "gl/gl_ES"),
    "is": (LO, "is/is"), "af": (LO, "af_ZA/af_ZA"),
    "mn": (LO, "mn_MN/mn_MN"), "ku": (LO, "kmr_Latn/kmr_Latn"),
    # wooorm/dictionaries (coleção aberta, index.dic/index.aff por pasta)
    "cy": (WO, "cy/index"), "eu": (WO, "eu/index"), "ga": (WO, "ga/index"),
    "hy": (WO, "hy/index"), "ka": (WO, "ka/index"), "mk": (WO, "mk/index"),
}
# Sem dicionário Hunspell aberto utilizável nestas fontes (2026-12-12):
# zh-cn, zh-tw, ja, th, lo (escrita sem palavra separada: ortografia
# não se aplica), az, kk, uz, fi, ml, my, km, tl, ms, ha, am, yo, ig,
# ur, ps, zu (só hífen no LibreOffice). Nessas, a revisão 2 segue com
# alfabeto/terminologia e leitura nossa; registrar aqui se surgir fonte.
SEM_DICIONARIO = ["zh-cn", "zh-tw", "ja", "th", "lo", "az", "kk", "uz", "fi", "ml",
                  "my", "km", "tl", "ms", "ha", "am", "yo", "ig", "ur",
                  "ps", "zu"]

# Marcas e nomes próprios: fora de qualquer dicionário, sempre aceitos.
MARCAS = {"sociallink", "instagram", "tiktok", "facebook", "reddit",
          "youtube", "pinterest", "snapchat", "threads", "bluesky",
          "vimeo", "dailymotion", "twitch", "ai", "pill", "x",
          "ctrl", "https", "admin", "ia", "ki"}


def baixar(forcar=False):
    CACHE.mkdir(parents=True, exist_ok=True)
    ok, falhas = [], []
    for loc, (base, caminho) in sorted(DICIONARIOS.items()):
        for ext in ("dic", "aff"):
            destino = CACHE / f"{loc}.{ext}"
            if destino.exists() and not forcar:
                continue
            try:
                urllib.request.urlretrieve(f"{base}/{caminho}.{ext}", destino)
            except Exception as e:  # noqa: BLE001 - reporta e segue
                falhas.append(f"{loc}.{ext}: {e}")
        if (CACHE / f"{loc}.dic").exists():
            ok.append(loc)
    print(f"dicionários em cache: {len(ok)}/{len(DICIONARIOS)}")
    for f in falhas:
        print("FALHA download:", f)
    return ok, falhas


def _termos_aceitos():
    path = DIC_DIR / "termos-aceitos.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _palavras(texto):
    import unicodedata
    texto = re.sub(r"\{\w+\}", " ", texto)
    palavras, atual = [], []
    for ch in texto:
        if ch.isalpha() or unicodedata.category(ch) in ("Mn", "Mc") \
                or ch in "\u200c\u200d":
            atual.append(ch)
        elif ch in "'’-" and atual:
            atual.append(ch)
        else:
            if atual:
                palavras.append("".join(atual))
                atual = []
    if atual:
        palavras.append("".join(atual))
    return palavras


class _HunspellNativo:
    """libhunspell via ctypes: carrega um dicionário em ~0,4s."""

    def __init__(self):
        import ctypes
        import ctypes.util
        nome = ctypes.util.find_library("hunspell-1.7") or \
            "libhunspell-1.7.so.0"
        self.lib = ctypes.CDLL(nome)
        self.lib.Hunspell_create.restype = ctypes.c_void_p
        self.lib.Hunspell_spell.restype = ctypes.c_int
        self._ctypes = ctypes

    def abrir(self, loc):
        h = self.lib.Hunspell_create(
            str(CACHE / f"{loc}.aff").encode(),
            str(CACHE / f"{loc}.dic").encode())
        if not h:
            raise RuntimeError("Hunspell_create falhou")
        lib, ctypes = self.lib, self._ctypes
        aff = (CACHE / f"{loc}.aff").read_bytes()[:4096].decode(
            "ascii", "ignore")
        m = re.search(r"^SET\s+(\S+)", aff, re.M)
        encoding = m.group(1) if m else "utf-8"

        def lookup(palavra):
            try:
                bruto = palavra.encode(encoding)
            except (UnicodeEncodeError, LookupError):
                return False
            return bool(lib.Hunspell_spell(ctypes.c_void_p(h), bruto))
        return lookup


def _motor():
    try:
        return _HunspellNativo().abrir
    except Exception:  # noqa: BLE001 - sem lib nativa, cai para o spylls
        pass
    try:
        from spylls.hunspell import Dictionary
    except ImportError:
        return None
    return lambda loc: Dictionary.from_files(str(CACHE / loc)).lookup


def verificar(locales):
    """Retorna (erros, avisos, sinalizados) — sinalizados: {locale: [termos]}."""
    abrir = _motor()
    if abrir is None:
        return (["sem motor Hunspell (libhunspell ou pip install spylls) "
                 "— ortografia não conferida"], [], {})
    aceitos = _termos_aceitos()
    erros, avisos, sinalizados = [], [], {}
    sem_cache = [loc for loc in DICIONARIOS
                 if not (CACHE / f"{loc}.dic").exists()]
    if sem_cache:
        baixar()
        sem_cache = [loc for loc in DICIONARIOS
                     if not (CACHE / f"{loc}.dic").exists()]
        if sem_cache:
            erros.append(f"dicionários não baixados: {sem_cache}")
    for loc, meta in sorted(locales.items()):
        if loc not in DICIONARIOS:
            continue
        try:
            lookup = abrir(loc)
        except Exception as e:  # noqa: BLE001
            erros.append(f"{loc}: dicionário ilegível ({e})")
            continue
        aceitos_loc = {t.lower() for t in aceitos.get(loc, [])} | MARCAS
        fora = {}
        palavras = {}
        for key, texto in meta["strings"].items():
            for palavra in _palavras(texto):
                p = palavra.strip("-'’")
                if len(p) >= 2:
                    palavras.setdefault(p, []).append(key)
        for p, keys in palavras.items():
            if p.lower() in aceitos_loc:
                continue
            if lookup(p) or lookup(p.lower()) or lookup(p.capitalize()):
                continue
            fora[p] = keys
        if fora:
            sinalizados[loc] = sorted(fora)
            erros.append(
                f"{loc}: {len(fora)} termo(s) fora do dicionário para "
                f"leitura nossa: {', '.join(sorted(fora)[:12])}"
                + ("…" if len(fora) > 12 else ""))
    cobertas = len([l for l in locales if l in DICIONARIOS])
    avisos.append(f"ortografia conferida em {cobertas}/{len(locales)} "
                  f"línguas; sem dicionário aberto: "
                  f"{', '.join(SEM_DICIONARIO)}")
    return erros, avisos, sinalizados


def gravar_relatorio(sinalizados):
    DIC_DIR.mkdir(exist_ok=True)
    linhas = ["# Revisão de ortografia — termos sinalizados", "",
              "Termo fora do dicionário da língua espera leitura nossa:",
              "erro de tradução corrige em i18n.json (registrar em",
              "CORRECOES.md); termo legítimo entra em termos-aceitos.json.",
              ""]
    if not sinalizados:
        linhas.append("Nenhum termo sinalizado na última revisão.")
    for loc, termos in sorted(sinalizados.items()):
        linhas.append(f"## {loc} ({len(termos)})")
        linhas.append(", ".join(termos))
        linhas.append("")
    (DIC_DIR / "REVISAO-ORTOGRAFIA.md").write_text(
        "\n".join(linhas), encoding="utf-8")


if __name__ == "__main__":
    if "--baixar" in sys.argv:
        baixar(forcar="--forcar" in sys.argv)
    else:
        locales = json.loads(
            (ROOT / "i18n.json").read_text(encoding="utf-8"))["locales"]
        erros, avisos, sinalizados = verificar(locales)
        gravar_relatorio(sinalizados)
        for a in avisos:
            print("aviso:", a)
        for e in erros:
            print("ERRO:", e)
        print(f"línguas com termos sinalizados: {len(sinalizados)}; "
              f"total de termos: {sum(len(v) for v in sinalizados.values())}")
        raise SystemExit(1 if erros else 0)
