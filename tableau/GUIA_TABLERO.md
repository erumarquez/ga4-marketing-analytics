# Guía para armar el tablero en Tableau Public (Mac)

Los datos ya están listos en `data/processed/`. Tiempo estimado: 2 a 4 horas.

## 1. Conectar los datos
1. Abrí Tableau Public → **Conectar → Archivo de texto** → `sessions_clean.csv`.
2. Antes de seguir: **Archivo → Configuración regional del libro de trabajo → Más → Inglés (Estados Unidos)**.
   Sin esto, una Mac en español puede leer mal los decimales (punto en vez de coma).
3. Sumá los otros con **Datos → Nueva fuente de datos**: `channels.csv`, `funnel.csv`, `retention.csv`, `products.csv`.
   Cada archivo va como **fuente separada**. No los unas entre sí: se duplicarían los números.

**Control:** en `sessions_clean`, SUM(sessions) tiene que dar **360.129** y SUM(sessions_purchase) **4.848**.

## 2. Campos calculados (en sessions_clean: Análisis → Crear campo calculado)

| Nombre | Fórmula |
|---|---|
| Conversion Rate | `SUM([sessions_purchase]) / SUM([sessions])` |
| Revenue per Session | `SUM([revenue_valid]) / SUM([sessions_rev_period])` |
| Revenue per Purchase | `SUM([revenue_valid]) / SUM([purchases_rev_period])` |

Usá siempre `revenue_valid` con las columnas `_rev_period`: desde el 26/1 casi no se registraron montos.
Formato: porcentaje con 1 decimal o moneda US$.

## 3. Hojas

Arrastrá los campos a Columnas y Filas:

| Hoja | Fuente | Columnas | Filas | Detalles |
|---|---|---|---|---|
| KPIs (una hoja por número) | sessions_clean | – | – | Arrastrá cada métrica a **Texto**: sessions, sessions_purchase, revenue_valid, Conversion Rate |
| Weekly trend | sessions_clean | date (SEMANA, continua) | sessions_purchase | Línea. Sacá la primera semana, que está incompleta |
| Conversion by channel | channels | conversion_rate | channel | Barras, orden descendente. Sumá sessions a la etiqueta para que se vea el volumen |
| Sessions vs revenue share | channels | Valores de medidas (sessions_share, revenue_share) | channel, Nombres de medidas | Barras dobles: quién trae tráfico y quién trae ventas |
| New vs returning | sessions_clean | Conversion Rate | user_type | Barras |
| Funnel | funnel | SUM(sessions_in_step) | step | Barras horizontales, en el orden 1 a 6 |
| Retention | retention | week_number (dimensión) | first_medium | Color: SUM(retention). Filtrá la semana 0 y sacá `(data deleted)` |
| Top products | products | item_revenue_usd | item_name | Filtro: product_rank ≤ 10 |

## 4. Tablero
**Nuevo tablero**, tamaño fijo 1200 × 1600.
1. Título: *Google Merchandise Store: where do sales really come from?*
2. Fila de KPIs
3. Conversion by channel | Sessions vs revenue share
4. Funnel | New vs returning
5. Weekly trend (ancho completo)
6. Retention | Top products
7. Nota al pie: *Source: GA4 obfuscated sample, Nov 2020 – Jan 2021. Revenue through Jan 25; funnel from Nov 26 (tracking gaps).*

Colores: azul para los canales, gris para *Self-referral*, *Unassigned* y *Other*.
Si agregás un filtro de `device` o `user_type`, aplicalo solo a las hojas de `sessions_clean` y `funnel`.

## 5. Publicar
**Archivo → Guardar en Tableau Public**. Queda visible para cualquiera. Copiá el link para el portfolio.
