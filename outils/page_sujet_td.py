"""Génère la page gratuite « Sujet type Bac D » (bac-d/sujet-type-maths/) depuis le livre Terminale D.

    python -I outils/page_sujet_td.py

Lit dans `Livre_bac_S/terminale-d` le sujet type n° 8 (`chapitres/sujets_bac_2.tex`) et les
corrigés modèles de ses exercices 1 et 2 (`corriges/sujets_bac_corriges.tex`) ; le problème
n'est pas corrigé dans le livre (choix de l'auteur, 2026-11-30 : sujet 8 + corrigés Ex. 1 et 2).
Réutilise le convertisseur LaTeX -> HTML de `page_bac.py` (KaTeX, figures TikZ en SVG) après
avoir traduit les macros du livre TD (\\partiebac, \\pts, \\corrigebac, \\og…). Écrit aussi
`sujets/bac-d-sujet-type-maths.pdf` (le sujet mis en page comme dans le livre).
Modèle : `outils/modele_page_sujet_td.html` (dérivé du modèle des pages Bac S).
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import page_bac as pb  # noqa: E402

SITE = pb.SITE
TD = pb.LIVRE / "terminale-d"
DOSSIER = SITE / "bac-d" / "sujet-type-maths"
PDF = SITE / "sujets" / "bac-d-sujet-type-maths.pdf"
CLE = "td8"  # clé des textes alternatifs des figures
PRIX = "45&#8239;000&nbsp;Ar"
WHATSAPP = ("https://wa.me/261348606886?text=Bonjour%2C%20je%20souhaite%20pr%C3%A9commander%20le%20livre%20"
            "Le%20Rep%C3%A8re%2C%20Math%C3%A9matiques%20Terminale%20D%20(page%20sujet%20type%20Bac%20D).")
pb.FIG_ALT[CLE] = [
    "Arbre pondéré : face 1 du dé avec la probabilité 1/4, puis boule blanche 1/2 ou noire 1/2 ; "
    "autre face avec la probabilité 3/4, puis boule blanche 1/4 ou noire 3/4",
]


def extraire():
    sujets = (TD / "chapitres" / "sujets_bac_2.tex").read_text(encoding="utf-8")
    sujet = sujets[sujets.index("%  SUJET 8"):sujets.index("%  SUJET 9")]
    corr = (TD / "corriges" / "sujets_bac_corriges.tex").read_text(encoding="utf-8")
    corrige = corr[corr.index(r"\corrigebac{8"):corr.index(r"\corrigebac{6")]
    return sujet, corrige


def traduire(s):
    """Macros du livre TD -> le LaTeX que comprend page_bac.Document."""
    s = re.sub(r"(?<!\\)%.*", "", s)
    s = s.replace("\\sujetbac", "")
    s = re.sub(r"\\partiebac\{EXERCICE \d\}\{([^}]*)\}", r"\\exercice{\1}", s)
    s = re.sub(r"\\partiebac\{PROBLÈME\}\{([^}]*)\}", r"\\probleme{\1}", s)
    s = re.sub(r"\\corrigebac\{8 \\textemdash\{\} Exercice \d[^}]*\}", r"\\exercice{5 points}", s)
    s = re.sub(r"\\pts\{([^}]*)\}", r"\\hfill (\1)", s)
    s = re.sub(r"\\\[(.+?)\\\]", r"$$\1$$", s, flags=re.S)
    s = s.replace("\\og{}", "«").replace("\\og", "«").replace("\\fg{}", "»").replace("\\fg", "»")
    s = s.replace("\\textemdash{}", "—")
    return s


def compiler_pdf(sujet):
    """Le sujet seul, avec la charte et l'en-tête du livre, en A5."""
    travail = SITE / "build-pages"
    travail.mkdir(exist_ok=True)
    (travail / "sujet-td8.tex").write_text(
        "\\documentclass[10pt,a5paper]{article}\n\\input{config/charte}\n\\begin{document}\n"
        "\\setcounter{sujetbac}{7}\n" + sujet + "\n\\end{document}\n", encoding="utf-8")
    for _ in range(2):
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                            f"-output-directory={travail}", str(travail / "sujet-td8.tex")],
                           cwd=TD, capture_output=True, text=True, encoding="latin-1")
        if r.returncode:
            sys.exit("PDF du sujet : échec de pdflatex\n" + r.stdout[-1500:])
    PDF.write_bytes((travail / "sujet-td8.pdf").read_bytes())


def main():
    DOSSIER.mkdir(parents=True, exist_ok=True)
    sujet_tex, corrige_tex = extraire()
    compiler_pdf(sujet_tex)
    formules, figures = [], []
    sujet = pb.Document(traduire(sujet_tex), "sujet", CLE, formules, figures)
    corrige = pb.Document(traduire(corrige_tex), "corrige", CLE, formules, figures)
    rendus = pb.rendre_formules(formules)
    images = pb.rendre_figures(figures, CLE, DOSSIER)

    def coller(m):
        i = int(m.group(2))
        avant, apres = m.group(1), m.group(3)
        if (avant or apres) and not formules[i]["display"] and len(formules[i]["tex"]) <= 40:
            return f'<span class="insec">{avant}{rendus[i]}{apres}</span>'
        return avant + rendus[i] + apres

    def injecter(fragment):
        fragment = re.sub(r"(\(?)\x00F(\d+)\x00((?:&nbsp;)?[,.;:!?)»]*)", coller, fragment)
        fragment = re.sub(r"\x00G(\d+)\x00", lambda m: images[int(m.group(1))], fragment)
        return re.sub(r"\x00T(.*?)\x00", lambda m: m.group(1), fragment, flags=re.S)

    pb.copier_katex()
    bareme = " + ".join(str(p) for p in sujet.points)
    assert bareme == "5 + 5 + 10", bareme
    autres = [
        '<a class="annee" href="/terminale-d/"><b>Terminale D</b><span>Le livre · précommande</span></a>',
        '<a class="annee" href="/terminale-d/#apercu"><b>Feuilleter</b><span>14 pages du livre</span></a>',
        '<a class="annee" href="/bac-s/2026/"><b>Bac S 2026</b><span>Sujet et corrigé en ligne</span></a>',
    ]
    v = {
        "SUJET": injecter(sujet.html),
        "CORRIGE": injecter(corrige.html),
        "SOMMAIRE_SUJET": " · ".join(f'<a href="#{i}">{n}</a>' for i, n in sujet.titres),
        "SOMMAIRE_CORRIGE": " · ".join(f'<a href="#{i}">{n}</a>' for i, n in corrige.titres),
        "BAREME": bareme,
        "PRIX": PRIX,
        "WHATSAPP": WHATSAPP,
        "PDF_SUJET": PDF.name,
        "PDF_SUJET_KO": pb.taille_ko(PDF),
        "AUTRES_ANNEES": "\n        ".join(autres),
    }
    modele = (pb.OUTILS / "modele_page_sujet_td.html").read_text(encoding="utf-8")
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: v[m.group(1)], modele)
    (DOSSIER / "index.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"bac-d/sujet-type-maths/index.html : {len(page) // 1024} Ko, {len(formules)} formules, "
          f"{len(figures)} figure(s), barème {bareme} ; PDF {pb.taille_ko(PDF)}")


if __name__ == "__main__":
    main()
