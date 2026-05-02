# 📈 Swing Trading Screener — Nifty 500

A personal swing trading stock screener for the Indian stock market (NSE).
Screens Nifty 500 stocks using technical analysis and a 16-point scoring system.

---

## 🚀 What This App Does

- Scans ~150 top Nifty 500 stocks for swing trade setups
- Uses a 16-point scoring system (trend, momentum, volume, structure, ADX)
- Calculates Entry, Stop Loss, Target, and Risk-Reward for each stock
- Shows only high-probability setups (score ≥ 12, risk < 5%)
- Caches data for 4 hours so repeated runs are instant

---

## 📋 Scoring Criteria

| Criteria | Points | Logic |
|----------|--------|-------|
| Above 200 EMA | +2 | Long-term uptrend |
| Above 50 EMA | +2 | Medium-term uptrend |
| RSI 50–70 | +2 | Momentum building, not overbought |
| MACD Bullish Cross | +2 | Fresh buy signal |
| Volume 1.5x avg | +3 | Institutional buying |
| Near 52-week high | +1 | Breakout zone |
| Higher High + Higher Low | +2 | Uptrend structure |
| ADX > 20 | +2 | Trending stock |
| **Total** | **16** | |

---

## 🖥️ Setup Instructions (Complete Beginner Guide)

---

### STEP 1 — Install Python on Windows

1. Go to: **https://www.python.org/downloads/**
2. Click the big yellow **"Download Python 3.11.x"** button
3. Run the downloaded `.exe` file
4. **IMPORTANT**: On the first screen, tick ✅ **"Add Python to PATH"**
5. Click **"Install Now"**
6. Wait for installation to complete

**Verify Installation:**
1. Press `Windows + R`, type `cmd`, press Enter
2. In the black window, type:
   ```
   python --version
   ```
3. You should see: `Python 3.11.x`

---

### STEP 2 — Setup Project Folder

**Create the project folder:**
1. Go to your Desktop (or any folder you like)
2. Right-click → New → Folder
3. Name it: `swing_screener`
4. Copy all project files into this folder:
   - `app.py`
   - `screener.py`
   - `stocks_list.py`
   - `requirements.txt`
   - `README.md`

**Open terminal in the project folder:**
1. Open the `swing_screener` folder
2. Click on the address bar (top of the folder window)
3. Type `cmd` and press Enter
4. A black terminal window opens inside your project folder ✅

**Create a virtual environment:**
```cmd
python -m venv venv
```

**Activate the virtual environment:**
```cmd
venv\Scripts\activate
```

You should now see `(venv)` at the start of the command line. This means the virtual environment is active.

---

### STEP 3 — Install Libraries

With the virtual environment active, run:

```cmd
pip install streamlit==1.35.0 yfinance==0.2.40 pandas==2.2.2 pandas-ta==0.3.14b0 numpy==1.26.4
```

This will take 2-5 minutes. Wait for it to finish.

**If you get an error**, try:
```cmd
pip install --upgrade pip
pip install -r requirements.txt
```

---

### STEP 4 — Run the App Locally

```cmd
streamlit run app.py
```

This will:
1. Start a local web server
2. Automatically open your browser at `http://localhost:8501`
3. You'll see the Swing Screener app!

**To access from your phone (same WiFi):**
1. In the terminal, look for the line: `Network URL: http://192.168.x.x:8501`
2. Type that IP address in your phone's browser
3. The app will open on your phone! 📱

**To stop the app:** Press `Ctrl + C` in the terminal.

---

### STEP 5 — Deploy on Streamlit Cloud (Free Permanent URL)

This lets you access the app from ANY device, ANYWHERE, without running Python locally.

#### 5A — Create a GitHub Account
1. Go to **https://github.com**
2. Click **"Sign up"**
3. Enter your email, create password, choose username
4. Verify your email

#### 5B — Create a New Repository
1. After logging in, click the **"+"** icon (top right)
2. Click **"New repository"**
3. Repository name: `swing-screener`
4. Select **"Public"** (required for free Streamlit Cloud)
5. Tick ✅ **"Add a README file"**
6. Click **"Create repository"**

#### 5C — Upload Your Project Files
1. Open your new repository on GitHub
2. Click **"Add file"** → **"Upload files"**
3. Drag and drop ALL your project files:
   - `app.py`
   - `screener.py`
   - `stocks_list.py`
   - `requirements.txt`
4. Scroll down, click **"Commit changes"**
5. Wait a moment — your files are now on GitHub ✅

#### 5D — Deploy on Streamlit Cloud
1. Go to **https://share.streamlit.io**
2. Click **"Sign in with GitHub"**
3. Authorize Streamlit to access your GitHub
4. Click **"New app"**
5. Select your repository: `swing-screener`
6. Branch: `main`
7. Main file path: `app.py`
8. Click **"Deploy!"**

Streamlit will now:
- Install all libraries from `requirements.txt`
- Build and deploy your app
- Give you a URL like: `https://yourname-swing-screener-app-xxxxx.streamlit.app`

**This usually takes 3-5 minutes for the first deployment.**

#### 5E — Bookmark on Mobile
1. Open the Streamlit URL on your phone
2. On iPhone: Tap Share → "Add to Home Screen"
3. On Android: Tap ⋮ menu → "Add to Home Screen"
4. Now you have a shortcut that works like an app! 📱

---

### STEP 6 — How to Use the App

1. **Open the app** via your Streamlit URL or localhost
2. **Adjust filters** in the left sidebar:
   - **Min Score**: Keep at 12 for good setups, raise to 14 for the best ones
   - **RSI Range**: 50-70 is the sweet spot (momentum + not overbought)
   - **Volume Multiplier**: 1.5x means 50% higher volume than average
   - **Max Risk %**: 5% means stop loss is max 5% below entry
3. **Click "🚀 Run Screener"**
4. Wait 1-2 minutes for first scan (instant on repeat within 4 hours)
5. **Read the results:**
   - 🟢 Green score = Strong setup (14+/16)
   - 🟡 Yellow score = Good setup (12-13/16)
   - Click **"Download Results as CSV"** to save results
6. **Click any stock's expander** to see why it passed

---

## 📊 Understanding the Results

| Column | Meaning |
|--------|---------|
| Score /16 | Higher = better setup. 16 = perfect score |
| RSI | 50-70 = ideal momentum zone |
| Vol Ratio | 1.5x = volume is 50% above average |
| ADX | >20 = stock is trending, not sideways |
| Entry ₹ | Last closing price = your entry price |
| Stop Loss ₹ | Lowest low of last 5 candles = where to exit if wrong |
| Target ₹ | Entry + 2.5x risk = minimum 1:2.5 reward |
| Risk % | (Entry - Stop) / Entry. Keep below 5% |
| Reward % | (Target - Entry) / Entry |
| RR Ratio | Reward ÷ Risk. Always ≥ 2.5x here |

---

## ⚠️ Disclaimer

This app is for **educational purposes only**. It is **NOT SEBI registered investment advice**. All signals are based on historical data. Past performance does not guarantee future results. Always do your own research before trading. The creator is not responsible for any financial losses.

---

## 🛠️ Tech Stack

- **Python 3.11**
- **Streamlit 1.35** — Web UI
- **yfinance** — Stock data (free, EOD)
- **pandas-ta** — Technical indicators
- **pandas / numpy** — Data processing

---

*Built for personal use. Free and open source.*