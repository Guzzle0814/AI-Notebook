# Cast aluminium survey station. Heights are measured from the planked floor.
def bolt(p,r=.012,axis=-Y):
    disc(p,r,r*.55,ink,'metal',8,axis)
    disc(V(p)+axis*r*.3,r*.72,r*.43,steel,'metal',6,axis)
def led(p,w,h=.018,c=cyan):panel(p,w,h,.009,c,min(.003,h*.23),'led')
def grate(p,w,h,n,side=False):
    panel(p,w,h,.024,rubber,.006,'metal',r=.025)
    x,y,z=p
    if side:
        for i in range(n):panel((x+w*.85*((i+.5)/n-.5),y-.014,z),w*.47/n,h*.76,.012,ink,.002)
    else:
        for i in range(n):panel((x,y-.014,z+h*.83*((i+.5)/n-.5)),w*.86,h*.54/n,.012,ink,.002)
def deck(x0,x1,y0,y1,h=0,wood=True):
    w=x1-x0;l=y1-y0
    center=((x0+x1)/2,(y0+y1)/2,h-.134)
    box(center,(w,l,.212),ink,.017,'metal')
    collider((center[0],center[1],h-.15),(w,l,.3),kind='wood' if wood else 'metal')
    if wood:
        n=round(l/.175);d=l/n
        for i in range(n):
            y=y0+d*(i+.5);x=x0
            while x1-x>.001:
                a=uniform(1.35,3.24)
                if x1-x-a<.54:a=x1-x
                box((x+a/2,y,h-.016),(a-.004,d-.003,.032),pick(['987252','9b775b','835d48','896650','786051','a07e61','825e46']),.003,'wood',n=1)
                for k in (x+.033,x+a-.033):disc((k,y,h+.0004),.004,.002,flint,'metal',6)
                x+=a
    else:
        n=ceil(w/.64);d=w/n
        for i in range(n):
            x=x0+d*(i+.5)
            box((x,center[1],h-.021),(d-.008,l-.008,.042),pick([iron,flint,'576273','627182']),.007,'metal')
            for s in [-1,1]:
                box((x,center[1]+s*l*.438,h+.0002),(d*.92,.036,.002),orange,.0004)
                for a in [-1,1]:bolt((x+a*.398*d,center[1]+s*l*.39,h+.003),.013,Z)
            for k in [-1,0,1]:box((x+k*d*.256,center[1],h+.001),(.029,l*.65,.003),rubber,.001)
def rail(a,b,h=.976,style=0):
    a,b=V(a),V(b);v=b-a;n=ceil(v.length/1.64)
    if not v.length:return
    mid=(a+b)*.5
    collider(mid+Z*.58,(v.length,.105,1.4),atan2(v.y,v.x)*180/pi,'rail')
    for i in range(n+1):
        q=a.lerp(b,i/n)
        box(q+Z*h*.49,(.068,.068,h),iron,.008,'metal')
        box(q+Z*.082,(.125,.125,.17),rubber,.014,'metal')
        box(q+Z*(h-.112),(.088,.088,.102),orange,.01)
        box(q+Z*(h-.159),(.09,.09,.016),gold,.002,'led')
    for t in [.24,.52,.8]:rod(a+Z*(h*t),b+Z*(h*t),.01,rubber,'metal',n=7)
    beam(a+Z*h,b+Z*h,.084,.071,steel if style else '856046',.015,'metal' if style else 'wood')
    beam(a+Z*.032,b+Z*.032,.094,.068,iron,.008,'metal')
group('Station / Cedar floor')
deck(-7.6,-.68,-6.68,1.08)
deck(-.68,3.65,-6.68,-2.28)
group('Station / East gallery')
rail((-.7,-2.34,0),(3.56,-2.34,0),.18,1)
rail((3.56,-2.34,0),(3.56,-3.96,0))
rail((3.56,-5.87,0),(3.56,-6.61,0))
rail((-.64,-6.61,0),(3.56,-6.61,0))
rail((-.744,-2.34,0),(-.744,-.67,0),.22,1)
collider((-.744,.897,.83),(.094,.357,1.64))
collider((-.704,.03,.58),(.122,1.49,1.36),kind='rim')
# bridge going down to an exterior viewing balcony
for i in range(8):
    x=3.65+i*.337;z=-(i+1)*.118
    box((x+.168,-4.91,z-.102),(.339,1.94,.204),iron,.012,'metal')
    box((x+.313,-4.91,z+.001),(.041,1.91,.008),orange,.003)
    for k in range(4):box((x+.048+.068*k,-4.91,z),(.015,1.72,.008),rubber,.002)
    collider((x+.168,-4.91,z-.12),(.337,1.94,.24),kind='metal')
    if not i%2:
        for y in (-3.99,-5.83):box((x+.16,y,z+.48),(.065,.065,1.03),iron,.009,'metal')
for y in (-3.99,-5.83):
    for t in [.22,.49,.76,1]:
        a=(3.55,y,t*.98);b=(6.39,y,t*.98-.99)
        rod(a,b,.01 if t<1 else .046,iron if t<1 else steel,'metal')
    collider((5,y,.08),(2.85,.08,2.48),kind='rail')
deck(6.346,10.32,-6.68,-2.86,-.944,False)
for a,b in [((6.42,-3.96),(6.42,-2.94)),((6.42,-2.94),(10.24,-2.94)),((10.24,-2.94),(10.24,-6.6)),((10.24,-6.6),(6.42,-6.6)),((6.42,-6.6),(6.42,-5.87))]:
    rail((*a,-.944),(*b,-.944),style=1)
for y in (-6.4,-3.18):
    beam((6,y,-3),(9.95,y,-1.2),.184,.155,flint,.018,'metal')
    rod((6.65,y,-1.1),(6.65,y,-14),.146,iron,'metal')
    rod((9.84,y,-1.1),(9.84,y,-13),.126,iron,'metal')
group('Station / Shelter')
def wall(origin,a,l):
    with local(origin,rot(0,0,a)):
        box((0,.136,2.25),(l,.226,4.5),ink,.017)
        collider((0,.078,2.28),(l,.239,4.6))
        n=round(l/.94)
        for j in range(n):
            x=-l*.5+l*(j+.5)/n
            for h,w in [(1.29,2.52),(3.518,1.9)]:panel((x,.005,h),l/n-.016,w,.055,pick([flint,'3f495d','4f596e','505970']),.012,'metal',r=.081)
            box((x-l/n*.49,-.025,2.2),(.063,.105,4.4),rubber,.013,'metal')
            for z in [.18,2.43,2.73,4.02]:
                bolt((x+l/n*.389,-.027,z))
        for z in [.14,2.562,3.9]:panel((0,-.077,z),l,.089,.133,iron,.014,'metal')
        for z in [2.796,2.957,3.075]:
            rod((-l/2,-.154,z),(l/2,-.154,z),.059 if z>2.8 else .046,timberPipe if z==2.957 else iron,'metal',n=14)
            for i in range(n):disc((l*((i+.31)/n-.5),-.154,z),.071,.057,bronzePipe,'metal',14,X)
timberPipe='907764';bronzePipe='a48a70'
wall((-4.135,1.11,0),0,6.94)
wall((-7.6,-2.78,0),90,7.85)
wall((-4.141,-6.68,0),180,6.94)
box((-4.045,-2.804,4.55),(7.3,8.3,.254),ink,.024,'metal')
for j in range(9):
    box((-4.15,-6.52+j*.93,4.336),(6.94,.174,.238),iron,.018,'metal')
    for x in (-6,-2.73):
        if j%2==0:box((x,-6.52+j*.93,4.204),(1.64,.092,.029),gold,.01,'lamp')
# weather seal at cave mouth
group('Station / Sliding shutter')
with local((-.878,1.014,0),rot(0,0,-44)):
    for x in [-.05,.082,.163]:
        beam((x,.05,.01),(x,.05,3.827),.071,.189,iron if x<.1 else steel,.009,'metal')
    for x in [-.23,-.32]:panel((x,.041,1.912),.084,3.81,.16,rubber,.013,'metal')
    for z in [.45,1.63,1.96,3.47]:
        panel((.097,-.095,z),.168,.26,.163,flint,.023,'metal')
        bolt((.096,-.184,z),.018)
    tube([(.174,-.057,.02),(.174,-.057,1.45),(.22,-.06,1.62),(.269,-.069,1.725),(.269,-.07,2.25),(.2,-.07,2.443),(.2,-.07,3.6)],.034,pale,'metal')
    collider((0,0,1.44),(.45,.296,2.89))
for z in [.68,1.178,1.712,2.228]:
    panel((-1.304,1.031,z),.632,.446,.16,iron,.018,'metal',r=.044)
    if z>1:grate((-1.304,.934,z),.502,.311,9,True)
    for x in [-1.563,-1.064]:
        for k in [-.164,.164]:bolt((x,.941,z+k))
# Equipment shelf behind the boots
group('Station / Logbook shelf')
with local((-2.342,.778,0)):
    box((0,.19,1.22),(1.28,.073,2.43),rubber,.016,'metal')
    collider((0,0,1.21),(1.35,.54,2.42))
    for z in [.074,.91,1.623,2.396]:
        box((0,0,z),(1.36,.51,.052),iron,.007,'metal')
        panel((0,-.26,z+.026),1.31,.052,.028,steel,.005,'metal')
    for x in [-.679,.681]:
        box((x,0,1.209),(.046,.5,2.401),flint,.012,'metal')
        panel((x,-.246,1.209),.061,2.41,.056,iron,.008,'metal')
    for j,z in enumerate([.11,.95,1.66]):
        for i in range(10):
            w=uniform(.042,.078);h=uniform(.277,.496);x=-.542+.09*i
            with local((x,-.034,z),rot(0,-6 if i<=3 else 0,0)):
                box((0,0,h/2),(w,.335,h),pick([flint,'554652','5c514d','416168','8a7266','49597b']),.006)
                box((0,.022,h*.502),(w*.74,.31,h-.003),'bdb6a3',.003)
                for a in [.12,.74,.86]:panel((0,-.17,h*a),w*.85,.01,.005,brass,.001)
        for k in range(3):
            box((.458,0,.038+z+k*.066),(.303,.366,.06),pick([flint,'67596a',iron]),.006,'paint',rot(0,0,uniform(-9,9)))
group('Grotto / Hanging basalt')
# Natural roof and shelter surround. Keep the open path clear.
for i in range(14):
    x=uniform(-4.4,-.57);y=uniform(1.96,3)
    boulder((x,y,5.64),uniform(.78,1.49),uniform(3.6,4.46),pick(rock),.84,n=12)
for i in range(14):
    x=uniform(-7.7,-1.46);y=uniform(-6,1)
    boulder((x,y,6.95),uniform(1.42,2.44),2.59,pick(rock),.87)
for i in range(25):
    x=uniform(-8,-1.3);y=uniform(-6,.61)
    boulder((x,y,-uniform(.34,1)),uniform(.67,1.82),36,pick(rock),.86,n=8)
for i in range(8):boulder((uniform(3.6,6.15),uniform(-5.74,-3.15),-2),1.55,35,pick(rock),.84)
