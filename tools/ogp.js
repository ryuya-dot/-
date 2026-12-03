// OGP画像（1200x630）を生成: node tools/ogp.js
const { chromium } = require("playwright");
const path = require("path");
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.setContent(`<body style="margin:0;width:1200px;height:630px;display:flex;flex-direction:column;align-items:center;justify-content:center;
    background:radial-gradient(900px 500px at 50% 0,#3a2d7a,#14112b);color:#ece8ff;font-family:'Noto Sans CJK JP','Noto Sans JP',sans-serif">
    <div style="font-size:120px">🔮</div>
    <div style="font-size:72px;font-weight:700;color:#e8c77a;letter-spacing:.08em">星読みの小部屋</div>
    <div style="font-size:36px;margin-top:20px">12星座ランキング・タロット・数秘術｜無料占い</div></body>`);
  await p.screenshot({ path: path.join(__dirname, "..", "assets", "ogp.png") });
  await b.close();
})();
