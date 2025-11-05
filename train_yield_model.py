# backend/ml/train_yield_model.py

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
import tensorflow as tf

# --- Load data ---
df = pd.read_csv("FINAL_DATASET_cleaned.csv")
target_col = 'Yield'
categorical_columns = ['State', 'District', 'Crop', 'Season']

# One-hot encode
X = pd.get_dummies(df.drop(columns=[target_col]), columns=categorical_columns)
y = df[target_col]

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Scale for NN
scaler = MinMaxScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Random Forest
rf_model = RandomForestRegressor(n_estimators=200, random_state=42)
rf_model.fit(X_train, y_train)
joblib.dump(rf_model, "../models/yield_model/yield_rf_model.pkl")

# Neural Network
nn_model = Sequential([
    Dense(64, activation='relu', input_shape=(X_train_scaled.shape[1],)),
    Dropout(0.2),
    Dense(32, activation='relu'),
    Dense(1)
])
nn_model.compile(optimizer='adam', loss='mse')
nn_model.fit(X_train_scaled, y_train, epochs=10, batch_size=512, validation_split=0.1,
             callbacks=[EarlyStopping(patience=3, restore_best_weights=True)])
nn_model.save("../models/yield_model/yield_nn_model.keras")

# Save scaler and weights
joblib.dump(scaler, "../models/yield_model/yield_scaler.pkl")
with open("../models/yield_model/yield_hybrid_weights.txt", "w") as f:
    f.write("RF_WEIGHT=0.6\nNN_WEIGHT=0.4")

print("✅ Yield model training complete and files saved!")

