import os
import mlflow

def init_mlflow():
    # Set the tracking URI
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
    mlflow.set_tracking_uri(tracking_uri)
    
    # Set the experiment name
    experiment_name = "stock-intelligence"
    mlflow.set_experiment(experiment_name)
    
    print(f"MLflow initialized with tracking URI: {tracking_uri} and experiment: {experiment_name}")

if __name__ == "__main__":
    init_mlflow()
