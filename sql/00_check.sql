-- 00_check.sql · Prueba rápida (procesa poco): confirma que el dataset responde y muestra los eventos de un día.
SELECT event_name, COUNT(*) AS events, COUNT(DISTINCT user_pseudo_id) AS users
FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_20201201`
GROUP BY event_name
ORDER BY events DESC;
