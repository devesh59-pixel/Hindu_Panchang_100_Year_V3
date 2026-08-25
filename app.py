import os
from flask import Flask, render_template, request, jsonify
from datetime import date, datetime
from calendar import monthrange
from functools import lru_cache
from panchang_engine import calculate_panchang, calculate_month_summary

base_dir = os.path.abspath(os.path.dirname(__file__))
app = Flask(
    __name__,
    template_folder=os.path.join(base_dir, "templates"),
    static_folder=os.path.join(base_dir, "static")
)

START_YEAR = date.today().year
END_YEAR = START_YEAR + 99

CITIES = {
    "Lucknow": (26.8467, 80.9462),
    "Varanasi": (25.3176, 82.9739),
    "Prayagraj": (25.4358, 81.8463),
    "Kanpur": (26.4499, 80.3319),
    "Agra": (27.1767, 78.0081),
    "Mathura": (27.4924, 77.6737),
    "Hathras": (27.5955, 78.0528),
    "Noida": (28.5355, 77.3910),
    "Ghaziabad": (28.6692, 77.4538),
    "Gorakhpur": (26.7606, 83.3732),
    "Ayodhya": (26.7922, 82.1998),
    "Meerut": (28.9845, 77.7064),
    "Bareilly": (28.3670, 79.4304),
    "Jhansi": (25.4484, 78.5685),
    "Delhi": (28.6139, 77.2090),
    "Jaipur": (26.9124, 75.7873),
    "Haridwar": (29.9457, 78.1642),
    "Ujjain": (23.1765, 75.7885),
    "Mumbai": (19.0760, 72.8777),
    "Kolkata": (22.5726, 88.3639),
    "Chennai": (13.0827, 80.2707),
    "Bengaluru": (12.9716, 77.5946),
    "Hyderabad": (17.3850, 78.4867),
}

def _params():
    lat = round(float(request.args.get("lat", 26.8467)), 5)
    lon = round(float(request.args.get("lon", 80.9462)), 5)
    tz = round(float(request.args.get("tz", 5.5)), 2)
    return lat, lon, tz

@lru_cache(maxsize=25000)
def cached_day(iso_date, lat, lon, tz):
    return calculate_panchang(datetime.strptime(iso_date, "%Y-%m-%d").date(), lat, lon, tz)

@app.route("/")
def index():
    today = date.today()
    return render_template(
        "index.html",
        cities=CITIES,
        default_year=today.year,
        default_month=today.month,
        year_min=START_YEAR,
        year_max=END_YEAR,
    )

@app.get("/api/month")
def api_month():
    year = int(request.args.get("year", START_YEAR))
    month = int(request.args.get("month", date.today().month))
    lat, lon, tz = _params()

    if not (START_YEAR <= year <= END_YEAR and 1 <= month <= 12):
        return jsonify({"error": f"Supported range is {START_YEAR}–{END_YEAR}"}), 400

    days = []
    for d in range(1, monthrange(year, month)[1] + 1):
        iso = f"{year:04d}-{month:02d}-{d:02d}"
        try:
            days.append(cached_day(iso, lat, lon, tz))
        except Exception as e:
            days.append({"date": iso, "day": d, "error": str(e)})

    return jsonify({
        "year": year,
        "month": month,
        "days": days,
        "summary": calculate_month_summary(days)
    })

@app.get("/api/day")
def api_day():
    raw = request.args.get("date", date.today().isoformat())
    lat, lon, tz = _params()
    dt = datetime.strptime(raw, "%Y-%m-%d").date()
    if not START_YEAR <= dt.year <= END_YEAR:
        return jsonify({"error": f"Supported range is {START_YEAR}–{END_YEAR}"}), 400
    return jsonify(cached_day(raw, lat, lon, tz))

@app.get("/api/search")
def api_search():
    q = request.args.get("q", "").strip().lower()
    year = int(request.args.get("year", START_YEAR))
    lat, lon, tz = _params()
    if not q:
        return jsonify([])

    results = []
    for m in range(1, 13):
        for d in range(1, monthrange(year, m)[1] + 1):
            iso = f"{year:04d}-{m:02d}-{d:02d}"
            item = cached_day(iso, lat, lon, tz)
            hay = " ".join([
                item.get("tithi",""), item.get("nakshatra",""), item.get("special",""),
                item.get("festival",""), item.get("masa",""), item.get("paksha",""),
                item.get("sankranti",""), item.get("moon_phase_name",""),
                item.get("panchaka",""), item.get("bhadra","")
            ]).lower()
            if q in hay:
                results.append(item)
                if len(results) >= 60:
                    return jsonify(results)
    return jsonify(results)

@app.get("/api/year-overview")
def year_overview():
    year = int(request.args.get("year", START_YEAR))
    lat, lon, tz = _params()
    if not START_YEAR <= year <= END_YEAR:
        return jsonify({"error": f"Supported range is {START_YEAR}–{END_YEAR}"}), 400

    overview = []
    for m in range(1, 13):
        counts = {"amavasya":0,"purnima":0,"ekadashi":0,"sankranti":0}
        highlights = []
        for d in range(1, monthrange(year, m)[1] + 1):
            iso = f"{year:04d}-{m:02d}-{d:02d}"
            item = cached_day(iso, lat, lon, tz)
            if item.get("special") == "Amavasya": counts["amavasya"] += 1
            if item.get("special") == "Purnima": counts["purnima"] += 1
            if item.get("special") == "Ekadashi": counts["ekadashi"] += 1
            if item.get("sankranti"):
                counts["sankranti"] += 1
                highlights.append({"date": iso, "label": item["sankranti"]})
        overview.append({"month":m, "counts":counts, "highlights":highlights[:3]})
    return jsonify({"year":year,"months":overview})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
