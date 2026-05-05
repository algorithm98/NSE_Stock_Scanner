import yfinance as yf
import pandas as pd
import requests
from datetime import datetime, timedelta
import pytz
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

class AdvancedNSEScanner:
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
    
    def scan_parallel(self):
        results = []
        print("Fetching NSE stock data...")
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {executor.submit(self.fetch_stock_details, stock): stock for stock in self.nifty_50}
            for future in as_completed(futures):
                result = future.result()
                if result:
                    results.append(result)
        
        return results
    
    def get_stock_updates(self, symbol):
        try:
            ticker = yf.Ticker(symbol + '.NS')
            news = ticker.news
            updates = []
            
            if news:
                for item in news[:2]:
                    title = item.get('title', '')
                    if title:
                        updates.append(title)
            
            return updates if updates else ["No major news"]
        except:
            return ["News unavailable"]
    
    def analyze_movement_reason(self, stock):
        reasons = []
        change = stock['change_pct']
        volume = stock['volume']
        symbol = stock['symbol']
        
        if change > 0:
            if change > 10:
                reasons.append("[BULL] Strong surge >10%")
            elif change > 5:
                reasons.append("[UP] Significant gain >5%")
            elif change > 2:
                reasons.append("[RISE] Moderate gain >2%")
            else:
                reasons.append("[POS] Positive movement")
        else:
            if change < -10:
                reasons.append("[BEAR] Heavy fall <-10%")
            elif change < -5:
                reasons.append("[DOWN] Significant loss <-5%")
            elif change < -2:
                reasons.append("[FALL] Moderate loss <-2%")
            else:
                reasons.append("[NEG] Slight decline")
        
        if volume > 20000000:
            reasons.append("Very high volume")
        elif volume > 10000000:
            reasons.append("High volume")
        
        if stock['open'] > stock['prev_close'] and change > 0:
            reasons.append("Gap-up opening")
        elif stock['open'] < stock['prev_close'] and change < 0:
            reasons.append("Gap-down opening")
        
        news = self.get_stock_updates(symbol)
        if news and "No major news" not in news[0]:
            reasons.append(f"News: {news[0][:50]}")
        
        return reasons if reasons else ["Regular movement"]
    
    def display_dashboard(self, results):
        now = datetime.now(self.india_tz)
        market_status = self.get_market_status()
        
        sorted_stocks = sorted(results, key=lambda x: x['change_pct'], reverse=True)
        
        gainers = [s for s in sorted_stocks if s['change_pct'] > 0]
        losers = [s for s in sorted_stocks if s['change_pct'] < 0]
        flat = [s for s in sorted_stocks if abs(s['change_pct']) <= 0.5]
        
        print("\n" + "=" * 80)
        print(f"{'NSE STOCK SCANNER - PRE-MARKET ANALYSIS':^80}")
        print(f"{now.strftime('%A, %B %d, %Y | %I:%M %p IST'):^80}")
        print(f"{'Market Status: ' + market_status:^80}")
        print("=" * 80)
        
        print("\n" + "-" * 80)
        print(f"{'TOP 10 GAINERS':^80}")
        print("-" * 80)
        print(f"{'Symbol':<12} {'Price':>10} {'Change%':>10} {'Volume':>12} {'Analysis'}")
        print("-" * 80)
        
        for stock in gainers[:10]:
            reasons = self.analyze_movement_reason(stock)
            reason = reasons[0] if reasons else "Regular"
            vol_m = stock['volume'] / 1000000
            print(f"{stock['symbol']:<12} {stock['current']:>10.2f} {stock['change_pct']:>9.2f}% {vol_m:>12.1f}M {reason}")
        
        print("\n" + "-" * 80)
        print(f"{'TOP 10 LOSERS':^80}")
        print("-" * 80)
        print(f"{'Symbol':<12} {'Price':>10} {'Change%':>10} {'Volume':>12} {'Analysis'}")
        print("-" * 80)
        
        for stock in losers[:10]:
            reasons = self.analyze_movement_reason(stock)
            reason = reasons[0] if reasons else "Regular"
            vol_m = stock['volume'] / 1000000
            print(f"{stock['symbol']:<12} {stock['current']:>10.2f} {stock['change_pct']:>9.2f}% {vol_m:>12.1f}M {reason}")
        
        print("\n" + "-" * 80)
        print(f"{'DETAILED ANALYSIS - TOP MOVERS':^80}")
        print("-" * 80)
        
        print("\nTOP 5 GAINERS ANALYSIS:")
        for stock in gainers[:5]:
            print(f"\n{stock['symbol']} | Price: Rs.{stock['current']} | Change: {stock['change_pct']:+.2f}%")
            print(f"  Previous Close: Rs.{stock['prev_close']} | Day Range: Rs.{stock['day_low']} - Rs.{stock['day_high']}")
            reasons = self.analyze_movement_reason(stock)
            print("  Reasons:")
            for reason in reasons[:3]:
                print(f"    - {reason}")
        
        print("\nTOP 5 LOSERS ANALYSIS:")
        for stock in losers[:5]:
            print(f"\n{stock['symbol']} | Price: Rs.{stock['current']} | Change: {stock['change_pct']:+.2f}%")
            print(f"  Previous Close: Rs.{stock['prev_close']} | Day Range: Rs.{stock['day_low']} - Rs.{stock['day_high']}")
            reasons = self.analyze_movement_reason(stock)
            print("  Reasons:")
            for reason in reasons[:3]:
                print(f"    - {reason}")
        
        print("\n" + "=" * 80)
        print(f"SUMMARY: {len(gainers)} Gainers | {len(losers)} Losers | {len(flat)} Flat")
        print(f"MARKET SENTIMENT: {'BULLISH' if len(gainers) > len(losers) else 'BEARISH'}")
        print(f"DATA SOURCE: Yahoo Finance")
        print(f"NOTE: Run before market opens (9:15 AM IST) for pre-market analysis")
        print("=" * 80 + "\n")
    
    def run(self):
        results = self.scan_parallel()
        if results:
            print(f"\nFetched data for {len(results)} stocks")
            self.display_dashboard(results)
        else:
            print("Failed to fetch market data. Check internet connection.")

if __name__ == "__main__":
    scanner = AdvancedNSEScanner()
    scanner.run()
