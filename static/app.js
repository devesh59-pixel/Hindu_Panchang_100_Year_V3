const cal=document.getElementById("calendar"),loading=document.getElementById("loading");
const city=document.getElementById("city"),year=document.getElementById("year"),month=document.getElementById("month");
const drawer=document.getElementById("drawer"),todayISO=new Date().toISOString().slice(0,10);
const monthNames=["January","February","March","April","May","June","July","August","September","October","November","December"];
let custom=null,isHindi=false,currentDays=[];

function coords(){if(city.value==="custom"&&custom)return custom;if(city.value==="custom")return{lat:26.8467,lon:80.9462};const [lat,lon]=city.value.split(",").map(Number);return{lat,lon}}
async function loadMonth(){
 loading.style.display="flex";const y=+year.value,m=+month.value,{lat,lon}=coords();
 document.getElementById("monthTitle").textContent=`${monthNames[m-1]} ${y}`;
 document.getElementById("loc").textContent=city.value==="custom"?"Custom GPS":city.options[city.selectedIndex].text;
 try{const r=await fetch(`/api/month?year=${y}&month=${m}&lat=${lat}&lon=${lon}&tz=5.5`);const data=await r.json();if(data.error)throw new Error(data.error);currentDays=data.days;renderMonth(data);renderSummary(data.summary)}
 catch(e){cal.innerHTML=`<div style="grid-column:1/-1;padding:40px;color:#ff8d7c">${e.message}</div>`}
 finally{loading.style.display="none"}
}
function renderSummary(s){const names=[["amavasya","Amavasya"],["purnima","Purnima"],["ekadashi","Ekadashi"],["sankranti","Sankranti"],["festivals","Highlights"]];document.getElementById("summary").innerHTML=names.map(([k,n])=>`<div class="sum glass"><b>${s?.[k]??0}</b><span>${n} this month</span></div>`).join("")}
function renderMonth(data){
 cal.innerHTML="";const first=new Date(data.year,data.month-1,1).getDay();for(let i=0;i<first;i++){const b=document.createElement("div");b.className="blank";cal.appendChild(b)}
 data.days.forEach(d=>{const el=document.createElement("div");el.className="day"+(d.date===todayISO?" today":"");if(d.error){el.innerHTML=`<div class="date-num">${d.day}</div><div class="tithi">Error</div>`}else{
 const t=isHindi?d.tithi_hi:d.tithi,p=isHindi?d.paksha_hi:d.paksha,n=isHindi?d.nakshatra_hi:d.nakshatra;
 const tag=d.sankranti||d.special||""; const mini=d.festival||d.panchaka||d.bhadra||"";
 el.innerHTML=`<div class="date-num">${d.day}</div>${tag?`<div class="badge">${tag}</div>`:""}<div class="tithi">${t} · ${p.replace(" Paksha","")}</div><div class="nak">${n}</div>${mini?`<div class="mini">${mini}</div>`:""}`;
 el.onclick=()=>showDay(d)}cal.appendChild(el)})
}
function showDay(d){
 document.getElementById("drawerDate").textContent=new Date(d.date+"T12:00:00").toLocaleDateString(isHindi?"hi-IN":"en-IN",{weekday:"long",day:"numeric",month:"long",year:"numeric"});
 document.getElementById("festivalHero").innerHTML=(d.festival||d.sankranti)?`<div class="festival-hero"><b>${d.festival||d.sankranti}</b><span>${d.festival_note}</span></div>`:"";
 document.getElementById("moonCard").innerHTML=`<div class="moon-card"><div><span style="font-size:8px;color:#8d978f;text-transform:uppercase">Moon phase</span><b style="display:block;margin-top:5px">${d.moon_phase_name}</b><span style="font-size:9px;color:#8d978f">${d.moon_illumination}% illuminated</span></div><div class="moon-disc"></div></div>`;
 const v=(e,h)=>isHindi?h:e;const fields=[
 ["Tithi",v(d.tithi,d.tithi_hi)+" · "+v(d.paksha,d.paksha_hi),true],["Nakshatra",v(d.nakshatra,d.nakshatra_hi),true],["Yoga",d.yoga,false],["Karana",d.karana,false],
 ["Hindu Masa",v(d.masa,d.masa_hi),true],["Vikram Samvat",d.vikram_samvat,false],["Moon Rashi",d.moon_rashi,false],["Sun Rashi",d.sun_rashi,false],
 ["Sunrise",d.sunrise,false],["Sunset",d.sunset,false],["Moonrise",d.moonrise,false],["Moonset",d.moonset,false],
 ["Rahu Kaal",d.rahu_kaal,true],["Yamaganda",d.yamaganda,true],["Gulika Kaal",d.gulika_kaal,true],["Abhijit Muhurta",d.abhijit_muhurta,true],["Brahma Muhurta",d.brahma_muhurta,true],
 ["Panchaka",d.panchaka||"No",false],["Bhadra",d.bhadra||"No",false],["Sankranti",d.sankranti||"—",false]
 ];
 document.getElementById("drawerBody").innerHTML=fields.map(([k,val,h])=>`<div class="detail ${h?"highlight":""}"><span>${k}</span><b>${val}</b></div>`).join("")+`<div class="detail wide"><span>Basis</span><b>${d.calculation_basis}</b></div>`;
 document.getElementById("choghadiya").innerHTML=d.choghadiya.map(x=>`<div class="chip"><b>${x.name}</b> ${x.time}</div>`).join("");
 document.getElementById("planets").innerHTML=d.planetary_positions.map(p=>`<div class="planet"><b>${p.planet}</b><span>${p.rashi} ${p.degree}°</span></div>`).join("");
 drawer.classList.add("open")
}
document.getElementById("closeDrawer").onclick=()=>drawer.classList.remove("open");
document.getElementById("go").onclick=loadMonth;city.onchange=loadMonth;year.onchange=loadMonth;month.onchange=loadMonth;
document.getElementById("langBtn").onclick=()=>{isHindi=!isHindi;document.body.classList.toggle("hindi",isHindi);document.getElementById("langBtn").textContent=isHindi?"English":"हिंदी";renderMonth({year:+year.value,month:+month.value,days:currentDays})};
document.getElementById("gpsBtn").onclick=()=>{if(!navigator.geolocation)return alert("Geolocation unavailable");navigator.geolocation.getCurrentPosition(p=>{custom={lat:p.coords.latitude,lon:p.coords.longitude};city.value="custom";loadMonth()},e=>alert(e.message),{enableHighAccuracy:true,timeout:10000})};

async function searchYear(){const q=document.getElementById("searchInput").value.trim();if(!q)return;const {lat,lon}=coords(),y=+year.value,b=document.getElementById("searchBtn");b.textContent="Searching...";
 try{const r=await fetch(`/api/search?q=${encodeURIComponent(q)}&year=${y}&lat=${lat}&lon=${lon}&tz=5.5`),data=await r.json();document.getElementById("resultTitle").textContent=`${data.length} matches for “${q}” in ${y}`;const g=document.getElementById("resultGrid");g.innerHTML=data.map((d,i)=>`<div class="result-card" data-i="${i}"><b>${new Date(d.date+"T12:00:00").toLocaleDateString("en-IN",{day:"numeric",month:"short"})}</b><span>${d.tithi} · ${d.paksha}</span><em>${d.sankranti||d.festival||d.panchaka||d.bhadra||d.masa}</em></div>`).join("");[...g.children].forEach((el,i)=>el.onclick=()=>showDay(data[i]));document.getElementById("results").classList.remove("hidden");document.getElementById("results").scrollIntoView({behavior:"smooth"})}finally{b.textContent="Search"}}
document.getElementById("searchBtn").onclick=searchYear;document.getElementById("searchInput").addEventListener("keydown",e=>{if(e.key==="Enter")searchYear()});document.getElementById("closeResults").onclick=()=>document.getElementById("results").classList.add("hidden");

document.getElementById("overviewBtn").onclick=async()=>{const {lat,lon}=coords(),y=+year.value,b=document.getElementById("overviewBtn");b.textContent="Calculating...";
 try{const r=await fetch(`/api/year-overview?year=${y}&lat=${lat}&lon=${lon}&tz=5.5`),data=await r.json();document.getElementById("overviewTitle").textContent=`${y} overview`;document.getElementById("overviewGrid").innerHTML=data.months.map(x=>`<div class="overview-card"><h4>${monthNames[x.month-1]}</h4><p>${x.counts.ekadashi} Ekadashi · ${x.counts.amavasya} Amavasya · ${x.counts.purnima} Purnima</p><p>${x.counts.sankranti} Sankranti</p>${x.highlights.map(h=>`<p style="color:#ffb34d">${h.label}</p>`).join("")}</div>`).join("");document.getElementById("overview").classList.remove("hidden");document.getElementById("overview").scrollIntoView({behavior:"smooth"})}finally{b.textContent="Year Overview"}};
document.getElementById("closeOverview").onclick=()=>document.getElementById("overview").classList.add("hidden");

loadMonth();

const canvas=document.getElementById("bg"),ctx=canvas.getContext("2d");let W,H,pts=[];
function resize(){W=canvas.width=innerWidth;H=canvas.height=innerHeight;pts=Array.from({length:90},()=>({x:Math.random()*W,y:Math.random()*H,v:Math.random()*.27+.04,r:Math.random()*1.3+.35}))}addEventListener("resize",resize);resize();
function anim(){ctx.clearRect(0,0,W,H);ctx.strokeStyle="rgba(255,179,77,.075)";ctx.lineWidth=1;pts.forEach((p,i)=>{p.y-=p.v;if(p.y<-15)p.y=H+15;for(let j=i+1;j<Math.min(i+8,pts.length);j++){const q=pts[j],dx=p.x-q.x,dy=p.y-q.y;if(dx*dx+dy*dy<16000){ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(q.x,q.y);ctx.stroke()}}});ctx.fillStyle="rgba(255,179,77,.19)";pts.forEach(p=>{ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,Math.PI*2);ctx.fill()});requestAnimationFrame(anim)}anim();
