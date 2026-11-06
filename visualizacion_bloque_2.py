import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import pandas as pd 

st.set_page_config(
    page_title='Rendimiento de Jugadores Clave', 
    layout='wide'
    ) # Setting the streamlit page 

# Se estaría aplicando también a mis funciones
# st.title('Análisis 2: Rendimiento de Jugadores Clave') # Setting the title of the page

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
    'Gráfico de Barras (Partido)',
    'Mapa de Calor',
    'Gráfico Circular',
    'Gráfico de dispersión',
    'Gráfico de barras (jugadores)',
    'Gráfico de Burbuja',
    'Gráfico de Caja', 
    'Gráfico intervención arbitral'
]) # Creating a tab for each graphic

def bar_graphic_players(players: pd.DataFrame) -> None: 
    
    '''
    PEGA UNA PANTALLAZO EN BLANCO AL HACER UN SEGUNDO FILTRADO Y NO SE PORQUE
    '''

    '''
    For the best 15 players based on value market plots a bar graphic 
    with the most importan metrics based on performance and play time 

    input:
        - players: pd.DataFrame

    return: 
        - None
    '''
    
    global tab5

    
    
    metrics_df = create_metrics(players) # metrics for every player
    best_15 = metrics_df.head(15) # Obtaining just the 15 best players (based on MV)

    metric_posibilities = list(metrics_df.columns) # Extracting the value names
    metric_posibilities.remove('nombre_jugador') # Removing unnecessary values
    metric_posibilities.remove('valor_mercado') # Removing unnecessary values
    metric_posibilities.remove('seleccion_nacional')

    with tab5:

        st.title("Análisis 2 - Rendimiento de Jugadores Clave")
        st.subheader("Apartado 5 - Métricas de Rendimiento de Jugadores Clave")

        elected_metric = st.selectbox(
            'Métrica de Filtro',
            options = metric_posibilities,
            index = 0
        )

        fig = px.bar(
            data_frame=best_15,
            x = 'nombre_jugador',
            y = elected_metric,
            hover_data = [
                'valor_mercado',
                'seleccion_nacional',
            ],
            color_discrete_sequence=['blue'],
            title = 'Métricas para los 15 mejores jugadores (según VM)',
            template = 'plotly_white',
            labels = {
                'goles_minuto':'Goles / Minuto',
                'asistencias_minuto':'Asistencia / Minuto',
                'goles_mas_asistencias_minuto':'Goles + Asistencias / Minuto',
                'goles_concedidos_minuto':'Goles Concedidos / Minuto',
                'tarjetas_amarillas_minuto':'Tarjeta Amarilla / Minuto',
                'tarjetas_rojas_minuto':'Tarjeta Roja / Minuto'
            }
        ) 

        st.plotly_chart(fig, width='stretch')



def bubble_graphic(players:pd.DataFrame) -> None:

    '''
    PEGA UNA PANTALLAZO EN BLANCO AL HACER UN SEGUNDO FILTRADO Y NO SE PORQUE
    '''
    
    global tab6
    
    '''
    Generates a bubble graphic that relates minutes played,
    mean calification and market value. It also provides the option
    of visualizing by national team and by postion

    input:
        - player: pd.DataFrame

    return:
        - None
    '''
    players_copy = players.copy()

    players_copy['valor_mercado'] = players_copy['valor_mercado'].astype('str')
    players_copy['valor_mercado'] = players_copy['valor_mercado'].str.replace(',', '.')
    players_copy['valor_mercado'] = players_copy['valor_mercado'].astype('float')
    players_copy['marcado'] = players_copy['goles'].apply(lambda x: 'Sí' if x > 0 else 'No')

    players_copy.reset_index(inplace=True)
    players_copy.dropna(subset=['valor_mercado', 'seleccion_nacional', 'posicion', 'goles', 'calificacion_media', 'minutos_jugados'], inplace=True)

    with tab6: 
        st.title("Análisis 2 - Rendimiento de Jugadores Clave")
        st.subheader("Apartado 6 - Relación selección - Minutos Jugados - Goles")

        available_selections = ['Todas'] + players_copy['seleccion_nacional'].unique().tolist() # Extracting the possible national teams

        elected_selections = st.selectbox(
            'Filtrar por selección',
            options = available_selections,
        ) # Allows the filtration by selection for each national team in the data

        available_positions = ['Todas'] + players_copy['posicion'].unique().tolist() # Extracting the possible positions

        elected_positions = st.selectbox(
            'Filtrar por posición',
            options = available_positions,
        ) # Allows the filtration by position for each national team in the data

        filtered_df = players_copy.copy()
        
        # Filter for each option
        if elected_positions != 'Todas' and elected_selections != 'Todas': filtered_df = filtered_df[(filtered_df['seleccion_nacional'] == elected_selections) & (filtered_df['posicion'] == elected_positions)]

        elif elected_selections != 'Todas': filtered_df = filtered_df[filtered_df['seleccion_nacional'] == elected_selections]   
        
        elif elected_positions != 'Todas': filtered_df = filtered_df[filtered_df['posicion'] == elected_positions]

        if filtered_df.empty: 
            st.warning('No hay coincidencias para el filtrado realizado')
        
        else:
            fig = px.scatter(
                filtered_df,
                x = 'minutos_jugados',
                y = 'calificacion_media',
                color = 'marcado',
                color_discrete_map ={
                    'Sí': 'red',
                    'No': 'blue'
                },
                size = 'valor_mercado',
                hover_data = {
                    'nombre_jugador': True,
                    'posicion': True
                },
                size_max = 12, opacity = 0.75
                )

            st.plotly_chart(fig, width='stretch')

def bloxplot_graphic(events: pd.DataFrame, matches: pd.DataFrame) -> None: 
    
    '''
    Creates a bloxplot that groups the yellow cards per round

    input: 
        - events: pd.DataFrame
        - matches: pd.DataFrame

    return:
        - None
    '''

    global tab7

    

    cards_per_round = generate_cards_per_round(events, matches)

    round_order = [
            'Group Stage', 
            'Round of 32', 
            'Round of 16', 
            'Quarter-finals', 
            'Semi-finals', 
            'Final'
        ]

    with tab7:

        st.title("Análisis 3 - Impacto Arbitral")
        st.subheader("Apartado 7 - Distribución de las tarjetas durante los partidos")

        st.markdown('Agrupación de la cantidad de tarjetas para cada ronda del Mundial')
        fig = px.box(
            data_frame = cards_per_round,
            x = 'ronda',
            y = 'cantidad_tarjetas',
            color = 'tarjeta',
            color_discrete_map={
                'Yellow Card': 'gold',
                'Red Card': 'red'
            },
            hover_data = {
                'partido': True
            },
            points = 'all',
            title = 'Distribución de las tarjetas por ronda',
            labels= {
                'ronda': 'Ronda Torneo',
                'cantidad_tarjetas': 'Número de Tarjetas por Partido',
                'tarjeta': 'Color Tarjeta'
            },
            template = 'plotly_white',
            category_orders={'ronda': round_order}

        )
        
        st.plotly_chart(fig, width='stretch')

def create_metrics(players:pd.DataFrame) -> pd.DataFrame:


    '''
    Creates all the metrics for visualizing the performance of the players

    input: 
        - players: pd.DataFrame
    
    return:
        - pd.DataFrame
    '''

    copy_players = players.copy()
    copy_players.reset_index(inplace=True) # Using numeric indexes so merge based on player's name can be done

    df_jugadores = pd.DataFrame()
    df_jugadores['nombre_jugador'] = copy_players['nombre_jugador'].copy()
    df_jugadores['valor_mercado'] = copy_players['valor_mercado'].copy()
    df_jugadores['seleccion_nacional'] = copy_players['seleccion_nacional'].copy()

    # Evitamos divisiones por cero por seguridad
    minutos = copy_players['minutos_jugados'].replace(0, 1)

    # 1. Definir las métricas individuales por minuto solicitadas
    df_jugadores['goles_minuto'] = copy_players['goles'] / minutos
    df_jugadores['asistencias_minuto'] = copy_players['asistencias'] / minutos
    df_jugadores['goles_mas_asistencias_minuto'] = (copy_players['goles'] + copy_players['asistencias']) / minutos
    df_jugadores['goles_concedidos_minuto'] = copy_players['goles_concedidos'] / minutos
    df_jugadores['tarjetas_amarillas_minuto'] = copy_players['tarjetas_amarillas'] / minutos
    df_jugadores['tarjetas_rojas_minuto'] = copy_players['tarjetas_rojas'] / minutos

    df_jugadores['goles_concedidos_minuto'] = df_jugadores['goles_concedidos_minuto'].fillna(0)

    df_jugadores['valor_mercado'] = pd.Categorical(df_jugadores['valor_mercado'])

    df_jugadores = df_jugadores.sort_values(by='valor_mercado', ascending=False)

    return df_jugadores

def referee_index(events:pd.DataFrame, matches:pd.DataFrame) -> None:
    
    referee_interference = add_refeeree(events, matches)
    values_index = calculate_index_per_referee(referee_interference, matches)

    with tab8:
        st.title("Análisis 3 - Impacto Arbitral")
        st.subheader("Apartado 8 - Índice de intervención para cada árbitro del mundial")
        st.markdown('Se pondera de modo que: tarjeta amarilla = 1 punto; tarjeta roja = 3 puntos, VAR Review = 1 punto, Gol = 0.2 puntos')
    
        st.subheader('Número de partidos arbitrados por árbitro')
        
        fig = px.bar(
        data_frame=values_index,
        x="partidos_arbitrados",
        y='arbitro_partido',
        orientation='h',
        color_discrete_sequence=['blue'],
        labels={
            'arbitro_partido': 'Árbitro',
            'partidos_arbitrados': 'Partidos Arbitrados',
            'indice_intervencion_medio': 'Media Intervención'
        },
        hover_data={
            'valor_amarillas': True, 
            'valor_rojas': True, 
            'valor_var': True, 
            'valor_goles': True
        }
        )

        fig.add_trace(
            go.Scatter(
            x=values_index['partidos_arbitrados'],  # O la columna numérica que corresponda al eje X
            y=values_index['arbitro_partido'],
            mode='markers',
            name='Media Intervención',
            marker=dict(
                color='red',      
                size=10,        
                symbol='circle'
                    )
                )
            )

        st.plotly_chart(fig, width='stretch')

        fig2 = px.bar(
                data_frame=values_index,
                x="indice_intervencion_medio",
                y='arbitro_partido',
                orientation='h',
                color_discrete_sequence=['purple'],
                labels={
                    'arbitro_partido': 'Árbitro',
                    'partidos_arbitrados': 'Partidos Arbitrados',
                    'indice_intervencion_medio': 'Media Intervención'
                },
                hover_data={
                    'valor_amarillas': True, 
                    'valor_rojas': True, 
                    'valor_var': True, 
                    'valor_goles': True
                }
                )


        st.subheader('Índice de intervención por árbitro')
        st.plotly_chart(fig2, width='stretch')



def generate_cards_per_round(events: pd.DataFrame, matches: pd.DataFrame) -> pd.DataFrame:
    
    '''
    Creates a DataFrame object with the cards, round, and game for each match

    input: 
        - events: pd.DataFrame
        - matches: pd.DataFrame

    return:
        - pd.DataFrame
    '''

    clean_matches = matches.copy() 
    clean_matches.reset_index(inplace=True)
    clean_matches = clean_matches.rename(columns={'match_id':'index_partido'}) # Setting the index so the merge can be done

    clean_matches['partido'] = clean_matches['seleccion_local'] + ' vs ' + clean_matches['seleccion_visitante'] # Creating a colum with the compact name of the national teams

    needed_info = clean_matches[['index_partido' ,'ronda', 'partido']] # Adding only the necessary info
    needed_info['ronda'] = needed_info['ronda'].str.strip() 

    events_copy = events.copy()
    events_with_round = pd.merge(events_copy, needed_info, on='index_partido', how='left') # Adding the round to events
    

    filtrado_tipo_eventos = (events_with_round['tipo_evento'] == 'Yellow Card') | (events_with_round['tipo_evento'] == 'Red Card') # Filtering just by red and yellow card
    df_yellow_red = events_with_round.loc[filtrado_tipo_eventos, ['tipo_evento', 'ronda', 'partido']] # DataFrame with the yellow and red cards and the round
    
    cards_count = (
        df_yellow_red.groupby(['ronda', 'partido', 'tipo_evento'])
        .agg(cantidad_tarjetas=('tipo_evento', 'count'))
        .reset_index()
    )
    
    cards_count = cards_count.rename(columns={'tipo_evento': 'tarjeta'})

    return cards_count

def generate_cards_per_round(events: pd.DataFrame, matches: pd.DataFrame) -> pd.DataFrame:
    
    '''
    Creates a DataFrame object with the cards, round, and game for each match

    input: 
        - events: pd.DataFrame
        - matches: pd.DataFrame

    return:
        - pd.DataFrame
    '''

    clean_matches = matches.copy() 
    clean_matches.reset_index(inplace=True)
    clean_matches = clean_matches.rename(columns={'match_id':'index_partido'}) # Setting the index so the merge can be done

    clean_matches['partido'] = clean_matches['seleccion_local'] + ' vs ' + clean_matches['seleccion_visitante'] # Creating a colum with the compact name of the national teams

    needed_info = clean_matches[['index_partido' ,'ronda', 'partido']] # Adding only the necessary info
    needed_info['ronda'] = needed_info['ronda'].str.strip() 

    events_copy = events.copy()
    events_with_round = pd.merge(events_copy, needed_info, on='index_partido', how='left') # Adding the round to events
    

    filtrado_tipo_eventos = (events_with_round['tipo_evento'] == 'Yellow Card') | (events_with_round['tipo_evento'] == 'Red Card') # Filtering just by red and yellow card
    df_yellow_red = events_with_round.loc[filtrado_tipo_eventos, ['tipo_evento', 'ronda', 'partido']] # DataFrame with the yellow and red cards and the round
    
    cards_count = (
        df_yellow_red.groupby(['ronda', 'partido', 'tipo_evento'])
        .agg(cantidad_tarjetas=('tipo_evento', 'count'))
        .reset_index()
    )
    
    cards_count = cards_count.rename(columns={'tipo_evento': 'tarjeta'})

    return cards_count

def add_refeeree(events: pd.DataFrame, matches: pd.DataFrame) -> pd.DataFrame:

    '''
    adds all the info necesary to represent the values of the index of intervention

    input: 
        - events: pd.DataFrame
        - matches: pd.DataFrame

    return:
        - pd.DataFrame

    '''
    
    clean_matches = matches.copy() 
    clean_matches.reset_index(inplace=True)
    clean_matches = clean_matches.rename(columns={'match_id':'index_partido'}) # Setting the index so the merge can be done

    clean_matches['partido'] = clean_matches['seleccion_local'] + ' vs ' + clean_matches['seleccion_visitante'] # Creating a colum with the compact name of the national teams
    clean_matches['goles_partido'] = clean_matches['marcador_local'] + clean_matches['marcador_visitante']
    
    needed_info = clean_matches[['arbitro_partido' ,'partido', 'ronda', 'seleccion_local', 'seleccion_visitante', 'index_partido', 'goles_partido']] # Adding only the necessary info

    events_copy = events.copy()
    events_with_round = pd.merge(events_copy, needed_info, on='index_partido', how='left') # Adding the round to events

    filtrado_tipo_eventos = (events_with_round['tipo_evento'] == 'Yellow Card') | (events_with_round['tipo_evento'] == 'Red Card') | (events_with_round['tipo_evento'] == 'Review VAR') # Filtering just by red and yellow card
    referee_interference = events_with_round.loc[filtrado_tipo_eventos, ['index_partido','arbitro_partido' ,'partido', 'ronda', 'seleccion_local', 'seleccion_visitante', 'tipo_evento']] # DataFrame with the yellow and red cards and the round

    referee_interference.reset_index(inplace=True)
    referee_interference.drop(columns=['index'], inplace=True)

    return referee_interference

def calculate_index_per_referee(referee_interference: pd.DataFrame, matches: pd.DataFrame) -> pd.DataFrame:

    '''
    Calculates the index of intervention per referee

    input: 
        - events: pd.DataFrame
        - matches: pd.DataFrame

    return:
        - pd.DataFrame

    '''
        
    clean_matches = matches.copy()
    
    clean_matches['goles_partido'] = (
        clean_matches['marcador_local'] + 
        clean_matches['marcador_visitante']
    )
    
    clean_matches.reset_index(inplace=True)
    clean_matches = clean_matches.rename(columns={'match_id': 'index_partido'})

    values_per_referee = referee_interference.groupby('arbitro_partido').agg(
        partidos_arbitrados = ('index_partido', lambda x: x.count()),
        valor_amarillas=('tipo_evento', lambda x: (x == 'Yellow Card').sum()),
        valor_rojas=('tipo_evento', lambda x: (x == 'Red Card').sum() * 3),
        valor_var=('tipo_evento', lambda x: (x == 'Review VAR').sum()), 
    ).reset_index()

    # Merging both df so we can have the goals scored for every referee 
    temp_df = pd.merge(
        referee_interference, 
        clean_matches[['index_partido', 'goles_partido']], 
        on='index_partido', 
        how='left'
    )

    unique_matches = temp_df[['arbitro_partido', 'index_partido', 'goles_partido']].drop_duplicates(subset=['index_partido']) # Dropping any match duplicated
    
    goals_per_referee = (
        unique_matches.groupby('arbitro_partido')['goles_partido']
        .sum()
        .mul(0.2)
        .round(3)
        .reset_index()
        .rename(columns={'goles_partido': 'valor_goles'})
    )

    values_per_referee = pd.merge(values_per_referee, goals_per_referee, on='arbitro_partido', how='left')

    values_per_referee['indice_intervencion_medio'] = ((
        values_per_referee['valor_amarillas'] + 
        values_per_referee['valor_rojas'] + 
        values_per_referee['valor_var'] + 
        values_per_referee['valor_goles']
    ) / values_per_referee['partidos_arbitrados']).round(2)

    return values_per_referee



# Apartado 1

def bar_graphic(matches: pd.DataFrame, events: pd.DataFrame):

    '''
    Creates an interactive bar chart showing the events of a selected match,
    grouped by minute and event type, including the associated players.

    input:
        - matches: pd.DataFrame
        - events: pd.DataFrame

    return:
        - None
    '''

    with tab1:
        st.title("Análisis 1 - Ventanas de Partidos")
        st.subheader("Apartado 1 - Eventos de un partido")

        def format_match(match_id):
            return f"{matches.loc[match_id, 'seleccion_local']} vs {matches.loc[match_id, 'seleccion_visitante']}"

        matches_index = matches.index
        match_selected = st.selectbox("Selecciona un partido", options=matches_index, format_func=format_match)

        # Filtramos el df de events por aquellas filas que hacen referencia al partido elegido
        match_events = events[events["index_partido"] == match_selected]

        # Hacemos un groupby con respecto al minuto y tipo de evento, calculamos su cantidad y conservamos los jugadores asociados
        events_count = (match_events.groupby(["minuto_evento", "tipo_evento"], as_index=False).
                        agg(cantidad=("nombre_jugador", "size"), jugadores=("nombre_jugador", lambda x: ", ".join(x.dropna().astype(str))))
        )

        fig = px.bar(events_count,
                    x='minuto_evento',
                    y='cantidad',
                    color='tipo_evento',
                    hover_data=['jugadores', 'minuto_evento'],
                    barmode="group"
        )

        st.plotly_chart(fig)


# Apartado 2

def heat_map(matches: pd.DataFrame, events: pd.DataFrame):

    '''
    Creates an interactive heatmap showing the density of events throughout
    the tournament, allowing filtering by event type and match round.

    input:
        - matches: pd.DataFrame
        - events: pd.DataFrame

    return:
        - None
    '''

    with tab2:
        st.title("Análisis 1 - Ventanas de Partidos")
        st.subheader("Apartado 2 - Densidad de eventos")

        events_selected = st.multiselect("Selecciona los evento/s", options=events["tipo_evento"].unique(), default=events["tipo_evento"].unique())
        rounds_selected = st.multiselect("Selecciona la ronda/s", options=matches["ronda"].unique(), default=matches["ronda"].unique())

        events_matches_df = events.merge(matches, left_on="index_partido", right_index=True, how="left")

        mask = (events_matches_df["tipo_evento"].isin(events_selected) & events_matches_df["ronda"].isin(rounds_selected))
        events_matches_filtered = events_matches_df[mask].copy()

        fig = px.density_heatmap(
            events_matches_filtered,
            x="minuto_evento",
            y="tipo_evento",
            histfunc="count",
            nbinsx=8,
            color_continuous_scale="Viridis",
            labels={
                "minuto_evento": "Minuto del partido",
                "tipo_evento": "Tipo de evento",
                "count": "Número de eventos"
            },
            title="Densidad de eventos durante el Mundial 2026"
        )

        st.plotly_chart(fig)


# Apartado 3

def pie_chart(matches: pd.DataFrame, events: pd.DataFrame):

    '''
    Creates interactive pie charts showing the distribution of events
    associated with a selected national team and its opponents.

    input:
        - matches: pd.DataFrame
        - events: pd.DataFrame

    return:
        - None
    '''

    with tab3:

        st.title("Análisis 1 - Ventanas de Partidos")
        st.subheader("Apartado 3 - Distribución de eventos por selección")

        teams = pd.concat([matches["seleccion_local"], matches["seleccion_visitante"]]).dropna().unique()
        team_selected = st.selectbox("Selecciona una selección", options=sorted(teams))

        # Hacemos un merge de los dfs para trabajar con un único df
        events_matches_df = events.merge(matches, left_on="index_partido", right_index=True, how="left")

        # Filtramos las entradas que correspondan a la selección elegida, teniendo en cuenta que puede ser local o visitante
        mask = ((events_matches_df["seleccion_local"] == team_selected) | (events_matches_df["seleccion_visitante"] == team_selected))
        team_events = events_matches_df[mask].copy()

        # Clasificando los eventos según si son a favor o en contra de la selección elegida (es decir, si se refieren a ella o a su rival)
        team_events["sentido_evento"] = "En contra"
        team_events.loc[team_events["seleccion_evento"] == team_selected, "sentido_evento"] = "A favor"

        events_count = (team_events.groupby(["tipo_evento", "sentido_evento"], as_index=False).agg(cantidad=("tipo_evento", "size")))

        # Creamos el gráfico circular
        for sentido in ["A favor", "En contra"]:
            events_filtered = events_count[events_count["sentido_evento"] == sentido]

            fig = px.pie(
                events_filtered,
                names="tipo_evento",
                values="cantidad",
                title=f"{team_selected} - Eventos {sentido.lower()}"
            )

            st.plotly_chart(fig)


# Apartado 4

def scatter_graphic(players: pd.DataFrame):
    
    '''
    Creates an interactive scatter plot comparing market value and average
    rating for players with at least 180 minutes played. Allows filtering
    by national team, matches played and position, and calculates the
    Pearson correlation coefficient.

    input:
        - players: pd.DataFrame

    return:
        - None
    '''

    with tab4:

        st.title("Análisis 2 - Rendimiento de Jugadores Clave")
        st.subheader("Apartado 4 - Valor de mercado vs Calificación media")

        # Filtramos los jugadores que han disputado al menos 180 minutos
        players_filtered = players[players["minutos_jugados"] >= 180].copy()

        teams_selected = st.multiselect("Selecciona las selecciones", options=sorted(players_filtered["seleccion_nacional"].dropna().unique()), default=sorted(players_filtered["seleccion_nacional"].dropna().unique()))
        matches_selected = st.multiselect("Selecciona los partidos jugados", options=sorted(players_filtered["partidos_jugados"].dropna().unique()), default=sorted(players_filtered["partidos_jugados"].dropna().unique()))
        positions_selected = st.multiselect("Selecciona las posiciones", options=players_filtered["posicion"].dropna().unique(), default=players_filtered["posicion"].dropna().unique())

        # Filtramos los jugadores según las opciones seleccionadas
        mask = (players_filtered["seleccion_nacional"].isin(teams_selected) & players_filtered["partidos_jugados"].isin(matches_selected) & players_filtered["posicion"].isin(positions_selected))
        players_filtered = players_filtered[mask].copy()

        # Eliminamos los valores ausentes de las variables del gráfico
        players_filtered.dropna(subset=["valor_mercado", "calificacion_media"], inplace=True)

        # Recuperamos el nombre del jugador como columna
        players_filtered.reset_index(inplace=True)

        # Creamos el gráfico de dispersión
        fig = px.scatter(
            players_filtered,
            x="valor_mercado",
            y="calificacion_media",
            color="posicion",
            hover_name="nombre_jugador",
            hover_data=["seleccion_nacional", "minutos_jugados", "partidos_jugados"],
            title="Valor de mercado vs Calificación media",
            labels={
                "valor_mercado": "Valor de mercado (€)",
                "calificacion_media": "Calificación media",
                "posicion": "Posición"
            }
        )

        st.plotly_chart(fig, width="stretch")

        correlation = players_filtered["valor_mercado"].corr(players_filtered["calificacion_media"])
        st.write("Correlación de Pearson:", round(correlation, 3))