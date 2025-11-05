# backend/ml/train_irrigation_model.py

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
import joblib

df = pd.read_csv("FINAL_DATASET_cleaned.csv")

RAIN_THRESHOLD = 800
TEMP_THRESHOLD = 18
HUMIDITY_THRESHOLD = 55

df['Irrigation_Alert'] = (
    (df['total_rainfall_mm'] < RAIN_THRESHOLD) |
    ((df['AvgTemp_C'] > TEMP_THRESHOLD) & (df['Humidity_perc'] < HUMIDITY_THRESHOLD))
).astype(int)

features = ['AvgTemp_C', 'Humidity_perc', 'total_rainfall_mm']
target = 'Irrigation_Alert'
df = df.dropna(subset=features + [target])

scaler = MinMaxScaler()
df[features] = scaler.fit_transform(df[features])

SEQ_LEN = 5
X, y = [], []
for district, group in df.groupby('District'):
    group = group.sort_values('Crop_Year')
    arr = group[features].values
    arr_y = group[target].values
    for i in range(len(arr) - SEQ_LEN):
        X.append(arr[i:i+SEQ_LEN])
        y.append(arr_y[i+SEQ_LEN])

X = np.array(X)
y = np.array(y)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
class_weights = compute_class_weight('balanced', classes=np.unique(y_train), y=y_train)
class_weight_dict = {0: class_weights[0], 1: class_weights[1]}

model = Sequential([
    LSTM(64, input_shape=(SEQ_LEN, len(features))),
    Dense(32, activation='relu'),
    Dense(16, activation='relu'),
    Dense(1, activation='sigmoid')
])
model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
model.fit(X_train, y_train, epochs=20, batch_size=64, validation_data=(X_test, y_test),
          class_weight=class_weight_dict, verbose=1)

model.save("../models/irrigation_model/irrigation_lstm_model.h5")
joblib.dump(scaler, "../models/irrigation_model/irrigation_scaler.pkl")

print("✅ Irrigation alert model training complete and files saved!")
