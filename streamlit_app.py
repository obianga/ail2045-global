# Save as app.py or streamlit_app.py
import streamlit as st
import pandas as pd

st.set_page_config(page_title="AIL-2045 Global Dual-Engine", layout="wide")
st.title("🌍 AIL-2045 Global Bitcoin + Stablecoin Dual-Engine")
st.markdown("#### Pick any country • See how $XXB seed closes its infrastructure gap by 2045")

# ========================= COUNTRY DATABASE =========================
countries = {
    "🇰🇪 Kenya (LAPSSET)":          {"seed": 5,   "gap": 110,  "cagr": 18},
    "🇹🇿 Tanzania (Rufiji)":        {"seed": 3,   "gap": 80,   "cagr": 17},
    "🇲🇿 Mozambique (Nacala)":      {"seed": 4,   "gap": 90,   "cagr": 18},
    "🇳🇬 Nigeria (SEZs)":           {"seed": 20,  "gap": 450,  "cagr": 20},
    "🇪🇬 Egypt (Pharma)":           {"seed": 10,  "gap": 200,  "cagr": 16},
    "🇮🇩 Indonesia (Nusantara)":    {"seed": 50,  "gap": 1000, "cagr": 20},
    "🇵🇾 Paraguay (Itaipu+)":       {"seed": 15,  "gap": 80,   "cagr": 22},
    "🇦🇷 Argentina (Treasury)":     {"seed": 30,  "gap": 600,  "cagr": 25},
    "🇵🇭 Philippines (Remit)":      {"seed": 12,  "gap": 250,  "cagr": 18},
    "🇸🇬 Singapore (Fund)":         {"seed": 100, "gap": 500,  "cagr": 12},
    "🇸🇻 El Salvador (Volcano)":    {"seed": 2,   "gap": 30,   "cagr": 30},
    "🇧🇷 Brazil (Amazon Rail)":     {"seed": 40,  "gap": 1200, "cagr": 17},
    "🇺🇾 UAE (Sovereign Yield)":    {"seed": 200, "gap": 800,  "cagr": 10},
    "🌍 Custom Country / Fund":     {"seed": 35,  "gap": 1500, "cagr": 15},
}

choice = st.selectbox("Select country or institution", list(countries.keys()))

data = countries[choice]
if choice == "🌍 Custom Country / Fund":
    st.info("Customise everything below")
    seed = st.sidebar.number_input("BTC Seed ($B)", 1.0, 1000.0, data["seed"])
    gap  = st.sidebar.number_input("Financing Gap ($B)", 10.0, 5000.0, data["gap"])
    cagr = st.sidebar.slider("Expected BTC CAGR (%)", 5.0, 40.0, data["cagr"]) / 100
else:
    seed = data["seed"]
    gap  = data["gap"]
    cagr = data["cagr"] / 100
    st.write(f"Pre-loaded: **${seed}B** seed | **${gap}B** gap | **{int(cagr*100)}%** CAGR")

# ========================= PARAMETERS =========================
st.sidebar.header("Fine-tune")
years = st.sidebar.slider("Years", 10, 30, 19)
stable_ratio = st.sidebar.slider("Stablecoin issuance ratio (%)", 50, 95, 80) / 100
stable_yield = st.sidebar.slider("Stablecoin lending yield (%)", 5.0, 15.0, 8.0) / 100

# ========================= CALCULATIONS =========================
btc_final = seed * (1 + cagr) ** years
btc_gain  = btc_final - seed

initial_stable = seed * stable_ratio
stable_final   = initial_stable * (1 + stable_yield) ** years
stable_interest = stable_final - initial_stable

avg_btc = seed * ((1 + cagr)**years - 1) / (cagr * years) if cagr else seed
extra_stable = (avg_btc - seed) * stable_ratio * 0.7
extra_interest = extra_stable * stable_yield * (years / 2)

total_stable = stable_final + extra_interest
total_capital = btc_final + total_stable
gap_covered = total_capital / gap

# ========================= DASHBOARD =========================
c1, c2, c3 = st.columns(3)
c1.metric("BTC Value in 2045", f"${btc_final:,.1f}B", f"+${btc_gain:,.1f}B")
c2.metric("Stablecoin Capital", f"${total_stable:,.1f}B")
c3.metric("TOTAL Dual-Engine Capital", f"${total_capital:,.1f}B", f"{gap_covered:.1%} of gap closed")

c4, c5, c6 = st.columns(3)
c4.metric("Self-Expanding Extra", f"${extra_stable + extra_interest:,.1f}B")
c5.metric("Surplus (+100% = fully closed)", f"{gap_covered-1:.1%}" if gap_covered>1 else "—")
c6.metric("Jobs Created (100k per $1B)", f"{int(total_capital * 100_000):,}")

# ========================= CHART =========================
years_list = list(range(2025, 2025 + years + 1))
btc_curve    = [seed * (1 + cagr)**i for i in range(years + 1)]
stable_curve = [initial_stable * (1 + stable_yield)**i for i in range(years + 1)]
total_curve  = [a + b for a, b in zip(btc_curve, stable_curve)]

df = pd.DataFrame({
    "Year": years_list,
    "Bitcoin Layer": btc_curve,
    "Stablecoin Layer": stable_curve,
    "Total Capital": total_curve,
    "Target Gap": [gap] * (years + 1)
})

st.line_chart(df.set_index("Year")[["Bitcoin Layer", "Stablecoin Layer", "Target Gap"]])
st.area_chart(df.set_index("Year")["Total Capital"], color="#FFD700")

# ========================= QUICK PILOT =========================
st.subheader("Quick Pilot Test")
pilot = st.number_input("Pilot tranche today ($M)", 10, 5000, 500)
pilot_2045 = pilot/1000 * (1 + cagr) ** years
st.success(f"**${pilot}M today → ${pilot_2045:,.2f}B** by {2025+years}")

# ========================= DOWNLOAD =========================
csv = df.to_csv(index=False).encode()
st.download_button("Download Forecast", csv, f"ail2045_{choice.split()[1]}.csv", "text/csv")

st.caption("Africa United Corp • Global Dual-Engine • Works for every nation • AIF 2025 Rabat & beyond")
