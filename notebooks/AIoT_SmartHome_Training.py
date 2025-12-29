# 🏠 AIoT Smart Home - AI/ML Training & Simulation Notebook
# =========================================================
# This notebook trains AI models for smart home automation,
# simulates IoT devices, and tests the prediction system.

# ============================================
# 📦 CELL 1: Setup & Install Dependencies
# ============================================
!pip install -q numpy pandas scikit-learn tensorflow matplotlib seaborn
!pip install -q fastapi uvicorn paho-mqtt redis asyncio-mqtt

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import random
import json
import warnings
warnings.filterwarnings('ignore')

print("✅ Dependencies installed successfully!")

# ============================================
# 📊 CELL 2: Generate Synthetic Smart Home Data
# ============================================
"""
Generate realistic smart home usage data for training AI models.
Simulates devices with user behavior patterns.
"""

class SmartHomeDataGenerator:
    """Generate synthetic data for smart home devices."""
    
    def __init__(self, num_days=90, num_devices=5):
        self.num_days = num_days
        self.num_devices = num_devices
        self.devices = [
            {"id": "device_1", "name": "Living Room AC", "type": "hvac", "power": 1500},
            {"id": "device_2", "name": "Bedroom Light", "type": "light", "power": 60},
            {"id": "device_3", "name": "Kitchen Appliances", "type": "plug", "power": 800},
            {"id": "device_4", "name": "TV", "type": "plug", "power": 150},
            {"id": "device_5", "name": "Water Heater", "type": "plug", "power": 2000},
        ]
        
        # Define usage patterns (probability of being ON at each hour)
        self.patterns = {
            "device_1": {  # AC - evening usage
                "weekday": [0.1]*6 + [0.3]*2 + [0.1]*10 + [0.8]*4 + [0.5]*2,
                "weekend": [0.2]*8 + [0.5]*8 + [0.8]*4 + [0.5]*4
            },
            "device_2": {  # Bedroom Light - morning & night
                "weekday": [0.1]*6 + [0.8]*2 + [0.1]*12 + [0.9]*3 + [0.1]*1,
                "weekend": [0.1]*8 + [0.3]*4 + [0.1]*6 + [0.9]*4 + [0.1]*2
            },
            "device_3": {  # Kitchen - meal times
                "weekday": [0.0]*6 + [0.9]*2 + [0.2]*4 + [0.8]*2 + [0.2]*5 + [0.9]*3 + [0.1]*2,
                "weekend": [0.0]*8 + [0.9]*2 + [0.3]*2 + [0.8]*2 + [0.3]*4 + [0.9]*3 + [0.1]*3
            },
            "device_4": {  # TV - evening entertainment
                "weekday": [0.0]*6 + [0.2]*2 + [0.0]*10 + [0.9]*5 + [0.1]*1,
                "weekend": [0.0]*9 + [0.5]*5 + [0.3]*2 + [0.9]*6 + [0.2]*2
            },
            "device_5": {  # Water Heater - morning
                "weekday": [0.0]*5 + [0.95]*2 + [0.1]*17,
                "weekend": [0.0]*7 + [0.95]*2 + [0.1]*15
            }
        }
    
    def generate_data(self):
        """Generate usage data for all devices."""
        all_data = []
        start_date = datetime.now() - timedelta(days=self.num_days)
        
        for device in self.devices:
            device_id = device["id"]
            pattern = self.patterns[device_id]
            
            for day in range(self.num_days):
                current_date = start_date + timedelta(days=day)
                is_weekend = current_date.weekday() >= 5
                day_pattern = pattern["weekend"] if is_weekend else pattern["weekday"]
                
                for hour in range(24):
                    # Add some randomness to the pattern
                    base_prob = day_pattern[hour]
                    prob = base_prob + random.gauss(0, 0.1)
                    prob = max(0, min(1, prob))
                    
                    is_on = random.random() < prob
                    
                    # Generate power readings
                    if is_on:
                        power = device["power"] * (0.8 + random.random() * 0.4)
                    else:
                        power = random.random() * 5  # Standby power
                    
                    all_data.append({
                        "timestamp": current_date.replace(hour=hour),
                        "device_id": device_id,
                        "device_name": device["name"],
                        "device_type": device["type"],
                        "is_on": is_on,
                        "power_watts": round(power, 2),
                        "hour": hour,
                        "day_of_week": current_date.weekday(),
                        "is_weekend": is_weekend
                    })
        
        return pd.DataFrame(all_data)

# Generate data
generator = SmartHomeDataGenerator(num_days=90, num_devices=5)
df = generator.generate_data()

print(f"✅ Generated {len(df):,} data points")
print(f"📅 Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
print(f"🔌 Devices: {df['device_name'].unique().tolist()}")
df.head(10)

# ============================================
# 📈 CELL 3: Data Visualization
# ============================================
"""Visualize usage patterns and energy consumption."""

fig, axes = plt.subplots(2, 3, figsize=(18, 10))

# 1. Usage probability by hour for each device
ax1 = axes[0, 0]
for device in df['device_name'].unique():
    device_df = df[df['device_name'] == device]
    hourly_usage = device_df.groupby('hour')['is_on'].mean()
    ax1.plot(hourly_usage.index, hourly_usage.values, label=device, marker='o', markersize=3)
ax1.set_xlabel('Hour of Day')
ax1.set_ylabel('Usage Probability')
ax1.set_title('Device Usage Patterns by Hour')
ax1.legend(loc='upper left', fontsize=8)
ax1.grid(True, alpha=0.3)

# 2. Total power consumption by hour
ax2 = axes[0, 1]
hourly_power = df[df['is_on']].groupby('hour')['power_watts'].sum() / generator.num_days
ax2.bar(hourly_power.index, hourly_power.values, color='steelblue', alpha=0.7)
ax2.set_xlabel('Hour of Day')
ax2.set_ylabel('Average Power (Watts)')
ax2.set_title('Total Power Consumption by Hour')
ax2.grid(True, alpha=0.3)

# 3. Weekday vs Weekend usage
ax3 = axes[0, 2]
usage_by_type = df.groupby(['is_weekend', 'device_name'])['is_on'].mean().unstack()
usage_by_type.plot(kind='bar', ax=ax3, rot=0)
ax3.set_xlabel('Weekend')
ax3.set_xticklabels(['Weekday', 'Weekend'])
ax3.set_ylabel('Usage Probability')
ax3.set_title('Weekday vs Weekend Usage')
ax3.legend(loc='upper right', fontsize=8)

# 4. Energy consumption by device
ax4 = axes[1, 0]
energy_by_device = df[df['is_on']].groupby('device_name')['power_watts'].sum() / 1000  # kWh
energy_by_device.plot(kind='pie', ax=ax4, autopct='%1.1f%%')
ax4.set_title('Energy Consumption by Device')
ax4.set_ylabel('')

# 5. Heatmap of usage patterns
ax5 = axes[1, 1]
heatmap_data = df.pivot_table(values='is_on', index='day_of_week', columns='hour', aggfunc='mean')
sns.heatmap(heatmap_data, ax=ax5, cmap='YlOrRd', annot=False)
ax5.set_xlabel('Hour of Day')
ax5.set_ylabel('Day of Week')
ax5.set_yticklabels(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'])
ax5.set_title('Overall Usage Heatmap')

# 6. Daily energy consumption trend
ax6 = axes[1, 2]
daily_energy = df[df['is_on']].groupby(df['timestamp'].dt.date)['power_watts'].sum() / 1000
ax6.plot(daily_energy.index, daily_energy.values, color='green', alpha=0.7)
ax6.set_xlabel('Date')
ax6.set_ylabel('Daily Energy (kWh)')
ax6.set_title('Daily Energy Consumption Trend')
ax6.tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.savefig('smart_home_analysis.png', dpi=150)
plt.show()

print("✅ Visualization complete!")

# ============================================
# 🤖 CELL 4: Feature Engineering
# ============================================
"""Prepare features for machine learning models."""

def create_features(df):
    """Create features for ML models."""
    features = df.copy()
    
    # Temporal features
    features['hour_sin'] = np.sin(2 * np.pi * features['hour'] / 24)
    features['hour_cos'] = np.cos(2 * np.pi * features['hour'] / 24)
    features['day_sin'] = np.sin(2 * np.pi * features['day_of_week'] / 7)
    features['day_cos'] = np.cos(2 * np.pi * features['day_of_week'] / 7)
    
    # Time period features
    features['is_morning'] = ((features['hour'] >= 6) & (features['hour'] < 12)).astype(int)
    features['is_afternoon'] = ((features['hour'] >= 12) & (features['hour'] < 18)).astype(int)
    features['is_evening'] = ((features['hour'] >= 18) & (features['hour'] < 22)).astype(int)
    features['is_night'] = ((features['hour'] >= 22) | (features['hour'] < 6)).astype(int)
    
    # Device encoding
    features['device_encoded'] = pd.factorize(features['device_id'])[0]
    
    # Historical features (rolling averages)
    features = features.sort_values(['device_id', 'timestamp'])
    features['usage_last_hour'] = features.groupby('device_id')['is_on'].shift(1).fillna(0)
    features['usage_avg_3h'] = features.groupby('device_id')['is_on'].transform(
        lambda x: x.rolling(3, min_periods=1).mean()
    )
    
    return features

# Create features
df_features = create_features(df)

# Select feature columns
feature_cols = [
    'hour', 'day_of_week', 'is_weekend',
    'hour_sin', 'hour_cos', 'day_sin', 'day_cos',
    'is_morning', 'is_afternoon', 'is_evening', 'is_night',
    'device_encoded', 'usage_last_hour', 'usage_avg_3h'
]

X = df_features[feature_cols].values
y = df_features['is_on'].astype(int).values

print(f"✅ Features created: {len(feature_cols)} features")
print(f"📊 Dataset shape: X={X.shape}, y={y.shape}")
print(f"📈 Class distribution: ON={y.sum():,} ({y.mean()*100:.1f}%), OFF={len(y)-y.sum():,}")

# ============================================
# 🧠 CELL 5: Train Machine Learning Models
# ============================================
"""Train and evaluate multiple ML models for usage prediction."""

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import pickle

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

print(f"📊 Training set: {len(X_train):,} samples")
print(f"📊 Test set: {len(X_test):,} samples")

# Define models
models = {
    'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
    'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42),
    'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, max_depth=5, random_state=42),
    'Neural Network': MLPClassifier(hidden_layer_sizes=(64, 32), max_iter=500, random_state=42)
}

# Train and evaluate models
results = {}
best_model = None
best_score = 0

for name, model in models.items():
    print(f"\n🔄 Training {name}...")
    
    # Train
    model.fit(X_train, y_train)
    
    # Predict
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    
    # Evaluate
    accuracy = (y_pred == y_test).mean()
    auc = roc_auc_score(y_test, y_prob)
    
    results[name] = {
        'accuracy': accuracy,
        'auc': auc,
        'model': model
    }
    
    print(f"   ✅ Accuracy: {accuracy:.4f}, AUC: {auc:.4f}")
    
    if auc > best_score:
        best_score = auc
        best_model = (name, model)

print(f"\n🏆 Best Model: {best_model[0]} (AUC: {best_score:.4f})")

# Detailed evaluation of best model
print(f"\n📊 Classification Report for {best_model[0]}:")
y_pred_best = best_model[1].predict(X_test)
print(classification_report(y_test, y_pred_best, target_names=['OFF', 'ON']))

# ============================================
# 🔮 CELL 6: Build LSTM Model for Sequence Prediction
# ============================================
"""Train an LSTM model for time-series usage prediction."""

import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau

# Prepare sequence data
def create_sequences(df, device_id, seq_length=24):
    """Create sequences for LSTM training."""
    device_df = df[df['device_id'] == device_id].sort_values('timestamp')
    
    features = device_df[['hour_sin', 'hour_cos', 'day_sin', 'day_cos', 
                          'is_weekend', 'power_watts']].values
    targets = device_df['is_on'].values
    
    X, y = [], []
    for i in range(len(features) - seq_length):
        X.append(features[i:i+seq_length])
        y.append(targets[i+seq_length])
    
    return np.array(X), np.array(y)

# Create sequences for one device (AC)
seq_length = 24  # 24 hours of history
X_seq, y_seq = create_sequences(df_features, 'device_1', seq_length)

# Split
split = int(len(X_seq) * 0.8)
X_train_seq, X_test_seq = X_seq[:split], X_seq[split:]
y_train_seq, y_test_seq = y_seq[:split], y_seq[split:]

print(f"📊 LSTM Training shape: {X_train_seq.shape}")
print(f"📊 LSTM Test shape: {X_test_seq.shape}")

# Build LSTM model
lstm_model = Sequential([
    LSTM(64, return_sequences=True, input_shape=(seq_length, X_train_seq.shape[2])),
    Dropout(0.2),
    BatchNormalization(),
    LSTM(32, return_sequences=False),
    Dropout(0.2),
    Dense(16, activation='relu'),
    Dense(1, activation='sigmoid')
])

lstm_model.compile(
    optimizer='adam',
    loss='binary_crossentropy',
    metrics=['accuracy', tf.keras.metrics.AUC(name='auc')]
)

# Callbacks
callbacks = [
    EarlyStopping(patience=10, restore_best_weights=True),
    ReduceLROnPlateau(factor=0.5, patience=5)
]

# Train
print("\n🔄 Training LSTM model...")
history = lstm_model.fit(
    X_train_seq, y_train_seq,
    validation_split=0.2,
    epochs=50,
    batch_size=32,
    callbacks=callbacks,
    verbose=1
)

# Evaluate
lstm_results = lstm_model.evaluate(X_test_seq, y_test_seq, verbose=0)
print(f"\n✅ LSTM Results:")
print(f"   Loss: {lstm_results[0]:.4f}")
print(f"   Accuracy: {lstm_results[1]:.4f}")
print(f"   AUC: {lstm_results[2]:.4f}")

# Plot training history
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
axes[0].plot(history.history['loss'], label='Train')
axes[0].plot(history.history['val_loss'], label='Validation')
axes[0].set_title('Model Loss')
axes[0].legend()
axes[1].plot(history.history['auc'], label='Train')
axes[1].plot(history.history['val_auc'], label='Validation')
axes[1].set_title('Model AUC')
axes[1].legend()
plt.tight_layout()
plt.show()

# ============================================
# 💾 CELL 7: Save Models
# ============================================
"""Save trained models for deployment."""

# Save Random Forest model
with open('rf_model.pkl', 'wb') as f:
    pickle.dump(best_model[1], f)
print("✅ Random Forest model saved: rf_model.pkl")

# Save LSTM model
lstm_model.save('lstm_model.h5')
print("✅ LSTM model saved: lstm_model.h5")

# Save feature columns
with open('feature_cols.json', 'w') as f:
    json.dump(feature_cols, f)
print("✅ Feature columns saved: feature_cols.json")

# Download files
from google.colab import files
files.download('rf_model.pkl')
files.download('lstm_model.h5')
files.download('feature_cols.json')

print("\n🎉 All models saved and ready for deployment!")

# ============================================
# 🔌 CELL 8: IoT Device Simulator
# ============================================
"""Simulate IoT devices sending data via MQTT-like messages."""

class IoTDeviceSimulator:
    """Simulate IoT smart home devices."""
    
    def __init__(self, model, device_config):
        self.model = model
        self.device_config = device_config
        self.history = []
    
    def get_current_features(self, device_id, hour, day_of_week):
        """Get features for current time."""
        is_weekend = day_of_week >= 5
        device_encoded = ['device_1', 'device_2', 'device_3', 'device_4', 'device_5'].index(device_id)
        
        features = [
            hour,
            day_of_week,
            int(is_weekend),
            np.sin(2 * np.pi * hour / 24),
            np.cos(2 * np.pi * hour / 24),
            np.sin(2 * np.pi * day_of_week / 7),
            np.cos(2 * np.pi * day_of_week / 7),
            int(6 <= hour < 12),
            int(12 <= hour < 18),
            int(18 <= hour < 22),
            int(hour >= 22 or hour < 6),
            device_encoded,
            0,  # usage_last_hour (simplified)
            0.5  # usage_avg_3h (simplified)
        ]
        return np.array(features).reshape(1, -1)
    
    def predict_action(self, device_id, hour, day_of_week):
        """Predict whether device should be ON or OFF."""
        features = self.get_current_features(device_id, hour, day_of_week)
        prob = self.model.predict_proba(features)[0][1]
        should_be_on = prob > 0.5
        confidence = abs(prob - 0.5) * 2
        
        return {
            "device_id": device_id,
            "predicted_state": "ON" if should_be_on else "OFF",
            "probability": float(prob),
            "confidence": float(confidence),
            "recommendation": self._get_recommendation(prob, confidence)
        }
    
    def _get_recommendation(self, prob, confidence):
        if confidence > 0.7:
            return "High confidence - Auto-execute recommended"
        elif confidence > 0.4:
            return "Medium confidence - Notify user before action"
        else:
            return "Low confidence - No action recommended"
    
    def simulate_day(self, device_id, day_of_week=0):
        """Simulate predictions for an entire day."""
        results = []
        for hour in range(24):
            prediction = self.predict_action(device_id, hour, day_of_week)
            prediction['hour'] = hour
            results.append(prediction)
        return pd.DataFrame(results)

# Create simulator with best model
simulator = IoTDeviceSimulator(best_model[1], generator.devices)

# Simulate a day for AC
print("🔌 Simulating predictions for Living Room AC (Monday):")
predictions = simulator.simulate_day("device_1", day_of_week=0)
print(predictions[['hour', 'predicted_state', 'probability', 'confidence', 'recommendation']])

# Visualize predictions
plt.figure(figsize=(14, 5))
plt.bar(predictions['hour'], predictions['probability'], 
        color=['green' if p > 0.5 else 'red' for p in predictions['probability']], alpha=0.7)
plt.axhline(y=0.5, color='black', linestyle='--', label='Threshold')
plt.xlabel('Hour of Day')
plt.ylabel('ON Probability')
plt.title('AI Predictions: Living Room AC (Monday)')
plt.xticks(range(24))
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()

print("\n🎉 IoT Device Simulator ready!")

# ============================================
# 📱 CELL 9: API Simulation
# ============================================
"""Simulate the backend API responses."""

def simulate_api_response(endpoint, params={}):
    """Simulate API responses for testing."""
    
    if endpoint == "/api/v1/ai/predictions":
        device_id = params.get('device_id', 'device_1')
        hour = params.get('hour', datetime.now().hour)
        day = params.get('day_of_week', datetime.now().weekday())
        
        prediction = simulator.predict_action(device_id, hour, day)
        
        return {
            "success": True,
            "data": {
                "device_id": device_id,
                "predicted_action": "turn_on" if prediction['predicted_state'] == 'ON' else "turn_off",
                "confidence_score": prediction['confidence'],
                "predicted_for": datetime.now().isoformat(),
                "reasoning": {
                    "hour_of_day": hour,
                    "day_of_week": day,
                    "historical_probability": prediction['probability']
                }
            }
        }
    
    elif endpoint == "/api/v1/ai/insights":
        return {
            "success": True,
            "data": {
                "insights": [
                    {
                        "type": "recommendation",
                        "title": "Optimize AC Usage",
                        "message": "Your AC runs 2 hours longer than needed. Schedule it to turn off at 10 PM.",
                        "potential_savings_kwh": 15.5,
                        "confidence": 0.87
                    },
                    {
                        "type": "pattern",
                        "title": "Consistent Morning Routine",
                        "message": "Water heater usage is consistent at 6-7 AM. Consider scheduling.",
                        "confidence": 0.92
                    }
                ],
                "generated_at": datetime.now().isoformat()
            }
        }

# Test API simulation
print("📡 Simulating API: /api/v1/ai/predictions")
response = simulate_api_response("/api/v1/ai/predictions", {"device_id": "device_1"})
print(json.dumps(response, indent=2))

print("\n📡 Simulating API: /api/v1/ai/insights")
response = simulate_api_response("/api/v1/ai/insights")
print(json.dumps(response, indent=2))

print("\n✅ API simulation complete!")

# ============================================
# 🎯 CELL 10: Summary & Next Steps
# ============================================
"""
🏠 AIoT Smart Home - Training Complete!
========================================

📊 What we built:
1. ✅ Synthetic smart home data generator (90 days, 5 devices)
2. ✅ Feature engineering pipeline (14 features)
3. ✅ Multiple ML models trained and compared
4. ✅ LSTM model for sequence prediction
5. ✅ IoT device simulator
6. ✅ API response simulator

🏆 Best performing model: Check results above

📁 Files saved:
- rf_model.pkl - Random Forest model
- lstm_model.h5 - LSTM deep learning model
- feature_cols.json - Feature column names

🚀 Next steps:
1. Download the model files
2. Copy them to backend/models/ folder
3. Update ml_service.py to load these models
4. Deploy to production!

📧 Integration with your backend:
- These models will be loaded by app/services/ml_service.py
- Predictions are served via /api/v1/ai/predictions endpoint
- Automation rules can trigger based on prediction confidence
"""

print("""
🎉 TRAINING COMPLETE!
====================

Your AI models are ready for deployment. Download the model files
and integrate them with your AIoT Smart Home backend.

Models saved:
- rf_model.pkl (Random Forest)
- lstm_model.h5 (LSTM Neural Network)
- feature_cols.json (Feature definitions)
""")
