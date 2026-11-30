"""Génère terminale-d/index.html (page du livre Le Repère, Terminale D).

Usage (depuis le dossier le-repere) :  python outils/page_terminale_d.py

- Styles : repris du bloc <style> de index.html (chemins assets/ -> ../assets/),
  pour que les deux pages restent identiques d'aspect.
- Données : lues dans le dépôt du livre (Livre_bac_S/terminale-d) : titres et
  thèmes des chapitres, numéros de page (main.toc, compiler le livre avant),
  nombre d'exercices et de sujets types.
- Images : assets/terminale-d/ (couverture, pages, og.jpg ; voir outils/README.md).
Ne pas éditer terminale-d/index.html à la main : modifier ce script et le relancer.
"""
import html, io, pathlib, re

SITE = pathlib.Path(__file__).resolve().parent.parent
LIVRE = pathlib.Path(r"C:/Users/MAMIARILALA/Desktop/Livre_bac_S/terminale-d")
URL = "https://lerepere-mada.com/terminale-d/"
PRIX, PRIX_TXT = 45000, "45&#8239;000"
PAGES_LIVRE = 242
WHATSAPP = ("https://wa.me/261348606886?text=Bonjour%2C%20je%20souhaite%20pr%C3%A9commander"
            "%20le%20livre%20Le%20Rep%C3%A8re%2C%20Math%C3%A9matiques%20Terminale%20D.")

# Pages à feuilleter : (folio, titre, légende). Folio = page physique dans ce livre.
FEUILLETER = [
    (7, "Limites et continuité", "L'ouverture d'un chapitre : ses thèmes et ce que demandent les sujets du Bac 2013–2023."),
    (8, "Fonctions de référence", "Les courbes à connaître et leurs limites, en un coup d'œil."),
    (26, "Dérivabilité", "Demi-tangentes et point anguleux, expliqués par la figure."),
    (44, "Logarithme népérien", "La courbe de ln et ses propriétés essentielles."),
    (84, "Calcul intégral", "L'intégrale vue comme une aire, avec la figure hachurée."),
    (96, "Suites numériques", "Représenter une suite récurrente pour conjecturer sa limite."),
    (107, "Nombres complexes", "Le point d'affixe z, son module et son argument."),
    (120, "Similitudes planes", "Composer des similitudes : rapport et angle."),
    (130, "Probabilités", "Arbre pondéré, probabilités conditionnelles."),
    (141, "Statistique à deux variables", "Covariance, corrélation et droite des moindres carrés."),
    (19, "Niveau 3 — Approfondir", "Les exercices les plus exigeants (■■■), tous corrigés en fin de livre."),
    (23, "Vers le Bac", "Les sujets types de fin de chapitre, au barème de l'épreuve."),
    (168, "Sujet type n° 6", "Un sujet complet au format officiel : 5 + 5 + 10 points, 3 h 15."),
    (242, "Corrigé modèle", "Le problème du sujet 6, rédigé comme le demandent les correcteurs."),
]
PARTIES = [("Analyse", range(1, 8)), ("Nombres complexes et géométrie", range(8, 10)),
           ("Probabilités et statistique", range(10, 12))]


def lire(p): return io.open(p, encoding="utf-8").read()


def arguments(s, macro, n):
    """Les n arguments {…} (accolades équilibrées) qui suivent la macro."""
    i = s.index(macro + "{") + len(macro); args = []
    for _ in range(n):
        while s[i] in " \t\r\n": i += 1
        assert s[i] == "{"; prof, j = 0, i
        while True:
            prof += {"{": 1, "}": -1}.get(s[j], 0)
            if prof == 0: break
            j += 1
        args.append(s[i+1:j]); i = j + 1
    return args


def nettoyer(t):
    t = t.replace("\\textperiodcentered{}", "·").replace("\\textperiodcentered", "·")
    t = re.sub(r"\$\\ln\$", "ln", t)
    t = re.sub(r"\$([^$]*)\$", r"\1", t)
    t = t.replace("\\mathrm e^{u}", "eᵘ").replace("\\mathrm e^u", "eᵘ").replace("\\ln ", "ln ").replace("^2", "²")
    t = t.replace("\\R", "ℝ").replace("\\C", "ℂ").replace("~", " ")
    t = re.sub(r"\\[a-zA-Z]+\{([^}]*)\}", r"\1", t)
    return re.sub(r"\s+", " ", t.replace("{", "").replace("}", "")).strip()


# ---- Données du livre -------------------------------------------------------
toc = lire(LIVRE / "main.toc")
pages = {int(n): int(p) for n, p in re.findall(r"\\contentsline \{chapitre\}\{\\numberline \{(\d+)\}.*?\}\{(\d+)\}\{\}", toc)}
p_sujets = int(re.search(r"Sujets types du Baccalauréat\}\{(\d+)\}", toc).group(1))
p_corr = int(re.search(r"Corrigés des exercices\}\{(\d+)\}", toc).group(1))
chapitres = {}
for f in sorted((LIVRE / "chapitres").glob("ch[0-9][0-9]_*.tex")):
    n = int(f.name[2:4]); s = lire(f)
    titre, themes = (nettoyer(a) for a in arguments(s, "\\chapitre", 2))
    n3 = lire(LIVRE / "chapitres" / "niveau3" / f"ch{n:02d}.tex")
    vb = lire(LIVRE / "chapitres" / "versbac2" / f"ch{n:02d}.tex")
    nexo = s.count("\\exo{") + n3.count("\\exo{")
    nbac = s.count("\\begin{versbac}") + vb.count("\\begin{versbac}")
    chapitres[n] = (titre, themes, pages[n], nexo, nbac)
NEXO = sum(c[3] for c in chapitres.values())
NBAC = sum(c[4] for c in chapitres.values())
assert len(chapitres) == 11 and NEXO == 141 and NBAC == 110, (len(chapitres), NEXO, NBAC)

# ---- Styles du site -----------------------------------------------------------
accueil = lire(SITE / "index.html")
styles = re.findall(r"<style>.*?</style>", accueil, re.S)
styles = "\n".join(styles).replace("url(assets/", "url(../assets/")

e = html.escape


def sommaire():
    out = []
    for i, (nom, nums) in enumerate(PARTIES):
        p0 = chapitres[nums[0]][2]
        out.append(f'    <section class="partie">\n      <header class="partie-h"><span class="partie-num">Partie {"I"*(i+1) if i < 3 else i+1}</span><h3>{e(nom)}</h3><span class="partie-p">p.&nbsp;{p0}</span></header>')
        for n in nums:
            t, th, p, nx, nb = chapitres[n]
            out.append(f'''      <details class="chap" id="ch{n}">
        <summary>
          <span class="chap-n">{n}</span>
          <span class="chap-t">{e(t)}</span>
          <span class="chap-p">p.&nbsp;{p}</span>
          <span class="chap-s">{nx} exercices corrigés · {nb} sujets types « Vers le Bac »</span>
        </summary>
        <div class="chap-body">
          <div class="obj"><p class="label">Au programme</p><p>{e(th)}.</p></div>
        </div>
      </details>''')
        out.append("    </section>")
    out.append(f'''    <section class="partie">
      <header class="partie-h"><span class="partie-num">Partie IV</span><h3>Préparation au Bac</h3><span class="partie-p">p.&nbsp;{p_sujets}</span></header>
      <a class="chap chap-link" href="../bac-d/sujet-type-maths/"><span class="chap-n">◆</span><span class="chap-t">Sujets types du Baccalauréat</span><span class="chap-p">p.&nbsp;{p_sujets}</span><span class="chap-s">10 sujets complets au format officiel, dont 5 de niveau renforcé · le n° 8 est en ligne gratuitement</span></a>
      <a class="chap chap-link" href="#apercu"><span class="chap-n">◆</span><span class="chap-t">Corrigés des exercices</span><span class="chap-p">p.&nbsp;{p_corr}</span><span class="chap-s">les {NEXO} exercices corrigés, et un corrigé modèle par type d'exercice du Bac</span></a>
    </section>''')
    return "\n".join(out)


def feuilleter():
    out = ['''        <figure class="spec">
          <button class="spec-btn" type="button" data-src="0" aria-label="Agrandir : Le Repère, Terminale D">
            <picture><source srcset="../assets/terminale-d/couverture.webp" type="image/webp"><img src="../assets/terminale-d/couverture.jpg" alt="Le Repère, Terminale D" loading="lazy" width="641" height="910"></picture>
          </button>
          <figcaption><span class="spec-p">Couverture</span> <strong>Le Repère, Terminale D</strong><br>La couverture de l'édition 2026–2027.</figcaption>
        </figure>''']
    for i, (p, t, c) in enumerate(FEUILLETER, 1):
        out.append(f'''        <figure class="spec">
          <button class="spec-btn" type="button" data-src="{i}" aria-label="Agrandir : {e(t)}">
            <img src="../assets/terminale-d/pages/page-{p}.jpg" alt="{e(t)}, p. {p}" loading="lazy" width="641" height="910">
          </button>
          <figcaption><span class="spec-p">p.&nbsp;{p}</span> <strong>{e(t)}</strong><br>{e(c)}</figcaption>
        </figure>''')
    return "\n".join(out)


DESC = (f"Manuel de maths Terminale D (Bac D Madagascar) : cours, {NEXO} exercices corrigés, "
        f"{NBAC} sujets types, 10 sujets complets. 45 000 Ar en précommande.")
assert len(DESC) <= 155, len(DESC)
OG_DESC = (f"Le Repère · Mathématiques Terminale D : l'essentiel du cours et la préparation au Bac série D. "
           f"{PAGES_LIVRE} pages, 11 chapitres, {NEXO} exercices tous corrigés, {NBAC} sujets types « Vers le Bac » "
           f"et 10 sujets complets au format officiel. Conforme au programme officiel malgache. Précommande : 45 000 Ar, livraison gratuite à Antananarivo.")

page = f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Livre de maths Terminale D (Bac D Madagascar) – Le Repère</title>
<meta name="description" content="{e(DESC)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Le Repère">
<meta property="og:title" content="Le Repère · Mathématiques Terminale D">
<meta property="og:description" content="{e(OG_DESC)}">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="https://lerepere-mada.com/assets/terminale-d/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Couverture du livre Le Repère, Mathématiques Terminale D">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{URL}">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="icon" href="../icon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="../apple-touch-icon.png">
<link rel="preload" href="../assets/fonts/fira-sans-400-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="../assets/fonts/zilla-slab-700-latin.woff2" as="font" type="font/woff2" crossorigin>
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@graph": [
    {{
      "@type": "BreadcrumbList",
      "itemListElement": [
        {{ "@type": "ListItem", "position": 1, "name": "Le Repère", "item": "https://lerepere-mada.com/" }},
        {{ "@type": "ListItem", "position": 2, "name": "Terminale D", "item": "{URL}" }}
      ]
    }},
    {{
      "@type": "Person",
      "@id": "https://lerepere-mada.com/#auteur",
      "name": "Mamiarilala Razafimahefa",
      "jobTitle": "Professeur certifié en Mathématiques"
    }},
    {{
      "@type": ["Book", "Product"],
      "@id": "{URL}#livre",
      "name": "Le Repère · Mathématiques Terminale D",
      "description": "Manuel de maths Terminale D conforme au programme malgache : l'essentiel du cours, {NEXO} exercices gradués tous corrigés, {NBAC} sujets types et 10 sujets complets au format du Bac série D.",
      "image": "https://lerepere-mada.com/assets/terminale-d/couverture.jpg",
      "url": "{URL}",
      "inLanguage": "fr",
      "isPartOf": {{ "@id": "https://lerepere-mada.com/#site" }},
      "numberOfPages": {PAGES_LIVRE},
      "educationalLevel": "Terminale D",
      "about": "Mathématiques, Baccalauréat Série D (Madagascar)",
      "author": {{ "@id": "https://lerepere-mada.com/#auteur" }},
      "brand": {{ "@type": "Brand", "name": "Le Repère" }},
      "offers": {{
        "@type": "Offer",
        "price": "{PRIX}",
        "priceCurrency": "MGA",
        "availability": "https://schema.org/PreOrder",
        "url": "{URL}#commander",
        "shippingDetails": {{
          "@type": "OfferShippingDetails",
          "shippingRate": {{ "@type": "MonetaryAmount", "value": "0", "currency": "MGA" }},
          "shippingDestination": {{ "@type": "DefinedRegion", "addressCountry": "MG", "addressRegion": "Antananarivo" }}
        }},
        "seller": {{ "@id": "https://lerepere-mada.com/#auteur" }}
      }}
    }}
  ]
}}
</script>
{styles}
</head>
<body>

<div class="band">
  <div class="topbar">
    <div class="wrap">
      <a class="brand" href="../" aria-label="Le Repère, accueil">
        <svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true"><rect x=".5" y=".5" width="29" height="29" rx="1" fill="#f4f5ec"/><path d="M10 6v15.5h14" fill="none" stroke="#a9432a" stroke-width="3.4"/><circle cx="10" cy="21.5" r="2.9" fill="#2f5a2e"/></svg>
        Le Repère
      </a>
      <nav class="nav" aria-label="Sections">
        <a href="../">Terminale S</a>
        <a href="#sommaire">Sommaire</a>
        <a href="#methode">Méthode</a>
        <a href="#apercu">Feuilleter</a>
        <a class="nav-key" href="#commander">Précommander</a>
      </nav>
    </div>
  </div>

  <header class="hero" id="top">
    <div class="wrap">
      <div>
        <h1><span class="eyebrow">MATHÉMATIQUES</span> Le Repère <span class="hero-line"><span class="pill">Terminale D</span> <span>Cours · Exercices · Sujets types du Bac</span></span></h1>
        <p class="lead">L'essentiel du cours et la préparation au Baccalauréat série D à Madagascar : chaque notion expliquée et illustrée, des exemples corrigés, {NEXO} exercices en trois niveaux tous corrigés, {NBAC} sujets types « Vers le Bac » et 10 sujets complets au format officiel.</p>
        <div class="cta">
          <a class="btn btn-a" href="#commander">Précommander · {PRIX_TXT}&nbsp;Ar</a>
          <a class="btn btn-b" href="#apercu">Feuilleter des pages</a>
        </div>
        <p class="ship">Livraison gratuite à Antananarivo</p>
        <p class="ship">Conforme au programme officiel malgache</p>
        <p class="ship ship-dl"><a href="../bac-d/">Les sujets du Bac D 2019 à 2023, corrigés en ligne</a></p>
        <p class="ship ship-dl"><a href="../bac-d/sujet-type-maths/">Un sujet type du Bac D gratuit, avec son corrigé</a></p>
      </div>
      <div class="cover">
        <picture><source srcset="../assets/terminale-d/couverture.webp" type="image/webp"><img src="../assets/terminale-d/couverture.jpg" alt="Couverture du livre Le Repère, Mathématiques Terminale D, par Mamiarilala Razafimahefa" width="641" height="910" fetchpriority="high"></picture>
      </div>
    </div>
  </header>
</div>

<div class="ledger">
  <div class="wrap">
    <dl>
      <div><dt>pages au format A5</dt><dd>{PAGES_LIVRE}</dd></div>
      <div><dt>chapitres, du cours au Bac</dt><dd>11</dd></div>
      <div><dt>exercices en 3 niveaux, tous corrigés</dt><dd>{NEXO}</dd></div>
      <div><dt>sujets types « Vers le Bac », avec barème</dt><dd>{NBAC}</dd></div>
      <div><dt>sujets complets au format officiel</dt><dd>10</dd></div>
      <div><dt>sessions officielles analysées (2013–2023)</dt><dd>11</dd></div>
    </dl>
  </div>
</div>

<section class="block" id="sommaire">
  <div class="wrap">
    <div class="head">
      <p class="label">Sommaire</p>
      <h2>Le programme de maths de Terminale D, chapitre par chapitre</h2>
      <p>Analyse, nombres complexes et similitudes, probabilités et statistique : tout le programme de la série D, puis la préparation à l'épreuve. Ouvrez un chapitre pour voir ses thèmes.</p>
    </div>
    <div class="toc-tools"><button type="button" id="open-all">Tout déplier</button><button type="button" id="close-all">Tout replier</button></div>
    <div class="toc">
{sommaire()}
    </div>
  </div>
</section>

<section class="block graph" id="methode">
  <div class="wrap">
    <div class="head">
      <p class="label">Méthode</p>
      <h2>Chaque chapitre avance en cinq temps</h2>
      <p>Les onze chapitres suivent le même plan, pensé à partir des sujets officiels du Bac D de 2013 à 2023 : comprendre, voir faire, s'entraîner, passer l'épreuve, se corriger.</p>
    </div>
    <div class="steps">
      <div class="step"><span class="step-k">1</span><h3>L'essentiel du cours</h3><p>Définitions, théorèmes et propriétés, avec des figures à chaque notion.</p></div>
      <div class="step"><span class="step-k">2</span><h3>Exemples corrigés</h3><p>Trois exemples par chapitre, résolus pas à pas comme sur la copie.</p></div>
      <div class="step"><span class="step-k">3</span><h3>Exercices gradués</h3><p><span class="stars">■□□</span> appliquer, <span class="stars">■■□</span> combiner, <span class="stars">■■■</span> approfondir.</p></div>
      <div class="step"><span class="step-k">4</span><h3>Vers le Bac</h3><p>Dix sujets types par chapitre, au format et au barème de l'épreuve.</p></div>
      <div class="step"><span class="step-k">5</span><h3>Corrigés</h3><p>Tous les exercices corrigés en fin de livre, et un corrigé modèle par type d'exercice du Bac.</p></div>
    </div>

    <div class="boxes">
      <div class="box"><div class="box-h">Au Bac</div><p>Ce que demandent vraiment les sujets officiels de 2013 à 2023, chapitre par chapitre.</p></div>
      <div class="box"><div class="box-h v">Astuce du prof</div><p>Le geste qui fait gagner du temps et des points le jour de l'épreuve.</p></div>
      <div class="box"><div class="box-h o">Piège classique</div><p>Les erreurs les plus fréquentes dans les copies, et comment les éviter.</p></div>
      <div class="box"><div class="box-h">Méthode</div><p>La démarche à suivre, en étapes numérotées, pour chaque type de question.</p></div>
      <div class="box"><div class="box-h v">Théorème</div><p>Les résultats du cours, énoncés avec précision et illustrés.</p></div>
      <div class="box"><div class="box-h o">Noir sur blanc</div><p>Une mise en page sans couleur, nette à l'impression comme à la photocopie.</p></div>
    </div>
  </div>
</section>

<section class="block" id="apercu">
  <div class="wrap">
    <div class="head">
      <p class="label">Feuilleter</p>
      <h2>Feuilletez {len(FEUILLETER)} pages du livre</h2>
      <p>La couverture et {len(FEUILLETER)} pages du manuscrit, du cours aux sujets complets et à leurs corrigés. Touchez une page pour l'agrandir, puis tournez les pages avec les flèches.</p>
    </div>
    <div class="strip-tools"><button type="button" id="flip-start">Ouvrir le feuilleteur</button><span class="strip-count">{len(FEUILLETER)+1} pages · faites défiler →</span></div>
    <div class="strip" id="strip">
{feuilleter()}
    </div>
  </div>
</section>

<section class="block" id="commander">
  <div class="wrap">
    <div class="head">
      <p class="label">Précommander</p>
      <h2>Précommander le livre de maths Terminale D</h2>
      <p>Le livre est en précommande : réservez votre exemplaire par WhatsApp ou par téléphone, il vous sera livré dès sa sortie d'impression. La livraison est gratuite à Antananarivo.</p>
    </div>
    <div class="order-grid">
      <div class="ticket">
        <p class="label">Le Repère · Mathématiques Terminale D</p>
        <p class="price">{PRIX_TXT}<small>Ar</small></p>
        <p class="ticket-sub">{PAGES_LIVRE} pages : cours, {NEXO} exercices corrigés, {NBAC} sujets types et 10 sujets complets.</p>
        <ul>
          <li><span><b>Livraison gratuite</b> à Antananarivo</span></li>
          <li><span><b>Précommande</b> : réservation par WhatsApp ou par appel</span></li>
          <li><span>Tous les exercices corrigés en fin de livre</span></li>
          <li><span>Conforme au programme officiel malgache</span></li>
        </ul>
      </div>
      <div class="contact">
        <p class="label">WhatsApp ou appel</p>
        <p class="phone" id="phone">034 86 068 86</p>
        <div class="contact-btns">
          <a class="btn wa" href="{WHATSAPP}" target="_blank" rel="noopener">Écrire sur WhatsApp</a>
          <a class="btn" href="tel:+261348606886">Appeler</a>
          <button class="btn" type="button" id="copy-phone">Copier le numéro</button>
        </div>
        <p class="hint">Précisez votre nom, le nombre d'exemplaires et votre quartier de livraison.</p>
      </div>
    </div>
    <div class="collection">
      <p class="label">La collection Le Repère</p>
      <div class="series">
        <a class="serie" href="../"><b>Terminale S</b><span>Disponible</span></a>
        <div class="serie"><b>Terminale C</b><span>Prochainement</span></div>
        <div class="serie on"><b>Terminale D</b><span>Précommande</span></div>
        <div class="serie"><b>Terminale OSE</b><span>Prochainement</span></div>
      </div>
    </div>
  </div>
</section>

<section class="band author" id="auteur">
  <div class="wrap">
    <div>
      <p class="eyebrow">L'AUTEUR</p>
      <h2>Mamiarilala Razafimahefa</h2>
      <p class="role">Professeur certifié en Mathématiques</p>
    </div>
    <div>
      <p class="quote">« Réussir en mathématiques ne tient pas à un don particulier, mais à la régularité du travail et à la compréhension progressive des raisonnements. »</p>
      <p>Extrait de la préface du livre de Terminale S.</p>
    </div>
  </div>
</section>

<footer class="foot">
  <div class="wrap">
    <span>© 2026 Mamiarilala Razafimahefa · Le Repère, Mathématiques Terminale D</span>
    <span>Précommandes : 034 86 068 86 (WhatsApp ou appel) · Livraison gratuite à Antananarivo</span>
  </div>
</footer>

<dialog class="lb" id="lb" aria-label="Page agrandie">
  <img id="lb-img" alt="">
  <div class="lb-bar"><span id="lb-cap"></span><span class="nav2"><button type="button" id="lb-prev" aria-label="Page précédente">‹</button><button type="button" id="lb-next" aria-label="Page suivante">›</button><button type="button" id="lb-close">Fermer</button></span></div>
</dialog>

<script>
(function () {{
  /* ── Sommaire ── */
  var chaps = document.querySelectorAll("details.chap");
  document.getElementById("open-all").addEventListener("click", function () {{ chaps.forEach(function (c) {{ c.open = true; }}); }});
  document.getElementById("close-all").addEventListener("click", function () {{ chaps.forEach(function (c) {{ c.open = false; }}); }});

  /* ── Copier le numéro ── */
  var cp = document.getElementById("copy-phone");
  cp.addEventListener("click", function () {{
    var done = function () {{ cp.textContent = "Numéro copié"; setTimeout(function () {{ cp.textContent = "Copier le numéro"; }}, 2000); }};
    var sel = function () {{ var r = document.createRange(); r.selectNodeContents(document.getElementById("phone")); var w = getSelection(); w.removeAllRanges(); w.addRange(r); cp.textContent = "Numéro sélectionné"; }};
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText("034 86 068 86").then(done, sel); else sel();
  }});

  /* ── Visionneuse ── */
  var specs = Array.prototype.slice.call(document.querySelectorAll(".spec"));
  var lb = document.getElementById("lb"), lbImg = document.getElementById("lb-img"), lbCap = document.getElementById("lb-cap"), cur = 0;
  function show(i) {{
    cur = (i + specs.length) % specs.length;
    var img = specs[cur].querySelector("img");
    lbImg.src = img.currentSrc || img.src; lbImg.alt = img.alt;
    lbCap.textContent = (cur + 1) + " / " + specs.length + " · " + specs[cur].querySelector("figcaption strong").textContent + " (" + specs[cur].querySelector(".spec-p").textContent + ")";
  }}
  function open(i) {{ show(i); if (lb.showModal) {{ try {{ lb.showModal(); }} catch (e) {{ lb.setAttribute("open", ""); }} }} else lb.setAttribute("open", ""); }}
  function close() {{ if (lb.close) lb.close(); else lb.removeAttribute("open"); }}
  document.getElementById("flip-start").addEventListener("click", function () {{ open(0); }});
  specs.forEach(function (s, i) {{ s.querySelector(".spec-btn").addEventListener("click", function () {{ open(i); }}); }});
  document.getElementById("lb-close").addEventListener("click", close);
  document.getElementById("lb-prev").addEventListener("click", function () {{ show(cur - 1); }});
  document.getElementById("lb-next").addEventListener("click", function () {{ show(cur + 1); }});
  lb.addEventListener("click", function (e) {{ if (e.target === lb) close(); }});
  lb.addEventListener("keydown", function (e) {{ if (e.key === "ArrowLeft") show(cur - 1); if (e.key === "ArrowRight") show(cur + 1); }});
}})();
</script>
</body>
</html>
'''
sortie = SITE / "terminale-d" / "index.html"
sortie.parent.mkdir(exist_ok=True)
sortie.write_text(page, encoding="utf-8", newline="\n")
print("écrit :", sortie, f"({len(page)//1024} Ko) ; exercices {NEXO}, sujets types {NBAC}")
