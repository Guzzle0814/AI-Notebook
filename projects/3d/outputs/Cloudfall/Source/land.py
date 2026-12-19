# The valley has its own horizontal coordinate system. The waterfall drops 46 m.
F=norm((.656,.755,0));D=norm((.755,-.656,0))
def vp(t,s,z):return t*F+s*D+z*Z
def n3(x,y,z=0):return noise.noise(V((x,y,z)),noise_basis='PERLIN_NEW')
SEA=-31.
def boulder(o,r,h,c='415168',top=.72,lean=(.12,-.084),n=10,detail=4,mat='stone',rough=.22):
    o=V(o);rx,ry=r if isinstance(r,tuple) else (r,r*.93)
    start=R()*TAU;ring=[]
    for i in range(n):
        angle=start+(i+uniform(-.19,.19))*TAU/n
        f=uniform(1-rough,1+rough)
        ring.append(V((rx*cos(angle)*f,ry*sin(angle)*f,0)))
    rows=[];cols=[]
    for j in range(detail+1):
        u=j/detail
        v=u*.91 if j<detail else 1
        row=[]
        for i,off in enumerate(ring):
            k=mix(1,top,u)+uniform(-rough*.6,rough*.6)
            pt=o+off*k+V((lean[0]*v*rx,lean[1]*v*ry,h*(v-1)+uniform(-1,1)*min(.09*h,.18*rx)))
            if h>8.5 and mat=='stone':
                relief=.25*sin(pt.z*1.91+o.y*.61)+.73*n3(pt.x*.52,pt.y*.56,pt.z*.59)
                shift=(1-v)*(.37+1.3*n3(o.x*.27,o.y*.31,1.2))
                pt+=off*(.26*relief+(.76+shift*.27)*(1-v)**1.32)
                pt+=V((shift*rx,shift*.73*ry,.13*relief))
                col=blend(c,'90a694',clamp((v-.75)*1.38+relief*.22))
                cols.append(tint(col,(.71+u*.32)*uniform(.88,1.08)*(1+.16*relief)))
            else:cols.append(tint(c,uniform(.83,1.12)*(.66+u*.38)))
            row.append(pt)
        rows.append(row)
    if h>8.5 and mat=='stone':
        # Splay the cliff towards the foot. Interpolate seams without advancing the shared RNG.
        old,oldcolors=rows,cols
        rows=[];cols=[]
        for j in range(detail):
            for fac in (0,.49,.595):
                row=[]
                for i,off in enumerate(ring):
                    pt=old[j][i].lerp(old[j+1][i],fac)
                    chip=n3(pt.x*1.13,pt.y*1.16,pt.z*.7)
                    lip=-.081 if fac==.49 else (.067 if fac>.49 else 0)
                    row.append(pt+off*(lip+.17*chip)+Z*.133*chip)
                    cols.append(tint(blend(oldcolors[j*n+i],oldcolors[(j+1)*n+i],fac),.99+lip*1.56+.16*chip))
                rows.append(row)
        rows.append(old[-1]);cols.extend(oldcolors[-n:]);detail=len(rows)-1
    rows.append([o+V((lean[0]*rx,lean[1]*ry,min(rx*.13,h*.067)))+off*top*.54 for off in ring])
    cols.extend([tint(c,1.14)]*n)
    verts=[p for row in rows for p in row];faces=[]
    for j in range(detail+1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n
            faces.extend([(a,b,b+n),(a,b+n,a+n)])
    faces.append(tuple(range(len(verts)-n,len(verts))))
    piece(verts,faces,c,mat,False,cols)
def ping(p,r,c,mat='leaf',tall=1):
    # Hand broken foliage masses, not billboard trees.
    x,y,z=p;u=R()*TAU
    rows=[];cols=[]
    for j,(a,b) in enumerate([(.52,-.56),(1,-.03),(.76,.71),(.26,1)]):
        row=[]
        for i in range(7):
            t=i*TAU/7+u+.23*j
            f=a*r*uniform(.78,1.19);row.append((x+f*cos(t),y+f*sin(t),z+r*(b+uniform(-.15,.16))*tall))
            cols.append(tint(c,uniform(.81,1.13)*(.62+.16*j)))
        rows.append(row)
    rings(rows,c,mat,False,True,cols)
def fir(p,h,col):
    a=V(p)
    h*=.86
    rod(a,a+Z*h*.91,h*.037,'5c5149','wood',.01,5,False)
    for i in range(3):
        z=h*(.13+.186*i);r=h*(.222-.04*i)
        shape=[]
        for k in range(8):
            q=TAU*k/8
            shape.append(a+V((cos(q)*r,sin(q)*r,z+R()*.089*h)))
        rings([shape,[a+V((cos(k*TAU/8)*.007,sin(k*TAU/8)*.007,z+h*(.46+.028*i))) for k in range(8)]],tint(col,.79+i*.115),'leaf')
def grove(center,rad,num,h=.7):
    for i in range(num):
        a=uniform(0,TAU);d=R()**.5
        x,y,z=center
        p=(x+rad[0]*d*cos(a),y+rad[1]*d*sin(a),z+.13*h*(1-d))
        if R()<.29:fir(p,uniform(1.33,2.71)*h,pick(['194546','285b4c','356757','274a48']))
        else:ping(p,uniform(.4,1.08)*h,pick(['396449','5b8a41','678e46','40784c','82aa49','8ca845','326047']),tall=uniform(.78,1.27))
group('Valley / Mirror Lake')
shore=[(72,10.6,8,4.15,2.65),(88,11.6,9.6,4,1.28),(90.2,16.64,4.32,3,1.45),(94.6,13.09,4.5,1.45,1),(100.7,30.2,9.22,3.61,1.25),(118,12.75,15.9,4.5,1.48),(125,39.7,12.6,8.4,3.5),(105,6,10.2,5.7,3.33),(93,30,4,2.35,1.25),(82.1,17.26,1.5,1.8,.49),(76,18.7,1.06,.91,.28),(73,20,.88,.71,.38),(66,17.84,4.2,2.58,1.57),(85,23,1.02,.6,.5)]
def lake(t,s):
    h=n3(t*.16,s*.16,2);w=n3(t*.047,s*.051,-1)
    shorelight=0
    if 51<t<151:
        for a,b,l,r,z in shore:
            if abs(t-a)<l+5 and abs(s-b)<r+5:
                shorelight=max(shorelight,clamp(1.8-(((t-a)/l)**2+((s-b)/r)**2)**.5))
    c=blend('287493','7fc4cf',clamp(.48+h*.35+w*.67))
    return blend(c,'81e3c5',shorelight*.88)
def grid(rows,cols,mat,smooth=True,flip=False):
    n=len(rows[0]);faces=[]
    for i in range(len(rows)-1):
        for j in range(n-1):
            a=i*n+j
            faces.append((a,a+1,a+1+n,a+n) if not flip else (a,a+n,a+1+n,a+1))
    piece([p for row in rows for p in row],faces,'ffffff',mat,smooth,cols)
rows=[];cs=[]
for t in range(-1,182):
    row=[]
    for k in range(-40,71):
        s=k*.86
        row.append(vp(t,s,SEA+n3(t*.21,s*.7)*.065))
        cs.append(lake(t,s))
    rows.append(row)
grid(rows,cs,'water')
for i in range(1360):
    t=uniform(26,149);s=uniform(-10,50);q=vp(t,s,SEA+.067+R()*.024)
    a=uniform(.06,.68);b=uniform(.018,.074)
    poly([q-D*a,q-F*b,q+D*a,q+F*b],pick(['80c6d4','9dd3dc','bfe8ef','d0eee5','70accc']),'foam')
for j,(t,s,l,r,z) in enumerate(shore):
    group('Islands / Shoals '+str(j//4+1))
    with local(vp(t,s,SEA),basis(F,-D,Z)):
        boulder((0,0,z*.67),(l,r),z+2,'aab5aa',.79,n=15)
        boulder((0,0,z*.75),(l*.8,r*.77),z*.79,'759454',.89,n=15,mat='grass')
        if l>2:grove((0,0,z*.75),(l*.69,r*.65),int(l*r*.98),min(z,.86))
        for i in range(int(l*3)):
            a=R()*TAU;k=uniform(.76,1.16)
            x=l*cos(a)*k;y=r*sin(a)*k
            boulder((x,y,uniform(.13,.61)*z),uniform(.36,1.4),z+1,pick(['9ca9a5','c1bfa6','929fa1']),.68,n=6,detail=2)
        for i in range(32):
            a=R()*TAU
            q=V((l*1.14*cos(a),r*1.19*sin(a),.136))
            vec=V((-l*sin(a),r*cos(a),0)).normalized()
            rod(q,q+vec*uniform(.24,1.36),.052,'d6ebe0','foam',.025,5,False)
# A continuous bed of eroded limestone. The meander, the cross section and the
# vertical strata vary independently. Ridges and shore rock overlap underwater.
def fb(x,y,z=0):
    return n3(x,y,z)+.49*n3(2.27*x,2.27*y,z+5)+.24*n3(5.71*x,5.71*y,z-4)+.108*n3(12.42*x,12.42*y,z+17)
def bedrock(x,y,h,c,amount):
    # Lichen colour follows the bands of sediment.
    t=clamp(.44+.62*n3(x*.37+h*.4,y*.51,h*1.12))
    return blend(tint(c,.78+amount*.36),tint('a4b2a1',.81+amount*.28),.37*t)
def outer(s,t):
    # s is +1 on the sunlit right slope.
    w=.178*t+sin(t*.141-1)*1.73+.81*sin(t*.32)
    width=4.31+.023*t+2.22*sin(t*.101+.27)+.84*sin(t*.163)
    if s>0:
        w+=5.8+max(0,28-t)*.29
        width+=max(0,23-t)*.303
    if s<0:width+=max(0,38-t)*.096
    return w+s*width
def ridge(side,t):
    z=-t*.317+2.26*sin(t*.179)+1.78*sin(t*.366)+1.12*n3(t*.31,side*.34,0)
    if side>0:z+=-6.4+1.91*sin(t*.203)
    else:z+=1.11
    if t>83:z=max(-33,z+(t-83)*.017+3.1*sin(t*.11))
    if t<19 and side>0:z-=3.23
    return z
# Narrow, broken vertical ledges. Positive D goes toward the viewer's right.
for side in [-1,1]:
    group('Valley / '+('Limestone ribs' if side==-1 else 'Sunlit bank'))
    vert=[]; cs=[];fs=[];centers=[]
    slices=203
    width=57
    for i in range(slices):
        t=7+i*.70
        z=ridge(side,t)
        shoreS=outer(side,t)
        for j in range(width):
            if j<=13:
                u=j/13
                s=shoreS+side*(u*2.65-2.3)
                h=mix(-34.5,z,u**.91)
            else:
                ds=(j-13)*.814
                s=shoreS+side*(ds+.35)
                h=z+ds*(.251+.173*sin(t*.064))+2.1*sin(ds*.25+sin(t*.16))+.26*ds*n3(t*.042,s*.041,side)
                h-=max(0,ds-21)*.99
            if side>0 and t<14: h-=max(0,13.9-t)**1.8*.86
            if j>35:h-=(j-35)**1.265*.66
            n=fb(t*.176,s*.146,h*.154)
            lean=fb(t*.051+h*.041,s*.056,1.45)
            h+=n*1.22+lean*1.22
            s+=n*.58+lean*1.82+.18*n3(t*3,j,1)
            if j==13:centers.append((t,s,h))
            v=vp(t+.29*n3(i,j),s,h)
            vert.append(v)
            tone=clamp(.45+.33*n+.49*lean+.23*n3(t*.24,s*.15,1))
            if j<=12:
                c=bedrock(t,s,h,'526574',tone)
                if h<SEA+2:c=blend(c,'c1c2aa',.47)
            else:
                c=blend('335e53','9cbf5b',tone)
                if h<SEA+2:c=blend('d0c8a8',c,clamp((h-SEA)*.42))
            cs.append(c)
    for i in range(slices-1):
        for j in range(width-1):
            a=i*width+j
            f=(a,a+1,a+width+1,a+width)
            if side<0:f=f[::-1]
            fs.extend([(f[0],f[1],f[2]),(f[2],f[3],f[0])])
    piece(vert,fs,'788c89','stone',False,cs)
    for i in range(1,slices-2,2):
        for j in range(14,width-3,3):
            q=vert[i*width+j]
            if q.z< -30.2 or j>38 or R()<.25:continue
            if (j+1)%6==0 or R()<.24:
                boulder(q,uniform(.57,1.48),uniform(2,4.8),pick(['506669','637673','89a78c','52714b']),.79,n=7,detail=3)
            if R()<.44:fir(q-Z*.45,uniform(1.33,3.949),pick(['214043','28534b','2f5242']))
            else:ping(q,uniform(.66,1.71),pick(['547b43','7fa748','49753f','588547','3e784a']),tall=uniform(.84,1.13))
    for i in range(2,slices-2,2):
        t,s,h=centers[i]
        if h>SEA-.5:
            if R()<.85:
                q=vp(t,s+side*.28,h+.045)
                with local(q,basis(F,-D,Z)):
                    # piles of leafy scrub along the escarpment
                    boulder((0,0,0),(.88,1.2),1.34,pick(['557b47','719343','759652','5b823f']),.77,n=7,detail=2,mat='grass')
                    grove((0,0,.14),(1.13,.7),int(uniform(3,8)),uniform(.27,.69))
            if R()<.77:
                x=uniform(.46,2.04);y=uniform(.66,1.44)
                with local(vp(t,s-side*.48,h-.28),basis(F,-D,Z)):
                    boulder((0,0,-.24),(x,y),max(2,h+32),pick(['647279','808c87','97a093','99977e']),.74,lean=(.61,.83*side),n=8,detail=6,rough=.31)
            if R()<.74:
                q=vp(t,s-side*2,SEA+uniform(.14,.83))
                boulder(q,uniform(.47,1.818),3.22,pick(['a8b0a7','bfbca7','a1a99d']),.73,n=9,detail=2)
# Sawtooth mountains. Radius/altitude is sampled on concentric irregular rings.
group('Valley / Horns and cirques')
def peak(o,w,height,seed):
    ob=V(o);n=60;layers=33
    # Keep an open outlet between the two ridges visible beyond the arch.
    along=ob.dot(F);right=ob.dot(D)
    if seed>=98 and along>84 and abs(right-24)<54:
        height*=.24+.42*clamp(abs(right-24)/47)
    if seed<98 and along>170 and abs(right-27)<71:height*=.73
    rows=[];cs=[];t0=seed*.341
    for j in range(layers):
        k=j/(layers-1)
        row=[]
        for i in range(n):
            a=i*TAU/n+t0
            step=fb(1.36*cos(a)+seed,1.36*sin(a),.9*k)
            b=fb(4*cos(a)+seed,4*sin(a),j*.32)
            rr=(1-k)**.905*(1+.25*step+.069*b+.087*sin(a*7))+.008
            h=height*(k+.051*b+.12*step*(1-k))-.89
            x=cos(a)*w*rr+sin(2.16*k)*w*.137
            y=sin(a)*w*rr+((seed%3)-1)*k*w*.21
            rib=sin(11*a+seed+1.4*b+.83*k)+.47*sin(23*a+.78*step)
            channel=abs(n3(x*.14+seed,y*.14,h*.046))
            h+=height*(.028*step+.044*abs(rib)-.065*channel)*(1-k**3)
            point=ob+V((x,y,h))
            row.append(point)
            q=point.z+step*11+b*4+5.7*sin(a*5.1)+rib*4-19*channel
            c=blend('344562','8da8ae',clamp(.42+.41*step+.36*b+.19*rib))
            c=blend(c,'faf8ed',clamp((q-4.2)*.238))
            if point.z< -14:c=blend(c,'457778',clamp(-point.z*.022-.31))
            cs.append(c)
        rows.append(row)
    rings(rows,'94aaba','stone',False,True,cs)
for i in range(40):
    t=(i+.53*R())*TAU/40
    dist=uniform(143,217)
    peak(vp(40+cos(t)*dist,sin(t)*dist*.93,-43),uniform(38,75),uniform(44,99),i+1)
# Lake slopes between the nearer valley and the far peaks
for i in range(17):
    t=(i+.46*R())*TAU/17
    dist=uniform(87,132)
    peak(vp(22+cos(t)*dist,sin(t)*dist*.96,-48),uniform(18,44),uniform(34,57),98+i)
# Complete the horizon with a second water surface.
poly([(-378,-378,-31.21),(378,-378,-31.21),(378,378,-31.21),(-378,378,-31.21)],'588dab','water')

random.seed(4019)
# Near pillars frame the view without enclosing the entire deck.
group('Grotto / Slate curtains')
rock=['263044','2b3244','333b52','353e4b','47505b','293247']
for i in range(12):
    x=uniform(-1.1,1.69);y=uniform(2.12,2.89)
    z=uniform(.43,1.48)-x*.254
    boulder((x,y,z),uniform(.65,1.38),33,pick(rock),.72,lean=(-.32,-.15),n=11,detail=7)
for i in range(11):
    x=uniform(4.26,6.23);y=uniform(-1.64,-1.13)
    z=uniform(-1.31,.53)+.26*(x-5)
    boulder((x,y,z),uniform(.73,1.16),34,pick(rock),.71,lean=(.22,.31),n=11,detail=6)
for i in range(22):
    t=uniform(10,31);s=uniform(-7,-3.5)
    q=vp(t,s,uniform(1,10))
    boulder(q,uniform(2,4.12),q.z+35,pick(['526371','435365','68777b']),.74,n=9,detail=6)
    grove(q,(1.9,1.9),9,1.07)
# Thick limestone soffit around the spring. Lip of the rock follows the cascade.
group('Grotto / Hanging springs')
for i in range(13):
    t=uniform(2.9,6.15);s=uniform(-4.8,-2.3)
    z=uniform(8.65,10.4)
    boulder(vp(t,s,z),uniform(1.71,2.31),uniform(2.1,3.46),pick(rock),.87,(.38,-.1),n=12,detail=5)
for i in range(16):
    t=uniform(2.6,5.8);s=uniform(-7,-5.42)
    z=uniform(7.1,12.5)
    boulder(vp(t,s,z),uniform(1.42,2.6),z+35,pick(rock),.75,(.18,-.06),n=11,detail=6)
for i in range(16):
    t=uniform(9.9,12.1);s=uniform(-5.5,-2.48)
    z=uniform(5.98,7.2)
    boulder(vp(t,s,z),uniform(1.65,2.15),z+34,pick(rock),.91,(.38,.52),n=9,detail=6)
for base,w,h in [((4.21,4.18,0),1.48,9),((2.25,3.82,0),.38,8),(vp(13,-1.16,0),3.3,6.1),(vp(22,-2.65,0),1.1,-4.1)]:
    for i in range(13):
        q=V(base)+Z*(h-.06)+D*uniform(-w*.83,w*.65)-F*uniform(.66,1.15)
        boulder(q+Z*uniform(-.28,.34),uniform(.58,1.18),uniform(1.1,1.94),pick(rock),.88,lean=(-.21,.1),n=10,detail=4)
    for i in range(6):
        u=i/6
        boulder(V(base)-F*1.1-D*(u*2.7+.4)+Z*(h-.27+u*.6),uniform(.75,1.47),(h+33) if h<7 else 2.49,pick(rock),.84,(-.23,.1),n=8,detail=5)
    for i in range(38):
        wq=uniform(-.68,.6)*w
        p=V(base)+D*wq+Z*(h-.084*R())
        tube([p-F*1.42+Z*.24,p-F*.51+Z*.18,p+F*.23,p+F*.3-Z*.38],[.11,.083,.077,.023],pick(['b8dbf2','92bddc','daeefa']),'fall',6,3,.59)

# A thin veil at the threshold plus distant whitewater.
def falls(base,width,top,bottom,count,axis=D):
    axis=norm(axis);along=Z.cross(axis)
    for i in range(count):
        off=uniform(-.5,.5)*width
        spread=uniform(.06,.34)*width
        seed=R()*12;depth=uniform(-.31,.31)*width
        c=pick(['b4e1fa','b6dff3','d7f1fa','95c4e9','88c0de'])
        v=[];co=[]
        for j in range(40):
            u=j/39;h=mix(top,bottom,u)
            q=V(base)+Z*h+axis*(off+.032*width*sin(seed+j*.5))+along*(depth+.23*width*u*u+.26*width*exp(-u*11))
            r=spread*(.3+.4*u+.23*n3(seed,u*5))
            v.append([q-axis*r,q+axis*r])
            co.extend([tint(c,.95+R()*.05)]*2)
        grid(v,co,'fall')
    for i in range(140):
        h=uniform(bottom,top)
        q=V(base)+Z*h+axis*uniform(-width*.62,width*.62)+along*uniform(-width*.4,width*.4)
        k=uniform(.00088,.004)*width
        rod(q,q-Z*uniform(.12,1.94),k,tint('c3e7ff',.864+.132*((i*17)%47)/47),'streak',k*.2,4,False)
    for i in range(int(330*width)):
        q=V(base)+Z*uniform(bottom,top)+axis*uniform(-width*.74,width*.74)+along*uniform(-width*.47,width*.36)
        k=uniform(.001,.009)*width
        oval(q,(k,k,k*uniform(.7,1.78)),tint(pick(['caeeff','b5edff','a8d9f1']),.866+.127*((i*7)%53)/53),'streak',n=5,m=3)
group('Falls / Wind veil')
falls((4.21,4.18,0),1.48,9,SEA,11)
falls((2.25,3.82,0),.28,8,SEA,6)
group('Falls / Main cataract')
falls(vp(13,-1.16,0),3.1,6.1,SEA,19)
falls(vp(22,-2.65,0),1.1,-4.1,SEA,9)
for i in range(15):
    q=vp(R()*36,uniform(-4,5),uniform(-26,-9))
    oval(q,(uniform(2,5),uniform(2,5),uniform(1,2)),'d1effb','mist',n=9,m=7)
