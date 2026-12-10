# List containing the name of the CSV separated by semicolons
FILES_SEMICOLON = ['../data/2026match_lineups.csv', 
                '../data/2026match_register.csv', 
                '../data/2026player_stats.csv', ''
                '../data/2026squads_and_players.csv', 
                '../data/index_referees.csv', 
                '../data/matches_mundial2026.csv', 
                '../data/worldcup_venues.csv']

# List containing the name of the CSV separated by comas
FILES_COMA = ['../data/2001eurocopa_fem_stats.csv', 
            '../data/2026nationalteams.csv', 
            '../data/matches_mundial202.csv', 
            '../data/tournament_stages.csv']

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

WORLD_CUP_TEAMS = {
    # Group A
    "Mexico",
    "Czech Republic",
    "Czechia",
    "South Africa",
    "South Korea",
    "Korea Republic",
    # Group B
    "Canada",
    "Bosnia and Herzegovina",
    "Qatar",
    "Switzerland",
    # Group C
    "Brazil",
    "Haiti",
    "Morocco",
    "Scotland",
    # Group D
    "Australia",
    "Paraguay",
    "Turkey",
    "Türkiye",
    "United States",
    "USA",
    # Group E
    "Curacao",
    "Curaçao",
    "Ecuador",
    "Germany",
    "Ivory Coast",
    "Côte d'Ivoire",
    # Group F
    "Japan",
    "Netherlands",
    "Sweden",
    "Tunisia",
    # Group G
    "Belgium",
    "Egypt",
    "Iran",
    "IR Iran",
    "New Zealand",
    # Group H
    "Cape Verde",
    "Cabo Verde",
    "Saudi Arabia",
    "Spain",
    "Uruguay",
    # Group I
    "France",
    "Iraq",
    "Norway",
    "Senegal",
    # Group J
    "Algeria",
    "Argentina",
    "Austria",
    "Jordan",
    # Group K
    "Colombia",
    "DR Congo",
    "Congo DR",
    "Portugal",
    "Uzbekistan",
    # Group L
    "Croatia",
    "England",
    "Ghana",
    "Panama",
}