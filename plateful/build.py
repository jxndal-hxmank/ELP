"""Plateful static site generator. Usage: python build.py [--serve]
Writes a multipage site to ./site (pure standard library)."""
import html, pathlib, sys, http.server, functools

OUT = pathlib.Path(__file__).parent / "site"

# ---------- icons (24x24 stroke paths) ----------
IC = {
 "utensils": "M3 2v7a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V2M7 2v20M21 15V2a5 5 0 0 0-5 5v6a2 2 0 0 0 2 2h3zm0 0v7",
 "carrot": "M3.5 20.5L14 10l4 4zM15 9c0-3 1-5 3-6M16 10c3 0 5-1 6-3M14 8c-1-2-1-4 0-6",
 "sprout": "M7 20h10M12 20v-8M12 12c0-4 3-6 7-6 0 4-3 6-7 6zM12 14c0-3-2-5-6-5 0 3 2 5 6 5z",
 "pin": "M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0zM12 7a3 3 0 1 0 0 6 3 3 0 0 0 0-6z",
 "heart": "M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7z",
 "bread": "M6 9a4 4 0 1 1 3-6.5h6A4 4 0 1 1 18 9v11a1 1 0 0 1-1 1H7a1 1 0 0 1-1-1z",
 "phone": "M7 2h10a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zM12 18h.01",
 "cloud": "M12 2v2M4.9 4.9l1.4 1.4M20 12h2M19.1 4.9l-1.4 1.4M15.9 12.7a4 4 0 0 0-5.9-4.2M13 22H7a5 5 0 1 1 4.9-6H13a3 3 0 0 1 0 6z",
 "leaf": "M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.5 19 2c1 2 2 4.2 2 8 0 5.500-4.800 10-10 10zM2 21c0-3 1.900-5.400 5.100-6C9.500 14.500 12 13 13 12",
 "drop": "M12 22a7 7 0 0 0 7-7c0-2-1-3.900-3-5.500S12.500 5.500 12 3c-.5 2.500-2 4.900-4 6.500C6 11.100 5 13 5 15a7 7 0 0 0 7 7z",
 "apple": "M12 21c1.500 0 2.800 1 4 1 3 0 6-8 6-12.200A4.900 4.900 0 0 0 17 5c-2.200 0-4 1.400-5 2-1-.6-2.800-2-5-2a4.900 4.900 0 0 0-5 4.800C2 14 5 22 8 22c1.300 0 2.500-1 4-1zM10 2c1 .5 2 2 2 5",
 "cycle": "M21 12a9 9 0 0 0-15-6.700L3 8M3 3v5h5M3 12a9 9 0 0 0 15 6.700L21 16M16 16h5v5",
 "tractor": "M3 13V6h8l2 7h4l2 3M13 13H3M7 13v0M3 17a4 4 0 1 0 8 0 4 4 0 0 0-8 0zM15 19a2 2 0 1 0 4 0 2 2 0 0 0-4 0z",
 "mega": "M3 11l18-5v12L3 14zM11.600 16.800a3 3 0 1 1-5.800-1.600",
 "search": "M11 3a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM21 21l-4.300-4.300",
 "laptop": "M20 16V7a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v9M2 20h20M4 16h16",
 "chat": "M7.900 20A9 9 0 1 0 4 16.100L2 22z",
 "pulse": "M3 12h4l2-6 4 12 2-6h6",
 "baby": "M9 12h.01M15 12h.01M10 16c.5.3 1.200.5 2 .5s1.500-.2 2-.5M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z",
}
def icon(n, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{IC[n]}"/></svg>'
def chip(n, color):
    return f'<span class="chip {color}">{icon(n)}</span>'

NAV = [("index.html","Home"),("approach.html","Approach"),("food-map.html","Food map"),
       ("farmer-corner.html","Farmer Corner"),("eat-well.html","Eat well"),
       ("impact.html","Impact"),("get-involved.html","Get involved")]

RING = '''<svg class="ring" viewBox="0 0 240 240" role="img" aria-label="Plateful ring logo reading Zero">
<circle cx="120" cy="120" r="110" fill="none" stroke="#D99A1E" stroke-width="14" class="r0"/>
<circle cx="120" cy="120" r="72" fill="none" stroke="#B8552F" stroke-width="34" stroke-dasharray="150 303" transform="rotate(100 120 120)" class="r1"/>
<circle cx="120" cy="120" r="72" fill="none" stroke="#8FA860" stroke-width="34" stroke-dasharray="130 323" transform="rotate(-80 120 120)" class="r2"/>
<circle cx="120" cy="120" r="72" fill="none" stroke="#4A6B2F" stroke-width="34" stroke-dasharray="170 283" transform="rotate(20 120 120)" class="r3"/>
<circle cx="120" cy="120" r="40" fill="#F3EDE2"/><text x="120" y="127" text-anchor="middle" font-family="Cambria,Georgia,serif" font-weight="700" font-size="22" fill="#2F4420">Zero</text></svg>'''

def page(fname, title, body, desc):
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h==fname else ""}>{t}</a>' for h,t in NAV)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} · Plateful</title>
<meta name="description" content="{html.escape(desc)}"><link rel="stylesheet" href="style.css"></head><body>
<header class="top"><a class="brand" href="index.html"><span class="dot"></span>Plateful</a>
<button class="menu" aria-label="Menu" aria-expanded="false">Menu</button><nav>{nav}</nav></header>
<main>{body}</main>
<footer><div class="wrap"><strong>Plateful</strong> · SDG 2 Zero Hunger<span>A student project. Figures are approximate, from UN FAO SOFI reports.</span></div></footer>
<script src="app.js"></script></body></html>'''

def head(t, sub):
    return f'<section class="phead"><div class="wrap"><h1>{t}</h1><p>{sub}</p></div></section>'

# ---------- pages ----------
def home():
    stats = [("g","~733 M","people went hungry in 2023, about 1 in 11"),("y","1/3","of all food produced is lost or wasted"),("t","2.8 B","people cannot afford a healthy diet")]
    ways = [("utensils","g","End hunger","Get food to people through school meals, food banks, emergency relief and fairer markets.","food-map.html","See the food map"),
            ("carrot","t","Improve nutrition","Hungry is not the same as nourished. Healthy, diverse diets for mothers and young children.","eat-well.html","Read eating tips"),
            ("sprout","y","Farm sustainably","Better seeds, soil care and water saving, shared by SMS and voice on any phone.","farmer-corner.html","Open Farmer Corner")]
    return f'''<section class="hero"><div class="wrap two"><div><h1>Plateful: enough food, for everyone, for good</h1>
<p>A student project for UN Sustainable Development Goal 2, Zero Hunger. We connect surplus food to people who need it and help small farmers grow more with less.</p>
<p class="btns"><a class="btn y" href="food-map.html">Explore the food map</a><a class="btn ghost" href="approach.html">How it works</a></p></div>{RING}</div></section>
<section class="wrap sec"><h2>Hunger is a reach problem</h2><p class="lead">Food exists. The gap is getting it to people.</p>
<div class="stats">{"".join(f'<div class="stat {c}"><b>{n}</b><span>{t}</span></div>' for c,n,t in stats)}</div>
<p class="note">Figures are approximate, from UN FAO SOFI reports.</p></section>
<section class="band"><div class="wrap sec"><h2>One problem, three ways in</h2><div class="grid3">
{"".join(f'<article class="card">{chip(i,c)}<h3>{t}</h3><p>{d}</p><a class="more" href="{h}">{l}</a></article>' for i,c,t,d,h,l in ways)}</div></div></section>
<section class="end"><div class="wrap"><h2>Hunger is not inevitable. It is a problem we can solve.</h2><a class="btn y" href="get-involved.html">Pick one small action</a></div></section>'''

def approach():
    steps = [("Build","A mobile and SMS platform with a simple database of food supply and demand."),
             ("Pilot","Start in one district with farmers, schools and food banks. Measure meals and waste."),
             ("Scale","Grow region by region with government, NGO and local business partners.")]
    return head("How we make it work","Build the platform, pilot in one district, then scale region by region.") + f'''
<section class="wrap sec"><ol class="steps">{"".join(f'<li><span class="num">{i}</span><h3>{t}</h3><p>{d}</p></li>' for i,(t,d) in enumerate(steps,1))}</ol>
<div class="callout"><h3>Community-led and circular</h3><p>Local people run the system, and food waste becomes compost for the next harvest.</p></div></section>'''

def foodmap():
    return head("Food map: surplus meets need","Listings from farms, shops and homes appear on a local map you can filter by source. These are sample listings for the demo.") + '''
<section class="wrap sec mapgrid"><div>
<div class="filters" role="group" aria-label="Filter by source"><button class="f on" data-f="all">All</button>
<button class="f" data-f="farm"><i class="k g"></i>Farm</button><button class="f" data-f="shop"><i class="k y"></i>Shop</button><button class="f" data-f="home"><i class="k t"></i>Home</button></div>
<div class="map" id="map"><svg viewBox="0 0 400 300" preserveAspectRatio="none" aria-hidden="true"><path d="M0 70 L400 140" stroke="#fff" stroke-width="7"/><path d="M130 0 L230 300" stroke="#fff" stroke-width="7"/><path d="M0 230 L400 200" stroke="#fff" stroke-width="4"/></svg></div>
<p class="note" id="mapnote">Select a pin or a listing to see details.</p></div>
<div><ul class="list" id="list"></ul>
<form class="box" id="post"><h3>Post what you can share</h3>
<label>Food<input name="food" required placeholder="e.g. 5 kg spinach"></label>
<label>Source<select name="src"><option value="farm">Farm</option><option value="shop">Shop</option><option value="home">Home</option></select></label>
<label>Pickup window<input name="when" required placeholder="e.g. Today 5 to 7 pm"></label>
<button class="btn g" type="submit">Add to map</button></form></div></section>'''

def farmer():
    tips = [("Weather","cloud","g","Check the forecast before sowing. Wait if heavy rain is due."),
            ("Crop choice","sprout","y","Pair a cereal with a pulse. Pulses add nitrogen to the soil."),
            ("Soil health","leaf","t","Add compost each season and keep soil covered with mulch."),
            ("Saving water","drop","g","Water early or late, at the roots, and mulch around plants.")]
    return head("Farmer Corner: advice on any basic phone","By SMS or voice call, in English, Hindi or a local language. No smartphone needed.") + f'''
<section class="wrap sec"><div class="grid2">{"".join(f'<article class="card">{chip(i,c)}<h3>{t}</h3><p>{d}</p></article>' for t,i,c,d in tips)}</div>
<div class="sms"><div><h2>Try it as an SMS</h2><p>Pick a topic and a language to see the message a farmer would receive. In the pilot, tips are sent as short SMS or voice messages.</p>
<div class="filters" id="topics">{"".join(f'<button class="f{" on" if n==0 else ""}" data-t="{n}">{t[0]}</button>' for n,t in enumerate(tips))}</div>
<div class="filters" id="langs"><button class="f on" data-l="en">English</button><button class="f" data-l="hi">हिन्दी</button></div></div>
<div class="phone"><div class="bubble" id="bubble"></div></div></div></section>'''

def eat():
    cards = [("pulse","g","Mothers","Pulses, greens and a little fat or egg. Iron-rich foods and clean water support mother and baby."),
             ("baby","y","Young children","Breastfeed for six months, then add soft, varied foods in small, frequent meals."),
             ("apple","t","Balanced plate","Half vegetables and fruit, a quarter grain, a quarter protein such as lentils, eggs or fish.")]
    meals = [("Lentil and vegetable khichdi","Rice and lentils cooked together with seasonal vegetables."),
             ("Millet porridge","Millet cooked soft, easy for young children."),
             ("Chickpea and greens","Chickpeas simmered with leafy greens.")]
    plate = '''<svg class="plate" viewBox="-100 -100 200 200" role="img" aria-label="Plate: half vegetables and fruit, quarter grain, quarter protein"><circle r="96" fill="#F3EDE2" stroke="#E6DFCA" stroke-width="4"/>
<path d="M0 0 L0 -84 A84 84 0 0 0 0 84Z" fill="#4A6B2F"/><path d="M0 0 L0 84 A84 84 0 0 0 -84 0Z" fill="#D99A1E" opacity="0"/>
<path d="M0 0 L0 -84 A84 84 0 0 1 84 0Z" fill="#D99A1E"/><path d="M0 0 L84 0 A84 84 0 0 1 0 84Z" fill="#B8552F"/>
<g font-family="Cambria,serif" font-size="11" fill="#fff" text-anchor="middle"><text x="-38" y="-2">Vegetables</text><text x="-38" y="12">and fruit</text><text x="40" y="-34">Grain</text><text x="40" y="44">Protein</text></g></svg>'''
    return head("Eat well, not just enough","General guidance only. For health concerns, speak to a local health worker.") + f'''
<section class="wrap sec"><div class="grid3">{"".join(f'<article class="card">{chip(i,c)}<h3>{t}</h3><p>{d}</p></article>' for i,c,t,d in cards)}</div>
<div class="two plategrid">{plate}<div><h2>Low-cost meal ideas</h2><div class="acc">{"".join(f'<details><summary>{t}</summary><p>{d}</p></details>' for t,d in meals)}</div></div></div></section>'''

def impact():
    g = [("50,000","meals delivered",63,"g"),("12","tonnes of food waste prevented",45,"y"),("800","farmers reached",38,"t")]
    return head("Pilot goals for one district","Goals and sample progress. Real results will replace these as the pilot runs.") + f'''
<section class="wrap sec">{"".join(f'<div class="goal"><b>{n}</b><div><span>{l}</span><div class="bar"><i class="{c}" data-w="{w}"></i></div></div></div>' for n,l,w,c in g)}
<p class="note">These are goals, not results. We measure success in meals delivered, food waste cut and farmer yields improved.</p></section>'''

def involved():
    acts = [("bread","g","Share a meal","Post surplus food from your farm, shop or kitchen."),("cycle","y","Waste less","Plan meals, store food well and compost scraps."),
            ("tractor","t","Support local farmers","Buy local and seasonal so farms keep going."),("mega","g","Speak up","Tell friends and leaders that zero hunger is within reach.")]
    team = [("search","g","Research lead","Palakh and Pranavi","Gather data and keep the problem grounded in facts."),
            ("laptop","t","Solution & tech lead","Vignesh","Designs and builds the platform and technical plan."),
            ("chat","y","Communication lead","Himank","Shapes the story, slides and presentation.")]
    return head("Get involved: pick one small action","You can also volunteer, partner as an NGO or school, or donate through the form below.") + f'''
<section class="wrap sec"><div class="grid2">{"".join(f'<article class="card">{chip(i,c)}<h3>{t}</h3><p>{d}</p></article>' for i,c,t,d in acts)}</div>
<form class="box wide" id="contact"><h3>Contact us</h3><label>Name<input required></label><label>I would like to<select><option>Volunteer</option><option>Partner as an NGO or school</option><option>Donate</option></select></label>
<label>Message<textarea rows="3"></textarea></label><button class="btn g" type="submit">Send message</button><p class="note" id="sent" hidden>Thank you. This demo form does not send data anywhere yet.</p></form></section>
<section class="band"><div class="wrap sec"><h2>The team behind Plateful</h2><div class="grid3">
{"".join(f'<article class="card">{chip(i,c)}<h3>{r}</h3><p class="who">{n}</p><p>{d}</p></article>' for i,c,r,n,d in team)}</div></div></section>'''

PAGES = {"index.html":("Enough food, for everyone",home,"Plateful connects surplus food to people who need it."),
 "approach.html":("Approach",approach,"Build, pilot, scale."),"food-map.html":("Food map",foodmap,"Surplus food meets need."),
 "farmer-corner.html":("Farmer Corner",farmer,"Farming advice on any basic phone."),"eat-well.html":("Eat well",eat,"Nutrition guidance."),
 "impact.html":("Impact",impact,"Pilot goals."),"get-involved.html":("Get involved",involved,"Pick one small action.")}

CSS = r'''
:root{--g:#2F4420;--g2:#4A6B2F;--g3:#8FA860;--y:#D99A1E;--t:#B8552F;--cream:#F3EDE2;--sand:#E6DFCA;--ink:#2B2A22;--mute:#6B675A}
*{box-sizing:border-box}body{margin:0;font:17px/1.6 "Segoe UI",system-ui,sans-serif;color:var(--ink);background:#fff}
h1,h2,h3,.brand,.stat b,.goal b{font-family:Cambria,"Noto Serif",Georgia,serif;color:var(--g);line-height:1.15}
.wrap{max-width:1080px;margin:0 auto;padding:0 24px}a{color:var(--g2)}
.top{display:flex;align-items:center;gap:24px;padding:14px 24px;border-bottom:1px solid var(--sand);position:sticky;top:0;background:#fff;z-index:9;flex-wrap:wrap}
.brand{font-size:1.4rem;font-weight:700;text-decoration:none;display:flex;align-items:center;gap:8px;margin-right:auto}.dot{width:18px;height:18px;border-radius:50%;border:5px solid var(--y);background:var(--t)}
nav{display:flex;gap:4px;flex-wrap:wrap}nav a{padding:6px 12px;border-radius:99px;text-decoration:none;color:var(--ink);font-size:.95rem}nav a:hover{background:var(--cream)}nav a[aria-current]{background:var(--g);color:#fff}
.menu{display:none;border:1px solid var(--g);background:none;color:var(--g);padding:6px 14px;border-radius:99px;font:inherit}
a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible,summary:focus-visible{outline:3px solid var(--y);outline-offset:2px}
.hero{background:var(--g);color:#fff;padding:72px 0}.hero h1{color:#fff;font-size:clamp(2.2rem,5vw,3.6rem);margin:0 0 16px}.hero p{max-width:34em;color:#E6EBD8}
.two{display:grid;grid-template-columns:1.3fr 1fr;gap:48px;align-items:center}.ring{width:100%;max-width:300px;justify-self:center}
.ring circle{transform-box:fill-box}.ring .r0{animation:draw 1.6s ease-out both;stroke-dasharray:700;transform-origin:center}
@keyframes draw{from{stroke-dashoffset:700}to{stroke-dashoffset:0}}
.btns{display:flex;gap:12px;flex-wrap:wrap;margin-top:24px}.btn{display:inline-block;padding:11px 22px;border-radius:99px;font-weight:600;text-decoration:none;border:2px solid transparent;cursor:pointer;font:inherit;font-weight:600}
.btn.y{background:var(--y);color:var(--g)}.btn.g{background:var(--g2);color:#fff}.btn.ghost{border-color:#fff;color:#fff}.btn:hover{filter:brightness(1.08)}
.sec{padding-top:56px;padding-bottom:56px}h2{font-size:clamp(1.6rem,3vw,2.2rem);margin:0 0 12px}h3{font-size:1.2rem;margin:12px 0 6px}.lead{font-size:1.15rem;color:var(--mute)}
.note{font-size:.88rem;color:var(--mute)}.band{background:var(--cream)}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:24px}.stat{border-radius:16px;padding:28px;color:#fff;display:flex;flex-direction:column;gap:6px}
.stat b{color:#fff;font-size:3rem}.stat.g{background:var(--g2)}.stat.y{background:var(--y);color:var(--g)}.stat.y b{color:var(--g)}.stat.t{background:var(--t)}
.grid3,.grid2{display:grid;gap:16px;margin-top:20px}.grid3{grid-template-columns:repeat(3,1fr)}.grid2{grid-template-columns:repeat(2,1fr)}
.card{background:var(--cream);border-radius:14px;padding:24px}.band .card{background:#fff}.card p{margin:0;color:#4a483d}.more{display:inline-block;margin-top:12px;font-weight:600}.who{color:var(--g2)!important;font-weight:700}
.chip{display:inline-grid;place-items:center;width:44px;height:44px;border-radius:50%;color:#fff}.chip.g{background:var(--g2)}.chip.y{background:var(--y)}.chip.t{background:var(--t)}.ic{width:22px;height:22px}
.end{background:var(--g);color:#fff;padding:64px 0}.end h2{color:#fff;max-width:18em;font-size:clamp(1.8rem,4vw,2.6rem)}
.phead{background:var(--cream);padding:48px 0 36px}.phead h1{margin:0 0 8px;font-size:clamp(1.9rem,4vw,2.8rem)}.phead p{margin:0;max-width:40em;color:var(--mute)}
.steps{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,1fr);gap:16px;position:relative}
.steps li{background:var(--cream);border-radius:14px;padding:24px;position:relative;margin-top:28px}.steps p{margin:0}
.num{position:absolute;top:-22px;left:24px;width:44px;height:44px;border-radius:50%;background:var(--g2);color:#fff;display:grid;place-items:center;font:700 1.2rem Cambria,serif;border:4px solid #fff}
.steps::before{content:"";position:absolute;top:6px;left:8%;right:8%;border-top:2px dashed var(--g3)}
.callout{margin-top:32px;border-left:6px solid var(--y);padding:8px 20px;background:var(--cream);border-radius:0 12px 12px 0}.callout p{margin:0}
.mapgrid{display:grid;grid-template-columns:1.2fr 1fr;gap:32px}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}.f{border:1.5px solid var(--sand);background:#fff;border-radius:99px;padding:6px 16px;font:inherit;cursor:pointer;display:flex;align-items:center;gap:6px}.f.on{background:var(--g);color:#fff;border-color:var(--g)}
.k{width:12px;height:12px;border-radius:50%;display:inline-block}.k.g,.pin.farm{background:var(--g2)}.k.y,.pin.shop{background:var(--y)}.k.t,.pin.home{background:var(--t)}
.map{position:relative;aspect-ratio:4/3;background:var(--sand);border-radius:14px;overflow:hidden}.map svg{position:absolute;inset:0;width:100%;height:100%}
.pin{position:absolute;width:26px;height:26px;border-radius:50%;border:3px solid #fff;transform:translate(-50%,-50%);cursor:pointer;padding:0;box-shadow:0 1px 4px #0004}.pin.sel{outline:3px solid var(--g);outline-offset:2px}.pin.claimed{opacity:.35}
.list{list-style:none;padding:0;margin:0 0 20px;display:grid;gap:10px}.list li{background:var(--cream);border-radius:12px;padding:12px 16px;display:flex;gap:12px;align-items:center;justify-content:space-between}
.list li.sel{outline:2px solid var(--g)}.list small{display:block;color:var(--mute)}.list button{border:0;background:var(--g2);color:#fff;border-radius:99px;padding:6px 14px;font:inherit;cursor:pointer}.list button:disabled{background:var(--sand);color:var(--mute);cursor:default}
.box{background:var(--cream);border-radius:14px;padding:20px;display:grid;gap:12px}.box.wide{margin-top:28px;max-width:560px}.box h3{margin:0}
label{display:grid;gap:4px;font-weight:600;font-size:.92rem}input,select,textarea{font:inherit;padding:9px 12px;border:1.5px solid var(--sand);border-radius:10px;background:#fff;width:100%}
.sms{display:grid;grid-template-columns:1.2fr 1fr;gap:32px;align-items:center;margin-top:48px}.phone{background:var(--g);border-radius:28px;padding:36px 20px;max-width:320px;justify-self:center;width:100%;min-height:220px}
.bubble{background:#fff;border-radius:16px 16px 16px 4px;padding:14px 16px;font-size:.98rem}
.plategrid{margin-top:48px}.plate{width:100%;max-width:320px;justify-self:center}.acc details{background:var(--cream);border-radius:12px;padding:12px 16px;margin-bottom:8px}.acc summary{cursor:pointer;font-weight:600}.acc p{margin:8px 0 0}
.goal{display:grid;grid-template-columns:160px 1fr;gap:20px;align-items:center;background:var(--cream);padding:20px 24px;border-radius:14px;margin-bottom:12px}.goal b{font-size:2.2rem}
.bar{height:12px;background:var(--sand);border-radius:99px;margin-top:6px;overflow:hidden}.bar i{display:block;height:100%;width:0;border-radius:99px;transition:width 1.2s ease-out}.bar i.g{background:var(--g2)}.bar i.y{background:var(--y)}.bar i.t{background:var(--t)}
footer{background:var(--cream);padding:28px 0;font-size:.9rem}footer .wrap{display:flex;flex-wrap:wrap;gap:8px 24px;justify-content:space-between}footer span{color:var(--mute)}
@media(max-width:900px){.menu{display:block}nav{display:none;width:100%}nav.open{display:flex;flex-direction:column}.two,.mapgrid,.sms,.grid3,.grid2,.stats,.steps{grid-template-columns:1fr}.steps::before{display:none}.goal{grid-template-columns:1fr}.hero{padding:48px 0}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
'''

JS = r'''
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
$(".menu").onclick=e=>{const n=$("nav");const o=n.classList.toggle("open");e.target.setAttribute("aria-expanded",o)};
// Impact bars fill once when scrolled into view
$$(".bar i").forEach(b=>new IntersectionObserver((en,ob)=>{if(en[0].isIntersecting){b.style.width=b.dataset.w+"%";ob.disconnect()}}).observe(b));
// Food map
if($("#map")){
 let items=[{f:"Tomatoes, 40 kg",s:"farm",w:"Today 4 to 6 pm",x:22,y:30},{f:"Day-old bread, 30 loaves",s:"shop",w:"Today 7 to 8 pm",x:70,y:38},
  {f:"Cooked rice and dal, 10 meals",s:"home",w:"Today 1 to 2 pm",x:48,y:70},{f:"Spinach, 15 kg",s:"farm",w:"Tomorrow 8 to 10 am",x:80,y:78},{f:"Bananas, 6 kg",s:"shop",w:"Today 6 to 7 pm",x:30,y:80}];
 let flt="all",sel=-1;const label={farm:"Farm",shop:"Shop",home:"Home"};
 function draw(){$$(".pin").forEach(p=>p.remove());const ul=$("#list");ul.innerHTML="";
  items.forEach((it,i)=>{if(flt!="all"&&it.s!=flt)return;
   const p=document.createElement("button");p.className=`pin ${it.s}${it.c?" claimed":""}${i==sel?" sel":""}`;p.style.left=it.x+"%";p.style.top=it.y+"%";p.setAttribute("aria-label",`${it.f}, ${label[it.s]}`);p.onclick=()=>pick(i);$("#map").append(p);
   const li=document.createElement("li");if(i==sel)li.className="sel";li.innerHTML=`<div><strong></strong><small></small></div><button></button>`;
   li.querySelector("strong").textContent=it.f;li.querySelector("small").textContent=`${label[it.s]} · ${it.w}`;
   const b=li.querySelector("button");b.textContent=it.c?"Claimed":"Claim";b.disabled=!!it.c;b.onclick=e=>{e.stopPropagation();it.c=1;$("#mapnote").textContent=`Claimed: ${it.f}. Pick up ${it.w.toLowerCase()}.`;draw()};
   li.onclick=()=>pick(i);ul.append(li)})}
 function pick(i){sel=i;const it=items[i];$("#mapnote").textContent=`${it.f} from a ${label[it.s].toLowerCase()}. Pickup: ${it.w}.`;draw()}
 $$(".f[data-f]").forEach(b=>b.onclick=()=>{flt=b.dataset.f;$$(".f[data-f]").forEach(x=>x.classList.toggle("on",x==b));draw()});
 $("#post").onsubmit=e=>{e.preventDefault();const d=new FormData(e.target);items.push({f:d.get("food"),s:d.get("src"),w:d.get("when"),x:12+Math.random()*76,y:12+Math.random()*76});e.target.reset();sel=items.length-1;$("#mapnote").textContent="Added to the map. Neighbours can now claim it.";draw()};
 draw()}
// Farmer Corner SMS demo
if($("#bubble")){
 const T=[["Check the forecast before sowing. Wait if heavy rain is due.","बुवाई से पहले मौसम का पूर्वानुमान देखें। भारी बारिश की संभावना हो तो रुकें।"],
  ["Pair a cereal with a pulse. Pulses add nitrogen to the soil.","अनाज के साथ दलहन उगाएँ। दलहन मिट्टी में नाइट्रोजन बढ़ाती है।"],
  ["Add compost each season and keep soil covered with mulch.","हर मौसम में खाद डालें और मिट्टी को मल्च से ढककर रखें।"],
  ["Water early or late, at the roots, and mulch around plants.","सुबह जल्दी या शाम को पौधों की जड़ों में पानी दें, और पौधों के चारों ओर मल्च बिछाएँ।"]];
 let t=0,l=0;const show=()=>{$("#bubble").textContent=T[t][l];$("#bubble").lang=l?"hi":"en"};
 $$("#topics .f").forEach(b=>b.onclick=()=>{t=+b.dataset.t;$$("#topics .f").forEach(x=>x.classList.toggle("on",x==b));show()});
 $$("#langs .f").forEach(b=>b.onclick=()=>{l=b.dataset.l=="hi"?1:0;$$("#langs .f").forEach(x=>x.classList.toggle("on",x==b));show()});show()}
if($("#contact"))$("#contact").onsubmit=e=>{e.preventDefault();$("#sent").hidden=false;e.target.reset()};
'''

def build():
    OUT.mkdir(exist_ok=True)
    for f,(t,fn,d) in PAGES.items():
        (OUT/f).write_text(page(f,t,fn(),d),encoding="utf-8")
    (OUT/"style.css").write_text(CSS,encoding="utf-8"); (OUT/"app.js").write_text(JS,encoding="utf-8")
    print(f"Built {len(PAGES)} pages in {OUT}")

if __name__=="__main__":
    build()
    if "--serve" in sys.argv:
        h=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(OUT))
        print("Open http://localhost:8000"); http.server.ThreadingHTTPServer(("",8000),h).serve_forever()