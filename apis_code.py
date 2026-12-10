import requests 
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from constants_4_matches import WORLD_CUP_TEAMS
from time import sleep

def extract_birthdates(url: str, key:dict[str]):
    '''
    Extracts the birth dates for every player from the WC 2026
    input:
        - url: str
        - keys: dict[str]
    return:
        -
    '''

    page = 1
    all_players = []

    while True:
        params = {'page':page}
        r = requests.get(url, headers=key, params=params, timeout=10)
        r.raise_for_status()
        datos = r.json()
        all_players.extend(datos['response'])
        page += 1 
        if page > datos['paging']['total']: break
        sleep(0.5) # Avoiding the constant calling to the API
    

    jugadores = pd.json_normalize(all_players) # transforming data into a DataFrame
    # Dropping all unncessary columns
    jugadores.drop(columns=[
        'player.name', 
        'player.birth.place', 
        'player.birth.country', 
        'player.number', 
        'player.photo', 
        'player.weight', 
        'player.height',
        'player.age'
        ], 
        inplace=True)

    # Renaming so its easier to index
    jugadores.rename(columns={
    'player.id':'id_jugador',
    'player.firstname':'nombre',
    'player.lastname':'apellido',
    'player.birth.date':'fecha_nacimiento',
    'player.nationality':'nacionalidad',
    'player.position':'posicion'
    }, inplace=True)

    # Transforming the birth dates into datetime
    jugadores['fecha_nacimiento'] = pd.to_datetime(jugadores['fecha_nacimiento'], format="%Y-%m-%d",errors="coerce")

    jugadores.drop_duplicates(subset='id_jugador', inplace=True)
    df_wc = jugadores[jugadores['nacionalidad'].isin(WORLD_CUP_TEAMS)].copy()

    birth_dates = df_wc['fecha_nacimiento']

    # Continuous position in [0, 4): [0, 1) -> Q1 (early year), [3, 4) -> Q4 (late year)
    day_of_year = birth_dates.dt.dayofyear - 1
    quarterly_pos = (day_of_year / 365.25) * 4.0

    # Empirical probability mass in Q1 vs Q4
    prob_q1 = (quarterly_pos < 1.0).mean()
    prob_q4 = (quarterly_pos >= 3.0).mean()

    fig, ax = plt.subplots(figsize=(8.5, 4.8))

    # Density histogram + KDE curve
    sns.histplot(
        quarterly_pos,
        bins=12,
        stat="density",
        color="#cbd5e1",
        edgecolor="white",
        alpha=0.45,
        ax=ax,
        label="Histogram (density)",
    )
    kde_line = sns.kdeplot(
        quarterly_pos,
        bw_adjust=0.7,
        color="#0f172a",
        linewidth=2.2,
        ax=ax,
        label="KDE density",
    ).get_lines()[0]

    # Shade Early Year (Q1: [0, 1]) vs Late Year (Q4: [3, 4]) under the KDE curve
    x_kde, y_kde = kde_line.get_data()

    mask_early = (x_kde >= 0.0) & (x_kde <= 1.0)
    mask_late = (x_kde >= 3.0) & (x_kde <= 4.0)

    ax.fill_between(
        x_kde[mask_early],
        y_kde[mask_early],
        color="#2563eb",
        alpha=0.28,
        label=f"Early year / Q1: {prob_q1:.1%}",
    )
    ax.fill_between(
        x_kde[mask_late],
        y_kde[mask_late],
        color="#dc2626",
        alpha=0.28,
        label=f"Late year / Q4: {prob_q4:.1%}",
    )

    for boundary in [1, 2, 3]:
        ax.axvline(boundary, color="#64748b", linestyle="--", linewidth=1)

    ax.set_xlim(0, 4)
    ax.set_xticks([0.5, 1.5, 2.5, 3.5])
    ax.set_xticklabels(["Q1\n(Jan-Mar)", "Q2\n(Apr-Jun)", "Q3\n(Jul-Sep)", "Q4\n(Oct-Dec)"])
    ax.set_ylabel("Density")
    ax.set_title(
        f"Birth date density: Early year ({prob_q1:.1%}) vs. Late year ({prob_q4:.1%})"
    )
    ax.legend(loc="upper right")
    plt.tight_layout()
    plt.show()