from flask import Flask, render_template, jsonify
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import pytz
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import json

app = Flask(__name__)

class NSEStockScanner:
    def __init__(self):
        self.nifty_50 = [
            'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'ICICIBANK.NS',
            'HINDUNILVR.NS', 'ITC.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'BAJFINANCE.NS',
            'HCLTECH.NS', 'KOTAKBANK.NS', 'LT.NS', 'AXISBANK.NS', 'ASIANPAINT.NS',
            'MARUTI.NS', 'TITAN.NS', 'SUNPHARMA.NS', 'BAJAJFINSV.NS', 'WIPRO.NS',
            'ULTRACEMCO.NS', 'NTPC.NS', 'TECHM.NS', 'POWERGRID.NS', 'M&M.NS',
            'TATASTEEL.NS', 'GRASIM.NS', 'ADANIPORTS.NS', 'JSWSTEEL.NS', 'HINDALCO.NS',
            'COALINDIA.NS', 'IOC.NS', 'BPCL.NS', 'GAIL.NS', 'ONGC.NS',
            'SHREECEM.NS', 'DABUR.NS', 'BRITANNIA.NS', 'DRREDDY.NS', 'CIPLA.NS',
            'DIVISLAB.NS', 'APOLLOHOSP.NS', 'TATACONSUM.NS', 'BAJAJ-AUTO.NS', 'HEROMOTOCO.NS',
            'EICHERMOT.NS', 'INDUSINDBK.NS', 'BANKBARODA.NS', 'PNB.NS', 'CANBK.NS'
        ]
        self.india_tz = pytz.timezone('Asia/Kolkata')
    
    def get_market_status(self):
        now = datetime.now(self.india_tz)
        current_time = now.time()
        market_open = datetime.strptime('09:15', '%H:%M').time()
        market_close = datetime.strptime('15:30', '%H:%M').time()
        
        if now.weekday() >= 5:
            return "CLOSED (Weekend)"
        elif market_open <= current_time <= market_close:
            return "OPEN"
        else:
            return "CLOSED"
    
    def fetch_stock_details(self, symbol):
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="5d")
            
            if hist.empty or len(hist) < 2:
                return None
            
            prev_close = float(hist['Close'].iloc[-2])
            current_close = float(hist['Close'].iloc[-1])
            
            if prev_close == 0:
                return None
            
            change_pct = ((current_close - prev_close) / prev_close) * 100
            
            try:
                info = ticker.info
                name = info.get('longName', symbol)
                sector = info.get('sector', 'N/A')
            except:
                name = symbol
                sector = 'N/A'
            
            return {
                'symbol': symbol.replace('.NS', ''),
                'name': name,
                'sector': sector,
                'prev_close': round(prev_close, 2),
                'current': round(current_close, 2),
                'change_pct': round(change_pct, 2),
                'change_amt': round(current_close - prev_close, 2),
                'day_high': round(float(hist['High'].iloc[-1]), 2),
                'day_low': round(float(hist['Low'].iloc[-1]), 2),
                'open': round(float(hist['Open'].iloc[-1]), 2),
                'volume': int(hist['Volume'].iloc[-1])
            }
        except Exception as e:
            return None
    
    def scan_all_stocks(self):
        results = []
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {executor.submit(self.fetch_stock_details, stock): stock for stock in self.nifty_50}
            for future in as_completed(futures):
                result = future.result()
                if result:
                    results.append(result)
        
        return results
    
    def get_analysis(self, stock):
        reasons = []
        change = stock['change_pct']
        volume = stock['volume']
        
        if change > 0:
            if change > 10:
                reasons.append("Strong bullish momentum (>10%)")
            elif change > 5:
                reasons.append("Significant upward movement (>5%)")
            elif change > 2:
                reasons.append("Moderate gains (>2%)")
            else:
                reasons.append("Positive movement")
        else:
            if change < -10:
                reasons.append("Heavy selling pressure (<-10%)")
            elif change < -5:
                reasons.append("Significant decline (<-5%)")
            elif change < -2:
                reasons.append("Moderate losses (<-2%)")
            else:
                reasons.append("Slight decline")
        
        if volume > 20000000:
            reasons.append("Very high volume activity")
        elif volume > 10000000:
            reasons.append("High trading volume")
        
        if stock['open'] > stock['prev_close'] and change > 0:
            reasons.append("Gap-up opening sustained")
        elif stock['open'] < stock['prev_close'] and change < 0:
            reasons.append("Gap-down opening sustained")
        
        return reasons

scanner = NSEStockScanner()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stocks')
def get_stocks():
    results = scanner.scan_all_stocks()
    sorted_stocks = sorted(results, key=lambda x: x['change_pct'], reverse=True)
    
    gainers = [s for s in sorted_stocks if s['change_pct'] > 0][:10]
    losers = [s for s in sorted_stocks if s['change_pct'] < 0][:10]
    
    for stock in gainers + losers:
        stock['analysis'] = scanner.get_analysis(stock)
    
    return jsonify({
        'timestamp': datetime.now(scanner.india_tz).strftime('%Y-%m-%d %H:%M:%S IST'),
        'market_status': scanner.get_market_status(),
        'gainers': gainers,
        'losers': losers,
        'total_stocks': len(results)
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
