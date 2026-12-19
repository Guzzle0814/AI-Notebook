# Botanical study. Each leaf has a pointed tip, a raised midrib and a coloured underside.
foliage=['356752','568654','648844','8ca14e','699454','7a954d','9cad64']
def blade(a,b,w,c,lean=.03,tilt=0,f=Z):
    a,b=V(a),V(b)
    d=norm(b-a)
    v=d.cross(f)
    if v.length<.08:v=d.cross(Y)
    v=v.normalized()
    n=v.cross(d);v=v*cos(tilt)+n*sin(tilt);n=v.cross(d)
    pts=[];cs=[]
    for t,k in [(0,.012),(.34,.88),(.59,1),(.81,.67),(1,.012)]:
        q=a.lerp(b,t)+n*(sin(pi*t)*lean)
        pts+= [q-v*(k*w),q+n*(w*.26*k),q+v*(k*w)]
        cs+=[tint(c,.84+.16*t),tint(c,1.18),tint(c,.94+.19*t)]
    fs=[]
    for i in range(4):
        j=i*3
        fs.extend([(j,j+1,j+4,j+3),(j+1,j+2,j+5,j+4)])
    piece(pts,fs,c,'leaf',True,cs)
def frond(p,d,l,c,count=9,size=1):
    p=V(p);d=norm(d);l*=size
    side=norm(d.cross(Z))
    pts=[p+d*(l*t)+Z*l*(.54*sin(pi*t)+.12*t) for t in [0,.22,.51,.78,1]]
    tube(pts,[.005*size,.005*size,.003*size,.002*size,.001*size],c,'leaf',n=5)
    for i in range(1,count+1):
        t=i/(count+1)
        q=p+d*(l*t)+Z*l*(.54*sin(pi*t)+.12*t)
        for s in [-1,1]:
            v=q+(d*.12+side*(.21*s*(1-t*t))+Z*(.062-.145*t))*l
            blade(q,v,l*.047*(1.21-.57*t),tint(c,uniform(.93,1.08)),l*.034,s*.29)
def flower(q,height,c):
    q=V(q);p=q+V((.076*height,.09*height,height))
    rod(q,p,.012*height,'7b9541','leaf',.007*height,5)
    for x,y in circle(5):
        oval(p+V((x,y,.27))*height*.044,(height*.036,height*.034,height*.026),c,'fabric',n=6,m=3)
    oval(p+Z*(height*.023),(height*.028,)*3,'ecaa37','paint',n=6,m=3)
def plant(p,scale,c='ae5b38',fern=False,petals=False):
    with local(p,I,scale):
        lathe((0,0,0),[(.004,.091),(.016,.099),(.181,.134),(.189,.144),(.214,.144),(.22,.127),(.203,.121)],c,'paint',22)
        disc((0,0,.203),.121,.01,'4b3d30','stone',19)
        hoop((0,0,.157),.13,.004,bone,'paint')
        hoop((0,0,.176),.132,.003,bone,'paint')
        if fern:
            for i in range(7):
                a=TAU*i/7
                frond((0,0,.207),(cos(a),sin(a),uniform(-.54,1.15)),uniform(.24,.39),pick(foliage),7)
        else:
            for i in range(23):
                d=V((cos(i*2.4),sin(i*2.4),0));a=d*uniform(.012,.092)+Z*.2
                t=(i+1)/24
                b=a+d*uniform(.093,.196)*sqrt(t)+Z*((1-t)*uniform(.21,.43)-.044)
                blade(a,b,uniform(.024,.063),pick(foliage),.051,uniform(-.6,.6))
        if petals:
            for i in range(7):
                q=V((cos(i*2.398),sin(i*2.398),0))*R()*.078+Z*.201
                flower(q,uniform(.286,.461),pick(['f7e8bd','f2bc58','ed8052']))
group('Cabin / Alpine herbs')
plant((-.705,-1.574,.935),.54,'516579')
plant((-2.447,-.919,.936),.65,'a85a3a',False,True)
# Tea and drawing equipment
def mug(p,c,s=1):
    with local(p,I,s):
        lathe((0,0,0),[(0,.045),(.006,.048),(.106,.05),(.11,.047),(.105,.044),(.032,.041)],c,'paint',24)
        disc((0,0,.096),.044,.002,'5c392a','glass',24)
        hoop((0,0,.109),.047,.0025,ink,'metal')
        tube([(.044,0,.084),(.078,0,.081),(.081,0,.05),(.066,0,.023),(.045,0,.021)],.007,c,'paint')
mug((-2.415,-1.382,.938),'e3dfc2',.93)
with local((-2.19,-.883,.937),rot(0,0,16)):
    for x in [-.091,.091]:
        disc((x,0,.065),.084,.117,ink,'metal',20)
        disc((x,0,.126),.078,.009,iron,'metal',20)
        hoop((x,0,.132),.068,.004,brass,'metal')
        for u in [-1,1]:
            disc((x+.043*u,0,.136),.017,.005,rubber,'metal',8)
    box((0,0,.07),(.084,.062,.097),steel,.01,'metal')
# An alpine monitoring room behind the reference camera.
cedar='8a5e41';maple='c59366';navy='35425a';slate='53697b';umber='553d32';ivory='ecdfc7';bluegreen='39766e'
def dial(p,r,reading,special=False):
    with local(p,I,r):
        disc((0,0,0),1,.25,iron,'metal',40,-Y)
        disc((0,-.134,0),.93,.101,ink,'metal',40,-Y)
        disc((0,-.198,0),.834,.041,ivory if not special else navy,'paint',44,-Y)
        hoop((0,-.205,0),.868,.041,brass,'metal',Y,n=42)
        for i in range(36):
            a=i*10
            with local((0,0,0),rot(0,a)):
                panel((0,-.229,.734),.027 if i%3 else .046,.079 if i%3 else .172,.019,(ink if not special else pale) if i<29 else rust,0)
        with local((0,0,0),rot(0,reading)):
            panel((0,-.252,.287),.039,.921,.022,orange if special else rust,.004)
        if special:
            with local((0,0,0),rot(0,296)):
                panel((0,-.274,.204),.065,.518,.033,ivory,.004)
        disc((0,-.304,0),.084,.111,brass,'metal',12,-Y)
def cabinet(p,w,h,d,count=3,c=iron):
    with local(p):
        box((0,0,h*.5),(w,d,h),ink,.023,'metal')
        for z in [h-.03,.061]:box((0,0,z),(w+.028,d+.014,.052),c,.01,'metal')
        for i in range(count):
            z=.068+(h-.1)*(i+.5)/count
            panel((0,-d*.5,z),w-.039,(h-.1)/count-.018,.041,c,.008,'metal',r=.027)
            panel((0,-d*.5-.021,z),w*.3,.056,.014,rubber,.004,'metal')
            panel((0,-d*.5-.038,z+.011),w*.26,.023,.036,steel,.005,'metal')
            panel((-w*.32,-d*.5-.026,z),w*.174,.03,.01,ivory,.002)
def stool(p):
    with local(p):
        for x,y in circle(4):
            rod((x*.231,y*.231,.014),(x*.135,y*.135,.567),.019,iron,'metal')
            disc((x*.231,y*.231,.026),.025,.047,rubber)
        hoop((0,0,.19),.208,.014,steel,'metal')
        disc((0,0,.555),.226,.043,umber,'wood',28)
        lathe((0,0,.576),[(0,.222),(.021,.231),(.047,.205),(.053,.15)],'9b5138','fabric',28)
        hoop((0,0,.592),.222,.004,brass,'fabric')
        collider((0,0,.329),(.438,.438,.658))
def jar(p,c,h=.22):
    with local(p):
        lathe((0,0,0),[(.005,.054),(.015,.058),(h*.77,.058),(h*.87,.041),(h,.041)],c,'glass',16)
        disc((0,0,h),.047,.02,brass,'metal')
        disc((0,0,h*.51),.059,h*.35,ivory,'fabric',16)
        panel((0,-.059,h*.51),.04,.017,.004,rust,.001)
def workLight(p):
    with local(p):
        lathe((0,0,0),[(0,.124),(.031,.123),(.043,.073),(.051,.036)],bluegreen,'metal')
        for t in [-1,1]:
            d=t*.018
            for a,b in [((0,d,.032),(-.17,d,.338)),((-.17,d,.338),(.153,d,.56))]:beam(a,b,.012,.017,brass,.002,'metal')
        for x,z in [(0,.038),(-.17,.338),(.153,.56)]:
            disc((x,0,z),.03,.062,ink,'metal',16,Y)
            bolt((x,-.034,z),.018,-Y)
        with local((.153,0,.553),rot(-16,-28)):
            lathe((0,0,0),[(0,.029),(-.05,.038),(-.077,.076),(-.163,.134),(-.176,.139),(-.181,.126)],bluegreen,'metal')
            disc((0,0,-.184),.124,.004,'f9c477','lamp',26)
            hoop((0,0,-.175),.139,.006,brass,'metal')
            oval((0,0,-.175),(.034,.034,.053),'ffcf8a','lamp')
def benchLamp(p,w=1.46):
    with local(p):
        box((0,0,0),(w,.168,.122),rubber,.02,'metal')
        panel((0,-.081,-.023),w-.142,.054,.026,gold,.008,'lamp')
        box((0,0,-.052),(w-.13,.116,.033),'ffd280',.013,'lamp')
        for i in [-1,1]:
            box((i*w*.411,.072,.017),(.044,.267,.167),iron,.01,'metal')
            bolt((i*w*.411,-.095,.013))
group('Laboratory / Shortwave console')
with local((-5.053,.642,0)):
    cabinet((-1.42,.008,0),.72,.878,.72,4,'516573')
    cabinet((1.42,.008,0),.72,.878,.72,4,'516573')
    panel((0,.179,.54),2.71,.62,.048,cedar,.018,'wood')
    box((0,0,.886),(3.659,.803,.081),cedar,.019,'wood',radius=.047)
    box((0,-.007,.923),(3.655,.807,.023),maple,.007,'wood',radius=.042)
    collider((0,0,.471),(3.659,.808,.942))
    with local((-.46,.148,.935)):
        box((0,0,.279),(1.46,.42,.55),umber,.037,'wood',radius=.068)
        panel((0,-.194,.28),1.38,.493,.061,iron,.014,'metal',r=.031)
        for i in [-1,1]:
            disc((i*.485,-.229,.289),.197,.029,rubber,'metal',36,-Y)
            hoop((i*.485,-.247,.289),.196,.007,brass,'metal',Y)
            for j in range(-6,7):
                w=sqrt(.175**2-(j*.028)**2)*2
                panel((i*.485,-.249,.289+.028*j),w,.009,.014,flint,.002,'metal')
        for i in [-1,1]:dial((i*.117,-.24,.366),.096,31*i)
        panel((0,-.235,.181),.413,.082,.019,ink,.003)
        for i in range(24):led((-.18+.016*i,-.249,.181),.009,.029 if i%3 else .052,cyan if i<17 else orange)
        for i in range(7):
            disc((-.227+.076*i,-.25,.082),.025,.057,steel,'metal',12,Y)
            panel((-.227+.076*i,-.281,.093),.003,.021,.008,ink,.001)
        sign('RX-07',(0,-.244,.493),.0064,ivory)
        tube([(-.57,-.151,.543),(-.594,-.039,.662),(-.515,.051,.683),(.488,.089,.649),(.552,.123,.541)],.014,flint,'metal')
    for k in range(5):notebook((.552,-.023,.935+k*.046),.317,.373,.046,pick([slate,'804632','466356','c58d64']),uniform(-13,16))
    mug((.962,-.217,.938),ivory,1.16)
    workLight((1.238,.043,.94))
    plant((-1.49,-.106,.936),1.17,'aa6540',True)
    for i in range(4):jar((-.632+i*.161,-.292,.937),pick(['66877b','774733','465d75']),uniform(.118,.162))
    stool((.12,-1.06,0))
    # Analogue weather chart with terrain contours, pinned specimen cards, trail and compass rose.
    group('Laboratory / Field atlas')
    with local((-.24,.31,1.976)):
        panel((0,0,0),2.291,.968,.082,cedar,.017,'wood',r=.032)
        panel((0,-.044,0),2.183,.864,.021,'ba865a',.005,'wood')
        with local((-.229,-.061,0),rot(0,-3)):
            panel((0,0,0),1.415,.731,.012,'ddd5b2',.003)
            for i in range(-4,5):panel((i*.154,-.009,0),.002,.69,.002,'b4b294',0)
            for j in range(-2,3):panel((0,-.01,.156*j),1.35,.002,.002,'b4b294',0)
            for x,z,r in [(-.345,.064,.22),(.21,-.12,.177),(.47,.137,.111),(-.078,-.189,.092)]:
                for k in range(5):
                    q=[]
                    for u,v in circle(38)+[(1,0)]:
                        a=r*(1-.15*k)*(.91+.25*n3(2*u+k*.061,v+.031*k,x))
                        q.append((x+a*u*1.17,-.014,z+a*v*.789))
                    tube(q,.0019,'65825d','paint',4,1)
            tube([(-.685,-.02,-.245),(-.32,-.02,-.172),(-.077,-.02,.072),(.104,-.02,.029),(.308,-.02,.163),(.673,-.02,.297)],.009,'5b9aa1',n=6)
            for j in range(16):
                x=-.515+.068*j;z=-.081+.099*sin(j*.4+2)+j*.014
                disc((x,-.029,z),.008,.006,rust,'paint',6,-Y)
            for x in [-.654,.654]:
                for z in [-.321,.321]:disc((x,-.024,z),.015,.019,rust,'metal',9,-Y)
            sign('CLOUDFALL  07',(-.381,-.021,.293),.006,flint)
        for i in range(4):
            with local((.591+.278*(i%2),-.064,.181-.341*(i//2)),rot(0,uniform(-8,8))):
                panel((0,0,0),.236,.277,.014,ivory,.003)
                panel((0,-.011,.021),.211,.19,.009,pick(['698999','619e98','868391']),.001)
                for j in [-1,1]:
                    poly([(-.102,-.017,-.072),(.013+j*.045,-.017,.063+j*.031),(.104,-.017,-.072)],'496363' if j<0 else '516470','paint',True)
                panel((0,-.014,-.104),.149,.007,.004,flint,0)
                disc((0,-.016,.123),.012,.026,orange,'paint',8,-Y)
    dial((1.36,.318,2.017),.33,132,True)
    benchLamp((-.19,.219,2.644),2.28)
# Berth and pilot lockers on the west wall
group('Cabin / Sleeping alcove')
with local((-7.053,-2.336,0),rot(0,0,90)):
    panel((0,.334,1.29),3.04,2.357,.174,cedar,.022,'wood',r=.169)
    panel((0,.242,1.421),2.86,1.927,.026,'634330',.009,'wood',r=.148)
    for i in range(20):panel((-1.335+i*.14,.211,1.333),.127,1.726,.028,pick([cedar,'714f38','7c563e']),.005,'wood')
    for x in [-1.42,1.42]:
        box((x,.016,1.186),(.162,.935,2.311),slate,.032,'metal',radius=.072)
        panel((x,-.459,1.168),.073,2.091,.023,iron,.012,'metal')
    box((0,0,.29),(2.751,.914,.58),flint,.033,'metal')
    collider((0,0,1.138),(2.99,.926,2.292))
    for i in range(4):
        x=-.987+i*.663
        panel((x,-.455,.31),.62,.392,.035,iron,.014,'metal',r=.043)
        panel((x,-.477,.357),.175,.056,.033,rubber,.01,'metal')
        panel((x,-.49,.365),.144,.018,.039,steel,.004,'metal')
    soft((0,-.096,.631),(2.688,.775,.159),'ccad8e',.095,.056)
    soft((0,.107,.926),(2.641,.231,.641),'bc8359',.109,.081)
    for i in range(11):
        disc((-1.16+i*.232,-.01,.988),.019,.012,'82583c','fabric',10,-Y)
    for x,c in [(-1.065,'709789'),(-.604,'dfbc8b'),(.643,'445969'),(1.081,'dca674')]:
        with local((x,-.11 if abs(x)>1 else -.256,.916),rot(-13,uniform(-17,17),uniform(-12,13))):
            soft((0,0,0),(.456,.409,.194),c,.093,.081,orient=rot(90))
            cord_rect((0,0,0),(.451,.404),.09,.005,'e8d9bd','fabric',rot(90))
    # Striped woven throw over cushion edge
    with local((.281,-.061,.729),rot(0,0,4)):
        for i in range(16):
            x=(i-7.5)*.033
            c='8d4540' if i%6>1 else 'd79257' if i%6 else 'ead8b3'
            tube([(x,.13,.007),(x,-.281,.019+.007*sin(i)),(x,-.397,-.017+.007*sin(i)),(x,-.463,-.157),(x,-.45,-.342+.017*sin(i*.6))],.025,c,'fabric',n=8,guide=X,squish=.326)
            for s in [-1,1]:rod((x+.005*s,-.449,-.33+.012*sin(i*.6)),(x+.009*s,-.453,-.407+R()*.04),.003,ivory,'fabric',n=5)
    box((0,0,2.299),(3.036,.893,.192),navy,.03,'metal',radius=.093)
    benchLamp((0,-.108,2.199),1.731)
    # Mountain pennants at the back of the alcove
    tube([(-1.335,-.137,2.094),(-.75,-.142,1.84),(0,-.138,1.713),(.75,-.138,1.842),(1.335,-.138,2.09)],.007,maple,'fabric')
    for i in range(-5,6):
        x=i*.24
        z=1.715+.226*x*x
        c=[rust,'b38655','638178','e3ca96','748794'][i%5]
        poly([(x-.092,-.143,z-.044*x),(x+.092,-.144,z+.044*x),(x,-.151,z-.174)],c,'fabric',True)
        oval((x,-.16,z),(.019,.019,.023),gold,'lamp',n=8,m=5)
    for x in [-1.983,1.972]:
        cabinet((x,.016,0),.917,.946,.724,3,slate)
        collider((x,.016,.472),(.939,.723,.952))
        if x<0:
            plant((x,-.076,.951),1.32,'567274',False,True)
            for i in range(3):jar((x-.324,.22-.181*i,.956),rust)
        else:
            for j in range(3):notebook((x,-.033,.949+j*.063),.412,.338,.063,pick([navy,umber,bluegreen]),uniform(-16,16))
            oilLamp((x,-.066,1.14),1.1)
# Braided wool floor runner
group('Cabin / Woven runner')
with local((-5.462,-2.333,.007),rot(0,0,-2)):
    box((0,0,0),(1.671,3.182,.013),'944e3d',.004,'fabric',radius=.042)
    for r,c,t in [(0,'d29b69',.022),(.059,'582f33',.015),(.109,'c8824b',.011),(.18,'d2ad77',.005)]:
        cord_rect((0,0,.006),(1.59-r,3.106-r),.035,t,c,'fabric')
    for j in range(-2,3):
        for r,c in [(.31,'572f32'),(.25,'c18b5a'),(.17,'653939'),(.115,'4d7169')]:
            a=[(r,0),(0,r*.77),(-r,0),(0,-r*.77),(r,0)]
            tube([(x,y+j*.53,.009) for x,y in a],.018,c,'fabric',n=5,steps=1,guide=Z)
    for s in [-1,1]:
        for i in range(26):
            box((.56*s,-1.323+.106*i,.007),(.074,.074,.008),'dba472' if i%2 else '663932',0,'fabric',rot(0,0,45))
        for i in range(42):
            x=-.775+.038*i
            rod((x,s*1.55,.008),(x+uniform(-.013,.013),s*uniform(1.623,1.67),.008),.0066,'c3a780','fabric',n=5)
group('Station / Airlock 07')
with local((-4.242,-6.6,0),rot(0,0,180)):
    panel((0,0,1.31),2.07,2.698,.22,navy,.056,'metal',r=.332)
    panel((0,-.119,1.318),1.911,2.578,.101,steel,.033,'metal',r=.329)
    panel((0,-.18,1.299),1.752,2.49,.095,rubber,.025,'metal',r=.304)
    panel((0,-.222,1.292),1.628,2.383,.063,slate,.014,'metal',r=.257)
    for x in [-.357,.357]:
        panel((x,-.264,1.312),.658,2.115,.035,'526773',.015,'metal',r=.123)
        panel((x,-.287,.467),.092,.512,.011,orange,.004)
        grate((x,-.299,2.071),.463,.212,6)
    for r,h,c in [(.38,.296,ink),(.354,.339,steel),(.292,.362,ink),(.269,.371,'25424d')]:
        disc((0,-h,1.512),r,.054,c,'glass' if h>.37 else 'metal',42,-Y)
    for x,z in circle(12):bolt((.319*x,-.372,1.512+.319*z),.014)
    hoop((0,-.421,.86),.19,.022,rust,'metal',Y)
    for x,z in circle(4):rod((0,-.42,.86),(x*.19,-.42,.86+z*.19),.014,rust,'metal')
    disc((0,-.349,.86),.043,.188,brass,'metal',16,-Y)
    sign('SECTOR 07',(0,-.291,2.29),.02,bone)
    benchLamp((0,-.236,2.672),1.21)
    collider((0,-.192,1.34),(2.088,.422,2.69))
    with local((-1.347,-.072,1.447)):
        panel((0,0,0),.44,.727,.129,navy,.024,'metal',r=.051)
        panel((0,-.078,.114),.341,.218,.023,ink,.008)
        sign('LOCK',(0,-.092,.119),.0115,orange,'led')
        for j in range(4):
            for k in range(3):panel((k*.096-.096,-.083,-.071-j*.062),.069,.041,.035,steel if k!=2 else orange,.006)
    for x in [1.489,2.301,3.094]:
        box((x,-.227,1.169),(.779,.483,2.328),navy,.04,'metal')
        panel((x,-.477,1.19),.737,2.154,.076,slate,.022,'metal',r=.057)
        for z in [.403,2.023]:grate((x,-.521,z),.512,.201,5)
        panel((x-.258,-.538,1.14),.059,.267,.06,steel,.009,'metal')
        panel((x,-.526,1.668),.278,.097,.024,ivory,.005)
        sign('A-0'+str(1+round((x-1.489)/.802)),(x,-.542,1.668),.0084,navy)
        collider((x,-.241,1.171),(.785,.613,2.36))
    for i in range(3):
        with local((-2.347,-.373,i*.494),rot(0,0,[0,7,-6][i])):
            box((0,0,.243),(1.161,.656,.482),pick([cedar,bluegreen,navy]),.04,'metal',radius=.079)
            for z in [.051,.432]:box((0,0,z),(1.173,.668,.056),iron,.008,'metal',radius=.068)
            for s in [-1,1]:
                panel((s*.401,-.331,.244),.083,.464,.041,steel,.009,'metal')
                panel((s*.401,-.361,.258),.104,.096,.048,ink,.014,'metal')
            sign(['AERO','WATER','SUPPLY'][i],(0,-.33,.28),.0147,bone)
        if i==0:collider((-2.347,-.373,.73),(1.21,.831,1.46))
    plant((-2.41,-.45,1.482),1.12,umber,True)
