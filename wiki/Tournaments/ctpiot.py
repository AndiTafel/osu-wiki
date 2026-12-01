import os

TOURNAMENTS_PATH = ''

flags = {}

def official_tournaments():
    return ['OWC', 'TWC', 'CWC', 'MWC']

def exclude_countries():
    return ['Argentina/Colombia', 'Austria - Germany', 'Brazil-Chile', 'Czech Republic/Poland', 'Denmark-Norway', 'El Salvador-Venezuela', 'half manual player team', 'Italy-Netherlands', 'Russian Federation/Ukraine', 'TBD']

def read_line_in_table(line):
    return [s.strip() for s in line.split('|') if len(s) > 0]

def instalment_to_file_or_something_like_that(tournament, instalment):
    if tournament == 'MWC' and ('2014' in instalment or '2015' in instalment):
        return instalment[:4]
    return instalment

def get_instalments(tournament: str, files=False) -> list:
    instalments = [file for file in os.listdir(TOURNAMENTS_PATH + f'{tournament}') if '.' not in file]
    
    if tournament not in official_tournaments():
        return instalments
    
    if tournament == 'MWC':
        if not files:
            # 2014 was split into 4K and 7K, 2015 only had 4K
            for instalment in ['2014', '2015']:
                instalments.remove(instalment)
        
        # 7K world cups take place before 4K
        instalments.sort(key=lambda instalment: (instalment[:4], '4K' in instalment))
        
        if not files:
            # except for MWC 2014
            for instalment in ['2015_4K', '2014_7K', '2014_4K']:
                instalments.insert(0, instalment)
        
        return instalments
    
    instalments.sort(key=lambda instalment: int(instalment))
    
    if tournament == 'CWC':
        # wasn't country-based, therefore omitted from this article
        instalments.remove('1')
    
    if tournament == 'TWC':
        instalments.remove('3')
        instalments.insert(2, '3')
    
    return instalments

def collect_new(tournament: str) -> list:
    if tournament not in official_tournaments():
        print('Unsupported tournament')
        return
    
    instalments = get_instalments(tournament, files=True)
    
    data = {}
    
    for instalment in instalments:
        file = TOURNAMENTS_PATH + f'{tournament}/{instalment}/en.md'
        participants_tables = extract_tables(file, '|  | Country | Members |', limit=2)
        
        for i in range(len(participants_tables)):
            participants = participants_tables[i]
            
            instalment_name = instalment
            if tournament == 'MWC':
                instalment_name = instalment_name.replace('2014', '2014_4K').replace('2015', '2015_4K')
            if i == 1:
                instalment_name = '2014_7K'
            
            for row in participants:
                country = clean_up_country(read_line_in_table(row)[1])
                if country not in exclude_countries():
                    if country not in data:
                        data[country] = [instalment_name]
                    elif instalment_name not in data[country]:
                        data[country].append(instalment_name)
                    
                    if country not in flags:
                        flags[country] = read_line_in_table(row)[0] # TODO called twice
    
    return data

def collect_placements():
    tables = extract_tables(TOURNAMENTS_PATH + 'en.md', '| Name | Start | End | ![Gold crown][GCrown] | ![Silver crown][SCrown] | ![Bronze crown][BCrown] |', limit=4)
    all_data = []
    
    total = {}
    
    for table in tables:
        data = {}
        
        for row in table:
            row = read_line_in_table(row)
            for i in range(3):
                country = clean_up_country(row[i+3])
                if any(country.endswith(c) for c in exclude_countries()):
                    continue
                if country not in data:
                    data[country] = [0, 0, 0]
                data[country][i] += 1
                if country not in total:
                    total[country] = [0, 0, 0]
                total[country][i] += 1
        
        all_data.append(data)
    
    all_data.insert(0, total)
    
    return all_data

def extract_tables(file, header, limit=0):
    tables = []
    table_rows = []
    table = False
    
    with open(file, encoding='utf-8') as t:
        for line in t.readlines():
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
    
    if country.endswith(' A') or country.endswith(' B') or country.endswith(' C'):
        country = country[:-2]
    
    if country == 'Türkiye':
        country = 'Turkey'
    
    if country == 'Czech Republic':
        country = 'Czechia'
    
    return country

def generate_new(tournament, data):
    table = []
    
    header = '| Country |'
    columns = '| :-- |'
    total = '| **Total** |'
    
    instalments = get_instalments(tournament)
    
    for instalment in instalments:
        link = f'/wiki/Tournaments/{tournament}/{instalment_to_file_or_something_like_that(tournament, instalment)}'
        header += f' [{instalment}]({link}) |'
        columns += ' :-: |'
        total += f' {len([country for country in data if instalment in data[country]])} |'
    
    table.append(header + '\n')
    table.append(columns + '\n')
    
    for country in sorted(data):
        row = f'| {flags[country]} {country} |'
        for instalment in instalments:
            row += ' ![][true] |' if instalment in data[country] else ' ![][false] |'
        table.append(row + '\n')
    
    table.append(total + '\n')
    
    return table

def generate_ranking_table(data):
    table = ['| Rank | Country | ![][GCrown] | ![][SCrown] | ![][BCrown] |\n', '| :-: | :-- | :-: | :-: | :-: |\n']
    n = 1
    
    for country in sorted(data, key=lambda c: [-i for i in data[c]]):
        row = f'| {n} | {country} |'
        for i in range(3):
            j = data[country][i]
            row += f' {j if j > 0 else str()} |'
        n += 1
        table.append(row + '\n')
    
    return table

def write_new(all_data, ranking_data):
    article = TOURNAMENTS_PATH + 'Countries_that_participated_in_osu!_tournaments'
    
    original = []
    with open(article + '/en.md', encoding='utf-8') as f:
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
                new.extend(generate_ranking_table(ranking_data[i]))
            else:
                i = int((state - 1)/2 - 5) # game mode
                key = list(all_data)[i]
                new.extend(generate_new(key, all_data[key]))
        if state%2 != 0 and not line.startswith('|'):
            state += 1
        
        if state%2 == 0:
            new.append(line)
    
    with open(article + '/en.md', 'w', encoding='utf-8') as f:
        f.writelines(new)
