import os

TOURNAMENTS_PATH = ''

flags = {}

def official_tournaments():
    return ['OWC', 'TWC', 'CWC', 'MWC']

def exclude_countries():
    return ['Argentina/Colombia', 'Austria - Germany', 'Brazil-Chile', 'Czech Republic/Poland', 'Denmark-Norway', 'El Salvador-Venezuela', 'half manual player team', 'Italy-Netherlands', 'Russian Federation/Ukraine', 'TBD']

def read_line_in_table(line):
    return [s.strip() for s in line.split('|') if len(s) > 0]

def to_number(inst):
    return 1 + ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth', 'thirteenth', 'fourteenth', 'fifteenth', 'sixteenth', 'seventeenth', 'eighteenth', 'nineteenth', 'twentieth'].index(inst)

def collect_data_all(tournaments):
    data = []
    for tournament in tournaments:
        data.append([tournament, collect_data(tournament)])
    return data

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

def by_country(tournament_data):
    #country_data = {}
    #for instalment in tournament_data:
    #    for country in instalment[3]:
    #        if country[1] not in country_data:
    #            country_data[country[1]] = []
    
    countries = []
    for instalment in tournament_data:
        for countr in instalment[3]:
            if countr not in countries:
                countries.append(countr)
    
    for i in range(len(countries)):
        L = []
        for instalment in tournament_data:
            L.append(countries[i] in instalment[3])
        countries[i].append(L)
    
    countries.sort(key=lambda e : e[1])
    return countries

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

def generate_table(tournament_data):
    table = []
    
    header = '| Country |'
    columns = '| :-- |'
    total = '| **Total** |'
    
    for instalment in tournament_data:
        header += f' [{instalment[1]}]({instalment[2]}) |'
        columns += ' :-: |'
        total += f' {len(instalment[3])} |'
    
    table.append(header + '\n')
    table.append(columns + '\n')
    
    countries = by_country(tournament_data)
    for country in countries:
        entry = f'| {country[0]} {country[1]} |'
        for tournament in country[2]:
            if tournament:
                entry += ' ![][true] |'
            else:
                entry += ' ![][false] |'
        table.append(entry + '\n')
    
    table.append(total + '\n')
    
    return table

def collect_data(tournament):
    if tournament not in official_tournaments():
        print('unsupported') # or at least I can't guarantee that it would work (but wiki/Tournaments/CTPIOT only lists official tournaments anyway)
        return
    
    tournament_data = []
    #print(os.listdir(f'{tournament}'))
    instalments = [f for f in os.listdir(f'{tournament}') if '.' not in f]
    
    if tournament == 'CWC':
        # wasn't country-based
        instalments.remove('1')
    
    if tournament == 'MWC':
        instalments.remove('2014')
        with open('MWC/2014/en.md', encoding='utf-8') as t:
            s = 0
            countries4K = []
            countries7K = []
            for l in t.readlines():
                if l.startswith('|  | Country | Members |'):
                    s += 1
                if s == 1 or s == 3:
                    if not l.startswith('|'):
                        s += 1
                        if s > 3:
                            break
                        continue
                    #print('the line is: ' + l)
                    flag = read_line_in_table(l)[0]
                    country = clean_up_country(read_line_in_table(l)[1])
                    if country in exclude_countries():
                        print(tournament + '2014 ' + country)
                    if country not in exclude_countries():
                        if s == 1:
                            countries4K.append([flag, country])
                        if s == 3:
                            countries7K.append([flag, country])
        tournament_data.append([1, '2014 4K', '/wiki/Tournaments/MWC/2014', countries4K[2:]])
        tournament_data.append([1.5, '2014 7K', '/wiki/Tournaments/MWC/2014', countries7K[2:]])
    
    for instalment in instalments:
        with open(f'{tournament}/{instalment}/en.md', encoding='utf-8') as t:
            #begin = '0'
            inst = ''
            p = False
            countries = []
            for l in t.readlines():
                #if begin == '0' and 'registration phase' in l.lower():
                if inst == '' and 'instalment' in l.lower():
                    words = l.split(' ')
                    inst = words[words.index('instalment')-1]
                    #begin = read_line_in_table(l)[1].split('/')[0]
                if l.startswith('|  | Country | Members |'):
                    p = True
                if p:
                    if not l.startswith('|'):
                        p = False
                        break
                    #print(tournament+instalment)
                    #print(l)
                    flag = read_line_in_table(l)[0] # TODO function called twice
                    country = clean_up_country(read_line_in_table(l)[1])
                    if country in exclude_countries():
                        print(tournament + instalment + ' ' + country)
                    if country not in exclude_countries() and [flag, country] not in countries:
                        countries.append([flag, country])
        name = instalment.replace('_', ' ')
        if len(name) < 4:
            name = '#' + name
        if tournament == 'MWC' and instalment == '2015':
            name += ' 4K' # TODO questionable
        index = to_number(inst)
        if name.endswith('4K'):
            index += 0.5
        tournament_data.append([index, name, f'/wiki/Tournaments/{tournament}/{instalment}', countries[2:]])
    tournament_data.sort()
    return tournament_data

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

def write_data(all_data):
    original = []
    with open('C:\\Users\\Tobias Retzlaff\\Downloads\\en.md', encoding='utf-8') as f:
        original = f.readlines()
    
    new = []
    state = 0
    
    for l in original:
        if state%2 == 0 and l.startswith('| Country | ['):
            new.extend(generate_table(all_data[int(state/2)]))
            state += 1
        if state%2 != 0 and not l.startswith('|'):
            state += 1
        
        if state%2 == 0:
            new.append(l)
        
    with open('C:\\Users\\Tobias Retzlaff\\Downloads\\en2.md', 'w', encoding='utf-8') as g:
        g.writelines(new)
    
    
    
    
    
    
    

'''
L = []
for ot in official_tournaments():
    data = collect_data(ot)
    for instalment in data:
        for country in instalment[2]:
            if country not in L:
                L.append(country)
#print(L)
#print()

F = []
for f_c in L:
    #print(f_c[0] + ' | ' + f_c[1])
    F.append(f_c[0])
'''
#print()
#print([f for f in F if F.count(f)>1])
'''
C = []
with open('Countries_that_participated_in_osu!_tournaments/en.md', encoding='utf-8') as f:
    a = False
    for l in f.readlines():
        if l.startswith('| Country | [#1]'):
            a = True
        if a and l.startswith('|'):
            read = read_line_in_table(l)[0]
            if '}::' in read:
                country = read.split('}::')[1].strip()
                if country not in C:
                    C.append(country)
#C.remove('Country')
#C.remove(':--')
#C.remove('**Total**')

L2 = [l[1] for l in L]

print(len(C))
print(len(L2))

for c in C:
    if c not in L2:
        print(c)

print()

for l in L2:
    if l not in C:
        print(l)
'''


#write_data([d[1] for d in collect_data_all(official_tournaments())])
'''
for t in official_tournaments():
    #print(get_instalments(t))
    #print(collect_new(t))
    i = 1
    #d = collect_data(t)
    #print(d)

#collect_new('MWC')

T = generate_new('MWC', collect_new('MWC'))

for l in T:
    print (l)

for l in T:
    if read_line_in_table(l)[17].startswith('![][true]'):
        print(read_line_in_table(l)[0])

for t in official_tournaments():
    print(generate_new(t, collect_new(t))[-1])
'''




all_data = {}

for tournament in official_tournaments():
    all_data[tournament] = collect_new(tournament)

write_new(all_data, collect_placements())


'''
all_data = collect_placements()

#for country in all_data[0]:
#    print(country + ': ' + str(all_data[0][country]))

print()

L = sorted(all_data[0], key=lambda c:all_data[0][c])

L.reverse()

for country in sorted(all_data[0], key=lambda c:[-x for x in all_data[0][c]]):
    print(country + ': ' + str(all_data[0][country]))

print()

for country in L:
    print(country + ': ' + str(all_data[0][country]))

'''















