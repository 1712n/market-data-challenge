import pandas as pd
import ast
import matplotlib.pyplot as plt


trades = pd.read_csv('eth-btc-trades.csv', parse_dates=['timestamp'])


orderbooks = pd.read_csv('eth-btc-orderbooks.csv', parse_dates=['timestamp'])


orderbooks['asks'] = orderbooks['asks'].apply(ast.literal_eval)
orderbooks['bids'] = orderbooks['bids'].apply(ast.literal_eval)

print(trades.head())
print(orderbooks.head())

# Гистограмма распределения объёмов сделок
plt.hist(trades['size'], bins=50)
plt.title('Trade Volume Distribution')
plt.xlabel('Volume')
plt.ylabel('Frequency')
plt.show()

# Соотношение сделок BUY и SELL
print(trades['side'].value_counts())

# Временной график количества сделок за минуту
trades.set_index('timestamp', inplace=True)
volume_per_min = trades.resample('1T').size()
plt.plot(volume_per_min)
plt.title('Number of trades per minute')
plt.xlabel('Time')
plt.ylabel('Number of trades')
plt.show()


wash_trades = trades.groupby(['price', 'size', 'side']).filter(lambda x: len(x) > 5)
print("Suspicious repeated trades (wash trading):")
print(wash_trades)


spikes = volume_per_min[volume_per_min > volume_per_min.quantile(0.99)]
print(f"Suspicious repeated trades:\n{spikes}")


def average_orderbook_depth(orderbook, side):
    sizes = []
    for orders in orderbook[side]:
        sizes.append(sum([order['size'] for order in orders]))
    return pd.Series(sizes).mean()

avg_asks = average_orderbook_depth(orderbooks, 'asks')
avg_bids = average_orderbook_depth(orderbooks, 'bids')
print(f"Average ask depth: {avg_asks}")
print(f"Average bid depth: {avg_bids}")

snapshot = orderbooks.iloc[0]
ask_prices = [order['price'] for order in snapshot['asks']]
ask_sizes = [order['size'] for order in snapshot['asks']]
bid_prices = [order['price'] for order in snapshot['bids']]
bid_sizes = [order['size'] for order in snapshot['bids']]

plt.barh(ask_prices, ask_sizes, color='red', label='Asks')
plt.barh(bid_prices, bid_sizes, color='green', label='Bids')
plt.title('Order book depth')
plt.xlabel('Volume')
plt.ylabel('Price')
plt.legend()
plt.show()



