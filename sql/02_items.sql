-- 02_items.sql
-- Rendimiento por producto: vistas, agregados al carrito, unidades compradas e ingresos.
-- Guardar el resultado como data/raw/items.csv

SELECT
  item.item_category                                           AS item_category,
  item.item_name                                               AS item_name,
  COUNTIF(event_name = 'view_item')                            AS item_views,
  COUNTIF(event_name = 'add_to_cart')                          AS add_to_carts,
  SUM(IF(event_name = 'purchase', item.quantity, 0))           AS units_purchased,
  ROUND(SUM(IF(event_name = 'purchase', item.item_revenue_in_usd, 0)), 2) AS item_revenue_usd
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`,
     UNNEST(items) AS item
WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
  AND event_name IN ('view_item', 'add_to_cart', 'purchase')
  AND item.item_name IS NOT NULL
GROUP BY item_category, item_name
HAVING item_views > 0
ORDER BY item_revenue_usd DESC;
