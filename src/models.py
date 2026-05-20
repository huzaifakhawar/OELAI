"""
Machine learning models for the Smart Agriculture Decision Support System.
"""

import numpy as np
import joblib
from sklearn.tree import DecisionTreeClassifier
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score, 
                             mean_squared_error, mean_absolute_error, r2_score,
                             silhouette_score)
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DecisionTreeModel:
    """Decision Tree Classifier for crop recommendation."""
    
    def __init__(self, max_depth=10, random_state=42):
        self.model = DecisionTreeClassifier(
            max_depth=max_depth,
            random_state=random_state,
            min_samples_split=5,
            min_samples_leaf=2
        )
        self.feature_names = None
        self.classes_ = None
    
    def train(self, X_train, y_train):
        """Train the decision tree classifier."""
        logger.info("Training Decision Tree Classifier")
        self.model.fit(X_train, y_train)
        self.feature_names = [f"Feature_{i}" for i in range(X_train.shape[1])]
        self.classes_ = self.model.classes_
        logger.info(f"Decision Tree trained. Classes: {self.classes_}")
    
    def evaluate(self, X_test, y_test):
        """Evaluate model performance."""
        y_pred = self.model.predict(X_test)
        
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, average='weighted', zero_division=0),
            'recall': recall_score(y_test, y_pred, average='weighted', zero_division=0),
            'f1': 2 * (precision_score(y_test, y_pred, average='weighted', zero_division=0) * 
                       recall_score(y_test, y_pred, average='weighted', zero_division=0)) / 
                  (precision_score(y_test, y_pred, average='weighted', zero_division=0) + 
                   recall_score(y_test, y_pred, average='weighted', zero_division=0) + 1e-10)
        }
        
        logger.info(f"Decision Tree Metrics: {metrics}")
        return metrics
    
    def predict(self, X):
        """Predict crop class."""
        return self.model.predict(X)[0]
    
    def predict_proba(self, X):
        """Get prediction probabilities."""
        return self.model.predict_proba(X)[0]
    
    def get_feature_importance(self):
        """Get feature importance scores."""
        return self.model.feature_importances_
    
    def save(self, filepath):
        """Save model to disk."""
        joblib.dump(self.model, filepath)
        logger.info(f"Decision Tree model saved to {filepath}")
    
    def load(self, filepath):
        """Load model from disk."""
        self.model = joblib.load(filepath)
        logger.info(f"Decision Tree model loaded from {filepath}")


class KNNClusteringModel:
    """KNN Clustering for soil profile segmentation."""
    
    def __init__(self, n_clusters=3, random_state=42):
        self.model = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
        self.n_clusters = n_clusters
        self.silhouette_avg = None
    
    def train(self, X_train):
        """Train the KMeans clustering model."""
        logger.info(f"Training KMeans Clustering with {self.n_clusters} clusters")
        self.model.fit(X_train)
        
        # Calculate silhouette score
        self.silhouette_avg = silhouette_score(X_train, self.model.labels_)
        logger.info(f"KMeans trained. Silhouette Score: {self.silhouette_avg:.4f}")
    
    def predict(self, X):
        """Predict cluster assignment."""
        return self.model.predict(X)[0]
    
    def get_cluster_centers(self):
        """Get cluster centers."""
        return self.model.cluster_centers_
    
    def get_cluster_labels(self):
        """Get cluster labels from training data."""
        return self.model.labels_
    
    def get_silhouette_score(self):
        """Get silhouette coefficient."""
        return self.silhouette_avg
    
    def save(self, filepath):
        """Save model to disk."""
        joblib.dump(self.model, filepath)
        logger.info(f"KMeans model saved to {filepath}")
    
    def load(self, filepath):
        """Load model from disk."""
        self.model = joblib.load(filepath)
        logger.info(f"KMeans model loaded from {filepath}")


class LinearRegressionModel:
    """Linear Regression for crop yield prediction."""
    
    def __init__(self):
        self.model = LinearRegression()
        self.residuals = None
    
    def train(self, X_train, y_train):
        """Train the linear regression model."""
        logger.info("Training Linear Regression Model")
        self.model.fit(X_train, y_train)
        logger.info("Linear Regression model trained")
    
    def evaluate(self, X_test, y_test):
        """Evaluate model performance."""
        y_pred = self.model.predict(X_test)
        self.residuals = y_test - y_pred
        
        metrics = {
            'rmse': np.sqrt(mean_squared_error(y_test, y_pred)),
            'mae': mean_absolute_error(y_test, y_pred),
            'r2': r2_score(y_test, y_pred),
            'mape': np.mean(np.abs((y_test - y_pred) / y_test)) * 100
        }
        
        logger.info(f"Linear Regression Metrics: {metrics}")
        return metrics
    
    def predict(self, X):
        """Predict yield."""
        return self.model.predict(X)[0]
    
    def get_residuals(self):
        """Get residuals from last evaluation."""
        return self.residuals
    
    def get_coefficients(self):
        """Get model coefficients."""
        return self.model.coef_
    
    def save(self, filepath):
        """Save model to disk."""
        joblib.dump(self.model, filepath)
        logger.info(f"Linear Regression model saved to {filepath}")
    
    def load(self, filepath):
        """Load model from disk."""
        self.model = joblib.load(filepath)
        logger.info(f"Linear Regression model loaded from {filepath}")


class ModelPipeline:
    """Unified pipeline for all three models."""
    
    def __init__(self):
        self.dt_model = DecisionTreeModel()
        self.kmeans_model = KNNClusteringModel()
        self.lr_model = LinearRegressionModel()
        self.preprocessor = None
    
    def set_preprocessor(self, preprocessor):
        """Set the preprocessor for the pipeline."""
        self.preprocessor = preprocessor
    
    def train_all(self, X_train, X_test, y_clf_train, y_clf_test, y_reg_train, y_reg_test):
        """Train all three models."""
        logger.info("="*60)
        logger.info("TRAINING ALL MODELS")
        logger.info("="*60)
        
        # Train Decision Tree
        self.dt_model.train(X_train, y_clf_train)
        dt_metrics = self.dt_model.evaluate(X_test, y_clf_test)
        
        # Train KMeans
        self.kmeans_model.train(X_train)
        
        # Train Linear Regression
        self.lr_model.train(X_train, y_reg_train)
        lr_metrics = self.lr_model.evaluate(X_test, y_reg_test)
        
        logger.info("="*60)
        logger.info("ALL MODELS TRAINED SUCCESSFULLY")
        logger.info("="*60)
        
        return {
            'decision_tree': dt_metrics,
            'kmeans': {'silhouette_score': self.kmeans_model.get_silhouette_score()},
            'linear_regression': lr_metrics
        }
    
    def predict(self, X):
        """Make predictions using all three models."""
        crop_pred = self.dt_model.predict(X)
        crop_proba = self.dt_model.predict_proba(X)
        cluster_pred = self.kmeans_model.predict(X)
        yield_pred = self.lr_model.predict(X)
        
        return {
            'crop': crop_pred,
            'crop_confidence': float(np.max(crop_proba)),
            'cluster': cluster_pred,
            'yield': yield_pred
        }
    
    def save_all_models(self, model_dir):
        """Save all models to disk."""
        import os
        os.makedirs(model_dir, exist_ok=True)
        
        self.dt_model.save(os.path.join(model_dir, 'decision_tree.joblib'))
        self.kmeans_model.save(os.path.join(model_dir, 'kmeans.joblib'))
        self.lr_model.save(os.path.join(model_dir, 'linear_regression.joblib'))
        
        logger.info(f"All models saved to {model_dir}")
    
    def load_all_models(self, model_dir):
        """Load all models from disk."""
        import os
        
        self.dt_model.load(os.path.join(model_dir, 'decision_tree.joblib'))
        self.kmeans_model.load(os.path.join(model_dir, 'kmeans.joblib'))
        self.lr_model.load(os.path.join(model_dir, 'linear_regression.joblib'))
        
        logger.info(f"All models loaded from {model_dir}")
