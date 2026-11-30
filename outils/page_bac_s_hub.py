"""Génère la page d'accueil des sujets du Bac S : bac-s/index.html.

    python -I outils/page_bac_s_hub.py

Reprend l'en-tête, les styles et le pied du modèle des pages de session
(`outils/modele_page_bac.html`) et liste les sessions 2021–2026 : barème, thème de chaque
partie (résumé à la main depuis `Livre_bac_S/parties/annales/bac_AAAA.tex`), PDF du sujet,
page en ligne et corrigé quand ils existent. À relancer quand une session ou un PDF change.
"""
import html
import re
import subprocess
from pathlib import Path

import page_bac as pb

SITE = pb.SITE
URL = "https://lerepere-mada.com/bac-s/"
PRIX = pb.PRIX
WHATSAPP = ("https://wa.me/261348606886?text=Bonjour%2C%20je%20souhaite%20commander%20le%20livre%20"
            "Le%20Rep%C3%A8re%2C%20Math%C3%A9matiques%20Terminale%20S%20(page%20sujets%20du%20Bac%20S).")

# (barème, [exercice 1, exercice 2, problème 1, problème 2])
SESSIONS = {
    2026: ("3 + 2 + 7 + 8", ["Matrices : déterminant, inverse", "Espace : plan défini par deux vecteurs, droite",
                             "Triangle rectangle : similitude directe et rotations",
                             "Famille de fonctions f<sub>n</sub>(x) = (x + 1)<sup>n</sup>e<sup>−x</sup>"]),
    2025: ("3 + 2 + 7 + 8", ["Matrices : produit, inverse", "Espace : droites, représentations paramétriques",
                             "Carré : rotations et composées d'isométries",
                             "Fonction par morceaux : (x + 1)e<sup>−x</sup> − 1 et x(1 − ln x)"]),
    2024: ("3 + 2 + 7 + 8", ["Arithmétique : PGCD, division euclidienne, système dans ℤ/5ℤ",
                             "Espace : produit vectoriel, plan, sphère",
                             "Triangle équilatéral : composée de rotations, similitude",
                             "Fonction par morceaux : ⅓x³ − ln x − ⅓ et (3x − 3)e<sup>−x</sup>"]),
    2023: ("3 + 2 + 7 + 8", ["Système linéaire 3 × 3 sous forme matricielle", "Espace : plans parallèles, distance",
                             "Triangle rectangle isocèle : deux rotations et leur composée",
                             "Famille de fonctions f<sub>n</sub>(x) = e<sup>nx</sup> ln(1 + e<sup>−nx</sup>)"]),
    2022: ("3 + 2 + 7 + 8", ["Arithmétique : divisibilité par 13, ℤ/7ℤ, équation 37x − 43y = 1",
                             "Espace : produit vectoriel, plan, droite",
                             "Carré : translations, symétries et composées",
                             "Fonction x − 2 + e<sup>−1/x</sup> prolongée en 0"]),
    2021: ("3 + 3 + 6 + 8", ["Matrices : inverse et calculs", "Espace : plans et vecteur normal",
                             "Triangle rectangle isocèle : rotation, translation, homothétie",
                             "Fonction par morceaux : 1 + x ln(1 − 1/x) et 2/(1 + e<sup>−x</sup>)"]),
}
PARTIES = ["Exercice 1", "Exercice 2", "Problème 1", "Problème 2"]


def pages_pdf(p):
    r = subprocess.run(["pdfinfo", str(p)], capture_output=True, text=True)
    return int(re.search(r"Pages:\s+(\d+)", r.stdout).group(1))


def fiche(annee):
    bareme, themes = SESSIONS[annee]
    pdf = SITE / "sujets" / f"bac-s-{annee}-mathematiques.pdf"
    liens = [f'<a href="/sujets/{pdf.name}" download>Sujet PDF · {pages_pdf(pdf)} pages · {pb.taille_ko(pdf)}</a>']
    en_ligne = (SITE / "bac-s" / str(annee) / "index.html").exists()
    if en_ligne:
        complet = annee in pb.CORRIGES_PUBLIES
        texte = "Sujet et corrigé en ligne →" if complet else "Sujet en ligne, corrigé de l'exercice 1 →"
        liens.insert(0, f'<a class="fort" href="/bac-s/{annee}/">{texte}</a>')
    corrige = SITE / "sujets" / f"bac-s-{annee}-mathematiques-corrige.pdf"
    if corrige.exists():
        liens.append(f'<a href="/sujets/{corrige.name}" download>Corrigé PDF · {pb.taille_ko(corrige)}</a>')
    else:
        liens.append('<span class="livre-seul">Corrigé complet dans le livre</span>')
    items = "".join(f"<li><b>{p}</b><span>{t}</span></li>" for p, t in zip(PARTIES, themes))
    titre = f'<a href="/bac-s/{annee}/">Bac S {annee}</a>' if en_ligne else f"Bac S {annee}"
    return f'''      <article class="session" id="bac-{annee}">
        <h3>{titre} <span class="pts-titre">{bareme} pts</span></h3>
        <ul class="themes">{items}</ul>
        <p class="liens">{" · ".join(liens)}</p>
      </article>'''


CSS = """<style>
.sessions { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 320px), 1fr)); gap: 18px; margin-top: 28px; }
.session { border: 1px solid var(--rule); border-radius: 12px; padding: 20px 22px; background: var(--paper); }
.session h3 { font-family: var(--f-display); font-weight: 700; font-size: 1.5rem; margin: 0 0 10px; display: flex; flex-wrap: wrap; align-items: baseline; gap: 10px; }
.session h3 a { color: var(--ink); }
.session .pts-titre { font-family: var(--f-body); font-size: .8125rem; font-weight: 600; color: var(--ink-2); }
.themes { list-style: none; padding: 0; margin: 0; display: grid; gap: 6px; font-size: .9375rem; }
.themes li { display: grid; grid-template-columns: 6.6em minmax(0, 1fr); gap: 8px; }
.themes b { color: var(--accent-ink); font-weight: 600; }
.liens { margin: 14px 0 0; font-size: .875rem; color: var(--ink-2); }
.liens a { color: var(--ink); }
.liens .fort { font-weight: 600; }
.livre-seul { font-style: italic; }
.epreuve { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 220px), 1fr)); gap: 12px; margin-top: 18px; list-style: none; padding: 0; }
.epreuve li { border-left: 4px solid var(--accent); padding: 4px 0 4px 12px; font-size: .9375rem; }
.epreuve b { display: block; }
.zip-ligne { margin-top: 22px; }
</style>"""


def main():
    modele = (pb.OUTILS / "modele_page_bac.html").read_text(encoding="utf-8")
    tete, corps = modele.split("<body>", 1)
    debut_head = tete[:tete.index("<title>")]
    styles = re.findall(r"<style>.*?</style>", tete, re.S)
    liens_head = re.findall(r'<link rel="(?:icon|apple-touch-icon|preload)[^>]*>', tete)
    sprite = re.search(r'<svg width="0".*?</svg>', corps, re.S).group(0)
    topbar = re.search(r'<div class="topbar">.*?</nav>\s*</div>\s*</div>', corps, re.S).group(0)
    topbar = topbar.replace('<a href="/#bac">Sujets du Bac</a>', '<a href="/bac-s/" aria-current="page">Sujets du Bac</a>')
    livre = re.search(r'<section class="livre".*?</section>', corps, re.S).group(0)
    livre = livre.replace("{{WHATSAPP}}", WHATSAPP).replace("{{PRIX}}", PRIX)
    pied = re.search(r'<footer class="foot">.*?</footer>', corps, re.S).group(0)

    zip_ = SITE / "sujets" / "bac-s-2021-2026-mathematiques.zip"
    desc = ("Les sujets de maths du Bac S Madagascar de 2021 à 2026 en ligne et en PDF : thèmes, barème, "
            "corrigés en ligne. Gratuit.")
    assert len(desc) <= 155, len(desc)
    parts = ", ".join(
        f'{{ "@type": "LearningResource", "name": "Sujet de mathématiques du Bac S {a}", '
        f'"url": "{"https://lerepere-mada.com/bac-s/%d/" % a if (SITE / "bac-s" / str(a) / "index.html").exists() else "https://lerepere-mada.com/sujets/bac-s-%d-mathematiques.pdf" % a}", '
        f'"isAccessibleForFree": true }}' for a in sorted(SESSIONS, reverse=True))
    page = f'''{debut_head}<title>Sujets Bac S maths Madagascar 2021 à 2026 | Le Repère</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Le Repère">
<meta property="og:title" content="Sujets de maths du Bac S Madagascar, 2021 à 2026">
<meta property="og:description" content="Les six derniers sujets officiels de mathématiques du Bac Série S, à télécharger gratuitement, et le sujet 2026 corrigé en ligne.">
<meta property="og:url" content="{URL}">
<meta property="og:image" content="https://lerepere-mada.com/assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Couverture du livre Le Repère, Mathématiques Terminale S">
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
        {{ "@type": "ListItem", "position": 2, "name": "Sujets du Bac S", "item": "{URL}" }}
      ]
    }},
    {{
      "@type": "CollectionPage",
      "@id": "{URL}#page",
      "name": "Sujets de mathématiques du Bac S Madagascar, 2021 à 2026",
      "url": "{URL}",
      "inLanguage": "fr",
      "isPartOf": {{ "@id": "https://lerepere-mada.com/#site" }},
      "about": "Mathématiques, Baccalauréat Série S (Madagascar)",
      "hasPart": [{parts}]
    }}
  ]
}}
</script>
{chr(10).join(styles)}
{CSS}
</head>
<body>
{sprite}

<div class="band">
  {topbar}

  <header class="hero">
    <div class="wrap">
      <nav class="ariane" aria-label="Fil d'Ariane"><a href="/">Accueil</a> › <span aria-current="page">Sujets du Bac S</span></nav>
      <p class="eyebrow">BACCALAURÉAT SÉRIE S · MADAGASCAR</p>
      <h1>Sujets de maths du Bac S, 2021 à 2026</h1>
      <p class="lead">Les six derniers sujets officiels de mathématiques du Baccalauréat Série S, transcrits en entier : à télécharger gratuitement, avec le thème de chaque partie. Chaque sujet se lit aussi en ligne : celui de 2026 avec son corrigé complet, les autres avec le corrigé de l'exercice 1.</p>
      <ul class="faits">
        <li>Durée <b>4 heures</b></li>
        <li>Coefficient <b>6</b></li>
        <li>Barème <b>3 + 2 + 7 + 8 = 20 points</b></li>
      </ul>
      <div class="cta">
        <a class="btn btn-a" href="/bac-s/2026/">Sujet et corrigé 2026 en ligne</a>
        <a class="btn btn-b" href="/sujets/{zip_.name}" download>Les 6 sujets (ZIP, {pb.taille_ko(zip_)})</a>
      </div>
    </div>
  </header>
</div>

<main class="wrap doc">
  <section aria-labelledby="epreuve-titre">
    <p class="label">L'épreuve</p>
    <h2 id="epreuve-titre">Toujours la même architecture</h2>
    <p>Depuis 2021, le sujet de mathématiques de la série S compte deux exercices et deux problèmes, tous obligatoires. Connaître ce découpage aide à répartir les 4 heures.</p>
    <ul class="epreuve">
      <li><b>Exercice 1 · Algèbre (3 pts)</b>Arithmétique ou matrices : congruences, Bézout, inverse d'une matrice.</li>
      <li><b>Exercice 2 · Espace (2 pts)</b>Produit vectoriel, plans et droites, distances, sphère.</li>
      <li><b>Problème 1 · Géométrie plane (7 pts)</b>Isométries, similitudes et leurs composées.</li>
      <li><b>Problème 2 · Analyse (8 pts)</b>Étude de fonction, puis suites, intégrales ou équation différentielle.</li>
    </ul>
    <p class="zip-ligne">En 2021, le barème était 3 + 3 + 6 + 8.</p>
  </section>

  <section class="autres" aria-labelledby="sessions-titre">
    <h2 id="sessions-titre">Les sujets, session par session</h2>
    <div class="sessions">
{chr(10).join(fiche(a) for a in sorted(SESSIONS, reverse=True))}
    </div>
    <p class="zip-ligne">Énoncés officiels transcrits, au format du livre (A5). Le corrigé de 2026 est offert en entier ; pour 2021 à 2025, l'exercice 1 est corrigé en ligne et le corrigé complet est dans le livre <em>Le Repère</em>.</p>
  </section>

  {livre}

  <section class="autres" aria-labelledby="autres-titre">
    <h2 id="autres-titre">Vous êtes en série D ?</h2>
    <div class="annees">
        <a class="annee" href="/bac-d/"><b>Bac D</b><span>Sujets 2019–2023 corrigés</span></a>
        <a class="annee" href="/bac-d/sujet-type-maths/"><b>Sujet type D</b><span>Gratuit, avec corrigé</span></a>
        <a class="annee" href="/terminale-d/"><b>Terminale D</b><span>Le livre · précommande</span></a>
    </div>
  </section>
</main>

{pied}

</body>
</html>
'''
    sortie = SITE / "bac-s" / "index.html"
    sortie.write_text(page, encoding="utf-8", newline="\n")
    reste = re.findall(r"\{\{\w+\}\}", page)
    assert not reste, reste
    print(f"bac-s/index.html : {len(page) // 1024} Ko")


if __name__ == "__main__":
    main()
