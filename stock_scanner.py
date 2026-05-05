import yfinance as yf
import pandas as pd
import requests
from datetime import datetime, timedelta
import pytz
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

class NSEStockScanner:
    def __init__(self):
        self.nse_stocks = [
            'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'HINDUNILVR.NS',
            'ICICIBANK.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'ITC.NS', 'KOTAKBANK.NS',
            'LT.NS', 'AXISBANK.NS', 'HCLTECH.NS', 'BAJFINANCE.NS', 'ASIANPAINT.NS',
            'MARUTI.NS', 'TITAN.NS', 'SUNPHARMA.NS', 'NTPC.NS', 'POWERGRID.NS',
            'TATAMOTORS.NS', 'ULTRACEMCO.NS', 'ADANIPORTS.NS', 'WIPRO.NS', 'TECHM.NS',
            'BAJAJFINSV.NS', 'HDFCLIFE.NS', 'SBILIFE.NS', 'DIVISLAB.NS', 'DRREDDY.NS',
            'BRITANNIA.NS', 'EICHERMOT.NS', 'HEROMOTOCO.NS', 'BAJAJ-AUTO.NS', 'TATACONSUM.NS',
            'GRASIM.NS', 'JSWSTEEL.NS', 'TATASTEEL.NS', 'HINDALCO.NS', 'COALINDIA.NS',
            'BPCL.NS', 'IOC.NS', 'GAIL.NS', 'ONGC.NS', 'SHREECEM.NS',
            'M&M.NS', 'APOLLOHOSP.NS', 'CIPLA.NS', 'PIDILITIND.NS', 'DABUR.NS'
        ]
        self.india_tz = pytz.timezone('Asia/Kolkata')
        
    def get_previous_trading_day(self):
        now = datetime.now(self.india_tz)
        if now.weekday() == 0:
            return now - timedelta(days=3)
        elif now.weekday() == 6:
            return now - timedelta(days=2)
        return now - timedelta(days=1)
    
    def fetch_stock_data(self, symbol):
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="5d")
            if hist.empty or len(hist) < 2:
                return None
            
            prev_close = hist['Close'].iloc[-2]
            current_close = hist['Close'].iloc[-1]
            change_pct = ((current_close - prev_close) / prev_close) * 100
            
            return {
                'symbol': symbol.replace('.NS', ''),
                'company': ticker.info.get('longName', symbol),
                'prev_close': round(prev_close, 2),
                'current_close': round(current_close, 2),
                'change_pct': round(change_pct, 2),
                'volume': int(hist['Volume'].iloc[-1]),
                'sector': ticker.info.get('sector', 'N/A')
            }
        except Exception as e:
            return None
    
    def scan_all_stocks(self):
        print("Scanning NSE stocks...")
        results = []
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            future_to_stock = {executor.submit(self.fetch_stock_data, stock): stock for stock in self.nse_stocks}
            for future in as_completed(future_to_stock):
                result = future.result()
                if result:
                    results.append(result)
        
        return results
    
    def get_news_for_stock(self, symbol):
        try:
            ticker = yf.Ticker(symbol + '.NS')
            news = ticker.news
            if news and len(news) > 0:
                return [n.get('title', '') for n in news[:3]]
            return []
        except:
            return []
    
    def analyze_reason(self, stock_data):
        reasons = []
        change = stock_data['change_pct']
        volume = stock_data['volume']
        sector = stock_data['sector']
        
        if abs(change) > 5:
            reasons.append("Significant price movement (>5%)")
        elif abs(change) > 3:
            reasons.append("Moderate price movement (>3%)")
        
        if volume > 10000000:
            reasons.append("High trading volume")
        
        if sector:
            sector_trends = {
                'Technology': 'IT sector movement',
                'Financial Services': 'Banking/Finance sector trend',
                'Energy': 'Energy sector development',
                'Consumer Defensive': 'FMCG sector activity',
                'Automotive': 'Auto sector updates',
                'Healthcare': 'Pharma/Healthcare news'
            }
            if sector in sector_trends:
                reasons.append(sector_trends[sector])
        
        news = self.get_news_for_stock(stock_data['symbol'])
        if news:
            reasons.extend(news[:2])
        
        return reasons if reasons else ["Regular market movement"]
    
    def generate_report(self):
        results = self.scan_all_stocks()
        
        if not results:
            print("No data available")
            return
        
        sorted_results = sorted(results, key=lambda x: x['change_pct'], reverse=True)
        
        gainers = sorted_results[:10]
        losers = sorted_results[-10:][::-1]
        
        print("\n" + "="*80)
        print(f"NSE STOCK SCANNER REPORT - {datetime.now(self.india_tz).strftime('%Y-%m-%d %H:%M IST')}")
        print("="*80)
        
        print("\nTOP 10 GAINERS")
        print("-"*80)
        print(f"{'Symbol':<15} {'Company':<30} {'Change%':>10} {'Price':>10} {'Reasons'}")
        print("-"*80)
        
        for stock in gainers:
            reasons = self.analyze_reason(stock)
            reason_str = "; ".join(reasons[:2])
            print(f"{stock['symbol']:<15} {stock['company'][:30]:<30} {stock['change_pct']:>9.2f}% {stock['current_close']:>10.2f} {reason_str[:50]}")
        
        print("\nTOP 10 LOSERS")
        print("-"*80)
        print(f"{'Symbol':<15} {'Company':<30} {'Change%':>10} {'Price':>10} {'Reasons'}")
        print("-"*80)
        
        for stock in losers:
            reasons = self.analyze_reason(stock)
            reason_str = "; ".join(reasons[:2])
            print(f"{stock['symbol']:<15} {stock['company'][:30]:<30} {stock['change_pct']:>9.2f}% {stock['current_close']:>10.2f} {reason_str[:50]}")
        
        print("\n" + "="*80)
        print("Note: Data fetched from Yahoo Finance. Reasons based on news and volume analysis.")
        print("="*80)
        
        return gainers, losers

if __name__ == "__main__":
    scanner = NSEStockScanner()
    scanner.generate_report()
