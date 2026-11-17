import pandas as pd
import matplotlib.pyplot as plt
from constants_4_matches import FILES_SEMICOLON, FILES_COMA, REGEX_EXPRESIONS, CORRECTION_REGEX
import re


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

    matches.loc[matches['arbitro_partido'].isna(), 'arbitro_partido'] = 'César Ramos'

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