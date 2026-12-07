import math, os, sys, io, time, urllib.request, concurrent.futures as cf
from PIL import Image
S,W,N,E = 42.3950,-71.3370,42.4160,-71.3030
OUT = sys.argv[1]; RAW = sys.argv[2]
URL = "https://tiles.arcgis.com/tiles/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Aerial_Imagery_2025/MapServer/tile/{z}/{y}/{x}"
def tx(lon,z): return int((lon+180)/360*2**z)
def ty(lat,z): return int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*2**z)
def fetch(z,x,y):
    p=f"{RAW}/{z}_{x}_{y}.jpg"
    if os.path.exists(p) and os.path.getsize(p)>500: return p
    for a in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(URL.format(z=z,x=x,y=y),headers={"User-Agent":"maps-simple/1.0"}),timeout=30)
            b=r.read()
            if b[:3]==b'\xff\xd8\xff' or b[:8]==b'\x89PNG\r\n\x1a\n':
                open(p,'wb').write(b); return p
            return None
        except Exception as ex:
            time.sleep(1+2*a)
    return None
info=[]
with cf.ThreadPoolExecutor(6) as ex:
  for z in range(15,20):
    cz=z-2
    s_,w_,n_,e_=(S,W,N,E) if z<19 else (42.4030,-71.3228,42.4090,-71.3165)
    cx0,cx1=tx(w_,cz),tx(e_,cz); cy0,cy1=ty(n_,cz),ty(s_,cz)
    for cx in range(cx0,cx1+1):
      for cy in range(cy0,cy1+1):
        jobs={(i,j):ex.submit(fetch,z,4*cx+i,4*cy+j) for i in range(4) for j in range(4)}
        im=Image.new('RGB',(1024,1024),(40,48,40)); n=0
        for (i,j),f in jobs.items():
            p=f.result()
            if p:
                try: im.paste(Image.open(p).convert('RGB'),(256*i,256*j)); n+=1
                except Exception: pass
        os.makedirs(f"{OUT}/{cz}/{cx}",exist_ok=True)
        im.save(f"{OUT}/{cz}/{cx}/{cy}.jpg",quality=80,optimize=True,progressive=True)
        info.append((z,cz,cx,cy,n))
    print("zoom",z,"chunks x",cx0,cx1,"y",cy0,cy1,flush=True)
print(sum(1 for r in info if r[4]<16),"chunks with missing tiles")
