const { chromium } = require('playwright');
const fs=require('fs'); const path=require('path');
const dir=require('path').join(__dirname,'..','images');
const fox='data:image/png;base64,'+fs.readFileSync(path.join(dir,'fox.png')).toString('base64');
const base=`<link href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@500;800&display=block" rel="stylesheet">
<style>*{margin:0;box-sizing:border-box}body{width:1280px;height:670px;font-family:'M PLUS Rounded 1c','IPAGothic',sans-serif;background:#FFF6E5;color:#4A2E1A;overflow:hidden;position:relative}
.dots{position:absolute;inset:0;background-image:radial-gradient(#F6D9A8 2.5px,transparent 2.5px);background-size:34px 34px;opacity:.7}
.card{position:absolute;left:60px;top:55px;width:1160px;height:560px;background:#fff;border-radius:40px;box-shadow:0 10px 0 #F0C98A;display:flex;align-items:center;padding:0 70px;gap:50px}
.fox{width:300px;height:300px;flex:none;border-radius:50%;box-shadow:0 0 0 10px #FFE2B8}
.t{flex:1}.kick{display:inline-block;background:#E8772E;color:#fff;font-weight:800;font-size:32px;padding:8px 26px;border-radius:999px;margin-bottom:22px}
h1{font-weight:800;font-size:72px;line-height:1.2;letter-spacing:.01em}h1 em{font-style:normal;color:#E8772E}
.sub{font-weight:500;font-size:34px;margin-top:22px;color:#7A5536}
.tags{margin-top:28px;display:flex;gap:14px}.tags span{border:3px solid #E8772E;color:#E8772E;font-weight:800;font-size:28px;padding:6px 20px;border-radius:14px}
</style><div class=dots></div>`;
// 使い方: node header.js 出力名 "上のラベル" "1行目" "オレンジの2行目" "サブ（<br>で改行可）"
const [,,name,kick,l1,l2,sub]=process.argv;
const pages={[name]:`<div class=card><img class=fox src="${fox}"><div class=t><div class=kick>${kick}</div><h1>${l1}<br><em>${l2}</em></h1><div class=sub>${sub}</div></div></div>`};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:670},deviceScaleFactor:2});
for(const [k,v] of Object.entries(pages)){await p.setContent('<!doctype html><meta charset=utf-8>'+base+v,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
const f=await p.evaluate(()=>document.fonts.check("800 72px 'M PLUS Rounded 1c'"));console.log('saved',path.join(dir,`note_header_${k}.png`),'font',f);
await p.screenshot({path:path.join(dir,`note_header_${k}.png`)});}
await b.close();})();
