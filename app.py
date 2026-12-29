import json
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st


APP_DIR = Path(__file__).resolve().parent
CONFIG_FILE = APP_DIR / "plata_config.json"
LOGO_FILE = APP_DIR / "assets" / "logo_flauteria.png"
TODAY = date.today()
DEFAULTS = {
    "initial_amount": 100000.0,
    "growth_amount": 8000.0,
    "annual_rate": 8.0,
    "deposit_date": (TODAY - timedelta(days=365)).isoformat(),
}

st.set_page_config(
    page_title="Plata | Resumen",
    page_icon="🟠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --silver: #dce1e6;
        --silver-dark: #75808a;
        --orange: #e87924;
        --ink: #17212b;
        --canvas: #f4f6f8;
    }
    .stApp { background: var(--canvas); color: var(--ink); }
    [data-testid="stSidebar"] { background: #e8ebee; }
    .block-container { padding-top: 2rem; }
    .plata-eyebrow {
        color: var(--silver-dark); font-size: .82rem; font-weight: 700;
        letter-spacing: .12em; text-transform: uppercase;
    }
    .plata-balance {
        font-size: clamp(2.2rem, 5vw, 3.4rem); font-weight: 700;
        letter-spacing: -.04em; color: var(--ink); line-height: 1.15;
    }
    .plata-card {
        background: white; border: 1px solid var(--silver);
        border-radius: 14px; padding: 1.15rem 1.3rem; min-height: 112px;
    }
    .plata-card-label { color: #64707b; font-size: .88rem; }
    .plata-card-value { color: var(--ink); font-size: 1.45rem; font-weight: 650; margin-top: .35rem; }
    .plata-accent { border-left: 4px solid var(--orange); }
    .plata-caption { color: #64707b; font-size: .9rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def load_config():
    if not CONFIG_FILE.exists():
        return DEFAULTS.copy()
    with CONFIG_FILE.open("r", encoding="utf-8") as config_file:
        saved = json.load(config_file)
    return {**DEFAULTS, **saved}


def money(amount):
    return f"${amount:,.2f} MXN"


def make_history(initial_amount, growth_amount, annual_rate, deposit_date):
    start = pd.Timestamp(deposit_date)
    end = pd.Timestamp(TODAY)
    dates = pd.date_range(start=start, end=end, freq="D")
    if len(dates) == 0:
        dates = pd.DatetimeIndex([end])
    total_days = max((end - start).days, 0)
    elapsed_years = (dates - start).days / 365.0
    rate = annual_rate / 100.0
    if total_days == 0:
        accrued_growth = pd.Series(growth_amount, index=dates)
    elif rate == 0:
        accrued_growth = growth_amount * (dates - start).days / total_days
    else:
        full_period_growth = (1 + rate) ** (total_days / 365.0) - 1
        accrued_growth = growth_amount * (
            ((1 + rate) ** elapsed_years - 1) / full_period_growth
        )
    return pd.DataFrame(
        {"Saldo simulado": initial_amount + accrued_growth},
        index=dates,
    )


try:
    config = load_config()
except (OSError, json.JSONDecodeError) as error:
    st.error(f"No se pudo leer la configuración local de Plata: {error}")
    st.stop()

deposit_date = date.fromisoformat(config["deposit_date"])
initial_amount = float(config["initial_amount"])
growth_amount = float(config["growth_amount"])
annual_rate = float(config["annual_rate"])
account_balance = initial_amount + growth_amount
history = make_history(initial_amount, growth_amount, annual_rate, deposit_date)
days_invested = max((TODAY - deposit_date).days, 0)

with st.sidebar:
    if LOGO_FILE.exists():
        st.image(str(LOGO_FILE), width="stretch")
    st.markdown("## PLATA")
    st.caption("Simulador de cuenta · Proyecto ficticio")
    st.divider()
    st.markdown("**Cuenta de inversión**")
    st.markdown(f"`•••• 2048`")
    st.caption("Moneda: MXN")

st.markdown('<div class="plata-eyebrow">Vista general de la cuenta</div>', unsafe_allow_html=True)
st.title("Resumen")
st.markdown('<div class="plata-caption">Tu dinero, claro y en perspectiva.</div>', unsafe_allow_html=True)
st.write("")

tabs = st.tabs(["Resumen", "Evolución", "Configuración"])

with tabs[0]:
    st.markdown('<div class="plata-eyebrow">Saldo total simulado</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="plata-balance">{money(account_balance)}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="plata-caption">Actualizado hoy · {days_invested:,} días desde el depósito</div>',
        unsafe_allow_html=True,
    )
    st.write("")
    cards = st.columns(3)
    card_data = [
        ("Monto inicial", money(initial_amount)),
        ("Crecimiento ingresado", money(growth_amount)),
        ("Tasa anual para simulación", f"{annual_rate:.2f}%"),
    ]
    for column, (label, value) in zip(cards, card_data):
        column.markdown(
            f'<div class="plata-card plata-accent"><div class="plata-card-label">{label}</div>'
            f'<div class="plata-card-value">{value}</div></div>',
            unsafe_allow_html=True,
        )
    st.write("")
    st.subheader("Crecimiento de la cuenta")
    st.line_chart(history, color="#e87924", height=280)
    st.markdown(
        '<div class="plata-caption">Simulación ilustrativa; no representa una cuenta bancaria ni una oferta financiera.</div>',
        unsafe_allow_html=True,
    )

with tabs[1]:
    st.subheader("Evolución del saldo")
    st.markdown(
        f"Desde el **{deposit_date.strftime('%d/%m/%Y')}**, con una tasa anual simulada de **{annual_rate:.2f}%**."
    )
    st.line_chart(history, color="#e87924", height=380)
    st.dataframe(
        pd.DataFrame(
            {
                "Dato": ["Monto inicial", "Crecimiento ingresado", "Saldo simulado actual"],
                "Monto": [money(initial_amount), money(growth_amount), money(account_balance)],
            }
        ),
        hide_index=True,
        width="stretch",
    )

with tabs[2]:
    st.subheader("Configuración de la simulación")
    st.markdown(
        "Ajusta los datos ficticios de la cuenta. Los cambios se guardan localmente en este equipo."
    )
    with st.form("plata_settings"):
        new_initial_amount = st.number_input(
            "Monto que se ingresó inicialmente (MXN)",
            min_value=0.0,
            value=initial_amount,
            step=1000.0,
            format="%.2f",
        )
        new_growth_amount = st.number_input(
            "Cuánto ha subido desde el depósito (MXN)",
            min_value=0.0,
            value=growth_amount,
            step=500.0,
            format="%.2f",
        )
        new_annual_rate = st.number_input(
            "Tasa anual para simular la trayectoria (%)",
            min_value=0.0,
            max_value=100.0,
            value=annual_rate,
            step=0.25,
            format="%.2f",
        )
        new_deposit_date = st.date_input(
            "Fecha en que se ingresó el dinero",
            value=deposit_date,
            max_value=TODAY,
            format="DD/MM/YYYY",
        )
        submitted = st.form_submit_button("Guardar configuración", type="primary")
    if submitted:
        updated_config = {
            "initial_amount": new_initial_amount,
            "growth_amount": new_growth_amount,
            "annual_rate": new_annual_rate,
            "deposit_date": new_deposit_date.isoformat(),
        }
        try:
            with CONFIG_FILE.open("w", encoding="utf-8") as config_file:
                json.dump(updated_config, config_file, ensure_ascii=False, indent=2)
        except OSError as error:
            st.error(f"No se pudo guardar la configuración local: {error}")
        else:
            st.success("Configuración guardada.")
            st.rerun()
