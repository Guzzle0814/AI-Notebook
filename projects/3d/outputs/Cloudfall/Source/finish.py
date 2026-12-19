# Observation gallery. The walkway centre line remains at y = -4.90.
group('Gallery / Canvas shade')
with local((1.338,-6.132,0),rot(0,0,180)):
    for x in [-1.837,1.864]:
        rod((x,0,0),(x,0,3.22),.054,iron,'metal')
        for z,c in [(.06,ink),(.237,steel),(1.112,orange),(2.439,brass),(3.163,iron)]:
            disc((x,0,z),.072,.068,c,'metal')
        collider((x,0,1.56),(.152,.152,3.3))
        for s in [-1,1]:
            beam((x,.03,2.59),(x,-.411,2.97),.066,.048,iron,.008,'metal')
        rod((x,-1.285,2.868),(x,.372,3.115),.039,iron,'metal')
        disc((x,0,3.224),.068,.046,brass,'metal')
    for y,z in [(-1.26,2.868),(.344,3.115)]:
        rod((-1.876,y,z),(1.881,y,z),.044,iron,'metal')
    for i in range(16):
        x=-1.785+i*.223
        rows=[];co=[]
        for j in range(11):
            t=j/10;y=mix(-1.269,.344,t)
            row=[]
            for k in range(4):
                u=k/3;xx=x+u*.223
                z=2.91+.252*t-.143*sin(t*pi)*(1+.063*sin((i+u)*pi))-.062*sin((i+u)*pi/16)
                row.append((xx,y,z))
                co.append(tint('e6c897' if i%2 else 'b76545',1+.048*cos(i+u)))
            rows.append(row)
        grid(rows,co,'fabric',True)
        # Rounded scallops with piped edge
        h=2.907-.061*sin((i+.5)*pi/16)
        path=[(x+k*.223/10,-1.303,h-.134-.055*sin(k*pi/10)) for k in range(11)]
        poly([(x,-1.294,h),(x+.223,-1.294,h)]+path[::-1],'e6c897' if i%2 else 'b76545','fabric',True)
        tube(path,.006,bone,'fabric',n=5,steps=1)
    # Dangling electric bulbs under the valance
    def cable(t):return V((-1.824+3.663*t,-1.246,2.82-.271*sin(pi*t)))
    tube([cable(i/16) for i in range(17)],.008,ink,'metal',n=6,steps=2)
    for i in range(11):
        q=cable((i+.49)/11)
        rod(q,q-Z*.069,.018,iron,'metal')
        oval(q-Z*.098,(.035,.035,.048),'ffd388','lamp')
    # Slatted wooden bench
    group('Gallery / Trail bench')
    for s in [-1,1]:
        box((s*.778,.003,.226),(.078,.538,.433),iron,.013,'metal')
        beam((s*.778,.213,.133),(s*.778,.292,.916),.063,.052,iron,.009,'metal')
        beam((s*.798,-.219,.437),(s*.798,-.219,.683),.048,.052,iron,.006,'metal')
        box((s*.798,0,.676),(.094,.556,.032),cedar,.009,'wood')
    for j in range(5):box((0,-.228+j*.105,.448),(1.808,.097,.051),pick([maple,cedar,'b9835e']),.009,'wood')
    for j in range(3):
        box((0,.209+.02*j,.612+j*.114),(1.797,.072,.109),pick([maple,'a27352']),.009,'wood',rot(-8))
    collider((0,0,.461),(1.837,.64,.934))
    notebook((.514,-.04,.476),.218,.302,.049,bluegreen,-16)
    mug((.227,-.051,.477),ivory)
    plant((-1.35,.032,.014),1.93,'ae593c',False,True)
    plant((-1.582,-.214,.014),.87,'466c65',True)
    plant((1.35,.002,.014),1.86,'526c74',True)
    for s in [-1,1]:collider((1.35*s,.012,.364),(.57,.575,.735))
    # Wind chime rings on uneven lengths of natural twine.
    with local((-1.668,-1.08,2.751)):
        tube([(-.115,0,-.154),(0,0,.069),(.118,0,-.153)],.003,brass,'fabric')
        disc((0,0,-.163),.127,.022,maple,'wood',24)
        for i,(x,y) in enumerate(circle(7)):
            q=V((x*.093,y*.093,-.166))
            rod(q,q-Z*.121,.0026,bone,'fabric',n=5)
            rod(q-Z*.104,q-Z*(.394+.053*i),.013,brass if i%2 else steel,'metal',n=10)
        rod((0,0,-.172),(0,0,-.711),.003,umber,'fabric')
        disc((0,0,-.417),.048,.021,maple,'wood')
        panel((0,0,-.797),.108,.183,.005,'698276',.002)
group('Gallery / Cliff planters')
def planter(p,w,angle):
    with local(p,rot(0,0,angle)):
        box((0,0,.166),(w,.346,.326),navy,.016,'metal',radius=.037)
        box((0,0,.333),(w+.044,.387,.084),maple,.013,'wood',radius=.038)
        box((0,0,.377),(w-.061,.284,.028),umber,.012,'stone')
        for y in [-.171,.171]:
            for j in range(2):
                panel((0,y,.126+.103*j),w-.035,.092,.023,cedar,.005,'wood')
            for x in [-w*.38,w*.38]:
                box((x,y,.188),(.054,.048,.36),iron,.008,'metal')
        for j in range(int(w*17)):
            d=uniform(-w*.46,w*.46);q=V((d,uniform(-.104,.104),.378))
            for k in range(5):
                a=uniform(0,TAU)
                blade(q,q+V((.167*cos(a),.167*sin(a),uniform(-.071,.227))),uniform(.014,.042),pick(foliage),uniform(.022,.073),uniform(-.41,.53))
            if j%2==0:flower(q,uniform(.189,.393),pick(['ffdd87','f8e9b6','ffe6eb','f58357']))
            if j%5==0:
                frond(q,(uniform(-1,1),uniform(-1,1),uniform(.03,.34)),uniform(.172,.28),pick(foliage),6)
        collider((0,0,.282),(w+.041,.392,.56))
planter((2.786,-2.595,0),1.31,0)
planter((-.11,-2.585,0),.796,0)
planter((9.936,-6.111,-.943),.788,90)
group('Gallery / Coin telescope')
# A dual eyepiece viewer on a cast brass pedestal.
with local((7.696,-3.432,-.941),rot(0,0,-27)):
    lathe((0,0,0),[(0,.263),(.027,.267),(.041,.221),(.084,.199),(.107,.136),(.363,.089),(.941,.076),(.974,.111),(1.017,.111),(1.041,.087)],bluegreen,'metal',32)
    for x,y in circle(8):bolt((.226*x,.226*y,.038),.019,Z)
    for h,r in [(.141,.126),(.386,.097),(.947,.095),(1.03,.104)]:disc((0,0,h),r,.029,brass,'metal',28)
    disc((0,0,1.067),.084,.106,iron,'metal',28)
    for s in [-1,1]:
        tube([(0,0,1.096),(.167*s,0,1.118),(.205*s,0,1.213),(.211*s,.015,1.41)],.035,bluegreen,'metal',n=12)
        disc((.211*s,0,1.4),.08,.047,brass,'metal',24,X)
        disc((.242*s,0,1.4),.052,.036,rubber,'metal',24,X)
        disc((.268*s,0,1.399),.019,.023,steel,'metal',8,X)
    with local((0,0,1.405),rot(-16)):
        box((0,0,0),(.391,.419,.216),bluegreen,.068,'metal',radius=.083,n=5)
        box((0,.102,0),(.406,.161,.232),brass,.031,'metal',radius=.052,n=4)
        for s in [-1,1]:
            lathe((s*.086,0,0),[(.14,.079),(.262,.086),(.268,.092),(.301,.092),(.302,.076)],iron,'metal',28,axis=Y)
            disc((s*.086,.296,0),.075,.007,'2c4f69','glass',32,Y)
            hoop((s*.086,.299,0),.081,.007,brass,'metal',Y)
            disc((s*.049,-.218,0),.043,.144,rubber,'metal',24,Y)
            hoop((s*.049,-.288,0),.043,.007,ink,'paint',Y)
            disc((s*.049,-.294,0),.031,.007,'34465e','glass',24,Y)
            rod((s*.174,-.014,0),(s*.256,-.21,-.142),.018,brass,'metal')
            rod((s*.256,-.21,-.142),(s*.259,-.268,-.233),.027,rubber)
        disc((0,0,.109),.069,.041,iron,'metal',24)
        disc((0,0,.126),.051,.017,brass,'metal',24)
    panel((0,-.108,.774),.183,.242,.063,ink,.014,'metal',r=.039)
    sign('07',(0,-.143,.816),.009,ivory)
    led((0,-.143,.715),.086,.021)
    collider((0,0,.795),(.512,.534,1.59),27)
# Eroded slate around the mouth of the spring. Place the moss from vertical
# surface samples, avoiding foliage hanging in the air above the rock.
group('Grotto / Lichen garden')
def slateShard(p,w,h,c):
    with local(p,rot(uniform(-9,9),uniform(-19,19),uniform(-19,19))):
        a=R()*TAU
        ring=[]
        for i in range(9):
            t=i*TAU/9+uniform(-.092,.092)+a
            ring.append(V((cos(t)*uniform(.87,1.14)*w,sin(t)*uniform(.81,1.13)*w,0)))
        rows=[];cs=[]
        for j,(z,r) in enumerate([(-h,1.33),(-h*.36,1),(-h*.108,.92),(0,.684),(.061*h,.44)]):
            row=[]
            for q in ring:
                d=V((q.x*r,q.y*r,z))+V((.04*w*j,-.018*w*j,uniform(-.078,.078)*h))
                row.append(d)
                cs.append(tint(c,uniform(.78,1.18)*(.77+.057*j)))
            rows.append(row)
        rings(rows,c,'stone',False,True,cs)
def scatterRock(a,b,n,dr):
    for i in range(n):
        t=R()
        p=lerp(a,b,t)
        p+=V((uniform(-.15,.15),uniform(-.114,.28),uniform(-.26,.26)))
        w=uniform(.093,.353)
        slateShard(p,w,uniform(.73,1.47),pick(['324152','334054','2a364c','43515b','3d4b59','5a6065']))
        if R()<.52:
            q=p+Z*.043
            ping(q,w*.83,pick(['345449','27483c','506844','49643e']),tall=.42)
            for j in range(6):
                d=V((cos(j*2.41),sin(j*2.41),0))
                v=q+d*uniform(.012,.123)
                blade(v,v+d*uniform(.079,.196)+Z*uniform(.012,.21),uniform(.019,.047),pick(foliage),uniform(.02,.063),uniform(-.65,.65))
            if R()<.42:frond(q,(uniform(-1,1),uniform(-1,1),uniform(-.6,.3)),uniform(.206,.39),pick(foliage),7)
        if R()<.23:flower(p,uniform(.14,.27),pick(['e4c767','fff5dc','c1beff']))
scatterRock((.28,1.754,1.35),(1.82,2.056,.639),27,1)
scatterRock((3.773,-1.071,-.179),(5.62,-1.317,.918),38,1)
scatterRock((5.604,-.876,.904),(6.473,-1.056,.674),17,1)
# Wisteria and creepers down the cliff face, on the overhang and by the head of the bed.
group('Grotto / Trailing vines')
def vine(p,length,width,c):
    a=R()*TAU
    pts=[]
    n=ceil(length/.071)
    for i in range(n+1):
        t=i/n
        q=V(p)+V((sin(a+t*7.45)*.065,-.095*sin(t*2.4)-.036*sin(t*4+a),-t*length))
        pts.append(q)
        u=(.92-.59*t)*width
        for s in [-1,1]:
            off=V((s*uniform(.71,1.36),uniform(-.66,.27),uniform(-1.06,-.29)))*u
            blade(q,q+off,.443*u,tint(c,uniform(.86,1.21)),.18*u,uniform(-.3,.3),-Y)
    tube(pts,[width*.067*max(1-(i/n)**3,.1) for i in range(n+1)],'514634','leaf',n=5,steps=1)
for i in range(14):
    vine((uniform(-.487,.35),uniform(1.193,1.334),uniform(3.24,3.718)),uniform(.924,2.24),uniform(.064,.123),pick(foliage))
for i in range(21):
    vine((uniform(2.721,4.311),uniform(3.018,3.213),uniform(8.17,8.41)),uniform(1.245,3.214),uniform(.068,.129),pick(foliage))
for i in range(11):
    vine((uniform(3.981,5.403),uniform(-1.806,-1.67),uniform(-.43,.019)),uniform(.61,2.752),uniform(.072,.136),pick(foliage))
# Accent clusters at the base of the cliff, following the plane toward the waterfall.
group('Grotto / Eroded strata')
for i in range(9):
    t=uniform(9.84,14.01)
    s=uniform(-4.32,-3.32)
    q=vp(t,s,uniform(.679,5.16))
    boulder(q,uniform(.84,1.612),q.z+33,pick(['3a4655','495666','425563','4a5962']),.82,(.22,-.11),n=9,detail=7)
    with local(q):
        for j in range(3):
            of=V((uniform(-.44,.44),uniform(-.7,.8),.13))
            ping(of,uniform(.43,.86),pick(['506d4b','486033','547442']),tall=.63)
for i in range(64):
    t=uniform(12,31);q=vp(t,uniform(-2.69,-.771),uniform(-19.2,-2.87))
    if (q.x-4.21)**2+(q.y-4.18)**2<4:continue
    boulder(q,uniform(.17,.76),q.z+33,pick(['607383','3a5565','5e7281','526676','5a707a']),.72,(.24,-.23),n=7,detail=5)
    if R()<.56:ping(q+Z*.094,uniform(.29,.57),pick(['407354','638849','3e6643']),tall=.67)
# A full mountain mass behind the bolted shelter, instead of a floating shed.
group('Grotto / Scree apron')
for i in range(53):
    x=uniform(-17,-9.15);y=uniform(-10.69,6.64)
    h=uniform(5.1,11.68)
    boulder((x,y,h),uniform(1.43,2.43),h+35,pick(rock),.77,(-.11,0),n=10,detail=6)
    grove((x,y,h+.061),(1.27,.98),4,.73)
for i in range(13):
    x=uniform(-6.39,-1.77);y=uniform(-7.75,-6.999)
    h=uniform(4.25,6.47)
    boulder((x,y,h),uniform(.264,.661),h+35,pick(rock),.81,(.14,-.08),n=8,detail=6)
# Light plates for the bridge in the blue hour.
group('Gallery / Footlights')
for i in range(8):
    x=3.65+i*.337;z=-(i+1)*.118
    for y in [-4.124,-5.699]:
        box((x+.276,y,z+.008),(.039,.167,.008),'ffc679',.003,'lamp')
# Pairs of alpine swifts in the thermal. All feather profiles are solid wedges.
random.seed(508)
for i,(t,s,h) in enumerate([(41,8.61,-9.8),(44.22,9.27,-10.42),(45.04,10.91,-10.22),(50.48,12.12,-12.64),(52.1,14.1,-12.41),(35.51,12.18,2.56),(37.11,10.1,3.21),(39.02,13.41,3.4),(38.04,15.08,2.98)]):
    group('Swifts / Bird '+str(i+1).zfill(2))
    with local(vp(t,s,h),rot(0,0,-64),.85+.061*(i%3)):
        oval((0,.021,.004),(.041,.137,.038),'373e4c','paint',n=10,m=7)
        oval((0,.117,.014),(.039,.046,.038),'2c3444','paint',n=10,m=6)
        oval((0,.055,-.014),(.03,.081,.028),'d7d4bf','paint',n=9,m=6)
        rod((0,.139,.009),(0,.195,.006),.017,'685544','paint',.001,6)
        for side in [-1,1]:
            ts=side
            slab([(.014*ts,-.061),(.089*ts,-.193),(.012*ts,-.133),(-.007*ts,-.095)],0,.009,'293142')
            a=[(.021,-.046,.011),(.172,-.048,.095),(.262,-.087,.114),(.428,-.234,.081),(.309,-.013,.121),(.154,.086,.106),(.02,.087,.016)]
            q=[(x*side,y,z+.016*(i%4)*x) for x,y,z in a]
            if side<0:q=q[::-1]
            rings([[V(p)-Z*.009 for p in q],q],'354050','paint')
            for k in range(3):
                x=.231+.054*k
                rod((ts*x,.025-.041*k,.112),(ts*(x+.068),-.12-.047*k,.1),.019,'303646','paint',.002,6)
# Tiny specks in the shaft of daylight use a separate non-shadowing material.
group('Grotto / Airborne pollen')
for i in range(123):
    p=(uniform(-.49,2.88),uniform(-2.4,.36),uniform(.43,3.12))
    k=uniform(.0011,.0041)
    oval(p,(k,k,k),pick(['f9d985','fff7d9','f4f4d6']),'glint',n=5,m=3)
