# Sample script for Linear Regression prediction and anomaly detection
import pandas as pd
from sklearn.linear_model import LinearRegression
import MySQLdb

db = MySQLdb.connect("localhost", "root", "yourpassword", "inventorydb")
df = pd.read_sql("SELECT product_id, date, quantity FROM Transactions WHERE type='sale'", db)

# Demand Prediction (weekly sales)
grouped = df.groupby(['product_id', pd.Grouper(key='date', freq='W')])['quantity'].sum().reset_index()
for pid in grouped['product_id'].unique():
    df_pid = grouped[grouped['product_id'] == pid]
    X = df_pid['date'].view(int).values.reshape(-1,1)
    y = df_pid['quantity'].values
    if len(X) > 1:
        model = LinearRegression()
        model.fit(X, y)
        pred = model.predict([[pd.Timestamp.now().view(int)]])
        print(f"Predicted demand for Product {pid}: {int(pred[0])}")

# Anomaly check (>2x avg)
avg = df.groupby('product_id')['quantity'].mean()
df['anomaly_flag'] = df.apply(lambda r: r['quantity'] > (2 * avg.get(r['product_id'], 0)), axis=1)
