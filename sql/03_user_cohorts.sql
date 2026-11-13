-- 03_user_cohorts.sql
-- Retención semanal: de los usuarios que llegaron cada semana, cuántos vuelven en las semanas siguientes,
-- según el canal por el que llegaron por primera vez.
-- Guardar el resultado como data/raw/user_cohorts.csv

WITH first_touch AS (
  SELECT user_pseudo_id,
         DATE_TRUNC(PARSE_DATE('%Y%m%d', MIN(event_date)), WEEK(MONDAY)) AS cohort_week,
         ANY_VALUE(traffic_source.medium) AS first_medium
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
  GROUP BY user_pseudo_id
),
activity AS (
  SELECT DISTINCT user_pseudo_id,
         DATE_TRUNC(PARSE_DATE('%Y%m%d', event_date), WEEK(MONDAY)) AS active_week
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
)
SELECT f.cohort_week,
       f.first_medium,
       DATE_DIFF(a.active_week, f.cohort_week, WEEK) AS week_number,
       COUNT(DISTINCT a.user_pseudo_id)               AS active_users
FROM first_touch f
JOIN activity a USING (user_pseudo_id)
GROUP BY 1, 2, 3
ORDER BY 1, 2, 3;
