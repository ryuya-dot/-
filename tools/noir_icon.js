// ノワールのアイコン（400x400）を生成: node tools/noir_icon.js
const { chromium } = require("playwright");
const path = require("path");
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 400, height: 400 } });
  await p.setContent(`<body style="margin:0;width:400px;height:400px;position:relative;overflow:hidden;
    background:radial-gradient(circle at 50% 35%,#4a3a99,#1a1440 70%)">
    <div style="position:absolute;left:228px;top:52px;width:110px;height:110px;border-radius:50%;box-shadow:-22px 14px 0 0 #e8c77a"></div>
    <div style="position:absolute;color:#e8c77a;font-size:22px;left:70px;top:80px">✦</div>
    <div style="position:absolute;color:#e8c77a;font-size:14px;left:110px;top:140px">✦</div>
    <div style="position:absolute;color:#f29bc4;font-size:16px;left:300px;top:250px">✦</div>
    <div style="position:absolute;left:0;right:0;bottom:70px;text-align:center;font-size:190px;line-height:1">🐈‍⬛</div>
  </body>`);
  await p.screenshot({ path: path.join(__dirname, "..", "threads", "noir-icon.png") });
  await b.close();
})();
