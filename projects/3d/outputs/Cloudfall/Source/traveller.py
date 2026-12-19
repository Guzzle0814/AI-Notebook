# The coordinates of the model are in metres. In the head's local frame
# +X looks forward, Y is across the face and Z runs from chin to crown.
skin='f7c5ad';cheek='d48473';line='773f44';hair='48343a';shade='302431'
floss='f9d0bc'
headpos=V((-.707,-.012,1.331))
headR=rot(2,-55,-27)
headScale=1.082
def headWorld(p):return headpos+headR@V(p)*headScale
def headLocal(p):return (headR.transposed()@(V(p)-headpos))/headScale
def smoothk(t):
    t=clamp(t)
    return t*t*(3-2*t)
def interval(a,b,x):return smoothk((x-a)/(b-a))
def gauss(x):return exp(-x*x)
def spot(x,y,a,b,u,v):return exp(-((x-a)/u)**2-((y-b)/v)**2)
def cubic(vals,t):
    n=len(vals)
    u=clamp(t,0,n-1)
    i=min(n-2,int(u))
    t=u-i
    p=vals[max(i-1,0)];a=vals[i];b=vals[i+1];q=vals[min(n-1,i+2)]
    return a+((b-p)+(2*p-5*a+4*b-q+(3*(a-b)+q-p)*t)*t)*(.5*t)
def rowAt(rows,z):
    if z<=rows[0][0]:return rows[0][1:]
    if z>=rows[-1][0]:return rows[-1][1:]
    for i in range(len(rows)-1):
        if rows[i+1][0]>=z:break
    a,b=rows[i],rows[i+1];p=rows[max(0,i-1)];q=rows[min(len(rows)-1,i+2)]
    dt=b[0]-a[0];t=(z-a[0])/dt
    v=[]
    for k in range(1,len(a)):
        ga=(b[k]-p[k])/(b[0]-p[0])*dt
        gb=(q[k]-a[k])/(q[0]-a[0])*dt
        v.append(mix(a[k],b[k],smoothk(t))+t*(1-t)*((1-t)*ga-t*gb))
    return v
def patch(rows,c,mat='skin',cs=None,flip=False,smooth=True):
    cols=len(rows[0]);fs=[]
    for j in range(len(rows)-1):
        for i in range(cols-1):
            k=i+j*cols
            f=(k,k+1,k+cols+1,k+cols)
            fs.append(f[::-1] if flip else f)
    piece([p for r in rows for p in r],fs,c,mat,smooth,cs)
# Height / half-width / front depth / rear depth. The cranium, jaw, cheeks,
# nose, eyelids, philtrum and mouth are a continuous surface.
cran=[
 (-.105,.002,.071,.067),(-.1044,.0085,.078,.057),(-.102,.0162,.084,.044),
 (-.097,.026,.088,.022),(-.091,.035,.0895,.000),(-.081,.0485,.0905,-.023),
 (-.071,.0584,.0922,-.041),(-.059,.067,.0935,-.061),(-.046,.0732,.094,-.076),
 (-.032,.078,.093,-.087),(-.018,.0795,.093,-.098),(-.006,.080,.092,-.105),
 (.007,.081,.094,-.11),(.018,.0825,.097,-.113),(.04,.085,.099,-.112),
 (.06,.084,.096,-.108),(.084,.076,.084,-.099),(.102,.062,.066,-.084),
 (.117,.044,.044,-.063),(.128,.022,.023,-.039),(.131,.001,-.006,-.009)]
# Local measurements in metres. The hairline, ears and pose provide fixed
# reference points; mouth, nose and lid geometry share the skin surface.
halfMouth=.0241
def mouthZ(y):
    k=abs(y)/halfMouth
    return -.0668+.00293*k**2-.00072*gauss((k-.44)*4)+.00065*gauss(k*6)-.00036*y/halfMouth
def eyeZ(y):
    u=(abs(y)-.0178)/.0378
    return -.0108-.00336*sin(pi*clamp(u))+.00134*u+.00025*sin(2*pi*u)+(.00029 if y>0 else -.00013)*gauss((u-.49)*3)
# Separate sagittal profile for the dorsum, tip and underside. Width
# decreases at the columella so the nostril wings keep their own profile.
bridge=[
 (-.057,0,.005),(-.053,.00072,.0048),(-.0504,.003,.0048),
 (-.048,.00692,.0058),(-.046,.0102,.0073),(-.044,.0128,.0089),
 (-.041,.0143,.00965),(-.038,.01415,.00978),(-.034,.01216,.00981),
 (-.026,.00841,.00946),(-.018,.00526,.00956),(-.009,.0027,.0103),
 (-.004,.00216,.0116),(.004,.00225,.0127),(.013,.00108,.015),(.025,0,.019)]
@lru_cache(None)
def noseSection(z):return rowAt(bridge,z)
def relief(y,z):
    a=abs(y);lid=eyeZ(y);lip=mouthZ(y)
    # Cheekbone, temple and soft cheek pad.
    xx=.0041*spot(a,z,.044,-.031,.023,.019)
    xx+=.00198*spot(a,z,.036,-.05,.024,.022)
    xx-=.0015*spot(a,z,.061,-.062,.014,.019)
    xx-=.0025*spot(a,z,.066,.009,.013,.022)
    # Orbital hollow, ridge and the mass of the closed upper lid.
    xx-=.0067*spot(a,z,.036,-.002,.024,.016)
    xx+=.00433*spot(a,z,.036,lid+.005,.0179,.0087)
    xx+=.00113*spot(a,z,.036,lid+.0017,.016,.0028)
    xx-=.00059*spot(a,z,.037,lid+.0095,.017,.00166)
    xx+=.00134*spot(a,z,.036,lid-.0052,.0164,.0045)
    xx+=.00239*spot(a,z,.036,.015,.027,.011)
    xx+=.0017*spot(a,z,.012,.010,.013,.012)
    xx-=.0019*spot(a,z,.0163,-.0095,.0056,.0069)
    # Root, dorsum and rounded tip. The bridge narrows near the root.
    extension,width=noseSection(z)
    xx+=extension*gauss(a/width)
    xx+=.00419*spot(a,z,.0106,-.0442,.0058,.00583)
    xx-=.00134*spot(a,z,.0082,-.0478,.00395,.00215)
    xx-=.00051*spot(a,z,.0159,-.0452,.0021,.0046)
    # Philtrum, nasolabial pad, lips and chin.
    xx+=.00362*spot(a,z,0,-.061,.022,.015)
    xx-=.00069*spot(a,z,0,-.055,.0032,.0064)
    xx+=.00052*spot(a,z,.0043,-.057,.0025,.0065)
    xx+=.00271*spot(a,z,.005,lip+.0033,.014,.0039)
    xx+=.00368*spot(a,z,0,lip-.0037,.0156,.0048)
    xx-=.00088*spot(a,z,0,lip,.014,.0013)
    xx-=.00137*spot(a,z,.0233,-.065,.004,.0046)
    xx-=.00086*spot(a,z,0,-.078,.016,.0052)
    xx+=.00138*spot(a,z,0,-.090,.022,.0102)
    return xx
def faceX(y,z):
    w,fr,bk=rowAt(cran,z)
    c=sqrt(max(0,1-(y/w)**2))
    d=(fr-bk)*.5
    # Preserve volume around the cheek and turn the outer contour towards the ear.
    flat=(.425+.115*gauss((z+.04)/.023))*interval(-.105,-.064,z)*(1-interval(.05,.115,z))
    return (fr+bk)*.5+d*(c+flat*c*(1-c))+relief(y,z)*min(1,c*4)
def onFace(y,z,step=0):return V((faceX(y,z)+step,y,z))
def complexion(y,z,wrap):
    a=abs(y);lid=eyeZ(y)
    c=blend('e5a58e','ffd1bd',.51+.49*wrap)
    f=.411*spot(a,z,.046,-.032,.0194,.0126)+.175*spot(a,z,.047,-.03,.032,.019)
    c=blend(c,'ed7c77',f)
    c=blend(c,'c5716e',.58*spot(a,z,.039,lid+.006,.021,.0084))
    c=blend(c,'d78470',.24*spot(a,z,.018,-.003,.0107,.014))
    c=blend(c,'ee9c8b',.202*spot(a,z,.039,lid-.003,.020,.0052))
    c=blend(c,'f29c8c',.22*spot(a,z,0,-.039,.014,.0104))
    c=blend(c,'e48c7e',.27*spot(a,z,.0114,-.0456,.007,.005))
    c=blend(c,'ab5c58',.52*spot(a,z,.0087,-.0482,.0039,.0022))
    c=blend(c,'e67976',.53*spot(a,z,0,-.067,.023,.0087))
    c=blend(c,'c27c67',.31*spot(a,z,.023,-.066,.0042,.003))
    c=blend(c,'c78979',.26*spot(a,z,.0,-.077,.014,.0046))
    c=blend(c,'ffd8c3',.42*spot(a,z,.036,lid+.0042,.014,.003))
    c=blend(c,'ffdaba',.31*spot(a,z,.0,-.038,.0044,.004))
    c=blend(c,'b5695c',.102*spot(a,z,.0095,-.022,.005,.013))
    c=blend(c,'d68674',.16*spot(a,z,.066,.004,.012,.024))
    c=blend(c,'ba755e',.227*(1-interval(-.104,-.093,z)))
    return c
def makeface():
    group('Siesta / 01 · Portrait')
    rows=[];cs=[]
    zs=list(np.linspace(-.10492,-.085,19,endpoint=False))+list(np.linspace(-.085,.026,151,endpoint=False))+list(np.linspace(.026,.131,34))
    n=210
    for z in zs:
        w,fr,bk=rowAt(cran,z)
        row=[]
        for i in range(n):
            angle=(i/n-.5)*TAU
            angle=angle-.554*sin(angle)
            u=cos(angle);y=w*sin(angle)
            if u>=0:
                x=faceX(y,z);col=complexion(y,z,u)
            else:
                x=(fr+bk)*.5+u*(fr-bk)*.5
                col=blend('e9a08c','d68e7b',-u)
            row.append((x,y,z));cs.append(col)
        rows.append(row)
    rings(rows,skin,'skin',True,True,cs)
    for s in [-1,1]:
        # Tapered nostril and alar edge laid into the surface hollow.
        def lineAt(data,widths,col,d=.00027,material='skin'):
            knots=[V((s*y,z,0)) for y,z in data];ps=[];rs=[]
            for t in np.linspace(0,len(data)-1,5*(len(data)-1)+1):
                a=cubic(knots,t)
                ps.append(onFace(a.x,a.y,d));rs.append(max(.000018,float(cubic(widths,t))))
            tube(ps,rs,col,material,n=8,steps=1,guide=Z,squish=.67)
        lineAt([(.0046,-.0492),(.0063,-.0481),(.0083,-.0476),(.0102,-.0477),(.0118,-.0483),(.0126,-.049)],
               [.00005,.00057,.00077,.00065,.00031,.00004],'96544b')
        lineAt([(.0125,-.0492),(.0149,-.0483),(.0166,-.046),(.0164,-.0433)],
               [.00003,.00017,.00021,.000017],'de9480')
    for top in [True,False]:
        rows=[];cs=[]
        for j in range(12):
            t=j/11;row=[]
            for i in range(75):
                u=i/37-1;y=halfMouth*u
                z=mouthZ(y)
                k=max(0,1-u*u)
                h=(.00519+.00211*gauss((abs(u)-.258)*6.3)-.00062*gauss(u*9)) if top else -.00825
                z+=h*t*k**1.02
                row.append(onFace(y,z,.000196+k*(.00012+.00033*sin(t*pi))))
                c=blend('a24750' if top else 'c25461','ed8a84',t**1.32)
                c=blend(c,'ffe5ca',.43*spot(y,z,-.002,-.0719,.0102,.00158))
                c=blend(c,'efaa95',smoothk((t-.61)*2.8))
                c=blend(c,'eba08d',.41*interval(.74,.995,abs(u)))
                cs.append(c)
            rows.append(row)
        patch(rows,skin,'skin',cs,not top)
    # Soft S-shaped meeting line and two reflected lights.
    mouthline=[onFace(halfMouth*i/32,mouthZ(halfMouth*i/32),.00062) for i in range(-32,33)]
    tube(mouthline,[.000066+.000574*(1-(i/32)**2)**.67+.00025*gauss((abs(i)-28)/3.2) for i in range(-32,33)],'7b3f48','skin',n=7,steps=1,guide=Z,squish=.68)
    for yy,r in [(-.006,.0031),(.0004,.0018)]:
        tube([onFace(y,mouthZ(y)-.0041,.00079) for y in np.linspace(yy-r,yy+r,7)],[.00004,.000205,.00027,.00036,.000278,.00019,.00003],'ffe0c6','skin',6,steps=1)
    group('Siesta / 02 · Lashes')
    for s in [-1,1]:
        # Width-controlled curves re-evaluated directly on the sculpt.
        def sweep(data,widths,col,step=.00054,depth=.63):
            a=[V((s*y,z,0)) for y,z in data];verts=[];rs=[]
            for u in np.linspace(0,len(data)-1,(len(data)-1)*6+1):
                p=cubic(a,u);verts.append(onFace(p.x,p.y,step))
                rs.append(max(.000016,float(cubic(widths,u))))
            tube(verts,rs,col,'ink',n=9,steps=1,guide=Z,squish=depth)
        ey=[.0176,.020,.024,.029,.034,.038,.042,.046,.049,.052,.055,.0585]
        def lashZ(y):return eyeZ(y)+.00155*interval(.049,.058,y)
        sweep([(y,lashZ(y)) for y in ey],[.00004,.00044,.00068,.00094,.00122,.00148,.00171,.00175,.00153,.00112,.00049,.00004],'382128',.00081,.62)
        for i in range(17):
            k=i/16;a=.0258+k*.0282+.00036*sin(2.53*i)
            p=onFace(s*a,lashZ(a),.0011)
            w=V((.0035+.00252*k,s*(.00056+.00572*k+.00072*cos(i*2.34)),(-.00252+.00676*k**2.62)*(.83+.21*cos(i*2.16))))*(.67+.369*sin(2.15*i+.26)**2)
            r=.000215+.00031*k
            tube([p,p+w*.32-Z*.00144,p+w*.77-Z*.00118,p+w],[r*1.15,r*.89,r*.51,.00002],'432830','ink',7,3)
        for delta,col,r in [(.0081,'c78074',.000295),(-.006,'e29a8e',.00019)]:
            sweep([(y,eyeZ(y)+delta*(.896+.277*cos((y-.036)*161))) for y in [.021,.026,.032,.039,.046,.051,.055]],[.00004,.54*r,.93*r,r,.85*r,.46*r,.000022],col,.00032,.56)
        brow=[(.0155,.0118),(.0208,.0133),(.027,.0148),(.035,.0162),(.043,.0165),(.05,.0153),(.0568,.0123),(.062,.00875)]
        # A translucent-looking soft edge from a lighter base and tapering hairs.
        widths=[.00007,.00177,.00234,.00249,.00227,.00161,.00086,.00003]
        sweep(brow,widths,'986656',.00041,.41)
        sweep([(y,z-.00031) for y,z in brow],[t*m for t,m in zip(widths,[.22,.57,.68,.78,.82,.81,.73,.45])],'634039',.00099,.43)
        points=[V((y,z,0)) for y,z in brow]
        for j in range(37):
            t=j/36;f=.18+t*6.43
            p=cubic(points,f);r=cubic(widths,f);e=cubic(points,min(6.99,f+.59+.83*t))
            q=p.y-1.05*r+.00043*sin(j*24.63)
            z=e.y+.93*cubic(widths,min(6.99,f+.44))+.00032*cos(j*38.22)
            sweep([(p.x,q),(mix(p.x,e.x,.36),mix(q,z,.55)+.00023),(e.x,z)],[.000057,.000222,.000021],['5a3631','885348','754037'][j%3],.00142,.77)
        for j,(y,z,r) in enumerate([(.024,-.031,.00033),(.045,-.029,.00043),(.055,-.034,.00048),(.049,-.036,.00041),(.058,-.032,.00034),(.063,-.029,.00032),(.032,-.033,.00036),(.053,-.028,.00034)]):
            oval(onFace(s*y,z+uniform(-.002,.002),.000096),(r*.66,r,r*.79),'d58d77','skin',n=9,m=5)
        if s==-1:oval(onFace(-.053,-.0218,.00021),(.00064,.00086,.00088),'9c5e57','skin',n=10,m=7)
# Adult hiker dozing in the autumn sun
skin='f7c3a7';cheek='df8f7b';line='704948';hair='59484a';shade='352f3a'
coat='c3d589';seam='f6ebb4';hem='809461';shorts='798575';under='eee7ce'
def limb(path,radii,colour,mat='skin',n=16):
    tube(path,radii,colour,mat,n,steps=4,smooth=True)
def profile(items,c,mat='fabric',wrinkle=0,n=28):
    rows=[]
    for j,(z,w,d,off) in enumerate(items):
        row=[]
        for i,(x,y) in enumerate(circle(n)):
            a=1+wrinkle*(sin(i*1.36+j*.7)+.54*sin(i*2.8-j*.4))
            row.append((off+d*x*a,w*y*a,z+.004*wrinkle*sin(i*j)))
        rows.append(row)
    rings(rows,c,mat,True)
group('Siesta / 18 · Legs and feet')
# Thigh, knee, shin and foot are profiled in their actual bent pose.
hips=[V((-.179,-.082,.855)),V((-.166,.089,.845))]
knees=[V((.213,-.133,1.21)),V((.259,-.006,1.073))]
ankles=[V((.609,-.106,.948)),V((.554,-.064,.797))]
def legshape(a,b,d):
    # Paired sagittal rails define the knee, ankle and the arc of the foot.
    thigh=norm(b-a);shin=norm(d-b)
    bend=norm(thigh.cross(shin))
    if bend.dot(Y)<0:bend=-bend
    shape=[]
    near=d.z>.9
    def section(p,v,w,dep,bulge=0,flush=0):
        v=v.normalized();up=v.cross(bend).normalized()
        shape.append((p+up*dep,p-up*(dep+bulge),w,bend,flush))
    for t,w,h,k in [(0,.095,.098,0),(.15,.102,.108,.002),(.3,.099,.097,.003),(.53,.083,.082,.002),(.64,.074,.075,.001),(.74,.066,.067,.001),(.82,.06,.06,0)]:
        section(a.lerp(b,t)+Z*k,thigh,w,h,0,.036)
    v1=b-thigh*.06;v2=b+shin*.061
    for i in range(9):
        t=i/8
        p=v1.lerp(b+Z*.016,t).lerp((b+Z*.016).lerp(v2,t),t)
        section(p,thigh.lerp(shin,t),.056-.008*t+.003*sin(t*pi),.056-.01*t+.002*sin(t*pi),-.013*sin(pi*t),.07+.23*gauss((t-.52)*2.6))
    for t,w,dep,offset in [(.173,.048,.047,.004),(.24,.05,.052,.006),(.322,.051,.055,.01),(.41,.049,.053,.012),(.54,.043,.046,.009),(.65,.036,.04,.006),(.75,.031,.034,.003),(.838,.027,.0297,.002),(.885,.026,.0287,0)]:
        section(b.lerp(d,t)-Z*offset,shin,w,dep,0,.042+.05*interval(.74,.9,t))
    outward=-1 if near else 1
    orient=rot(0,8 if near else -.4,-4 if near else 8)
    def foot(x,y,z):return d+orient@V((x,y,z))
    for xu,zu,xl,zl,w,h in [
        (-.014,.043,-.043,-.009,.027,.12),
        (.001,.033,-.035,-.024,.029,.19),
        (.013,.026,-.029,-.04,.032,.25),
        (.023,.021,-.019,-.051,.031,.19),
        (.036,.016,-.006,-.056,.0306,.149),
        (.051,.011,.014,-.055,.0294,.102),
        (.068,.006,.046,-.047,.0292,.062),
        (.089,-.001,.074,-.045,.033,.048),
        (.108,-.009,.098,-.049,.039,.068),
        (.124,-.013,.12,-.054,.043,.14),
        (.136,-.018,.136,-.053,.042,.19),
        (.144,-.024,.144,-.049,.036,.139),
        (.15,-.031,.15,-.042,.03,.11)]:
        shape.append((foot(xu,0,zu),foot(xl,0,zl),w,orient@Y,h))
    rows=[];cs=[]
    for t in np.linspace(0,len(shape)-1,3*(len(shape)-1)+1):
        top,bottom,w,cross,flush=[cubic([item[j] for item in shape],t) for j in range(5)]
        q=[];wdir=norm(cross)
        toe=interval(len(shape)-8,len(shape)-1,t)
        for u,f in circle(32):
            p=lerp(bottom,top,.5+.5*f)+wdir*u*w
            p-=(orient@X)*(.0097*toe*max(0,u*outward+.2))
            if t>len(shape)-15:
                p+=wdir*u*.0022*spot(t,f,len(shape)-11,.31,1.1,.39)
            q.append(p)
            warmth=.016+.091*(1-f)+max(.0,flush)*(.69+.27*cos(4*u))
            if toe>.003:warmth+=.114*(1-f)*toe
            cs.append(blend('f9c8ae','e68c79',warmth))
        rows.append(q)
    rings(rows,skin,'skin',True,colors=cs)
    # The broad toe sits on the inner edge. Separate contours splay very slightly.
    with local(d,orient):
        for i,(y,x,start,r,h) in enumerate([(-.03,.183,.133,.012,.012),(-.0095,.18,.135,.0095,.01),(.0078,.172,.133,.009,.0091),(.0225,.163,.13,.00815,.008),(.0349,.153,.125,.0077,.0074)]):
            rows=[];cs=[]
            for u,k in [(0,.79),(.175,1),(.348,.941),(.49,.878),(.59,.879),(.71,.914),(.812,.889),(.92,.731),(.973,.508),(.993,.247),(1,.02)]:
                y0=outward*y*(.886+.107*u)
                zp=-.0385-.0039*u+.0013*sin(pi*u)+(.001 if i==0 else 0)
                row=[]
                for p,q in circle(16):
                    row.append((mix(start,x,u),y0+r*k*p,zp+h*k*q))
                    cs.append(blend('f5b99d','e48372',.16+.14*u-.08*q))
                rows.append(row)
            rings(rows,skin,'skin',True,colors=cs)
            oval((x-(x-start)*.254,outward*y*.961,-.041+h*.865+(.001 if i==0 else 0)),((x-start)*.149,r*.614,.00096),'f3af9e','skin',rot(0,7,0),n=14,m=7)
for i in (0,1):
    a,b,d=hips[i],knees[i],ankles[i]
    legshape(a,b,d)
    # A low-profile lining sits immediately outside each thigh.
    along=norm(b-a);u,v=axes(along)
    liner=[(.0,.105),(.113,.108),(.21,.111),(.3,.103),(.345,.099),(.35,.098),(.371,.097),(.375,.093)]
    rings([[lerp(a,b,t)+(u*x+v*y)*r for x,y in circle(32)] for t,r in liner],shorts,'fabric',True)
    hoop(lerp(a,b,.365),.096,.0029,'a5b693','fabric',axis=along,n=32)
def ears():
    for s in [-1,1]:
        group('Siesta / 03 · Ears')
        with local((-.004,.0791*s,-.0315),rot(0,-18,-12*s)):
            oval((0,0,.001),(.017,.011,.0295),'f0ae95','skin',n=24,m=17)
            oval((.001,s*.0097,.0042),(.0106,.003,.018),'d68174','skin',n=22,m=15)
            tube([(.009,s*.0095,.005),(.012,s*.011,.015),(.008,s*.011,.024),(-.004,s*.011,.028),(-.014,s*.009,.02),(-.015,s*.009,.006),(-.01,s*.01,-.009),(-.004,s*.01,-.02),(.003,s*.009,-.022)],[.002,.0034,.0039,.0038,.00375,.0035,.0028,.0037,.0032],'f8c0a3','skin',n=10,steps=5)
            tube([(-.007,s*.012,.017),(-.003,s*.013,.012),(.001,s*.013,.009),(-.006,s*.013,-.002),(-.003,s*.013,-.009)],[.0005,.0024,.0022,.0025,.0005],'f4b19a','skin',n=10,steps=4)
            oval((.008,s*.011,-.005),(.004,.003,.007),'efa18a','skin')
            oval((-.0004,s*.006,-.02),(.009,.006,.009),'f5b69e','skin',n=16,m=10)
            group('Siesta / 04 · Raindrop earrings')
            q=V((.0005,s*.014,-.02))
            oval(q,(.0041,.0037,.0041),'e5aa58','metal',n=16,m=11)
            oval(q+Y*s*.0029,(.0027,.0018,.0028),'78c8bd','glass',n=12,m=7)
            down=norm(M.inverted()@(-Z))
            outward=norm(M.inverted()@V((0,s*.69,.24)))
            lower=q+norm(down+outward*.32)*.011
            d=norm(lower-q)
            hoop((q+lower)*.5,.0052,.00109,'dda453','metal',axis=norm(Y-d*d.y),n=23)
            center=lower+down*.0064
            lathe(center,[(-.007,.001),(-.005,.0021),(0,.0049),(.003,.005),(.006,.0031),(.007,.0003)],'5cbbb1','glass',n=10,axis=down,smooth=False)
            rod(lower-down*.003,lower+down*.0018,.0023,'e3b772','metal',n=12)
# Section-lofted locks. The small secondary lines follow the SAME moving
# section as the body of a lock. This keeps the edges clean in profile.
def tress(points,widths,c,depth=.48,guide=None,streak=1,tilt=0):
    P=[V(p) for p in points]
    steps=5; count=steps*(len(P)-1)
    sn=16 if max(widths)>.009 else 10
    rows=[];cs=[];high=[];low=[];rr=[];prev=None
    for j in range(count+1):
        t=j/count;u=t*(len(P)-1);p=cubic(P,u)
        aim=norm(cubic(P,u+.025)-cubic(P,u-.025))
        n=norm(((p.x+.009)*.81,p.y,p.z*.64)) if guide is None else norm(guide)
        w=n.cross(aim)
        if w.length<.03 and prev is not None:w=prev.copy()
        w.normalize()
        if prev is not None and w.dot(prev)<0:w=-w
        prev=w.copy()
        w=Quaternion(aim,tilt*(2*t-1))@w
        n=aim.cross(w)
        r=max(.00007,cubic(widths,u));d=r*depth
        row=[]
        for a,b in circle(sn):
            row.append(p+w*r*a+n*d*b)
            shadeAt=.77+.23*max(b,0)**.45+.045*sin(a*8+t*2)+.031*sin(a*18-t*2)
            warm=blend(c,'aa6a51',.25*t*t)
            cs.append(tint(warm,shadeAt*(.905+.19*gauss((t-.43)*5)+.061*gauss((t-.44+.068*a)*36))))
        rows.append(row)
        k=mix(.54,.17,t)
        high.append(p+w*(r*k)+n*(d*sqrt(1-k*k)))
        low.append(p-w*r*.69+n*d*.72)
        rr.append(min(.00068,r*.066)*max(.04,sin(t*pi)))
    rings(rows,c,'hair',True,colors=cs)
    if streak:
        tube(high,rr,blend(c,'cb8864',.33),'hair',n=5,steps=1)
        if streak==2:tube(low,[i*.81 for i in rr],blend(c,'251629',.64),'hair',n=5,steps=1)
def dome(th,g,d=0):
    return V((-.012+(.126+d)*sin(g),(.104+d)*cos(g)*sin(th),.012+(.139+d)*cos(g)*cos(th)))
def hairdo():
    group('Siesta / 05 · Chestnut')
    rows=[];cs=[]
    for j in range(26):
        row=[]
        for i in range(96):
            t=TAU*i/96
            e=-1.39+1.84*interval(-.675,.85,cos(t))+.439*gauss((cos(t)-.015)/.338)
            a=mix(e,1.57,j/25)
            row.append((-.012+.126*cos(t)*cos(a),.104*sin(t)*cos(a),.012+.139*sin(a)))
            cs.append(tint('493239',.85+.116*cos(a)+.062*sin(13*t-2*a)+.033*sin(t*29+a*3)))
        rows.append(row)
    row0=[V(q) for q in rows[0]]
    for amount in [.23,.67,1]:
        rows.insert(0,[q.lerp(V((-.018,0,.017)),.04+.32*amount)-Z*(.0037*sin(amount*pi)) for q in row0])
        cs=['3a2830']*len(row0)+cs
    rings(rows,'513a3d','hair',True,False,cs)
    group('Siesta / 06 · Combed waves')
    for s in [-1,1]:
        def pt(x,y,z):return V((x,s*y,z))
        def strand(coords,widths,c,dep=.44,glint=1,tilt=0):
            tress([pt(*a) for a in coords],widths,c,dep,None,glint,tilt)
        # Curves over the crown converge under the wrap.
        for i in range(9):
            th=(i+.48)*.177
            g=.284*cos(th)-.16
            pts=[dome(s*(th+.093*sin(i*1.7)*sin(j*pi/7)),g-.201*j,.0035+.0035*sin(j*pi/7)) for j in range(8)]
            pts+=[pts[-1]+pt(.009,.006,-.031),pts[-1]+pt(.018,.013,-.057)]
            tress(pts,[.004,.014,.016,.016,.016,.014,.013,.012,.01,.0002],
                ['664847','5d4141','674a47','573b40','654644'][i%5],.43,None,2,s*.18)
        # Short inner locks close the gap at the temples. The long front
        # pieces keep their silhouette when viewed in the original pose.
        strand([(.024,.075,.060),(.032,.081,.043),(.032,.081,.021),(.022,.082,-.005),(.019,.082,-.027),(.025,.080,-.044),(.033,.080,-.053)],[.005,.015,.012,.011,.008,.004,.00015],'483136',.56,1)
        strand([(.039,.074,.062),(.051,.079,.038),(.049,.083,.015),(.041,.081,-.008),(.039,.081,-.027),(.045,.082,-.046)],[.003,.009,.011,.008,.0038,.00012],'62403c',.57,1)
        strand([(.037,.078,.03),(.049,.079,.003),(.047,.079,-.019),(.052,.077,-.038),(.065,.074,-.051)],[.0017,.0033,.0024,.00114,.00007],'7a4b40',.57,0)
        # Side part, curved fringe and a few fine temple hairs
        o=.023*s
        strand([(.055,o,.133),(.077,.028,.121),(.088,.049,.097),(.088,.062,.065),(.083,.068,.047),(.078,.076,.028)],[.007,.022,.022,.017,.008,.0002],'634444',.41,2,.12*s)
        strand([(.054,.046,.121),(.066,.072,.099),(.064,.09,.066),(.057,.097,.033),(.046,.097,-.002),(.04,.094,-.035),(.05,.09,-.063)],[.008,.023,.025,.022,.017,.009,.0002],'5b3c3c',.47,2,-.22*s)
        strand([(.049,o,.133),(.07,.042,.12),(.08,.067,.092),(.077,.081,.064),(.067,.086,.041),(.067,.084,.015),(.076,.083,-.006)],[.006,.019,.019,.014,.009,.004,.0003],'77504a',.39,2)
        strand([(.03,.072,.105),(.042,.097,.064),(.035,.103,.024),(.025,.102,-.009),(.028,.097,-.044),(.053,.101,-.073),(.056,.093,-.094)],[.004,.02,.018,.013,.008,.004,.0001],'603e3d',.45,1)
        strand([(.047,.078,.072),(.052,.106,.028),(.053,.102,-.009),(.042,.1,-.045),(.052,.101,-.072),(.062,.095,-.091)],[.001,.003,.0023,.0018,.0011,.0001],'87584b',.63,0)
        strand([(.085,.058,.089),(.094,.056,.067),(.091,.054,.051),(.089,.055,.039),(.082,.061,.032)],[.003,.0035,.0028,.0016,.0001],'714b43',.63,0)
    strandTop=[(.041,.024,.139),(.068,.01,.13),(.093,-.012,.106),(.107,-.022,.082),(.106,-.034,.065),(.097,-.056,.052),(.092,-.063,.043)]
    tress(strandTop,[.005,.02,.024,.021,.012,.005,.0001],'754e47',.39,None,2)
    tress([(.038,.023,.137),(.068,.03,.127),(.093,.03,.106),(.108,.032,.077),(.101,.047,.058),(.087,.066,.048)],[.008,.017,.019,.015,.007,.0002],'714b46',.42,None,2)
    tress([(.075,.004,.121),(.101,.005,.099),(.112,-.002,.079),(.111,-.018,.061),(.098,-.044,.049)],[.002,.0038,.003,.002,.0001],'855744',.49,None,0)
    # Short flyaways around the fringe catch the key light.
    tress([(.036,.014,.14),(.069,-.004,.128),(.094,-.032,.101),(.097,-.057,.079),(.086,-.074,.057),(.071,-.082,.036)],[.00065,.0014,.0015,.0012,.0008,.0001],'9c6953',.71,None,0)
    tress([(.036,.02,.139),(.078,.017,.124),(.104,.012,.097),(.112,.011,.081),(.111,-.001,.062),(.104,-.018,.054)],[.00073,.0014,.0017,.0014,.001,.00008],'764942',.66,None,0)
    group('Siesta / 07 · Indigo hairband')
    def bow(th,k,h=0):
        return dome(th,.298*cos(th)-.014+k*(.182+.046*cos(th))*(1-.47*interval(1.36,1.814,abs(th))),h+.011+.0022*(1-k*k)-.018*interval(1.44,1.843,abs(th)))
    rr=[];cc=[]
    for j in range(13):
        k=-1+2*j/12
        rr.append([bow(-1.853+i*3.706/64,k) for i in range(65)])
        cc.extend([tint('313047',1-.11*k*k+.055*cos(14*k+i*.085)) for i in range(65)])
    patch(rr,'333349','fabric',cc,True)
    for s in [-1,1]:
        for k,w,c in [(1,.0028,'272438'),(.84,.00068,'ad865e'),(.735,.00041,'826651')]:
            tube([bow(-1.826+i*3.652/64,s*k,.0004) for i in range(65)],w,c,'fabric',n=7,steps=1)
        # A brass flower clasp with a turquoise centre.
        q=bow(s*1.07,-.14,.0025);u=norm(bow(s*1.07,.21)-q);v=norm(bow(s*.97,-.14)-q)
        n=u.cross(v).normalized()
        if n.y*s<0:n=-n
        v=n.cross(u)
        for i in range(5):
            a=TAU*i/5+.37;d=u*cos(a)+v*sin(a)
            oval(q+d*.008+n*.001,(.007,.0037,.0026),'edc282','metal',basis(d,n.cross(d),n),n=14,m=8)
            rod(q+d*.003+n*.0037,q+d*.011+n*.0037,.00049,'ae6d40','metal',.00021,n=6)
        lathe(q,[(-.0006,.0044),(.0038,.0057),(.005,.0048)],'daa057','metal',axis=n,n=18)
        oval(q+n*.0052,(.004,.004,.0038),'66c7bc','glass',n=18,m=12)
    group('Siesta / 08 · Locks on pillow')
    def cushion(u,y,h):
        return headLocal(headpos+V((.788*u+.616*(h-.295),y,-.616*u+.788*(h-.295))))
    for s in [-1,1]:
        for i in range(8):
            k=i/7
            h=.149+.047*k
            end=.28+.092*sin(i*2.62+.7)+.015*s
            y=s*(.04+.161*k)
            start=dome(s*(.36+k*1.06),-.92+.54*k,.002)
            a=[start,cushion(-.042,y*.65,h+.028),cushion(.025,y*.81,h+.012),cushion(.091,y+.009*s,h),
               cushion(.173,y+s*(.038+.01*sin(i*2)),h+.002),cushion(.217+(end-.225)*.34,y+s*(.024+.018*cos(i*3.1)),h+.007),
               cushion(.221+(end-.22)*.82,y+s*(.012+.02*sin(i*2)),h-.003),cushion(end+.035,y+s*(.017+.037*cos(i*1.48)),h-.014)]
            tress(a,[.012,.027,.029,.026,.022,.016,.009,.00025],['49323b','5a3b3d','674741','744d46'][i%4],.5,headR.transposed()@V((.43,s*(.17+.71*k),.62)),2,.32*s)
        for i in range(3):
            y=(.114+i*.045)*s
            e=[-.031,.017,-.048][i];tw=[.016,-.054,.013][i]
            a=[V((-.043,s*.095,.067)),V((-.049,s*.096,.021)),V((-.046,s*.095,-.031)),
               cushion(.114,y*.885,.205),cushion(.168+e*.16,y+(.026+tw*.24)*s,.231),cushion(.214+e*.28,y+(.031+tw*.5)*s,.229),cushion(.283+e*.61,y+(.024+tw)*s,.225),cushion(.332+e,y+(.056+tw)*s,.206)]
            tress(a,[.009,.021,.019,.017,.019,.011,.006,.00018],['54383b','674544','6f4943'][i],.51,headR.transposed()@V((.52,s*.84,.52)),2,.47*s)
        tress([V((-.034,s*.098,.029)),V((-.03,s*.097,-.009)),V((-.03,s*.104,-.051)),cushion(.165,.175*s,.236),cushion(.179,.227*s,.245),cushion(.218,.258*s,.239),cushion(.25,.255*s,.225)],[.002,.005,.004,.004,.003,.0017,.00009],'7b4e46',.57,None,0)
        # Break up the silhouette with longer S-curves and lifted tips.
        for i in range(4):
            h=.203+i*.006
            k=i/3; v=s*(.123+.072*k)
            w=.025*sin(i*1.9)
            a=[dome(s*(.98+.081*i),-.415-i*.05,.011),
               V((-.07,s*.097,.031)),cushion(.044,v*.768,h+.025),cushion(.092,v+.017*s,h+.024),
               cushion(.155,v+s*(.023+w),h+.019),cushion(.226,v+s*(.008+w),h+.024),cushion(.271+w,v+s*(.022-w),h+.015),cushion(.308+w,v+s*(.037-w),h+.001)]
            tress(a,[.002,.014,.019,.017,.014,.009,.0057,.0001],['69443f','81564b','644043','805348'][i],.46,headR.transposed()@V((.52,s*.67,.61)),2,.41*s)
        for k in range(2):
            a=[V((-.061,s*.057,-.055)),V((-.047,s*.07,-.079)),cushion(.087,s*.077,.207),cushion(.14,s*.111,.203),
               cushion(.194,s*.13,.221),cushion(.23,s*(.11+.023*k),.263),cushion(.265,s*(.084+.051*k),.25)]
            tress(a,[.013,.021,.019,.016,.014,.007,.0002],'553638',.56,None,1)
        for i in range(3):
            def p(x,y,z):return V((x,y*s,z))
            off=i*.009
            tress([p(-.063,.077,.0),p(-.047,.086,-.024),p(-.028,.086-off,-.061),
                   p(-.014,.079-off,-.084),p(-.019,.078-off,-.112),p(-.043,.085,-.148),p(-.053,.102+off,-.188)],
                   [.009,.021,.016,.013,.012,.008,.00035],['5b3b3c','6c4640','493039'][i],.51,(.24,s,-.28),1)
        # Soft contour where the locks meet the back of the neck.
        for i in range(3):
            y=.081-.009*i
            a=[p(-.034,y,-.045),p(-.021,y+.002,-.073),p(-.018,y,-.098),
               p(-.022,y+.005,-.121),p(-.036,y+.013,-.147),p(-.048,y+.031,-.16),p(-.05,y+.043,-.178)]
            tress(a,[.011,.015,.017,.013,.008,.005,.00015],['53353a','664042','45303a'][i],.52,(.29,s,-.32),1,.16*s)
        # Loose wisps curve past the ear and soften the outer silhouette.
        for i in range(2):
            q=.013*i
            a=[p(.062,.088,.053),p(.059,.101,.024),p(.048,.1,.006),p(.04,.099+q,-.013),p(.041,.101+q,-.039),p(.052,.104+q,-.067),p(.055,.106,-.087-q)]
            tress(a,[.0012,.0021,.0017,.00141,.0012,.00069,.00008],['76534a','583b3b'][i],.68,(.32,s,0),0)
        for i in range(2):
            a=[p(-.081,.066,.032),p(-.076,.084,-.009),cushion(.05,.177*s,.206),cushion(.109,(.225+i*.007)*s,.226),cushion(.135,(.252+i*.007)*s,.221),cushion(.179,(.263+i*.01)*s,.213),cushion(.221,.245*s,.209)]
            tress(a,[.0013,.0024,.0027,.0026,.0024,.0019,.00012],'775046',.69,None,0)
with local(headpos,headR,headScale):
    makeface()
    ears()
    hairdo()
# Windproof shell. The axes for the front are torso depth, span, height.
# Lower cross sections turn over the bent thighs on the way to the hem.
rootB=V((-.181,.005,.846))
trunk=rot(0,-47,0)
coat='bece7b';seam='f4eac2';hem='718c5d';welt='516f58';rib='a5bc71'
neckTone='fac5a8';thread='ead797'
def neckline():
    group('Siesta / 09 · Neck and collarbone')
    neckspec=[(.387,.11,.097,.013),(.447,.119,.084,.011),(.478,.088,.071,.008),(.504,.082,.067,.006),(.541,.058,.059,.002),(.566,.053,.056,.003),(.601,.052,.056,.000),(.647,.057,.056,-.003),(.686,.06,.056,.0)]
    rows=[];cs=[]
    for j in range(43):
        z=mix(.387,.686,j/42);w,h,x0=rowAt(neckspec,z)
        row=[]
        for i in range(52):
            a=TAU*i/52;y=w*sin(a);x=x0+h*cos(a)
            x+=max(0,cos(a))*.0034*gauss((abs(y)-(.031+(z-.545)*.16))/.0094)*gauss((z-.557)/.094)
            x+=max(0,cos(a))*.0049*gauss((z-.481-.158*abs(y))/.011)
            row.append((x,y-.012*interval(.46,.68,z),z))
            cs.append(blend('f9c2a4','d38873',.22*(1-cos(a))+.115*interval(.554,.631,z)))
        rows.append(row)
    rings(rows,neckTone,'skin',True,True,cs)
    group('Siesta / 10 · Cotton underlayer')
    profile([(.306,.144,.118,.021),(.371,.156,.128,.017),(.428,.155,.107,.016),(.464,.14,.099,.014),(.491,.095,.077,.011),(.502,.075,.073,.005),(.508,.073,.068,.003)],'fff1d7','fabric',.005,42)
    tube([(.004+.071*cos(a),.074*sin(a),.505-.001*cos(a)) for a in np.linspace(0,TAU,65)],.0056,'eddaa9','fabric',n=9,steps=1)
    tube([(.014+.102*cos(a),.141*sin(a),.459-.002*cos(a)) for a in np.linspace(-.94,.94,33)],.0019,'c09961','fabric',n=6,steps=1)
jspec=[
#   z    front    side   back    halfW   sideZ   backZ
(.112,   .284,    .087, -.125,  .248,  -.171,  -.066),
(.115,   .274,    .080, -.138,  .247,  -.16,   -.06),
(.124,   .25,    .037, -.142,  .236,  -.126,  -.046),
(.134,   .227,    .014, -.145,  .227,  -.062,  -.031),
(.144,   .196,    .003, -.146,  .209,   .001,   .017),
(.156,   .184,    .006, -.141,  .196,   .064,   .068),
(.178,   .155,    .004, -.119,  .17,    .156,   .155),
(.202,   .143,    .008, -.109,  .151,   .202,   .202),
(.235,   .131,    .011, -.103,  .156,   .235,   .235),
(.265,   .145,    .011, -.108,  .162,   .265,   .265),
(.304,   .16,     .011, -.114,  .175,   .304,   .304),
(.35,    .169,    .008, -.122,  .181,   .35,    .35),
(.385,   .155,    .009, -.122,  .183,   .385,   .385),
(.415,   .142,    .007, -.113,  .185,   .415,   .415),
(.448,   .126,    .003, -.105,  .177,   .448,   .448),
(.474,   .107,    .0,   -.092,  .163,   .474,   .474),
(.499,   .085,   -.003, -.087,  .139,   .499,   .499),
(.508,   .075,   -.003, -.081,  .120,   .508,   .508)]
def jacketPoint(z,a,d=0,colour=False):
    xf,xc,xb,w,zc,zb=rowAt(jspec,z);u=cos(a);s=sin(a)
    low=1-interval(.135,.202,z)
    near=gauss((s+.434)/.372)
    far=gauss((s-.49)/.39)
    t=clamp((z-.112)/.067)
    theta=a*7.1+sin(4*a-z*18)*.66+t*2.16
    folds=sin(theta)*.0067+sin(2.13*theta-.54)*.0039+cos(a*19+t*3.6)*.003
    folds+=.0016*sin(29*a+3.2*t)
    folds*=.68
    err=.0043*sin(8*a+z*16)+.0027*cos(15*a-11*z)+.0018*sin(18*a-16*z)
    err+=.0063*sin(79*z+3*a+.86*cos(5*a))*gauss((z-.224)/.081)
    lowerr=folds*low+err*(1-.48*low)
    f=(abs(u)**(1-.38*low)) if u>0 else abs(u)
    x=xc+(xf-xc if u>0 else xb-xc)*f
    zz=zc+(z-zc if u>0 else zb-zc)*f
    y=w*s
    if u>0:
        zz+=low*(.048*near-.032*far+.004*gauss(s/.44)+folds*.66)*u**.52
        zz-=(1-interval(.11,.144,z))*(.078*u**3+.01*far)
        y-=.012*near*low
        x+=low*.017*near
        x+=.006*gauss((z-.353)/.055)*gauss((abs(s)-.36)/.26)
        x-=.0026*gauss(s/.11)
    move=norm((u*(1-.63*low*max(u,0)),s,.96*low*max(u,0)))
    p=V((x,y,zz))+move*(lowerr+d)
    if not colour:return p
    tone=1+lowerr*3.67+.018*sin(a*22)+.028*cos(a*2+z*7)
    return tint(blend(coat,'90ad63',.29*interval(.76,1.58,abs(a))+.15*low),tone)
def opening(z):
    return .026+.498*interval(.339,.488,z)+.23*interval(.47,.52,z)
zshell=sorted(set([float(v) for v in np.linspace(.112,.206,34)]+[float(v) for v in np.linspace(.21,.508,46)]+[a[0] for a in jspec]))
def garment():
    group('Siesta / 11 · Gathered windbreaker')
    rows=[];cs=[]
    for z in zshell:
        row=[];o=opening(z)
        for i in range(105):
            a=mix(o,TAU-o,i/104)
            row.append(jacketPoint(z,a));cs.append(jacketPoint(z,a,colour=True))
        rows.append(row)
    patch(rows,coat,'fabric',cs)
    # Grosgrain binding follows the curved, weighted hem.
    for rs,col in [([(.112,-.008),(.1119,-.002),(.112,.002),(.1131,.0026),(.1145,.0018),(.11482,0)],hem),
                   ([(.1132,.0028),(.11353,.0027)],thread)]:
        rows=[[jacketPoint(z,a,d) for a in np.linspace(.019,TAU-.019,121)] for z,d in rs]
        patch(rows,col,'fabric')
    for s in [-1,1]:
        tube([jacketPoint(z,s*1.59,.0015) for z in zshell if z<.4],.0023,hem,'fabric',n=7,steps=1)
        # Pockets cut on the bias.
        path=[jacketPoint(.122+.037*t,s*(.793+.51*t),.0024) for t in np.linspace(0,1,32)]
        tube(path,.0057,'8eab67','fabric',n=9,steps=1)
        tube([p+X*.003+Z*.003 for p in path],.0016,seam,'fabric',n=6,steps=1)
    group('Siesta / 12 · Brass zipper and bindings')
    for s in [-1,1]:
        for k,r,col in [(.017,.0075,welt),(.064,.0021,seam),(.004,.0023,thread)]:
            path=[jacketPoint(z,s*(opening(z)+k),.002+(.0056 if k<.01 else 0)-.022*interval(.418,.462,z)) for z in zshell if z<=.466]
            tube(path,r,col,'fabric',n=8,steps=1)
    zs=[z for z in zshell if z<=.35]
    tube([jacketPoint(z,0,.001) for z in zs],.0054,'667754','fabric',n=10,steps=1)
    for z in np.linspace(.18,.343,35):
        p=jacketPoint(z,0,.006)
        rod(p-Y*.0041,p+Y*.0041,.00117,'dcc282','metal',n=6)
    p=jacketPoint(.345,0,.012)
    oval(p,(.0059,.009,.011),'d0a05a','metal',n=18)
    hoop(p+V((.005,0,-.007)),.0065,.0017,'deb36c','metal',axis=Y,n=17)
    q=p+V((.01,-.002,-.013))
    tube([q,q+V((.003,-.004,-.013)),q+V((.002,-.006,-.024))],[.0034,.0046,.0038],'be6d44','fabric',n=9,squish=.67,guide=Y)
    # Hood rolls around the shoulders, with an ivory edge and eyelets.
    group('Siesta / 13 · Hood')
    def hood(a):
        f=cos(a);s=sin(a)
        return V((.006+.127*f-.014*s*s,.128*s,.482-.052*f+.016*s*s))
    arcs=list(np.linspace(.56,TAU-.56,93))
    frames=[];rows=[];cs=[]
    for i,a in enumerate(arcs):
        u=i/(len(arcs)-1)
        w=interval(0,.088,min(u,1-u))
        r=.014+.035*w+.012*(1-cos(a))
        c=hood(a);fw=norm(hood(a+.001)-hood(a-.001))
        out=norm(fw.cross(Z));up=fw.cross(out)
        frame=[]
        for x,y in circle(28):
            k=r*(1+.051*sin(x*6+y*4+3*a)+.037*cos(a*9+3*y))
            frame.append(c+(out*x+up*y*.81)*k)
            cs.append(tint(blend('cade87','8ba65c',interval(.25,-.79,x)*.76),1-.025*sin(a*8+2*y)))
        rows.append(frame);frames.append(frame[18])
    rings(rows,coat,'fabric',True,colors=cs)
    tube(frames,.0039,seam,'fabric',n=8,steps=1)
    for s in [-1,1]:
        a=s*.805
        base=hood(a)+V((.022,.018*s,.018))
        aim=norm((.73,s*.36,.58))
        disc(base,.009,.004,welt,'fabric',axis=aim)
        hoop(base+aim*.002,.0071,.0018,'c69652','metal',axis=aim,n=19)
        loop=[base,base+aim*.007,jacketPoint(.423,.664*s,.015),jacketPoint(.396,.592*s,.007),jacketPoint(.35,.471*s,.0065),jacketPoint(.312,.438*s,.006),jacketPoint(.291,.487*s,.007)]
        tube(loop,.0037,'f4e2af','fabric',n=10,steps=5)
        q=loop[-1];d=norm(q-loop[-2])
        lathe(q,[(-.005,.0047),(-.002,.0053),(.01,.0051),(.012,.004)],'be8a4f','metal',n=14,axis=d)
        lathe(q+d*.013,[(0,.0047),(.004,.004),(.005,.002)],'426d69','metal',n=13,axis=d)
with local(rootB,trunk):
    neckline()
    garment()
# A mirrored pair of hand frames, with the index side towards the torso.
# Fingers articulate at the metacarpals and both interphalangeal joints.
def restingHand(wrist,s):
    group('Siesta / 17 · Relaxed hands')
    near=s<0
    d=norm((1,.132*s,-.17 if near else -.08))
    w=norm(V((0,.9*s,.41 if near else .615)).cross(d));n=d.cross(w)
    def hp(x,b,h):return wrist+d*x+w*b*(-s)+n*h
    palm=[(-.033,.031,.025,.001,-.004),(-.01,.028,.021,.00,-.002),(.01,.0265,.018,.001,-.0008),(.021,.027,.0175,.001,-.0007),(.04,.033,.018,.002,-.001),(.059,.037,.016,.0005,.0007),(.072,.038,.0149,-.001,.001),(.079,.036,.0125,-.0005,.001),(.086,.030,.0087,-.0001,.0004),(.089,.021,.003,.0004,0)]
    rows=[];cs=[]
    for x in np.linspace(-.032,.089,37):
        b,h,b0,h0=rowAt(palm,x)
        row=[]
        for a,f in circle(36):
            y=b0+b*a*(-s)
            k=h0+h*math.copysign(abs(f)**.59,f)
            k+=(.00086*cos(2*pi*(y-.009)/.018)*gauss((x-.073)/.018)-.0017*a*a)*interval(-.1,.94,f)
            xx=x-.005*interval(.04,.081,x)*interval(-.01,-.038,y)
            row.append(hp(xx,y,k))
            cs.append(blend('f8c7ac','ec9581',.19*gauss((xx-.076)/.012)+.09*gauss((xx-.019)/.01)+.18*abs(a)**2))
        rows.append(row)
    rings(rows,skin,'skin',True,colors=cs)
    def digit(pts,r,polish,thumb=False):
        # Bezier-like loft. Each nail follows the distal segment.
        prof=[(0,1.06),(.09,1.09),(.205,.98),(.309,.97),(.375,1),(.44,.94),(.516,.89),(.603,.87),(.663,.88),(.72,.82),(.813,.78),(.905,.728),(.944,.632),(.976,.481),(.994,.236),(1,.031)]
        rows=[];cs=[];frames=[]
        for t,th in prof:
            u=(len(pts)-1)*t
            p=cubic(pts,u);fw=norm(cubic(pts,u+.008)-cubic(pts,u-.008))
            side=norm(n.cross(fw))
            if thumb:side=Quaternion(fw,-s*.85)@side
            out=fw.cross(side)
            row=[]
            for a,f in circle(16):
                q=p+(side*a+out*f*.93)*th*r
                row.append(q)
                flush=.104+.2*gauss((t-.38)/.066)+.16*gauss((t-.666)/.038)+.32*interval(.8,1,t)+.088*(1-f)
                cs.append(blend('fac7ab','e58974',flush))
            rows.append(row);frames.append((p,side,out,th))
        rings(rows,skin,'skin',True,colors=cs)
        rows=[];cs=[]
        for j in range(11):
            t=j/10; u=9.08+3.29*t
            p,side,out,th=[cubic([k[m] for k in frames],u) for m in range(4)]
            row=[]
            for i in range(9):
                k=i/4-1;factor=k*.654*max(.16,sin(t*pi)**.29)
                row.append(p+side*(r*factor*th)+out*(sqrt(1-factor*factor)*th*r*.944+.00022))
                cs.append(blend(polish,'ffdfca',.24+.64*interval(.843,.911,t)-.17*k*k))
            rows.append(row)
        patch(rows,polish,'skin',cs)
    for i,(b,l,skew,fall,tip,r) in enumerate([(.026,.071,.004,.024,-.025,.0096),(.0085,.079,.001,.034,-.028,.0096),(-.0088,.068,-.0005,.039,-.026,.009),(-.025,.055,-.004,.031,-.015,.0079)]):
        x=.074-.008*max(0,i-1)/2
        path=[hp(x-.007,b*.94,.001),hp(x+.012,b+.001,.0006),hp(x+l*.472,b+skew*.43-fall*.205,-.0015),hp(x+l*.764,b+skew*.72-fall*.55,tip*.49),hp(x+l*.896,b+skew-fall,tip)]
        digit(path,r,'efaaa0')
    a=[hp(.019,.013,-.005),hp(.033,.025,-.005),hp(.046,.036,-.006),hp(.063,.044,-.007),hp(.077,.047,-.012),hp(.089,.046,-.018)]
    digit(a,.0128,'eca299',True)
def sleeve(s):
    group('Siesta / 14 · Shell sleeves')
    near=s<0
    wrist=V((-.14,-.211,1.063)) if near else V((-.174,.185,1.049))
    sh=V((-.49,.149*s,1.144))
    el=V((-.30,.224*s,.929 if near else .914))
    def f(t):return lerp(el,wrist,t)+Z*.007*sin(t*pi)
    path=[sh+V((-.037,-.033*s,.031)),sh,lerp(sh,el,.24)+Z*.008,
          lerp(sh,el,.535),lerp(sh,el,.745),lerp(sh,el,.916)+X*(-.005)+Z*.011,
          el+Z*.014,f(.14)+Z*.004,f(.356),f(.55),f(.705),f(.824),f(.904),wrist]
    sizes=[.018,.066,.082,.077,.072,.073,.075,.071,.074,.067,.061,.057,.046,.042]
    def fs(t):
        m=cubic(path,t);fw=norm(cubic(path,t+.008)-cubic(path,t-.008))
        out=norm(Y*s-fw*fw.y*s)
        return m,fw,out,fw.cross(out)
    def surface(t,a,h=0,tone=False):
        p,fw,v,q=fs(t)
        r=cubic(sizes,t)
        x=cos(a);y=sin(a)
        k=.0017*sin(6*a+t*.6)+.0012*cos(a*11+t*.23)+.00144*sin(t*3.5+3*a)
        k+=.003*sin(t*2.7-1.2*sin(a-1)+.15*cos(5*a))*gauss((t-6)/2.1)
        k+=.0029*sin(4.6*t+1.6*cos(a+.57))*gauss((t-9.3)/2.62)
        for i,u in enumerate([4.38,5.27,7.81,9.22,10.58,11.41]):
            tx=t-u-.246*sin(a+i*.88)-.193*cos(2*a+1.18*i)
            k+=.0046*gauss(tx/.205)-.0033*gauss((tx+.23)/.193)
        if tone:
            return tint(blend('c7d786','9eb566',.29+.18*sin(a)-.18*cos(t*.526)),.992+5.63*k+.018*cos(5*a+t*.91))
        return p+(v*x+q*y)*(r+k+h)
    ts=np.linspace(.014,12.48,85)
    rows=[];cs=[]
    for t in ts:
        row=[]
        for i in range(36):
            a=i*TAU/36
            row.append(surface(t,a));cs.append(surface(t,a,tone=True))
        rows.append(row)
    rings(rows,coat,'fabric',True,True,cs)
    # Raglan seam. A slim facing and a single line of smaller ochre stitches.
    for a,r,c,h in [(.17,.0022,hem,.0013),(.112,.00115,thread,.0013)]:
        tube([surface(t,s*(a+.19*sin(.54*t)),h) for t in ts[5:-5]],r,c,'fabric',n=6,steps=1)
    for t in [1.88,11.48]:
        tube([surface(t+.104*cos(2*a),a,.0016) for a in np.linspace(0,TAU,47)],.00176,rib,'fabric',n=6,steps=1)
    # Elastic rib-knit cuff with piping at both edges.
    group('Siesta / 15 · Knitted cuffs')
    axis=norm(wrist-f(.814))
    def rim(z,r,a,f=0):
        u=norm(Y*s-axis*axis.y*s);v=axis.cross(u)
        dr=r+.00071*cos(38*a)+f
        return wrist+z*axis+(u*cos(a)+v*sin(a))*dr
    cuff=[(-.039,.047),(-.036,.053),(-.033,.056),(-.031,.0555),(-.029,.0545),(-.024,.052),(-.015,.050),(-.01,.049),(-.007,.048),(-.004,.047),(-.001,.045),(.001,.042),(.0005,.036),(-.006,.033),(-.015,.032)]
    colors=[hem,hem,hem,rib,'f7eac1','f7eac1','eee6be',seam,'a6b36f',welt,welt,rib,'ebd9b0','dac994',hem]
    rings([[rim(z,r,i*TAU/90) for i in range(90)] for z,r in cuff],hem,'fabric',True,False,[c for c in colors for i in range(90)])
    for i in range(36):
        a=i*TAU/36
        tube([rim(z,r,a,.00018) for z,r in cuff[4:8]],.00038,'ded3a4','fabric',n=5,steps=1)
    # A curved, embroidered sun-and-mountain patch, attached to the
    # actual sleeve parametric surface rather than a floating flat disc.
    group('Siesta / 16 · Mountain rescue patch')
    def badge(x,y,h):
        return surface(2.81+(x*.683-y*.73)/.078,s*(.205+(.73*x+.683*y)/.079),h)
    if near:
        rows=[]
        for r in [.0002,.007,.014,.021,.028,.033,.035]:
            rows.append([badge(r*x,r*y,.003) for x,y in circle(44)])
        rings(rows,'396060','fabric',True,False,invert=True)
        for r,w,c in [(.035,.0024,'526b54'),(.0325,.0012,'e4c284')]:
            tube([badge(r*cos(a),r*sin(a),.004) for a in np.linspace(0,TAU,51)],w,c,'fabric',n=7,steps=1)
        for path2,c,r in [([(-.025,-.009),(-.018,.0),(-.01,.011),(.002,-.005),(.011,.003),(.023,-.009)],'f0deb2',.0021),([(-.022,-.013),(-.009,-.013),(0,-.016),(.008,-.013),(.02,-.013)],'7bc3b6',.00144),([(-.014,-.019),(-.005,-.019),(.006,-.021),(.011,-.019)],'8dcac0',.001)]:
            tube([badge(x,y,.0051) for x,y in path2],r,c,'fabric',n=7,steps=1)
        oval(badge(.009,.014,.005),(.0056,.003,.0056),'f4bc60','fabric',n=16,m=10)
    restingHand(wrist,s)
for sign in [-1,1]:sleeve(sign)
