import pandas as pd
import numpy as np
import ast
from sklearn.ensemble import IsolationForest
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("eth-btc-orderbooks.csv", sep=",")

df['timestamp'] = pd.to_datetime(df['timestamp'])
df['asks'] = df['asks'].apply(ast.literal_eval)
df['bids'] = df['bids'].apply(ast.literal_eval)

def extract_features(asks, bids):
    ask_prices = np.array([a['price'] for a in asks])
    ask_sizes  = np.array([a['size']  for a in asks])
    bid_prices = np.array([b['price'] for b in bids])
    bid_sizes  = np.array([b['size']  for b in bids])

    return pd.Series({

        'best_ask': ask_prices.min(),
        'best_bid': bid_prices.max(),
        'spread': ask_prices.min() - bid_prices.max(),
        'ask_sum': ask_sizes.sum(),
        'bid_sum': bid_sizes.sum(),
        'ask_max': ask_sizes.max(),
        'bid_max': bid_sizes.max(),
        'ask_levels': len(asks),
        'bid_levels': len(bids),
        'imbalance': bid_sizes.sum() / (ask_sizes.sum() + 1e-9)
    })

features = df.apply(lambda r: extract_features(r['asks'], r['bids']),axis=1)
features = pd.concat([df['timestamp'].reset_index(drop=True), features], axis=1)
features = features.drop_duplicates()


iso = IsolationForest(contamination=0.05, random_state=42)
numeric_features = features.drop(columns=['timestamp'])
iso.fit(numeric_features)
features['anomaly'] = iso.predict(numeric_features)
anomalies = features[features['anomaly'] == -1]


numeric_cols = features.drop(columns=['timestamp', 'anomaly']).columns
for col in numeric_cols:
    Q1 = features[col].quantile(0.25)
    Q3 = features[col].quantile(0.75)
    IQR = Q3 - Q1
    outliers = features[(features[col] < Q1 - 1.5*IQR) | (features[col] > Q3 + 1.5*IQR)]
    print(f"{col}: {len(outliers)} potential outliers")

columns_to_plot = ['ask_sum', 'bid_sum', 'ask_max', 'imbalance']

plt.figure(figsize=(12, 8))
for i, col in enumerate(columns_to_plot, 1):
    plt.subplot(2, 2, i)
    sns.boxplot(x=features[col])
    plt.title(f'Boxplot of {col}', fontsize=12)
    plt.xlabel(col)

plt.tight_layout()
plt.show()
