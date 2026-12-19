const fs=require('fs'),{items}=require('../outputs/EmberInn/Assets/Editor/Inn.json')
let obj='mtllib EmberInn.mtl\n',mtl='',idx=1,colors=new Set()
for(let [i,s] of items.entries()){
let {x,y,z,w,d,h,a,n,t,u,v,l,c,g}=s
let pts=[],faces=[]
if(!n){n=4;for(let j of [-1,1])for(let [p,q] of [[-1,-1],[1,-1],[1,1],[-1,1]])pts.push([p*w/2,q*d/2,j*h/2])}
else for(let j of [-1,1])for(let m=0;m<n;m++){let r=(j>0?t:1)/2,A=2*Math.PI*m/n;pts.push([w*r*Math.cos(A),d*r*Math.sin(A),j*h/2])}
let ring=Array.from({length:n},(_,i)=>i)
faces.push([...ring].reverse(),ring.map(j=>j+n))
for(let j of ring){let k=(j+1)%n;faces.push([j,k,k+n,j+n])}
obj+='o '+g.replaceAll(' ','_')+'__'+i+'\nusemtl M'+c+'\n'
for(let [p,q,r] of pts){
let X=p*Math.cos(a)-q*Math.sin(a),Y=p*Math.sin(a)+q*Math.cos(a),Z=r
if(u!==undefined){let U=u/h,V=v/h,L=l/h,D=(U*p+V*q)/(1+L);X=p+U*(r-D);Y=q+V*(r-D);Z=L*r-U*p-V*q}
obj+='v '+[X+x,Y+y,Z+z].map(j=>j.toFixed(6)).join(' ')+'\n'}
for(let f of faces)obj+='f '+f.map(j=>j+idx).join(' ')+'\n'
idx+=pts.length;colors.add(c)}
for(let c of colors){let rgb=c.match(/../g).map(v=>(parseInt(v,16)/255)**2.2).join(' ');mtl+='newmtl M'+c+'\nKd '+rgb+'\nNs 8\nKs 0.05 0.05 0.05\n\n'}
fs.writeFileSync('outputs/EmberInn.obj',obj);fs.writeFileSync('outputs/EmberInn.mtl',mtl)
console.log(items.length,idx-1,colors.size)
