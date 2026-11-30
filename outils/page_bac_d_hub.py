"""Génère la page d'accueil des sujets du Bac D : bac-d/index.html.

    python -I outils/page_bac_d_hub.py

Même construction que `page_bac_s_hub.py` (en-tête, styles et pied du modèle
`modele_page_bac_d.html`) ; une fiche par session 2014–2023 (thèmes résumés à la main depuis
`Livre_bac_S/terminale-d/annales/bac_d_AAAA.tex`), plus le sujet type gratuit.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import page_bac as pb  # noqa: E402
import page_bac_s_hub as hs  # noqa: E402
from page_bac_d import avec_corrige  # noqa: E402

SITE = pb.SITE
URL = "https://lerepere-mada.com/bac-d/"
PRIX = "45&#8239;000&nbsp;Ar"
WHATSAPP = ("https://wa.me/261348606886?text=Bonjour%2C%20je%20souhaite%20pr%C3%A9commander%20le%20livre%20"
            "Le%20Rep%C3%A8re%2C%20Math%C3%A9matiques%20Terminale%20D%20(page%20sujets%20du%20Bac%20D).")
PARTIES = ["Exercice 1", "Exercice 2", "Problème"]
SESSIONS = {
    2023: ["Système 2 × 2 dans ℂ, carré, similitude et S∘S∘S∘S",
           "Boules : tirages sans remise, loi du nombre de boules noires restantes",
           "f(x) = e<sup>x</sup> ln(1 + x) : fonction auxiliaire, bijection, réciproque, suite"],
    2022: ["Équation du second degré, triangle rectangle, médiatrice et similitude",
           "Jetons et dé : produit, somme, loi, nombre minimal d'épreuves",
           "f(x) = (x + 1) ln(x + 1) + e<sup>−x</sup> : fonction auxiliaire, aire, suite géométrique"],
    2021: ["Triangle rectangle isocèle, similitude donnée en (x ; y), polynôme de degré 3",
           "Dé normal et dé pipé : probabilités, jeu à trois lancers",
           "Fonction par morceaux x − 1 + e<sup>x−1</sup> et x(1 + ln x) : raccord, asymptote, réciproque, aire"],
    2020: ["Polynôme de degré 3, triangle rectangle, cercle, composée de similitudes",
           "Jetons de couleur : tirages sans remise et simultanés, loi binomiale",
           "f(x) = ½x²(3 − 2 ln x) + 1 : dérivabilité en 0, point d'inflexion, aire par parties"],
    2018: ["Polynôme de degré 3, triangle rectangle, cercle et similitude",
           "Dé tétraédrique truqué : produit, loi de |b − a|, épreuves répétées",
           "f(x) = −x + 3 + (−1 + ln x)/x : fonction auxiliaire, asymptote oblique, tangente parallèle, aire"],
    2017: ["Équation du second degré, triangle, transformation donnée en (x ; y), image d'un cercle",
           "Deux urnes : tirages, loi, espérance ; statistique à deux variables (bonus d'EPS)",
           "Fonction par morceaux 1 − e<sup>x</sup> et x(−1 + ln x) : demi-tangentes, réciproque, aire par parties"],
    2016: ["Polynôme de degré 3, forme trigonométrique, similitude et S∘S∘S∘S",
           "Dé aux faces 1, 2, 2, 3, 4, 6 : somme de deux lancers, épreuves répétées",
           "f(x) = xe<sup>−x</sup> + x − 1 : asymptote oblique, réciproque, aire ; suite géométrique"],
    2015: ["Transformation z ↦ (iz − 5 + i)/(z − 4), carré, similitude de rapport √2",
           "Jetons-lettres : tirages, loi, fonction de répartition ; statistique (chiffre d'affaires)",
           "f(x) = ln(x + 1) + e<sup>x</sup> : fonction auxiliaire, aire, bijection réciproque"],
    2014: ["Polynôme de degré 3 à paramètres, losange, similitude de centre O",
           "Billets numérotés : tirages sans remise, loi de l'écart entre deux numéros",
           "f(x) = ½(ln x)² + 2/x : fonction auxiliaire x ln x − 2, aire en fonction de α"],
    2019: ["Polynôme de degré 3 à paramètre, médiatrice, similitude, image d'un cercle",
           "Manuels d'algèbre et de géométrie : loi, espérance, épreuves répétées",
           "Fonction par morceaux −x + 6 − 4e<sup>x/2</sup> et x + 2 − x ln x : aire en fonction de β, suite"],
}


def fiche(annee):
    items = "".join(f"<li><b>{p}</b><span>{t}</span></li>" for p, t in zip(PARTIES, SESSIONS[annee]))
    return f'''      <article class="session" id="bac-{annee}">
        <h3><a href="/bac-d/{annee}/">Bac D {annee}</a> <span class="pts-titre">5 + 5 + 10 pts</span></h3>
        <ul class="themes">{items}</ul>
        <p class="liens"><a class="fort" href="/bac-d/{annee}/">{"Sujet et corrigé en ligne →" if avec_corrige(annee) else "Sujet en ligne →"}</a></p>
      </article>'''


def main():
    modele = (pb.OUTILS / "modele_page_bac_d.html").read_text(encoding="utf-8")
    tete, corps = modele.split("<body>", 1)
    debut_head = tete[:tete.index("<title>")]
    styles = re.findall(r"<style>.*?</style>", tete, re.S)
    liens_head = re.findall(r'<link rel="(?:icon|apple-touch-icon|preload)[^>]*>', tete)
    sprite = re.search(r'<svg width="0".*?</svg>', corps, re.S).group(0)
    topbar = re.search(r'<div class="topbar">.*?</nav>\s*</div>\s*</div>', corps, re.S).group(0)
    topbar = topbar.replace('<a href="/bac-d/">Sujets du Bac D</a>', '<a href="/bac-d/" aria-current="page">Sujets du Bac D</a>')
    livre = re.search(r'<section class="livre".*?</section>', corps, re.S).group(0)
    livre = livre.replace("{{WHATSAPP}}", WHATSAPP).replace("{{PRIX}}", PRIX)
    pied = re.search(r'<footer class="foot">.*?</footer>', corps, re.S).group(0)
    desc = ("Les sujets de maths du Bac D Madagascar de 2014 à 2023 en entier, avec un corrigé détaillé "
            "pour 2019 à 2023. Gratuit, sans inscription.")
    assert len(desc) <= 155, len(desc)
    parts = ", ".join(f'{{ "@type": "LearningResource", "name": "Bac D {a} : sujet{' et corrigé' if avec_corrige(a) else ''} de mathématiques", '
                      f'"url": "https://lerepere-mada.com/bac-d/{a}/", "isAccessibleForFree": true }}'
                      for a in sorted(SESSIONS, reverse=True))
    page = f'''{debut_head}<title>Sujets Bac D maths Madagascar 2014 à 2023 | Le Repère</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Le Repère">
<meta property="og:title" content="Sujets de maths du Bac D Madagascar, 2014 à 2023">
<meta property="og:description" content="Les sujets officiels de mathématiques du Bac Série D de 2014 à 2023, transcrits en entier, et corrigés question par question de 2019 à 2023. Gratuit.">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="https://lerepere-mada.com/assets/terminale-d/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Le Repère, Mathématiques Terminale D">
<meta name="twitter:card" content="summary_large_image">
{chr(10).join(liens_head)}
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@graph": [
    {{
      "@type": "BreadcrumbList",
      "itemListElement": [
        {{ "@type": "ListItem", "position": 1, "name": "Accueil", "item": "https://lerepere-mada.com/" }},
        {{ "@type": "ListItem", "position": 2, "name": "Sujets du Bac D", "item": "{URL}" }}
      ]
    }},
    {{
      "@type": "CollectionPage",
      "@id": "{URL}#page",
      "name": "Sujets de mathématiques du Bac D Madagascar, 2014 à 2023",
      "url": "{URL}",
      "inLanguage": "fr",
      "isPartOf": {{ "@id": "https://lerepere-mada.com/#site" }},
      "about": "Mathématiques, Baccalauréat Série D (Madagascar)",
      "hasPart": [{parts}]
    }}
  ]
}}
</script>
{chr(10).join(styles)}
{hs.CSS}
</head>
<body>
{sprite}

<div class="band">
  {topbar}

  <header class="hero">
    <div class="wrap">
      <nav class="ariane" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › <span aria-current="page">Sujets du Bac D</span></nav>
      <p class="eyebrow">BACCALAURÉAT SÉRIE D · MADAGASCAR</p>
      <h1>Sujets de maths du Bac D, 2014 à 2023</h1>
      <p class="lead">Les dix sujets officiels de mathématiques du Baccalauréat Série D de 2014 à 2023, transcrits en entier ; ceux de 2019 à 2023 sont corrigés question par question par l'auteur du livre <em>Le Repère</em>. Gratuit et sans inscription.</p>
      <ul class="faits">
        <li>Durée <b>3 h 15</b></li>
        <li>Coefficient <b>4</b></li>
        <li>Barème <b>5 + 5 + 10 = 20 points</b></li>
      </ul>
      <div class="cta">
        <a class="btn btn-a" href="/bac-d/2023/">Le sujet 2023 corrigé</a>
        <a class="btn btn-b" href="/bac-d/sujet-type-maths/">Un sujet type pour s'entraîner</a>
      </div>
    </div>
  </header>
</div>

<main class="wrap doc">
  <section aria-labelledby="epreuve-titre">
    <p class="label">L'épreuve</p>
    <h2 id="epreuve-titre">Toujours la même architecture</h2>
    <p>Le sujet de mathématiques de la série D compte deux exercices et un problème, tous obligatoires.</p>
    <ul class="epreuve">
      <li><b>Exercice 1 · Complexes (5 pts)</b>Polynôme ou système dans ℂ, nature d'un triangle ou d'un quadrilatère, similitude directe.</li>
      <li><b>Exercice 2 · Probabilités (5 pts)</b>Tirages, dés, loi d'une variable aléatoire, espérance, épreuves répétées.</li>
      <li><b>Problème · Analyse (10 pts)</b>Étude d'une fonction ln / exp, tracé, aire par intégration par parties, suite.</li>
    </ul>
  </section>

  <section class="autres" aria-labelledby="sessions-titre">
    <h2 id="sessions-titre">Les sujets, session par session</h2>
    <div class="sessions">
{chr(10).join(fiche(a) for a in sorted(SESSIONS, reverse=True))}
    </div>
    <p class="zip-ligne">Énoncés officiels transcrits ; corrigés (2019 à 2023) rédigés par l'auteur du livre <em>Le Repère</em> (ce ne sont pas des corrigés officiels).</p>
  </section>

  {livre}

  <section class="autres" aria-labelledby="autres-titre">
    <h2 id="autres-titre">Pour aller plus loin</h2>
    <div class="annees">
        <a class="annee" href="/bac-d/sujet-type-maths/"><b>Sujet type</b><span>Gratuit, avec corrigé</span></a>
        <a class="annee" href="/terminale-d/"><b>Terminale D</b><span>Le livre · précommande</span></a>
        <a class="annee" href="/bac-s/"><b>Bac S</b><span>Les sujets 2021–2026</span></a>
    </div>
  </section>
</main>

{pied}

</body>
</html>
'''
    sortie = SITE / "bac-d" / "index.html"
    sortie.write_text(page, encoding="utf-8", newline="\n")
    reste = re.findall(r"\{\{\w+\}\}", page)
    assert not reste, reste
    print(f"bac-d/index.html : {len(page) // 1024} Ko")


if __name__ == "__main__":
    main()
