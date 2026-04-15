TEMPLATE = {
    "id": "momentum",
    "name": "动量策略",
    "description": "基于价格动量信号进行交易。当近期涨幅超过阈值时买入，跌幅超过阈值时卖出。",
    "category": "动量",
    "code": '''def strategy(prices, capital):
    """
    Momentum Strategy
    Buy when recent return exceeds threshold, sell when it drops below.
    """
    lookback = 10
    buy_threshold = 0.03
    sell_threshold = -0.02
    position = 0
    cash = capital
    equity_curve = []

    closes = [p["close"] for p in prices]

    for i in range(len(prices)):
        if i < lookback:
            equity_curve.append(capital)
            continue

        momentum = (closes[i] - closes[i - lookback]) / closes[i - lookback]

        if momentum > buy_threshold and position == 0:
            position = int(cash / closes[i])
            cash -= position * closes[i]
        elif momentum < sell_threshold and position > 0:
            cash += position * closes[i]
            position = 0

        equity = cash + position * closes[i]
        equity_curve.append(equity)

    return equity_curve
''',
}
