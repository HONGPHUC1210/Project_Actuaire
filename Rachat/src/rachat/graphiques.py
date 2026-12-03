"""Graphiques. Palette catégorielle validée : bleu, orange, vert d'eau."""
from dataclasses import replace
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter

from . import loi_rachat as lr
from .params import LoiRachat

BLEU, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
GRIS, ENCRE = "#8a8a8a", "#191919"
SEQUENTIEL = LinearSegmentedColormap.from_list("bleu", ["#f2f7fd", BLEU, "#0b2f5c"])

STYLE = {
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.8,
    "axes.edgecolor": GRIS, "text.color": ENCRE, "axes.labelcolor": ENCRE,
    "legend.frameon": False, "lines.linewidth": 2.0, "font.size": 10,
}


def _enregistrer(fig, chemin):
    if chemin is not None:
        Path(chemin).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(chemin, dpi=150, bbox_inches="tight")
    return fig


def graphique_loi_rachat(loi: LoiRachat, chemin=None):
    """Part structurelle, puis comparaison des deux formes conjoncturelles et de l'ACPR."""
    with plt.rc_context(STYLE):
        fig, (g, d) = plt.subplots(1, 2, figsize=(11, 4.2), width_ratios=[1, 1.5])
        a = np.linspace(0, 30, 601)
        g.plot(a, lr.lambda_struct(a, loi), color=BLEU)
        g.set(title="Rachat structurel", xlabel="Ancienneté (années)", ylim=(0, None))

        delta = np.linspace(-0.01, 0.06, 701)
        x = delta * 100
        enveloppe = [lr.lambda_conj_acpr(delta, n).clip(0) for n in ("min", "max")]
        d.fill_between(x, *enveloppe, color="#ececec", label="ACPR QIS5, entre Min et Max")
        d.plot(x, lr.lambda_conj_acpr(delta, "moy").clip(0), color=GRIS, ls=":",
               label="ACPR QIS5, Moy")
        d.plot(x, lr.lambda_conj_logistique(delta, loi), color=BLEU, label="Logistique")
        d.plot(x, lr.lambda_conj_paliers(delta, loi), color=ORANGE, ls="--", label="Paliers")
        d.set(title="Rachat conjoncturel", xlabel="Écart de taux m moins r (points de %)",
              ylim=(0, 0.42))
        d.legend(loc="upper left")
        for ax in (g, d):
            ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
        fig.tight_layout()
    return _enregistrer(fig, chemin)


def graphique_rachat_total(loi: LoiRachat, chemin=None):
    """Taux de rachat total selon l'ancienneté et l'écart de taux."""
    anciennetes = np.arange(0, 21)
    deltas = np.arange(-0.005, 0.0451, 0.005)
    z = lr.lambda_total(anciennetes[None, :], deltas[:, None], loi)
    with plt.rc_context(STYLE):
        fig, ax = plt.subplots(figsize=(11, 4.6))
        ax.grid(False)
        im = ax.imshow(z, origin="lower", aspect="auto", cmap=SEQUENTIEL, vmin=0)
        ax.set_xticks(range(len(anciennetes)), anciennetes)
        ax.set_yticks(range(len(deltas)), [f"{d * 100:+.1f}" for d in deltas])
        ax.set(title=f"Taux de rachat total, forme {loi.forme}",
               xlabel="Ancienneté (années)", ylabel="Écart m moins r (points de %)")
        for i in range(len(deltas)):
            for j in range(len(anciennetes)):
                ax.text(j, i, f"{z[i, j] * 100:.0f}", ha="center", va="center", fontsize=8,
                        color="white" if z[i, j] > 0.55 * z.max() else ENCRE)
        fig.colorbar(im, ax=ax, format=PercentFormatter(1.0, decimals=1))
        fig.tight_layout()
    return _enregistrer(fig, chemin)


def tableau_comparaison(loi: LoiRachat, deltas=(0.0, 0.005, 0.01, 0.015, 0.02, 0.03, 0.04, 0.06)):
    """Rachat conjoncturel des deux formes et des lois ACPR, aux écarts donnés."""
    import pandas as pd
    d = np.array(deltas)
    return pd.DataFrame({
        "ecart": d,
        "logistique": lr.lambda_conj(d, replace(loi, forme="logistique")),
        "paliers": lr.lambda_conj(d, replace(loi, forme="paliers")),
        "acpr_min": lr.lambda_conj_acpr(d, "min"),
        "acpr_moy": lr.lambda_conj_acpr(d, "moy"),
        "acpr_max": lr.lambda_conj_acpr(d, "max"),
    })
