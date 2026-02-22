import urllib.request, urllib.parse, http.cookiejar
cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
url = 'http://127.0.0.1:5005/login'
data = urllib.parse.urlencode({'usuario':'admin','password':'admin123','rol':'Administrador'}).encode()
req = urllib.request.Request(url, data=data)
resp = opener.open(req)
print('status:', resp.getcode())
print('url after:', resp.geturl())
body = resp.read().decode('utf-8')
print('body length:', len(body))
print('body head:', body[:300])
