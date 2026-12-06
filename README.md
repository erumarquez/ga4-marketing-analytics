# Where do sales really come from? GA4 Marketing Analytics

Acquisition, conversion funnel and retention analysis of the **Google Merchandise Store**, using Google's public
GA4 export in BigQuery (360,129 sessions, Nov 1 2020 – Jan 31 2021).

**Stack:** BigQuery SQL (nested GA4 events) · Python (pandas) · Tableau Public

**[View the interactive dashboard on Tableau Public](https://public.tableau.com/app/profile/erika.marquez8326/viz/GA4MarketingAnalytics_17964413196180/GA4Dashboard)**

[![GA4 dashboard](reports/figures/dashboard.png)](https://public.tableau.com/app/profile/erika.marquez8326/viz/GA4MarketingAnalytics_17964413196180/GA4Dashboard)

## Key findings

1. **A third of revenue is credited to the store's own domain.** Sessions with source `*.googlemerchandisestore.com` are
   16% of traffic and 32% of revenue, reported as "Referral". That is a self-referral, not an acquisition channel: it hides
   the original source. *Action: review cross-domain measurement and the unwanted-referrals list before moving any budget.*
2. **Real referrals are the strongest channel at scale:** 3.9% conversion and 22% of revenue from 8% of sessions.
   Organic Search brings 28% of sessions and 32% of revenue (1.6%).
3. **Paid Search converts at 0.6%** (95% CI 0.5–0.8%), well below Organic. The dataset has no ad spend, so ROAS cannot be computed.
4. **Email looks excellent (11.7%) but rests on 197 sessions** (95% CI 7.9–16.9%). Worth testing at scale, not yet proof.
5. **Returning sessions are 27% of traffic and 66% of revenue:** 3.1% conversion vs. 0.7% for first sessions.
6. **The biggest losses are early in the funnel:** only 20% of sessions view a product, and 26% as many add to cart.
   Once payment info is added, 73% as many purchase.
7. **Few users come back:** four weeks after first being seen, 1.7% of referral users are active, 0.9% of organic and 0.5% of paid.

## Data quality issues found

| Issue | Treatment |
|---|---|
| Own domain reported as referral | Split into its own group |
| `add_to_cart` barely recorded before Nov 26 | Funnel uses Nov 26 – Jan 31 |
| Purchases recorded with almost no revenue from Jan 26 | Revenue metrics stop at Jan 25 |
| `view_item` / `add_to_cart` events carry whole product lists | Product-level views and carts are not used |
| 28% of sessions have no identifiable source | Kept as "Unassigned", not redistributed |

## Limitations

- Funnel steps count sessions with each event, not a strict sequence (a cart can be filled in an earlier session).
- The source is the first one recorded within the session, which is not Google's official attribution.
- Cohorts start when a user is first seen in this window; some had visited before.
- Google obfuscated the data. Conversion is almost identical across countries and devices, so no conclusions are drawn from them.
- These are associations, not causal effects of each channel.

## Reproduce

1. Run the queries in `sql/` in the BigQuery sandbox (steps in `BIGQUERY_PASOS.md`) and save the CSVs to `data/raw/`.
2. `pip install -r requirements.txt && python src/build.py && python src/figure.py`
3. Build the dashboard following `tableau/GUIA_TABLERO.md`, or open the [published version](https://public.tableau.com/app/profile/erika.marquez8326/viz/GA4MarketingAnalytics_17964413196180/GA4Dashboard).

Data: `bigquery-public-data.ga4_obfuscated_sample_ecommerce`, published by Google.

---
Erika Marquez · [Portfolio](https://erikamarquez.netlify.app) · [LinkedIn](https://www.linkedin.com/in/marqueze/)
