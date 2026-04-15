TEMPLATE = {
    "id": "ma_cross",
    "name": "均线交叉策略",
    "description": "当短期均线上穿长期均线时买入，下穿时卖出。经典的趋势跟踪策略。",
    "category": "趋势跟踪",
    "code": '''def strategy(prices, capital):
    """
    Moving Average Crossover Strategy
    Buy when short MA crosses above long MA, sell when crosses below.
    """
    short_window = 5
    long_window = 20
    position = 0
    cash = capital
    equity_curve = []

    closes = [p["close"] for p in prices]

    for i in range(len(prices)):
        if i < long_window:
            equity_curve.append(capital)
            continue

        short_ma = sum(closes[i - short_window:i]) / short_window
        long_ma = sum(closes[i - long_window:i]) / long_window

        prev_short_ma = sum(closes[i - short_window - 1:i - 1]) / short_window
        prev_long_ma = sum(closes[i - long_window - 1:i - 1]) / long_window

        # Golden cross: buy
        if prev_short_ma <= prev_long_ma and short_ma > long_ma and position == 0:
            position = int(cash / closes[i])
            cash -= position * closes[i]

        # Death cross: sell
        elif prev_short_ma >= prev_long_ma and short_ma < long_ma and position > 0:
            cash += position * closes[i]
            position = 0

        equity = cash + position * closes[i]
        equity_curve.append(equity)

    return equity_curve
''',
}
