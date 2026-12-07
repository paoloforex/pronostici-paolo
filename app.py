import io
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="pronostici Paolo", page_icon="⚽", layout="wide")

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

st.markdown("## ⚽ pronostici Paolo")
st.caption("Calcolo automatico di probabilità, quote stimate e giocate caute. Nessuna quota da inserire a mano.")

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
"""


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

df_storico = carica_csv_automatico()
st.sidebar.success(f"CSV automatico attivo: {len(df_storico)} partite")

df_storico["date"] = pd.to_datetime(df_storico["date"], errors="coerce")
df_storico = df_storico.dropna(subset=["date"]).sort_values("date").reset_index(drop=True)

if "matches" not in st.session_state:
    st.session_state.matches = [
        {"id": 1, "league": "Serie A", "date": "2026-12-12", "home": "Milan", "away": "Parma", "esito_reale": ""},
        {"id": 2, "league": "Serie A", "date": "2026-12-12", "home": "Inter", "away": "Napoli", "esito_reale": ""},
        {"id": 3, "league": "Serie A", "date": "2026-12-13", "home": "Atalanta", "away": "Juventus", "esito_reale": ""},
        {"id": 4, "league": "Premier League", "date": "2026-12-12", "home": "Arsenal", "away": "Man City", "esito_reale": ""},
        {"id": 5, "league": "Premier League", "date": "2026-12-13", "home": "Liverpool", "away": "Chelsea", "esito_reale": ""},
        {"id": 6, "league": "La Liga", "date": "2026-12-13", "home": "Real Madrid", "away": "Barcellona", "esito_reale": ""},
    ]

PARAMETRI_CAMPIONATO = {
    "Serie A": {"base_h": 1.38, "base_a": 1.12, "draw_boost": 1.05, "aggio": 0.94},
    "Premier League": {"base_h": 1.52, "base_a": 1.25, "draw_boost": 0.96, "aggio": 0.94},
    "La Liga": {"base_h": 1.45, "base_a": 1.15, "draw_boost": 1.00, "aggio": 0.94},
    "Bundesliga": {"base_h": 1.62, "base_a": 1.30, "draw_boost": 0.94, "aggio": 0.94},
    "Ligue 1": {"base_h": 1.44, "base_a": 1.16, "draw_boost": 1.01, "aggio": 0.94},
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


def mostra_mercati_extra(dati: dict) -> None:
    re_testo = " · ".join([f"**{sc}** ({pr:.1f}%)" for sc, pr in dati["top_risultati_esatti"]])
    st.caption(
        f"Over/Under -> Over 1.5: {dati['po15']*100:.1f}% · Over 2.5: {dati['po25']*100:.1f}% · "
        f"Under 2.5: {dati['pu25']*100:.1f}% · Under 3.5: {dati['pu35']*100:.1f}%"
    )
    st.caption(f"Gol / No Gol -> Gol (GG): {dati['p_gg']*100:.1f}% · No Gol (NG): {dati['p_ng']*100:.1f}%")
    st.caption(f"Risultati esatti top -> {re_testo}")


st.markdown("### 🔎 Cerca qualsiasi partita del mondo")
rc1, rc2, rc3, rc4 = st.columns([2, 2, 2, 1.5])
with rc1:
    cerca_casa = st.text_input("Squadra Casa (qualsiasi squadra)", placeholder="Es. Flamengo, Porto, Boca...", key="c_casa")
with rc2:
    cerca_trasf = st.text_input("Squadra Trasferta (qualsiasi squadra)", placeholder="Es. River, Ajax, Al Hilal...", key="c_trasf")
with rc3:
    cerca_lega = st.selectbox("Campionato / Mondo", TUTTI_CAMPIONATI, key="c_lega")
with rc4:
    cerca_data = st.text_input("Data", value="2026-12-13", key="c_data")

if cerca_casa.strip() and cerca_trasf.strip():
    match_ricerca = {
        "id": 999999,
        "league": cerca_lega,
        "date": cerca_data.strip() or "2026-12-13",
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

filtro_testo = st.text_input("Filtra lista partite per squadra o lega", placeholder="Scrivi nome squadra o campionato...", key="filtro_txt").strip().lower()

c1, c2 = st.columns([2.5, 1.5])
with c1:
    lega_attiva = st.radio(
        "Campionato",
        ["Serie A", "Premier League", "La Liga", "Bundesliga", "Ligue 1", "Tutti"],
        horizontal=True,
    )
with c2:
    soglia_target = st.slider("Soglia minima (%)", 50, 95, 75, 5)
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
    righe.append({
        "Data": m["date"],
        "Lega": m["league"],
        "Partita": f"{m['home']} - {m['away']}",
        "Giocata": r["pick"],
        "Prob.": f"{prob_pct:.1f}%",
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
    n_data = st.text_input("Data (YYYY-MM-DD)", value="2026-12-13", key="nd")
    if st.button("Aggiungi"):
        nid = max([x["id"] for x in st.session_state.matches], default=0) + 1
        st.session_state.matches.append({
            "id": nid, "league": n_lega, "date": n_data,
            "home": n_casa.strip(), "away": n_trasf.strip(), "esito_reale": ""
        })
        st.session_state.sel_id = nid
        st.rerun()
