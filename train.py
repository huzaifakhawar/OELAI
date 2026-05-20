"""
Training script for model development and evaluation.
"""

import os
import sys
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns
import logging

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from preprocessing import DataPreprocessor, DataDictionary
from models import ModelPipeline
from utils import ensure_directories

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def generate_synthetic_dataset(n_samples=500, random_state=42):
    """Generate synthetic agricultural dataset for demonstration."""
    np.random.seed(random_state)
    
    logger.info("Generating synthetic agricultural dataset...")
    
    # Features
    N = np.random.uniform(0, 100, n_samples)  # Nitrogen
    P = np.random.uniform(0, 50, n_samples)   # Phosphorus
    K = np.random.uniform(0, 200, n_samples)  # Potassium
    temp = np.random.uniform(10, 40, n_samples)  # Temperature
    humidity = np.random.uniform(30, 100, n_samples)  # Humidity
    ph = np.random.uniform(5, 8, n_samples)  # pH
    rainfall = np.random.uniform(100, 2000, n_samples)  # Rainfall
    
    # Create synthetic labels based on feature combinations
    crop_labels = []
    yield_values = []
    
    for i in range(n_samples):
        # Simple rule-based classification for demonstration
        if N[i] > 60 and P[i] > 30 and K[i] > 100:
            crop = 'Corn'
            yield_val = N[i] * 0.5 + rainfall[i] * 0.01 + np.random.normal(0, 50)
        elif N[i] > 40 and temp[i] > 25:
            crop = 'Rice'
            yield_val = humidity[i] * 0.3 + rainfall[i] * 0.015 + np.random.normal(0, 50)
        elif K[i] > 150:
            crop = 'Cotton'
            yield_val = K[i] * 0.2 + temp[i] * 2 + np.random.normal(0, 50)
        else:
            crop = 'Wheat'
            yield_val = N[i] * 0.4 + ph[i] * 10 + np.random.normal(0, 50)
        
        crop_labels.append(crop)
        yield_values.append(max(0, yield_val))  # Ensure non-negative yield
    
    # Create DataFrame
    df = pd.DataFrame({
        'N': N,
        'P': P,
        'K': K,
        'temperature': temp,
        'humidity': humidity,
        'ph': ph,
        'rainfall': rainfall,
        'crop': crop_labels,
        'yield': yield_values
    })
    
    logger.info(f"Synthetic dataset created: {df.shape}")
    logger.info(f"Crop distribution:\n{df['crop'].value_counts()}")
    
    return df


def load_and_preprocess_data(filepath=None, use_synthetic=True):
    """Load and preprocess agricultural data."""
    preprocessor = DataPreprocessor()
    
    if use_synthetic:
        df = generate_synthetic_dataset()
    else:
        if filepath is None:
            raise ValueError("Filepath must be provided when not using synthetic data")
        df = preprocessor.load_dataset(filepath)
    
    # Preprocess
    df = preprocessor.handle_missing_values(df)
    df = preprocessor.handle_outliers(df)
    
    # Separate features and targets
    X = df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']].values
    y_crop = df['crop'].values
    y_yield = df['yield'].values
    
    # Encode crop labels
    from sklearn.preprocessing import LabelEncoder
    crop_encoder = LabelEncoder()
    y_crop_encoded = crop_encoder.fit_transform(y_crop)
    
    logger.info(f"Data shape: {X.shape}")
    logger.info(f"Crop classes: {crop_encoder.classes_}")
    
    return X, y_crop_encoded, y_yield, crop_encoder, preprocessor


def train_and_evaluate_models(X, y_crop, y_yield, test_size=0.2, random_state=42):
    """Train all three models and evaluate performance."""
    logger.info("\n" + "="*70)
    logger.info("TRAINING AND EVALUATION PIPELINE")
    logger.info("="*70)
    
    # Split data
    X_train, X_test, y_crop_train, y_crop_test, y_yield_train, y_yield_test = train_test_split(
        X, y_crop, y_yield, test_size=test_size, random_state=random_state
    )
    
    logger.info(f"Train set size: {X_train.shape[0]}")
    logger.info(f"Test set size: {X_test.shape[0]}")
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train models
    pipeline = ModelPipeline()
    metrics = pipeline.train_all(
        X_train_scaled, X_test_scaled,
        y_crop_train, y_crop_test,
        y_yield_train, y_yield_test
    )
    
    logger.info("\n" + "="*70)
    logger.info("MODEL PERFORMANCE SUMMARY")
    logger.info("="*70)
    
    print("\nDECISION TREE CLASSIFIER:")
    for metric, value in metrics['decision_tree'].items():
        print(f"  {metric.upper()}: {value:.4f}")
    
    print("\nKMEANS CLUSTERING:")
    print(f"  SILHOUETTE SCORE: {metrics['kmeans']['silhouette_score']:.4f}")
    
    print("\nLINEAR REGRESSION:")
    for metric, value in metrics['linear_regression'].items():
        print(f"  {metric.upper()}: {value:.4f}")
    
    logger.info("="*70)
    
    return pipeline, X_train_scaled, X_test_scaled, y_crop_test, y_yield_test, scaler


def save_results_and_models(pipeline, output_dir='./models', results_dir='./results'):
    """Save trained models and create visualizations."""
    ensure_directories()
    
    logger.info(f"\nSaving models to {output_dir}...")
    pipeline.save_all_models(output_dir)
    
    logger.info(f"Creating visualizations in {results_dir}...")
    os.makedirs(results_dir, exist_ok=True)
    
    # Feature importance plot
    importances = pipeline.dt_model.get_feature_importance()
    features = ['N', 'P', 'K', 'Temperature', 'Humidity', 'pH', 'Rainfall']
    
    plt.figure(figsize=(10, 6))
    plt.barh(features, importances)
    plt.xlabel('Importance Score')
    plt.title('Decision Tree Feature Importance')
    plt.tight_layout()
    plt.savefig(os.path.join(results_dir, 'feature_importance.png'), dpi=300)
    logger.info("Saved: feature_importance.png")
    
    # Cluster centers plot
    centers = pipeline.kmeans_model.get_cluster_centers()
    plt.figure(figsize=(10, 6))
    plt.scatter(centers[:, 0], centers[:, 1], s=200, c=range(len(centers)), cmap='viridis')
    plt.xlabel('Feature 1 (Normalized)')
    plt.ylabel('Feature 2 (Normalized)')
    plt.title(f'KMeans Cluster Centers (Silhouette: {pipeline.kmeans_model.get_silhouette_score():.3f})')
    plt.colorbar(label='Cluster ID')
    plt.tight_layout()
    plt.savefig(os.path.join(results_dir, 'cluster_distribution.png'), dpi=300)
    logger.info("Saved: cluster_distribution.png")
    
    logger.info("\nAll models and visualizations saved successfully!")


def main():
    """Main training pipeline."""
    logger.info("Smart Agriculture DSS - Training Pipeline")
    logger.info("-" * 70)
    
    # Load and preprocess data
    X, y_crop, y_yield, crop_encoder, preprocessor = load_and_preprocess_data(use_synthetic=True)
    
    # Train and evaluate
    pipeline, X_train, X_test, y_crop_test, y_yield_test, scaler = train_and_evaluate_models(
        X, y_crop, y_yield
    )
    
    # Save results
    script_dir = os.path.dirname(os.path.abspath(__file__))
    models_dir = os.path.join(script_dir, 'models')
    results_dir = os.path.join(script_dir, 'results')
    
    save_results_and_models(pipeline, models_dir, results_dir)
    
    logger.info("\nTraining complete! You can now use the GUI application.")


if __name__ == "__main__":
    main()
