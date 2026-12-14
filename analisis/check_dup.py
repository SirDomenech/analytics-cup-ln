exec(open('exec_base.py').read().split("print('BP columns")[0])
BP=ns['BP']; S=ns['S']
print('BP unique (game,shot):', BP[['game','shot']].drop_duplicates().shape[0], 'of', len(BP))
m = BP[['game','shot']].drop_duplicates().merge(S[['game','shot','def_reb','ventaja_10','dist']] if 'ventaja_10' in S else S[['game','shot','def_reb','dist']], on=['game','shot'])
print('con def_reb:', m.def_reb.notna().sum())
