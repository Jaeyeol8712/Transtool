import urllib.request
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'aroundtool.com photo fetcher (https://www.aroundtool.com/contact.html)'}),timeout=60).read()
