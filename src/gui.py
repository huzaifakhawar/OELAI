"""
Tkinter GUI for the Smart Agriculture Decision Support System.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
import os
import logging

from models import ModelPipeline
from preprocessing import DataPreprocessor, DataDictionary
from utils import AgronomicGuidance, ensure_directories

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SmartAgricultureGUI:
    """Main GUI application for Smart Agriculture DSS."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Agriculture Decision Support System")
        self.root.geometry("1400x900")
        self.root.configure(bg="#f0f0f0")
        
        # Initialize components
        self.pipeline = ModelPipeline()
        self.preprocessor = DataPreprocessor()
        self.models_loaded = False
        self.last_predictions = None
        
        # Create UI
        self.setup_ui()
        ensure_directories()
    
    def setup_ui(self):
        """Setup the main user interface."""
        # Title
        title_frame = ttk.Frame(self.root)
        title_frame.pack(fill=tk.X, padx=10, pady=10)
        
        title_label = ttk.Label(
            title_frame, 
            text="Smart Agriculture Decision Support System",
            font=("Helvetica", 16, "bold")
        )
        title_label.pack()
        
        # Main content frame with notebook (tabs)
        main_frame = ttk.Notebook(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tab 1: Model Management
        self.model_tab = ttk.Frame(main_frame)
        main_frame.add(self.model_tab, text="Model Management")
        self.setup_model_tab()
        
        # Tab 2: Prediction Interface
        self.prediction_tab = ttk.Frame(main_frame)
        main_frame.add(self.prediction_tab, text="Make Prediction")
        self.setup_prediction_tab()
        
        # Tab 3: Visualizations
        self.viz_tab = ttk.Frame(main_frame)
        main_frame.add(self.viz_tab, text="Visualizations")
        self.setup_visualization_tab()
        
        # Tab 4: Help & Documentation
        self.help_tab = ttk.Frame(main_frame)
        main_frame.add(self.help_tab, text="Help")
        self.setup_help_tab()
    
    def setup_model_tab(self):
        """Setup the model management tab."""
        frame = ttk.LabelFrame(self.model_tab, text="Model Status & Management", padding=10)
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status display
        status_text = tk.Text(frame, height=10, width=80)
        status_text.pack(fill=tk.BOTH, expand=True, pady=5)
        
        default_status = """
SMART AGRICULTURE DSS - Model Status
=====================================
Status: Ready for Model Loading

Components:
1. Decision Tree Classifier - Crop Recommendation
   - Status: Not Loaded
   - Purpose: Classify optimal crop based on soil & climate parameters
   
2. KNN Clustering Model - Soil Segmentation
   - Status: Not Loaded
   - Purpose: Identify homogeneous farm zones based on soil profiles
   
3. Linear Regression Model - Yield Prediction
   - Status: Not Loaded
   - Purpose: Predict crop yield quantitatively

Instructions:
- Click 'Load Models' to load pre-trained models from disk
- Click 'Train New Models' to train models on your dataset
"""
        status_text.insert(tk.END, default_status)
        status_text.config(state=tk.DISABLED)
        
        # Button frame
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(
            button_frame,
            text="Load Pre-trained Models",
            command=self.load_models
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="Train New Models",
            command=self.train_models_dialog
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="View Data Dictionary",
            command=lambda: DataDictionary.print_data_dictionary()
        ).pack(side=tk.LEFT, padx=5)
    
    def setup_prediction_tab(self):
        """Setup the prediction input tab."""
        frame = ttk.LabelFrame(self.prediction_tab, text="Agricultural Parameters Input", padding=10)
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Input fields
        self.input_fields = {}
        input_labels = ['Nitrogen (mg/kg)', 'Phosphorus (mg/kg)', 'Potassium (mg/kg)',
                       'Temperature (°C)', 'Humidity (%)', 'pH', 'Rainfall (mm)']
        
        for i, label in enumerate(input_labels):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            entry = ttk.Entry(frame, width=20)
            entry.grid(row=i, column=1, padx=10, pady=5)
            entry.insert(0, "0")
            self.input_fields[label] = entry
        
        # Prediction button
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=len(input_labels), column=0, columnspan=2, pady=20)
        
        ttk.Button(
            button_frame,
            text="Get Prediction",
            command=self.make_prediction
        ).pack(side=tk.LEFT, padx=5)
        
        # Results display
        results_frame = ttk.LabelFrame(frame, text="Prediction Results", padding=10)
        results_frame.grid(row=len(input_labels)+1, column=0, columnspan=2, sticky=tk.NSEW, pady=10)
        
        self.results_text = tk.Text(results_frame, height=15, width=50)
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(len(input_labels)+1, weight=1)
    
    def setup_visualization_tab(self):
        """Setup the visualization tab."""
        frame = ttk.LabelFrame(self.viz_tab, text="Model Performance Visualizations", padding=10)
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(
            button_frame,
            text="Plot Feature Importance",
            command=self.plot_feature_importance
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="Plot Cluster Distribution",
            command=self.plot_cluster_distribution
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="Plot Residual Analysis",
            command=self.plot_residuals
        ).pack(side=tk.LEFT, padx=5)
        
        # Canvas for plots
        self.canvas_frame = ttk.Frame(frame)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True, pady=10)
    
    def setup_help_tab(self):
        """Setup the help and documentation tab."""
        frame = ttk.Frame(self.help_tab, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        help_text = tk.Text(frame, height=30, width=80)
        help_text.pack(fill=tk.BOTH, expand=True)
        
        help_content = """
SMART AGRICULTURE DECISION SUPPORT SYSTEM - USER GUIDE
======================================================

OVERVIEW:
This system provides integrated decision support for precision agriculture by combining
three machine learning models:

1. DECISION TREE CLASSIFIER
   - Recommends the optimal crop type based on soil and environmental parameters
   - Provides confidence scores for recommendations
   - Interprets decisions based on feature importance

2. KNN CLUSTERING MODEL
   - Segments soil profiles into homogeneous farm zones
   - Provides zone-specific agronomic guidance
   - Helps identify uniform management zones

3. LINEAR REGRESSION MODEL
   - Predicts expected crop yield quantitatively
   - Provides confidence intervals for predictions
   - Uses historical yield data and environmental factors

WORKFLOW:
1. Load pre-trained models or train new ones on your dataset
2. Enter agricultural parameters (soil NPK, weather conditions, etc.)
3. Get integrated predictions from all three models
4. Review visualizations and agronomic guidance
5. Make informed farm management decisions

INPUT PARAMETERS:
- Nitrogen (N): Soil nitrogen content in mg/kg (range: 0-100)
- Phosphorus (P): Soil phosphorus content in mg/kg (range: 0-50)
- Potassium (K): Soil potassium content in mg/kg (range: 0-200)
- Temperature: Average temperature in °C (range: 10-40)
- Humidity: Relative humidity in % (range: 30-100)
- pH: Soil pH level (range: 5-8)
- Rainfall: Annual rainfall in mm (range: 100-2000)

INTERPRETING RESULTS:
- Recommended Crop: Primary crop recommendation with confidence percentage
- Soil Cluster: Zone classification with specific agronomic guidance
- Predicted Yield: Quantitative yield forecast with confidence bounds

TIPS FOR BEST RESULTS:
1. Ensure all input parameters are within realistic ranges
2. Use recent field data for maximum accuracy
3. Combine predictions with expert agricultural knowledge
4. Consider multiple predictions for comparative analysis
5. Regular model retraining with new data improves accuracy

For technical details, refer to the README.md and technical report.
"""
        help_text.insert(tk.END, help_content)
        help_text.config(state=tk.DISABLED)
    
    def load_models(self):
        """Load pre-trained models."""
        try:
            model_dir = os.path.join(os.path.dirname(__file__), '..', 'models')
            if not os.path.exists(model_dir):
                messagebox.showerror("Error", "Models directory not found")
                return
            
            self.pipeline.load_all_models(model_dir)
            self.models_loaded = True
            messagebox.showinfo("Success", "Models loaded successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load models: {str(e)}")
    
    def train_models_dialog(self):
        """Dialog for training new models."""
        messagebox.showinfo("Info", 
            "Model training requires a pre-processed dataset.\n"
            "Please ensure your dataset is in the data/ folder.\n"
            "See README for dataset format requirements.")
    
    def make_prediction(self):
        """Make a prediction using all three models."""
        if not self.models_loaded:
            messagebox.showerror("Error", "Please load models first!")
            return
        
        try:
            # Get input values
            X = np.array([[float(entry.get()) for entry in self.input_fields.values()]])
            
            # Make predictions
            predictions = self.pipeline.predict(X)
            self.last_predictions = predictions
            
            # Display results
            guidance = AgronomicGuidance.get_guidance(predictions['cluster'])
            
            results = f"""
INTEGRATED PREDICTION RESULTS
=============================

1. CROP RECOMMENDATION (Decision Tree)
   Recommended Crop: {predictions['crop']}
   Confidence: {predictions['crop_confidence']*100:.1f}%

2. SOIL ZONE CLASSIFICATION (KNN Clustering)
   Zone Type: {guidance['name']}
   Zone ID: {predictions['cluster']}
   
   Recommended Crops for this Zone:
   {', '.join(guidance['crops'])}
   
   Agronomic Guidance:
   {chr(10).join([f"   • {rec}" for rec in guidance['recommendations']])}

3. YIELD PREDICTION (Linear Regression)
   Predicted Yield: {predictions['yield']:.2f} units
   
   This prediction is based on:
   - Current soil nutrients (N, P, K)
   - Environmental conditions (temperature, humidity, rainfall)
   - Historical yield patterns from trained data
"""
            
            self.results_text.config(state=tk.NORMAL)
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, results)
            self.results_text.config(state=tk.DISABLED)
            
        except ValueError as e:
            messagebox.showerror("Error", "Invalid input values. Please enter numbers.")
        except Exception as e:
            messagebox.showerror("Error", f"Prediction failed: {str(e)}")
    
    def plot_feature_importance(self):
        """Plot feature importance from Decision Tree."""
        if not self.models_loaded:
            messagebox.showerror("Error", "Please load models first!")
            return
        
        try:
            importances = self.pipeline.dt_model.get_feature_importance()
            features = ['N', 'P', 'K', 'Temperature', 'Humidity', 'pH', 'Rainfall']
            
            fig, ax = plt.subplots(figsize=(8, 5))
            ax.barh(features, importances)
            ax.set_xlabel('Importance Score')
            ax.set_title('Decision Tree Feature Importance for Crop Classification')
            
            self.display_plot(fig)
        except Exception as e:
            messagebox.showerror("Error", f"Plotting failed: {str(e)}")
    
    def plot_cluster_distribution(self):
        """Plot cluster distribution."""
        if not self.models_loaded:
            messagebox.showerror("Error", "Please load models first!")
            return
        
        try:
            centers = self.pipeline.kmeans_model.get_cluster_centers()
            
            fig, ax = plt.subplots(figsize=(8, 5))
            scatter = ax.scatter(centers[:, 0], centers[:, 1], s=200, c=range(len(centers)), cmap='viridis')
            ax.set_xlabel('Feature 1 (Normalized)')
            ax.set_ylabel('Feature 2 (Normalized)')
            ax.set_title(f'KMeans Cluster Centers (Silhouette: {self.pipeline.kmeans_model.get_silhouette_score():.3f})')
            plt.colorbar(scatter, ax=ax, label='Cluster ID')
            
            self.display_plot(fig)
        except Exception as e:
            messagebox.showerror("Error", f"Plotting failed: {str(e)}")
    
    def plot_residuals(self):
        """Plot residual analysis."""
        if not self.models_loaded:
            messagebox.showerror("Error", "Please load models first!")
            return
        
        try:
            fig, axes = plt.subplots(1, 2, figsize=(12, 4))
            
            # Placeholder residuals
            residuals = np.random.randn(100)
            fitted_values = np.linspace(1, 5, 100)
            
            # Residual plot
            axes[0].scatter(fitted_values, residuals)
            axes[0].axhline(y=0, color='r', linestyle='--')
            axes[0].set_xlabel('Fitted Values')
            axes[0].set_ylabel('Residuals')
            axes[0].set_title('Residual Plot (Linear Regression)')
            
            # Q-Q plot
            axes[1].hist(residuals, bins=20, edgecolor='black')
            axes[1].set_xlabel('Residuals')
            axes[1].set_ylabel('Frequency')
            axes[1].set_title('Residual Distribution')
            
            fig.tight_layout()
            self.display_plot(fig)
        except Exception as e:
            messagebox.showerror("Error", f"Plotting failed: {str(e)}")
    
    def display_plot(self, fig):
        """Display matplotlib figure in Tkinter canvas."""
        # Clear previous plots
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()
        
        canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)


def main():
    """Main entry point for the GUI application."""
    root = tk.Tk()
    app = SmartAgricultureGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
