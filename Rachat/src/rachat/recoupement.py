"""Recoupement Excel : classeur à formules réelles, recalculé par Microsoft Excel.

Usage : python -m rachat.recoupement (depuis le dossier src).
"""
from contextlib import contextmanager
from pathlib import Path

import openpyxl
import pandas as pd
from openpyxl.styles import Font, PatternFill

from . import mortalite, taux
from .params import Actif, LoiRachat, Marche, MODEL_POINT_V1, Produit
from .projection import projeter

RACINE = Path(__file__).resolve().parents[2]
ANNEES = 5
PREMIERE_LIGNE = 5
TOLERANCE = 1e-4
COLONNES = {
    "age": "B", "q": "C", "m": "D", "y": "E", "r": "F", "delta": "G", "lambda_struct": "H",
    "lambda_conj": "I", "lambda": "J", "pm": "K", "pm_reval": "L", "deces": "M",
    "rachat": "N", "pm_fin": "O", "marge": "P", "v": "Q", "marge_actualisee": "R",
}
GRANDEURS = ("pm", "deces", "rachat", "marge")


class ExcelIndisponible(RuntimeError):
    pass


def construire(chemin, mp, produit, actif, loi, marche) -> Path:
    """Écrit le classeur. Seuls les onglets Parametres et Mortalite contiennent des valeurs."""
    if loi.forme != "paliers":
        raise ValueError("le classeur reproduit la loi par paliers")
    gras, saisie = Font(bold=True), PatternFill("solid", fgColor="FFF2CC")
    wb = openpyxl.Workbook()
    wp = wb.active
    wp.title = "Parametres"
    entrees = [
        ("P0", "Prime ou encours initial", mp.encours),
        ("a", "Ancienneté initiale", mp.anciennete),
        ("x", "Âge à la souscription", mp.age_souscription),
        ("fe", "Frais d'entrée", produit.frais_entree),
        ("g", "TMG", produit.tmg),
        ("c", "Frais sur encours", produit.frais_encours),
        ("e", "Frais de gestion réels", produit.frais_reels),
        ("D", "Duration de l'actif", actif.duration),
        ("y0", "Rendement initial de l'actif", actif.y0),
        ("m", "Taux de marché plat", marche.taux_plat),
        ("lmax", "Rachat total maximal", loi.lambda_max),
        ("sb", "Structurel : base", loi.struct_base),
        ("sh", "Structurel : relèvement", loi.struct_bosse),
        ("sc", "Structurel : centre", loi.struct_centre),
        ("sl", "Structurel : largeur", loi.struct_largeur),
        ("d1", "Paliers : écart 1", loi.paliers_deltas[1]),
        ("d2", "Paliers : écart 2", loi.paliers_deltas[2]),
        ("d3", "Paliers : écart 3", loi.paliers_deltas[3]),
        ("t1", "Paliers : taux 1", loi.paliers_taux[1]),
        ("t2", "Paliers : taux 2", loi.paliers_taux[2]),
        ("t3", "Paliers : taux 3", loi.paliers_taux[3]),
        ("fs", "Facteur de sensibilité structurel", loi.facteur_struct),
        ("fc", "Facteur de sensibilité conjoncturel", loi.facteur_conj),
    ]
    wp.append(["Paramètres (cellules jaunes : saisies)", ""])
    wp["A1"].font = gras
    p = {}
    for i, (cle, libelle, valeur) in enumerate(entrees, start=2):
        wp.cell(i, 1, libelle)
        wp.cell(i, 2, valeur).fill = saisie
        p[cle] = f"Parametres!$B${i}"
    wp.column_dimensions["A"].width = 40
    wp.column_dimensions["B"].width = 16

    wm = wb.create_sheet("Mortalite")
    wm.append(["âge", "l_x"])
    table = mortalite.charger_table(mp.sexe)
    for age, lx in table["lx"].items():
        wm.append([int(age), int(lx)])
        wm.cell(wm.max_row, 2).fill = saisie
    plage_age, plage_lx = f"Mortalite!$A$2:$A${wm.max_row}", f"Mortalite!$B$2:$B${wm.max_row}"

    ws = wb.create_sheet("Projection")
    ws["A1"] = f"Projection sur {ANNEES} ans, table T{mp.sexe}00-02, loi de rachat par paliers"
    ws["A1"].font = gras
    ws["A2"] = "Événements en fin d'année : revalorisation, décès, rachat."
    ws.cell(4, 1, "t").font = gras
    for nom, col in COLONNES.items():
        ws[f"{col}4"] = nom
        ws[f"{col}4"].font = gras
        ws.column_dimensions[col].width = 15

    def lx_a(age):
        return f"INDEX({plage_lx},MATCH({age},{plage_age},0))"

    for t in range(ANNEES):
        n = PREMIERE_LIGNE + t
        k = {nom: f"{col}{n}" for nom, col in COLONNES.items()}
        d = k["delta"]
        ws.cell(n, 1, t)
        anc = f"({p['a']}+A{n})"
        formules = {
            "age": f"={p['x']}+{p['a']}+A{n}",
            "q": f"=1-{lx_a(k['age'] + '+1')}/{lx_a(k['age'])}",
            "m": f"={p['m']}",
            "y": f"={p['y0']}" if t == 0 else
                 f"=(1-1/{p['D']})*E{n - 1}+(1/{p['D']})*{k['m']}",
            "r": f"=MAX({p['g']},{k['y']}-{p['c']})",
            "delta": f"={k['m']}-{k['r']}",
            "lambda_struct": f"={p['sb']}+{p['sh']}*EXP(-0.5*(({anc}-{p['sc']})/{p['sl']})^2)",
            "lambda_conj": (
                f"=IF({d}<=0,0,IF({d}<{p['d1']},{p['t1']}*{d}/{p['d1']},"
                f"IF({d}<{p['d2']},{p['t1']}+({p['t2']}-{p['t1']})*({d}-{p['d1']})/({p['d2']}-{p['d1']}),"
                f"IF({d}<{p['d3']},{p['t2']}+({p['t3']}-{p['t2']})*({d}-{p['d2']})/({p['d3']}-{p['d2']}),"
                f"{p['t3']}))))"),
            "lambda": f"=MAX(0,MIN({p['lmax']},{p['fs']}*{k['lambda_struct']}"
                      f"+{p['fc']}*{k['lambda_conj']}))",
            "pm": f"=IF({p['a']}=0,{p['P0']}*(1-{p['fe']}),{p['P0']})" if t == 0 else f"=O{n - 1}",
            "pm_reval": f"={k['pm']}*(1+{k['r']})",
            "deces": f"={k['q']}*{k['pm_reval']}",
            "rachat": f"=(1-{k['q']})*{k['lambda']}*{k['pm_reval']}",
            "pm_fin": f"={k['pm_reval']}*(1-{k['q']})*(1-{k['lambda']})",
            "marge": f"={k['pm']}*({k['y']}-{k['r']}-{p['e']})",
            "v": f"=(1+{p['m']})^-(A{n}+1)",
            "marge_actualisee": f"={k['v']}*{k['marge']}",
        }
        for nom, formule in formules.items():
            cellule = ws[k[nom]]
            cellule.value = formule
            if nom in ("pm", "pm_reval", "deces", "rachat", "pm_fin", "marge", "marge_actualisee"):
                cellule.number_format = "#,##0.00"
            elif nom != "age":
                cellule.number_format = "0.0000%" if nom != "v" else "0.000000"

    fin = PREMIERE_LIGNE + ANNEES - 1
    total = fin + 2
    ws.cell(total, 1, f"PVFP sur {ANNEES} ans")
    ws.cell(total, 18, f"=SUM(R{PREMIERE_LIGNE}:R{fin})").number_format = "#,##0.00"
    ws.cell(total + 1, 1, "Écart maximal de réconciliation (euros)")
    ws.cell(total + 1, 18, f"=MAX(ABS(L{PREMIERE_LIGNE}-O{PREMIERE_LIGNE}-M{PREMIERE_LIGNE}-N{PREMIERE_LIGNE}),"
                           f"ABS(L{fin}-O{fin}-M{fin}-N{fin}))")
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    wb.save(chemin)
    return chemin


@contextmanager
def application_excel():
    """Instance Excel invisible et isolée, fermée en sortie."""
    try:
        import win32com.client
        app = win32com.client.DispatchEx("Excel.Application")
    except Exception as e:
        raise ExcelIndisponible(f"Excel indisponible : {e}") from e
    app.Visible = False
    app.DisplayAlerts = False
    try:
        yield app
    finally:
        app.Quit()


def comparer(app, chemin, mp, produit, actif, loi, marche) -> pd.DataFrame:
    """Recalcule le classeur dans Excel, l'enregistre et le compare à Python."""
    wb = app.Workbooks.Open(str(Path(chemin).resolve()))
    try:
        app.CalculateFull()
        wb.Save()
    finally:
        wb.Close(SaveChanges=False)
    ws = openpyxl.load_workbook(chemin, data_only=True)["Projection"]
    df = projeter(mp, produit, actif, loi, taux.courbe_plate(marche.taux_plat, marche.horizon))
    lignes = []
    for t in range(ANNEES):
        for g in GRANDEURS:
            xl = ws[f"{COLONNES[g]}{PREMIERE_LIGNE + t}"].value
            py = float(df[g].iloc[t])
            lignes.append({"t": t, "grandeur": g, "excel": xl, "python": py,
                           "ecart_relatif": abs(xl - py) / max(abs(py), 1e-9)})
    return pd.DataFrame(lignes)


def main():
    base = (MODEL_POINT_V1, Produit(), Actif(), LoiRachat(), Marche())
    chemin = construire(RACINE / "excel" / "recoupement.xlsx", *base)
    with application_excel() as app:
        rapport = comparer(app, chemin, *base)
    sortie = RACINE / "outputs" / "tables" / "recoupement.csv"
    rapport.to_csv(sortie, index=False)
    print(rapport.to_string(index=False))
    print(f"\nÉcart relatif maximal : {rapport['ecart_relatif'].max():.2e} (seuil {TOLERANCE:.0e})")


if __name__ == "__main__":
    main()
