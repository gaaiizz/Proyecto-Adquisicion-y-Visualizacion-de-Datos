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


# ---------------------------------------------------------------------------
# BLOC 4 - SECTIONS 5, 6 AND 7: OPENSTREETMAP
# ---------------------------------------------------------------------------

from pathlib import Path
import argparse
import os
import re
import json

NOMINATIM_URL = 'https://nominatim.openstreetmap.org/search'
OSM_POLICY = 'https://operations.osmfoundation.org/policies/nominatim/'
DATA_PATH = Path(__file__).resolve().parent
STAGES = {1: 'Fase de grupos', 2: 'Dieciseisavos', 3: 'Octavos',
          4: 'Cuartos', 5: 'Semifinales', 6: 'Tercer puesto', 7: 'Final'}
COUNTRIES = {'USA': 'us', 'MEX': 'mx', 'CAN': 'ca'}


def extract_stadium_coordinates(excel_path: Path, output_path: Path,
                                endpoint: str = NOMINATIM_URL):
    '''
    Geocodes stadium names using OpenStreetMap's Nominatim Search API.
    Documentation: https://nominatim.org/release-docs/latest/api/Search/
    OSM API v0.6 reads and edits OSM objects; Nominatim searches by name.
    Usage policy: https://operations.osmfoundation.org/policies/nominatim/
    One-time, sequential queries; max 1 request/second, identifiable agent,
    cached results and attribution. Do not schedule repeated bulk requests.
    input:
        - excel_path: Path, Excel with venue_id, stadium_name, city and country
        - output_path: Path, Excel with geocoded results (also used as cache)
        - endpoint: str, configurable Nominatim-compatible endpoint
    return:
        - pd.DataFrame with geographic coordinates and OSM references
    '''
    stadiums = pd.read_excel(excel_path)
    required = ['venue_id', 'stadium_name', 'city', 'country']
    stadiums = stadiums[required].drop_duplicates()
    if stadiums.isna().any().any() or stadiums['venue_id'].duplicated().any():
        raise ValueError('Missing stadium information or conflicting venue IDs')

    # Match the cache against the full input, not just the stadium ID.
    cache = pd.read_excel(output_path) if output_path.exists() else pd.DataFrame()
    results = []
    fields = ['venue_id', 'stadium_name', 'city', 'country', 'latitude',
              'longitude', 'osm_type', 'osm_id', 'display_name', 'source_url']
    errors = []

    for _, stadium in stadiums.iterrows():
        cached = cache
        if not cache.empty:
            for field in required:
                cached = cached[cached[field] == stadium[field]]
            cached = cached.dropna(subset=['latitude', 'longitude'])
        if not cached.empty:
            results.append(cached.iloc[0][fields].to_dict())
            continue

        # Use the local/commercial name in brackets rather than the FIFA label.
        name = str(stadium['stadium_name'])
        match = re.search(r'\((.+)\)', name)
        query_name = match.group(1) if match else name
        country = COUNTRIES.get(str(stadium['country']).upper())
        if country is None:
            raise ValueError(f'Unsupported country: {stadium["country"]}')
        params = {'q': f'{query_name}, {stadium["city"]}', 'format': 'jsonv2',
                  'countrycodes': country, 'limit': 5, 'addressdetails': 1}
        headers = {'User-Agent': os.getenv('OSM_USER_AGENT',
                                         'ICAI-WC2026-course-project/1.0')}
        print('Requesting:', params['q'])
        try:
            response = requests.get(endpoint, params=params, headers=headers,
                                    timeout=25)
            response.raise_for_status()
            # Do not silently use a city, business or unrelated POI.
            candidates = [p for p in response.json()
                          if p.get('type') == 'stadium'
                          and p.get('address', {}).get('country_code') == country]
            if not candidates:
                raise ValueError('No matching stadium; check the name and city')
            location = candidates[0]
            lat = float(location['lat'])
            lon = float(location['lon'])
            if not (14 <= lat <= 84 and -170 <= lon <= -50):
                raise ValueError('Coordinates outside North America')
            results.append({**stadium.to_dict(), 'latitude': lat,
                            'longitude': lon, 'osm_type': location['osm_type'],
                            'osm_id': location['osm_id'],
                            'display_name': location['display_name'],
                            'source_url': response.url})
            # Persist progress so an interrupted run does not repeat queries.
            pd.DataFrame(results, columns=fields).to_excel(output_path, index=False)
        except (requests.RequestException, ValueError, KeyError) as error:
            errors.append(f'{name}: {error}')
            # Stop on server throttling instead of retrying automatically.
            if isinstance(error, requests.HTTPError) and error.response.status_code in (403, 429):
                raise RuntimeError(f'Nominatim refused requests. Consult {OSM_POLICY}') from error
        finally:
            sleep(1.1)

    df = pd.DataFrame(results, columns=fields)
    if errors:
        raise RuntimeError('Unresolved stadiums:\n' + '\n'.join(errors))
    df.to_excel(output_path, index=False)
    print(f'Geocoded stadiums: {len(df)} / {len(stadiums)}')
    return df


def load_stadium_matches(path: Path):
    '''
    Loads the original match dataset and keeps one completed match per ID.
    input:
        - path: Path, semicolon-separated matches_mundial2026.csv
    return:
        - pd.DataFrame with venue_id, stage_id, match_id and goals
    '''
    df = pd.read_csv(path, sep=';', encoding='utf-8-sig')
    columns = ['match_id', 'venue_id', 'stage_id', 'home_score', 'away_score']
    df = df.loc[df['status'].str.strip().str.lower() == 'completed', columns].copy()
    # Ignore duplicate records only if their relevant fields agree.
    df = df.drop_duplicates()
    if df['match_id'].duplicated().any():
        raise ValueError('Conflicting records for the same match ID')
    for column in columns:
        df[column] = pd.to_numeric(df[column], errors='raise')
    if df.isna().any().any() or (df[['home_score', 'away_score']] < 0).any().any():
        raise ValueError('Missing or invalid match data')
    if not df['stage_id'].isin(STAGES).all():
        raise ValueError('Unknown World Cup round')
    # Penalty shoot-out scores are deliberately excluded.
    df['goals'] = df['home_score'] + df['away_score']
    return df[['match_id', 'venue_id', 'stage_id', 'goals']]


def aggregate_stadiums(stadiums: pd.DataFrame, matches: pd.DataFrame,
                       stage: int = None):
    '''
    Aggregates matches and goals by venue for a selected round.
    A left join keeps venues with no matches in the selected round.
    input:
        - stadiums: pd.DataFrame with coordinates
        - matches: pd.DataFrame, validated completed matches
        - stage: int, stage ID, or None for all rounds
    return:
        - pd.DataFrame, one row per stadium with counts and goals
    '''
    if stadiums['venue_id'].duplicated().any():
        raise ValueError('Duplicated stadium ID')
    if not matches['venue_id'].isin(stadiums['venue_id']).all():
        raise ValueError('Some matches have no geocoded stadium')
    if stadiums[['latitude', 'longitude']].isna().any().any():
        raise ValueError('Some stadiums have no coordinates')
    selected = matches if stage is None else matches[matches['stage_id'] == stage]
    counts = selected.groupby('venue_id').agg(
        games=('match_id', 'nunique'), goals=('goals', 'sum')).reset_index()
    df = stadiums.merge(counts, on='venue_id', how='left', validate='one_to_one')
    df[['games', 'goals']] = df[['games', 'goals']].fillna(0).astype(int)
    df['country'] = df['country'].str.upper()
    return df


def stadium_map(df: pd.DataFrame, title: str, max_games: int, max_goals: int):
    '''
    Creates a Plotly bubble map; area represents matches and color goals.
    Venues with zero matches remain visible as gray location markers.
    '''
    import plotly.express as px
    import plotly.graph_objects as go

    played = df[df['games'] > 0]
    inactive = df[df['games'] == 0]
    fig = px.scatter_geo(played, lat='latitude', lon='longitude',
                         hover_name='stadium_name', size='games', color='goals',
                         hover_data={'city': True, 'country': True, 'games': True,
                                     'goals': True, 'latitude': False, 'longitude': False},
                         labels={'games': 'Partidos', 'goals': 'Goles',
                                 'city': 'Ciudad', 'country': 'País'},
                         color_continuous_scale='Blues', range_color=[0, max_goals],
                         size_max=38, scope='north america')
    fig.update_traces(marker={'sizemode': 'area',
                              'sizeref': 2 * max_games / 38 ** 2,
                              'line': {'width': 0.8, 'color': '#0f172a'}})
    if not inactive.empty:
        fig.add_trace(go.Scattergeo(lat=inactive['latitude'], lon=inactive['longitude'],
                                   text=inactive['stadium_name'], name='Sin partidos',
                                   mode='markers', marker={'size': 6, 'color': '#9ca3af'},
                                   hovertemplate='%{text}<br>Partidos: 0<br>Goles: 0<extra></extra>'))
    fig.update_geos(projection_type='equirectangular', lonaxis_range=[-130, -60],
                    lataxis_range=[15, 55], showland=True, landcolor='#f1f5f9',
                    showocean=True, oceancolor='#dbeafe', showlakes=True,
                    lakecolor='#dbeafe', showcountries=True, countrycolor='#94a3b8',
                    showsubunits=True, subunitcolor='#cbd5e1')
    fig.update_layout(title=title, margin={'l': 0, 'r': 0, 't': 45, 'b': 35},
                      height=580, coloraxis_colorbar={'title': 'Goles'},
                      annotations=[{'text': 'Coordenadas: © OpenStreetMap contributors (ODbL)',
                                    'x': 0, 'y': -0.035, 'xref': 'paper', 'yref': 'paper',
                                    'showarrow': False, 'font': {'size': 11}}])
    return fig


def stadium_dashboard(coordinates_path: Path, matches_path: Path):
    '''
    Streamlit dashboard for the World Cup stadium analysis.
    Run: streamlit run apis_code.py -- dashboard
    '''
    import streamlit as st

    st.set_page_config(page_title='Estadios Mundial 2026', layout='wide')
    st.title('Mundial 2026 | Estadios de Norteamérica')
    st.write('El área de cada burbuja indica los partidos y el color los goles.')
    # The dashboard never calls Nominatim; it uses the saved Excel.
    stadiums = pd.read_excel(coordinates_path)
    matches = load_stadium_matches(matches_path)
    total = aggregate_stadiums(stadiums, matches)
    options = {None: 'Todas las rondas', **STAGES}
    stage = st.selectbox('Selecciona la ronda', list(options),
                         format_func=lambda value: options[value])
    df = aggregate_stadiums(stadiums, matches, stage)
    col1, col2, col3 = st.columns(3)
    col1.metric('Partidos', int(df['games'].sum()))
    col2.metric('Goles', int(df['goals'].sum()))
    col3.metric('Estadios con partidos', int((df['games'] > 0).sum()))
    fig = stadium_map(df, options[stage], int(total['games'].max()),
                      int(total['goals'].max()))
    st.plotly_chart(fig, width='stretch')
    st.dataframe(df[['stadium_name', 'city', 'country', 'games', 'goals']]
                 .sort_values(['games', 'goals'], ascending=False)
                 .rename(columns={'stadium_name': 'Estadio', 'city': 'Ciudad',
                                  'country': 'País', 'games': 'Partidos', 'goals': 'Goles'}),
                 hide_index=True, width='stretch')
    st.caption('Marcadores grises: estadio sin partidos en esta ronda. '
               'Goles: marcador local + visitante, sin tandas de penaltis. '
               'Fuente: dataset del proyecto; coordenadas © OpenStreetMap contributors (ODbL).')


def draw_static_stadium_map(df: pd.DataFrame, title: str, max_games: int,
                            max_goals: int, filename: Path, coordinates_only=False):
    '''
    Generates a static version of the map for the slides without a browser.
    Uses the same aggregated data and relative bubble sizes as Plotly.
    The bundled Plotly/Natural Earth TopoJSON supplies the map outlines.
    '''
    import numpy as np
    from matplotlib.patches import Polygon
    from matplotlib.colors import Normalize

    with open(DATA_PATH / 'world_110m.json', encoding='utf-8') as file:
        topology = json.load(file)
    scale = np.array(topology['transform']['scale'])
    translate = np.array(topology['transform']['translate'])
    arcs = [np.cumsum(np.array(arc), axis=0) * scale + translate
            for arc in topology['arcs']]

    def ring(indices):
        parts = [arcs[i] if i >= 0 else arcs[~i][::-1] for i in indices]
        return np.concatenate(parts) if parts else np.empty((0, 2))

    fig, ax = plt.subplots(figsize=(11, 6.1))
    ax.set_facecolor('#dbeafe')
    # Draw country boundaries followed by lakes, clipped to North America.
    for layer, color in [('countries', '#f1f5f9'), ('lakes', '#dbeafe')]:
        for geometry in topology['objects'][layer]['geometries']:
            polygons = ([geometry['arcs']] if geometry['type'] == 'Polygon'
                        else geometry['arcs'])
            for polygon in polygons:
                if polygon:
                    points = ring(polygon[0])
                    if len(points):
                        ax.add_patch(Polygon(points, facecolor=color,
                                             edgecolor='#94a3b8', linewidth=0.55))
    ax.set_xlim(-130, -60)
    ax.set_ylim(15, 55)
    ax.set_aspect('equal')
    ax.set_xlabel('Longitud (°)')
    ax.set_ylabel('Latitud (°)')
    ax.set_title(title, fontsize=15, pad=10)

    if coordinates_only:
        colors = {'USA': '#2563eb', 'MEX': '#059669', 'CAN': '#dc2626'}
        for country, group in df.groupby(df['country'].str.upper()):
            ax.scatter(group.longitude, group.latitude, s=90, color=colors[country],
                       edgecolors='white', linewidths=0.8, label=country, zorder=5)
        ax.legend(loc='lower left', title='País', framealpha=0.95)
    else:
        active = df[df['games'] > 0]
        inactive = df[df['games'] == 0]
        if not inactive.empty:
            ax.scatter(inactive.longitude, inactive.latitude, s=20, color='#9ca3af',
                       label='Sin partidos', zorder=4)
        bubbles = ax.scatter(active.longitude, active.latitude,
                             s=active.games / max_games * 420,
                             c=active.goals, cmap='Blues', norm=Normalize(0, max_goals),
                             edgecolors='#0f172a', linewidths=0.8, zorder=5)
        fig.colorbar(bubbles, ax=ax, label='Goles', shrink=0.83, pad=0.02)
        # Shared size scale across every round.
        for value in (1, 4, max_games):
            ax.scatter([], [], s=value / max_games * 420, facecolor='#bcd7ef',
                       edgecolor='#0f172a', label=f'{value} partido' + ('s' if value != 1 else ''))
        ax.legend(loc='lower left', title='Tamaño: partidos', framealpha=0.95,
                  fontsize=9, labelspacing=0.9)
        # Label the most relevant venues in the static map; the interactive
        # map shows every stadium name on hover.
        highlights = active[(active.games == active.games.max()) |
                            (active.goals == active.goals.max())]
        for _, venue in highlights.iterrows():
            ax.annotate(venue.city, (venue.longitude, venue.latitude),
                        xytext=(7, 10), textcoords='offset points',
                        fontsize=9, fontweight='bold', color='#0f172a',
                        bbox={'facecolor': 'white', 'edgecolor': 'none', 'alpha': 0.8, 'pad': 1},
                        zorder=6)
    fig.text(0.5, 0.015, 'Coordenadas: © OpenStreetMap contributors (ODbL) | '
             'Base: Natural Earth / Plotly', ha='center', fontsize=9)
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.savefig(filename, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)


def export_stadium_figures(coordinates_path: Path, matches_path: Path, folder: Path):
    '''
    Exports Plotly figures and a summary table for the PowerPoint.
    Uses the same values and scale as the dashboard.
    '''
    stadiums = pd.read_excel(coordinates_path)
    matches = load_stadium_matches(matches_path)
    total = aggregate_stadiums(stadiums, matches)
    folder.mkdir(parents=True, exist_ok=True)
    total.to_excel(folder / 'resumen_estadios.xlsx', index=False)
    draw_static_stadium_map(total, 'Localización de los 16 estadios',
                            int(total.games.max()), int(total.goals.max()),
                            folder / 'mapa_coordenadas.png', coordinates_only=True)
    for stage, name, filename in [(None, 'Todas las rondas', 'mapa_total'),
                                  (1, 'Fase de grupos', 'mapa_grupos'),
                                  (2, 'Dieciseisavos', 'mapa_dieci'),
                                  (7, 'Final', 'mapa_final')]:
        df = aggregate_stadiums(stadiums, matches, stage)
        fig = stadium_map(df, name, int(total['games'].max()), int(total['goals'].max()))
        fig.write_html(folder / f'{filename}.html', include_plotlyjs='cdn')
        try:
            fig.write_image(folder / f'{filename}.png', width=1200, height=670, scale=2)
        except Exception as error:
            print(f'Plotly PNG export unavailable; using a static map: {type(error).__name__}')
            draw_static_stadium_map(df, name, int(total.games.max()),
                                    int(total.goals.max()), folder / f'{filename}.png')


def main():
    parser = argparse.ArgumentParser(description='Block 4: football and OpenStreetMap APIs')
    parser.add_argument('mode', nargs='?', choices=['football', 'geocode', 'dashboard', 'figures'],
                        default='football')
    parser.add_argument('--stadiums', type=Path, default=DATA_PATH / 'estadiosWC26.xlsx')
    parser.add_argument('--coordinates', type=Path, default=DATA_PATH / 'coordenadas_estadiosWC26.xlsx')
    parser.add_argument('--matches', type=Path, default=DATA_PATH / 'matches_mundial2026.csv')
    parser.add_argument('--figures', type=Path, default=DATA_PATH / 'graficas')
    args = parser.parse_args()
    if args.mode == 'geocode':
        extract_stadium_coordinates(args.stadiums, args.coordinates,
                                    os.getenv('NOMINATIM_URL', NOMINATIM_URL))
    elif args.mode == 'dashboard':
        stadium_dashboard(args.coordinates, args.matches)
    elif args.mode == 'figures':
        export_stadium_figures(args.coordinates, args.matches, args.figures)
    else:
        # Original football-data.org analysis (sections 3 and 4).
        url = f'{BASE_URL}/competitions/WC/teams'
        api_key = {'X-Auth-Token': getpass('football-data.org token: ')}
        df_wc = extract_birthdates(url, api_key)
        df_leagues = extract_league_players(api_key)
        df_leagues_wc, table, history = analyse_leagues(df_wc, df_leagues)


if __name__ == '__main__':
    main()
