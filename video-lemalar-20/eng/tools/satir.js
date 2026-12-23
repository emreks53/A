// node tools/satir.js t x y0 y1 : bir sütundaki dikey renk değişimini yazar (yatay sert çizgi arar)
const [t,X,Y0,Y1]=process.argv.slice(2).map(Number); process.argv=[process.argv[0],process.argv[1],'none'];
const {renderFrame}=require('../render'); const f=Math.round(t*30), cv=renderFrame(f/30,f), d=cv.getContext('2d').getImageData(X-10,Y0,21,Y1-Y0).data;
let pr=null; const L=[]; for(let y=0;y<Y1-Y0;y++){let s=[0,0,0]; for(let x=0;x<21;x++) for(let c=0;c<3;c++) s[c]+=d[(y*21+x)*4+c]/21; L.push(s);} 
const lum=L.map(s=>0.3*s[0]+0.59*s[1]+0.11*s[2]); const J=[]; for(let y=3;y<lum.length-3;y++){const a=(lum[y-3]+lum[y-2]+lum[y-1])/3,b=(lum[y+1]+lum[y+2]+lum[y+3])/3; J.push([Y0+y,b-a]);}
J.sort((p,q)=>Math.abs(q[1])-Math.abs(p[1])); console.log('en büyük dikey sıçramalar:',J.slice(0,8).map(j=>j[0]+':'+j[1].toFixed(1)).join('  '));
console.log(lum.filter((_,i)=>i%8===0).map(v=>v.toFixed(0)).join(' '));
