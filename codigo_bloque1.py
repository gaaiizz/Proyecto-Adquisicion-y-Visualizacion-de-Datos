import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np
import re
from functions_match_phase_1 import read_file_semicolon, read_file_comas

# List containing the name of the CSV separated by semicolons
FILES_SEMICOLON = ['2026match_lineups.csv', '2026match_register.csv', '2026player_stats.csv', '2026squads_and_players.csv', 'index_referees.csv', 'matches_mundial2026.csv', 'worldcup_venues.csv']

# List containing the name of the CSV separated by comas
FILES_COMA = ['2001eurocopa_fem_stats.csv', '2026nationalteams.csv', 'matches_mundial202.csv', 'tournament_stages.csv']

# Regex Expresions to clean the dates (capturing groups being used)

REGEX_EXPRESIONS = [
    r'([0-3]?[0-9])/([0-1][0-9])/(2026)',                       # 1: DD/MM/YYYY -> \3-\2-\1
    r'([0-1]?[0-9])-([0-3]?[0-9])-(2026)',                      # 2: MM-DD-YYYY -> \3-\1-\2
    r'([0-3]?[0-9])\s([A-Za-z]+)\s(2026)',                      # 3: DD Month YYYY
    r'([A-Za-z]+)\s([0-3]?[0-9]),\s(2026)',                     # 4: Month DD, YYYY
    r'([0-3]?[0-9])-([A-Za-z]{3})-(26)',                        # 5: DD-Mon-YY
    r'(2026)-([0-1]?[0-9])-([0-3]?[0-9])',                      # 6: YYYY-MM-DD (Order Desidered)
    r'([0-3]?[0-9])\.([0-1]?[0-9])\.(2026)',                    # 7: DD.MM.YYYY
    r'([A-Za-z]{3})\s([0-3]?[0-9])\s(2026)',                    # 8: Mon DD YYYY
    r'(2026)(\d{2})(\d{2})',                                    # 9: YYYYMMDD
    r'([0-3]?[0-9])\s(de)?\s([A-Za-z]+)\s(de)?\s(2026)',        # 10: DD de Month de YYYY
    r'([0-1]?[0-9])/([0-3]?[0-9])/(2026)'                       # 11: MM/DD/YYY
]

CORRECTION_REGEX = [
    r'(2026)-(1[0-2])-(\d{2})',
    r'(2026)-(06|07)-(\d)$'
]

def read_file_semicolon(file:str) -> 'pd.DataFrame':

    '''
    Goal: Save the data from a CSV separated by semicolons into a pandas dataframe
    input: file:str (contains the relative path of the file to save)
    return: pd.dataframe
    '''

    return pd.read_csv(file, delimiter = ';', encoding='utf-8') 

def read_file_comas(file:str) -> 'pd.DataFrame':

    '''
    Goal: Save the data from a CSV separated by comas into a pandas dataframe
    input: file:str (contains the relative path of the file to save)
    return: pd.dataframe
    '''

    return pd.read_csv(file, delimiter = ',', encoding='utf-8') 

def draw_histogram(df:pd.DataFrame) -> None:
    pass

def add_missing_data(matches:pd.DataFrame) -> pd.DataFrame:

    '''
    Goal: Given the match DataFrame, add all the necesary info from auxiliary files
    input: matches (pd.DataFrame)
    return: pd.DataFrame
    '''
    
    # Only the colums necesary are kept
    matches.drop(
        columns=[
            "kickoff_time_utc",
            "status",
            "home_xg",
            "away_xg",
            "player_of_the_match_id",
            "capacidad_estadio_pct",
            "clima",
        ], inplace=True
    )

    # Droping any duplicate value
    matches.drop_duplicates(inplace=True)
    
    # Locating any NaN value
    matches['referee_id'] = matches['referee_id'].fillna(0)
    matches['away_penalty_score'] = matches['away_penalty_score'].fillna(0)
    matches['home_penalty_score'] = matches['home_penalty_score'].fillna(0)

    # Adjusting the odd values
    matches['away_penalty_score'] = matches['away_penalty_score'] / 10
    matches['home_penalty_score'] = matches['home_penalty_score'] / 10

    # Transforming float into int so the match can be later done
    matches['referee_id'] = matches['referee_id'].astype('int')
    matches['away_penalty_score'] = matches['away_penalty_score'].astype('int')
    matches['home_penalty_score'] = matches['home_penalty_score'].astype('int')
    

    # To extract the city and the country of a match, is needed the world cup venues, 
    wc_venues = read_file_semicolon(FILES_SEMICOLON[-1])
    wc_venues.drop_duplicates(inplace=True) # Duplicates must be deleted

    #To extract the stage, is needed the id of each stage,
    stages = read_file_comas(FILES_COMA[-1])
    stages.drop_duplicates(inplace=True)

    # To extract the teams, the national team id is needed,
    national_team = read_file_comas(FILES_COMA[1])
    national_team.drop_duplicates(inplace=True)

    # To extract the referee, the id is needed
    referees = read_file_semicolon(FILES_SEMICOLON[4])
    referees.drop_duplicates(inplace=True)

    # Droping unecessary colums
    needed_venues_data = wc_venues.drop(columns=[
                'capacity',
                'elevation_meters',
                'fecha_inauguracion',
                'superficie_cesped']
                )

    needed_referee_data = referees.drop(columns=[
    'country',
    'avg_cards_per_game',
    'referee_id.1']
    )

    needed_stage_data = stages.drop(columns = [
        'is_knockout',
        'num_partidos',
        'fecha_inicio_fase'
    ])

    needed_national_teams_data = national_team.drop(columns = [
        'fifa_code',
        'group_letter',
        'confederation',
        'fifa_ranking_pre_tournament',
        'elo_rating',
        'manager_name'
    ])

    # renaming so the merge can be properly done
    needed_national_teams_data = needed_national_teams_data.rename(columns={'team_id':'home_team_id'})

    matches = pd.merge(matches, needed_venues_data, on='venue_id', how='left') # Adding venue data 
    matches = pd.merge(matches, needed_referee_data, on='referee_id', how='left') # Adding referees data
    matches = pd.merge(matches, needed_stage_data, on='stage_id', how='left') # Adding stages data
    matches = pd.merge(matches, needed_national_teams_data, on='home_team_id', how='left') # Adding the national home team name

    # renaming so the merge can be properly done
    needed_national_teams_data = needed_national_teams_data.rename(columns={'home_team_id':'away_team_id'})

    matches = pd.merge(matches, needed_national_teams_data, on='away_team_id', how='left') # Adding the national home team name
    
    # Removing any unecessary info
    matches.drop(columns=['venue_id', 'referee_id', 'stage_id', 'home_team_id', 'away_team_id'], inplace=True) # There is no need to keep the venue id no more
    matches = matches.rename(columns={'name':'referee_name'}) # Renaming the column for clearer display
    matches = matches.rename(columns={'team_name_x':'home_team'}) # Renaming the column for clearer display
    matches = matches.rename(columns={'team_name_y':'away_team'}) # Renaming the column for clearer display
    matches = matches.set_index('match_id') # Setting the match id as the index

    # matches = matches.reorder_levels([0, 10, 6, 7, 8, 11, 12, 1, 2])
    
    # Defining the new order for the matches DataFrame
    new_order = [
    'date',            # -> fecha_partido
    'stage_name',      # -> ronda
    'stadium_name',    # -> estadio
    'city',            # -> ciudad_partido
    'country',         # -> pais_partido
    'home_team',     # -> seleccion_local
    'away_team',     # -> seleccion_visitante
    'home_score',      # -> marcador_local
    'away_score',      # -> marcador_visitante
    'result_type',     # -> prorroga
    'home_penalty_score',    # -> penalty_local
    'away_penalty_score',    # -> penalty_visitante
    'referee_name'     # -> arbitro_partido
]

    # Reordering the DataFrame according to the defined order
    matches = matches[new_order]

    # Renaming the columns in Spanish
    matches.rename(columns={'stage_name': 'ronda'}, inplace=True)
    matches.rename(columns={'stadium_name': 'estadio'}, inplace=True)
    matches.rename(columns={'city': 'ciudad_partido'}, inplace=True)
    matches.rename(columns={'country': 'pais_partido'}, inplace=True)
    matches.rename(columns={'home_team': 'seleccion_local'}, inplace=True)
    matches.rename(columns={'away_team': 'seleccion_visitante'}, inplace=True)
    matches.rename(columns={'home_score': 'marcador_local'}, inplace=True)
    matches.rename(columns={'away_score': 'marcador_visitante'}, inplace=True)
    matches.rename(columns={'result_type': 'prorroga'}, inplace=True)
    matches.rename(columns={'home_penalty_score': 'penalty_local'}, inplace=True)
    matches.rename(columns={'away_penalty_score': 'penalty_visitante'}, inplace=True)
    matches.rename(columns={'referee_name': 'arbitro_partido'}, inplace=True)

    # Ensuring the sails are in capital letters
    matches['pais_partido'] = matches['pais_partido'].str.upper()

    # Adjusting extra-time 
    matches['prorroga'] = matches['prorroga'].replace('Regular', 'No')
    matches['prorroga'] = matches['prorroga'].replace('AET', 'Sí')
    matches['prorroga'] = matches['prorroga'].replace('Penalties', 'Sí')

    return matches


def correct_dates(matches: pd.DataFrame) -> pd.DataFrame:
    formatted_dates = []  # List containing all the data frames with the formatted dates

    for i, expression in enumerate(REGEX_EXPRESIONS):
        pattern = re.compile(expression)  # Pattern so the extraction can be done
        filtered_dates = matches["date"].str.extract(pattern)  # Extracting coincidences
        filtered_dates.dropna(inplace=True)  # Droping any nule value

        # Day - Month - Year
        if i == 0 or i == 6:
            filtered_dates["reconstructed_date"] = format_dates_day_month_year(filtered_dates)
            formatted_dates.append(filtered_dates)

        # Month - Day - Year
        elif i == 1:
            filtered_dates["reconstructed_date"] = format_dates_month_day_year(filtered_dates)
            formatted_dates.append(filtered_dates)

        # Day - Month(str) - Year
        elif i == 2:
            filtered_dates["reconstructed_date"] = format_dates_day_month_str_year(filtered_dates)
            formatted_dates.append(filtered_dates)

        # Month (str) - Day - Year
        elif i == 3:
            filtered_dates["reconstructed_date"] = format_dates_month_str_day_year(filtered_dates)
            formatted_dates.append(filtered_dates)

        # Day - Month(str + shortened) - Year
        elif i == 4:
            filtered_dates["reconstructed_date"] = format_dates_month_str_shortened_day_year(filtered_dates)
            formatted_dates.append(filtered_dates)

        # YYYY-MM-DD
        elif i == 5:
            filtered_dates["reconstructed_date"] = format_dates_iso(filtered_dates)
            formatted_dates.append(filtered_dates)

        # Mon DD YYYY
        elif i == 7:
            filtered_dates["reconstructed_date"] = format_dates_day_month_str_shortened_year(filtered_dates)
            formatted_dates.append(filtered_dates)

        # YYYYMMDD
        elif i == 8:
            filtered_dates["reconstructed_date"] = format_dates_no_separation(filtered_dates)
            formatted_dates.append(filtered_dates)

        # DD de Month de YYYY
        elif i == 9:
            filtered_dates["reconstructed_date"] = format_dates_text(filtered_dates)
            formatted_dates.append(filtered_dates)

    reconstructed_dates = pd.concat(formatted_dates).sort_index()

    matches = pd.merge(matches, reconstructed_dates, on="match_id", how="left")
    matches['date'], matches['reconstructed_date'] = matches['reconstructed_date'], matches['date']
    matches.drop(columns=['reconstructed_date', 0, 1 ,2, 4], inplace=True)
    matches.rename(columns={'date':'fecha_partido'}, inplace=True)
    
    return matches

def format_dates_day_month_year(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from DD-MM-YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''
    dates[2] = dates[2].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[2] + "-" + dates[1] + "-" + dates[0])

def format_dates_month_day_year(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from MM-DD-YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''
    dates[2] = dates[2].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[2] + "-" + dates[0] + "-" + dates[1])

def format_dates_day_month_str_year(dates:pd.DataFrame) -> pd.DataFrame:

    '''
    Goal: Format a date from DD-Month-YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''

    month_to_number = {"June": "06", "July": "07"}
    dates[1] = dates[1].map(month_to_number)
    dates[2] = dates[2].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[2] + "-" + dates[1] + "-" + dates[0])

def format_dates_month_str_day_year(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from Month-DD-YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''

    month_to_number = {"June": "06", "July": "07"}
    dates[0] = dates[0].map(month_to_number)
    dates[2] = dates[2].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[2] + "-" + dates[0] + "-" + dates[1])

def format_dates_month_str_shortened_day_year(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from DD-Month(shortened)-YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''
    month_to_number = {"jun": "06", "jul": "07"}
    dates[1] = dates[1].map(month_to_number)
    dates[2] = dates[2].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[2] + "-" + dates[1] + "-" + dates[0])

def format_dates_day_month_str_shortened_year(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from DD-Month(shortened)-YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''
    month_to_number = {"jun": "06", "jul": "07"}
    dates[0] = dates[0].str.lower().map(month_to_number)
    dates[2] = dates[2].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[2] + "-" + dates[0] + "-" + dates[1])

def format_dates_no_separation(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from YYYYMMDD to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''
    dates[0] = dates[0].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[0] + "-" + dates[1] + "-" + dates[2])

def format_dates_text(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from DD de MONTH de YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''

    dates.drop(columns=[1,3], inplace=True)
    month_to_number = {"junio": "06", "julio": "07"}
    dates[2] = dates[2].str.lower().map(month_to_number)
    dates[4] = dates[4].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits

    return (dates[4] + "-" + dates[2] + "-" + dates[0])

def format_dates_iso(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from ISO to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''
    dates[0] = dates[0].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[0] + "-" + dates[1] + "-" + dates[2])

def correct_minor_dates_errors(matches:pd.DataFrame) -> pd.DataFrame:

    '''
    Goal: Format minor errors on the dates after the previus formatting
    Input: matches: pd.DataFrame
    Return: pd.DataFrame
    '''

    formatted_dates = []

    for i, expression in enumerate(CORRECTION_REGEX):
        pattern = re.compile(expression)  # Pattern so the extraction can be done
        filtered_dates = matches["fecha_partido"].str.extract(pattern)  # Extracting coincidences
        filtered_dates.dropna(inplace=True)  # Droping any nule value

        # YYYY-MM-DD
        if i == 0: filtered_dates['reconstructed_dates'] = (filtered_dates[0] + '-' + filtered_dates[2] + '-' + filtered_dates[1])

        # Missing 0 on the day
        else: 
                filtered_dates[2] = '0' + filtered_dates[2].astype(str)
                filtered_dates['reconstructed_dates'] = (filtered_dates[0] + '-' + filtered_dates[1] + '-' + filtered_dates[2])

        formatted_dates.append(filtered_dates)
        

    # Concatenating the formatted dates from de DataFrames and sorting by index
    reconstruced_dates = pd.concat(formatted_dates).sort_index()
    indexes = list(reconstruced_dates.index)

    # Adjusting to the correct position
    for i in indexes: 
        matches.loc[i, 'fecha_partido'] = reconstruced_dates.loc[i, 'reconstructed_dates']
        reconstruced_dates.loc[i ,'reconstructed_dates'] = matches.loc[i ,'fecha_partido']

    # matches['fecha_partido'] = pd.to_datetime(matches['fecha_partido'])


    return matches

def clean_up_events(events:pd.DataFrame) -> pd.DataFrame:

    """
    Goal: Given a pd.DataFrame, manipulate the nule values so the information is complete
    Input: events: pd.Dataframe
    Return: pd.Dataframe
    """


    print(f'Events original size: {events.shape}')

    events = events.drop_duplicates() # Deleting the exact duplicates

    events.loc[(events['minute'] < 0) | (events['minute'] > 130)] = np.nan # Setting to NaN minute register impossible
    events['minute'] = events['minute'].interpolate(method='linear') # Interpolating using the mean of the neighbours
    events['minute'] = events['minute'].round(0)

    # Filling with the previous if the minute is less than 90 match ID
    mask_menos_90 = events['minute'].shift(1) < 120
    events.loc[mask_menos_90, 'match_id'] = events['match_id'].ffill()

    # Filling with the following match ID
    events['match_id'] = events['match_id'].bfill()

    events = delete_duplicate_entries(events) # Deleting entries with more than an entry

    events.loc[events['event_id'] < 0, 'event_id'] = np.nan # Setting to NaN any negative event id

    events['event_id'] = events['event_id'].interpolate(method='linear') # Interpolating using the mean of the neighbours

    events['event_type'] = events['event_type'].fillna(events['event_type'].mode()[0]) # Filling the event nules using the mode

    events = events.dropna(subset=['player_id']) # Dropping the nule values of the player_id (2%)

    events = events.dropna(subset=['team_id']) # Dropping the nule values of the team_id (2%)

    print(f'Events after clean-up size: {events.shape}')

    return events

def delete_duplicate_entries(events: pd.DataFrame) -> None:

    """
    Goal: Delete the exact duplicates from a DataFrame
    Input: events: pd.DataFrame
    Return: pd.DataFrame
    """

    value_count = events['event_id'].value_counts() 
    duplicated_values = value_count[value_count > 1].index # Extract only the indexes of the event id duplicated

    for i in duplicated_values:

        # Row linked to the same event id
        filas_del_evento = events[events['event_id'] == i]

        # Searching for invalid minute range
        invalid = filas_del_evento[
            (filas_del_evento['minute'] < 0) | (filas_del_evento['minute'] > 120)
        ]

        # Delating the invalid rows by index
        events = events.drop(invalid.index)

    return events

def add_missing_data_events(events:pd.DataFrame) -> pd.DataFrame:

    """
    Goal: Add the missing information to the DataFrame events
    Input: events: pd.Dataframe
    Return: pd.Dataframe
    """

    players_df = read_file_semicolon(FILES_SEMICOLON[2]) # Info from the players
    players_df = players_df[['player_id', 'player_name']] # Keeping only the columns of interest
    players_df['player_name'] = players_df['player_name'].str.title() # Setting every letter starting by capital

    # Dict for replacement
    replacement = {'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
                'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U',
                'ñ': 'n', 'Ñ': 'N'
                } # Puedes incluir la ñ si lo necesitas

    # Apply the change vectorized
    players_df['player_name'] = players_df['player_name'].str.replace(replacement, regex=False)


    events = pd.merge(events, players_df, on='player_id', how ='left')
    events.drop(columns=['player_id'], inplace=True) # Droping the column with no use

    national_team = read_file_comas(FILES_COMA[1]) # Info from the national teams
    national_team.drop_duplicates(inplace=True)


    national_team.dropna(subset=['team_id', 'team_name'], inplace=True)

    national_team_df = national_team[['team_id', 'team_name']] # Keeping only the columns of interest 

    events = pd.merge(events, national_team_df, on='team_id', how='left')
    events.drop(columns=['team_id'], inplace=True) # Droping the column with no use
        
    events.set_index('event_id', inplace=True) # Setting event_id as the index of the df

    # Renaming according to the asked titles
    events.rename(columns={
        'minute':'minuto_evento',
        'match_id':'index_partido',
        'event_type':'tipo_evento',
        'player_name':'nombre_jugador',
        'team_name':'seleccion_evento'
    }, inplace=True)

    # Setting the order as stated in the guideline
    new_order = [
        'minuto_evento',
        'index_partido',
        'nombre_jugador',
        'tipo_evento',
        'seleccion_evento'
    ]

    events = events[new_order]

    return events

def read_file_semicolon(file:str) -> 'pd.DataFrame':

    '''
    Goal: Save the data from a CSV separated by semicolons into a pandas dataframe
    input: file:str (contains the relative path of the file to save)
    return: pd.dataframe
    '''

    return pd.read_csv(file, delimiter = ';', encoding='utf-8') 

def read_file_comas(file:str) -> 'pd.DataFrame':

    '''
    Goal: Save the data from a CSV separated by comas into a pandas dataframe
    input: file:str (contains the relative path of the file to save)
    return: pd.dataframe
    '''

    return pd.read_csv(file, delimiter = ',', encoding='utf-8') 

def draw_histogram(df:pd.DataFrame) -> None:
    pass

def add_missing_data(matches:pd.DataFrame) -> pd.DataFrame:

    '''
    Goal: Given the match DataFrame, add all the necesary info from auxiliary files
    input: matches (pd.DataFrame)
    return: pd.DataFrame
    '''
    
    # Only the colums necesary are kept
    matches.drop(
        columns=[
            "kickoff_time_utc",
            "status",
            "home_xg",
            "away_xg",
            "player_of_the_match_id",
            "capacidad_estadio_pct",
            "clima",
        ], inplace=True
    )

    # Droping any duplicate value
    matches.drop_duplicates(inplace=True)
    
    # Locating any NaN value
    matches['referee_id'] = matches['referee_id'].fillna(0)
    matches['away_penalty_score'] = matches['away_penalty_score'].fillna(0)
    matches['home_penalty_score'] = matches['home_penalty_score'].fillna(0)

    # Adjusting the odd values
    matches['away_penalty_score'] = matches['away_penalty_score'] / 10
    matches['home_penalty_score'] = matches['home_penalty_score'] / 10

    # Transforming float into int so the match can be later done
    matches['referee_id'] = matches['referee_id'].astype('int')
    matches['away_penalty_score'] = matches['away_penalty_score'].astype('int')
    matches['home_penalty_score'] = matches['home_penalty_score'].astype('int')
    

    # To extract the city and the country of a match, is needed the world cup venues, 
    wc_venues = read_file_semicolon(FILES_SEMICOLON[-1])
    wc_venues.drop_duplicates(inplace=True) # Duplicates must be deleted

    #To extract the stage, is needed the id of each stage,
    stages = read_file_comas(FILES_COMA[-1])
    stages.drop_duplicates(inplace=True)

    # To extract the teams, the national team id is needed,
    national_team = read_file_comas(FILES_COMA[1])
    national_team.drop_duplicates(inplace=True)

    # To extract the referee, the id is needed
    referees = read_file_semicolon(FILES_SEMICOLON[4])
    referees.drop_duplicates(inplace=True)

    # Droping unecessary colums
    needed_venues_data = wc_venues.drop(columns=[
                'capacity',
                'elevation_meters',
                'fecha_inauguracion',
                'superficie_cesped']
                )

    needed_referee_data = referees.drop(columns=[
    'country',
    'avg_cards_per_game',
    'referee_id.1']
    )

    needed_stage_data = stages.drop(columns = [
        'is_knockout',
        'num_partidos',
        'fecha_inicio_fase'
    ])

    needed_national_teams_data = national_team.drop(columns = [
        'fifa_code',
        'group_letter',
        'confederation',
        'fifa_ranking_pre_tournament',
        'elo_rating',
        'manager_name'
    ])

    # renaming so the merge can be properly done
    needed_national_teams_data = needed_national_teams_data.rename(columns={'team_id':'home_team_id'})

    matches = pd.merge(matches, needed_venues_data, on='venue_id', how='left') # Adding venue data 
    matches = pd.merge(matches, needed_referee_data, on='referee_id', how='left') # Adding referees data
    matches = pd.merge(matches, needed_stage_data, on='stage_id', how='left') # Adding stages data
    matches = pd.merge(matches, needed_national_teams_data, on='home_team_id', how='left') # Adding the national home team name

    # renaming so the merge can be properly done
    needed_national_teams_data = needed_national_teams_data.rename(columns={'home_team_id':'away_team_id'})

    matches = pd.merge(matches, needed_national_teams_data, on='away_team_id', how='left') # Adding the national home team name
    
    # Removing any unecessary info
    matches.drop(columns=['venue_id', 'referee_id', 'stage_id', 'home_team_id', 'away_team_id'], inplace=True) # There is no need to keep the venue id no more
    matches = matches.rename(columns={'name':'referee_name'}) # Renaming the column for clearer display
    matches = matches.rename(columns={'team_name_x':'home_team'}) # Renaming the column for clearer display
    matches = matches.rename(columns={'team_name_y':'away_team'}) # Renaming the column for clearer display
    matches = matches.set_index('match_id') # Setting the match id as the index

    # matches = matches.reorder_levels([0, 10, 6, 7, 8, 11, 12, 1, 2])
    
    # Defining the new order for the matches DataFrame
    new_order = [
    'date',            # -> fecha_partido
    'stage_name',      # -> ronda
    'stadium_name',    # -> estadio
    'city',            # -> ciudad_partido
    'country',         # -> pais_partido
    'home_team',     # -> seleccion_local
    'away_team',     # -> seleccion_visitante
    'home_score',      # -> marcador_local
    'away_score',      # -> marcador_visitante
    'result_type',     # -> prorroga
    'home_penalty_score',    # -> penalty_local
    'away_penalty_score',    # -> penalty_visitante
    'referee_name'     # -> arbitro_partido
]

    # Reordering the DataFrame according to the defined order
    matches = matches[new_order]

    # Renaming the columns in Spanish
    matches.rename(columns={'stage_name': 'ronda'}, inplace=True)
    matches.rename(columns={'stadium_name': 'estadio'}, inplace=True)
    matches.rename(columns={'city': 'ciudad_partido'}, inplace=True)
    matches.rename(columns={'country': 'pais_partido'}, inplace=True)
    matches.rename(columns={'home_team': 'seleccion_local'}, inplace=True)
    matches.rename(columns={'away_team': 'seleccion_visitante'}, inplace=True)
    matches.rename(columns={'home_score': 'marcador_local'}, inplace=True)
    matches.rename(columns={'away_score': 'marcador_visitante'}, inplace=True)
    matches.rename(columns={'result_type': 'prorroga'}, inplace=True)
    matches.rename(columns={'home_penalty_score': 'penalty_local'}, inplace=True)
    matches.rename(columns={'away_penalty_score': 'penalty_visitante'}, inplace=True)
    matches.rename(columns={'referee_name': 'arbitro_partido'}, inplace=True)

    # Ensuring the sails are in capital letters
    matches['pais_partido'] = matches['pais_partido'].str.upper()

    # Adjusting extra-time 
    matches['prorroga'] = matches['prorroga'].replace('Regular', 'No')
    matches['prorroga'] = matches['prorroga'].replace('AET', 'Sí')
    matches['prorroga'] = matches['prorroga'].replace('Penalties', 'Sí')

    return matches


def correct_dates(matches: pd.DataFrame) -> pd.DataFrame:
    formatted_dates = []  # List containing all the data frames with the formatted dates

    for i, expression in enumerate(REGEX_EXPRESIONS):
        pattern = re.compile(expression)  # Pattern so the extraction can be done
        filtered_dates = matches["date"].str.extract(pattern)  # Extracting coincidences
        filtered_dates.dropna(inplace=True)  # Droping any nule value

        # Day - Month - Year
        if i == 0 or i == 6:
            filtered_dates["reconstructed_date"] = format_dates_day_month_year(filtered_dates)
            formatted_dates.append(filtered_dates)

        # Month - Day - Year
        elif i == 1:
            filtered_dates["reconstructed_date"] = format_dates_month_day_year(filtered_dates)
            formatted_dates.append(filtered_dates)

        # Day - Month(str) - Year
        elif i == 2:
            filtered_dates["reconstructed_date"] = format_dates_day_month_str_year(filtered_dates)
            formatted_dates.append(filtered_dates)

        # Month (str) - Day - Year
        elif i == 3:
            filtered_dates["reconstructed_date"] = format_dates_month_str_day_year(filtered_dates)
            formatted_dates.append(filtered_dates)

        # Day - Month(str + shortened) - Year
        elif i == 4:
            filtered_dates["reconstructed_date"] = format_dates_month_str_shortened_day_year(filtered_dates)
            formatted_dates.append(filtered_dates)

        # YYYY-MM-DD
        elif i == 5:
            filtered_dates["reconstructed_date"] = format_dates_iso(filtered_dates)
            formatted_dates.append(filtered_dates)

        # Mon DD YYYY
        elif i == 7:
            filtered_dates["reconstructed_date"] = format_dates_day_month_str_shortened_year(filtered_dates)
            formatted_dates.append(filtered_dates)

        # YYYYMMDD
        elif i == 8:
            filtered_dates["reconstructed_date"] = format_dates_no_separation(filtered_dates)
            formatted_dates.append(filtered_dates)

        # DD de Month de YYYY
        elif i == 9:
            filtered_dates["reconstructed_date"] = format_dates_text(filtered_dates)
            formatted_dates.append(filtered_dates)

    reconstructed_dates = pd.concat(formatted_dates).sort_index()

    matches = pd.merge(matches, reconstructed_dates, on="match_id", how="left")
    matches['date'], matches['reconstructed_date'] = matches['reconstructed_date'], matches['date']
    matches.drop(columns=['reconstructed_date', 0, 1 ,2, 4], inplace=True)
    matches.rename(columns={'date':'fecha_partido'}, inplace=True)
    
    return matches

def format_dates_day_month_year(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from DD-MM-YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''
    dates[2] = dates[2].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[2] + "-" + dates[1] + "-" + dates[0])

def format_dates_month_day_year(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from MM-DD-YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''
    dates[2] = dates[2].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[2] + "-" + dates[0] + "-" + dates[1])

def format_dates_day_month_str_year(dates:pd.DataFrame) -> pd.DataFrame:

    '''
    Goal: Format a date from DD-Month-YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''

    month_to_number = {"June": "06", "July": "07"}
    dates[1] = dates[1].map(month_to_number)
    dates[2] = dates[2].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[2] + "-" + dates[1] + "-" + dates[0])

def format_dates_month_str_day_year(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from Month-DD-YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''

    month_to_number = {"June": "06", "July": "07"}
    dates[0] = dates[0].map(month_to_number)
    dates[2] = dates[2].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[2] + "-" + dates[0] + "-" + dates[1])

def format_dates_month_str_shortened_day_year(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from DD-Month(shortened)-YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''
    month_to_number = {"jun": "06", "jul": "07"}
    dates[1] = dates[1].map(month_to_number)
    dates[2] = dates[2].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[2] + "-" + dates[1] + "-" + dates[0])

def format_dates_day_month_str_shortened_year(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from DD-Month(shortened)-YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''
    month_to_number = {"jun": "06", "jul": "07"}
    dates[0] = dates[0].str.lower().map(month_to_number)
    dates[2] = dates[2].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[2] + "-" + dates[0] + "-" + dates[1])

def format_dates_no_separation(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from YYYYMMDD to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''
    dates[0] = dates[0].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[0] + "-" + dates[1] + "-" + dates[2])

def format_dates_text(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from DD de MONTH de YYYY to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''

    dates.drop(columns=[1,3], inplace=True)
    month_to_number = {"junio": "06", "julio": "07"}
    dates[2] = dates[2].str.lower().map(month_to_number)
    dates[4] = dates[4].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits

    return (dates[4] + "-" + dates[2] + "-" + dates[0])

def format_dates_iso(dates:pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Format a date from ISO to YYYY-MM-DD
    input: dates:pd.DataFrame
    return: pd.DataFrame
    '''
    dates[0] = dates[0].apply(lambda x: '20' + x if len(str(x)) == 2 else x)  # Ensure year has 4 digits
    return (dates[0] + "-" + dates[1] + "-" + dates[2])

def correct_minor_dates_errors(matches:pd.DataFrame) -> pd.DataFrame:

    '''
    Goal: Format minor errors on the dates after the previus formatting
    Input: matches: pd.DataFrame
    Return: pd.DataFrame
    '''

    formatted_dates = []

    for i, expression in enumerate(CORRECTION_REGEX):
        pattern = re.compile(expression)  # Pattern so the extraction can be done
        filtered_dates = matches["fecha_partido"].str.extract(pattern)  # Extracting coincidences
        filtered_dates.dropna(inplace=True)  # Droping any nule value

        # YYYY-MM-DD
        if i == 0: filtered_dates['reconstructed_dates'] = (filtered_dates[0] + '-' + filtered_dates[2] + '-' + filtered_dates[1])

        # Missing 0 on the day
        else: 
                filtered_dates[2] = '0' + filtered_dates[2].astype(str)
                filtered_dates['reconstructed_dates'] = (filtered_dates[0] + '-' + filtered_dates[1] + '-' + filtered_dates[2])

        formatted_dates.append(filtered_dates)
        

    # Concatenating the formatted dates from de DataFrames and sorting by index
    reconstruced_dates = pd.concat(formatted_dates).sort_index()
    indexes = list(reconstruced_dates.index)

    # Adjusting to the correct position
    for i in indexes: 
        matches.loc[i, 'fecha_partido'] = reconstruced_dates.loc[i, 'reconstructed_dates']
        reconstruced_dates.loc[i ,'reconstructed_dates'] = matches.loc[i ,'fecha_partido']

    # matches['fecha_partido'] = pd.to_datetime(matches['fecha_partido'])


    return matches



def create_players_df(players: pd.DataFrame) -> pd.DataFrame:
    """
    Goal: Create the players DataFrame by merging the CSV files and selecting the required columns
    Input: players: pd.DataFrame
    Return: pd.DataFrame
    """

    # Read the additional CSV files
    squads_and_players = pd.read_csv("2026squads_and_players.csv", sep = ";", encoding="utf-8")
    national_teams = pd.read_csv("2026nationalteams.csv", sep = ",", encoding="utf-8")

    # Remove unnecessary or already existing columns from squads_and_players, drop duplicates, and merge with players
    squads_and_players.drop(columns=["international_goals", "player_name", "team_id", "position"], inplace=True)
    squads_and_players.drop_duplicates(inplace=True)
    players = pd.merge(players, squads_and_players, on="player_id", how="left")
    print(players.columns)

    # Remove unnecessary or already existing columns from national_teams, drop duplicates, and merge with players
    national_teams.drop(columns=["fifa_code", "group_letter", "confederation", "fifa_ranking_pre_tournament", "elo_rating", "manager_name"], inplace=True)
    national_teams.drop_duplicates(inplace=True) # Remove duplicate rows
    national_teams.dropna(subset=["team_id"], inplace=True) # Remove rows without a team ID because this column is used for the merge
    players = pd.merge(players, national_teams, on="team_id", how="left")

    # Rename the columns 
    players.rename(columns={
        "player_name": "nombre_jugador",
        "team_name": "seleccion_nacional",
        "club_team": "club_jugador",
        "caps": "partidos_seleccion",
        "position": "posicion",
        "market_value_eur": "valor_mercado",
        "matches_played": "partidos_jugados",
        "minutes_played": "minutos_jugados",
        "goals": "goles",
        "assists": "asistencias",
        "shots": "tiros",
        "yellow_cards": "tarjetas_amarillas",
        "red_cards" : "tarjetas_rojas",
        "saves": "paradas",
        "goals_conceded": "goles_concedidos",
        "average_rating": "calificacion_media"
    }, inplace=True)

    # Remove the remaining unnecessary columns from players
    players.drop(columns=["player_id", "matches_started", "shots_on_target", "own_goals", "clean_sheets", "penalty_goals"], inplace=True)

    # Remove the "Unnamed: 18" column because all its values are missing
    players.drop(columns=["Unnamed: 18"], inplace=True)

    return players

def impute_market_value_bymean(players: pd.DataFrame) -> pd.DataFrame: 
    """
    Goal: Fill missing market values using the mean of players from the same national team
    Input: players: pd.DataFrame
    Return: pd.DataFrame
    """

    print("-Valores ausentes en valor mercado antes de la imputación:", players["valor_mercado"].isna().sum())

    # players[players['valor_mercado'] == 0] = np.nan
    
    national_team_means = players.groupby("seleccion_nacional")["valor_mercado"].transform("mean")
    players["valor_mercado"] = players["valor_mercado"].fillna(national_team_means)

    print("-Valores ausentes en valor mercado después de la imputación con la media por selección:", players["valor_mercado"].isna().sum())

    return players


def imputeFWD_by_regress(players: pd.DataFrame, forwards: pd.DataFrame, player_columns: list) -> pd.DataFrame:
    """
    Goal: Estimate missing average ratings for forwards using linear regression
    Input: players: pd.DataFrame, forwards: pd.DataFrame, player_columns: list
    Return: pd.DataFrame
    """

    # Remove rows with missing predictor columns or average ratings. Regression needs complete examples to learn
        
    training_data = forwards.dropna(subset =player_columns + ["calificacion_media"])

    # Train the model to learn the relationship between goals, assists, yellow cards, red cards, and average rating.
    # .fit(X, y): x contains the predictor variables in player_columns; y is the target variable, calificacion_media

    x = training_data[player_columns]
    y = training_data["calificacion_media"]

    model = LinearRegression().fit(x,y)

    missing_rows = forwards.loc[
        forwards["calificacion_media"].isna()
        & forwards[player_columns].notna().all(axis=1)
    ]

    if not missing_rows.empty:
        predictions = model.predict(missing_rows[player_columns])

        players.loc[missing_rows.index, "calificacion_media"] = predictions

    return players


def imputeDEF_by_regress(players: pd.DataFrame, defenders: pd.DataFrame, player_columns: list) -> pd.DataFrame:
    """
    Goal: Estimate missing average ratings for defenders using linear regression
    Input: players: pd.DataFrame, defenders: pd.DataFrame, player_columns: list
    Return: pd.DataFrame
    """

    # Remove rows with missing predictor columns or average ratings. Regression needs complete examples to learn

    player_columns = ["goles", "asistencias", "tarjetas_amarillas", "tarjetas_rojas"]
    training_data = defenders.dropna(subset= player_columns + ["calificacion_media"])

    # Train the model to learn the relationship between goals, assists, yellow cards, red cards, and average rating.
    # .fit(X, y): x contains the predictor variables in player_columns; y is the target variable, calificacion_media

    x = training_data[player_columns]
    y = training_data["calificacion_media"]

    model = LinearRegression().fit(x,y)

    missing_rows = defenders.loc[
        defenders["calificacion_media"].isna()
        & defenders[player_columns].notna().all(axis=1)
    ]

    if not missing_rows.empty:
        predictions = model.predict(missing_rows[player_columns])

        players.loc[missing_rows.index, "calificacion_media"] = predictions

    return players


def imputeMID_by_regress(players: pd.DataFrame, midfielders: pd.DataFrame, player_columns: list) -> pd.DataFrame:
    """
    Goal: Estimate missing average ratings for midfielders using linear regression
    Input: players: pd.DataFrame, midfielders: pd.DataFrame, player_columns: list
    Return: pd.DataFrame
    """

    # Remove rows with missing predictor columns or average ratings. Regression needs complete examples to learn

    player_columns = ["goles", "asistencias", "tarjetas_amarillas", "tarjetas_rojas"]
    training_data = midfielders.dropna(subset= player_columns + ["calificacion_media"])

    # Train the model to learn the relationship between goals, assists, yellow cards, red cards, and average rating.
    # .fit(X, y): x contains the predictor variables in player_columns; y is the target variable, calificacion_media

    x = training_data[player_columns]
    y = training_data["calificacion_media"]

    model = LinearRegression().fit(x,y)

    missing_rows = midfielders.loc[
        midfielders["calificacion_media"].isna()
        & midfielders[player_columns].notna().all(axis=1)
    ]

    if not missing_rows.empty:
        predictions = model.predict(missing_rows[player_columns])

        players.loc[missing_rows.index, "calificacion_media"] = predictions

    return players


def imputeGK_by_regress(players: pd.DataFrame, goalkeepers: pd.DataFrame, goalkeeper_columns: list) -> pd.DataFrame:
    """
    Goal: Estimate missing average ratings for goalkeepers using linear regression
    Input: players: pd.DataFrame, goalkeepers: pd.DataFrame, goalkeeper_columns: list
    Return: pd.DataFrame
    """

    # Remove rows with missing goalkeeper predictor columns or average ratings. Regression needs complete examples to learn 

    goalkeeper_columns = ["tarjetas_amarillas", "paradas", "goles_concedidos"]
    training_data = goalkeepers.dropna(subset= goalkeeper_columns + ["calificacion_media"])

    # Train the model to learn the relationship between yellow cards, saves, goals conceded, and average rating.
    # .fit(X, y): x contains the predictor variables in goalkeeper_columns; y is the target variable, calificacion_media

    x = training_data[goalkeeper_columns]
    y = training_data["calificacion_media"]

    model = LinearRegression().fit(x,y)

    missing_rows = goalkeepers.loc[
        goalkeepers["calificacion_media"].isna()
        & goalkeepers[goalkeeper_columns].notna().all(axis=1)
    ]

    if not missing_rows.empty:
        predictions = model.predict(missing_rows[goalkeeper_columns])

        players.loc[missing_rows.index, "calificacion_media"] = predictions

    return players


def impute_calificacion_media_by_regress(players: pd.DataFrame) -> pd.DataFrame:
    """
    Goal: Complete missing average ratings using a separate regression model for each position
    Input: players: pd.DataFrame
    Return: pd.DataFrame
    """

    print("-Valores ausentes en calificacion_media antes de la imputacion", players["calificacion_media"].isna().sum())

    # Split the DataFrame according to player positions
    forwards = players.loc[players["posicion"] == "FWD"].copy() 
    defenders = players.loc[players["posicion"] == "DEF"].copy()
    midfielders = players.loc[players["posicion"] == "MID"].copy()
    goalkeepers = players.loc[players["posicion"] == "GK"].copy()

    # Define the regression columns: the same ones for defenders, forwards, and midfielders, and different ones for goalkeepers
    player_columns = ["goles", "asistencias", "tarjetas_amarillas", "tarjetas_rojas"]
    goalkeeper_columns = ["tarjetas_amarillas", "paradas", "goles_concedidos"]

    # Create a separate model for each position and use it for imputation
    players = imputeFWD_by_regress(players, forwards, player_columns)
    players = imputeDEF_by_regress(players, defenders, player_columns)
    players = imputeMID_by_regress(players, midfielders, player_columns)
    players = imputeGK_by_regress(players, goalkeepers, goalkeeper_columns)

    print("-Valores ausentes en calificacion_media después de la imputacion por regresión", players["calificacion_media"].isna().sum())

    return players


def new_index(players: pd.DataFrame) -> pd.DataFrame:
    """
    Goal: Set the player name as the DataFrame index
    Input: players: pd.DataFrame
    Return: pd.DataFrame
    """
    
    return players.set_index("nombre_jugador")


def impute_players(players: pd.DataFrame) -> pd.DataFrame: 
    """
    Goal: Fill missing match statistics for players with zero minutes, then impute market values and average ratings
    Input: players: pd.DataFrame
    Return: pd.DataFrame
    """

    # Fill missing values with zero for players who played zero minutes
    columns_to_impute = [
        "goles",
        "asistencias",
        "tiros",
        "tarjetas_amarillas",
        "tarjetas_rojas",
    ]

    print(players[columns_to_impute].isna().sum())
    players.loc[players["minutos_jugados"] == 0, columns_to_impute] = players.loc[players["minutos_jugados"] == 0, columns_to_impute].fillna(0)
    print(players[columns_to_impute].isna().sum())

    # We do not fill the remaining missing saves and goals_conceded values, as grouping by position shows
    # that the missing values belong to outfield players, which makes sense because these statistics are associated with goalkeepers.

    # Fill missing player market values using the mean of their national team
    players = impute_market_value_bymean(players)

    # Fill missing average ratings using the linear regression model for each position
    players = impute_calificacion_media_by_regress(players) 


    return players

def format_fix_up(players: pd.DataFrame) -> pd.DataFrame:
    '''
    Goal: Fix the format for the exportation of the DataFrame
    Input: players: pd.DataFrame
    Return: pd.DataFrame
    '''

    players['calificacion_media'] = players['calificacion_media'].round(2) # Adjusting the decimal numbers to 2 
    players['valor_mercado'] = players['valor_mercado'].round(2) # Adjusting the decimal numbers to 2
    players.drop(columns='team_id', inplace=True)
    return players

if __name__ == '__main__':

    # The excel exportation is commented so the code can be run
    
    matches = read_file_semicolon(FILES_SEMICOLON[5]) # DataFrame containing the info from the matches
    players = read_file_semicolon(FILES_SEMICOLON[2]) # DataFrame containing the info from the players
    events = read_file_semicolon(FILES_SEMICOLON[1]) # DataFrame containing the events


    matches = add_missing_data(matches) # The data necesary is added
    matches = correct_dates(matches) # Formatting dates
    matches = correct_minor_dates_errors(matches) # Adjusting minor error in the dates
    # matches.to_excel(r'\partidosWC26.xlsx') # Example for the Execution (is missing the actual route for the file)
    matches['fecha_partido'] = pd.to_datetime(matches['fecha_partido'])


    events = clean_up_events(events)
    events = add_missing_data_events(events)
    # events.to_excel(r'\eventosWC26.xlsx') # Example for the Execution (is missing the actual route for the file)


    players = create_players_df(players)
    players = impute_players(players)
    players = new_index(players)
    players = format_fix_up(players)
    # players.to_excel(r'\jugadoresWC26.xlsx') # Example for the Execution (is missing the actual route for the file)´
