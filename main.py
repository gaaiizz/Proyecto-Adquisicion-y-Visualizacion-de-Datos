from functions_match_phase_1 import read_file_semicolon, read_file_comas, add_missing_data, correct_dates, correct_minor_dates_errors
from functions_players_phase_1 import *
from functions_events_phase_1 import clean_up_events, add_missing_data_events
from constants_4_matches import FILES_SEMICOLON, FILES_COMA
import pandas as pd
from visualizacion_bloque_2 import *
from apis_code import *

BASE_URL = 'https://api.football-data.org/v4'
BIG_FIVE = {'PD': 'La Liga', 'PL': 'Premier League', 'BL1': 'Bundesliga',
            'SA': 'Serie A', 'FL1': 'Ligue 1'}

raw_matches = read_file_semicolon(FILES_SEMICOLON[5]) # DataFrame containing the info from the matches
raw_players = read_file_semicolon(FILES_SEMICOLON[2]) # DataFrame containing the info from the players
raw_events = read_file_semicolon(FILES_SEMICOLON[1]) # DataFrame containing the events

matches = raw_matches.copy()
players = raw_players.copy()
events = raw_events.copy()

matches = add_missing_data(matches) # The data necesary is added
matches = correct_dates(matches) # Formatting dates
matches = correct_minor_dates_errors(matches) # Adjusting minor error in the dates
matches.to_excel(r'C:\Users\adria\OneDrive\Escritorio\Adquisición\Proyecto Colaborativo\entregas\bloque1\salida_fase_1\partidosWC26.xlsx') # Example for the Execution (is missing the actual route for the file)
matches['fecha_partido'] = pd.to_datetime(matches['fecha_partido'])


events = clean_up_events(events)
events = add_missing_data_events(events)
events.to_excel(r'C:\Users\adria\OneDrive\Escritorio\Adquisición\Proyecto Colaborativo\entregas\bloque1\salida_fase_1\eventosWC26.xlsx') # Example for the Execution (is missing the actual route for the file)


players = create_players_df(players)
players = impute_players(players)
players = new_index(players)
players = format_fix_up(players)
players.to_excel(r'C:\Users\adria\OneDrive\Escritorio\Adquisición\Proyecto Colaborativo\entregas\bloque1\salida_fase_1\jugadoresWC26.xlsx') # Example for the Execution (is missing the actual route for the file)

bar_graphic(matches, events)
heat_map(matches, events)
pie_chart(matches, events)
scatter_graphic(players)
bubble_graphic(players)
bloxplot_graphic(events, matches)
referee_index(events, matches)
bar_graphic_players(players)

url = "https://v3.football.api-sports.io/players/profiles"
api_key = {'x-apisports-key': '6a9bea600fa6951622ae30574247ec4f'}

url = f'{BASE_URL}/competitions/WC/teams'
api_key = {'X-Auth-Token': getpass('football-data.org token: ')}

df_wc = extract_birthdates(url, api_key)
df_leagues = extract_league_players(api_key)
df_leagues_wc, table, history = analyse_leagues(df_wc, df_leagues)