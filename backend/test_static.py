import urllib.request
urls=['http://127.0.0.1:5005/static/admin_dashboard.css','http://127.0.0.1:5005/static/empleado_dashboard.css']
for u in urls:
    try:
        r=urllib.request.urlopen(u)
        data=r.read()
        print(u, '->', r.getcode(), 'len=', len(data))
        print('head:', data[:200].decode('utf-8', errors='replace'))
    except Exception as e:
        print(u, '-> ERROR:', e)
