# Olist: ¿dónde se demoran las entregas?

[English version](README.en.md) · ![Pruebas](https://github.com/Dsergio909/olist-logistica-sql/actions/workflows/pruebas.yml/badge.svg)

Analicé 99.441 pedidos reales de Olist, una tienda en línea de Brasil, para responder tres preguntas de logística: dónde se demoran las entregas, cuánto pesa el flete y qué vendedores cumplen. Lo hice con SQL (DuckDB) y un tablero de Power BI de 4 páginas.

> **En 30 segundos:** el 6,8 % de las entregas llega tarde, pero en el 77,6 % de esos casos el vendedor despachó a tiempo: el problema está en el transporte. Y no es parejo: el 60,8 % de los retrasos son compras de noviembre de 2017 a marzo de 2018. Con una semana de retraso la nota baja de 4,29 a 1,73, y casi todos esos clientes responden la encuesta cuando todavía esperan el paquete. Además, casi nadie vuelve a comprar: solo el 2,2 %.

![Mapa de Brasil con el % de entregas tarde por estado, y barras con el % tarde de la ruta São Paulo → Rio de Janeiro mes por mes](capturas/00_donde_y_cuando.png)

Y esta es la página de Logística del tablero:

![Página de logística del tablero](capturas/01_logistica.png)

Ojo con el mapa del tablero: en el noreste, las letras AL, SE, PB y PE quedan junto a la burbuja vecina. La más grande es Alagoas (AL), como se ve en las barras. Me falta corregirlo en Power BI y exportarlo otra vez.

## Qué encontré

**1. La tienda promete con mucho colchón, y aun así falla.**
En promedio promete 24,4 días y entrega en 12,5. Aun así, 6.534 de los 96.470 pedidos entregados llegaron tarde: el 6,8 %. Rio de Janeiro recibe el 12,8 % de las entregas, pero se lleva el 22,9 % de los retrasos.

Pero eso no pasa todo el año. Las compras de noviembre de 2017 a marzo de 2018 son el 34,7 % de las entregas y el 60,8 % de los retrasos. Donde más se nota es en la ruta São Paulo → Rio de Janeiro: en esos cinco meses llegó tarde el 31,5 % de los pedidos, y en los demás el 4,6 %. El 79,5 % de los retrasos de esa ruta está ahí. Los datos no dicen qué lo causó. Tampoco sé si se repite cada año: en enero, febrero y marzo de 2017 no pasó.

**2. En casi 8 de cada 10 pedidos tarde, el vendedor había despachado a tiempo.**
En el 77,6 % de los pedidos que llegaron tarde, el vendedor sí entregó a tiempo a la transportadora (cuento los pedidos de un solo vendedor, que son casi todos). En el otro 22,4 % el vendedor sí despachó tarde. El tiempo se pierde en el transporte: 27,9 días en los pedidos tarde contra 8,0 en los que llegan bien. Y no depende del tamaño del vendedor: chicos o grandes, llegan tarde entre el 6,4 % y el 7,3 % de las veces. Sí hay vendedores malos. El 10 % con peor tasa, entre los que tienen 30 pedidos o más, llega tarde el 16,9 % de las veces. Pero solo se lleva el 12,7 % de los retrasos. Arreglar solo a esos vendedores no resuelve el problema.

**3. La nota se cae cuando la encuesta le llega a alguien que todavía espera su paquete.**
Si llega a tiempo, la nota promedio es 4,29 de 5. Con 7 o más días de retraso es 1,73, y el 96,2 % de esos clientes respondió la encuesta antes de que le llegara el paquete. Califican la espera, no el producto. Con 1 a 6 días de retraso se ve la diferencia: quien responde antes de recibir pone 1,65, y quien responde después pone 3,73. Ojo: 3,73 también es menos que 4,29. Entre los que ya recibieron, los pedidos tarde tienen peor nota.

Al principio me salía que cada día de retraso costaba 0,38 puntos. Pero me di cuenta de que eso mezcla a los dos grupos. Dentro de cada uno la nota casi no cambia: baja 0,06 por día entre los que esperan y 0,04 entre los que ya recibieron. Lo que cambia es cuántos responden sin haber recibido: el 2,6 % con un día de retraso y el 85,3 % con seis. Y pasa porque Olist no espera: en el 74,5 % de los pedidos tarde mandó la encuesta antes de que llegara el paquete. Lo que no puedo saber es qué nota habría puesto esa misma persona después de recibirlo.

**4. En los pedidos baratos, el flete es casi la mitad del precio.**
En todo Olist el flete es el 16,6 % del precio de los productos. Pero en los pedidos de menos de R$50, que son el 29,8 % del total, el flete es el 48,4 %. En el 10,1 % de esos pedidos el envío cuesta más que los productos. (Cuento solo pedidos entregados.)

**5. Casi nadie vuelve, y no pude probar que el retraso sea la causa.**
En todo el período, solo el 2,2 % de los clientes compró en más de un día. Al principio me salía que quien recibe tarde su primer pedido vuelve mucho menos. Pero me di cuenta de que esos clientes compraron más cerca del final de los datos, y tuvieron menos tiempo para volver. Así que medí a todos igual: 180 días desde que recibieron su primer pedido. Lo que compraron antes de recibirlo no cuenta, porque no puede ser una reacción al retraso. Así volvió el 1,85 % si llegó a tiempo y el 1,37 % si llegó tarde. La prueba z da 1,82, por debajo de 1,96: hay una señal, pero no alcanza para afirmarlo al 95 %, porque son pocos clientes con entrega tarde. Lo que sí pesa es otra cosa. El 22,7 % de los clientes compró una sola vez, por un valor alto (del 40 % que más gasta), hace más de 6 meses. No volvió, y ese grupo dejó el 41,1 % del dinero.

**Lo que yo probaría con esto:**
- Averiguar con las transportadoras qué pasó en la ruta São Paulo → Rio de Janeiro entre noviembre de 2017 y marzo de 2018. Esa ruta es la segunda con más pedidos (8.048) y en total llega tarde el 14,3 % de las veces, contra el 4,7 % de São Paulo → São Paulo. Pero fuera del pico está bien, así que no hay que cambiarla todo el año. Si fue falta de capacidad, acordarla antes del siguiente noviembre. Y mirar cada semana el % tarde de la ruta: si se dispara, prometer una fecha más larga.
- Avisarle al cliente apenas se sepa que un pedido va a llegar tarde, con la fecha nueva. Los que califican mientras esperan son los que ponen la nota más baja.
- Mandar la encuesta después de la entrega. Eso no arregla el retraso, pero así la nota mide la compra completa y no la espera.
- Buscar cómo agrupar los envíos de menos de R$50.

## El tablero

| Página | Qué responde |
|---|---|
| Logística | Dónde y cuándo llegan tarde los pedidos, y en qué etapa se va el tiempo |
| Vendedores | Si el vendedor despachó a tiempo, quiénes acumulan retrasos y por qué rutas |
| Clientes | Segmentos RFM, recompra y el flete según el valor del pedido |
| Reseñas | Qué nota ponen según los días de retraso |

| | |
|---|---|
| ![Vendedores](capturas/02_vendedores.png) | ![Clientes](capturas/03_clientes.png) |
| ![Reseñas](capturas/04_resenas.png) | Tablero completo en PDF: [tablero.pdf](tablero.pdf) |

El título de la página de Reseñas es de la primera versión. La conclusión 3 explica por qué no hablo de un costo por día. También me falta cambiarlo en Power BI.

Las medidas DAX están en [dax/medidas.md](dax/medidas.md), para leerlas sin abrir Power BI.

## De dónde salen los datos

- **Fuente:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), publicado por Olist en Kaggle. Son datos reales de 2016 a 2018, ya anonimizados por Olist: 9 archivos CSV con pedidos, clientes, vendedores, productos, pagos, reseñas y códigos postales.
- **Licencia:** [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Se puede compartir y adaptar sin fines comerciales, dando crédito a Olist y con la misma licencia. Por eso la copia de `datos/` y los resultados de `salidas/` también van bajo CC BY-NC-SA 4.0, con atribución a Olist.
- **Lo que cambié:** pasé los CSV a Parquet (de 126 MB a 22 MB, mismas filas). Quité el texto de los comentarios de las reseñas, porque el análisis no lo usa y es texto escrito por personas. Y resumí la geolocalización a un punto por código postal. `scripts/preparar_datos.py` hace todo esto desde los CSV de Kaggle.
- **Mapa:** el contorno de Brasil y sus 27 estados es de [Natural Earth](https://www.naturalearthdata.com) (escala 1:50m, dominio público). `powerbi/generar_mapa_brasil.py` lo dibuja con los mismos límites de longitud y latitud que el gráfico, para que cada burbuja caiga sobre su estado.
- **Cómo cuento "tarde":** el pedido llegó después del día prometido, comparando días de calendario. Si llegó el mismo día prometido, cuenta como a tiempo. Ojo: Olist guarda la fecha prometida a las 00:00, así que si se comparan horas, todo lo que llega ese mismo día sale como tarde y el porcentaje sube a 8,1 %. Por eso otros análisis de Olist dan esa cifra.

## Cómo está armado

```mermaid
flowchart LR
    A[Kaggle: 9 CSV de Olist] -->|scripts/preparar_datos.py| B[datos/: Parquet]
    B -->|DuckDB| C[sql/: 11 consultas]
    C --> D[salidas/: resultados en CSV]
    B -->|Power Query| E[Tablero de Power BI]
    D -->|RFM y recompra| E
    D -->|r_hallazgos| F[README: cada cifra comprobada por pytest]
```

| Pregunta | Consulta |
|---|---|
| ¿Llega cuando se prometió? ¿En qué estados falla? | `sql/02_entrega_por_estado.sql` |
| ¿Qué vendedores cumplen? ¿Se concentran los retrasos? | `sql/03_entrega_por_vendedor.sql` |
| ¿Cuánto pesa el flete frente al precio? | `sql/04_flete.sql` |
| ¿Qué pasa con la nota cuando el pedido llega tarde? | `sql/05_demora_vs_resena.sql` |
| ¿Los clientes vuelven? ¿Influye la primera entrega? | `sql/06_cohortes_recompra.sql` |
| ¿Quiénes compran seguido y cuánto (RFM)? | `sql/07_rfm.sql` |
| ¿En qué etapa se va el tiempo? ¿Qué rutas fallan? | `sql/08_rutas_y_etapas.sql` |
| ¿Cuándo se dispararon los retrasos? ¿São Paulo → Rio falla todo el año? | `sql/09_mes_a_mes.sql` |

## Qué hay en el repo

| Carpeta | Qué tiene |
|---|---|
| `sql/` | 11 consultas numeradas y comentadas: base limpia, calidad de datos, entregas por estado y por vendedor, flete, demora contra reseña, cohortes de recompra, RFM, rutas y etapas, mes a mes, y las cifras del README |
| `salidas/` | El resultado de cada consulta en CSV |
| `pruebas/` | Pruebas con pytest: totales de Kaggle, que las consultas cuadren entre sí, que el README cite las cifras exactas, que el tablero use campos y medidas que existen, y privacidad |
| `powerbi/` | El tablero como proyecto de texto (PBIP), el `.pbix` y el generador |
| `dax/medidas.md` | Las medidas DAX |
| `capturas/`, `tablero.pdf` | La gráfica de arriba (sale de `scripts/grafica_mapa.py`), y las capturas y el PDF del tablero |
| `REVISION.md` | Qué revisé, qué encontré, qué corregí y qué falta |

SQL que se usa: CTE, funciones de ventana (`RANK`, `NTILE`, `LAG`, `ROW_NUMBER`, sumas acumuladas, promedio móvil), `QUALIFY`, `FILTER`, cohortes por mes de primera compra y regresión lineal con `REGR_SLOPE`.

## Cómo correrlo

Necesitas Python 3.12 y Git.

```bash
git clone https://github.com/Dsergio909/olist-logistica-sql.git
cd olist-logistica-sql
python -m venv .venv
.venv\Scripts\activate          # en Windows. En Mac o Linux: source .venv/bin/activate
pip install -r requirements.txt
python scripts/correr_sql.py     # corre las 11 consultas y escribe salidas/
python -m pytest                 # las pruebas
```

No hace falta bajar nada de Kaggle: los datos ya están en `datos/`. Si quieres rehacerlos desde los CSV originales:

```bash
pip install kagglehub
python scripts/descargar_datos.py   # baja los 9 CSV a datos_crudos/ y cuenta las filas
python scripts/preparar_datos.py    # los pasa a Parquet en datos/
```

El dataset es público y baja sin cuenta. Si Kaggle llegara a pedir credenciales, el script explica cómo crear el token (y ese archivo nunca va al repo).

**Power BI:** abre `powerbi/OlistLogistica.pbix` (trae los datos adentro). Si prefieres el proyecto de texto, abre `powerbi/OlistLogistica.pbip`, ve a Transformar datos → Parámetros, cambia `CarpetaRepo` a la carpeta donde clonaste el repo y pulsa Actualizar.

## Cómo comprobé las cifras

- **60 pruebas con pytest**, que corren solas en GitHub Actions: totales de Kaggle, que las consultas cuadren entre sí, que `salidas/` sea lo que sale del SQL, privacidad y que el README cite exactamente las cifras de `salidas/r_hallazgos.csv` (si cambio un número a mano, la prueba falla).
- **Por otro camino:** `scripts/auditoria_independiente.py` recalcula las 46 cifras del README con Python puro desde los CSV de Kaggle, sin DuckDB. Dan iguales.
- **El tablero contra el SQL:** `scripts/comparar_tablero.py` lee el PDF de Power BI y compara 88 cifras con `salidas/`. Dan iguales.
- Lo que encontré, corregí y falta está en [REVISION.md](REVISION.md).

Para correr tú mismo las dos comprobaciones (necesitan dos paquetes más y los CSV de Kaggle):

```bash
pip install -r requirements-comprobar.txt   # kagglehub y pypdfium2
python scripts/descargar_datos.py           # baja los CSV a datos_crudos/ (la auditoría los lee)
python scripts/auditoria_independiente.py   # 46 cifras: Python puro contra el SQL
python scripts/comparar_tablero.py          # 88 cifras: el PDF del tablero contra el SQL
```

## Qué falta

- El último pedido es del 17 de octubre de 2018, pero septiembre trae solo 16 pedidos y octubre 4, casi todos cancelados. Por eso las series de tiempo van de enero de 2017 a agosto de 2018.
- No sé qué transportadora llevó cada pedido: Olist no lo publica. Por eso hablo de "la etapa de transporte" y no de una empresa.
- La recompra es tan baja que con estos datos no se puede saber si el retraso la afecta. Con más años de pedidos, o con datos de por qué no vuelven, se podría medir mejor.

## Sobre cómo lo hice

El código y el primer análisis los hizo Claude (IA) conmigo. Yo definí las preguntas, revisé las cifras y decidí qué contar. Las pruebas automáticas están para que nada de esto dependa de creerme.

## Licencia

- Código (SQL, Python y el generador del tablero): [MIT](LICENSE).
- Todo lo que lleva datos de Olist va bajo [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), con atribución a Olist, y no bajo MIT: `datos/`, `salidas/`, el archivo de Power BI `powerbi/OlistLogistica.pbix` (guarda los datos adentro), `tablero.pdf` y `capturas/`.
- Fuente: Olist, *Brazilian E-Commerce Public Dataset by Olist* (Kaggle). `datos/` y `salidas/` traen su propio aviso: [datos/LICENSE.md](datos/LICENSE.md) y [salidas/LICENSE.md](salidas/LICENSE.md).
