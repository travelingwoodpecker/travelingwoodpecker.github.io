import json, math, sys, os
from shapely.geometry import shape, box, LineString, Polygon, MultiPolygon
from shapely.ops import unary_union

NE = '/home/claude/ne/'
W, H = 600, 320
PAD = 18

def load(fn):
    return json.load(open(NE + fn))['features']

C10 = load('ne_10m_admin_0_countries.geojson')
A1 = load('ne_50m_admin_1_states_provinces_lakes.geojson')

PLANS = {
 'european-alps': dict(src='c10', countries=['DEU','AUT','ITA','CHE','LIE','FRA','SVN'], borders=True, route=[
   ('Munich',11.58,48.14),(None,12.45,47.86),(None,12.80,47.32),(None,12.84,47.07),('Lienz',12.77,46.83),
   (None,12.14,46.54),(None,12.05,46.48),(None,11.81,46.49),(None,11.76,46.51),('Schlanders',10.77,46.63),
   (None,10.45,46.53),(None,10.42,46.60),(None,10.14,46.54),(None,10.02,46.41),(None,9.95,46.75),('Chur',9.53,46.85),
   (None,8.67,46.66),('Andermatt',8.59,46.64),(None,8.41,46.57),(None,8.33,46.56),(None,8.45,46.73),(None,8.59,46.64),
   (None,8.57,46.56),(None,8.79,46.17),(None,8.70,46.06),('Menaggio',9.24,46.02),(None,9.37,46.13),(None,9.87,46.17),
   (None,10.37,46.47),(None,10.45,46.53),(None,11.16,46.67),('Bolzano',11.35,46.50),(None,11.16,46.67),(None,11.10,46.90),
   (None,10.93,47.10),(None,11.10,47.49),(None,11.58,48.14)],
   labels={'Munich':'r','Lienz':'r','Schlanders':'b','Chur':'t','Andermatt':'l','Menaggio':'b','Bolzano':'r'}),
 'appalachian-backroads': dict(src='a1', countries=['USA'], borders=True, route=[
   ('Nashville',-86.78,36.16),(None,-85.50,36.16),(None,-85.03,35.95),('Knoxville',-83.92,35.96),
   (None,-83.80,36.25),(None,-83.57,36.45),(None,-83.67,36.60),(None,-83.11,36.69),(None,-83.03,36.76),
   (None,-82.78,36.87),('Wise',-82.58,36.98),(None,-83.32,36.84),(None,-83.21,36.53),(None,-83.01,36.41),
   (None,-82.78,36.87),(None,-82.58,36.98),(None,-82.58,36.64),(None,-81.79,36.63),(None,-81.36,36.62),
   (None,-81.51,36.83),('Tazewell',-81.52,37.11),(None,-82.10,37.28),(None,-81.58,37.43),(None,-81.31,37.32),
   (None,-80.89,37.67),(None,-80.64,37.73),('The Greenbrier',-80.30,37.80),(None,-80.54,37.59),(None,-80.81,37.33),
   (None,-80.11,37.50),(None,-80.00,37.79),('Hot Springs',-79.82,38.00),(None,-79.79,38.05),(None,-79.58,38.41),
   (None,-79.37,38.83),('Elkins',-79.85,38.93),(None,-79.98,38.71),(None,-80.10,38.27),(None,-80.27,38.20),
   (None,-80.53,38.22),(None,-80.85,38.28),('Fayetteville',-81.10,38.05),(None,-81.12,38.12),(None,-81.19,38.17),
   (None,-81.08,38.46),('Parkersburg',-81.56,39.27),(None,-81.45,39.42),('Athens',-82.10,39.33),(None,-82.41,39.54),
   (None,-82.54,39.43),(None,-82.23,39.58),(None,-82.10,39.33),
   (None,-82.64,39.05),(None,-82.99,38.73),(None,-83.75,38.65),(None,-84.25,38.21),('Lexington',-84.50,38.04),(None,-85.47,37.81),(None,-85.74,37.57),(None,-85.91,36.99),(None,-86.78,36.16)],
   labels={'Nashville':'b','Knoxville':'b','Wise':'l','Tazewell':'b','The Greenbrier':'b','Hot Springs':'r',
           'Elkins':'r','Fayetteville':'l','Parkersburg':'r','Athens':'t','Lexington':'l'}),
 'scotland': dict(src='c10', countries=['GBR','IRL'], borders=False, route=[
   ('Inverness',-4.22,57.48),(None,-5.07,57.58),(None,-5.50,57.40),(None,-5.81,57.43),(None,-5.65,57.52),('Torridon',-5.52,57.55),
   (None,-5.30,57.60),(None,-5.69,57.73),(None,-5.60,57.77),('Ullapool',-5.16,57.90),(None,-5.24,58.15),(None,-5.20,58.24),
   (None,-5.10,58.26),(None,-5.16,58.35),('Durness',-4.75,58.57),(None,-4.42,58.48),(None,-4.24,58.53),(None,-3.52,58.59),
   (None,-3.37,58.67),("John o' Groats",-3.07,58.64),(None,-3.09,58.44),(None,-3.65,58.12),('Dornoch',-4.03,57.88),
   (None,-4.22,57.48),(None,-3.61,57.33),(None,-3.38,57.25),('Braemar',-3.40,57.01),(None,-3.42,56.88),(None,-3.34,56.59),
   (None,-2.71,56.50),('St Andrews',-2.80,56.34)],
   labels={'Inverness':'b','Torridon':'l','Ullapool':'l','Durness':'t','John o\' Groats':'t','Dornoch':'r','Braemar':'r','St Andrews':'r'}),
 'canadian-rockies': dict(src='a1', countries=['CAN','USA'], borders=True, route=[
   ('Vancouver',-123.12,49.28),(None,-123.15,49.70),(None,-122.96,50.12),(None,-122.80,50.32),('Lillooet',-121.94,50.69),
   (None,-121.32,50.81),(None,-121.40,51.30),(None,-120.21,51.43),('Clearwater',-120.04,51.65),(None,-120.03,51.96),
   (None,-120.04,51.65),(None,-119.29,52.10),('Valemount',-119.27,52.83),(None,-119.15,53.04),
   ('Jasper',-118.08,52.87),(None,-117.63,52.73),(None,-118.08,52.87),(None,-117.23,52.22),(None,-116.52,51.97),(None,-116.18,51.43),('Banff',-115.57,51.18),
   (None,-116.18,51.43),(None,-116.48,51.40),(None,-116.48,51.50),(None,-116.48,51.40),(None,-115.92,51.26),
   (None,-116.05,51.03),(None,-116.05,50.62),(None,-116.03,50.50),(None,-115.86,50.16),('Kimberley',-115.98,49.67),
   (None,-115.77,49.51),(None,-116.23,49.04),(None,-116.51,49.10),(None,-116.82,49.70),(None,-116.91,49.62),
   ('Kaslo',-116.91,49.91),(None,-117.36,49.99),(None,-117.37,49.99),(None,-117.39,49.75),(None,-117.66,49.32),
   ('Grand Forks',-118.44,49.03),(None,-118.68,49.10),(None,-119.05,49.05),(None,-119.47,49.03),(None,-119.83,49.20),
   ('Princeton',-120.51,49.46),(None,-120.79,50.11),(None,-121.35,50.42),(None,-121.58,50.23),(None,-121.56,50.08),(None,-121.44,49.87),(None,-121.43,49.56),('Hope',-121.44,49.38),(None,-121.77,49.24),(None,-122.20,49.16),(None,-122.31,49.13),(None,-123.12,49.28)],
   labels={'Vancouver':'b','Lillooet':'l','Clearwater':'l','Valemount':'l','Jasper':'r','Banff':'r','Kimberley':'r','Kaslo':'r','Grand Forks':'b','Princeton':'r','Hope':'l'}),
 'bc-short': dict(src='a1', countries=['CAN','USA'], borders=True, route=[
   ('Vancouver',-123.12,49.28),(None,-123.14,49.30),(None,-123.27,49.37),(None,-123.15,49.70),(None,-122.96,50.12),(None,-122.80,50.32),
   ('Lillooet',-121.94,50.69),(None,-121.32,50.81),(None,-121.40,51.30),(None,-120.21,51.43),('Clearwater',-120.04,51.65),(None,-120.03,51.96),
   (None,-120.04,51.65),('Kamloops',-120.33,50.67),(None,-119.68,50.82),(None,-119.28,50.70),(None,-119.14,50.55),(None,-119.27,50.27),
   ('Kelowna',-119.50,49.89),(None,-119.59,49.49),(None,-119.83,49.20),(None,-120.51,49.46),('Merritt',-120.79,50.11),(None,-120.81,50.49),
   (None,-121.28,50.72),(None,-121.32,50.81),(None,-121.31,50.77),(None,-121.35,50.42),(None,-121.58,50.23),(None,-121.56,50.08),
   (None,-121.44,49.87),(None,-121.43,49.56),('Hope',-121.44,49.38),(None,-121.77,49.24),(None,-121.78,49.30),(None,-121.77,49.24),
   (None,-122.20,49.16),(None,-122.31,49.13),(None,-123.12,49.28)],
   labels={'Vancouver':'b','Lillooet':'l','Clearwater':'r','Kamloops':'r','Kelowna':'r','Merritt':'r','Hope':'b'}),
 'central-coast': dict(src='a1', countries=['USA'], borders=False, route=[
   ('Los Angeles',-118.37,33.93),(None,-118.50,34.01),(None,-118.60,34.09),(None,-118.61,34.17),(None,-118.81,34.15),
   (None,-118.87,34.04),(None,-119.06,34.09),(None,-119.20,34.17),('Ventura',-119.26,34.25),
   (None,-119.25,34.45),(None,-119.33,34.65),(None,-119.48,34.83),(None,-119.55,34.92),(None,-119.40,35.06),(None,-119.46,35.14),
   (None,-119.62,35.31),(None,-120.00,35.32),(None,-120.36,35.37),(None,-120.52,35.52),('Paso Robles',-120.69,35.63),
   (None,-120.86,35.66),(None,-120.81,35.57),(None,-120.89,35.44),(None,-120.85,35.37),(None,-120.83,35.31),(None,-120.66,35.28),
   (None,-120.60,35.20),(None,-120.59,35.12),(None,-120.57,34.97),('Orcutt',-120.44,34.87),
   (None,-120.28,34.74),(None,-120.30,34.63),(None,-120.19,34.61),(None,-120.14,34.60),(None,-120.12,34.67),(None,-120.29,34.86),
   (None,-120.25,35.00),(None,-120.43,34.95),(None,-120.44,34.87),
   (None,-120.50,34.75),(None,-120.46,34.64),(None,-120.40,34.65),(None,-120.30,34.63),(None,-120.35,34.60),(None,-120.47,34.60),
   (None,-120.50,34.51),(None,-120.47,34.60),(None,-120.30,34.63),(None,-120.28,34.74),(None,-120.44,34.87),
   (None,-120.28,34.74),(None,-120.12,34.67),(None,-119.98,34.74),(None,-119.93,34.70),(None,-120.08,34.61),('Buellton',-120.19,34.61),
   (None,-120.12,34.67),(None,-120.14,34.60),(None,-120.17,34.53),(None,-120.22,34.47),(None,-120.07,34.46),(None,-120.22,34.47),(None,-120.19,34.61),
   (None,-120.08,34.61),(None,-119.84,34.53),(None,-119.70,34.43),(None,-119.52,34.40),(None,-119.48,34.37),(None,-119.29,34.28),
   (None,-118.76,34.15),(None,-118.80,34.01),(None,-118.68,34.03),(None,-118.50,34.01),(None,-118.37,33.93)],
   labels={'Los Angeles':'r','Ventura':'r','Paso Robles':'r','Orcutt':'l','Buellton':'b'}),
 'utah-canyon-country': dict(src='a1', countries=['USA'], borders=True, route=[
   ('Moab',-109.55,38.57),(None,-109.34,37.87),(None,-109.48,37.62),('Bluff',-109.55,37.28),(None,-109.72,37.24),(None,-109.82,37.25),
   (None,-109.93,37.27),('Mexican Hat',-109.86,37.15),(None,-109.93,37.20),(None,-109.93,37.30),(None,-110.00,37.60),(None,-110.17,37.64),
   (None,-110.40,37.87),(None,-110.62,38.10),('Hanksville',-110.71,38.37),(None,-111.13,38.27),(None,-111.05,38.00),(None,-110.99,37.85),
   (None,-111.04,37.86),(None,-111.30,37.87),('Boulder',-111.42,37.91),(None,-111.62,37.95),('Escalante',-111.60,37.77),(None,-111.50,37.83),(None,-111.42,37.91),(None,-111.40,38.15),('Torrey',-111.42,38.30),(None,-111.26,38.28),
   (None,-111.24,38.20),(None,-111.26,38.28),(None,-110.71,38.37),(None,-110.70,38.57),(None,-110.65,38.75),(None,-110.40,38.99),
   ('Green River',-110.16,38.99),(None,-109.83,38.95),(None,-109.55,38.57),(None,-109.70,38.62),(None,-109.74,38.47),(None,-109.80,38.55),
   (None,-109.82,38.31),(None,-109.82,38.47),(None,-109.62,38.66),(None,-109.55,38.57)],
   labels={'Moab':'r','Bluff':'r','Mexican Hat':'b','Hanksville':'r','Boulder':'r','Escalante':'b','Torrey':'t','Green River':'t'}),
 'socal-desert-wine-golf': dict(src='a1', countries=['USA','MEX'], borders=True, route=[
   ('Los Angeles',-118.37,33.92),(None,-118.30,33.80),(None,-118.15,33.75),(None,-118.00,33.66),(None,-117.90,33.60),
   ('Laguna Beach',-117.78,33.54),(None,-117.70,33.47),(None,-117.61,33.43),(None,-117.45,33.30),(None,-117.38,33.20),
   ('Carlsbad',-117.33,33.13),(None,-117.30,33.21),(None,-117.22,33.29),(None,-117.08,33.37),(None,-116.86,33.36),
   (None,-116.76,33.24),(None,-116.67,33.11),('Julian',-116.60,33.08),(None,-116.57,32.95),(None,-116.42,32.87),
   (None,-116.48,32.84),(None,-116.27,32.66),('Jacumba',-116.19,32.62),(None,-116.10,32.67),(None,-115.99,32.74),
   (None,-116.30,32.95),(None,-116.35,32.98),(None,-116.40,33.05),(None,-116.47,33.10),(None,-116.36,33.15),
   ('Borrego Springs',-116.38,33.24),(None,-116.52,33.21),(None,-116.63,33.28),(None,-116.86,33.44),(None,-116.67,33.56),
   (None,-116.58,33.61),(None,-116.38,33.72),('La Quinta',-116.31,33.68),(None,-116.38,33.72),(None,-116.55,33.83),
   (None,-116.65,33.92),(None,-116.88,33.93),('Idyllwild',-116.72,33.74),(None,-116.72,33.70),(None,-116.97,33.75),
   ('Temecula',-117.15,33.49),(None,-117.33,33.67),(None,-117.50,33.60),(None,-117.60,33.55),(None,-117.60,33.63),
   (None,-117.65,33.67),(None,-117.70,33.62),(None,-117.76,33.57),(None,-117.78,33.54),(None,-117.90,33.60),
   (None,-118.00,33.66),(None,-118.15,33.75),(None,-118.30,33.80),(None,-118.37,33.92)],
   labels={'Los Angeles':'l','Laguna Beach':'l','Carlsbad':'l','Julian':'l','Jacumba':'b','Borrego Springs':'r','La Quinta':'b','Idyllwild':'t','Temecula':'b'}),
 'japan-kyushu': dict(src='c10', countries=['JPN'], borders=False, ferry=[(23,24)], route=[
   ('Fukuoka',130.40,33.59),(None,130.94,33.32),(None,131.24,33.16),(None,131.24,33.08),('Kurokawa',131.14,33.08),
   (None,131.07,32.99),(None,131.05,32.88),(None,131.12,32.82),('Takachiho',131.31,32.71),(None,131.63,32.42),
   ('Miyazaki',131.43,31.91),(None,131.47,31.80),(None,131.47,31.65),(None,130.85,31.38),(None,130.66,31.58),
   ('Kagoshima',130.56,31.60),('Ibusuki',130.63,31.24),(None,130.44,31.37),('Kirishima',130.85,31.86),(None,130.83,32.04),
   (None,130.76,32.21),(None,130.60,32.51),('Kumamoto',130.71,32.80),(None,130.37,32.79),('Unzen',130.26,32.74),
   (None,130.05,32.84),(None,129.99,33.10),(None,130.30,33.25),(None,130.40,33.59)],
   labels={'Fukuoka':'t','Kurokawa':'r','Takachiho':'r','Miyazaki':'r','Kagoshima':'l','Ibusuki':'b','Kirishima':'l','Kumamoto':'t','Unzen':'b'}),
 'new-zealand': dict(src='c10', countries=['NZL'], borders=False, route=[
   ('Christchurch',172.64,-43.53),(None,171.93,-43.34),(None,171.56,-42.94),(None,171.21,-42.45),('Hokitika',170.97,-42.72),
   (None,170.81,-42.90),(None,170.18,-43.39),(None,170.02,-43.47),('Haast',169.04,-43.88),(None,169.35,-44.10),
   (None,169.23,-44.23),('Wanaka',169.13,-44.70),(None,169.01,-44.87),(None,168.83,-44.94),('Queenstown',168.66,-45.03),
   (None,168.72,-45.33),(None,168.24,-45.67),('Te Anau',167.72,-45.41),('Milford Sound',167.93,-44.67),(None,167.72,-45.41),
   (None,168.24,-45.67),(None,168.72,-45.33),(None,168.66,-45.03),(None,169.20,-45.04),(None,169.50,-44.58),
   (None,169.97,-44.49),(None,170.10,-44.26),('Lake Tekapo',170.48,-44.00),(None,170.83,-44.10),(None,171.24,-44.09),
   (None,172.64,-43.53)],
   labels={'Christchurch':'r','Hokitika':'l','Haast':'l','Wanaka':'r','Queenstown':'b','Te Anau':'l','Milford Sound':'l','Lake Tekapo':'r'}),
}

def fit(route):
    xs=[p[1] for p in route]; ys=[p[2] for p in route]
    lat0=(min(ys)+max(ys))/2; k=math.cos(math.radians(lat0))
    x0,x1=min(xs)*k,max(xs)*k; y0,y1=min(ys),max(ys)
    w,h=x1-x0,y1-y0
    # margin for labels
    mx,my=w*0.22+0.05,h*0.16+0.05
    x0-=mx;x1+=mx;y0-=my;y1+=my;w,h=x1-x0,y1-y0
    if w/h < W/H:
        nw=h*W/H; x0-=(nw-w)/2; x1=x0+nw
    else:
        nh=w*H/W; y0-=(nh-h)/2; y1=y0+nh
    s=W/(x1-x0)
    return k,x0,y1,s,(x0/k,y0,x1/k,y1)

def path(geom,P):
    out=[]
    polys=[geom] if geom.geom_type=='Polygon' else list(getattr(geom,'geoms',[]))
    for pg in polys:
        if pg.geom_type!='Polygon' or pg.is_empty: continue
        for ring in [pg.exterior]+list(pg.interiors):
            pts=[P(x,y) for x,y in ring.coords]
            if len(pts)<3: continue
            out.append('M'+'L'.join(f'{a:.1f},{b:.1f}' for a,b in pts)+'Z')
    return ''.join(out)

def lines(geom,P):
    out=[]
    gs=[geom] if geom.geom_type in('LineString','LinearRing') else list(getattr(geom,'geoms',[]))
    for g in gs:
        if g.geom_type not in('LineString','LinearRing'): continue
        pts=[P(x,y) for x,y in g.coords]
        out.append('M'+'L'.join(f'{a:.1f},{b:.1f}' for a,b in pts))
    return ''.join(out)

def build(slug,cfg):
    r=cfg['route'];k,x0,ytop,s,bb=fit(r)
    P=lambda lon,lat:((lon*k-x0)*s,(ytop-lat)*s)
    win=box(bb[0]-1,bb[1]-1,bb[2]+1,bb[3]+1)
    tol=(bb[2]-bb[0])/W*0.6
    feats=[f for f in C10 if f['properties'].get('ADM0_A3') in cfg['countries'] or f['properties'].get('ISO_A3') in cfg['countries']]
    land=unary_union([shape(f['geometry']).intersection(win) for f in feats]).simplify(tol)
    bord=''
    if cfg.get('borders'):
        if cfg['src']=='a1':
            subs=[shape(f['geometry']).intersection(win) for f in A1 if f['properties'].get('adm0_a3') in cfg['countries']]
        else:
            subs=[shape(f['geometry']).intersection(win) for f in feats]
        bl=[]
        for g in subs:
            if g.is_empty: continue
            b=g.boundary.difference(land.boundary.buffer(tol*1.5))
            bl.append(b.simplify(tol))
        bord=''.join(lines(b,P) for b in bl if not b.is_empty)
    pts=[P(lon,lat) for _,lon,lat in r]
    ferry=set()
    for a,b in cfg.get('ferry',[]): ferry.add(a)
    segs=[];cur=[pts[0]]
    for i in range(1,len(pts)):
        if i-1 in ferry:
            segs.append(('r',cur));segs.append(('f',[pts[i-1],pts[i]]));cur=[pts[i]]
        else: cur.append(pts[i])
    segs.append(('r',cur))
    rp=''.join(f'<path class="rt{" fy" if t=="f" else ""}" d="M'+'L'.join(f'{a:.1f},{b:.1f}' for a,b in seg)+'"/>' for t,seg in segs)
    dots='';labs=''
    seen=set()
    for (name,lon,lat) in r:
        if not name or name in seen: continue
        seen.add(name);x,y=P(lon,lat);pos=cfg['labels'].get(name,'r')
        dots+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4"/>'
        dx,dy,anc={'r':(8,4,'start'),'l':(-8,4,'end'),'t':(0,-9,'middle'),'b':(0,17,'middle')}[pos]
        labs+=f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{anc}">{name.replace("&","&amp;").replace(chr(39),"&#8217;")}</text>'
    svg=(f'<svg class="fmap" viewBox="0 0 {W} {H}" role="img" aria-label="Route map">'
         f'<path class="ld" d="{path(land,P)}"/>'
         +(f'<path class="bd" d="{bord}"/>' if bord else '')
         +rp+f'<g class="st">{dots}</g><g class="lb">{labs}</g></svg>')
    return svg

out={}
for slug,cfg in PLANS.items():
    out[slug]=build(slug,cfg);print(slug,len(out[slug]))
json.dump(out,open(sys.argv[1] if len(sys.argv)>1 else '/home/claude/maps/future_maps.json','w'))
