"""
Data preprocessing module for agricultural dataset.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataPreprocessor:
    """Handles data loading, cleaning, and preprocessing."""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_ranges = {}
        self.imputer = SimpleImputer(strategy='mean')
        
    def load_dataset(self, filepath):
        """Load dataset from CSV file."""
        try:
            df = pd.read_csv(filepath)
            logger.info(f"Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")
            return df
        except FileNotFoundError:
            logger.error(f"File not found: {filepath}")
            raise
    
    def handle_missing_values(self, df, strategy='mean'):
        """Handle missing values in the dataset."""
        logger.info(f"Handling missing values using {strategy} strategy")
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        # Handle numeric columns
        if len(numeric_cols) > 0:
            df[numeric_cols] = self.imputer.fit_transform(df[numeric_cols])
        
        # Handle categorical columns
        for col in categorical_cols:
            df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else 'Unknown', inplace=True)
        
        logger.info(f"Missing values handled. Remaining: {df.isnull().sum().sum()}")
        return df
    
    def handle_outliers(self, df, method='iqr'):
        """Handle outliers using IQR method."""
        logger.info(f"Handling outliers using {method} method")
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            # Cap outliers
            df[col] = df[col].clip(lower_bound, upper_bound)
        
        logger.info("Outliers handled using capping method")
        return df
    
    def encode_categorical(self, df, categorical_cols, fit=True):
        """Encode categorical variables."""
        logger.info(f"Encoding {len(categorical_cols)} categorical columns")
        
        for col in categorical_cols:
            if fit:
                encoder = LabelEncoder()
                df[col] = encoder.fit_transform(df[col].astype(str))
                self.label_encoders[col] = encoder
            else:
                encoder = self.label_encoders[col]
                df[col] = encoder.transform(df[col].astype(str))
        
        return df
    
    def scale_features(self, X, fit=True):
        """Scale features to 0-1 range."""
        logger.info("Scaling features")
        
        if fit:
            X_scaled = self.scaler.fit_transform(X)
        else:
            X_scaled = self.scaler.transform(X)
        
        return X_scaled
    
    def preprocess(self, filepath, target_col=None, categorical_cols=None):
        """Complete preprocessing pipeline."""
        logger.info("Starting preprocessing pipeline")
        
        # Load data
        df = self.load_dataset(filepath)
        
        # Handle missing values
        df = self.handle_missing_values(df)
        
        # Handle outliers
        df = self.handle_outliers(df)
        
        # Encode categorical variables
        if categorical_cols:
            df = self.encode_categorical(df, categorical_cols)
        
        # Store feature ranges for later denormalization
        for col in df.select_dtypes(include=[np.number]).columns:
            self.feature_ranges[col] = (df[col].min(), df[col].max())
        
        logger.info("Preprocessing complete")
        return df
    
    def get_feature_stats(self, df):
        """Get statistical summary of features."""
        stats = {
            'mean': df.mean(),
            'std': df.std(),
            'min': df.min(),
            'max': df.max(),
            'missing': df.isnull().sum()
        }
        return stats


class DataDictionary:
    """Documents dataset features and preprocessing decisions."""
    
    FEATURES_INFO = {
        'N': {'type': 'numeric', 'unit': 'mg/kg', 'description': 'Nitrogen content in soil'},
        'P': {'type': 'numeric', 'unit': 'mg/kg', 'description': 'Phosphorus content in soil'},
        'K': {'type': 'numeric', 'unit': 'mg/kg', 'description': 'Potassium content in soil'},
        'temperature': {'type': 'numeric', 'unit': '°C', 'description': 'Average temperature'},
        'humidity': {'type': 'numeric', 'unit': '%', 'description': 'Relative humidity'},
        'ph': {'type': 'numeric', 'unit': 'pH units', 'description': 'Soil pH level'},
        'rainfall': {'type': 'numeric', 'unit': 'mm', 'description': 'Annual rainfall'},
        'label': {'type': 'categorical', 'description': 'Crop label (target)'}
    }
    
    @staticmethod
    def print_data_dictionary():
        """Print formatted data dictionary."""
        print("\n" + "="*70)
        print("DATA DICTIONARY - Smart Agriculture DSS")
        print("="*70)
        for feature, info in DataDictionary.FEATURES_INFO.items():
            print(f"\n{feature.upper()}")
            print(f"  Type: {info['type']}")
            if 'unit' in info:
                print(f"  Unit: {info['unit']}")
            print(f"  Description: {info['description']}")
        print("\n" + "="*70)
