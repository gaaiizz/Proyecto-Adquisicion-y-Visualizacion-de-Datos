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