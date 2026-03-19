import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="Calculadora de Interés Compuesto",
    page_icon="📈",
    layout="wide"
)

st.markdown("""
<style>
    .metric-card {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 10px;
    }
    .metric-label { font-size: 13px; color: #6c757d; margin-bottom: 4px; }
    .metric-value { font-size: 26px; font-weight: 600; }
    .green  { color: #1D9E75; }
    .blue   { color: #378ADD; }
    .gray   { color: #444441; }
    .pill {
        display: inline-block;
        background: #e8f4f0;
        color: #1D9E75;
        border-radius: 20px;
        padding: 4px 12px;
        font-size: 13px;
        font-weight: 500;
        margin-top: 6px;
    }
</style>
""", unsafe_allow_html=True)


# ── Helpers ──────────────────────────────────────────────────────────────────

def tasa_periodica(r_ea: float, n: int) -> float:
    """Convierte tasa efectiva anual a tasa por periodo. (1+r_ea)^(1/n) - 1"""
    return (1 + r_ea) ** (1 / n) - 1


def calcular_tabla(principal: float, r_ea: float, años: int,
                   aporte_mensual: float, n: int) -> pd.DataFrame:
    rp = tasa_periodica(r_ea, n)
    filas = []
    for yr in range(0, años + 1):
        periodos = n * yr
        capital_compuesto = principal * (1 + rp) ** periodos
        aporte_periodo = aporte_mensual * 12 / n
        if rp > 0 and periodos > 0:
            fv_aportes = aporte_periodo * ((1 + rp) ** periodos - 1) / rp
        else:
            fv_aportes = aporte_periodo * periodos
        total = capital_compuesto + fv_aportes
        invertido = principal + aporte_mensual * 12 * yr
        filas.append({
            "Año": yr,
            "Total": total,
            "Invertido": invertido,
            "Intereses": max(0, total - invertido),
            "Aportes": max(0, invertido - principal),
        })
    return pd.DataFrame(filas)


def fmt_cop(valor: float) -> str:
    return f"${valor:,.0f}".replace(",", ".")


# ── Sidebar – controles ───────────────────────────────────────────────────────

with st.sidebar:
    st.title("⚙️ Parámetros")

    principal = st.number_input(
        "Capital inicial ($)", min_value=0.0,
        value=10_000.0, step=10_000.0, format="%.0f"
    )
    tasa_ea = st.slider(
        "Tasa efectiva anual (%)", min_value=1.0, max_value=30.0,
        value=8.0, step=0.5, format="%.1f%%"
    )
    años = st.slider(
        "Horizonte (años)", min_value=1, max_value=50, value=20
    )
    aporte_mensual = st.number_input(
        "Aporte mensual ($)", min_value=0.0,
        value=0.0, step=10_000.0, format="%.0f"
    )
    n_map = {
        "Anual": 1, "Semestral": 2,
        "Trimestral": 4, "Mensual": 12, "Diaria": 365
    }
    capitalizacion_label = st.selectbox(
        "Capitalización", list(n_map.keys()), index=3
    )
    n = n_map[capitalizacion_label]

    rp = tasa_periodica(tasa_ea / 100, n)
    st.markdown("---")
    st.markdown(f"**Tasa periódica ({capitalizacion_label.lower()}):**")
    st.markdown(f"<div class='pill'>{rp*100:.4f}%</div>", unsafe_allow_html=True)
    st.markdown(f"<br><small style='color:#6c757d'>Fórmula: (1 + {tasa_ea:.1f}%)^(1/{n}) − 1</small>",
                unsafe_allow_html=True)

# ── Cálculos ──────────────────────────────────────────────────────────────────

df = calcular_tabla(principal, tasa_ea / 100, años, aporte_mensual, n)
final       = df["Total"].iloc[-1]
invertido   = df["Invertido"].iloc[-1]
intereses   = df["Intereses"].iloc[-1]
multiplicador = final / max(invertido, 1)
regla72     = 72 / tasa_ea

# ── Título ────────────────────────────────────────────────────────────────────

col_logo, col_title = st.columns([1, 4])
with col_logo:
    st.image("payu_logo.png", width=140)
with col_title:
    st.title("📈 Calculadora de Interés Compuesto")
    st.caption(f"Tasa efectiva anual · Capitalización {capitalizacion_label.lower()}")

# ── Métricas ──────────────────────────────────────────────────────────────────

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""<div class='metric-card'>
        <div class='metric-label'>Valor final</div>
        <div class='metric-value green'>{fmt_cop(final)}</div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""<div class='metric-card'>
        <div class='metric-label'>Capital invertido</div>
        <div class='metric-value gray'>{fmt_cop(invertido)}</div>
    </div>""", unsafe_allow_html=True)
with c3:
    st.markdown(f"""<div class='metric-card'>
        <div class='metric-label'>Intereses ganados</div>
        <div class='metric-value blue'>{fmt_cop(intereses)}</div>
    </div>""", unsafe_allow_html=True)
with c4:
    st.markdown(f"""<div class='metric-card'>
        <div class='metric-label'>Multiplicador</div>
        <div class='metric-value gray'>{multiplicador:.2f}x</div>
    </div>""", unsafe_allow_html=True)

st.info(f"⏱️ **Regla del 72:** A {tasa_ea:.1f}% E.A., tu dinero se duplica en aproximadamente **{regla72:.1f} años**.")

# ── Tabs de gráficas ──────────────────────────────────────────────────────────

tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Crecimiento", "📊 Comparativa de tasas",
    "🧱 Composición", "📋 Tabla detallada"
])

labels = df["Año"].apply(lambda y: "Hoy" if y == 0 else f"Año {y}")

# Tab 1 – Crecimiento
with tab1:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=labels, y=df["Total"].round(),
        name="Valor total", fill="tozeroy",
        line=dict(color="#1D9E75", width=2),
        fillcolor="rgba(29,158,117,0.08)"
    ))
    fig.add_trace(go.Scatter(
        x=labels, y=df["Invertido"].round(),
        name="Capital invertido",
        line=dict(color="#378ADD", width=1.5, dash="dot")
    ))
    fig.update_layout(
        hovermode="x unified", legend=dict(orientation="h", y=1.1),
        yaxis_tickprefix="$", yaxis_tickformat=",.0f",
        margin=dict(t=40, b=20), height=380
    )
    st.plotly_chart(fig, use_container_width=True)

# Tab 2 – Comparativa de tasas
with tab2:
    tasas_comp = [2, 5, 8, 12, 18]
    colores    = ["#B4B2A9", "#5DCAA5", "#1D9E75", "#378ADD", "#7F77DD"]
    fig2 = go.Figure()
    for tasa_c, color_c in zip(tasas_comp, colores):
        df_c = calcular_tabla(principal, tasa_c / 100, años, aporte_mensual, n)
        fig2.add_trace(go.Scatter(
            x=labels, y=df_c["Total"].round(),
            name=f"{tasa_c}% E.A.",
            line=dict(color=color_c, width=2)
        ))
    fig2.update_layout(
        hovermode="x unified", legend=dict(orientation="h", y=1.1),
        yaxis_tickprefix="$", yaxis_tickformat=",.0f",
        margin=dict(t=40, b=20), height=380
    )
    st.plotly_chart(fig2, use_container_width=True)

# Tab 3 – Composición apilada
with tab3:
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(
        x=labels, y=[principal] * len(df),
        name="Capital inicial", marker_color="#B4B2A9"
    ))
    fig3.add_trace(go.Bar(
        x=labels, y=df["Aportes"].round(),
        name="Aportes mensuales", marker_color="#378ADD"
    ))
    fig3.add_trace(go.Bar(
        x=labels, y=df["Intereses"].round(),
        name="Intereses", marker_color="#1D9E75"
    ))
    fig3.update_layout(
        barmode="stack", hovermode="x unified",
        legend=dict(orientation="h", y=1.1),
        yaxis_tickprefix="$", yaxis_tickformat=",.0f",
        margin=dict(t=40, b=20), height=380
    )
    st.plotly_chart(fig3, use_container_width=True)

# Tab 4 – Tabla
with tab4:
    df_display = df.copy()
    for col in ["Total", "Invertido", "Intereses", "Aportes"]:
        df_display[col] = df_display[col].apply(fmt_cop)
    df_display.columns = ["Año", "Valor total", "Capital invertido",
                           "Intereses acumulados", "Aportes acumulados"]
    st.dataframe(df_display, use_container_width=True, hide_index=True)
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Descargar CSV",
        data=csv,
        file_name="interes_compuesto.csv",
        mime="text/csv"
    )
