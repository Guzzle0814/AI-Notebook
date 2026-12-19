"""Small instruments for the survey desk and a sheltered field station."""
random.seed(24815)
group('Laboratory / Altimeter display')
def inkline(points,r,c,mat='led'):
    # Narrow curves on the glass are geometry, not images on a plane.
    tube(points,r,c,mat,n=4,steps=1)
def printflat(label,x,y,z,size,c,mat='paint'):
    with local((x,y,z),rot(-90)):
        sign(label,(0,0,0),size,c,mat)
with local((-1.617,-1.239,0)):
    with local((-.118,.005,.956),rot(0,0,-3)):
        with local((0,0,.131),rot(6)):
            with local((0,0,.0354)):
                box((0,0,0),(.812,.324,.0011),'132e37',0,'paint',radius=.009)
                # A bathymetric relief plotted over the receiver's glass.
                aqua='5cac9d';sunlight='edb160'
                for i in range(7):
                    box((0,-.121+.037*i,.00091),(.774,.00054,.00036),'47676f',0,'paint')
                for j in range(21):
                    box((-.38+.038*j,-.01,.00099),(.00048,.251,.00036),'47676f',0,'paint')
                for x,y,w,h in [(-.302,-.026,.08,.080),(-.112,-.015,.082,.05),(-.22,.047,.048,.05),(-.017,.064,.033,.038),(-.109,-.093,.042,.036)]:
                    for k in range(5):
                        q=[]
                        for dx,dy in circle(36)+[(1,0)]:
                            b=(1-.175*k)*(.91+.31*n3(2.1*dx+.013*k,1.6*dy,.31*k+.3*x))
                            q.append((x+w*dx*b,y+h*dy*b,.00176))
                        inkline(q,.00078,tint(aqua,.55+.062*k))
                line=[(-.363,-.094,.004),(-.264,-.061,.004),(-.211,-.019,.004),(-.145,.067,.004),(-.082,.052,.004),(.018,.015,.004)]
                inkline(line,.0019,'e4a85a')
                for i,p in enumerate(line):
                    disc(p,.0056,.0014,'f4d28d','led',12)
                    if i in [0,3,5]:hoop(p,.011,.0012,'cb9864','led',n=16)
                for j in range(2):
                    path=[]
                    for i in range(81):
                        u=i/80
                        path.append((.079+.292*u,-.035-.034*j+.013*sin(u*14.2+3*j)+.008*sin(u*33.7)+.022*u,.003))
                    inkline(path,.00096,[aqua,sunlight][j])
                for i in range(43):
                    x=.081+.00683*i
                    h=.009+.022*(.5+.46*sin(.312*i+1.6)+.1*R())
                    box((x,-.122+h*.5,.002),(.00361,h,.001),aqua if i<33 else sunlight,0,'led')
                for x in [-.389,.053,.388]:box((x,-.014,.002),(.0013,.242,.0006),'3c786b',0,'led')
                for y in (-.141,.11):box((0,y,.002),(.778,.0011,.0005),'46736a',0,'led')
                printflat('SURVEY  07',-.303,.134,.002,.00287,'92dccc','led')
                printflat('RIDGE',-.011,.132,.002,.00254,'b2b481','led')
                printflat('WIND',.126,.084,.002,.00221,aqua,'led')
                printflat('ALT',.291,.084,.002,.00224,aqua,'led')
                printflat('3-7',.121,.044,.002,.0041,'b4d9bd','led')
                printflat('2740',.308,.044,.002,.0041,'b4d9bd','led')
                printflat('M S',.184,.043,.002,.00166,aqua,'led')
                printflat('M',.376,.044,.002,.002,aqua,'led')
                printflat('LIVE',.332,.131,.002,.00256,sunlight,'led')
                disc((.379,.132,.002),.005,.003,sunlight,'led',12)
                for k in range(4):
                    box((.089+.013*k,.126+.003*k,.002),(.007,.006*(1+k),.0009),aqua,0,'led')
    # Tiny keycaps, stitched cuff and the trackwheel of the mouse.
    with local((-.31,-.342,.956),rot(0,0,-7)):
        for j,label in enumerate(['CTR       ALT1',' ZXCVBNM   123',' ASDFGHJKL 456',' QWERTYUIOP789',' 1234567890-  ']):
            for i,ch in enumerate(label):
                if ch!=' ' and i<14:printflat(ch,-.191+.029*i,-.052+j*.026,.0205,.00122,'d7dbc8')
        box((-.017,-.052,.0206),(.036,.0016,.0011),brass)
        for i in range(3):disc((.138+i*.013,.066,.012),.0023,.002,cyan if i==2 else orange,'led',8)
    box((.071,-.287,.987),(.0013,.072,.0016),ink)
    disc((.071,-.288,.988),.012,.008,rubber,'paint',12,X)
    # A brass pocket compass: cut bezel, pivots and a blue enamel fleur.
    with local((.348,-.297,.934),rot(0,0,16)):
        lathe((0,0,0),[(0,.054),(.005,.066),(.024,.066),(.029,.061),(.027,.056)],brass,'metal',36)
        disc((0,0,.028),.055,.003,ivory,'paint',44)
        hoop((0,0,.031),.057,.0029,umber,'metal')
        hoop((0,.076,.017),.016,.0037,brass,'metal')
        for k in range(32):
            with local((0,0,0),rot(0,0,360*k/32)):
                box((0,.045,.0302),(.0017,.011 if k%4==0 else .006,.0011),navy)
        with local((0,0,.032),rot(0,0,-29)):
            for s in (1,-1):
                poly([(-.008,0,0),(0,.046*s,0),(.008,0,0)],rust if s==1 else bluegreen,'paint',True)
        disc((0,0,.036),.0049,.006,brass,'metal')
        printflat('N',0,.033,.032,.00138,rust)
    # Pen tray and spare leads clipped to the back edge.
    for x in [-.679,-.711,-.785]:
        rod((x,.037,.945),(x+.029,.251,.948),.0062,pick([maple,steel,orange]),'wood',n=9)
        rod((x,.037,.945),(x-.002,.019,.945),.0062,ivory,'wood',.0014,8)
        disc((x+.028,.249,.948),.0069,.015,brass,'metal',8,Y)
    for x in (-.79,.79):
        for j in range(4):
            panel((x,-.437,.133+j*.184),.108,.035,.004,umber,.001)
            panel((x,-.44,.133+j*.184),.098,.028,.003,ivory,.001)
            sign(('A' if x<0 else 'B')+'-0'+str(j+1),(x,-.443,.133+j*.184),.00241,navy)
group('Station / Survey volumes')
# Folio numbers on the book spines, brass shelf labels, archive tags.
with local((-2.342,.778,0)):
    for j,z in enumerate([.11,.95,1.66]):
        for i in range(10):
            with local((-.542+.09*i,-.034,z),rot(0,-6 if i<=3 else 0,0)):
                panel((0,-.169,.124),.038,.071,.004,ivory,.001)
                for k in [-1,1]:panel((0,-.172,.124+k*.03),.036,.0029,.002,rust)
                sign(str((j*10+i+1)//10)+str((i+1)%10),(0,-.173,.124),.00254,navy)
        x=.456
        panel((x,-.277,z-.012),.243,.044,.007,brass,.003,'metal')
        panel((x,-.281,z-.012),.195,.036,.003,umber)
        sign(['BASIN','SURVEYS','RIDGES'][j],(x,-.284,z-.012),.0032,ivory)
        for s in (-1,1):bolt((x+s*.109,-.282,z-.012),.005)
# A mechanical field camera with a rolled shoulder strap and two rolls of film.
def fieldcamera(origin,angle,s=1):
    with local(origin,rot(0,0,angle),s):
        box((0,0,.081),(.259,.101,.158),rubber,.009,'metal',radius=.016)
        box((0,-.002,.086),(.265,.105,.104),'6b4d40',.007,'fabric',radius=.014)
        for z in [.01,.151]:box((0,0,z),(.267,.116,.021),'b8b19e',.005,'metal',radius=.021)
        box((0,0,.171),(.093,.084,.059),iron,.011,'metal')
        panel((0,-.043,.175),.067,.034,.007,ink,.002)
        sign('MT-7',(0,-.049,.174),.002,ivory)
        for i in (-1,1):
            disc((i*.094,0,.169),.027,.017,steel,'metal',24)
            hoop((i*.094,0,.176),.021,.002,ink,'metal')
            disc((i*.094,0,.18),.014,.007,ink if i==1 else rust,'metal')
            hoop((i*.138,0,.138),.014,.0035,brass,'metal',X,n=14)
            bolt((i*.118,-.056,.044),.004)
        for r,t,c in [(.069,.054,steel),(.064,.074,rubber),(.059,.093,brass),(.057,.114,ink),(.062,.143,steel),(.057,.153,rubber),(.051,.163,ink)]:
            disc((-.012,-t,.082),r,.025,c,'metal',36,Y)
        for j in range(36):
            a=j*TAU/36;at=V((-.012+.059*cos(a),-.095,.082+.059*sin(a)))
            rod(at,at-Y*.035,.0026,flint,'metal',n=5)
        disc((-.012,-.178,.082),.044,.007,'2d5563','glass',40,Y)
        for r,c in [(.045,brass),(.037,bluegreen),(.03,ink)]:hoop((-.012,-.183,.082),r,.0017,c,'metal',Y,n=28)
        oval((-.012,-.182,.082),(.027,.009,.027),'24374c','glass')
        oval((-.024,-.19,.094),(.007,.002,.005),'d6f6f8','glass')
        tube([(.14,0,.144),(.188,-.064,.036),(.231,-.151,.008),(.135,-.236,.006),(.011,-.25,.007),(-.163,-.206,.009),(-.188,-.121,.009),(-.141,0,.141)],.014,umber,'fabric',n=8,guide=X,squish=.205)
fieldcamera((-3.518,.416,.936),-17,.88)
for j in range(2):
    p=V((-3.871+.059*j,.311,.94))
    disc(p+Z*.039,.025,.078,'c6833d','metal',24)
    for dz in [.008,.062,.078]:disc(p+Z*dz,.026,.009,ink,'metal',20)
    sign('36',p+V((0,-.026,.037)),.0029,ivory)

# A herbarium above the station entrance, woven supports and a brass drying rail.
group('Cabin / Botanical specimens')
def hanging8(p,h,k):
    with local(p,rot(0,0,k)):
        plant((0,0,0),1.12,'a85839',True)
        disc((0,0,.011),.15,.022,cedar,'wood',26)
        hoop((0,0,.032),.157,.009,brass,'metal',n=28)
        hoop((0,0,h),.048,.009,brass,'metal',Y)
        for x,y in circle(3):
            a=V((x,y,0))*.159
            tube([a,a+Z*.207,a*.56+Z*h*.66,Z*(h-.04)],.006,'cca972','fabric',n=6,steps=3)
        for j in range(4):
            a=j*1.63
            q=V((cos(a)*.141,sin(a)*.141,.222))
            vine(q,uniform(.49,.83),uniform(.049,.083),pick(['63864b','466d3c','8ba758']))
for p,h,k in [((-3.099,.373,2.412),1.867,12),((-6.761,-4.703,2.112),2.335,35),((-.864,-5.881,2.19),2.164,17)]:
    hanging8(p,h,k)
# Climbing hardware on the last locker, outside the walking lane.
group('Station / Approach gear')
with local((-6.55,-6.046,1.375),rot(0,0,180)):
    for s in (-1,1):
        rod((.205*s,0,.207),(.205*s,-.11,.207),.014,steel,'metal')
        disc((.205*s,-.119,.21),.027,.031,brass,'metal',20,Y)
    for j in range(8):
        q=V((-.196+.012*sin(j*2.2),-.073-j*.008,-.002-.016*j))
        x=.126+.006*sin(j*2.34);z=.214+.016*j
        hoop(q,x,.009,'af6c3b' if j%2 else 'cb8453','fabric',Y,n=38,scale=z/x)
    for j in range(6):hoop((-.19,-.105,.086+j*.015),.107,.009,'bb7642','fabric',n=18,scale=.56)
    for j in range(3):
        with local((.189+j*.019,-.065-j*.027,.114-.056*j),rot(0,23-j*26)):
            tube([(-.024,0,-.05),(-.046,0,-.023),(-.044,0,.066),(.002,0,.093),(.046,0,.081),(.032,0,-.028),(.008,0,-.059),(-.024,0,-.05)],.008,steel if j==2 else orange,'metal',n=8,steps=3)
            rod((.044,0,.059),(.036,0,-.017),.0093,brass,'metal',n=12)
# Soft folds of a travel blanket on the end of the outdoor bench.
group('Gallery / Folded wool')
with local((1.338,-6.132,0),rot(0,0,180)):
    with local((-.451,-.059,.482),rot(0,0,-4)):
        for i in range(23):
            x=(i-11)*.022
            c=['426862','375957','628178','dcbc89','bc7047','f1d59f','577969'][i%7]
            h=.007*sin(i*.77)
            tube([(x,.196,.015+h),(x,.067,.019+h),(x,-.199,.012+h),(x,-.243,-.038+h),(x,-.249,-.177+.014*sin(i*.58))],.017,c,'fabric',n=7,steps=3,squish=.46,guide=X)
            rod((x,-.25,-.175+.014*sin(i*.58)),(x+uniform(-.009,.009),-.25,-.226+uniform(-.016,.016)),.0037,'efd4a1','fabric',n=5)
        soft((0,.043,.091),(.438,.267,.099),'b47148',.074,.046,'fabric',rot(-11))
        cord_rect((0,.043,.091),(.436,.264),.072,.0048,ivory,'fabric',rot(-11))
# Four printed field studies pinned to the map are drawn in relief.
group('Laboratory / Sample labels')
for i in range(4):
    with local((-5.685+i*.161,.35,.936)):
        panel((0,-.064,.063),.068,.043,.006,ivory,.002)
        sign('S'+str(i+1),(0,-.068,.063),.0035,umber)
with local((-5.053,.642,0)):
    for i in range(5):
        panel((.552,-.213,.957+.046*i),.191,.02,.004,ivory)
        sign(['MOSS','CLOUDS','SLATE','LAKE','PASS'][i],(.552,-.216,.957+.046*i),.00234,navy)
    for i in range(2):
        x=1.374+.191*i
        with local((x,-.29,.937),rot(0,0,uniform(-10,11))):
            box((0,0,0),(.162,.123,.002),ivory)
            box((0,.009,.0017),(.15,.092,.001),'608b9b')
            disc((-.041,.028,.003),.014,.002,gold,n=13)
            poly([(-.074,-.037,.004),(-.002,.036,.004),(.052,-.037,.004)],'475967','paint',True)
            poly([(-.021,.016,.005),(-.002,.036,.005),(.013,.016,.005)],'c3d5d7','paint',True)
            poly([(-.034,-.037,.006),(.03,.013,.006),(.073,-.037,.006)],'324d49','paint',True)
