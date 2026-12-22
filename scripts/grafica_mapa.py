"""Dibuja la primera gráfica del README: dónde (mapa) y cuándo (ruta SP -> RJ) llegan tarde los pedidos.

Lee los resultados ya calculados por el SQL (salidas/) y el contorno de los estados
(powerbi/brasil_estados.json, Natural Earth, dominio público). No calcula nada nuevo.
En el mapa del tablero, Power BI acomoda solo las letras y en el noreste quedan junto a la
burbuja vecina. Aquí cada nombre lleva una línea hasta su estado.

Uso:  pip install matplotlib==3.11.2
      python scripts/grafica_mapa.py
Escribe capturas/00_donde_y_cuando.png y capturas/00_donde_y_cuando_en.png (1200 x 794 px).
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
VERDE, TINTA, SUAVE, GRIS = "#1d4a35", "#1f2623", "#5b6660", "#bfcac4"
CORTES = [5, 10, 15, 20]
RAMPA = ["#dfe9e3", "#b3ccbf", "#7da68f", "#467a5f", VERDE]
# La letra del tablero; en Mac o Linux usa la que trae matplotlib.
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "text.color": TINTA})

TEXTOS = {
    "es": {
        "titulo": "¿Dónde y cuándo llegan tarde los pedidos de Olist?",
        "resumen": "Llegó tarde el {pct} de {n} entregas en Brasil, pero no fue parejo.",
        "donde": "Dónde: % de entregas tarde por estado",
        "cuando": "Cuándo: % tarde de São Paulo a Rio de Janeiro",
        "leyenda": "% tarde",
        "pico": "nov 2017 a mar 2018",
        "resto": "en los demás meses",
        "meses": {"01": "ene", "04": "abr", "07": "jul", "10": "oct"},
        "pie": "Datos: Olist (Kaggle), CC BY-NC-SA 4.0. Mapa: Natural Earth. Mes de compra, ene 2017 a ago 2018. "
               "Tarde = después del día prometido.",
        "archivo": "00_donde_y_cuando.png",
    },
    "en": {
        "titulo": "Where and when do Olist orders arrive late?",
        "resumen": "{pct} of {n} deliveries in Brazil arrived late, but not evenly.",
        "donde": "Where: % of late deliveries by state",
        "cuando": "When: % late from São Paulo to Rio de Janeiro",
        "leyenda": "% late",
        "pico": "Nov 2017 to Mar 2018",
        "resto": "in the other months",
        "meses": {"01": "Jan", "04": "Apr", "07": "Jul", "10": "Oct"},
        "pie": "Data: Olist (Kaggle), CC BY-NC-SA 4.0. Map: Natural Earth. Month of purchase, Jan 2017 to Aug 2018. "
               "Late = after the promised day.",
        "archivo": "00_donde_y_cuando_en.png",
    },
}
# estado: (nombre, punto en el mapa, dónde va el texto)
ROTULOS = {
    "MA": ("Maranhão", (-44.6, -3.9), (-38.6, 3.2)),
    "AL": ("Alagoas", (-36.5, -9.6), (-32.2, -8.0)),
    "SE": ("Sergipe", (-37.4, -10.7), (-32.2, -13.2)),
    "RJ": ("Rio de Janeiro", (-42.8, -22.3), (-37.4, -22.6)),
    "SP": ("São Paulo", (-48.5, -22.6), (-43.6, -28.2)),
}


def leer(nombre: str) -> list[dict]:
    with (RAIZ / "salidas" / f"{nombre}.csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def dibujar(idioma: str) -> Path:
    t = TEXTOS[idioma]

    def pct(x) -> str:
        return f"{float(x):.1f}%" if idioma == "en" else f"{float(x):.1f}".replace(".", ",") + " %"

    estado = {r["estado"]: float(r["pct_tarde"]) for r in leer("r_entrega_por_estado")}
    h = {r["clave"]: float(r["valor"]) for r in leer("r_hallazgos")}
    meses = leer("r_ruta_sp_rj")
    pico = {r["periodo"][:4]: float(r["pct_tarde"]) for r in leer("r_pico_retrasos") if r["ruta"] == "SP -> RJ"}
    entregas = f"{h['pedidos_entregados']:,.0f}"
    if idioma == "es":
        entregas = entregas.replace(",", ".")

    fig = plt.figure(figsize=(12, 7.94), dpi=100, facecolor="white")
    fig.text(0.04, 0.925, t["titulo"], fontsize=22, fontweight="semibold")
    fig.text(0.04, 0.878, t["resumen"].format(pct=pct(h["pct_tarde"]), n=entregas), fontsize=14, color=SUAVE)

    # --- Izquierda: % tarde por estado ---------------------------------------------------------
    fig.text(0.04, 0.808, t["donde"], fontsize=14.5, fontweight="semibold")
    ax = fig.add_axes([0.03, 0.085, 0.50, 0.70])
    contorno = json.loads((RAIZ / "powerbi" / "brasil_estados.json").read_text(encoding="utf-8"))["estados"]
    for sigla, poligonos in contorno.items():
        color = RAMPA[sum(estado[sigla] >= c for c in CORTES)]
        ax.add_collection(PolyCollection([p[0] for p in poligonos], facecolor=color, edgecolor="white", linewidth=0.9))
    ax.set_xlim(-74.6, -22.5)
    ax.set_ylim(-34.5, 6)
    ax.set_aspect(1 / 0.966)
    ax.axis("off")
    for sigla, (nombre, punto, texto) in ROTULOS.items():
        ax.plot([punto[0], texto[0] - 0.4], [punto[1], texto[1]], color=SUAVE, linewidth=1)
        ax.plot(*punto, "o", color="white", markeredgecolor=TINTA, markersize=5, markeredgewidth=1.2)
        ax.text(*texto, f"{nombre}\n", fontsize=12.5, va="center", linespacing=1.15)
        ax.text(*texto, f"\n{pct(estado[sigla])}", fontsize=13.5, va="center", fontweight="bold", linespacing=1.15)
    x0, y0, ancho = -74, -27.4, 3.6
    ax.text(x0, y0 + 2.0, t["leyenda"], fontsize=11.5, color=SUAVE)
    for i, (color, corte) in enumerate(zip(RAMPA, ["0", "5", "10", "15", "20+"])):
        ax.add_patch(Rectangle((x0 + i * ancho, y0), ancho - 0.25, 1.4, facecolor=color, edgecolor="none"))
        ax.text(x0 + i * ancho, y0 - 0.5, corte, fontsize=11.5, color=SUAVE, va="top")

    # --- Derecha: la ruta São Paulo -> Rio de Janeiro, mes por mes -----------------------------
    fig.text(0.565, 0.808, t["cuando"], fontsize=14.5, fontweight="semibold")
    bx = fig.add_axes([0.605, 0.155, 0.365, 0.60])
    en_pico = ["2017-11" <= m["mes"][:7] <= "2018-03" for m in meses]
    bx.bar(range(len(meses)), [float(m["pct_tarde"]) for m in meses], width=0.78,
           color=[VERDE if p else GRIS for p in en_pico], zorder=3)
    bx.set_ylim(0, 56)
    bx.set_xlim(-0.7, len(meses) - 0.3)
    marcas_y = [0, 10, 20, 30, 40]
    bx.set_yticks(marcas_y, [f"{y}%" if idioma == "en" else f"{y} %" for y in marcas_y], fontsize=12, color=SUAVE)
    marcas_x, nombres_x = [], []
    for i, m in enumerate(meses):
        anio, mes = m["mes"][:4], m["mes"][5:7]
        if mes in t["meses"]:
            marcas_x.append(i)
            nombres_x.append(t["meses"][mes] + (f"\n{anio}" if mes == "01" else ""))
    bx.set_xticks(marcas_x, nombres_x, fontsize=12, color=SUAVE)
    bx.tick_params(length=0, pad=6)
    bx.grid(axis="y", color="#e6ebe8", linewidth=1, zorder=0)
    for lado in ("top", "right", "left"):
        bx.spines[lado].set_visible(False)
    bx.spines["bottom"].set_color("#9aa6a0")
    i0, i1 = en_pico.index(True), len(en_pico) - 1 - en_pico[::-1].index(True)
    bx.plot([i0 - 0.39, i1 + 0.39], [46, 46], color=VERDE, linewidth=2)
    bx.text((i0 + i1) / 2, 47.4, t["pico"], fontsize=12.5, ha="center")
    bx.text((i0 + i1) / 2, 50.8, pct(pico["Pico"]), fontsize=20, fontweight="bold", ha="center", color=VERDE)
    bx.text(4.5, 15.2, pct(pico["Rest"]), fontsize=20, fontweight="bold", ha="center", color=SUAVE)
    bx.text(4.5, 11.8, t["resto"], fontsize=12.5, ha="center")

    fig.text(0.04, 0.032, t["pie"], fontsize=11, color=SUAVE)
    destino = RAIZ / "capturas" / t["archivo"]
    fig.savefig(destino, dpi=100, facecolor="white")
    plt.close(fig)
    return destino


if __name__ == "__main__":
    for idioma in TEXTOS:
        print(dibujar(idioma).relative_to(RAIZ).as_posix())
