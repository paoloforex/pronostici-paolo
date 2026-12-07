import io
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="pronostici Paolo", page_icon="⚽", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(180deg, #09130f 0%, #0b0e14 48%, #07090d 100%);
        color: #f3f6f9;
    }
    .book-banner {
        background: linear-gradient(90deg, #0b3b24 0%, #12241b 55%, #1d1909 100%);
        border: 1px solid rgba(34, 197, 94, 0.35);
        border-left: 5px solid #22c55e;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 14px;
    }
    .book-title {
        font-size: 1.55rem;
        font-weight: 800;
        letter-spacing: 0.3px;
        color: #ffffff;
        margin: 0;
    }
    .book-sub {
        color: #b7c4be;
        font-size: 0.9rem;
        margin-top: 4px;
    }
    .market-card {
        background: #121722;
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 12px 14px;
        margin-bottom: 10px;
    }
    .market-label {
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.7px;
        color: #9aa7b8;
        font-weight: 700;
        margin-bottom: 8px;
    }
    .pill-row {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
    }
    .odd-pill {
        background: #1a2232;
        border: 1px solid rgba(250, 204, 21, 0.28);
        border-radius: 8px;
        padding: 6px 10px;
        min-width: 78px;
        text-align: center;
    }
    .odd-pill-top {
        background: rgba(34, 197, 94, 0.14);
        border: 1px solid rgba(34, 197, 94, 0.55);
        border-radius: 8px;
        padding: 6px 10px;
        min-width: 78px;
        text-align: center;
    }
    .odd-name {
        display: block;
        font-size: 0.76rem;
        color: #cbd5e1;
        font-weight: 600;
    }
    .odd-val {
        display: block;
        font-size: 0.95rem;
        color: #facc15;
        font-weight: 800;
    }
    .odd-val-top {
        display: block;
        font-size: 0.95rem;
        color: #4ade80;
        font-weight: 800;
    }
    div[data-testid="stMetric"] {
        background-color: #121722;
        border: 1px solid rgba(34, 197, 94, 0.25);
        border-radius: 12px;
        padding: 12px 14px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- BLOCCO PASSWORD ---
APP_PASSWORD = "1234"
if "autenticato" not in st.session_state:
    st.session_state.autenticato = False

if not st.session_state.autenticato:
    st.markdown("## 🔒 pronostici Paolo · Accesso")
    pwd = st.text_input("Password", type="password")
    if st.button("Entra"):
        if pwd == APP_PASSWORD:
            st.session_state.autenticato = True
            st.rerun()
        else:
            st.error("Password errata")
    st.stop()
# --- FINE BLOCCO PASSWORD ---

st.markdown(
    """
    <div class="book-banner">
        <div class="book-title">⚽ pronostici Paolo</div>
        <div class="book-sub">Calcolo automatico di probabilità, quote stimate e giocate caute. Nessuna quota da inserire a mano.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

CSV_AUTO_PATH = Path("storico_partite_auto.csv")

STORICO_CSV_ESTESO = """date,league,home,away,home_goals,away_goals,home_xg,away_xg
2026-08-22,Serie A,Inter,Genoa,2,0,2.2,0.5
2026-08-23,Serie A,Milan,Torino,2,2,1.9,1.3
2026-08-24,Serie A,Juventus,Como,3,0,2.4,0.4
2026-08-25,Serie A,Napoli,Bologna,3,0,2.1,0.7
2026-08-30,Serie A,Atalanta,Lecce,4,0,3.1,0.5
2026-08-31,Serie A,Parma,Fiorentina,1,1,1.2,1.4
2026-09-12,Serie A,Inter,Atalanta,2,1,2.1,1.2
2026-09-13,Serie A,Juventus,Napoli,1,1,1.3,1.4
2026-09-14,Serie A,Milan,Parma,0,0,0.9,0.8
2026-09-20,Serie A,Napoli,Inter,1,2,1.2,1.8
2026-09-21,Serie A,Atalanta,Milan,3,2,2.4,1.6
2026-09-22,Serie A,Parma,Juventus,0,1,0.7,1.5
2026-09-27,Serie A,Inter,Juventus,2,2,2.0,1.5
2026-09-28,Serie A,Milan,Napoli,1,0,1.4,0.9
2026-09-29,Serie A,Atalanta,Parma,2,0,2.2,0.6
2026-10-04,Serie A,Juventus,Milan,1,1,1.2,1.1
2026-10-05,Serie A,Napoli,Atalanta,2,2,1.8,1.9
2026-10-06,Serie A,Parma,Inter,0,2,0.6,2.1
2026-10-18,Serie A,Milan,Parma,1,0,1.3,0.7
2026-10-19,Serie A,Napoli,Juventus,1,0,1.5,0.9
2026-10-20,Serie A,Atalanta,Lazio,3,1,2.3,1.0
2026-11-01,Serie A,Inter,Milan,1,1,1.6,1.4
2026-11-02,Serie A,Juventus,Atalanta,2,0,1.9,0.9
2026-11-08,Serie A,Napoli,Parma,2,0,2.1,0.5
2026-08-17,Premier League,Arsenal,Wolves,2,0,2.2,0.6
2026-08-18,Premier League,Chelsea,Man City,0,2,0.8,2.1
2026-08-24,Premier League,Liverpool,Brentford,2,0,2.5,0.5
2026-09-19,Premier League,Arsenal,Liverpool,2,2,1.8,1.7
2026-09-20,Premier League,Man City,Chelsea,3,1,2.5,0.9
2026-09-26,Premier League,Liverpool,Man City,1,2,1.4,1.9
2026-09-27,Premier League,Chelsea,Arsenal,1,1,1.2,1.3
2026-10-18,Premier League,Arsenal,Man City,2,1,1.8,1.4
2026-11-01,Premier League,Liverpool,Chelsea,3,0,2.6,0.7
2026-11-07,Premier League,Man City,Arsenal,2,2,2.0,1.6
2026-08-18,La Liga,Real Madrid,Maiorca,1,1,1.9,0.8
2026-08-19,La Liga,Barcellona,Valencia,2,1,2.4,0.7
2026-09-19,La Liga,Real Madrid,Atletico Madrid,2,0,2.0,0.8
2026-09-20,La Liga,Barcellona,Siviglia,3,1,2.6,0.7
2026-10-18,La Liga,Real Madrid,Barcellona,2,2,2.1,2.0
2026-11-02,La Liga,Atletico Madrid,Barcellona,1,2,1.3,1.8
2026-11-08,La Liga,Siviglia,Real Madrid,0,2,0.6,2.2
2026-08-24,Bundesliga,Bayern Monaco,Wolfsburg,3,2,2.7,1.1
2026-09-14,Bundesliga,Bayern Monaco,Holstein Kiel,6,1,4.1,0.5
2026-09-21,Bundesliga,Bayer Leverkusen,Wolfsburg,4,3,3.2,1.5
2026-10-05,Bundesliga,Bayern Monaco,Bayer Leverkusen,1,1,1.7,1.4
2026-10-19,Bundesliga,Bayer Leverkusen,Bayern Monaco,1,2,1.4,2.1
2026-11-02,Bundesliga,Bayern Monaco,Union Berlino,3,0,2.8,0.4
2026-08-16,Ligue 1,PSG,Le Havre,4,1,3.3,0.6
2026-09-01,Ligue 1,PSG,Lille,3,1,2.6,0.8
2026-09-21,Ligue 1,PSG,Reims,1,1,2.2,0.9
2026-10-06,Ligue 1,PSG,Nizza,1,1,1.8,1.1
2026-10-25,Ligue 1,PSG,Marsiglia,3,0,2.7,0.7
2026-11-09,Ligue 1,Lille,PSG,1,3,1.1,2.4
2026-11-14,Champions League,Real Madrid,Inter,2,1,2.1,1.3
2026-11-15,Champions League,Bayern Monaco,Arsenal,3,1,2.6,1.1
2026-11-16,Europa League,Porto,Lazio,1,1,1.4,1.2
2026-11-17,Serie B,Palermo,Bari,2,0,1.8,0.7
2026-11-18,Eredivisie,Ajax,PSV,2,2,2.1,2.0
2026-11-19,Brasileirão,Flamengo,Palmeiras,2,1,2.2,1.2
2026-11-20,Primera División,Boca Juniors,River Plate,1,0,1.5,0.9
2026-11-21,Saudi Pro League,Al Hilal,Al Nassr,3,1,2.8,1.2
2026-11-22,Serie A,Lazio,Milan,1,2,1.3,1.8
2026-11-23,Premier League,Liverpool,Man City,2,1,2.2,1.5
2026-11-24,La Liga,Barcellona,Atletico Madrid,3,1,2.5,1.0
2026-11-25,Bundesliga,Bayer Leverkusen,Union Berlino,2,0,2.3,0.6
2026-11-26,Ligue 1,Marsiglia,Lille,1,1,1.4,1.3
2026-11-27,Champions League,PSV,Juventus,1,2,1.2,1.9
2026-11-28,Liga Portugal,Benfica,Sporting CP,2,2,1.9,1.8
2026-11-29,MLS,Inter Miami,LAFC,2,1,2.0,1.4
2026-11-30,Serie A,Fiorentina,Inter,1,2,1.2,1.9
2026-12-01,Serie A,Genoa,Juventus,0,2,0.5,1.8
2026-12-02,Premier League,Brentford,Arsenal,1,2,1.0,1.9
2026-12-03,La Liga,Valencia,Real Madrid,0,3,0.4,2.4
2026-12-04,Bundesliga,Wolfsburg,Lille,1,1,1.3,1.2
2026-12-05,Ligue 1,Nizza,PSG,0,2,0.6,2.1
2026-12-06,Serie B,Bari,Palermo,1,1,1.1,1.2
2026-12-06,Brasileirão,Palmeiras,Flamengo,2,0,2.0,0.8
"""

STORICO_EXTRA_ESEMPIO = """date,league,home,away,home_goals,away_goals,home_xg,away_xg
2026-11-14,Champions League,Real Madrid,Inter,2,1,2.1,1.3
2026-11-15,Champions League,Bayern Monaco,Arsenal,3,1,2.6,1.1
2026-11-16,Europa League,Porto,Lazio,1,1,1.4,1.2
2026-11-17,Serie B,Palermo,Bari,2,0,1.8,0.7
2026-11-18,Eredivisie,Ajax,PSV,2,2,2.1,2.0
2026-11-19,Brasileirão,Flamengo,Palmeiras,2,1,2.2,1.2
2026-11-20,Primera División,Boca Juniors,River Plate,1,0,1.5,0.9
2026-11-21,Saudi Pro League,Al Hilal,Al Nassr,3,1,2.8,1.2
2026-11-22,Serie A,Lazio,Milan,1,2,1.3,1.8
2026-11-23,Premier League,Liverpool,Man City,2,1,2.2,1.5
2026-11-24,La Liga,Barcellona,Atletico Madrid,3,1,2.5,1.0
2026-11-25,Bundesliga,Bayer Leverkusen,Union Berlino,2,0,2.3,0.6
2026-11-26,Ligue 1,Marsiglia,Lille,1,1,1.4,1.3
2026-11-27,Champions League,PSV,Juventus,1,2,1.2,1.9
2026-11-28,Liga Portugal,Benfica,Sporting CP,2,2,1.9,1.8
2026-11-29,MLS,Inter Miami,LAFC,2,1,2.0,1.4
2026-11-30,Serie A,Fiorentina,Inter,1,2,1.2,1.9
2026-12-01,Serie A,Genoa,Juventus,0,2,0.5,1.8
2026-12-02,Premier League,Brentford,Arsenal,1,2,1.0,1.9
2026-12-03,La Liga,Valencia,Real Madrid,0,3,0.4,2.4
2026-12-04,Bundesliga,Wolfsburg,Lille,1,1,1.3,1.2
2026-12-05,Ligue 1,Nizza,PSG,0,2,0.6,2.1
2026-12-06,Serie B,Bari,Palermo,1,1,1.1,1.2
2026-12-06,Brasileirão,Palmeiras,Flamengo,2,0,2.0,0.8
"""

TORNATE_VARIATE = [
    [
        {"id": 101, "league": "Serie A", "date": "2026-12-12", "home": "Napoli", "away": "Atalanta", "esito_reale": ""},
        {"id": 102, "league": "Serie A", "date": "2026-12-13", "home": "Lazio", "away": "Inter", "esito_reale": ""},
        {"id": 103, "league": "Premier League", "date": "2026-12-12", "home": "Chelsea", "away": "Liverpool", "esito_reale": ""},
        {"id": 104, "league": "Premier League", "date": "2026-12-13", "home": "Wolves", "away": "Arsenal", "esito_reale": ""},
        {"id": 105, "league": "La Liga", "date": "2026-12-13", "home": "Atletico Madrid", "away": "Siviglia", "esito_reale": ""},
        {"id": 106, "league": "Bundesliga", "date": "2026-12-13", "home": "Bayer Leverkusen", "away": "Bayern Monaco", "esito_reale": ""},
    ],
    [
        {"id": 201, "league": "Serie A", "date": "2026-12-19", "home": "Juventus", "away": "Milan", "esito_reale": ""},
        {"id": 202, "league": "Serie A", "date": "2026-12-20", "home": "Fiorentina", "away": "Napoli", "esito_reale": ""},
        {"id": 203, "league": "Premier League", "date": "2026-12-19", "home": "Man City", "away": "Liverpool", "esito_reale": ""},
        {"id": 204, "league": "La Liga", "date": "2026-12-20", "home": "Barcellona", "away": "Real Madrid", "esito_reale": ""},
        {"id": 205, "league": "Bundesliga", "date": "2026-12-19", "home": "Wolfsburg", "away": "Bayern Monaco", "esito_reale": ""},
        {"id": 206, "league": "Ligue 1", "date": "2026-12-20", "home": "PSG", "away": "Marsiglia", "esito_reale": ""},
    ],
    [
        {"id": 301, "league": "Serie A", "date": "2026-12-26", "home": "Inter", "away": "Atalanta", "esito_reale": ""},
        {"id": 302, "league": "Serie A", "date": "2026-12-27", "home": "Torino", "away": "Juventus", "esito_reale": ""},
        {"id": 303, "league": "Premier League", "date": "2026-12-26", "home": "Arsenal", "away": "Chelsea", "esito_reale": ""},
        {"id": 304, "league": "La Liga", "date": "2026-12-27", "home": "Valencia", "away": "Atletico Madrid", "esito_reale": ""},
        {"id": 305, "league": "Bundesliga", "date": "2026-12-27", "home": "Union Berlino", "away": "Bayer Leverkusen", "esito_reale": ""},
        {"id": 306, "league": "Ligue 1", "date": "2026-12-27", "home": "Lille", "away": "Nizza", "esito_reale": ""},
    ],
]


@st.cache_data(ttl=900)
def scarica_partite_mondo_live(date_str: str, api_football_key: str = "") -> tuple[list[dict], str]:
    partite = []
    if api_football_key.strip():
        try:
            resp = requests.get(
                "https://v3.football.api-sports.io/fixtures",
                params={"date": date_str},
                headers={"x-apisports-key": api_football_key.strip()},
                timeout=12,
            )
            if resp.status_code == 200:
                data = resp.json().get("response", [])
                for idx, item in enumerate(data, start=1):
                    teams = item.get("teams", {})
                    league = item.get("league", {})
                    home = teams.get("home", {}).get("name")
                    away = teams.get("away", {}).get("name")
                    if home and away:
                        partite.append({
                            "id": 10000 + idx,
                            "league": league.get("name") or "Altro Mondo",
                            "date": date_str,
                            "home": home,
                            "away": away,
                            "esito_reale": "",
                        })
                if partite:
                    return partite, f"Live API-Football ({date_str}): {len(partite)} partite"
        except Exception:
            pass

    try:
        resp_tsdb = requests.get(
            "https://www.thesportsdb.com/api/v1/json/3/eventsday.php",
            params={"d": date_str, "s": "Soccer"},
            timeout=10,
        )
        if resp_tsdb.status_code == 200:
            events = resp_tsdb.json().get("events") or []
            for idx, ev in enumerate(events, start=1):
                home = ev.get("strHomeTeam")
                away = ev.get("strAwayTeam")
                if home and away:
                    partite.append({
                        "id": 20000 + idx,
                        "league": ev.get("strLeague") or "Altro Mondo",
                        "date": ev.get("dateEvent") or date_str,
                        "home": home,
                        "away": away,
                        "esito_reale": "",
                    })
            if partite:
                return partite, f"Feed pubblico ({date_str}): {len(partite)} partite"
    except Exception:
        pass

    return [], f"Nessun feed live disponibile per {date_str}"


def carica_csv_automatico() -> pd.DataFrame:
    if not CSV_AUTO_PATH.exists():
        CSV_AUTO_PATH.write_text(STORICO_CSV_ESTESO, encoding="utf-8")
    try:
        df = pd.read_csv(CSV_AUTO_PATH)
        if df.empty:
            df = pd.read_csv(io.StringIO(STORICO_CSV_ESTESO))
            df.to_csv(CSV_AUTO_PATH, index=False)
    except Exception:
        df = pd.read_csv(io.StringIO(STORICO_CSV_ESTESO))
        df.to_csv(CSV_AUTO_PATH, index=False)

    if "home_xg" not in df.columns:
        df["home_xg"] = df["home_goals"].astype(float)
    if "away_xg" not in df.columns:
        df["away_xg"] = df["away_goals"].astype(float)
    return df


def aggiungi_storico_esempio_nel_csv() -> None:
    df_curr = carica_csv_automatico()
    df_extra = pd.read_csv(io.StringIO(STORICO_EXTRA_ESEMPIO))
    df_unito = pd.concat([df_curr, df_extra], ignore_index=True).drop_duplicates(
        subset=["date", "league", "home", "away"], keep="last"
    )
    df_unito.to_csv(CSV_AUTO_PATH, index=False)


def salva_esito_nel_csv(match: dict, esito: str) -> None:
    if esito not in ("1", "X", "2"):
        return

    gol_mappa = {
        "1": (2, 1, 1.9, 1.0),
        "X": (1, 1, 1.3, 1.3),
        "2": (1, 2, 1.0, 1.9),
    }
    hg, ag, hxg, axg = gol_mappa[esito]

    df_curr = carica_csv_automatico()
    mask = (
        (df_curr["date"].astype(str) == str(match["date"]))
        & (df_curr["league"].astype(str) == str(match["league"]))
        & (df_curr["home"].astype(str) == str(match["home"]))
        & (df_curr["away"].astype(str) == str(match["away"]))
    )

    nuova_riga = {
        "date": str(match["date"]),
        "league": str(match["league"]),
        "home": str(match["home"]),
        "away": str(match["away"]),
        "home_goals": hg,
        "away_goals": ag,
        "home_xg": hxg,
        "away_xg": axg,
    }

    if mask.any():
        for col, val in nuova_riga.items():
            df_curr.loc[mask, col] = val
    else:
        df_curr = pd.concat([df_curr, pd.DataFrame([nuova_riga])], ignore_index=True)

    df_curr.to_csv(CSV_AUTO_PATH, index=False)


with st.sidebar:
    st.header("⚙️ Motore")
    n_ultime = st.slider("Ultime gare", 3, 10, 5)
    n_simulazioni = st.select_slider("Simulazioni", options=[10000, 25000, 30000, 50000], value=30000)
    api_key_input = st.text_input("Chiave API-Football (opzionale)", type="password", key="api_key_fb")
    if st.button("➕ Carica storico extra esempio", use_container_width=True, key="btn_storico_extra"):
        aggiungi_storico_esempio_nel_csv()
        st.rerun()

df_storico = carica_csv_automatico()
st.sidebar.success(f"CSV automatico attivo: {len(df_storico)} partite")

df_storico["date"] = pd.to_datetime(df_storico["date"], errors="coerce")
df_storico = df_storico.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)

if "tornata_idx" not in st.session_state:
    st.session_state.tornata_idx = 0

if "matches" not in st.session_state:
    oggi_str = datetime.now().strftime("%Y-%m-%d")
    live_init, stato_init = scarica_partite_mondo_live(oggi_str, api_key_input)
    st.session_state.matches = live_init if live_init else [dict(x) for x in TORNATE_VARIATE[0]]
    st.session_state.stato_feed = stato_init if live_init else "Tornate interne attive (puoi scaricare Oggi/Domani)"

PARAMETRI_CAMPIONATO = {
    "Serie A": {"base_h": 1.38, "base_a": 1.12, "draw_boost": 1.05, "aggio": 0.94},
    "Premier League": {"base_h": 1.52, "base_a": 1.25, "draw_boost": 0.96, "aggio": 0.94},
    "La Liga": {"base_h": 1.45, "base_a": 1.15, "draw_boost": 1.00, "aggio": 0.94},
    "Bundesliga": {"base_h": 1.62, "base_a": 1.30, "draw_boost": 0.94, "aggio": 0.94},
    "Ligue 1": {"base_h": 1.44, "base_a": 1.16, "draw_boost": 1.01, "aggio": 0.94},
    "Serie B": {"base_h": 1.32, "base_a": 1.05, "draw_boost": 1.08, "aggio": 0.94},
    "Champions League": {"base_h": 1.54, "base_a": 1.24, "draw_boost": 0.97, "aggio": 0.94},
    "Europa League": {"base_h": 1.48, "base_a": 1.18, "draw_boost": 0.99, "aggio": 0.94},
    "Conference League": {"base_h": 1.50, "base_a": 1.16, "draw_boost": 0.98, "aggio": 0.94},
    "Liga Portugal": {"base_h": 1.46, "base_a": 1.14, "draw_boost": 1.00, "aggio": 0.94},
    "Eredivisie": {"base_h": 1.68, "base_a": 1.36, "draw_boost": 0.92, "aggio": 0.94},
    "Brasileirão": {"base_h": 1.45, "base_a": 1.06, "draw_boost": 1.04, "aggio": 0.94},
    "Primera División": {"base_h": 1.36, "base_a": 0.98, "draw_boost": 1.07, "aggio": 0.94},
    "MLS": {"base_h": 1.58, "base_a": 1.22, "draw_boost": 0.96, "aggio": 0.94},
    "Saudi Pro League": {"base_h": 1.60, "base_a": 1.26, "draw_boost": 0.94, "aggio": 0.94},
    "Altro Mondo": {"base_h": 1.42, "base_a": 1.15, "draw_boost": 1.00, "aggio": 0.94},
}

TUTTI_CAMPIONATI = [
    "Serie A", "Premier League", "La Liga", "Bundesliga", "Ligue 1",
    "Serie B", "Champions League", "Europa League", "Conference League",
    "Liga Portugal", "Eredivisie", "Brasileirão", "Primera División",
    "MLS", "Saudi Pro League", "Altro Mondo",
]


def quota_auto(prob: float, aggio: float = 0.94) -> float:
    p_safe = float(np.clip(prob, 0.03, 0.97))
    return round(max(1.02, (1.0 / p_safe) * aggio), 2)


def calcola_metriche(df_m: pd.DataFrame, team: str, ref_date: pd.Timestamp, n_last: int = 5):
    past = df_m[
        (df_m["date"] < ref_date) & ((df_m["home"] == team) | (df_m["away"] == team))
    ].sort_values("date").tail(n_last)

    if past.empty:
        return {"att_h": 1.0, "def_h": 1.0, "att_a": 1.0, "def_a": 1.0, "form": 1.5, "rest": 7}

    weights = np.linspace(0.75, 1.25, len(past))
    weights = weights / weights.sum()

    gf_h, ga_h, gf_a, ga_a, pts, gf_all = [], [], [], [], [], []
    for _, r in past.iterrows():
        if r["home"] == team:
            gf = 0.65 * float(r["home_xg"]) + 0.35 * float(r["home_goals"])
            ga = 0.65 * float(r["away_xg"]) + 0.35 * float(r["away_goals"])
            gf_h.append(gf)
            ga_h.append(ga)
            p = 3 if r["home_goals"] > r["away_goals"] else (1 if r["home_goals"] == r["away_goals"] else 0)
        else:
            gf = 0.65 * float(r["away_xg"]) + 0.35 * float(r["away_goals"])
            ga = 0.65 * float(r["home_xg"]) + 0.35 * float(r["home_goals"])
            gf_a.append(gf)
            ga_a.append(ga)
            p = 3 if r["away_goals"] > r["home_goals"] else (1 if r["away_goals"] == r["home_goals"] else 0)
        gf_all.append(gf)
        pts.append(p)

    rest = max(1, int((ref_date - past["date"].max()).days))
    return {
        "att_h": (np.mean(gf_h) if gf_h else np.mean(gf_all)) / 1.35,
        "def_h": (np.mean(ga_h) if ga_h else np.mean(gf_all)) / 1.35,
        "att_a": (np.mean(gf_a) if gf_a else np.mean(gf_all)) / 1.15,
        "def_a": (np.mean(ga_a) if ga_a else np.mean(gf_all)) / 1.15,
        "form": float(np.average(pts, weights=weights)),
        "rest": rest,
    }


def analizza_match(m: dict, n_sim: int = 30000, n_last: int = 5):
    rng = np.random.default_rng(500 + m["id"])
    ref_date = pd.to_datetime(m["date"])
    camp = PARAMETRI_CAMPIONATO.get(m["league"], {"base_h": 1.42, "base_a": 1.15, "draw_boost": 1.0, "aggio": 0.94})
    aggio = camp["aggio"]

    mh = calcola_metriche(df_storico, m["home"], ref_date, n_last=n_last)
    ma = calcola_metriche(df_storico, m["away"], ref_date, n_last=n_last)

    mod_form_h = 1.0 + 0.07 * (mh["form"] - 1.5)
    mod_form_a = 1.0 + 0.07 * (ma["form"] - 1.5)
    mod_rest_h = 0.93 if mh["rest"] < 4 else 1.0
    mod_rest_a = 0.93 if ma["rest"] < 4 else 1.0

    lam_h = float(np.clip(camp["base_h"] * mh["att_h"] * ma["def_a"] * mod_form_h * mod_rest_h, 0.25, 4.50))
    lam_a = float(np.clip(camp["base_a"] * ma["att_a"] * mh["def_h"] * mod_form_a * mod_rest_a, 0.20, 4.00))

    sim_h = rng.poisson(lam_h, n_sim)
    sim_a = rng.poisson(lam_a, n_sim)

    p1 = float(np.mean(sim_h > sim_a))
    px = float(np.mean(sim_h == sim_a))
    p2 = float(np.mean(sim_h < sim_a))

    px_adj = float(np.clip(px * camp["draw_boost"], 0.05, 0.45))
    resid = 1.0 - px_adj
    tot_12 = max(1e-6, p1 + p2)
    p1_adj = resid * (p1 / tot_12)
    p2_adj = resid * (p2 / tot_12)

    p_1x = p1_adj + px_adj
    p_x2 = px_adj + p2_adj
    p_12 = p1_adj + p2_adj

    tot_gol = sim_h + sim_a
    po15 = float(np.mean(tot_gol > 1.5))
    po25 = float(np.mean(tot_gol > 2.5))
    pu25 = float(np.mean(tot_gol < 2.5))
    pu35 = float(np.mean(tot_gol < 3.5))

    p_gg = float(np.mean((sim_h > 0) & (sim_a > 0)))
    p_ng = 1.0 - p_gg

    risultati_candidati = [
        ("1-0", 1, 0), ("2-0", 2, 0), ("2-1", 2, 1), ("3-0", 3, 0), ("3-1", 3, 1),
        ("0-0", 0, 0), ("1-1", 1, 1), ("2-2", 2, 2),
        ("0-1", 0, 1), ("0-2", 0, 2), ("1-2", 1, 2), ("0-3", 0, 3), ("1-3", 1, 3),
    ]
    risultati_esatti = []
    for label_re, gh, ga in risultati_candidati:
        prob_re = float(np.mean((sim_h == gh) & (sim_a == ga))) * 100
        risultati_esatti.append((label_re, prob_re))
    risultati_esatti.sort(key=lambda item: item[1], reverse=True)
    top_risultati_esatti = risultati_esatti[:5]

    mercati_cauti = {
        "1X": p_1x,
        "X2": p_x2,
        "Over 1.5": po15,
        "Under 3.5": pu35,
    }
    pick = max(mercati_cauti.keys(), key=lambda k: mercati_cauti[k])
    prob = mercati_cauti[pick]
    q_stimata = quota_auto(prob, aggio=aggio)

    return {
        "lam_h": lam_h, "lam_a": lam_a,
        "p1": p1_adj, "px": px_adj, "p2": p2_adj,
        "q1_auto": quota_auto(p1_adj, aggio),
        "qx_auto": quota_auto(px_adj, aggio),
        "q2_auto": quota_auto(p2_adj, aggio),
        "p_1x": p_1x, "p_x2": p_x2, "p_12": p_12,
        "po15": po15, "po25": po25, "pu25": pu25, "pu35": pu35,
        "p_gg": p_gg, "p_ng": p_ng,
        "top_risultati_esatti": top_risultati_esatti,
        "pick": pick, "prob": prob, "q_stimata": q_stimata,
    }


def _render_pills(items: list[tuple[str, str]], highlight_idx: int = 0) -> str:
    pills = []
    for idx, (label, val) in enumerate(items):
        is_top = idx == highlight_idx
        box_cls = "odd-pill-top" if is_top else "odd-pill"
        val_cls = "odd-val-top" if is_top else "odd-val"
        pills.append(
            f'<div class="{box_cls}"><span class="odd-name">{label}</span><span class="{val_cls}">{val}</span></div>'
        )
    return f'<div class="pill-row">{"".join(pills)}</div>'


def mostra_mercati_extra(dati: dict) -> None:
    ou_items = [
        ("Over 1.5", f"{dati['po15']*100:.1f}%"),
        ("Over 2.5", f"{dati['po25']*100:.1f}%"),
        ("Under 2.5", f"{dati['pu25']*100:.1f}%"),
        ("Under 3.5", f"{dati['pu35']*100:.1f}%"),
    ]
    gg_items = [
        ("Gol (GG)", f"{dati['p_gg']*100:.1f}%"),
        ("No Gol (NG)", f"{dati['p_ng']*100:.1f}%"),
    ]
    re_items = [(sc, f"{pr:.1f}%") for sc, pr in dati["top_risultati_esatti"]]

    col_ou, col_gg = st.columns([1.4, 1])
    with col_ou:
        st.markdown(
            f'<div class="market-card"><div class="market-label">📊 Over / Under</div>{_render_pills(ou_items, highlight_idx=-1)}</div>',
            unsafe_allow_html=True,
        )
    with col_gg:
        best_gg = 0 if dati["p_gg"] >= dati["p_ng"] else 1
        st.markdown(
            f'<div class="market-card"><div class="market-label">🎯 Gol / No Gol</div>{_render_pills(gg_items, highlight_idx=best_gg)}</div>',
            unsafe_allow_html=True,
        )
    st.markdown(
        f'<div class="market-card"><div class="market-label">🏆 Risultati Esatti (Top 5)</div>{_render_pills(re_items, highlight_idx=0)}</div>',
        unsafe_allow_html=True,
    )


st.markdown("### 🔎 Cerca qualsiasi partita del mondo")
rc1, rc2, rc3, rc4 = st.columns([2, 2, 2, 1.5])
with rc1:
    cerca_casa = st.text_input("Squadra Casa (qualsiasi squadra)", placeholder="Es. Flamengo, Porto, Boca...", key="c_casa")
with rc2:
    cerca_trasf = st.text_input("Squadra Trasferta (qualsiasi squadra)", placeholder="Es. River, Ajax, Al Hilal...", key="c_trasf")
with rc3:
    cerca_lega = st.selectbox("Campionato / Mondo", TUTTI_CAMPIONATI, key="c_lega")
with rc4:
    cerca_data = st.text_input("Data", value=datetime.now().strftime("%Y-%m-%d"), key="c_data")

if cerca_casa.strip() and cerca_trasf.strip():
    match_ricerca = {
        "id": 999999,
        "league": cerca_lega,
        "date": cerca_data.strip() or datetime.now().strftime("%Y-%m-%d"),
        "home": cerca_casa.strip(),
        "away": cerca_trasf.strip(),
        "esito_reale": "",
    }
    res_ricerca = analizza_match(match_ricerca, n_sim=n_simulazioni, n_last=n_ultime)
    with st.container(border=True):
        st.markdown(f"#### ⚡ Pronostico istantaneo: {match_ricerca['home']} vs {match_ricerca['away']} ({match_ricerca['league']})")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Giocata", res_ricerca["pick"], f"{res_ricerca['prob']*100:.1f}%")
        m2.metric("Quota Auto", f"{res_ricerca['q_stimata']:.2f}", "Calcolata dal modello")
        m3.metric("1X / X2", f"{res_ricerca['p_1x']*100:.1f}% / {res_ricerca['p_x2']*100:.1f}%", f"12: {res_ricerca['p_12']*100:.1f}%")
        m4.metric("Over 1.5 / Under 3.5", f"{res_ricerca['po15']*100:.1f}% / {res_ricerca['pu35']*100:.1f}%", f"xG {res_ricerca['lam_h']:.2f}-{res_ricerca['lam_a']:.2f}")
        st.caption(
            f"Quote stimate 1X2 -> 1: {res_ricerca['q1_auto']:.2f} ({res_ricerca['p1']*100:.1f}%) · "
            f"X: {res_ricerca['qx_auto']:.2f} ({res_ricerca['px']*100:.1f}%) · "
            f"2: {res_ricerca['q2_auto']:.2f} ({res_ricerca['p2']*100:.1f}%)"
        )
        mostra_mercati_extra(res_ricerca)
        if st.button("📌 Aggiungi questa partita alla lista sotto", key="btn_add_ricerca"):
            nid = max([x["id"] for x in st.session_state.matches], default=0) + 1
            st.session_state.matches.append({
                "id": nid,
                "league": match_ricerca["league"],
                "date": match_ricerca["date"],
                "home": match_ricerca["home"],
                "away": match_ricerca["away"],
                "esito_reale": "",
            })
            st.session_state.sel_id = nid
            st.rerun()

st.caption(f"Stato calendario: {st.session_state.get('stato_feed', '')}")

f_col1, f_col2, f_col3, f_col4 = st.columns([2.2, 1, 1, 1.2])
with f_col1:
    filtro_testo = st.text_input("Filtra lista partite per squadra o lega", placeholder="Scrivi nome squadra o campionato...", key="filtro_txt").strip().lower()
with f_col2:
    st.write("")
    if st.button("📅 Oggi", use_container_width=True, key="btn_oggi"):
        d_oggi = datetime.now().strftime("%Y-%m-%d")
        live_m, st_msg = scarica_partite_mondo_live(d_oggi, api_key_input)
        st.session_state.matches = live_m if live_m else [dict(x) for x in TORNATE_VARIATE[st.session_state.tornata_idx]]
        st.session_state.stato_feed = st_msg if live_m else f"Nessun match live per {d_oggi} — mostro tornata"
        st.session_state.pop("sel_id", None)
        st.rerun()
with f_col3:
    st.write("")
    if st.button("⏭️ Domani", use_container_width=True, key="btn_domani"):
        d_dom = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        live_m, st_msg = scarica_partite_mondo_live(d_dom, api_key_input)
        st.session_state.matches = live_m if live_m else [dict(x) for x in TORNATE_VARIATE[st.session_state.tornata_idx]]
        st.session_state.stato_feed = st_msg if live_m else f"Nessun match live per {d_dom} — mostro tornata"
        st.session_state.pop("sel_id", None)
        st.rerun()
with f_col4:
    st.write("")
    if st.button("🎲 Nuova tornata partite", use_container_width=True, key="btn_nuova_tornata"):
        st.session_state.tornata_idx = (st.session_state.tornata_idx + 1) % len(TORNATE_VARIATE)
        st.session_state.matches = [dict(x) for x in TORNATE_VARIATE[st.session_state.tornata_idx]]
        st.session_state.stato_feed = f"Tornata #{st.session_state.tornata_idx + 1} caricata"
        st.session_state.pop("sel_id", None)
        st.rerun()

c1, c2 = st.columns([2.5, 1.5])
with c1:
    lega_attiva = st.radio(
        "Campionato",
        ["Serie A", "Premier League", "La Liga", "Bundesliga", "Ligue 1", "Tutti"],
        horizontal=True,
    )
with c2:
    soglia_target = st.slider("Soglia minima (%)", 50, 95, 65, 5)
    solo_soglia = st.checkbox("Solo >= soglia", value=False)

partite_lega = [
    m for m in st.session_state.matches
    if (lega_attiva == "Tutti" or m["league"] == lega_attiva)
    and (
        not filtro_testo
        or filtro_testo in m["home"].lower()
        or filtro_testo in m["away"].lower()
        or filtro_testo in m["league"].lower()
    )
]

st.divider()
st.markdown("### Tutte le partite (calcolo automatico)")

righe = []
visibili = []
for m in partite_lega:
    r = analizza_match(m, n_sim=n_simulazioni, n_last=n_ultime)
    prob_pct = r["prob"] * 100
    ok = prob_pct >= soglia_target
    if solo_soglia and not ok:
        continue
    visibili.append((m, r))
    top_re = f"{r['top_risultati_esatti'][0][0]} ({r['top_risultati_esatti'][0][1]:.1f}%)"
    righe.append({
        "Data": m["date"],
        "Lega": m["league"],
        "Partita": f"{m['home']} - {m['away']}",
        "Giocata": r["pick"],
        "Prob.": f"{prob_pct:.1f}%",
        "Over 2.5": f"{r['po25']*100:.1f}%",
        "Gol (GG)": f"{r['p_gg']*100:.1f}%",
        "Top RE": top_re,
        "Quota Auto": f"{r['q_stimata']:.2f}",
        "xG": f"{r['lam_h']:.2f} - {r['lam_a']:.2f}",
        "Stato": "✅ OK" if ok else "⚠️ Bassa",
    })

if not visibili:
    st.warning("Nessuna partita sopra soglia con questo filtro.")
else:
    st.dataframe(pd.DataFrame(righe), use_container_width=True, hide_index=True)

    ids_vis = [x[0]["id"] for x in visibili]
    if "sel_id" not in st.session_state or st.session_state.sel_id not in ids_vis:
        st.session_state.sel_id = ids_vis[0]

    cols = st.columns(min(3, len(visibili)))
    for i, (m, r) in enumerate(visibili):
        active = (st.session_state.sel_id == m["id"])
        label = f"{'✅ ' if active else ''}{m['home']} - {m['away']} · {r['pick']}"
        if cols[i % len(cols)].button(label, key=f"b_{m['id']}", use_container_width=True):
            st.session_state.sel_id = m["id"]
            st.rerun()

    m_sel, r_sel = next(x for x in visibili if x[0]["id"] == st.session_state.sel_id)
    st.divider()
    with st.container(border=True):
        st.markdown(f"### {m_sel['home']} vs {m_sel['away']} ({m_sel['league']} · {m_sel['date']})")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Giocata", r_sel["pick"], f"{r_sel['prob']*100:.1f}%")
        k2.metric("Quota Auto", f"{r_sel['q_stimata']:.2f}", "Calcolata dal modello")
        k3.metric("1X / X2", f"{r_sel['p_1x']*100:.1f}% / {r_sel['p_x2']*100:.1f}%", f"12: {r_sel['p_12']*100:.1f}%")
        k4.metric("Over 1.5 / Under 3.5", f"{r_sel['po15']*100:.1f}% / {r_sel['pu35']*100:.1f}%", f"xG {r_sel['lam_h']:.2f}-{r_sel['lam_a']:.2f}")

        st.caption(
            f"Quote stimate 1X2 -> 1: {r_sel['q1_auto']:.2f} ({r_sel['p1']*100:.1f}%) · "
            f"X: {r_sel['qx_auto']:.2f} ({r_sel['px']*100:.1f}%) · "
            f"2: {r_sel['q2_auto']:.2f} ({r_sel['p2']*100:.1f}%)"
        )
        mostra_mercati_extra(r_sel)

        opz = ["", "1", "X", "2"]
        idx_e = opz.index(m_sel.get("esito_reale", "")) if m_sel.get("esito_reale", "") in opz else 0
        es = st.selectbox("Esito reale (aggiorna CSV in automatico)", opz, index=idx_e, key=f"es_{m_sel['id']}")
        if es != m_sel.get("esito_reale", ""):
            m_sel["esito_reale"] = es
            if es in ("1", "X", "2"):
                salva_esito_nel_csv(m_sel, es)
            st.rerun()

with st.expander("➕ Aggiungi partita (solo squadre e data, quote automatiche)"):
    a1, a2, a3 = st.columns(3)
    with a1:
        n_lega = st.selectbox("Campionato", TUTTI_CAMPIONATI, key="nl")
    with a2:
        n_casa = st.text_input("Casa", value="Lazio", key="nc")
    with a3:
        n_trasf = st.text_input("Trasferta", value="Fiorentina", key="nt")
    n_data = st.text_input("Data (YYYY-MM-DD)", value=datetime.now().strftime("%Y-%m-%d"), key="nd")
    if st.button("Aggiungi"):
        nid = max([x["id"] for x in st.session_state.matches], default=0) + 1
        st.session_state.matches.append({
            "id": nid, "league": n_lega, "date": n_data,
            "home": n_casa.strip(), "away": n_trasf.strip(), "esito_reale": ""
        })
        st.session_state.sel_id = nid
        st.rerun()
