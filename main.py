from functions_match_phase_1 import read_file_semicolon, read_file_comas, add_missing_data, correct_dates, correct_minor_dates_errors
from functions_events_phase_1 import clean_up_events, add_missing_data_events
from constants_4_matches import FILES_SEMICOLON, FILES_COMA
import pandas as pd

matches = read_file_semicolon(FILES_SEMICOLON[5]) # DataFrame containing the info from the matches
players = read_file_semicolon(FILES_SEMICOLON[2]) # DataFrame containing the info from the players
events = read_file_semicolon(FILES_SEMICOLON[1]) # DataFrame containing the events


matches = add_missing_data(matches) # The data necesary is added
matches = correct_dates(matches) # Formatting dates
matches = correct_minor_dates_errors(matches) # Adjusting minor error in the dates

# matches.to_excel(r'C:\Users\adria\OneDrive\Escritorio\Adquisición\Proyecto Colaborativo\salida_fase_1\partidosWC26.xlsx')

matches['fecha_partido'] = pd.to_datetime(matches['fecha_partido'])

events = clean_up_events(events)
events = add_missing_data_events(events)

events.to_excel(r'C:\Users\adria\OneDrive\Escritorio\Adquisición\Proyecto Colaborativo\salida_fase_1\eventosWC26.xlsx')



