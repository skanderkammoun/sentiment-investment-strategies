"""Nettoyage des tweets StockTwits pour FinBERT fine-tuné.

COPIE EXACTE des fonctions de la cellule 15 de preparation_data.ipynb (même ordre des étapes,
mêmes expressions régulières). Le texte donné au modèle en prédiction doit être nettoyé
EXACTEMENT comme à l'entraînement : ne pas modifier ce fichier sans modifier aussi le notebook.

Version de la bibliothèque emoji figée : emoji==2.16.0.
"""
import html, re, emoji

# --- Jetons de masquage (à ajouter au tokenizer de FinBERT au moment du fine-tuning)
TOK_TICKER, TOK_COMPANY = "[TICKER]", "[COMPANY]"
SPECIAL_TOKENS = [TOK_TICKER, TOK_COMPANY]

RX_URL      = re.compile(r"(?:https?://|www\.)\S+", re.I)
RX_CASHTAG  = re.compile(r"(?<!\d)\$[A-Za-z][A-Za-z0-9]*(?:[._\-][A-Za-z0-9]+)*")   # $TSLA, $BRK.B, $TSLA.X ; pas « 450$we » (prix)
# Tickers sans $ : sans tenir compte des majuscules (pas des mots anglais) ; META seulement en majuscules
RX_TICK_CI  = re.compile(r"(?<![\w\[])(?:aapl|tsla|amzn|nvda|fb)(?![\w\]])", re.I)
RX_TICK_CS  = re.compile(r"(?<![\w\[])META(?![\w\]])")
# Noms d'entreprise, dirigeants, produits sans ambiguïté
NOMS = ["apple", "tesla", "amazon", "nvidia", "facebook", "microsoft", "google", "netflix",
        "elon", "musk", "bezos", "jassy", "jensen", "huang", "nvdia", "nvida", "zuckerberg", "zuck",
        "cybertruck", "gigafactory", "iphones?", "ipads?", "macbooks?", "geforce",
        "instagram", "whatsapp", "metaverse", "aws"]
RX_NOMS     = re.compile(r"(?<![\w\[])(?:" + "|".join(NOMS) + r")(?![\w\]])", re.I)
RX_META_NOM = re.compile(r"(?<![\w\[])Meta(?![\w\]])")          # « Meta » (nom de l'entreprise depuis 10/2021)
RX_MENTION  = re.compile(r"(?<![\w])@\w+")
RX_HASHTAG  = re.compile(r"(?<!&)#(?=[A-Za-z_])")
# Émoticônes : uniquement entourées d'espaces ou en début / fin de message (évite « 10:30 », « D: »)
EMOTICONES = [(r":-?\)|=\)|:\]", "smile"), (r":-?\(|=\(", "sad"), (r":-?D|[xX]D", "laugh"), (r";-?\)", "wink")]
RX_EMOTICONES = [(re.compile(r"(?:(?<=\s)|^)(?:" + p + r")(?=\s|$)"), " " + mot + " ") for p, mot in EMOTICONES]
RX_LETTRES  = re.compile(r"([A-Za-z])\1{3,}")
RX_PONCT    = re.compile(r"([!?.$*])\1{3,}")
RX_ESPACES  = re.compile(r"\s+")
RX_COLLE    = re.compile(r"(?<=\])(?=[\[\w])|(?<=\w)(?=\[(?:TICKER|COMPANY)\])")
RX_EMOJI_PRE = re.compile("[\u00a9\u00ae\u203c-\u3299\U0001F000-\U0001FAFF\uFE0F\u200D]")
RX_EMOJI_RESTE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]")
RX_PEAU     = re.compile(r"_?(?:light|medium-light|medium|medium-dark|dark)_skin_tone")
RX_GENRE    = re.compile(r"^(?:man|woman|person|men|women|people)_|_(?:man|woman|person|male_sign|female_sign)$")
RX_VIDE     = re.compile(r"\[TICKER\]|\[COMPANY\]|\burl\b|@user|[\W_]", re.I)
MAX_REPET   = 3

def _nom_emoji(code):
    """':folded_hands_light_skin_tone:' -> 'folded hands' ; ':man_facepalming:' -> 'facepalming'."""
    nom = emoji.EMOJI_DATA.get(code, {}).get("en", "")
    nom = RX_PEAU.sub("", nom.strip(":"))
    if nom in ("", "male_sign", "female_sign", "zero_width_joiner"):
        return ""
    nom2 = RX_GENRE.sub("", nom)
    return (nom2 or nom).replace("_", " ").strip()

def _emojis_en_mots(texte):
    morceaux, pos, prec, n_rep = [], 0, None, 0
    for m in emoji.emoji_list(texte):
        entre = texte[pos:m["match_start"]]
        code = m["emoji"]
        base = RX_PEAU.sub("", emoji.EMOJI_DATA.get(code, {}).get("en", code))   # 🙏🏻 et 🙏 = même emoji
        if base == prec and entre.strip() == "":
            n_rep += 1
        else:
            prec, n_rep = base, 1
        morceaux.append(entre)
        if n_rep <= MAX_REPET:
            nom = _nom_emoji(code)
            if nom:
                morceaux.append(f" {nom} ")
        pos = m["match_end"]
    morceaux.append(texte[pos:])
    texte = "".join(morceaux)
    # Repli : symbole de type emoji inconnu de la bibliothèque -> « emoji » ; résidus (ZWJ, FE0F) supprimés
    return RX_EMOJI_RESTE.sub(lambda m: "" if m.group() in "\uFE0F\u200D" else " emoji ", texte)

def nettoyer(texte):
    if not isinstance(texte, str):
        return ""
    t = html.unescape(html.unescape(texte))            # 1. HTML (&#39; -> ')  — deux fois pour &amp;#39;
    t = RX_URL.sub(" url ", t)                         # 6. liens
    t = RX_MENTION.sub(" @user ", t)                   # 7. @mentions
    t = RX_HASHTAG.sub(" ", t)                         # 8. hashtags : on garde le mot (#TSLA -> TSLA -> masqué)
    t = RX_CASHTAG.sub(TOK_TICKER, t)                  # 3. cashtags
    t = RX_TICK_CI.sub(TOK_TICKER, t)                  # 4. tickers sans $
    t = RX_TICK_CS.sub(TOK_TICKER, t)
    t = RX_NOMS.sub(TOK_COMPANY, t)                    # 5. entreprises, dirigeants, produits
    t = RX_META_NOM.sub(TOK_COMPANY, t)
    t = RX_COLLE.sub(" ", t)                           #    jetons collés : [TICKER][TICKER] -> [TICKER] [TICKER]
    for rx, mot in RX_EMOTICONES:                      # 13. émoticônes
        t = rx.sub(mot, t)
    if RX_EMOJI_PRE.search(t):                         # 9-11, 14. emojis
        t = _emojis_en_mots(t)
    t = RX_LETTRES.sub(r"\1\1\1", t)                   # 15. lettres répétées
    t = RX_PONCT.sub(r"\1\1\1", t)                     # 16. ponctuation répétée
    return RX_ESPACES.sub(" ", t).strip()              # 2. espaces

def est_vide(texte_nettoye):
    """17. Plus rien d'utile : uniquement des jetons de masquage, url, @user ou ponctuation."""
    return RX_VIDE.sub("", texte_nettoye) == ""
