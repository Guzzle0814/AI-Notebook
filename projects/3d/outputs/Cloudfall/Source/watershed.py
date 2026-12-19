"""Eroded lake arch, shore shelves, high forest and wind-torn ribbons of water."""
# Coordinates are the same survey axes as land.py. Only free-standing
# geometry is used. The aperture is open in every view.
random.seed(3451)
group('Islands / The limestone gate')
def gate(t,s,r,h,skew):
    path=[];cols=[]
    for j in range(45):
        u=j/44
        a=pi*(u-.5)*1.185
        centre=vp(t+skew*r*sin(a)+.48*sin(a*2.1),s+r*sin(a),SEA+.19+h*cos(a)+.35*sin(a*4.57))
        width=.612+1.32*abs(sin(a))**3.4+.183*sin(4.4*a)
        layer=[]
        for k in range(15):
            b=k*TAU/15
            f=vp(cos(b)*width*1.08,sin(b)*sin(a)*width,sin(b)*cos(a)*width*.82)
            q=centre+f
            crack=fb(q.x*.49,q.y*.48,q.z*.49)
            layer.append(centre+f*(1+.37*crack+.092*sin(j*3.5)))
            color=blend('7d918f','ebe6cf',clamp(.42+sin(b)*.32+crack*.48+.11*n3(j,k)))
            cols.append(blend(color,'799354',clamp(.38+crack*.86)*max(0,sin(b))**3))
        path.append(layer)
    rings(path,'d1cbb9','stone',False,True,cols)
    for side in [-1,1]:
        anchor=vp(t+skew*r*side,s+r*side,SEA+.8)
        for i in range(33):
            a=R()*TAU;w=uniform(1.2,4.93)
            p=anchor+D*side*1.07+vp(w*cos(a),w*sin(a)*.79,uniform(-.62,1.18))
            boulder(p,uniform(.46,1.55),3.77,pick(['b2b298','d2cdb8','708789','9fada1']),.7,n=7,detail=3)
            if R()<.68:ping(p,uniform(.44,1.1),pick(['638449','789848','477754']),tall=.66)
    for j in range(4,42,2):
        p=path[j][4]
        ping(p,uniform(.27,.67),pick(['739247','99ae54','618949','436346']),tall=.74)
        if j in (10,11,31,35):fir(p,uniform(1.15,1.94),'27594a')
gate(104.3,23.05,5.94,5.01,-.18)
# Preserve a water corridor to the far lake behind the arch.
for (name,material8),data in parts.items():
    if not name.startswith(('Valley / Limestone','Valley / Sunlit','Islands / Shoals')):continue
    verts=data[0]
    for i,xyz in enumerate(verts):
        q=V(xyz)
        if q.z<SEA-.41:continue
        t,s=q.dot(F),q.dot(D)
        if 109<t<153 and abs(s-24)<6.8:
            f=clamp((6.8-abs(s-24))*.59)*clamp((t-109)*.34)*clamp((153-t)*.178)
            verts[i]=tuple(q-Z*(f*9.4))


# A ribbon of light travels around the edges of limestone shoals.
group('Islands / Littoral foam')
for t,s,l,r,z in shore:
    for j in range(int(12+2*l)):
        offset=R()*TAU
        span=uniform(.12,.74)
        stretch=uniform(1.08,1.35)
        w=uniform(.019,.093)
        rws=[];cws=[]
        for i in range(10):
            u=i/9;a=offset+u*span
            swell=stretch+.05*sin(a*6.65+offset*1.4)+.04*sin(a*17)
            q=vp(t+l*cos(a)*swell,s+r*sin(a)*swell,SEA+.087+.014*sin(a*4.61))
            b=vp(cos(a),sin(a),0)*(.002+w*(sin(pi*u)**.64))
            rws.append([q-b,q+b]);cws.extend(['a5d7d0','e9f6db'])
        grid(rws,cws,'foam')

# New trees have asymmetric branch sprays with a sunlit upper side.
def spruce8(p,h,c):
    p=V(p);lean=vp(uniform(-.081,.074),uniform(-.067,.09),1)
    rod(p-Z*.09*h,p+lean*h,.028*h,'52483a','wood',.006*h,6,False)
    for k in range(6):
        a=k*2.408+.2*n3(p.x,p.y,k)
        u=.155+.134*k
        b=p+lean*u*h
        w=(.204-.022*k)*h
        rows=[];co=[]
        for ring in range(3):
            row=[]
            for j in range(13):
                th=a+j*TAU/13
                span=w*(1 if j%2 else .69)*uniform(.83,1.19)
                x=vp(cos(th),sin(th),0)
                q=b+x*span*[.61,1,.041][ring]
                q+=Z*h*([-.049,-.012,.296-.012*k][ring]+uniform(-.032,.026))
                row.append(q)
                co.append(tint(c,[.52,.85,1.09][ring]*(.93+k*.023)*uniform(.84,1.23)))
            rows.append(row)
        rings(rows,c,'leaf',False,True,co)
# Resolve fine layers against actual surfaces to avoid unsupported clumps.
from mathutils.bvhtree import BVHTree
def solid8(keys):
    verts=[];faces=[]
    for (name,m),(pts,fs,co,sm) in parts.items():
        if m not in ('stone','grass') or not name.startswith(keys):continue
        k=len(verts)
        verts.extend(pts);faces.extend([tuple(idx+k for idx in f) for f in fs])
    return BVHTree.FromPolygons(verts,faces)
bed8=solid8(('Grotto /','Valley / Limestone','Valley / Sunlit','Islands /'))
group('Valley / High fir woods')
for i in range(430):
    t=uniform(8,90);side=pick([-1,1]);s=outer(side,t)+side*uniform(.3,11.7)
    q,n,_,_=bed8.ray_cast(vp(t,s,24),-Z,54.37)
    if q==None or abs(n.z)<.45:continue
    h=uniform(1.32,3.67)*(.99 if t<45 else .91)
    if i%3!=1:spruce8(q-Z*.067*h,h,pick(['25443e','315f4b','2f604b','477755','527957']))
    for k in range(4):
        p=q+vp(uniform(-.54,.58),uniform(-.53,.57),-.075)
        ping(p,uniform(.32,.86),pick(['507b4b','759248','90a954','668648','90af5f']),tall=uniform(.51,.88))
group('Islands / Riparian thickets')
for i in range(540):
    t,s,l,r,z=pick(shore[:9])
    p,n,_,_=bed8.ray_cast(vp(t+uniform(-.91,.91)*l,s+uniform(-.91,.91)*r,-20),-Z,10.84)
    if p==None or abs(n.z)<.47 or p.z> -26.8:continue
    ping(p,uniform(.25,.97),pick(['669546','688647','3c7346','83ad51','598957','9bb457','7c9a52']),tall=uniform(.56,.91))

group('Grotto / Rain garden')
for i in range(690):
    t=uniform(5.15,39)
    R()  # Preserve the established distribution of strata.
    q,n,_,_=bed8.ray_cast(vp(t,8,uniform(-13,10)), -D,17)
    if q is None or q.dot(D)>2.35 or abs(q.x-4.21)<.62 and abs(q.y-4.18)<.62: continue
    # Keep both free-fall channels clear of the fractured rock cladding.
    if abs(t-13.1)<1.87 and -3.74<q.dot(D)<1.29:continue
    if t<8.52 or t<15 and q.z>3.84:continue
    if n.dot(D)<0:n=-n
    if n.z<-.42:continue
    r=uniform(.11,.71)*(.81 if t<9 else 1.29)
    q=q-n*r*.39
    with local(q,rot(0,uniform(-21,12),uniform(-36,11))):
        boulder((0,0,0),(1.48*r,r),r*uniform(.64,2.05),pick(['45505d','394256','435263','516262','4f605b']),.76,n=7,detail=2)
    if R()<.75:
        for k in range(4):
            p=q+vp(uniform(-.79,.84)*r,uniform(-.61,.65)*r,.038*r)
            ping(p,uniform(.33,.74)*r,pick(['657b39','446336','335e44','6b8f45','638242','859943']),tall=.64)
        if t<22 and R()<.18:vine(q+D*.63*r,uniform(.36,1.58),uniform(.08,.143),pick(foliage))
del bed8

# The thickness of each moving sheet is tapered from centre to edges.
group('Falls / Sun ribbons')
for q,w,h,num in [((4.21,4.18,0),1.46,9,10),((2.25,3.82,0),.32,8,3),(vp(13,-1.16,0),3.23,6.1,14),(vp(22,-2.65,0),1.1,-4.1,6)]:
    for k in range(num):
        x=((k+.5)/num-.5)*w
        r=w/num*uniform(.42,1.58)
        o=V(q)+D*x+F*uniform(-.22,.28)*w
        seed=R()*21
        rows=[];cols=[]
        for j in range(65):
            u=j/64;z=mix(h+.201,SEA,u**1.47)
            drift=sin(.57*z+seed)*.041+.078*sin(.24*z+.4*seed)+.22*u*u
            centre=o+Z*z+D*drift+F*(.247-.812*exp(-u*36)+.061*sin(1.72*z+seed)+.57*u*u)
            layer=[]
            for i in range(7):
                f=(i-3)/3
                layer.append(centre+D*r*f*(.83+.34*u+.15*sin(z*1.24+seed))+F*(.075*f*f+.011*sin(1.92*z+i)))
                cols.append(blend('bce7f5','f1f9f9',clamp(.48+.32*sin(.91*z+seed+i)+.16*u)))
            rows.append(layer)
        grid(rows,cols,'fall')
    for j in range(28):
        a=R()*TAU
        q2=V(q)+Z*SEA+vp(cos(a)*uniform(.25,2)*w,sin(a)*uniform(0,1.23)*w,uniform(.24,1.29))
        oval(q2,(w*1.02,w*.96,uniform(.44,1.58)),'e5f5ff','mist',n=9,m=5)
# The spray drifts beyond the bright curtain into the view. Keep its centre open.
group('Falls / Spray in sunlight')
for i in range(43):
    q=V((4.21,4.18,0))+D*uniform(-.94,.94)+F*uniform(-.57,.45)+Z*uniform(-10,7)
    oval(q,(uniform(.32,.91),uniform(.34,.73),uniform(.97,2.36)),'dbf2fe','spray',n=10,m=7)

# Break the clean skyline with small, light-catching rock lips and alpine flowers.
random.seed(1781)
rim8=solid8(('Grotto / Slate','Grotto / Eroded','Grotto / Hanging springs','Grotto / Rain garden'))
group('Grotto / Saxifrage ledge')
for side in (0,1,2):
    for i in range([161,119,203][side]):
        x,y=[(uniform(.27,2.84),uniform(1.52,3.02)),(uniform(3.65,6.58),uniform(-1.94,-.57)),(uniform(1.89,5.43),uniform(2.32,4.27))][side]
        p,n,_,_=rim8.ray_cast(V((x,y,11.25 if side==2 else 2.24)),-Z,4.81)
        if p is None or n.z<.41:continue
        if side==2 and (p.z<7 or x>4.27 and y>3.1):continue
        r=uniform(.053,.224)*[.85,1.1,1.73][side]
        c=pick(['2f4553','344b54','4a5460','63716d','465361'])
        slateShard(p,r,r*1.23,c)
        if R()<.72:
            p+=Z*r*.1
            ping(p,r*.98,pick(['3f7141','44623e','527546','4e6041']),tall=.39)
            for k in range(2 if side==2 else 5):
                d=uniform(0,TAU)
                vec=V((cos(d),sin(d),uniform(0,.97)))
                blade(p,p+vec*r*uniform(.51,1.34),r*.18,pick(['517942','6a8a4e','91ac57','487454']),r*.34,uniform(-.66,.61))
            if R()<.22 and side<2:flower(p,r*1.26,pick(['ffdb91','dccef9','f2cd65','ffede1']))
            if R()<.085 and side==2:vine(p,uniform(.75,2.21),uniform(.073,.137),pick(foliage))
del rim8

# Soft, separated banks of cloud catch light at the snow line.
group('Valley / Windward clouds')
for j in range(24):
    a=j*TAU/24+uniform(-.05,.05)
    c=vp(12+cos(a)*uniform(78,136),sin(a)*uniform(81,128),uniform(-10,10))
    if c.dot(F)>54 and abs(c.dot(D)-22)<41:continue
    for k in range(6):
        p=c+vp(uniform(-6,6),uniform(-6,6),uniform(-1.05,.94))
        rad=uniform(4,12)
        oval(p,(rad,rad*uniform(.52,1.11),uniform(.92,2.82)),pick(['fffcf3','dae8f7','e8f2ff']),'cloud',rot(0,0,uniform(-35,35)),n=16,m=9)

# Scree and clinging plants follow the curved upper surface of the stone gate.
random.seed(153)
group('Islands / Stonecrop and scree')
arch8=solid8(('Islands / The limestone gate',))
for i in range(470):
    s=uniform(15.3,30.5);t=104.3+uniform(-2.9,1.8)-.19*(s-23)
    p,n,_,_=arch8.ray_cast(vp(t,s,-21),-Z,9.91)
    if p is None or abs(n.z)<.13:continue
    r=uniform(.054,.288)
    boulder(p+Z*r*.31,r,r*1.22,pick(['a1af90','aebca4','66796c','819586','b9bd9f']),.78,n=6,detail=2)
    if R()<.75:
        for k in range(3):
            q=p+vp(uniform(-.16,.16),uniform(-.19,.19),.083)
            ping(q,uniform(.092,.291),pick(['729b52','466b3d','8ba34f','58772e','93af55','3d6b4f']),tall=uniform(.63,.98))
    if R()<.041 and p.z< -26:spruce8(p,uniform(.96,2.08),pick(['427159','365d4d','285348']))
# Trailing sedges along the shaded front of the arch.
for i in range(39):
    s=uniform(16.7,29.72)
    h=-30.81+4.98*sqrt(max(0,1-((s-23.05)/5.94)**2))
    p,n,_,_=arch8.ray_cast(vp(98,s,h+.2),F,11)
    if p is None:continue
    L=uniform(.27,1.31)
    for j in range(3):
        q=p+D*.056*j
        end=q-Z*L*uniform(.38,1.0)
        tube([q,q-F*.14-Z*.13,end-F*.21],[.027,.021,.003],pick(['487047','708a3a','457459']),'leaf',n=4,steps=3)
        for z in range(6):
            u=z/6
            pq=lerp(q,end,u)-F*(.21*sqrt(u))
            ping(pq,uniform(.037,.085),pick(['789747','56834a','a3b456']),tall=.91)
del arch8
# Sparser narrow strands under the vertical stream, with a broken white crest.
group('Falls / Glittering runoff')
for i in range(102):
    q=vp(uniform(12.99,13.77),uniform(-2.09,.25),uniform(-4.71,5.58))
    w=uniform(.005,.032)
    length=uniform(.24,3.7)
    rod(q,q-Z*length+D*.031,w,pick(['c4e9fa','b3dff4','ddfafc']),'streak',w*.13,n=5)
for i in range(32):
    p=vp(uniform(12.87,13.35),uniform(-2.74,.21),uniform(5.71,6.1))
    oval(p,(.23,.22,.11),'d9efff','spray',n=8,m=6)
