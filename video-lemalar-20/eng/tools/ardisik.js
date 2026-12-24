// node tools/ardisik.js OUT.png ölçek sütun ilkKare sonKare [adım] : ardışık kareleri yan yana dizer (hareket denetimi)
const [OUT,SC,COL,A,B,ST]=process.argv.slice(2).map((v,i)=>i?+v:v); process.argv=[process.argv[0],process.argv[1],'none'];
const C=require('../core'),{renderFrame}=require('../render'),fs=require('fs'); const F=[]; for(let f=A;f<=B;f+=ST||1)F.push(f);
const w=Math.round(1080*SC),h=Math.round(1920*SC),c=C.createCanvas(COL*(w+4),Math.ceil(F.length/COL)*(h+4)),x=c.getContext('2d'); x.fillStyle='#fff'; x.fillRect(0,0,c.width,c.height); x.imageSmoothingQuality='high';
F.forEach((f,i)=>x.drawImage(renderFrame(f/30,f),(i%COL)*(w+4),Math.floor(i/COL)*(h+4),w,h)); fs.writeFileSync(OUT,c.toBuffer('image/png')); console.log(F.length+' kare');
