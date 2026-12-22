# Olist: where do deliveries get delayed?

[Versión en español](README.md) · ![Tests](https://github.com/Dsergio909/olist-logistica-sql/actions/workflows/pruebas.yml/badge.svg)

I analyzed 99,441 real orders from Olist, a Brazilian online marketplace, to answer three logistics questions: where deliveries get delayed, how much shipping weighs on the price, and which sellers deliver on time. I used SQL (DuckDB) and a 4-page Power BI dashboard.

> **In 30 seconds:** 6.8% of deliveries arrive late, but in 77.6% of those cases the seller shipped on time: the problem is transport. And the delays are not spread evenly: 60.8% of them are purchases made from November 2017 to March 2018. With a week of delay the review score drops from 4.29 to 1.73, and almost all of those customers answer the survey while still waiting for the package. Also, almost nobody buys again: 2.2%.

![Map of Brazil with the % of late deliveries by state, and bars with the % late on the São Paulo → Rio de Janeiro route month by month](capturas/00_donde_y_cuando_en.png)

And this is the Logistics page of the dashboard:

![Logistics page of the dashboard](capturas/01_logistica.png)

A note on the dashboard map: in the northeast, the labels AL, SE, PB and PE sit next to the neighboring bubble. The largest one is Alagoas (AL), as the bars show. I still have to fix it in Power BI and export it again.

## What I found

**1. The store promises with a big buffer, and it still misses.**
On average it promises 24.4 days and delivers in 12.5. Even so, 6,534 of the 96,470 delivered orders arrived late: 6.8%. Rio de Janeiro gets 12.8% of the deliveries but 22.9% of the delays.

But that does not happen all year. Purchases from November 2017 to March 2018 are 34.7% of the deliveries and 60.8% of the delays. It shows the most on the São Paulo → Rio de Janeiro route: in those five months 31.5% of the orders arrived late, and in the other months 4.6%. That is where 79.5% of the route's delays are. The data does not say what caused it. I also don't know if it repeats every year: it did not happen in January, February and March 2017.

**2. In almost 8 out of 10 late orders, the seller had shipped on time.**
In 77.6% of the late orders, the seller handed the package to the carrier on time (counting single-seller orders, which are almost all of them). In the other 22.4% the seller did ship late. The time is lost in transport: 27.9 days for late orders against 8.0 for on-time ones. And it does not depend on seller size: small or large, sellers arrive late between 6.4% and 7.3% of the time. There are bad sellers. The worst 10% by late rate, among those with 30+ orders, are late 16.9% of the time. But they account for only 12.7% of all delays. Fixing only those sellers does not fix the problem.

**3. The review score drops when the survey reaches someone who is still waiting for the package.**
On time, the average score is 4.29 out of 5. With 7 or more days of delay it is 1.73, and 96.2% of those customers answered the survey before the package arrived. They rate the wait, not the product. With 1 to 6 days of delay you can see the difference: those who answer before receiving give 1.65, and those who answer after give 3.73. Note that 3.73 is also below 4.29: among customers who already had the package, late orders still score lower.

At first it looked like each day of delay cost 0.38 points. But then I noticed that this mixes the two groups. Within each one the score barely changes: it drops 0.06 per day among those still waiting and 0.04 among those who already received it. What changes is how many answer without having received it: 2.6% with one day of delay and 85.3% with six. And it happens because Olist does not wait: in 74.5% of the late orders it sent the survey before the package arrived. What I can't know is what score that same person would have given after receiving it.

**4. On cheap orders, shipping is almost half the price.**
Across Olist, shipping is 16.6% of the product price. But on orders under R$50, which are 29.8% of all orders, shipping is 48.4%. In 10.1% of those orders shipping costs more than what was bought. (Delivered orders only.)

**5. Almost nobody comes back, and I could not prove the delay is the cause.**
Over the whole period, only 2.2% of customers bought on more than one day. At first I found that customers whose first order arrived late come back much less. But then I noticed they bought closer to the end of the data, and had less time to return. So I measured everyone the same way: 180 days from when they received their first order. Anything bought before receiving it does not count, because it cannot be a reaction to the delay. Measured like that, 1.85% came back if it arrived on time and 1.37% if it was late. The z-test gives 1.82, below 1.96: there is a signal, but not enough to claim it at 95%, because few customers had a late delivery. What does matter is something else. 22.7% of customers bought once, a high-value order (top 40% by spend), more than 6 months ago. They never returned, and that group left 41.1% of the money.

**What I would test with this:**
- Find out from the carriers what happened on the São Paulo → Rio de Janeiro route between November 2017 and March 2018. That route is second by orders (8,048) and overall it arrives late 14.3% of the time, against 4.7% for São Paulo → São Paulo. But outside the peak it is fine, so there is no need to change it all year. If it was a lack of capacity, agree on more before the next November. And check the route's late rate every week: if it spikes, promise a longer date.
- Warn the customer as soon as an order is going to be late, with the new date. Those who rate while waiting give the lowest scores.
- Send the survey after the delivery. That does not fix the delay, but then the score measures the whole purchase and not the wait.
- Look for ways to group shipments under R$50.

## The dashboard

| Page | What it answers |
|---|---|
| Logística (Logistics) | Where and when orders arrive late, and which stage takes the time |
| Vendedores (Sellers) | Whether the seller shipped on time, who piles up delays and on which routes |
| Clientes (Customers) | RFM segments, repeat purchases and shipping by order value |
| Reseñas (Reviews) | What score customers give by days of delay |

The dashboard labels are in Spanish. Screenshots: [sellers](capturas/02_vendedores.png), [customers](capturas/03_clientes.png), [reviews](capturas/04_resenas.png). Full dashboard as PDF: [tablero.pdf](tablero.pdf). DAX measures: [dax/medidas.md](dax/medidas.md).

The title of the reviews page ("How much does each day of delay cost the score?") is from the first version. Finding 3 explains why I no longer talk about a cost per day. I still have to change it in Power BI too.

## Where the data comes from

- **Source:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), published by Olist on Kaggle. Real data from 2016 to 2018, already anonymized by Olist: 9 CSV files with orders, customers, sellers, products, payments, reviews and zip codes.
- **License:** [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). It can be shared and adapted for non-commercial use, crediting Olist and under the same license. That is why the copy in `datos/` and the results in `salidas/` are also CC BY-NC-SA 4.0, attributed to Olist.
- **What I changed:** I converted the CSVs to Parquet (126 MB down to 22 MB, same rows). I removed the review comment text, because the analysis does not use it and it is text written by people. And I reduced geolocation to one point per zip code. `scripts/preparar_datos.py` does all of this from the Kaggle CSVs.
- **Map:** the outline of Brazil and its 27 states comes from [Natural Earth](https://www.naturalearthdata.com) (1:50m scale, public domain). `powerbi/generar_mapa_brasil.py` draws it with the same longitude and latitude limits as the chart, so each bubble lands on its state.
- **How I count "late":** the order arrived after the promised day, comparing calendar days. Arriving on the promised day counts as on time. Note: Olist stores the promised date at 00:00, so if you compare timestamps, everything delivered on that same day shows up as late and the rate goes up to 8.1%. That is why other Olist analyses report that number.

## How it fits together

```mermaid
flowchart LR
    A[Kaggle: 9 Olist CSVs] -->|scripts/preparar_datos.py| B[datos/: Parquet]
    B -->|DuckDB| C[sql/: 11 queries]
    C --> D[salidas/: CSV results]
    B -->|Power Query| E[Power BI dashboard]
    D -->|RFM and repeat purchase| E
    D -->|r_hallazgos| F[README: every number checked by pytest]
```

| Question | Query |
|---|---|
| Does it arrive when promised? In which states does it fail? | `sql/02_entrega_por_estado.sql` |
| Which sellers deliver? Are delays concentrated? | `sql/03_entrega_por_vendedor.sql` |
| How much does shipping weigh against price? | `sql/04_flete.sql` |
| What happens to the score when the order is late? | `sql/05_demora_vs_resena.sql` |
| Do customers come back? Does the first delivery matter? | `sql/06_cohortes_recompra.sql` |
| Who buys often and how much (RFM)? | `sql/07_rfm.sql` |
| Which stage takes the time? Which routes fail? | `sql/08_rutas_y_etapas.sql` |
| When did delays spike? Does São Paulo → Rio fail all year? | `sql/09_mes_a_mes.sql` |

## What is in the repo

| Folder | Contents |
|---|---|
| `sql/` | 11 numbered, commented queries: clean base, data quality, deliveries by state and by seller, shipping, delay vs review, repeat-purchase cohorts, RFM, routes and stages, month by month, and the README numbers |
| `salidas/` | The result of each query as CSV |
| `pruebas/` | pytest tests: Kaggle totals, queries that reconcile with each other, README numbers that match the data, dashboard fields and measures that exist, and privacy |
| `powerbi/` | The dashboard as a text project (PBIP), the `.pbix` and its generator |
| `dax/medidas.md` | The DAX measures |
| `capturas/`, `tablero.pdf` | The chart at the top (made by `scripts/grafica_mapa.py`), and the screenshots and PDF of the dashboard |
| `REVISION.md` | What I reviewed, found and fixed, and what is still missing (in Spanish) |

SQL used: CTEs, window functions (`RANK`, `NTILE`, `LAG`, `ROW_NUMBER`, running totals, moving average), `QUALIFY`, `FILTER`, cohorts by first-purchase month and linear regression with `REGR_SLOPE`.

## How to run it

You need Python 3.12 and Git.

```bash
git clone https://github.com/Dsergio909/olist-logistica-sql.git
cd olist-logistica-sql
python -m venv .venv
.venv\Scripts\activate          # on Windows. On Mac or Linux: source .venv/bin/activate
pip install -r requirements.txt
python scripts/correr_sql.py     # runs the 11 queries and writes salidas/
python -m pytest                 # the tests
```

No Kaggle download needed: the data is already in `datos/`. To rebuild it from the original CSVs:

```bash
pip install kagglehub
python scripts/descargar_datos.py   # downloads the 9 CSVs to datos_crudos/ and counts rows
python scripts/preparar_datos.py    # converts them to Parquet in datos/
```

The dataset is public and downloads without an account. If Kaggle ever asks for credentials, the script explains how to create the token (that file never goes into the repo).

**Power BI:** open `powerbi/OlistLogistica.pbix` (data included). For the text project, open `powerbi/OlistLogistica.pbip`, go to Transform data → Parameters, set `CarpetaRepo` to the folder where you cloned the repo and click Refresh.

## How I checked the numbers

- **60 pytest tests**, run automatically on GitHub Actions: Kaggle totals, queries that reconcile with each other, `salidas/` matching what the SQL produces, privacy, and the README quoting exactly the numbers in `salidas/r_hallazgos.csv` (if I edit a number by hand, the test fails).
- **A second route:** `scripts/auditoria_independiente.py` recomputes all 46 README numbers with plain Python from the Kaggle CSVs, without DuckDB. They match.
- **Dashboard vs SQL:** `scripts/comparar_tablero.py` reads the Power BI PDF and compares 88 numbers with `salidas/`. They match.
- What I found, what I fixed and what is missing is in [REVISION.md](REVISION.md) (in Spanish).

To run both checks yourself (they need two more packages and the Kaggle CSVs):

```bash
pip install -r requirements-comprobar.txt   # kagglehub and pypdfium2
python scripts/descargar_datos.py           # downloads the CSVs to datos_crudos/ (the audit reads them)
python scripts/auditoria_independiente.py   # 46 numbers: plain Python vs SQL
python scripts/comparar_tablero.py          # 88 numbers: the dashboard PDF vs SQL
```

## Limits

- The last order is from 17 October 2018, but September has only 16 orders and October 4, almost all cancelled. That is why the time series go from January 2017 to August 2018.
- I do not know which carrier handled each order: Olist does not publish it. That is why I talk about "the transport stage" and not a company.
- Repeat purchases are so rare that this data cannot tell whether delays affect them. More years of orders, or data on why customers do not return, would measure it better.

## How I built it

The code and the first analysis were done by Claude (AI) together with me. I defined the questions, reviewed the numbers and decided what to tell. The automated tests are there so none of this depends on taking my word for it.

## License

- Code (SQL, Python and the dashboard generator): [MIT](LICENSE).
- Everything that contains Olist data is under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/), attributed to Olist, and not under MIT: `datos/`, `salidas/`, the Power BI file `powerbi/OlistLogistica.pbix` (it stores the data inside), `tablero.pdf` and `capturas/`.
- Source: Olist, *Brazilian E-Commerce Public Dataset by Olist* (Kaggle). `datos/` and `salidas/` have their own notice: [datos/LICENSE.md](datos/LICENSE.md) and [salidas/LICENSE.md](salidas/LICENSE.md).
