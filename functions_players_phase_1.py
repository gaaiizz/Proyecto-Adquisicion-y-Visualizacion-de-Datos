import pandas as pd
from sklearn.linear_model import LinearRegression
import numpy as np

def create_players_df(players: pd.DataFrame) -> pd.DataFrame:
    """
    Goal: Create the players DataFrame by merging the CSV files and selecting the required columns
    Input: players: pd.DataFrame
    Return: pd.DataFrame
    """

    # Read the additional CSV files
    squads_and_players = pd.read_csv("../data/2026squads_and_players.csv", sep = ";", encoding="utf-8")
    national_teams = pd.read_csv("../data/2026nationalteams.csv", sep = ",", encoding="utf-8")

    # Remove unnecessary or already existing columns from squads_and_players, drop duplicates, and merge with players
    squads_and_players.drop(columns=["international_goals", "team_id", "position"], inplace=True)
    squads_and_players.drop_duplicates(inplace=True)
    players = pd.merge(players, squads_and_players, on="player_id", how="left")

    # We create a column with the names of the dataframe squads_and_players which doesn't contain strange characters
    players["player_name"] = players["player_name_y"]
    players.drop(columns= ["player_name_x", "player_name_y"], inplace= True)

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


    # players[players['valor_mercado'] == 0] = np.nan
    
    national_team_means = players.groupby("seleccion_nacional")["valor_mercado"].transform("mean")
    players["valor_mercado"] = players["valor_mercado"].fillna(national_team_means)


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

    # We ensure that the players who hasn't played have a 0 rating
    players.loc[players["minutos_jugados"] == 0, "calificacion_media"] = 0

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

    players.loc[players["minutos_jugados"] == 0, columns_to_impute] = players.loc[players["minutos_jugados"] == 0, columns_to_impute].fillna(0)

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