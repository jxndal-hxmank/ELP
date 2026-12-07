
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
