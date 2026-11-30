"""Génère les pages « sujet + corrigé » du Bac D : bac-d/AAAA/index.html (2019 à 2023).

    python -I outils/page_bac_d.py 2019 2020 2021 2022 2023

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
ANNEES = range(2019, 2024)
PRIX = "45&#8239;000&nbsp;Ar"
WHATSAPP = ("https://wa.me/261348606886?text=Bonjour%2C%20je%20souhaite%20pr%C3%A9commander%20le%20livre%20"
            "Le%20Rep%C3%A8re%2C%20Math%C3%A9matiques%20Terminale%20D%20(page%20Bac%20D%20{annee}).")
SOURCE = {
    2019: "Énoncé d'après la version ressaisie par EDUCMAD (sans barème détaillé).",
}
SOURCE_DEFAUT = "Énoncé transcrit depuis le sujet officiel, barème compris."


def page(annee):
    dossier = SITE / "bac-d" / str(annee)
    dossier.mkdir(parents=True, exist_ok=True)
    formules, figures = [], []
    sujet = pb.Document((ANNALES / f"bac_d_{annee}.tex").read_text(encoding="utf-8"), "sujet",
                        f"d{annee}", formules, figures)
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
    autres = [f'<a class="annee" href="/bac-d/{a}/"><b>{a}</b><span>Sujet et corrigé</span></a>'
              for a in ANNEES if a != annee]
    autres.append('<a class="annee" href="/bac-d/sujet-type-maths/"><b>Sujet type</b><span>Pour s\'entraîner</span></a>')
    v = {
        "ANNEE": str(annee),
        "SUJET": injecter(sujet.html),
        "CORRIGE": injecter(corrige.html),
        "SOMMAIRE_SUJET": " · ".join(f'<a href="#{i}">{n}</a>' for i, n in sujet.titres),
        "SOMMAIRE_CORRIGE": " · ".join(f'<a href="#{i}">{n}</a>' for i, n in corrige.titres),
        "BAREME": bareme,
        "PRIX": PRIX,
        "WHATSAPP": WHATSAPP.format(annee=annee),
        "SOURCE": SOURCE.get(annee, SOURCE_DEFAUT),
        "AUTRES_ANNEES": "\n        ".join(autres),
    }
    modele = (pb.OUTILS / "modele_page_bac_d.html").read_text(encoding="utf-8")
    html = re.sub(r"\{\{(\w+)\}\}", lambda m: v[m.group(1)], modele)
    (dossier / "index.html").write_text(html, encoding="utf-8", newline="\n")
    print(f"bac-d/{annee}/index.html : {len(html) // 1024} Ko, {len(formules)} formules, "
          f"{len(figures)} figure(s), barème {bareme}")


def main():
    pb.copier_katex()
    for a in (int(x) for x in sys.argv[1:]):
        page(a)


if __name__ == "__main__":
    main()
