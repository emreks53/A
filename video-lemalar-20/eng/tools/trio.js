// node tools/trio.js OUT.png ölçek sütun t1 t2 ... : tam kareleri yan yana dizer (mana dahil); ör. 0.5 3 ile üç kare
const OUT=process.argv[2], sc=parseFloat(process.argv[3]), cols=parseInt(process.argv[4]); const ts=process.argv.slice(5).map(Number);
process.argv=[process.argv[0],process.argv[1],'none'];
const P='/home/user/W/eng/';
const C=require(P+'core.js'); const {renderFrame}=require(P+'render.js'); const fs=require('fs');
const w=Math.round(1080*sc),h=Math.round(1920*sc),rows=Math.ceil(ts.length/cols);
const c=C.createCanvas(cols*w+(cols-1)*8,rows*h+(rows-1)*8),x=c.getContext('2d'); x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height); x.imageSmoothingQuality='high';
ts.forEach((t,i)=>{const cv=renderFrame(t,Math.round(t*30)); x.drawImage(cv,(i%cols)*(w+8),Math.floor(i/cols)*(h+8),w,h);});
fs.writeFileSync(OUT,c.toBuffer('image/png'));
