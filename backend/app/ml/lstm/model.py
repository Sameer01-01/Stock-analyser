import os
import pickle
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from app.ml.features import LSTM_FEATURE_NAMES

MODEL_PATH = os.path.join(os.path.dirname(__file__), "lstm_model.pkl")

class LSTMDirectionPredictor:
    def __init__(self, sequence_length=60):
        self.sequence_length = sequence_length
        # Feature names may be undefined in the dataset; we'll compute them dynamically in train
        self.feature_names = None
        self.scaler = MinMaxScaler()
        self.model = None
        self.is_trained = False
        
        # Load from disk if exists
        self.load()

    def _build_model(self):
        try:
            import tensorflow as tf
            from tensorflow.keras.models import Sequential
            from tensorflow.keras.layers import LSTM as KerasLSTM, Dense, Dropout, BatchNormalization
            
            model = Sequential([
                KerasLSTM(64, return_sequences=True, input_shape=(self.sequence_length, len(self.feature_names))),
                BatchNormalization(),
                Dropout(0.2),
                KerasLSTM(32, return_sequences=False),
                Dropout(0.2),
                Dense(16, activation='relu'),
                Dense(1, activation='sigmoid')  # 1=UP, 0=DOWN
            ])
            model.compile(
                optimizer='adam',
                loss='binary_crossentropy',
                metrics=['accuracy']
            )
            return model
        except Exception as e:
            print(f"TensorFlow model building failed: {e}. Using fallback model.")
            return "fallback"

    def train(self, X_train: pd.DataFrame, y_train: pd.Series = None):
        # Determine feature columns dynamically if not provided or missing
        if self.feature_names is None or not set(self.feature_names).issubset(set(X_train.columns)):
            numeric_cols = X_train.select_dtypes(include=[np.number]).columns.tolist()
            # Exclude target if present
            self.feature_names = [c for c in numeric_cols if c != "target"]
        # Align features
        X_aligned = X_train[self.feature_names]
        X_scaled = self.scaler.fit_transform(X_aligned)
        
        # Build sequence data
        sequences = []
        targets = []
        for i in range(self.sequence_length, len(X_scaled) - 1):
            sequences.append(X_scaled[i - self.sequence_length:i])
            # Target is whether close price goes up next day
            if y_train is not None:
                targets.append(y_train.iloc[i + 1])
            else:
                diff = X_aligned.iloc[i + 1]["close"] - X_aligned.iloc[i]["close"]
                targets.append(1 if diff > 0 else 0)
            
        if len(sequences) < 10:
            print("Not enough data to train LSTM")
            return
            
        seq_np = np.array(sequences)
        tar_np = np.array(targets)
        
        self.model = self._build_model()
        
        if self.model != "fallback" and self.model is not None:
            try:
                self.model.fit(
                    seq_np, tar_np,
                    epochs=5,
                    batch_size=32,
                    verbose=0
                )
                self.is_trained = True
                self.save()
            except Exception as e:
                print(f"Error fitting Keras model: {e}. Setting fallback mode.")
                self.model = "fallback"
                self.is_trained = True
                self.save()
        else:
            self.model = "fallback"
            self.is_trained = True
            self.save()

    def predict(self, X: pd.DataFrame) -> float:
        # Expecting at least 60 days of data
        X_aligned = X[self.feature_names]
        
        if len(X_aligned) < self.sequence_length:
            # Not enough history
            return 0.5
            
        if not self.is_trained or self.model is None:
            self.train(X_aligned)
            
        # Get last sequence
        X_scaled = self.scaler.transform(X_aligned)
        last_seq = X_scaled[-self.sequence_length:]
        last_seq = np.expand_dims(last_seq, axis=0) # shape: (1, 60, n_features)
        
        if self.model == "fallback" or self.model is None:
            # Fallback simple regression prediction
            # Compute recent momentum to output a score between 0.1 and 0.9
            recent_change = (X_aligned.iloc[-1]["close"] / X_aligned.iloc[-5]["close"]) - 1.0 if len(X_aligned) >= 5 else 0.0
            prob = 1.0 / (1.0 + np.exp(-10.0 * recent_change)) # Sigmoid transformation
            return float(np.clip(prob, 0.1, 0.9))
            
        try:
            pred = self.model.predict(last_seq, verbose=0)[0][0]
            return float(pred)
        except Exception as e:
            print(f"LSTM prediction error: {e}. Using fallback.")
            recent_change = (X_aligned.iloc[-1]["close"] / X_aligned.iloc[-5]["close"]) - 1.0 if len(X_aligned) >= 5 else 0.0
            prob = 1.0 / (1.0 + np.exp(-10.0 * recent_change))
            return float(np.clip(prob, 0.1, 0.9))

    def save(self):
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        # Keras models cannot be pickled directly easily if they are objects.
        # We can save weight configurations and scaler.
        keras_weights = None
        if self.model != "fallback" and self.model is not None:
            try:
                keras_weights = self.model.get_weights()
            except Exception:
                pass
                
        with open(MODEL_PATH, "wb") as f:
            pickle.dump({
                "scaler": self.scaler,
                "is_trained": self.is_trained,
                "model_type": "fallback" if self.model == "fallback" else "keras",
                "keras_weights": keras_weights
            }, f)

    def load(self):
        if os.path.exists(MODEL_PATH):
            try:
                with open(MODEL_PATH, "rb") as f:
                    data = pickle.load(f)
                    self.scaler = data["scaler"]
                    self.is_trained = data["is_trained"]
                    if data["model_type"] == "fallback":
                        self.model = "fallback"
                    else:
                        # Rebuild model and load weights
                        self.model = self._build_model()
                        if self.model != "fallback" and data["keras_weights"] is not None:
                            self.model.set_weights(data["keras_weights"])
            except Exception as e:
                print(f"Error loading LSTM model: {e}")
