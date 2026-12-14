exec(open('exec_base.py').read().split("print('BP columns")[0])
BP = ns['BP']
print(BP[['scr','bhr','rec','shooter']].head(5).to_string())
print('scr type', BP.scr.dtype, BP.scr.nunique())
print(BP.iloc[0].mus[:2] if isinstance(BP.iloc[0].mus, list) else type(BP.iloc[0].mus))
print(BP.iloc[0].dfn)
