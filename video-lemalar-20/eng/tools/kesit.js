// node tools/kesit.js OUT.png hücreGenişlik sütun "t:x:y:w:h" ... : tam kareden kırpıp hücreye büyütür (denetim için)
const OUT=process.argv[2], CW=+process.argv[3], cols=+process.argv[4], jobs=process.argv.slice(5).map(s=>s.split(':').map(Number));
process.argv=[process.argv[0],process.argv[1],'none']; const C=require('../core'), {renderFrame}=require('../render'), fs=require('fs');
const CH=Math.round(CW*Math.max(...jobs.map(j=>j[4]/j[3]))), rows=Math.ceil(jobs.length/cols), c=C.createCanvas(cols*(CW+6),rows*(CH+30)), x=c.getContext('2d'); x.fillStyle='#fff'; x.fillRect(0,0,c.width,c.height); x.imageSmoothingQuality='high';
jobs.map((j,i)=>[j,i]).sort((a,b)=>a[0][0]-b[0][0]).forEach(([[t,sx,sy,w,h],i])=>{ const f=Math.round(t*30), cv=renderFrame(f/30,f), X=(i%cols)*(CW+6), Y=Math.floor(i/cols)*(CH+30); x.drawImage(cv,sx,sy,w,h,X,Y,CW,Math.round(CW*h/w)); x.fillStyle='#111'; x.font='20px sans-serif'; x.fillText(t.toFixed(2),X+6,Y+Math.round(CW*h/w)+22); });
fs.writeFileSync(OUT,c.toBuffer('image/png'));
