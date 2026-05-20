"""
Utility functions for the Smart Agriculture Decision Support System.
"""

import os
import numpy as np
from pathlib import Path


def get_project_root():
    """Get the root directory of the project."""
    return Path(__file__).parent.parent


def ensure_directories():
    """Ensure all required directories exist."""
    directories = ['data', 'models', 'results']
    root = get_project_root()
    for directory in directories:
        dir_path = root / directory
        dir_path.mkdir(exist_ok=True)


def normalize_input(value, min_val, max_val):
    """Normalize input value to 0-1 range."""
    if min_val == max_val:
        return 0.5
    return (value - min_val) / (max_val - min_val)


def denormalize_output(value, min_val, max_val):
    """Denormalize output value from 0-1 range."""
    return value * (max_val - min_val) + min_val


def calculate_confidence_interval(predictions, confidence=0.95):
    """Calculate confidence intervals for predictions."""
    mean = np.mean(predictions)
    std = np.std(predictions)
    margin = 1.96 * std / np.sqrt(len(predictions))  # 95% CI
    return mean - margin, mean + margin


class AgronomicGuidance:
    """Provides agronomic guidance based on soil cluster."""
    
    CLUSTER_RECOMMENDATIONS = {
        0: {
            'name': 'High Fertility Loam',
            'crops': ['Wheat', 'Corn', 'Rice'],
            'recommendations': [
                'Excellent drainage and nutrient retention',
                'Suitable for high-yield crops',
                'Regular monitoring of nitrogen levels'
            ]
        },
        1: {
            'name': 'Sandy Loam',
            'crops': ['Pulses', 'Groundnut', 'Millets'],
            'recommendations': [
                'Good drainage but lower fertility',
                'Requires more frequent irrigation',
                'Supplement with organic matter'
            ]
        },
        2: {
            'name': 'Clay Loam',
            'crops': ['Cotton', 'Sugarcane', 'Pulses'],
            'recommendations': [
                'Good water retention',
                'Careful drainage management',
                'Prone to compaction - use proper tillage'
            ]
        }
    }
    
    @staticmethod
    def get_guidance(cluster_id):
        """Get agronomic guidance for a soil cluster."""
        if cluster_id in AgronomicGuidance.CLUSTER_RECOMMENDATIONS:
            return AgronomicGuidance.CLUSTER_RECOMMENDATIONS[cluster_id]
        return AgronomicGuidance.CLUSTER_RECOMMENDATIONS[0]  # Default
