# Revisión

Qué revisé en este proyecto, qué encontré, qué corregí y qué falta. Todo es de 2026: la mayor parte, del 4 de noviembre, y otra pasada el 22 de diciembre.

## Qué revisé

- **Las cifras, por dos caminos.** El SQL las calcula con DuckDB y `scripts/auditoria_independiente.py` las vuelve a sacar con Python puro. Dan 46 de 46 iguales. La última vez el script leyó los datos de `datos/` pasados a CSV, no una descarga nueva de Kaggle.
- **El tablero contra el SQL.** `scripts/comparar_tablero.py` lee el PDF de Power BI. Dan 88 de 88 iguales.
- **Las pruebas.** Corren solas en GitHub en cada cambio. También cambié a propósito una cifra del README y un resultado guardado, para ver si avisaban. Avisaron.
- **Que corra en otra parte.** Cloné el repo en una carpeta vacía y seguí el README. `salidas/` salió idéntico.
- **Las conclusiones, con una segunda opinión.** Antigravity (Gemini) buscó errores en el SQL, en las medidas DAX y en el README. Comprobé cada cosa contra los datos antes de aceptarla.

Esa auditoría de cálculos la repetí hasta que una vuelta salió limpia:

| Vuelta | Corregido | Descartado con prueba | Cifras del README que cambiaron |
|---|---|---|---|
| 1 | 11 | 3 | 11 |
| 2 | 17 | 5 | 8 |
| 3 | 3 | 1 | 0 |
| 4 | 0 | 0 | 0 |

## Lo que encontré y corregí

Estos son los errores que cambiaban una conclusión o una cifra importante.

| Qué decía | Qué estaba mal | Cómo quedó |
|---|---|---|
| Quien recibe tarde vuelve menos, y «no es casualidad» | Esos clientes compraron más cerca del final de los datos y tuvieron menos tiempo para volver. Además contaba compras hechas antes de recibir el pedido | Mido a todos igual, 180 días desde la entrega: 1,85 % contra 1,37 %. La prueba z baja de 2,91 a 1,82 y no alcanza para afirmarlo |
| El 3,0 % de los clientes vuelve | Contaba compras del mismo día. En 281 casos eran «dos pedidos» en el mismo segundo: una sola compra partida | Volver es comprar otro día: 2,2 % |
| El 99,7 % de los clientes con 7 días o más de retraso respondió la encuesta antes de recibir | Usaba la fecha en que Olist mandó la encuesta, no la de la respuesta | 96,2 % |
| El vendedor despachó a tiempo en el 72,2 % de los pedidos tarde | Comparaba horas: entregar el último día por la tarde contaba como tarde | Comparo días: 77,6 % |
| Promete 23,7 días y entrega en 12,6 | La fecha prometida viene a las 00:00 y restaba horas | En días de calendario: 24,4 y 12,5 |
| Los retrasos se concentran en los vendedores grandes | Ordenar por cantidad siempre pone arriba a los que más venden | Lo mido por tasa: entre 6,4 % y 7,3 %, sin importar el tamaño |
| Cada día de retraso cuesta 0,38 puntos de nota | Mezclaba a quien respondió antes de recibir con quien respondió después | Dentro de cada grupo baja 0,06 y 0,04 por día. Lo que cambia es cuántos responden sin haber recibido |
| Hay que revisar la ruta São Paulo → Rio de Janeiro, como si fallara siempre | El 79,5 % de sus retrasos son compras de noviembre de 2017 a marzo de 2018 | El README cuenta el pico. Y como no sé si se repite cada año, lo primero es averiguar qué pasó |
| Casi nunca es culpa del vendedor | En el 22,4 % de los pedidos tarde sí despachó tarde | «En casi 8 de cada 10 pedidos tarde, el vendedor había despachado a tiempo» |

También hay una diferencia que no es un error. Otros análisis de Olist dicen que llega tarde el 8,1 % y yo digo 6,8 %. Ellos comparan horas, y así un pedido que llega el mismo día prometido cuenta como tarde. Yo comparo días.

## Qué falta

El tablero hay que corregirlo en Power BI y exportarlo otra vez. Sus cifras están bien, pero dos cosas se leen mal:

- **El mapa de la página de Logística.** En el noreste, las letras de Alagoas (AL), Sergipe (SE), Paraíba (PB) y Pernambuco (PE) quedan junto a la burbuja vecina y parecen cruzadas. Las burbujas sí están en su sitio. Por eso el README empieza con otra gráfica (`scripts/grafica_mapa.py`), donde cada nombre lleva una línea hasta su estado.
- **El título de la página de Reseñas.** Sigue siendo «¿Cuánto cuesta cada día de retraso en la nota?», y la conclusión 3 explica por qué ya no hablo de un costo por día.

Y hay cosas que estos datos no pueden decir: qué causó el pico de retrasos, si se repite cada año, y qué nota habría puesto la misma persona después de recibir su paquete.
