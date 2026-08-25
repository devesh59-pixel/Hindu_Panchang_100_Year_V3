# PanchangX V3 — 100 Year Hindu Panchang

Supported UI range: current year through the next 99 years (100 calendar years total).

## V3 upgrades
- 100-year year selector
- On-demand calculation (no giant static 36,000-day database)
- LRU server cache for repeated dates
- Tithi, Paksha, Nakshatra, Yoga, Karana
- Hindu Masa
- Sunrise / Sunset
- Moonrise / Moonset
- Rahu Kaal
- Yamaganda
- Gulika Kaal
- Abhijit Muhurta
- Brahma Muhurta
- Day Choghadiya
- Moon phase + illumination percentage
- Panchaka indicator
- Bhadra indicator via Vishti Karana
- Sankranti detection
- Approximate Vikram Samvat year label
- Mercury, Venus, Mars, Jupiter and Saturn sidereal Rashi positions
- Search in selected year
- Whole-year overview
- English/Hindi switch
- GPS/custom coordinates
- SIH-style glass UI with animated background

## Run in PowerShell

```powershell
cd "PATH\TO\Hindu_Panchang_100_Year_V3"

py -3.11 -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

pip install -r requirements.txt

python app.py
```

Open:

http://127.0.0.1:5000

## Deploy to Vercel

This repository is pre-configured for 1-click deployment on [Vercel](https://vercel.com).

### Option 1: Via Vercel Web Dashboard (Recommended)
1. Push your code to your GitHub repository:
   ```bash
   git add .
   git commit -m "Configure Vercel deployment"
   git push origin main
   ```
2. Go to your [Vercel Dashboard](https://vercel.com/dashboard) and click **"Add New..."** -> **"Project"**.
3. Import your GitHub repository (`Hindu_Panchang_100_Year_V3`).
4. Keep the default settings (Framework Preset: *Other*, Root Directory: `./`).
5. Click **"Deploy"**.

### Option 2: Via Vercel CLI
1. Install Vercel CLI globally (if not already installed):
   ```bash
   npm i -g vercel
   ```
2. In the project root directory, run:
   ```bash
   vercel
   ```
3. To deploy to production:
   ```bash
   vercel --prod
   ```


## Important accuracy notes
The core astronomical values are generated dynamically with Swiss Ephemeris and Lahiri sidereal mode.

Festival names remain conservative hints rather than a full authoritative vrata/festival engine. Exact observance dates can depend on sunrise, moonrise, madhyahna, pradosha, nishita, tithi-vyapti, regional practice and sampradaya.

Vikram Samvat in this prototype is an approximate calendar-year label because different regional calendars can use different new-year boundaries.

Panchaka and Bhadra indicators are useful rule flags, not a replacement for a complete muhurta/festival authority.

## Why V3 does not pre-generate 100 years
100 years is more than 36,500 dates. Pre-generating everything at startup would slow launch and waste storage. V3 calculates only the month/day/year overview the user requests and caches repeated dates in memory.
