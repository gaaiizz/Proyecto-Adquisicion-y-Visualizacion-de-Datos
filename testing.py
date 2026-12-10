from getpass import getpass
from time import sleep

import matplotlib.pyplot as plt
import pandas as pd
import requests
import seaborn as sns
from scipy.stats import chisquare

BASE_URL = 'https://api.football-data.org/v4'
BIG_FIVE = {'PD': 'La Liga', 'PL': 'Premier League', 'BL1': 'Bundesliga',
            'SA': 'Serie A', 'FL1': 'Ligue 1'}


def get_data(full_url: str, key: dict[str, str], params: dict = None):
    '''
    Makes one query to the API respecting the rate limit
    input:
        - full_url: str
        - key: dict[str, str], headers with the API token
        - params: dict, query parameters
    return:
        - dict with the JSON response
    '''
    print('Requesting:', full_url) # Shows the progress
    r = requests.get(full_url, headers=key, params=params, timeout=10)
    r.raise_for_status()
    sleep(6.5) # Free plan: max 10 calls per minute
    return r.json()


def extract_birthdates(url: str, key: dict[str, str]):
    '''
    Extracts the birth dates for every player from the WC 2026 using
    football-data.org and analyses their distribution along the year
    input:
        - url: str, endpoint with the teams of the competition
        - key: dict[str, str], headers with the API token
    return:
        - df_wc: pd.DataFrame with one row per player
    '''
    # One call to get the 48 national teams
    equipos = get_data(url, key, params={'season': 2026})['teams']

    all_players = []

    for equipo in equipos:
        # If the squad is not included, we ask for that team
        squad = equipo.get('squad') or get_data(f"{BASE_URL}/teams/{equipo['id']}", key).get('squad', [])

        if not squad:
            raise RuntimeError(f"No squad available for {equipo['name']}")

        all_players.extend({**player, 'seleccion': equipo['name']} for player in squad)

    jugadores = pd.DataFrame(all_players) # transforming data into a DataFrame

    # Renaming so its easier to index
    jugadores.rename(columns={
    'id':'id_jugador',
    'name':'nombre',
    'dateOfBirth':'fecha_nacimiento',
    'nationality':'nacionalidad',
    'position':'posicion'
    }, inplace=True)

    # Transforming the birth dates into datetime
    jugadores['fecha_nacimiento'] = pd.to_datetime(jugadores['fecha_nacimiento'], format="%Y-%m-%d", errors="coerce")

    jugadores.drop_duplicates(subset='id_jugador', inplace=True)
    df_wc = jugadores.copy()

    birth_dates = df_wc['fecha_nacimiento'].dropna()

    # Players born in each calendar quarter
    counts = birth_dates.dt.quarter.value_counts().reindex([1, 2, 3, 4], fill_value=0)

    # Chi-square test against births spread evenly over the days of the year
    expected = pd.Series([90.25, 91, 92, 92], index=counts.index) / 365.25 * counts.sum()
    _, p_value = chisquare(counts, expected)

    print(f'Teams: {len(equipos)} | Players: {len(df_wc)} | With birth date: {len(birth_dates)}')
    print(pd.DataFrame({'players': counts, 'percentage': (counts / counts.sum() * 100).round(1)}))
    print(f'Chi-square p-value: {p_value:.4f}')

    # Continuous position in [0, 4): [0, 1) -> Q1 (early year), [3, 4) -> Q4 (late year)
    day_of_year = birth_dates.dt.dayofyear - 1
    quarterly_pos = (day_of_year / 365.25) * 4.0

    # Exact share of players born in Q1 vs Q4 (calendar quarters)
    prob_q1 = counts[1] / counts.sum()
    prob_q4 = counts[4] / counts.sum()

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

    return df_wc


def extract_league_players(key: dict[str, str], season: int = 2025):
    '''
    Extracts the players of every club in the five big leagues
    input:
        - key: dict[str, str]
        - season: int, starting year (2025 is the season before the World Cup)
    return:
        - pd.DataFrame with columns id_jugador, club and liga
    '''
    all_players = []

    for code, league in BIG_FIVE.items():
        url = f'{BASE_URL}/competitions/{code}/teams'
        try:
            equipos = get_data(url, key, params={'season': season})['teams']
        except requests.HTTPError as error:
            if error.response.status_code != 403: raise
            # Past seasons may be blocked in the free plan
            print(f'{league}: season {season} not available, using the current one')
            equipos = get_data(url, key)['teams']

        for equipo in equipos:
            # If the squad is not included, we ask for that club
            squad = equipo.get('squad') or get_data(f"{BASE_URL}/teams/{equipo['id']}", key).get('squad', [])

            if not squad: print(f"Warning: no squad for {equipo['name']}")

            all_players.extend({'id_jugador': player['id'], 'club': equipo['name'], 'liga': league} for player in squad)

    if not all_players:
        raise RuntimeError('The API returned no squads')

    return pd.DataFrame(all_players).drop_duplicates(subset='id_jugador')


def analyse_leagues(df_wc: pd.DataFrame, df_leagues: pd.DataFrame):
    '''
    Analyses in which leagues the World Cup players play and compares it with
    the previous World Cups
    input:
        - df_wc: pd.DataFrame, World Cup players
        - df_leagues: pd.DataFrame, players of the five big leagues
    return:
        - df: World Cup players with their league
        - table: players per national team and league
        - history: comparison 2018, 2022 and 2026
    '''
    # Keeping every World Cup player, matched or not
    df = df_wc.merge(df_leagues, on='id_jugador', how='left')
    df['liga'] = df['liga'].fillna('Other')

    order = list(BIG_FIVE.values()) + ['Other']
    counts = df['liga'].value_counts().reindex(order, fill_value=0)

    # Players of each national team in each league
    table = pd.crosstab(df['seleccion'], df['liga']).reindex(columns=order, fill_value=0)

    # Comparison with the previous World Cups
    history = pd.DataFrame(
        {'total': [736, 831, len(df)],
        'big_five': [385, 417, counts.drop('Other').sum()]},
        index=['2018', '2022', '2026'])
    history['percentage'] = (history['big_five'] / history['total'] * 100).round(1)

    print(counts, table, history, sep='\n\n')

    # Graph 1: players per league
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    bars = ax.bar(counts.index, counts.values, color=['#2563eb'] * 5 + ['#cbd5e1'])
    ax.bar_label(bars)
    ax.set_ylabel('Players')
    ax.set_title('World Cup 2026 players per league')
    plt.tight_layout()
    plt.show()

    # Graph 2: distribution of each national team (100% stacked bars)
    share = table.div(table.sum(axis=1), axis=0) * 100
    share = share.sort_values('Other', ascending=False)
    ax = share.plot(kind='barh', stacked=True, figsize=(10, 12), width=0.8,
                    color=['#dc2626', '#7c3aed', '#f59e0b', '#2563eb', '#059669', '#cbd5e1'])
    ax.set_xlim(0, 100)
    ax.set_xlabel('% of the squad')
    ax.set_ylabel('')
    ax.set_title('League distribution by national team')
    ax.legend(title='League', bbox_to_anchor=(1.01, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig('leagues_by_team.png', dpi=200, bbox_inches='tight') # Full image
    plt.show()

    # Graph 3: evolution across World Cups
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.8))
    history[['total', 'big_five']].plot(kind='bar', ax=ax1, rot=0, color=['#cbd5e1', '#2563eb'])
    ax1.set_title('Number of players')
    for container in ax1.containers:
        ax1.bar_label(container)

    bars = ax2.bar(history.index, history['percentage'], color='#2563eb')
    ax2.bar_label(bars, fmt='%.1f%%')
    ax2.set_ylim(0, 100)
    ax2.set_title('Share playing in the five big leagues')
    plt.tight_layout()
    plt.show()

    return df, table, history


if __name__ == '__main__':
    url = f'{BASE_URL}/competitions/WC/teams'
    api_key = {'X-Auth-Token': getpass('football-data.org token: ')}
    df_wc = extract_birthdates(url, api_key)

    df_leagues = extract_league_players(api_key)
    df_leagues_wc, table, history = analyse_leagues(df_wc, df_leagues)