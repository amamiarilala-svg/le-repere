"""Génère les pages du Bac D : bac-d/AAAA/index.html (2014 à 2023 ; corrigé pour 2019–2023).

    python -I outils/page_bac_d.py 2014 2015 2016 2017 2018 2019 2020 2021 2022 2023

Lit `Livre_bac_S/terminale-d/annales/bac_d_AAAA.tex` (sujet officiel transcrit) et
`corrige_d_AAAA.tex` (corrigé rédigé pour Le Repère, vérifié par
`terminale-d/verifications/verif_bac_d_2019_2023.py`). Même convertisseur et même rendu que
les pages Bac S (`page_bac.py`), modèle `outils/modele_page_bac_d.html`.
Relancer ensuite `outils/page_bac_d_hub.py` pour la page /bac-d/.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import page_bac as pb  # noqa: E402

SITE = pb.SITE
ANNALES = pb.LIVRE / "terminale-d" / "annales"
ANNEES = range(2014, 2024)
PRIX = "45&#8239;000&nbsp;Ar"
WHATSAPP = ("https://wa.me/261348606886?text=Bonjour%2C%20je%20souhaite%20pr%C3%A9commander%20le%20livre%20"
            "Le%20Rep%C3%A8re%2C%20Math%C3%A9matiques%20Terminale%20D%20(page%20Bac%20D%20{annee}).")
SOURCE = {
    2019: "Énoncé d'après la version ressaisie par EDUCMAD (sans barème détaillé).",
}
SOURCE_DEFAUT = "Énoncé transcrit depuis le sujet officiel, barème compris."


def avec_corrige(annee):
    """2019–2023 : corrigé complet ; 2014–2018 : sujet seul (choix de l'auteur, 2026-11-30)."""
    return (ANNALES / f"corrige_d_{annee}.tex").exists()


def sans_corrige(html, a):
    """Adapte la page rendue quand la session n'a pas de corrigé (le modèle reste celui des pages corrigées)."""
    corrige_bloc = re.search(r'  <section class="partie-doc" id="corrige">.*?</section>\n', html, re.S).group(0)
    encart = (
        '  <aside class="pub" aria-label="Pour se corriger">\n'
        f"    <p><strong>Pas de corrigé en ligne pour la session {a}.</strong> Pour vous entraîner avec un corrigé : "
        'les <a href="/bac-d/">sujets 2019 à 2023</a> sont corrigés en ligne, question par question, et un '
        '<a href="/bac-d/sujet-type-maths/">sujet type gratuit</a> est corrigé pour ses exercices 1 et 2.</p>\n'
        "  </aside>\n")
    rep = [
        (corrige_bloc, encart),
        (f"Bac D {a} maths Madagascar : sujet et corrigé gratuit | Le Repère",
         f"Bac D {a} maths Madagascar : sujet officiel gratuit | Le Repère"),
        (f"Sujet officiel de maths du Bac D {a} (Madagascar) en entier, et son corrigé détaillé question par question. "
         "Gratuit, sans inscription.",
         f"Sujet officiel de maths du Bac D {a} (Madagascar) en entier, avec le barème question par question. "
         "Gratuit, sans inscription."),
        (f'content="Bac D {a} maths Madagascar : sujet et corrigé"', f'content="Bac D {a} maths Madagascar : sujet officiel"'),
        (f"Le sujet officiel de mathématiques du Bac Série D {a} en entier, et son corrigé détaillé question par question.",
         f"Le sujet officiel de mathématiques du Bac Série D {a} en entier, avec le barème question par question."),
        (f'"name": "Bac D {a} : sujet et corrigé"', f'"name": "Bac D {a} : sujet"'),
        (f'"name": "Bac D {a} Madagascar, mathématiques : sujet et corrigé"', f'"name": "Bac D {a} Madagascar, mathématiques : sujet"'),
        (f"session {a} (Madagascar), transcrit en entier, avec un corrigé détaillé question par question.",
         f"session {a} (Madagascar), transcrit en entier, avec le barème."),
        ('"learningResourceType": ["Sujet d\'examen", "Corrigé"],', '"learningResourceType": ["Sujet d\'examen"],'),
        (f"<h1>Bac D {a} : sujet et corrigé de mathématiques</h1>", f"<h1>Bac D {a} : sujet de mathématiques</h1>"),
        (f"Le sujet officiel de la session {a}, transcrit en entier, puis corrigé question par question, rédigé comme une "
         "copie. Gratuit et sans inscription.",
         f"Le sujet officiel de la session {a}, transcrit en entier avec son barème. Gratuit et sans inscription."),
        ('<a class="btn btn-b" href="#corrige">Voir le corrigé</a>',
         '<a class="btn btn-b" href="/bac-d/">Les sujets corrigés</a>'),
    ]
    for ancien, nouveau in rep:
        assert html.count(ancien) == 1, (a, ancien[:70])
        html = html.replace(ancien, nouveau)
    assert "corrigé détaillé" not in html.split("<main", 1)[0].lower(), a
    return html


def page(annee):
    dossier = SITE / "bac-d" / str(annee)
    dossier.mkdir(parents=True, exist_ok=True)
    formules, figures = [], []
    sujet = pb.Document((ANNALES / f"bac_d_{annee}.tex").read_text(encoding="utf-8"), "sujet",
                        f"d{annee}", formules, figures)
    corrige = None
    if avec_corrige(annee):
        corrige = pb.Document((ANNALES / f"corrige_d_{annee}.tex").read_text(encoding="utf-8"), "corrige",
                              f"d{annee}", formules, figures)
    rendus = pb.rendre_formules(formules)
    images = pb.rendre_figures(figures, f"d{annee}", dossier)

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

    bareme = " + ".join(str(p) for p in sujet.points)
    assert bareme == "5 + 5 + 10", (annee, bareme)
    autres = [f'<a class="annee" href="/bac-d/{a}/"><b>{a}</b><span>'
              f'{"Sujet et corrigé" if avec_corrige(a) else "Sujet en ligne"}</span></a>'
              for a in ANNEES if a != annee]
    autres.append('<a class="annee" href="/bac-d/sujet-type-maths/"><b>Sujet type</b><span>Pour s\'entraîner</span></a>')
    v = {
        "ANNEE": str(annee),
        "SUJET": injecter(sujet.html),
        "CORRIGE": injecter(corrige.html) if corrige else "",
        "SOMMAIRE_SUJET": " · ".join(f'<a href="#{i}">{n}</a>' for i, n in sujet.titres),
        "SOMMAIRE_CORRIGE": " · ".join(f'<a href="#{i}">{n}</a>' for i, n in corrige.titres) if corrige else "",
        "BAREME": bareme,
        "PRIX": PRIX,
        "WHATSAPP": WHATSAPP.format(annee=annee),
        "SOURCE": SOURCE.get(annee, SOURCE_DEFAUT),
        "AUTRES_ANNEES": "\n        ".join(autres),
    }
    modele = (pb.OUTILS / "modele_page_bac_d.html").read_text(encoding="utf-8")
    html = re.sub(r"\{\{(\w+)\}\}", lambda m: v[m.group(1)], modele)
    if not corrige:
        html = sans_corrige(html, annee)
    (dossier / "index.html").write_text(html, encoding="utf-8", newline="\n")
    print(f"bac-d/{annee}/index.html : {len(html) // 1024} Ko, {len(formules)} formules, "
          f"{len(figures)} figure(s), barème {bareme}")


def main():
    pb.copier_katex()
    for a in (int(x) for x in sys.argv[1:]):
        page(a)


if __name__ == "__main__":
    main()
