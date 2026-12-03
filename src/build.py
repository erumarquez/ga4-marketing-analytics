"""Limpia los CSV de BigQuery y genera las tablas para Tableau y los resultados del README.

Uso: python src/build.py   (con sessions_daily.csv, items.csv y user_cohorts.csv en data/raw/)

Problemas de medición detectados en los datos y cómo se tratan:
  1. Autorreferencia: el dominio de la propia tienda figura como "Referral". Se separa en
     "Self-referral (own domain)" porque no es un canal de adquisición.
  2. add_to_cart casi no se registra antes del 26/11/2020. El embudo con carrito usa desde esa fecha.
  3. Desde el 26/01/2021 hay compras pero casi sin monto. Los ingresos se usan hasta el 25/01/2021.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT, REP = ROOT / "data/raw", ROOT / "data/processed", ROOT / "reports"
OUT.mkdir(parents=True, exist_ok=True)
REP.mkdir(exist_ok=True)

CART_FROM = pd.Timestamp("2020-11-26")
REVENUE_TO = pd.Timestamp("2021-01-25")
SELF = "Self-referral (own domain)"


def wilson(k, n, z=1.96):
    """Intervalo de confianza del 95% para una proporción (sirve también con muestras chicas)."""
    p = k / n
    center = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return center - half, center + half


# --- 1. Sesiones -----------------------------------------------------------------------------
s = pd.read_csv(RAW / "sessions_daily.csv", parse_dates=["date"])
own = s["source"].fillna("").str.contains("googlemerchandisestore")
s.loc[own, "channel"] = SELF
ok = s["date"] <= REVENUE_TO
# Para ratios con ingresos: dividir SIEMPRE por estas columnas, no por sessions/transactions
s["revenue_valid"] = s["revenue_usd"].where(ok, 0)
s["sessions_rev_period"] = s["sessions"].where(ok, 0)
s["purchases_rev_period"] = s["sessions_purchase"].where(ok, 0)
s.drop(columns=["revenue_usd", "transactions"]).to_csv(OUT / "sessions_clean.csv", index=False)

# --- 2. Canales, con intervalo de confianza --------------------------------------------------
cols = ["sessions", "sessions_purchase", "revenue_valid", "sessions_rev_period"]


def rates(by):
    t = s.groupby(by)[cols].sum().reset_index()
    t["conversion_rate"] = t.sessions_purchase / t.sessions
    t["ci_low"], t["ci_high"] = wilson(t.sessions_purchase, t.sessions)
    t["revenue_per_session"] = t.revenue_valid / t.sessions_rev_period
    t["sessions_share"] = t.sessions / t.sessions.sum()
    t["revenue_share"] = t.revenue_valid / t.revenue_valid.sum()
    return t.round(5)


channels = rates("channel").sort_values("conversion_rate", ascending=False)
channels.to_csv(OUT / "channels.csv", index=False)
channels.to_csv(REP / "channels.csv", index=False)
rates("user_type").to_csv(REP / "user_type.csv", index=False)
rates("device").to_csv(REP / "device.csv", index=False)
rates(["channel", "user_type"]).to_csv(REP / "channel_user_type.csv", index=False)

# --- 3. Embudo (solo desde que se registra el carrito) ---------------------------------------
steps = {"sessions": "1. Session", "sessions_view_item": "2. View item", "sessions_add_to_cart": "3. Add to cart",
         "sessions_begin_checkout": "4. Begin checkout", "sessions_add_payment": "5. Add payment info",
         "sessions_purchase": "6. Purchase"}
f = (s[s["date"] >= CART_FROM].groupby(["channel", "device", "user_type"])[list(steps)].sum().reset_index()
     .melt(id_vars=["channel", "device", "user_type"], var_name="step", value_name="sessions_in_step"))
f["step"] = f["step"].map(steps)
f.to_csv(OUT / "funnel.csv", index=False)
tot = f.groupby("step")["sessions_in_step"].sum().reset_index()
tot["pct_of_sessions"] = (tot.sessions_in_step / tot.sessions_in_step.iloc[0]).round(4)
tot["pct_of_previous"] = (tot.sessions_in_step / tot.sessions_in_step.shift()).round(4)
tot.to_csv(REP / "funnel.csv", index=False)

# --- 4. Retención: solo cohortes con 4 semanas completas de seguimiento ------------------------
c = pd.read_csv(RAW / "user_cohorts.csv")
c = c[c.cohort_week.between("2020-11-02", "2020-12-28") & c.week_number.between(0, 4)]
c["first_medium"] = c["first_medium"].replace({"(none)": "direct (none)"})
r = c.groupby(["first_medium", "week_number"])["active_users"].sum().reset_index()
r["cohort_users"] = r.groupby("first_medium")["active_users"].transform("first")
r["retention"] = (r.active_users / r.cohort_users).round(5)
r.to_csv(OUT / "retention.csv", index=False)
r.to_csv(REP / "retention.csv", index=False)

# --- 5. Productos: un renglón por producto -----------------------------------------------------
# Las vistas y carritos por ítem no se usan: los eventos traen listados enteros e inflan los conteos.
i = (pd.read_csv(RAW / "items.csv").groupby("item_name")[["units_purchased", "item_revenue_usd"]].sum()
     .query("item_revenue_usd > 0").sort_values("item_revenue_usd", ascending=False).reset_index())
i["cumulative_revenue_share"] = (i.item_revenue_usd.cumsum() / i.item_revenue_usd.sum()).round(4)
i["product_rank"] = i.index + 1
i.to_csv(OUT / "products.csv", index=False)

if __name__ == "__main__":
    pd.set_option("display.width", 220, "display.max_columns", 20)
    print(channels.to_string(index=False), "\n")
    print(pd.read_csv(REP / "user_type.csv").to_string(index=False), "\n")
    print(tot.to_string(index=False), "\n")
    print(r[r.week_number.isin([1, 4])].to_string(index=False), "\n")
    n80 = int((i.cumulative_revenue_share < 0.8).sum()) + 1
    print(f"{n80} de {len(i)} productos ({n80 / len(i):.0%}) hacen el 80% de los ingresos")
    print("Sesiones totales:", s.sessions.sum(), "| compras:", s.sessions_purchase.sum(),
          "| ingresos hasta 25/01:", round(s.revenue_valid.sum()))
