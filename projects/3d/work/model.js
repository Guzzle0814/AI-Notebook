const fs=require("fs");let items=[],g,seed=42,R=()=> (seed=seed*16807%2147483647)/2147483647,pick=a=>a[Math.floor(R()*a.length)],pi=Math.PI,S=Math.sin,C=Math.cos
let dark='39202a',beam='61312a',oak='98502e',gold='e4a54d',iron='423342',cream='ffdf97',red='a73236',green='19716a',stone=()=>pick(['776067','897076','685461','967872']),wood=()=>pick(['aa6038','9a5030','b46b40','87452d'])
function b(x,y,z,w,d,h,c,a=0,n=0,t=1){items.push({g,x,y,z,w,d,h,c,a,n,t})}
function k(x,y,z,r,h,c,n=12,t=1){b(x,y,z,2*r,2*r,h,c,0,n,t)}
function bar(x,y,z,X,Y,Z,r,c){let u=X-x,v=Y-y,l=Z-z;items.push({g,x:(x+X)/2,y:(y+Y)/2,z:(z+Z)/2,w:r,d:r,h:Math.hypot(u,v,l),c,a:0,n:0,t:1,u,v,l})}
g='Foundation'
b(0,0,-.39,10.5,8.5,.63,dark);b(0,0,-.48,10.56,8.56,.075,gold)
for(let i=0;i<20;i++){let y=i*.4-3.8,x=-5;while(x<4.99){let w=Math.min(5-x,2+R()*2);if(5-x-w<1)w=5-x;b(x+w/2,y,-.075,w-.018,.387,.15,wood());x+=w}}
for(let s of [-1,1]){b(5.12*s,0,-.1,.24,8.48,.26,beam);b(0,4.12*s,-.1,10,.24,.26,beam)}
g='Timber frame'
for(let j=0;j<2;j++){
let wall=(x,z,w,h,d,c)=>j?b(-5,x,z,d,w,h,c):b(x,4,z,w,d,h,c),m=j?4:5
wall(0,2.1,m*2,4.2,.22,'d39a65')
for(let i=-m;i<m;i++)wall(i+.5,.68,.97,1.36,.32,oak)
for(let z of [.16,1.35,3.99])wall(0,z,m*2,.22,.43,beam)
for(let x of [-m,0,m]){wall(x,2.1,.35,4.32,.46,dark);for(let z of [.35,3.74])wall(x,z,.48,.23,.54,oak)}
for(let x of [-m,m]){let e=x-Math.sign(x)*1.22;j?bar(-4.86,x,2.79,-4.86,e,3.99,.18,beam):bar(x,3.86,2.79,e,3.86,3.99,.18,beam)}
}
g='Moon windows'
for(let y of [-2,2]){
b(-4.81,y,2.56,.16,1.94,2.23,dark);b(-4.7,y,2.56,.08,1.66,1.99,'78dfff')
for(let i=-1;i<=1;i++)b(-4.64,y+i*.42,2.56,.07,.055,2,beam)
for(let z of [2.18,2.94])b(-4.63,y,z,.08,1.7,.07,beam)
b(-4.63,y,1.5,.52,2.13,.14,oak)
for(let s of [-1,1])for(let i=0;i<3;i++)k(-4.51,y+s*(.76+.11*i),2.94,.115,1.48,i==1?'225051':green,7,1.65)
}
g='Hearth'
b(-2.47,3.44,2.15,2.84,.9,4.3,iron)
for(let i=0;i<6;i++)for(let j=0;j<3;j++)b(-3.41+j*.94,3.42,2.33+i*.354,.918,1.02,.335,stone())
b(-2.47,2.92,.95,2.2,.19,1.9,'240f1b')
for(let s of [-1,1])for(let i=0;i<5;i++)b(-2.47+s*1.21,3.1,.21+i*.4,.55,.97,.38,stone())
b(-2.47,2.84,.11,3.29,1.69,.22,stone())
b(-2.47,3,2,3.3,1.22,.24,beam)
for(let i=-3;i<=3;i++)b(-2.47+i*.32,2.74,1.61-i*i*.035,.31,.47,.43,stone(),0)
for(let i=0;i<5;i++)b(-2.47,2.5,.34+i*.048,1.51,.23,.21,beam,i*.63)
for(let i=-4;i<=4;i++){let h=.59-Math.abs(i)*.085+R()*.53;k(-2.47+i*.156,2.54,.38+h/2,.224,h,'ff6a14',7,.02);k(-2.47+i*.135,2.34,.4+h*.29,.15,h*.58,'ffcf43',6,.03)}
for(let s of [-1,1]){bar(-2.47,2.7,2.65,-2.47+s*.68,2.7,3.33,.09,cream);for(let i=1;i<4;i++)bar(-2.47+s*i*.17,2.7,2.65+i*.17,-2.47+s*i*.19,2.7,3.18+i*.13,.066,cream)}
for(let i=0;i<3;i++)b(-2.47,2.65-i*.075,2.84,.87-i*.15,.12,.87-i*.15,[dark,gold,red][i],pi/4)
b(-2.47,2.416,2.87,.12,.09,.44,gold);b(-2.47,2.416,2.87,.38,.09,.12,gold)
function bottle(x,y,z){let c=pick([green,'306244','89334b','317686','ad5027']),r=.076+R()*.038;k(x,y,z+.16,r,.32,c,8);k(x,y,z+.36,r,.08,c,8,.43);k(x,y,z+.46,r*.43,.13,c,8);k(x,y,z+.53,r*.57,.047,gold,8);k(x,y,z+.17,r*1.03,.11,cream,8)}
function mug(x,y,z){k(x,y,z+.14,.124,.28,oak,10);for(let h of [.05,.245])k(x,y,z+h,.13,.036,gold,10);k(x,y,z+.29,.119,.049,cream);b(x+.15,y,z+.15,.11,.06,.13,gold)}
function candle(x,y,z){k(x,y,z+.04,.14,.08,gold);k(x,y,z+.21,.073,.31,cream);k(x,y,z+.45,.056,.18,'ffcf43',7,.04)}
g='Back bar'
b(1.86,3.72,2.06,3.51,.29,2.99,dark)
for(let i=0;i<4;i++){let z=1.02+i*.8;b(1.86,3.45,z,3.63,.67,.115,oak);if(i<3)for(let j=0;j<11;j++)if(R()>.23)bottle(.4+j*.29,3.38,z+.058)}
for(let x of [.12,1.85,3.6])b(x,3.46,2.18,.13,.66,2.63,beam)
g='Counter'
b(1.94,1.5,.62,4.72,1.03,1.24,beam)
for(let i=0;i<15;i++)b(-.25+i*.313,.96,.63,.291,.09,1.18,wood())
for(let z of [.16,1.14])b(1.94,.89,z,4.84,.14,.15,dark)
for(let i=0;i<3;i++)b(1.94,1.05+i*.45,1.32,5.04,.44,.17,wood())
for(let x of [-.24,.84,1.92,3,4.08]){b(x,.88,.64,.12,.14,.9,beam);b(x,.79,.64,.08,.05,.08,gold)}
for(let x of [.35,1.48,2.61])mug(x,1.13,1.41)
bottle(3.75,1.34,1.41);bottle(3.45,1.57,1.41);candle(-.23,1.48,1.41)

function stool(x,y,h){for(let i=0;i<4;i++){let a=i*pi/2+.78;bar(x+.29*C(a),y+.29*S(a),0,x+.2*C(a),y+.2*S(a),h,.088,beam)}
k(x,y,h-.12,.36,.12,oak);k(x,y,h-.02,.34,.1,red)}
g='Bar stools'
for(let i=0;i<4;i++)stool(.16+i*1.14,.27,.87)
g='Woven rug'
for(let i=0;i<5;i++)b(-1.99,-1.42,.012+i*.008,4.97-i*.19,4.21-i*.19,.015,[red,gold,red,'752439',red][i])
for(let i=-7;i<=7;i++)for(let s of [-1,1])b(-2+i*.266,-1.42+s*1.53,.06,.126,.126,.016,gold,.785)
for(let [x,y,r] of [[-2.26,-1.19,1.07],[1.55,-2.08,.84]]){
g='Supper '+x
k(x,y,.52,.21,.89,beam,8);k(x,y,.15,.54,.17,oak);k(x,y,.92,r,.14,beam,16);k(x,y,1.02,r,.094,wood(),16)
for(let a of [.38,2.93,4.37]){stool(x+(r+.41)*C(a),y+(r+.41)*S(a),.58);mug(x+r*.68*C(a),y+r*.68*S(a),1.07)}
candle(x,y,1.07);bottle(x-.28,y+.29,1.07)
k(x+.31,y+.28,1.1,.243,.06,cream);k(x+.31,y+.28,1.17,.175,.109,gold,6,.66)}
for(let [x,y] of [[4.23,2.91],[-4.18,.91],[4.16,-2.96],[4.22,-1.73]]){
g='Cask '+y
k(x,y,.31,.454,.62,wood(),14,1.16);k(x,y,.93,.527,.62,oak,14,.86)
for(let z of [.1,.42,.83,1.14])k(x,y,z,.49+.035*S(z*2.5),.087,iron,14)
k(x,y,1.24,.41,.035,beam);bottle(x,y,1.26)}
g='Hanging rail'
b(1.74,1.43,4.04,4.44,.19,.18,beam)
for(let x of [-.23,3.71]){b(x,2.62,4.04,.17,2.55,.18,beam);b(x,1.43,4.04,.22,.26,.22,gold)}
b(-4.66,0,4.04,.78,.18,.18,beam)
for(let [x,y] of [[-.23,1.43],[3.71,1.43],[-4.38,0]]){
g='Pendant '+x
k(x,y,3.66,.024,1.05,iron);k(x,y,2.93,.215,.51,'ffcf43',6)
for(let z of [2.65,3.22])k(x,y,z,.269,.092,iron,6)
k(x,y,3.36,.29,.21,oak,6,.2)
for(let i=0;i<6;i++)k(x+.216*C(i*pi/3),y+.216*S(i*pi/3),2.93,.022,.53,iron,5)}
fs.writeFileSync('outputs/EmberInn/Assets/Editor/Inn.json',JSON.stringify({items}))

