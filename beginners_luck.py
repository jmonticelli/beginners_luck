#!/bin/env python3
import yfinance as yf

import argparse
from datetime import datetime

class TickerQuery():
    def __init__(self):
        self.ticker = None
        self.data = None


# For an interactive python experience
ctx = TickerQuery()

def lookup_ticker(ticker : str, start : datetime, end : datetime = None, interval : str = "1h"):
    ctx.ticker= yf.Ticker(ticker)
    ctx.data = yf.download(ticker, interval = interval, start=start, end=end)

    if start and not end:
        end = datetime.now()


def analyze_day(ctx : TickerQuery, target : float, start_at_hour : int = 0):

    day_data = {}

    for series in ctx.data.iterrows():
        ts = series[0]

        if ts.hour >= start_at_hour:

            if ts.date() not in day_data:
                day_data[ts.date()] = {'start': {'timestamp': ts, 'close': float(series[1]['Close'].iloc[0])},
                                       'first_target': None}
                continue

            data = day_data[ts.date()]

            if data['first_target']:
                continue

            close = float(series[1]['Close'].iloc[0])
            low = float(series[1]['Low'].iloc[0])
            high = float(series[1]['High'].iloc[0])

            start_price = data['start']['close']
            target_price = start_price * target

            if target >= 1.0:
                if high >= target_price:
                    data["first_target"] = {"timestamp": ts, "target_price": target_price, "close": close, "max": high, "max_type": "High"}
            elif target < 1.0:
                if close <= target_price:
                    data["first_target"] = {"timestamp": ts, "target_price": target_price, "close": close, "max": low, "max_type": "Low"}

    for date, data in day_data.items():
        start_ts = data['start']['timestamp']
        start_close = data['start']['close']
        if data['first_target'] is None:
            print(f"{start_ts} Did not hit target ")
        else:
            target_price = data['first_target']['target_price']
            target_ts = data['first_target']['timestamp']
            target_close = data['first_target']['close']
            target_max = data['first_target']['max']
            target_max_type = data['first_target']['max_type']
            print(f"{start_ts} Close: {start_close:.2f} => {target_ts} Close: {target_close:.2f} {target_max_type}: {target_max:.2f} (Hits target {target} @ {target_price:.2f})")


