"""Recalcula las cifras clave con Python puro, sin DuckDB y desde los CSV de Kaggle.

Uso:
    python scripts/descargar_datos.py          # primero: baja los CSV a datos_crudos/
    python scripts/auditoria_independiente.py  # no necesita ningún paquete extra

Sirve para comprobar el SQL por otro camino: lee los CSV originales de
datos_crudos/ con el módulo csv (no los Parquet) y compara cada cifra con
salidas/r_hallazgos.csv. Si una no coincide, termina con error.
"""
from __future__ import annotations

import csv
import math
import statistics
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CRUDOS = RAIZ / "datos_crudos"


def leer(nombre: str):
    with (CRUDOS / f"{nombre}.csv").open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def fecha(texto: str):
    return datetime.strptime(texto, "%Y-%m-%d %H:%M:%S") if texto else None


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    if not (CRUDOS / "olist_orders_dataset.csv").exists():
        print("Faltan los CSV de Kaggle en datos_crudos/. Bájalos con: python scripts/descargar_datos.py")
        return 1
    cliente_de = {r["customer_id"]: (r["customer_unique_id"], r["customer_state"]) for r in leer("olist_customers_dataset")}
    pedidos = {}
    for r in leer("olist_orders_dataset"):
        compra, entrega, promesa = fecha(r["order_purchase_timestamp"]), fecha(r["order_delivered_customer_date"]), fecha(r["order_estimated_delivery_date"])
        entregado = r["order_status"] == "delivered" and entrega is not None
        pedidos[r["order_id"]] = {
            "cliente": cliente_de[r["customer_id"]][0], "estado": cliente_de[r["customer_id"]][1],
            "status": r["order_status"], "compra": compra, "entregado": entregado,
            "transportadora": fecha(r["order_delivered_carrier_date"]),
            "dias_entrega": (entrega.date() - compra.date()).days if entregado else None,          # días de calendario
            "dias_prometidos": (promesa.date() - compra.date()).days if entregado else None,
            "retraso": (entrega.date() - promesa.date()).days if entregado else None,
            "aprobacion": fecha(r["order_approved_at"]), "entrega": entrega, "promesa": promesa,
        }
    entregados = [p for p in pedidos.values() if p["entregado"]]
    tarde = [p for p in entregados if p["retraso"] > 0]

    # Reseña más reciente por pedido (y su fecha, para ver si se escribió antes de recibir)
    mejor = {}
    for r in leer("olist_order_reviews_dataset"):
        clave = (r["review_answer_timestamp"], r["review_creation_date"])
        actual = mejor.get(r["order_id"])
        if actual is None or clave > actual[0] or (clave == actual[0] and r["review_id"] < actual[2]):
            mejor[r["order_id"]] = (clave, int(r["review_score"]), r["review_id"], fecha(r["review_answer_timestamp"]),
                                    fecha(r["review_creation_date"]))
    nota = {k: v[1] for k, v in mejor.items()}

    # Ítems por pedido y por pedido-vendedor
    precio, flete = defaultdict(float), defaultdict(float)
    limite, vendedores_pedido = {}, defaultdict(set)
    for r in leer("olist_order_items_dataset"):
        precio[r["order_id"]] += float(r["price"])
        flete[r["order_id"]] += float(r["freight_value"])
        vendedores_pedido[r["order_id"]].add(r["seller_id"])
        clave = (r["order_id"], r["seller_id"])
        limite[clave] = max(limite.get(clave, ""), r["shipping_limit_date"])

    # 7. Pedidos tarde (de un solo vendedor) en que el vendedor despachó a tiempo
    tarde_un_vendedor = tarde_despacho_ok = 0
    for (pid, _), lim in limite.items():
        p = pedidos[pid]
        if p["entregado"] and len(vendedores_pedido[pid]) == 1 and p["transportadora"] and p["retraso"] > 0:
            tarde_un_vendedor += 1
            tarde_despacho_ok += p["transportadora"].date() <= fecha(lim).date()

    # 15, 42 y 43. Pendiente de la nota entre 1 y 6 días tarde (mínimos cuadrados): todos juntos,
    # y aparte quienes respondieron la encuesta antes de recibir y quienes respondieron después
    def pendiente_nota(pares: list[tuple[int, int]]) -> float:
        xm = statistics.fmean(x for x, _ in pares)
        ym = statistics.fmean(y for _, y in pares)
        return sum((x - xm) * (y - ym) for x, y in pares) / sum((x - xm) ** 2 for x, _ in pares)

    semana = [(p["retraso"], nota[k], mejor[k][3] < p["entrega"]) for k, p in pedidos.items()
              if p["entregado"] and k in nota and 1 <= p["retraso"] <= 6]
    pendiente = pendiente_nota([(x, y) for x, y, _ in semana])
    pendiente_antes = pendiente_nota([(x, y) for x, y, antes in semana if antes])
    pendiente_despues = pendiente_nota([(x, y) for x, y, antes in semana if not antes])

    # 44-45. Cuántos respondieron antes de recibir, según los días de retraso
    def pct_antes(dias: int) -> float:
        return round(100 * statistics.fmean(antes for x, _, antes in semana if x == dias), 1)

    # 18-20. Flete en pedidos de menos de R$50
    con_items = [k for k in precio if pedidos[k]["entregado"]]           # solo entregados
    baratos = [k for k in con_items if precio[k] < 50]

    # 21-23. Recompra (sin cancelados ni no disponibles)
    validos = {k: p for k, p in pedidos.items() if p["status"] not in ("canceled", "unavailable")}
    por_cliente = defaultdict(list)
    for k, p in validos.items():
        por_cliente[p["cliente"]].append((p["compra"], k))
    volvio = {"a_tiempo": [0, 0], "tarde": [0, 0]}
    for compras in por_cliente.values():
        compras.sort()
        primera_fecha, primera = compras[0]
        p = pedidos[primera]
        if p["entregado"] and p["entrega"] < datetime(2018, 3, 1):
            grupo = "tarde" if p["retraso"] > 0 else "a_tiempo"
            volvio[grupo][0] += 1
            # después de recibir el primer pedido y dentro de los 180 días siguientes a la entrega
            volvio[grupo][1] += any(p["entrega"] < f <= p["entrega"] + timedelta(days=180) for f, _ in compras)

    # 8-9. Días en la transportadora (pedidos con fecha de aprobación y de transportadora)
    def dias_transporte(tarde_o_no):
        return statistics.fmean((p["entrega"] - p["transportadora"]).total_seconds() / 86400 for p in entregados
                                if p["aprobacion"] and p["transportadora"] and (p["retraso"] > 0) == tarde_o_no)

    # 10-11. Concentración: el 5 % de vendedores con más pedidos tarde (pedido-vendedor entregado)
    por_vendedor = defaultdict(lambda: [0, 0])          # vendedor -> [pedidos, tarde]
    for (pid, vid) in limite:
        p = pedidos[pid]
        if p["entregado"] and len(vendedores_pedido[pid]) == 1:          # solo pedidos de un vendedor
            por_vendedor[vid][0] += 1
            por_vendedor[vid][1] += p["retraso"] > 0
    total_tarde = sum(v[1] for v in por_vendedor.values())
    bandas = defaultdict(lambda: [0, 0])
    for n_ped, n_tarde in por_vendedor.values():
        b = 1 if n_ped < 10 else 2 if n_ped < 50 else 3 if n_ped < 200 else 4 if n_ped < 1000 else 5
        bandas[b][0] += n_ped
        bandas[b][1] += n_tarde
    tasas_banda = [round(100 * x / n_ped, 1) for n_ped, x in bandas.values()]
    grandes = sorted(((vid, v) for vid, v in por_vendedor.items() if v[0] >= 30),
                     key=lambda kv: (-kv[1][1] / kv[1][0], -kv[1][0], kv[0]))
    peores = grandes[:math.ceil(len(grandes) * 0.10)]
    peores_ped = sum(v[0] for _, v in peores)
    peores_tarde = sum(v[1] for _, v in peores)

    # 24. Prueba z de dos proporciones (proporción combinada)
    n1, x1 = volvio["a_tiempo"]
    n2, x2 = volvio["tarde"]
    pc = (x1 + x2) / (n1 + n2)
    z = (x1 / n1 - x2 / n2) / math.sqrt(pc * (1 - pc) * (1 / n1 + 1 / n2))

    # 25-26. RFM: segmento «ticket alto que no volvió» (f = 1, m >= 4, r <= 3)
    pagado = defaultdict(float)
    for r in leer("olist_order_payments_dataset"):
        pagado[r["order_id"]] += float(r["payment_value"])
    clientes = []
    for cid, compras in por_cliente.items():
        clientes.append((cid, max(f for f, _ in compras), len({f.date() for f, _ in compras}),
                         sum(pagado.get(k, 0.0) for _, k in compras)))
    n = len(clientes)

    def ntile(ordenados):
        """Igual que NTILE(5) de SQL: los primeros n % 5 grupos llevan una fila más."""
        base, resto = divmod(n, 5)
        salida, i = {}, 0
        for grupo in range(1, 6):
            tam = base + (1 if grupo <= resto else 0)
            for c in ordenados[i:i + tam]:
                salida[c[0]] = grupo
            i += tam
        return salida
    r_q = ntile(sorted(clientes, key=lambda c: (-c[1].timestamp(), c[0])))   # 1 = más reciente
    m_q = ntile(sorted(clientes, key=lambda c: (c[3], c[0])))                # 5 = gasta más
    segmento = [c for c in clientes if c[2] == 1 and m_q[c[0]] >= 4 and (6 - r_q[c[0]]) <= 3]
    monto_total = sum(c[3] for c in clientes)

    # 33-35. Rutas estado del vendedor -> estado del cliente (pedidos entregados de un vendedor)
    estado_vendedor = {r["seller_id"]: r["seller_state"] for r in leer("olist_sellers_dataset")}

    def ruta(origen: str, destino: str) -> tuple[int, float]:
        sel = [pedidos[pid] for (pid, vid) in limite
               if pedidos[pid]["entregado"] and len(vendedores_pedido[pid]) == 1
               and estado_vendedor[vid] == origen and pedidos[pid]["estado"] == destino]
        return len(sel), round(100 * sum(x["retraso"] > 0 for x in sel) / len(sel), 1)

    # 36-40. El pico: compras de noviembre de 2017 a marzo de 2018 contra el resto
    def en_pico(p: dict) -> bool:
        return date(2017, 11, 1) <= p["compra"].date() <= date(2018, 3, 31)

    sp_rj = [pedidos[pid] for (pid, vid) in limite
             if pedidos[pid]["entregado"] and len(vendedores_pedido[pid]) == 1
             and estado_vendedor[vid] == "SP" and pedidos[pid]["estado"] == "RJ"]
    sp_rj_pico = [p["retraso"] > 0 for p in sp_rj if en_pico(p)]
    sp_rj_resto = [p["retraso"] > 0 for p in sp_rj if not en_pico(p)]

    rj = sum(p["estado"] == "RJ" for p in entregados)
    rj_tarde = sum(p["estado"] == "RJ" for p in tarde)
    calculado = {
        "pedidos_total": len(pedidos),
        "pedidos_entregados": len(entregados),
        "pedidos_tarde": len(tarde),
        "pct_tarde": round(100 * len(tarde) / len(entregados), 1),
        "dias_entrega_prom": round(statistics.fmean(p["dias_entrega"] for p in entregados), 1),
        "dias_prometidos_prom": round(statistics.fmean(p["dias_prometidos"] for p in entregados), 1),
        "pct_retrasos_vendedor_a_tiempo": round(100 * tarde_despacho_ok / tarde_un_vendedor, 1),
        "rj_pct_entregas": round(100 * rj / len(entregados), 1),
        "rj_pct_retrasos": round(100 * rj_tarde / len(tarde), 1),
        "nota_a_tiempo": round(statistics.fmean(nota[k] for k, p in pedidos.items() if p["entregado"] and k in nota and p["retraso"] <= 0), 2),
        "puntos_por_dia_1_a_6": round(-pendiente, 2),
        "nota_7_dias_o_mas": round(statistics.fmean(nota[k] for k, p in pedidos.items() if p["entregado"] and k in nota and p["retraso"] >= 7), 2),
        "flete_pct_total": round(100 * sum(flete[k] for k in con_items) / sum(precio[k] for k in con_items), 1),
        "pct_pedidos_menos_50": round(100 * len(baratos) / len(con_items), 1),
        "flete_pct_menos_50": round(100 * sum(flete[k] for k in baratos) / sum(precio[k] for k in baratos), 1),
        "pct_flete_mayor_menos_50": round(100 * sum(flete[k] >= precio[k] for k in baratos) / len(baratos), 1),
        "pct_clientes_recompran": round(100 * sum(len({f.date() for f, _ in c}) > 1 for c in por_cliente.values()) / len(por_cliente), 1),
        "recompra_primera_a_tiempo": round(100 * volvio["a_tiempo"][1] / volvio["a_tiempo"][0], 2),
        "recompra_primera_tarde": round(100 * volvio["tarde"][1] / volvio["tarde"][0], 2),
        "dias_transportadora_tarde": round(dias_transporte(True), 1),
        "dias_transportadora_a_tiempo": round(dias_transporte(False), 1),
        "tamano_pct_tarde_min": min(tasas_banda),
        "tamano_pct_tarde_max": max(tasas_banda),
        "peores10_pct_tarde": round(100 * peores_tarde / peores_ped, 1),
        "peores10_pct_retrasos": round(100 * peores_tarde / total_tarde, 1),
        "z_recompra": round(z, 2),
        "rfm_ticket_alto_pct_clientes": round(100 * len(segmento) / n, 1),
        "rfm_ticket_alto_pct_monto": round(100 * sum(c[3] for c in segmento) / monto_total, 1),
        "pct_respondio_antes_7_mas": round(100 * statistics.fmean(
            mejor[k][3] < p["entrega"] for k, p in pedidos.items() if p["entregado"] and k in mejor and p["retraso"] >= 7), 1),
        "nota_respondio_antes_1_a_6": round(statistics.fmean(
            mejor[k][1] for k, p in pedidos.items() if p["entregado"] and k in mejor and 1 <= p["retraso"] <= 6 and mejor[k][3] < p["entrega"]), 2),
        "nota_respondio_despues_1_a_6": round(statistics.fmean(
            mejor[k][1] for k, p in pedidos.items() if p["entregado"] and k in mejor and 1 <= p["retraso"] <= 6 and mejor[k][3] >= p["entrega"]), 2),
        "ruta_sp_rj_pct_tarde": ruta("SP", "RJ")[1],
        "ruta_sp_rj_pedidos": ruta("SP", "RJ")[0],
        "ruta_sp_sp_pct_tarde": ruta("SP", "SP")[1],
        "ruta_sp_rj_pct_tarde_pico": round(100 * statistics.fmean(sp_rj_pico), 1),
        "ruta_sp_rj_pct_tarde_resto": round(100 * statistics.fmean(sp_rj_resto), 1),
        "ruta_sp_rj_pct_retrasos_pico": round(100 * sum(sp_rj_pico) / (sum(sp_rj_pico) + sum(sp_rj_resto)), 1),
        "pico_pct_pedidos": round(100 * statistics.fmean(en_pico(p) for p in entregados), 1),
        "pico_pct_retrasos": round(100 * statistics.fmean(en_pico(p) for p in tarde), 1),
        "pct_retrasos_vendedor_tarde": round(100 * (tarde_un_vendedor - tarde_despacho_ok) / tarde_un_vendedor, 1),
        "puntos_por_dia_respondio_antes": round(-pendiente_antes, 2),
        "puntos_por_dia_respondio_despues": round(-pendiente_despues, 2),
        "pct_respondio_antes_dia_1": pct_antes(1),
        "pct_respondio_antes_dia_6": pct_antes(6),
        "pct_tarde_encuesta_antes": round(100 * statistics.fmean(
            mejor[k][4].date() < p["entrega"].date() for k, p in pedidos.items()
            if p["entregado"] and k in mejor and p["retraso"] > 0), 1),
        "pct_tarde_contando_mismo_dia": round(100 * sum(p["entrega"] > p["promesa"] for p in entregados) / len(entregados), 1),
    }

    with (RAIZ / "salidas" / "r_hallazgos.csv").open(encoding="utf-8") as f:
        sql = {r["clave"]: float(r["valor"]) for r in csv.DictReader(f)}
    errores = 0
    for clave, valor in calculado.items():
        ok = abs(valor - sql[clave]) < 1e-9
        errores += not ok
        print(f"{'OK ' if ok else 'MAL'} {clave:34} Python {valor:>12}   SQL {sql[clave]:>12}")
    sin_revisar = sorted(set(sql) - set(calculado))
    if sin_revisar:
        print(f"MAL faltan por recalcular: {', '.join(sin_revisar)}")
        errores += len(sin_revisar)
    print(f"\n{sum(abs(v - sql[k]) < 1e-9 for k, v in calculado.items())} de {len(sql)} cifras coinciden.")
    return 1 if errores else 0


if __name__ == "__main__":
    raise SystemExit(main())
