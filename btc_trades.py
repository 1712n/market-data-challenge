import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("eth-btc-trades.csv", sep=",")

df['timestamp'] = pd.to_datetime(df['timestamp'])


df = df.drop_duplicates()

df = df[(df['price'] > 0) & (df['size'] > 0)]

print(df.info())
print(df.head())

df = df.reset_index(drop=True)


print(df[['price', 'size']].describe())

Q1_size = df['size'].quantile(0.25)
Q3_size = df['size'].quantile(0.75)
IQR_size = Q3_size - Q1_size
print(IQR_size)
lower_size = Q1_size - 1.5 * IQR_size
upper_size = Q3_size + 1.5 * IQR_size


anomalies = (df['size'] < lower_size) | (df['size'] > upper_size)
print(anomalies)


plt.figure(figsize=(10, 6))
sns.boxplot(x=df['size'])
plt.title("Boxplot of Trades by Size (Anomalies Highlighted)")
plt.xlabel("Trade Size")
plt.show()


plt.figure(figsize=(12, 6))
plt.scatter(df['timestamp'], df['size'], c=anomalies.map({True:'red', False:'blue'}), alpha=0.6)
plt.title("Trades by Size (Red = Anomalies)")
plt.xlabel("Timestamp")
plt.ylabel("Trade Size")
plt.show()
