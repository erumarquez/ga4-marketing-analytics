-- 01_sessions_daily.sql
-- Una fila por día × canal × fuente/medio × dispositivo × país × tipo de usuario, con el embudo de compra.
-- Fuente: Google Merchandise Store (GA4, datos ofuscados), 2020-11-01 a 2021-01-31.
-- Guardar el resultado como data/raw/sessions_daily.csv

WITH events AS (
  SELECT
    PARSE_DATE('%Y%m%d', event_date) AS date,
    user_pseudo_id,
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id')     AS session_id,
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_number') AS session_number,
    (SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'source')          AS source,
    (SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'medium')          AS medium,
    (SELECT COALESCE(value.string_value, CAST(value.int_value AS STRING))
       FROM UNNEST(event_params) WHERE key = 'session_engaged')                         AS session_engaged,
    event_name,
    event_timestamp,
    ecommerce.transaction_id,
    ecommerce.purchase_revenue_in_usd,
    device.category AS device,
    geo.country     AS country
  FROM `bigquery-public-data.ga4_obfuscated_sample_ecommerce.events_*`
  WHERE _TABLE_SUFFIX BETWEEN '20201101' AND '20210131'
),
sessions AS (
  SELECT
    user_pseudo_id,
    session_id,
    MIN(date)                                                        AS date,
    -- origen de la sesión: el primer valor informado dentro de la sesión
    ARRAY_AGG(source IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS source,
    ARRAY_AGG(medium IGNORE NULLS ORDER BY event_timestamp LIMIT 1)[SAFE_OFFSET(0)] AS medium,
    ANY_VALUE(device)                                                AS device,
    ANY_VALUE(country)                                               AS country,
    MIN(session_number) = 1                                          AS is_new_user,
    MAX(session_engaged) = '1'                                       AS engaged,
    COUNTIF(event_name = 'page_view')                                AS page_views,
    COUNTIF(event_name = 'view_item') > 0                            AS viewed_item,
    COUNTIF(event_name = 'add_to_cart') > 0                          AS added_to_cart,
    COUNTIF(event_name = 'begin_checkout') > 0                       AS began_checkout,
    COUNTIF(event_name = 'add_payment_info') > 0                     AS added_payment,
    COUNTIF(event_name = 'purchase') > 0                             AS purchased,
    COUNT(DISTINCT IF(event_name = 'purchase', transaction_id, NULL)) AS transactions,
    SUM(IF(event_name = 'purchase', purchase_revenue_in_usd, 0))     AS revenue_usd
  FROM events
  WHERE session_id IS NOT NULL
  GROUP BY user_pseudo_id, session_id
),
labeled AS (
  SELECT *,
    CASE
      WHEN source IS NULL OR medium IS NULL OR source LIKE '%data deleted%' OR medium LIKE '%data deleted%' THEN 'Unassigned'
      WHEN source = '(direct)' AND medium IN ('(none)', '(not set)')                    THEN 'Direct'
      WHEN medium = 'organic'                                                            THEN 'Organic Search'
      WHEN REGEXP_CONTAINS(medium, r'^(cpc|ppc|paid.*)$')                                THEN 'Paid Search'
      WHEN medium = 'referral'                                                           THEN 'Referral'
      WHEN REGEXP_CONTAINS(medium, r'email|e-mail')                                      THEN 'Email'
      WHEN medium = 'affiliate'                                                          THEN 'Affiliates'
      WHEN REGEXP_CONTAINS(medium, r'display|banner|cpm')                                THEN 'Display'
      ELSE 'Other'
    END AS channel,
    CASE WHEN country IN ('United States', 'India', 'Canada', 'United Kingdom', 'France',
                          'Spain', 'Taiwan', 'China', 'Japan', 'Germany') THEN country ELSE 'Rest of world' END AS country_group
  FROM sessions
)
SELECT
  date, channel, source, medium, device, country_group,
  IF(is_new_user, 'New', 'Returning')    AS user_type,
  COUNT(*)                               AS sessions,
  COUNTIF(engaged)                       AS engaged_sessions,
  SUM(page_views)                        AS page_views,
  COUNTIF(viewed_item)                   AS sessions_view_item,
  COUNTIF(added_to_cart)                 AS sessions_add_to_cart,
  COUNTIF(began_checkout)                AS sessions_begin_checkout,
  COUNTIF(added_payment)                 AS sessions_add_payment,
  COUNTIF(purchased)                     AS sessions_purchase,
  SUM(transactions)                      AS transactions,
  ROUND(SUM(revenue_usd), 2)             AS revenue_usd
FROM labeled
GROUP BY date, channel, source, medium, device, country_group, user_type
ORDER BY date, sessions DESC;
