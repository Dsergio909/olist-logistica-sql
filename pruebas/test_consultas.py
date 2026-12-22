"""Las consultas cuadran entre sí y con la base."""
from __future__ import annotations

import pytest


def test_por_estado_suma_lo_mismo_que_la_base(uno):
    assert uno("select count(*) from r_entrega_por_estado") == 27
    assert uno("select sum(pedidos_entregados) from r_entrega_por_estado") == \
        uno("select count(*) from pedidos where entregado")
    assert uno("select sum(pedidos_tarde) from r_entrega_por_estado") == \
        uno("select count(*) from pedidos where entregado and dias_retraso > 0")
    assert uno("select round(sum(pct_de_todos_los_retrasos)) from r_entrega_por_estado") == 100


def test_porcentajes_entre_0_y_100(con):
    columnas = con.execute("""
        select table_name, column_name from information_schema.columns
        where table_name like 'r\\_%' escape '\\' and column_name like 'pct\\_%' escape '\\'
    """).fetchall()
    assert columnas, "No encontré columnas de porcentaje"
    for tabla, col in columnas:
        fuera = con.execute(f"select count(*) from {tabla} where {col} < 0 or {col} > 100").fetchone()[0]
        assert fuera == 0, f"{tabla}.{col} tiene porcentajes fuera de 0-100"


def test_nota_por_dia_cubre_todas_las_entregas_con_resena(uno):
    assert uno("select sum(pedidos) from r_nota_por_dia_retraso") == \
        uno("select count(*) from pedidos join resenas using (pedido_id) where entregado")
    assert uno("select sum(pedidos) from r_pendiente_nota") == \
        uno("select sum(pedidos) from r_nota_por_dia_retraso")


def test_la_nota_baja_con_el_retraso(uno):
    a_tiempo = uno("select nota_prom from r_pendiente_nota where tramo like '1.%'")
    poco = uno("select nota_prom from r_pendiente_nota where tramo like '2.%'")
    mucho = uno("select nota_prom from r_pendiente_nota where tramo like '3.%'")
    assert a_tiempo > poco > mucho


def test_la_nota_casi_no_cambia_por_dia_dentro_de_cada_grupo(con, uno):
    """La caída por día es sobre todo mezcla: cambia cuántos responden antes de recibir, no la nota de cada grupo."""
    juntos, antes, despues = con.execute("""
        select puntos_por_dia, puntos_por_dia_si_respondio_antes, puntos_por_dia_si_respondio_despues
        from r_pendiente_nota where tramo like '2.%'""").fetchone()
    assert juntos < -0.3
    assert -0.1 < antes < 0 and -0.1 < despues < 0
    # La tabla por día cubre el tramo completo, y cada día hay más gente que responde sin haber recibido.
    assert uno("select sum(pedidos) from r_nota_segun_respuesta") == \
        uno("select pedidos from r_pendiente_nota where tramo like '2.%'")
    pct = [p for (p,) in con.execute(
        "select pct_respondio_antes_de_recibir from r_nota_segun_respuesta order by dias_retraso").fetchall()]
    assert len(pct) == 6 and pct == sorted(pct)


def test_vendedores_y_concentracion(uno):
    assert uno("select min(pedidos_entregados) from r_vendedores") >= 30
    assert uno("select count(distinct cuartil_retraso) from r_vendedores") == 4
    # La concentración crece con el corte y no pasa del 100 %.
    assert uno("""select bool_and(pct_de_los_retrasos >= anterior) from (
                    select pct_de_los_retrasos,
                           lag(pct_de_los_retrasos, 1, 0) over (order by pct_vendedores) as anterior
                    from r_concentracion_retrasos)""")
    # r_despacho: pedidos tarde de un solo vendedor con fecha de transportadora.
    assert uno("select sum(pedidos_tarde) from r_despacho") == uno("""
        select count(*) from vendedor_pedidos vp join pedido_valor v using (pedido_id)
        where v.vendedores = 1 and vp.tarde and vp.despacho_tarde is not null""")


def test_etapas_suman_el_total(uno):
    # aprobar + despachar + transportar = total (con 0,2 días de margen por redondeo).
    assert uno("""select max(abs(dias_aprobar_pago + dias_vendedor_despacha + dias_transportadora - dias_total))
                  from r_etapas""") <= 0.2


def test_flete_por_rango_cubre_los_pedidos_entregados(uno):
    assert uno("select sum(pedidos) from r_flete_por_rango_precio") == \
        uno("select count(*) from pedido_valor join pedidos using (pedido_id) where entregado")
    assert uno("select round(sum(pct_pedidos)) from r_flete_por_rango_precio") == 100


def test_cohortes(uno):
    # Solo compras de otro día: ningún mes llega ni cerca del 100 %, y el mes 0 sí tiene recompras.
    assert uno("select max(pct_volvieron) from r_cohortes") < 5
    assert uno("select sum(clientes_que_volvieron) from r_cohortes where mes_desde_primera = 0") > 0
    assert uno("select max(cohorte + to_months(mes_desde_primera))::date from r_cohortes") <= __import__("datetime").date(2018, 8, 1)
    assert uno("select count(distinct cohorte) from r_cohortes") == 20


def test_rfm(uno):
    assert uno("select count(*) from rfm_clientes") == uno("select count(distinct cliente_id) from compras_validas")
    assert uno("select sum(clientes) from r_rfm_segmentos") == uno("select count(*) from rfm_clientes")
    assert uno("select round(sum(pct_clientes)) from r_rfm_segmentos") == 100
    assert uno("select count(*) from rfm_clientes where r not between 1 and 5 or m not between 1 and 5") == 0


def test_recompra_misma_ventana_para_todos(con, uno):
    """Cada cliente se mide 180 días después de recibir su primer pedido: todos lo recibieron antes
    de marzo de 2018, y la última compra de los datos queda después de esos 180 días."""
    assert uno("select max(fecha_entrega_cliente) from primera_compra where entregado and fecha_entrega_cliente < '2018-03-01'")         + __import__("datetime").timedelta(days=180) <= uno("select max(fecha_compra) from compras_validas")
    # La z se recalcula aquí con las cuentas del CSV (proporción combinada).
    (n1, x1), (n2, x2) = con.execute("select clientes, volvieron from r_recompra_primera_entrega order by grupo").fetchall()
    p = (x1 + x2) / (n1 + n2)
    z = (x1 / n1 - x2 / n2) / (p * (1 - p) * (1 / n1 + 1 / n2)) ** 0.5
    assert round(z, 2) == uno("select max(z_diferencia) from r_recompra_primera_entrega")


def test_mes_a_mes(uno):
    assert uno("select count(*) from r_mes_a_mes") == 20
    assert uno("select count(*) from r_mes_a_mes where cambio_pedidos is null") == 1


def test_sp_rj_es_un_pico_y_no_todo_el_año(con, uno):
    # Las dos partes suman la ruta completa de r_rutas y todos los pedidos entregados.
    assert uno("select sum(pedidos) from r_pico_retrasos where ruta = 'SP -> RJ'") == \
        uno("select pedidos from r_rutas where ruta = 'SP -> RJ'")
    assert con.execute("select sum(pedidos), sum(pedidos_tarde) from r_pico_retrasos where ruta = 'Todo Olist'").fetchone() == \
        con.execute("select count(*), count(*) filter (where dias_retraso > 0) from pedidos where entregado").fetchone()
    # El mes a mes cuenta los mismos pedidos del pico.
    assert uno("select sum(pedidos) from r_ruta_sp_rj where mes between '2017-11-01' and '2018-03-01'") == \
        uno("select pedidos from r_pico_retrasos where ruta = 'SP -> RJ' and periodo like 'Pico%'")
    # Los 5 meses del pico son los 5 peores de la ruta: por eso el corte va ahí.
    peores = {str(m) for (m,) in con.execute("select mes from r_ruta_sp_rj order by pct_tarde desc limit 5").fetchall()}
    assert peores == {"2017-11-01", "2017-12-01", "2018-01-01", "2018-02-01", "2018-03-01"}


@pytest.mark.parametrize("clave", ["pct_tarde", "flete_pct_total", "nota_a_tiempo"])
def test_hallazgos_no_vacios(hallazgos, clave):
    assert hallazgos[clave][0] is not None
