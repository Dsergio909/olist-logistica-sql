-- =============================================================================
-- 09_mes_a_mes.sql · ¿Cuándo se dispararon los retrasos?
-- De enero de 2017 a agosto de 2018 (los meses con datos completos).
-- Técnica: LAG para comparar con el mes anterior y promedio móvil de 3 meses.
-- Resultados:
--   r_mes_a_mes      todo Olist, mes por mes.
--   r_ruta_sp_rj     la ruta São Paulo -> Rio de Janeiro, mes por mes.
--   r_pico_retrasos  las compras de noviembre de 2017 a marzo de 2018 contra el
--                    resto, en esa ruta, en São Paulo -> São Paulo y en todo Olist.
-- =============================================================================

create or replace table r_mes_a_mes as
with mensual as (
    select mes_compra                                        as mes,
           count(*)                                          as pedidos,
           count(*) filter (where entregado)                 as entregados,
           count(*) filter (where entregado and dias_retraso > 0) as tarde,
           avg(dias_entrega) filter (where entregado)        as dias_entrega_prom
    from pedidos
    where mes_compra between date '2017-01-01' and date '2018-08-01'
    group by 1
),
notas as (
    -- Solo pedidos entregados, igual que en 05 y en el tablero.
    select p.mes_compra as mes, avg(r.nota) as nota_prom
    from pedidos p join resenas r using (pedido_id)
    where p.entregado
    group by 1
)
select m.mes,
       m.pedidos,
       m.pedidos - lag(m.pedidos) over (order by m.mes)               as cambio_pedidos,
       round(100.0 * m.tarde / m.entregados, 1)                       as pct_tarde,
       -- Ponderado: tarde de los 3 meses / entregados de los 3 meses (no el promedio
       -- de tres porcentajes, que le daría el mismo peso a un mes chico que a uno grande).
       case when count(*) over (order by m.mes rows between 2 preceding and current row) = 3 then
       round(100.0 * sum(m.tarde) over (order by m.mes rows between 2 preceding and current row)
             / sum(m.entregados) over (order by m.mes rows between 2 preceding and current row), 1)
       end                                                            as pct_tarde_movil_3m,   -- vacío si no hay 3 meses
       round(m.dias_entrega_prom, 1)                                  as dias_entrega_prom,
       round(n.nota_prom, 2)                                          as nota_prom
from mensual m
left join notas n using (mes)
order by m.mes;

-- ¿São Paulo -> Rio de Janeiro llega tarde siempre o fue un pico?
-- Igual que en 08: pedidos entregados de un solo vendedor (rutas_base).
create or replace table r_ruta_sp_rj as
select p.mes_compra                                               as mes,
       count(*)                                                   as pedidos,
       count(*) filter (where b.tarde)                            as pedidos_tarde,
       round(100.0 * count(*) filter (where b.tarde) / count(*), 1) as pct_tarde
from rutas_base b
join pedidos p using (pedido_id)
where b.vendedor_estado = 'SP' and b.cliente_estado = 'RJ'
  and p.mes_compra between date '2017-01-01' and date '2018-08-01'
group by 1
order by 1;

-- Aquí van todas las compras, sin recortar meses, para que las dos partes sumen
-- los mismos pedidos de r_rutas (SP -> RJ: 8.048).
create or replace table r_pico_retrasos as
with casos as (
    select b.vendedor_estado || ' -> ' || b.cliente_estado as ruta, p.mes_compra, b.tarde
    from rutas_base b
    join pedidos p using (pedido_id)
    where b.vendedor_estado = 'SP' and b.cliente_estado in ('RJ', 'SP')
    union all
    select 'Todo Olist', mes_compra, dias_retraso > 0
    from pedidos
    where entregado
)
select ruta,
       case when mes_compra between date '2017-11-01' and date '2018-03-01'
            then 'Pico: nov-2017 a mar-2018' else 'Resto de los meses' end   as periodo,
       count(*)                                                             as pedidos,
       count(*) filter (where tarde)                                        as pedidos_tarde,
       round(100.0 * count(*) filter (where tarde) / count(*), 1)           as pct_tarde,
       round(100.0 * count(*) / sum(count(*)) over (partition by ruta), 1)  as pct_de_los_pedidos,
       round(100.0 * count(*) filter (where tarde)
             / sum(count(*) filter (where tarde)) over (partition by ruta), 1) as pct_de_los_retrasos
from casos
group by 1, 2
order by 1, 2;
