import json
from datetime import date, timedelta
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


APP_DIR = Path(__file__).resolve().parent
CONFIG_FILE = APP_DIR / "plata_config.json"
LOGO_FILE = APP_DIR / "assets" / "logo_flauteria.png"
TODAY = date.today()
MONTH_NAMES = (
    "ene",
    "feb",
    "mar",
    "abr",
    "may",
    "jun",
    "jul",
    "ago",
    "sep",
    "oct",
    "nov",
    "dic",
)
DEFAULTS = {
    "initial_amount": 100000.0,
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
    .block-container { padding-top: 4rem; }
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
        return {
            "annual_rate": DEFAULTS["annual_rate"],
            "deposits": [
                {
                    "amount": DEFAULTS["initial_amount"],
                    "date": DEFAULTS["deposit_date"],
                    "is_initial": True,
                }
            ],
        }
    with CONFIG_FILE.open("r", encoding="utf-8") as config_file:
        saved = json.load(config_file)
    if "deposits" in saved:
        deposits = [
            {
                "amount": float(deposit["amount"]),
                "date": date.fromisoformat(deposit["date"]).isoformat(),
                "is_initial": bool(deposit.get("is_initial", False)),
            }
            for deposit in saved["deposits"]
        ]
        if not deposits:
            raise ValueError("El historial debe incluir al menos un depósito.")
        if not any(deposit["is_initial"] for deposit in deposits):
            deposits[0]["is_initial"] = True
        if sum(deposit["is_initial"] for deposit in deposits) != 1:
            raise ValueError("El historial debe tener exactamente un depósito inicial.")
    else:
        deposits = [
            {
                "amount": float(saved.get("initial_amount", DEFAULTS["initial_amount"])),
                "date": date.fromisoformat(
                    saved.get("deposit_date", DEFAULTS["deposit_date"])
                ).isoformat(),
                "is_initial": True,
            }
        ]
    if not deposits:
        raise ValueError("El historial debe incluir al menos un depósito.")
    if any(deposit["amount"] < 0 for deposit in deposits):
        raise ValueError("Los montos de los depósitos no pueden ser negativos.")
    if any(date.fromisoformat(deposit["date"]) > TODAY for deposit in deposits):
        raise ValueError("Las fechas de los depósitos no pueden estar en el futuro.")
    annual_rate = float(saved.get("annual_rate", DEFAULTS["annual_rate"]))
    if not 0 <= annual_rate <= 100:
        raise ValueError("La tasa anual debe estar entre 0% y 100%.")
    return {
        "annual_rate": annual_rate,
        "deposits": deposits,
    }


def money(amount):
    return f"${amount:,.2f} MXN"


def month_label(value):
    month = pd.Timestamp(value)
    return f"{MONTH_NAMES[month.month - 1]} {month.year}"


def deposit_value(deposit, annual_rate, as_of=TODAY):
    deposit_date = date.fromisoformat(deposit["date"])
    elapsed_days = max((as_of - deposit_date).days, 0)
    return deposit["amount"] * (1 + annual_rate / 100) ** (elapsed_days / 365.0)


def make_history(deposits, annual_rate):
    first_deposit = min(date.fromisoformat(item["date"]) for item in deposits)
    end = pd.Timestamp(TODAY)
    periods = pd.period_range(
        start=pd.Timestamp(first_deposit).to_period("M"),
        end=end.to_period("M"),
        freq="M",
    )
    dates = pd.DatetimeIndex(
        [min(period.end_time.normalize(), end) for period in periods]
    )
    balance = pd.Series(0.0, index=dates)
    for deposit in deposits:
        deposit_date = pd.Timestamp(deposit["date"])
        active_dates = dates >= deposit_date
        elapsed_years = (dates[active_dates] - deposit_date).days / 365.0
        balance.loc[active_dates] += deposit["amount"] * (
            (1 + annual_rate / 100) ** elapsed_years
        )
    return pd.DataFrame({"Saldo simulado": balance})


def make_deposit_history(deposits):
    by_month = {}
    for deposit in deposits:
        month = pd.Timestamp(deposit["date"]).to_period("M").to_timestamp()
        monthly_amounts = by_month.setdefault(
            month,
            {"Depósito inicial": 0.0, "Depósitos adicionales": 0.0},
        )
        label = (
            "Depósito inicial"
            if deposit["is_initial"]
            else "Depósitos adicionales"
        )
        monthly_amounts[label] += deposit["amount"]
    return pd.DataFrame.from_dict(by_month, orient="index").sort_index()


try:
    config = load_config()
except (OSError, ValueError, TypeError, KeyError) as error:
    st.error(f"No se pudo leer la configuración local de Plata: {error}")
    st.stop()

deposits = config["deposits"]
first_deposit_date = min(date.fromisoformat(item["date"]) for item in deposits)
total_deposited = sum(item["amount"] for item in deposits)
annual_rate = float(config["annual_rate"])
account_balance = sum(deposit_value(item, annual_rate) for item in deposits)
accumulated_growth = account_balance - total_deposited
history = make_history(deposits, annual_rate)
deposit_history = make_deposit_history(deposits)
initial_deposit = next(item for item in deposits if item["is_initial"])
days_invested = max((TODAY - first_deposit_date).days, 0)

balance_chart_data = history.rename_axis("Mes").reset_index()
balance_chart_data["Mes"] = [month_label(month) for month in balance_chart_data["Mes"]]
balance_month_order = balance_chart_data["Mes"].tolist()
balance_chart = (
    alt.Chart(balance_chart_data)
    .mark_bar(size=24, color="#e87924")
    .encode(
        x=alt.X(
            "Mes:N",
            sort=balance_month_order,
            title="Mes",
            axis=alt.Axis(labelAngle=-45, labelOverlap="greedy"),
        ),
        y=alt.Y("Saldo simulado:Q", title="Saldo simulado (MXN)"),
        tooltip=[
            alt.Tooltip("Mes:N", title="Mes"),
            alt.Tooltip("Saldo simulado:Q", title="Saldo (MXN)", format=",.2f"),
        ],
    )
)
deposit_chart_data = deposit_history.rename_axis("Mes").reset_index().melt(
    id_vars="Mes",
    var_name="Tipo",
    value_name="Monto",
)
deposit_chart_data["Mes"] = [month_label(month) for month in deposit_chart_data["Mes"]]
deposit_month_order = [month_label(month) for month in deposit_history.index]
deposit_chart = (
    alt.Chart(deposit_chart_data)
    .mark_bar(size=24)
    .encode(
        x=alt.X(
            "Mes:N",
            sort=deposit_month_order,
            title="Mes",
            axis=alt.Axis(labelAngle=-45, labelOverlap="greedy"),
        ),
        y=alt.Y("Monto:Q", title="Depósitos (MXN)", stack="zero"),
        color=alt.Color(
            "Tipo:N",
            title="Tipo de depósito",
            scale=alt.Scale(
                domain=["Depósito inicial", "Depósitos adicionales"],
                range=["#e87924", "#75808a"],
            ),
        ),
        tooltip=[
            alt.Tooltip("Mes:N", title="Mes"),
            alt.Tooltip("Tipo:N", title="Tipo"),
            alt.Tooltip("Monto:Q", title="Monto (MXN)", format=",.2f"),
        ],
    )
)

with st.sidebar:
    if LOGO_FILE.exists():
        st.image(str(LOGO_FILE), width="stretch")
    st.markdown("## PLATA")
    st.caption("Resumen de proyectos de inversión")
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
        f'<div class="plata-caption">Actualizado hoy · {days_invested:,} días desde el primer depósito</div>',
        unsafe_allow_html=True,
    )
    st.write("")
    cards = st.columns(3)
    card_data = [
        ("Total depositado", money(total_deposited)),
        ("Crecimiento acumulado", money(accumulated_growth)),
        ("Tasa anual", f"{annual_rate:.2f}%"),
    ]
    for column, (label, value) in zip(cards, card_data):
        column.markdown(
            f'<div class="plata-card plata-accent"><div class="plata-card-label">{label}</div>'
            f'<div class="plata-card-value">{value}</div></div>',
            unsafe_allow_html=True,
        )
    st.write("")
    st.subheader("Evolución mensual del saldo")
    st.altair_chart(balance_chart, width="stretch", height=280)
    st.markdown(
        '<div class="plata-caption">Simulación ilustrativa; no representa una cuenta bancaria ni una oferta financiera.</div>',
        unsafe_allow_html=True,
    )

with tabs[1]:
    st.subheader("Evolución mensual del saldo")
    st.markdown(
        f"Desde el primer depósito, el **{first_deposit_date.strftime('%d/%m/%Y')}**, con una tasa anual de **{annual_rate:.2f}%**."
    )
    st.caption("Cada barra muestra el saldo al cierre del mes o a la fecha de hoy.")
    st.altair_chart(balance_chart, width="stretch", height=380)
    st.subheader("Depósitos por mes")
    st.caption("El depósito inicial y los adicionales se muestran por separado.")
    st.altair_chart(deposit_chart, width="stretch", height=320)
    st.dataframe(
        pd.DataFrame(
            {
                "Dato": ["Total depositado", "Crecimiento acumulado", "Saldo simulado actual"],
                "Monto": [money(total_deposited), money(accumulated_growth), money(account_balance)],
            }
        ),
        hide_index=True,
        width="stretch",
    )

with tabs[2]:
    st.subheader("Configuración")
    st.markdown(
        "El crecimiento acumulado se calcula con el monto y la fecha de cada depósito, además de la tasa anual."
    )
    st.caption(
        "Esta app es pública: los datos se comparten entre visitantes y pueden perderse al reiniciar. "
        "No ingreses información financiera real."
    )
    st.subheader("Depósito inicial")
    with st.form("initial_deposit_settings"):
        new_initial_amount = st.number_input(
            "Monto inicial (MXN)",
            min_value=0.0,
            value=float(initial_deposit["amount"]),
            step=1000.0,
            format="%.2f",
        )
        new_initial_date = st.date_input(
            "Fecha del depósito inicial",
            value=date.fromisoformat(initial_deposit["date"]),
            max_value=TODAY,
            format="DD/MM/YYYY",
        )
        initial_submitted = st.form_submit_button(
            "Guardar depósito inicial", type="primary"
        )

    if initial_submitted:
        updated_config = {
            "annual_rate": annual_rate,
            "deposits": [
                {
                    **deposit,
                    "amount": new_initial_amount,
                    "date": new_initial_date.isoformat(),
                }
                if deposit["is_initial"]
                else deposit
                for deposit in deposits
            ],
        }
        try:
            with CONFIG_FILE.open("w", encoding="utf-8") as config_file:
                json.dump(updated_config, config_file, ensure_ascii=False, indent=2)
        except OSError as error:
            st.error(f"No se pudo guardar el depósito inicial: {error}")
        else:
            st.success("Depósito inicial actualizado.")
            st.rerun()

    with st.form("annual_rate_settings"):
        new_annual_rate = st.number_input(
            "Tasa anual (%)",
            min_value=0.0,
            max_value=100.0,
            value=annual_rate,
            step=0.25,
            format="%.2f",
        )
        rate_submitted = st.form_submit_button("Guardar tasa anual", type="primary")

    if rate_submitted:
        config["annual_rate"] = new_annual_rate
        try:
            with CONFIG_FILE.open("w", encoding="utf-8") as config_file:
                json.dump(config, config_file, ensure_ascii=False, indent=2)
        except OSError as error:
            st.error(f"No se pudo guardar la configuración local de Plata: {error}")
        else:
            st.success("Tasa anual guardada.")
            st.rerun()

    st.subheader("Añadir nuevo depósito")
    with st.form("add_deposit"):
        new_deposit_amount = st.number_input(
            "Monto del depósito (MXN)",
            min_value=0.01,
            step=500.0,
            format="%.2f",
        )
        new_deposit_date = st.date_input(
            "Fecha del depósito",
            value=TODAY,
            max_value=TODAY,
            format="DD/MM/YYYY",
        )
        deposit_submitted = st.form_submit_button("Añadir depósito", type="primary")
    if deposit_submitted:
        updated_config = {
            "annual_rate": annual_rate,
            "deposits": [
                *deposits,
                {
                    "amount": new_deposit_amount,
                    "date": new_deposit_date.isoformat(),
                    "is_initial": False,
                },
            ],
        }
        try:
            with CONFIG_FILE.open("w", encoding="utf-8") as config_file:
                json.dump(updated_config, config_file, ensure_ascii=False, indent=2)
        except OSError as error:
            st.error(f"No se pudo guardar el depósito en el historial local: {error}")
        else:
            st.success("Depósito añadido al historial.")
            st.rerun()

    st.subheader("Historial de depósitos")
    deposit_rows = [
        {
            "Tipo": "Inicial" if item["is_initial"] else "Adicional",
            "Fecha": date.fromisoformat(item["date"]).strftime("%d/%m/%Y"),
            "Monto depositado": money(item["amount"]),
            "Valor simulado actual": money(deposit_value(item, annual_rate)),
        }
        for item in sorted(deposits, key=lambda item: item["date"])
    ]
    st.dataframe(pd.DataFrame(deposit_rows), hide_index=True, width="stretch")
