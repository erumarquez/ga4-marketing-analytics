# Cómo obtener los datos de BigQuery (gratis, sin tarjeta)

Los datos son de la tienda online oficial de Google (Google Merchandise Store), exportados de
Google Analytics 4 y publicados por Google en BigQuery. Período: 1/11/2020 al 31/1/2021.

## 1. Activar BigQuery (una sola vez)
1. Entrá a https://console.cloud.google.com/bigquery con tu cuenta de Google.
2. Si te pide crear un proyecto, creá uno, por ejemplo `portfolio-ga4`.
3. Usá el **modo sandbox**: es gratis y no pide tarjeta. Incluye 1 TB de consultas por mes, y estas cuatro consultas usan mucho menos.

## 2. Correr las consultas
Para cada archivo de la carpeta `sql/`: abrí una pestaña nueva (**+** → Consulta en SQL), pegá el contenido y tocá **Ejecutar**.
Arriba a la derecha BigQuery muestra cuánto va a procesar antes de correr.

| Archivo | Para qué | Guardar como |
|---|---|---|
| `00_check.sql` | Prueba rápida de que funciona. No hace falta guardarla | – |
| `01_sessions_daily.sql` | Sesiones, canales y embudo de compra | `sessions_daily.csv` |
| `02_items.sql` | Productos | `items.csv` |
| `03_user_cohorts.sql` | Retención de usuarios | `user_cohorts.csv` |

## 3. Descargar los resultados
En los resultados: **Guardar resultados → CSV (archivo local)**.
Si el archivo supera 10 MB, BigQuery no deja descargarlo directo: elegí **CSV (Google Drive)** y bajalo desde Drive.

Guardá los tres archivos en la carpeta `data/raw/` de este proyecto, o en Descargas, y avisame.
