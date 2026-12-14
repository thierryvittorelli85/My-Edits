// Renders Variante A slides (1080x1350) and a before/after overview.
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const S = '/tmp/claude-0/s/481965081092/scratchpad';
const OUT = process.argv[2];
const UP = '/root/.claude/uploads/ed909d64-e382-5239-abb5-4285ee98be67';
const du = (f, mime) => `data:${mime};base64,${fs.readFileSync(f).toString('base64')}`;
const fontsCss = fs.readFileSync(`${S}/fonts/fonts.css`, 'utf8')
  .replace(/url\('([^']+)'\)/g, (_, f) => `url('${du(`${S}/fonts/${f}`,'font/ttf')}')`);

const css = `
${fontsCss}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;background:#05070c;color:#fbf5e6;font-family:'DM Sans';overflow:hidden;position:relative}
.kicker{position:absolute;left:83px;top:84px;font-weight:700;font-size:25px;letter-spacing:.34em;color:#f5c76f}
.h{font-weight:700;color:#fbf5e6;letter-spacing:-.025em;line-height:1.04}
.g{font-family:'Newsreader';font-style:italic;font-weight:400;color:#f5c76f;letter-spacing:-.01em}
.p{font-size:40px;line-height:1.38;color:#fbf5e6}
.foot{position:absolute;left:83px;top:1190px}
.foot i{display:block;width:77px;height:4px;background:#f5c76f;margin-bottom:24px}
.foot span{font-size:26px;letter-spacing:.2em;color:#fbf5e6}
.ph{color:#f5c76f;border:2px dashed #f5c76f;border-radius:8px;padding:0 .18em;white-space:nowrap;font-weight:inherit}
.chk{text-decoration:underline dashed rgba(245,199,111,.65) 1.5px;text-underline-offset:9px}
.safe{position:absolute;right:0;top:0;width:220px;height:160px}
.cta{font-size:34px;font-weight:500}
.photo-ph{position:absolute;border:3px dashed #f5c76f;border-radius:6px;background:
  radial-gradient(ellipse at 50% 38%, #1b1f29 0 18%, transparent 18.5%),
  radial-gradient(ellipse at 50% 100%, #1b1f29 0 42%, transparent 42.5%), #0d1119;
  display:flex;flex-direction:column;justify-content:flex-end;padding:26px}
.photo-ph b{font-size:22px;letter-spacing:.18em;color:#f5c76f}
.photo-ph small{font-size:22px;color:#c9c2b2;margin-top:8px;line-height:1.35}
`;
const foot = n => `<div class="foot"><i></i><span>0${n}&nbsp;&nbsp;/&nbsp;&nbsp;05</span></div>`;
const kicker = `<div class="kicker">DAVID&nbsp;/&nbsp;KONE &amp; PARTNER</div>`;
const img = f => du(`${S}/crops/${f}`,'image/png');

const slides = [
// 1 – Hook: Pain Point statt Ausstiegsnarrativ; echtes Porträt statt Studio-Look
`${kicker}
<div class="photo-ph" style="left:560px;top:430px;width:437px;height:720px">
  <b>ECHTES FOTO VON DAVID</b>
  <small>Alltagskleidung, kein Smoking<br>natürliches Licht<br>Blick zur Kamera<br>Kopf nicht oben rechts</small>
</div>
<div style="position:absolute;left:83px;top:205px;width:920px">
  <div class="h" style="font-size:98px">Ich verdiente gut.</div>
  <div class="g" style="font-size:74px;line-height:1.08;margin-top:34px;width:470px">Und trotzdem blieb am Monats&shy;ende wenig übrig.</div>
</div>
<div class="p" style="position:absolute;left:83px;top:880px;width:440px;font-size:34px;line-height:1.35;color:#c9c2b2">Wie ich angefangen habe, über Geld zu reden.</div>
<div class="cta" style="position:absolute;left:83px;top:1050px">Meine Geschichte&nbsp;&nbsp;→</div>
${foot(1)}`,

// 2 – Kinderfoto groß, Skyline-Stockbild entfällt, Brücke zum Paar-Thema
`${kicker}
<div style="position:absolute;left:83px;top:205px">
  <div class="h" style="font-size:84px">Geboren in Aachen.</div>
  <div class="g" style="font-size:70px;margin-top:6px">Groß geworden in Frankfurt.</div>
</div>
<div style="position:absolute;left:83px;top:440px;width:914px;height:470px;background:url('${img('child_up.png')}') center 42%/cover"></div>
<div class="p" style="position:absolute;left:83px;top:950px;width:914px;font-size:38px">Für die Liebe bin ich nach NRW gezogen. Heute sind wir verheiratet <span class="chk">und fragen uns gemeinsam: Wie sparen wir für unsere Zukunft?</span></div>
${foot(2)}`,

// 3 – Finanzamt erklärt statt nur genannt; Foto größer, einheitlicher Zeilenabstand
`${kicker}
<div class="h" style="position:absolute;left:83px;top:205px;font-size:72px;width:930px"><span class="ph">[X]</span> Jahre Finanzamt.<br>Dann Personalberatung.</div>
<div style="position:absolute;left:83px;top:420px;width:400px;height:468px;background:url('${img('desk_up.png')}') center/cover"></div>
<div class="p" style="position:absolute;left:520px;top:412px;width:480px;font-size:34px">Im Finanzamt war ich <span class="ph">[FUNKTION]</span>. Dort habe ich gelernt: <span class="ph">[ERKENNTNIS]</span>.<br><br>In der Personal&shy;beratung habe ich Menschen geholfen, beruflich neu anzufangen.</div>
<div class="g chk" style="position:absolute;left:83px;top:945px;width:914px;font-size:54px;line-height:1.2">Beide Jobs drehten sich um Geld und Entscheidungen. Nur nie um meine eigenen.</div>
${foot(3)}`,

// 4 – Transparenz: Tätigkeit + Vergütung offen, Kundenzitat bleibt Kern
`${kicker}
<div class="h" style="position:absolute;left:83px;top:205px;font-size:80px;width:930px">Heute bin ich neben&shy;beruflich <span class="ph">[TÄTIGKEIT]</span>.</div>
<div class="p" style="position:absolute;left:83px;top:500px;width:900px;font-size:38px">Bezahlt werde ich <span class="ph">[VERGÜTUNGSMODELL]</span>. Das sage ich lieber gleich, als dass du es später herausfindest.</div>
<div class="g" style="position:absolute;left:83px;top:740px;width:914px;font-size:60px;line-height:1.14">„Ich verdiene doch gut. Warum bleibt am Monatsende so wenig übrig?“</div>
<div class="p" style="position:absolute;left:83px;top:1010px;width:900px;font-size:32px;color:#c9c2b2">Über genau solche Fragen möchte ich offener reden.</div>
${foot(4)}`,

// 5 – A/B/C nur mit Kundenfragen, CTA mit Zweck
`${kicker}
<div style="position:absolute;left:83px;top:205px">
  <div class="h" style="font-size:84px">Worüber möchtest</div>
  <div class="g" style="font-size:84px;margin-top:-4px">du reden?</div>
</div>
<div class="p" style="position:absolute;left:83px;top:440px;width:900px;font-size:38px">Hier teile ich, was ich über Geld lerne. Ohne Fachchinesisch.</div>
<div style="position:absolute;left:83px;top:590px;width:910px">
  ${[['A','Wo bleibt mein Geld am Monatsende?'],['B','Wie sparen wir für ein gemeinsames Ziel?'],['C','Welche Verträge brauche ich wirklich?']].map(([l,t])=>`
  <div style="display:flex;align-items:center;border-top:1.5px solid #3a3426;height:118px">
    <span class="g" style="font-size:58px;width:96px">${l}</span><span style="font-size:35px">${t}</span></div>`).join('')}
  <div style="border-top:1.5px solid #3a3426"></div>
</div>
<div style="position:absolute;left:83px;top:1000px;font-size:40px;font-weight:700;color:#f5c76f">Schreib A, B oder C in die Kommentare.</div>
<div style="position:absolute;left:83px;top:1062px;font-size:28px;color:#c9c2b2">Zum meistgewählten Thema kommt der nächste Beitrag.</div>
${foot(5)}`,
];

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  for (let i = 0; i < slides.length; i++) {
    await p.setContent(`<!DOCTYPE html><html><head><style>${css}</style></head><body>${slides[i]}</body></html>`, { waitUntil: 'load' });
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(OUT, `variante-a-slide-0${i + 1}.png`) });
  }
  // before/after overview
  const orig = ['bd4dafac', '8115d5f1', '853a8e39', 'c2c224df', '206f736e'].map(id => du(`${UP}/${id}-image.jpg`,'image/jpeg'));
  const cells = (arr, label) => `<div class="row"><div class="lab">${label}</div>${arr.map(s => `<img src="${s}">`).join('')}</div>`;
  const neu = [1,2,3,4,5].map(n => du(path.join(OUT, `variante-a-slide-0${n}.png`),'image/png'));
  await p.setViewportSize({ width: 2140, height: 1080 });
  await p.setContent(`<!DOCTYPE html><html><head><style>${fontsCss.replace(/url\('([^']+)'\)/g,(m)=>m)}
    body{margin:0;background:#e9e6df;font-family:'DM Sans';padding:30px}
    .row{display:flex;gap:16px;align-items:center;margin-bottom:26px}
    .lab{width:120px;font-weight:700;font-size:26px;color:#222}
    img{width:384px;height:480px;border-radius:6px;box-shadow:0 2px 10px rgba(0,0,0,.25)}</style></head>
    <body>${cells(orig,'Vorher')}${cells(neu,'Nachher')}</body></html>`, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(OUT, 'vorher-nachher.png'), fullPage: true });
  await b.close();
})();
