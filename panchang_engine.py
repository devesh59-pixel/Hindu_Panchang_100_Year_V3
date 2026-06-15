from __future__ import annotations
from datetime import date, datetime, timedelta, timezone
import math
import swisseph as swe

swe.set_sid_mode(swe.SIDM_LAHIRI)

TITHIS = [
    "Pratipada","Dwitiya","Tritiya","Chaturthi","Panchami","Shashthi","Saptami",
    "Ashtami","Navami","Dashami","Ekadashi","Dwadashi","Trayodashi","Chaturdashi","Purnima",
    "Pratipada","Dwitiya","Tritiya","Chaturthi","Panchami","Shashthi","Saptami",
    "Ashtami","Navami","Dashami","Ekadashi","Dwadashi","Trayodashi","Chaturdashi","Amavasya"
]

NAKSHATRAS = [
    "Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu","Pushya","Ashlesha",
    "Magha","Purva Phalguni","Uttara Phalguni","Hasta","Chitra","Swati","Vishakha","Anuradha",
    "Jyeshtha","Mula","Purva Ashadha","Uttara Ashadha","Shravana","Dhanishtha","Shatabhisha",
    "Purva Bhadrapada","Uttara Bhadrapada","Revati"
]

YOGAS = [
    "Vishkambha","Priti","Ayushman","Saubhagya","Shobhana","Atiganda","Sukarma","Dhriti","Shula",
    "Ganda","Vriddhi","Dhruva","Vyaghata","Harshana","Vajra","Siddhi","Vyatipata","Variyana",
    "Parigha","Shiva","Siddha","Sadhya","Shubha","Shukla","Brahma","Indra","Vaidhriti"
]

RASHIS = ["Mesha","Vrishabha","Mithuna","Karka","Simha","Kanya","Tula","Vrishchika","Dhanu","Makara","Kumbha","Meena"]
WEEKDAYS = ["Somavara","Mangalavara","Budhavara","Guruvara","Shukravara","Shanivara","Ravivara"]
MASAS = ["Chaitra","Vaishakha","Jyeshtha","Ashadha","Shravana","Bhadrapada","Ashwin","Kartika","Margashirsha","Pausha","Magha","Phalguna"]
MOVABLE_KARANAS = ["Bava","Balava","Kaulava","Taitila","Garaja","Vanija","Vishti"]
PLANETS = [("Mercury",swe.MERCURY),("Venus",swe.VENUS),("Mars",swe.MARS),("Jupiter",swe.JUPITER),("Saturn",swe.SATURN)]

HINDI = {
    "Shukla Paksha":"शुक्ल पक्ष","Krishna Paksha":"कृष्ण पक्ष",
    "Pratipada":"प्रतिपदा","Dwitiya":"द्वितीया","Tritiya":"तृतीया","Chaturthi":"चतुर्थी",
    "Panchami":"पंचमी","Shashthi":"षष्ठी","Saptami":"सप्तमी","Ashtami":"अष्टमी","Navami":"नवमी",
    "Dashami":"दशमी","Ekadashi":"एकादशी","Dwadashi":"द्वादशी","Trayodashi":"त्रयोदशी",
    "Chaturdashi":"चतुर्दशी","Purnima":"पूर्णिमा","Amavasya":"अमावस्या",
    "Ashwini":"अश्विनी","Bharani":"भरणी","Krittika":"कृत्तिका","Rohini":"रोहिणी","Mrigashira":"मृगशिरा",
    "Ardra":"आर्द्रा","Punarvasu":"पुनर्वसु","Pushya":"पुष्य","Ashlesha":"आश्लेषा","Magha":"मघा",
    "Chaitra":"चैत्र","Vaishakha":"वैशाख","Jyeshtha":"ज्येष्ठ","Ashadha":"आषाढ़","Shravana":"श्रावण",
    "Bhadrapada":"भाद्रपद","Ashwin":"आश्विन","Kartika":"कार्तिक","Margashirsha":"मार्गशीर्ष",
    "Pausha":"पौष","Phalguna":"फाल्गुन"
}

def _norm(x): return x % 360.0

def _jd_utc(dt):
    hour = dt.hour + dt.minute/60 + dt.second/3600
    return swe.julday(dt.year, dt.month, dt.day, hour, swe.GREG_CAL)

def _sidereal_longitude(jd, body):
    xx, _ = swe.calc_ut(jd, body, swe.FLG_SWIEPH | swe.FLG_SIDEREAL)
    return _norm(xx[0])

def _local_dt_from_jd(jd, tz_hours):
    y,m,d,h = swe.revjul(jd, swe.GREG_CAL)
    hh=int(h); mmf=(h-hh)*60; mm=int(mmf); ss=int(round((mmf-mm)*60))
    if ss >= 60: ss=59
    return datetime(y,m,d,hh,mm,ss,tzinfo=timezone.utc)+timedelta(hours=tz_hours)

def _rise_set(d, lat, lon, tz_hours, body, rsmi):
    local_midnight=datetime(d.year,d.month,d.day)
    utc_guess=local_midnight-timedelta(hours=tz_hours)
    jd0=swe.julday(utc_guess.year,utc_guess.month,utc_guess.day,utc_guess.hour+utc_guess.minute/60,swe.GREG_CAL)
    res,tret=swe.rise_trans(jd0,body,rsmi|swe.BIT_DISC_CENTER|swe.BIT_NO_REFRACTION,(lon,lat,0.0),0.0,15.0)
    return None if res < 0 else _local_dt_from_jd(tret[0],tz_hours)

def _fmt(dt): return dt.strftime("%H:%M") if dt else "--"
def _minutes(dt): return dt.hour*60+dt.minute+dt.second/60

def _interval(d, start_min, end_min):
    def f(x):
        x%=1440; h=int(x//60); m=int(x%60)
        return f"{h:02d}:{m:02d}"
    return f"{f(start_min)}–{f(end_min)}"

def _day_eighth(d,sunrise,sunset,segments):
    if not sunrise or not sunset:return "--"
    a,b=_minutes(sunrise),_minutes(sunset); part=(b-a)/8
    seg=segments[d.weekday()]
    return _interval(d,a+(seg-1)*part,a+seg*part)

def _rahu(d,sr,ss): return _day_eighth(d,sr,ss,[2,7,5,6,4,3,8])
def _yamaganda(d,sr,ss): return _day_eighth(d,sr,ss,[4,3,2,1,7,6,5])
def _gulika(d,sr,ss): return _day_eighth(d,sr,ss,[6,5,4,3,2,1,7])

def _abhijit(d,sr,ss):
    if not sr or not ss:return "--"
    a,b=_minutes(sr),_minutes(ss); noon=(a+b)/2; muhurta=(b-a)/15
    return _interval(d,noon-muhurta/2,noon+muhurta/2)

def _brahma(d,sr):
    if not sr:return "--"
    x=_minutes(sr); return _interval(d,x-96,x-48)

def _karana_name(i):
    if i==0:return "Kimstughna"
    if 1<=i<=56:return MOVABLE_KARANAS[(i-1)%7]
    return ["Shakuni","Chatushpada","Naga"][i-57]

def _approx_masa(jd,sun_lon,moon_lon):
    elong=_norm(moon_lon-sun_lon); x=jd-elong/12.19075
    def signed(z):
        return ((_norm(_sidereal_longitude(z,swe.MOON)-_sidereal_longitude(z,swe.SUN))+180)%360)-180
    for _ in range(8):
        f=signed(x); eps=.01; df=(signed(x+eps)-signed(x-eps))/(2*eps)
        if abs(df)<1e-6:break
        x-=f/df
    sign=int(_sidereal_longitude(x,swe.SUN)//30)%12
    return MASAS[(sign+1)%12]

def _festival_hint(tithi_idx,masa,paksha):
    t=TITHIS[tithi_idx]
    if t=="Ekadashi":return "Ekadashi Vrat"
    if tithi_idx==14:
        return {"Ashwin":"Sharad Purnima","Kartika":"Kartika Purnima","Phalguna":"Phalguna Purnima"}.get(masa,"Purnima")
    if tithi_idx==29:
        return "Deepavali period" if masa=="Kartika" else "Amavasya"
    if masa=="Bhadrapada" and paksha=="Shukla Paksha" and t=="Chaturthi":return "Ganesh Chaturthi period"
    if masa=="Ashwin" and paksha=="Shukla Paksha" and t=="Dashami":return "Vijaya Dashami period"
    if masa=="Chaitra" and paksha=="Shukla Paksha" and t=="Navami":return "Rama Navami period"
    if masa=="Shravana" and paksha=="Shukla Paksha" and t=="Purnima":return "Raksha Bandhan period"
    return ""

def _moon_phase(elong):
    illum=(1-math.cos(math.radians(elong)))/2*100
    if elong < 12 or elong >= 348:name="New Moon"
    elif elong < 78:name="Waxing Crescent"
    elif elong < 102:name="First Quarter"
    elif elong < 168:name="Waxing Gibbous"
    elif elong < 192:name="Full Moon"
    elif elong < 258:name="Waning Gibbous"
    elif elong < 282:name="Last Quarter"
    else:name="Waning Crescent"
    return name,round(illum,1)

def _panchaka(moon_lon):
    # Traditional Panchaka is associated with Moon transiting Dhanishtha through Revati.
    nak=int(moon_lon//(360/27))%27
    return "Panchaka" if nak in [22,23,24,25,26] else ""

def _sankranti(d,lat,lon,tz,sun_lon):
    # Detect sidereal solar sign change between today's sunrise evaluation and next day's.
    tomorrow=d+timedelta(days=1)
    sr2=_rise_set(tomorrow,lat,lon,tz,swe.SUN,swe.CALC_RISE)
    eval2=sr2.replace(tzinfo=None) if sr2 else datetime(tomorrow.year,tomorrow.month,tomorrow.day,6)
    jd2=_jd_utc((eval2-timedelta(hours=tz)).replace(tzinfo=timezone.utc))
    sun2=_sidereal_longitude(jd2,swe.SUN)
    s1=int(sun_lon//30)%12; s2=int(sun2//30)%12
    if s1!=s2:return f"{RASHIS[s2]} Sankranti"
    return ""

def _choghadiya(d,sr,ss):
    if not sr or not ss:return []
    # Day choghadiya sequences indexed by weekday Monday=0.
    sequences = {
        6:["Udveg","Chara","Labh","Amrit","Kaal","Shubh","Rog","Udveg"],
        0:["Amrit","Kaal","Shubh","Rog","Udveg","Chara","Labh","Amrit"],
        1:["Rog","Udveg","Chara","Labh","Amrit","Kaal","Shubh","Rog"],
        2:["Labh","Amrit","Kaal","Shubh","Rog","Udveg","Chara","Labh"],
        3:["Shubh","Rog","Udveg","Chara","Labh","Amrit","Kaal","Shubh"],
        4:["Chara","Labh","Amrit","Kaal","Shubh","Rog","Udveg","Chara"],
        5:["Kaal","Shubh","Rog","Udveg","Chara","Labh","Amrit","Kaal"],
    }
    a,b=_minutes(sr),_minutes(ss); part=(b-a)/8
    out=[]
    for i,name in enumerate(sequences[d.weekday()]):
        out.append({"name":name,"time":_interval(d,a+i*part,a+(i+1)*part)})
    return out

def _planetary_positions(jd):
    out=[]
    for name,body in PLANETS:
        lon=_sidereal_longitude(jd,body)
        out.append({"planet":name,"rashi":RASHIS[int(lon//30)%12],"degree":round(lon%30,2)})
    return out

def _vikram_samvat_approx(d,masa):
    # Simple calendar-year approximation; exact new-year boundary varies by regional convention.
    y=d.year+57
    if d.month<=3 and masa in ("Magha","Phalguna"): y-=1
    return y

def calculate_panchang(d,lat,lon,tz_hours=5.5):
    sunrise=_rise_set(d,lat,lon,tz_hours,swe.SUN,swe.CALC_RISE)
    sunset=_rise_set(d,lat,lon,tz_hours,swe.SUN,swe.CALC_SET)
    moonrise=_rise_set(d,lat,lon,tz_hours,swe.MOON,swe.CALC_RISE)
    moonset=_rise_set(d,lat,lon,tz_hours,swe.MOON,swe.CALC_SET)

    local_eval=sunrise.replace(tzinfo=None) if sunrise else datetime(d.year,d.month,d.day,6)
    jd=_jd_utc((local_eval-timedelta(hours=tz_hours)).replace(tzinfo=timezone.utc))

    sun=_sidereal_longitude(jd,swe.SUN); moon=_sidereal_longitude(jd,swe.MOON)
    elong=_norm(moon-sun)
    ti=int(elong//12)%30; ni=int(moon//(360/27))%27; yi=int(_norm(sun+moon)//(360/27))%27; ki=int(elong//6)%60
    paksha="Shukla Paksha" if ti<15 else "Krishna Paksha"; tithi=TITHIS[ti]; masa=_approx_masa(jd,sun,moon)
    special="Ekadashi" if tithi=="Ekadashi" else ("Purnima" if ti==14 else ("Amavasya" if ti==29 else ("Chaturthi" if tithi=="Chaturthi" else "")))
    phase,illum=_moon_phase(elong)
    karana=_karana_name(ki)

    return {
        "date":d.isoformat(),"day":d.day,"weekday":d.strftime("%A"),"vara":WEEKDAYS[d.weekday()],
        "tithi":tithi,"tithi_hi":HINDI.get(tithi,tithi),"paksha":paksha,"paksha_hi":HINDI.get(paksha,paksha),
        "nakshatra":NAKSHATRAS[ni],"nakshatra_hi":HINDI.get(NAKSHATRAS[ni],NAKSHATRAS[ni]),
        "yoga":YOGAS[yi],"karana":karana,"masa":masa,"masa_hi":HINDI.get(masa,masa),
        "moon_rashi":RASHIS[int(moon//30)%12],"sun_rashi":RASHIS[int(sun//30)%12],
        "sunrise":_fmt(sunrise),"sunset":_fmt(sunset),"moonrise":_fmt(moonrise),"moonset":_fmt(moonset),
        "rahu_kaal":_rahu(d,sunrise,sunset),"yamaganda":_yamaganda(d,sunrise,sunset),"gulika_kaal":_gulika(d,sunrise,sunset),
        "abhijit_muhurta":_abhijit(d,sunrise,sunset),"brahma_muhurta":_brahma(d,sunrise),
        "choghadiya":_choghadiya(d,sunrise,sunset),
        "special":special,"festival":_festival_hint(ti,masa,paksha),
        "moon_phase_name":phase,"moon_illumination":illum,
        "panchaka":_panchaka(moon),"bhadra":"Bhadra (Vishti Karana)" if karana=="Vishti" else "",
        "sankranti":_sankranti(d,lat,lon,tz_hours,sun),
        "vikram_samvat":_vikram_samvat_approx(d,masa),
        "planetary_positions":_planetary_positions(jd),
        "coordinates":{"lat":lat,"lon":lon},"timezone":f"UTC{tz_hours:+g}",
        "calculation_basis":"Lahiri sidereal; principal Panchang limbs evaluated at local sunrise",
        "festival_note":"Festival labels are conservative hints. Exact observance can vary by region, sampradaya and tithi-vyapti rules.",
        "samvat_note":"Vikram Samvat is an approximate calendar-year label; regional New Year conventions differ."
    }

def calculate_month_summary(days):
    valid=[d for d in days if not d.get("error")]
    return {
        "amavasya":sum(1 for d in valid if d.get("special")=="Amavasya"),
        "purnima":sum(1 for d in valid if d.get("special")=="Purnima"),
        "ekadashi":sum(1 for d in valid if d.get("special")=="Ekadashi"),
        "sankranti":sum(1 for d in valid if d.get("sankranti")),
        "festivals":sum(1 for d in valid if d.get("festival")),
    }
