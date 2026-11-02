import pandas as pd
import numpy as np
from  constants_4_matches import FILES_SEMICOLON, FILES_COMA
from functions_match_phase_1 import read_file_semicolon, read_file_comas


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