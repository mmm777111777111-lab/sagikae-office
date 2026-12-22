// node render.js <출력폴더> [초,초,...]  (초를 주면 그 장면만, 없으면 본편 722프레임 전체)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const out=process.argv[2],N=722,ts=process.argv[3]?process.argv[3].split(',').map(Number):[...Array(N).keys()].map(i=>i/30);
fs.mkdirSync(out,{recursive:true});const J=4;const b=await chromium.launch({args:['--allow-file-access-from-files']});let k=0;
await Promise.all([...Array(J)].map(async()=>{const p=await b.newPage();p.on('pageerror',e=>{console.error(e.message);process.exit(1)});await p.goto('file://'+path.join(__dirname,'scene.html'));await p.evaluate(()=>ready);
while(k<ts.length){const i=k++;fs.writeFileSync(path.join(out,String(i).padStart(4,'0')+'.jpg'),Buffer.from(await p.evaluate(t=>frame(t),ts[i]),'base64'))}}));await b.close()})();
