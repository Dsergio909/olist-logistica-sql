# olist-logistica-sql

Análisis de logística con datos públicos de Olist (Brasil): SQL en DuckDB, tablero de Power BI y pruebas con pytest.

## Cómo se corre
- `python scripts/correr_sql.py` corre las consultas de `sql/` en orden y escribe `salidas/`.
- `python -m pytest` corre las pruebas.
- Para rehacer los datos desde Kaggle: `python scripts/descargar_datos.py` y después `python scripts/preparar_datos.py`.

## Cómo se comprueba
- Las cifras de los dos README salen de `salidas/r_hallazgos.csv` (`sql/10_hallazgos.sql`). Si cambia el SQL, se corre de nuevo y se actualizan los dos README: `pytest` falla si una cifra no coincide.
- `python scripts/auditoria_independiente.py` recalcula las cifras con Python puro, desde los CSV de Kaggle.
- `python scripts/comparar_tablero.py` compara el PDF del tablero con `salidas/`.
- `salidas/` se genera con la versión de DuckDB de `requirements.txt`. Con otra versión cambian algunos redondeos.

## Qué no tocar
- `powerbi/OlistLogistica.*` y `dax/medidas.md` no se editan a mano: los escribe `powerbi/generar_pbip.py`.
- `datos/` tiene los Parquet de Olist (CC BY-NC-SA 4.0, con atribución). `datos_crudos/` no se sube.
- Nada de rutas con usuario, correos, claves ni teléfonos (lo revisa `pruebas/test_privacidad.py`).
