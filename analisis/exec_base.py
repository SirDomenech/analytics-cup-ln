import json, sys
nb = json.load(open('/home/claude/entrega/executed_roles.ipynb'))
ns = {}
for c in nb['cells']:
    if c['cell_type'] == 'code':
        src = ''.join(c['source'])
        if 'ventaja_rebote' in src and 'def ventaja_rebote' in src:
            break
        exec(compile(src, 'cell', 'exec'), ns)
print('BP columns:', list(ns['BP'].columns))
print('BP rows:', len(ns['BP']), '| S rows:', len(ns['S']))
print(ns['BP'].head(2).T.to_string()[:1500])
