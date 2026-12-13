import os, sys

TOURNAMENTS_PATH = 'wiki/Tournaments/'
OFFICIAL_TOURNAMENTS = ['OWC', 'TWC', 'CWC', 'MWC']
COUNTRIES_TO_EXCLUDE = ['Argentina/Colombia', 'Austria - Germany', 'Brazil-Chile', 'Czech Republic/Poland', 'Denmark-Norway', 'El Salvador-Venezuela', 'Italy-Netherlands', 'Russian Federation/Ukraine', 'TBD']


def read_table_row(line):
    return [s.strip() for s in line.split('|') if len(s) > 0]


def get_instalments(tournament):
    instalments = [file for file in os.listdir(TOURNAMENTS_PATH + tournament) if '.' not in file]
    
    # exclude tournaments that don't have a participants list yet (registration phase)
    # this also excludes CWC #1 because it wasn't country-based (excluded in this article)
    instalments = [file for file in instalments if len(extract_tables(TOURNAMENTS_PATH + f'{tournament}/{file}/en.md', '|  | Country | Members |')) > 0]
    
    if tournament == 'MWC':
        # 2014 was split into 4K and 7K, 2015 only had 4K
        for instalment in ['2014', '2015']:
            instalments.remove(instalment)
        
        # 7K world cups take place before 4K
        instalments.sort(key=lambda instalment: (instalment[:4], '4K' in instalment))
        
        # except for MWC 2014
        for instalment in ['2015_4K', '2014_7K', '2014_4K']:
            instalments.insert(0, instalment)
        
        return instalments
    
    instalments.sort(key=lambda instalment: int(instalment))
    
    if tournament == 'TWC':
        instalments.remove('3')
        instalments.insert(2, '3')
    
    return instalments


def instalment_to_directory(tournament, instalment):
    if tournament == 'MWC' and ('2014' in instalment or '2015' in instalment):
        return f'{tournament}/{instalment[:4]}'
    return f'{tournament}/{instalment}'


def get_participations(tournament):
    country_participations = {}
    
    for instalment in get_instalments(tournament):
        if instalment == '2014_7K':
            continue
        
        file = TOURNAMENTS_PATH + f'{instalment_to_directory(tournament, instalment)}/en.md'
        participants_tables = extract_tables(file, '|  | Country | Members |', limit=2)
        
        for i in range(len(participants_tables)):
            if i == 1:
                instalment = '2014_7K'
            
            participants = participants_tables[i]
            
            for line in participants:
                row = read_table_row(line)
                flag = row[0]
                country = clean_up_country(row[1])
                
                if country in COUNTRIES_TO_EXCLUDE:
                    continue
                
                country_with_flag = f'{flag} {country}'
                
                if country_with_flag not in country_participations:
                    country_participations[country_with_flag] = [instalment]
                elif instalment not in country_participations[country_with_flag]:
                    country_participations[country_with_flag].append(instalment)
    
    return country_participations


def get_placements():
    tables = extract_tables(TOURNAMENTS_PATH + 'en.md', '| Name | Start | End | ![Gold crown][GCrown] | ![Silver crown][SCrown] | ![Bronze crown][BCrown] |', limit=4)
    all_rankings = []
    general_ranking = {}
    
    for table in tables:
        country_placements = {}
        
        for line in table:
            row = read_table_row(line)
            
            if row[0] == '[Catch the Beat World Cup](CWC/1)':
                continue
            
            for i in range(3):
                country = clean_up_country(row[i+3])
                if country.split('}:: ')[-1] in COUNTRIES_TO_EXCLUDE:
                    continue
                
                if country not in country_placements:
                    country_placements[country] = [0, 0, 0]
                country_placements[country][i] += 1
                
                if country not in general_ranking:
                    general_ranking[country] = [0, 0, 0]
                general_ranking[country][i] += 1
        
        all_rankings.append(country_placements)
    
    all_rankings.insert(0, general_ranking)
    
    return all_rankings


def extract_tables(file, header, limit=0):
    tables = []
    table_rows = []
    table = False
    
    with open(file, encoding='utf-8') as f:
        for line in f.readlines():
            if line == header + '\n':
                table = True
            
            if not line.startswith('|'):
                table = False
                
                if len(table_rows) > 0:
                    tables.append(table_rows[2:])
                    if len(tables) == limit:
                        break
                
                table_rows = []
            
            if table:
                table_rows.append(line)
    
    return tables


def clean_up_country(country):
    country = country.replace('*', '')
    
    if country.endswith(' A') or country.endswith(' B'):
        country = country[:-2]
    
    if country == 'Türkiye':
        country = 'Turkey'
    
    if country == 'Czech Republic':
        country = 'Czechia'
    
    return country


def generate_attendance_table(tournament, country_participations):
    table = []
    
    header = '| Country |'
    columns = '| :-- |'
    total = '| **Total** |'
    
    instalments = get_instalments(tournament)
    
    for instalment in instalments:
        header += f' [{instalment}](/wiki/Tournaments/{instalment_to_directory(tournament, instalment)}) |'
        columns += ' :-: |'
        total += f' {len([country for country in country_participations if instalment in country_participations[country]])} |'
    
    table.append(header + '\n')
    table.append(columns + '\n')
    
    for country in sorted(country_participations, key=lambda c: c.split('}:: ')[-1]):
        row = f'| {country} |'
        for instalment in instalments:
            row += f' ![][{str(instalment in country_participations[country]).lower()}] |'
        table.append(row + '\n')
    
    table.append(total + '\n')
    
    return table


def generate_ranking_table(all_rankings):
    table = ['| Rank | Country | ![][GCrown] | ![][SCrown] | ![][BCrown] |\n', '| :-: | :-- | :-: | :-: | :-: |\n']
    rank = 1
    
    for country in sorted(all_rankings, key=lambda c: [-i for i in all_rankings[c]]):
        row = f'| {rank} | {country} |'
        for i in range(3):
            n = all_rankings[country][i]
            row += f' {n if n > 0 else str()} |'
        rank += 1
        table.append(row + '\n')
    
    return table


# all_tournaments = dict containing tournament: country_participations
# all_rankings = list returned by get_placements
def write_to_file(all_tournaments, all_rankings):
    ctpiot = TOURNAMENTS_PATH + 'Countries_that_participated_in_osu!_tournaments/en.md'
    
    original = []
    with open(ctpiot, encoding='utf-8') as f:
        original = f.readlines()
    
    new = []
    
    # 0 = before ranking tables, 1 = general ranking, 2 = in between, 3 = osu! ranking, etc.
    state = 0
    
    for line in original:
        # even state = not in table
        if state%2 == 0 and '| Country |' in line:
            state += 1
            if state < 10:
                i = int((state - 1)/2) # game mode/total
                new.extend(generate_ranking_table(all_rankings[i]))
            else:
                i = int((state - 1)/2 - 5) # game mode
                tournament = list(all_tournaments)[i]
                new.extend(generate_attendance_table(tournament, all_tournaments[tournament]))
        if state%2 != 0 and not line.startswith('|'):
            state += 1
        
        if state%2 == 0:
            new.append(line)
    
    with open(ctpiot, 'w', encoding='utf-8') as f:
        f.writelines(new)


# osu-wiki path can be specified as first argument. if nothing is specified, the script assumes it is located in the osu-wiki clone's root directory
if len(sys.argv) > 1:
    TOURNAMENTS_PATH = f'{sys.argv[1]}/{TOURNAMENTS_PATH}'

all_tournaments = {tournament:get_participations(tournament) for tournament in OFFICIAL_TOURNAMENTS}
all_rankings = get_placements()

write_to_file(all_tournaments, all_rankings)
