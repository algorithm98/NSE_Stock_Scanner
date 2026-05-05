# NSE Stock Scanner

A Python-based stock scanner for NSE (National Stock Exchange) that identifies top gainers and losers before the Indian market opens.

## Features

### CLI Version (`advanced_scanner.py`)
- **Real-time Data**: Fetches live market data from Yahoo Finance
- **Top Gainers/Losers**: Shows top 10 gainers and losers with detailed analysis
- **Movement Analysis**: Explains reasons for stock movements based on:
  - Price change percentage
  - Trading volume
  - Gap-up/gap-down openings
  - News updates
- **Pre-Market Analysis**: Run before 9:15 AM IST to get market insights
- **50 Nifty Stocks**: Covers major NSE stocks

### Web Dashboard (`app.py`)
- **Interactive Dashboard**: Modern web interface with real-time updates
- **Visual Charts**: Bar charts comparing top gainers vs losers
- **Summary Statistics**: Quick overview of market sentiment
- **Auto-Refresh**: Updates every 60 seconds automatically
- **Responsive Design**: Works on desktop and mobile devices
- **Detailed Stock Cards**: Hover effects and detailed analysis for each stock

## Installation

1. Ensure Python 3.7+ is installed
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### CLI Version
Double-click `run_scanner.bat` or run:
```bash
python advanced_scanner.py
```

### Web Dashboard
Double-click `run_dashboard.bat` or run:
```bash
python app.py
```
Then open your browser and navigate to: `http://localhost:5000`

### Best Time to Run
- **Before market opens**: 8:00 AM - 9:00 AM IST
- **During market hours**: 9:15 AM - 3:30 PM IST
- **After market closes**: 3:30 PM onwards (shows last trading day data)

## Output Includes

### CLI Version
1. **Top 10 Gainers**: Symbol, price, change%, volume, analysis
2. **Top 10 Losers**: Symbol, price, change%, volume, analysis
3. **Detailed Analysis**: For top 5 gainers and losers with:
   - Price details
   - Previous close
   - Day's range
   - Reasons for movement (volume, news, gaps)

### Web Dashboard
1. **Summary Statistics**: Total gainers, losers, market sentiment
2. **Interactive Charts**: Visual comparison of top movers
3. **Stock Cards**: Detailed cards with hover effects
4. **Real-time Updates**: Auto-refreshes every 60 seconds
5. **Market Status**: Live indicator (Open/Closed)

## Dependencies

- yfinance: Yahoo Finance API
- pandas: Data manipulation
- requests: HTTP requests
- pytz: Timezone handling
- flask: Web framework for dashboard

## Notes

- Data is fetched from Yahoo Finance with a slight delay
- Stock symbols are verified NSE listings
- Works on Windows (batch files included)
- For pre-market analysis, run before 9:15 AM IST
- Web dashboard runs on `http://localhost:5000`

## Sample Output

### CLI
```
================================================================================
                    NSE STOCK SCANNER - PRE-MARKET ANALYSIS                     
                     Wednesday, May 06, 2026 | 01:16 AM IST                     
                             Market Status: CLOSED                              
================================================================================

TOP 10 GAINERS
Symbol        Price    Change%    Volume      Analysis
RELIANCE      2456.70   +2.34%    15.2M      [UP] Significant gain >5%
```

### Web Dashboard
- Opens in browser at `http://localhost:5000`
- Shows interactive charts and real-time stock data
- Auto-refreshes every 60 seconds
