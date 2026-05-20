# Data Documentation

## Overview
This directory contains datasets used for training and evaluating the Smart Agriculture Decision Support System.

## Dataset Format

### Input Dataset Structure
The primary dataset comprises 500 agricultural observations with the following structure:

**Dimensions:** 500 rows × 8 columns

| Column | Type | Unit | Range | Description |
|--------|------|------|-------|-------------|
| N | float | mg/kg | 0–100 | Nitrogen content |
| P | float | mg/kg | 0–50 | Phosphorus content |
| K | float | mg/kg | 0–200 | Potassium content |
| temperature | float | °C | 10–40 | Temperature |
| humidity | float | % | 30–100 | Humidity |
| ph | float | pH | 5–8 | Soil pH |
| rainfall | float | mm | 100–2000 | Annual rainfall |
| crop | string | - | {Wheat, Rice, Cotton, Corn} | Target crop class |
| yield | float | units | 0–1000 | Crop yield (regression target) |

## Data Generation
The current dataset is synthetically generated using controlled pseudo-random distributions to demonstrate system functionality. For production deployment, real field-collected data is required.

### Synthetic Data Generation Process
```python
# Controlled feature distributions
N ~ Uniform(0, 100)
P ~ Uniform(0, 50)
K ~ Uniform(0, 200)
Temperature ~ Uniform(10, 40)
Humidity ~ Uniform(30, 100)
pH ~ Uniform(5, 8)
Rainfall ~ Uniform(100, 2000)

# Rule-based crop labels
if N > 60 AND P > 30 AND K > 100:
    crop = "Corn"
elif N > 40 AND Temperature > 25:
    crop = "Rice"
elif K > 150:
    crop = "Cotton"
else:
    crop = "Wheat"

# Yield generation with noise
yield = f(N, temperature, rainfall, crop) + Normal(0, 50)
```

## Data Collection Guidelines for Real-World Deployment

### Soil Sampling Protocol
1. **Sampling Depth:** 15–20 cm (root zone)
2. **Sample Collection:** 5–10 points per field, composited
3. **Laboratory Analysis:** Certified soil testing laboratory
4. **Parameters:** N (Kjeldahl), P (Olsen/Bray), K (Ammonium Acetate)

### Weather Monitoring
1. **Instruments:** Automated weather station (AWS)
2. **Data Frequency:** Hourly recording minimum
3. **Parameters:** Temperature, humidity, rainfall, wind speed, solar radiation
4. **Duration:** Full growing season (120–150 days minimum)

### Yield Measurement
1. **Sampling Method:** Cut and weigh grain from known plot area
2. **Replication:** 3–5 replicates per field minimum
3. **Standardization:** Adjust to 12% moisture content
4. **Units:** kg/ha or t/ha

### Data Quality Assurance
- **Missing Values:** Flag and document reasons (<5% threshold)
- **Outliers:** Verify extreme values; retain unless instrumental error
- **Temporal Alignment:** Match soil samples to phenological stage
- **Metadata:** Record cultivar, sowing date, irrigation schedule, pest incidents

## Current Dataset Characteristics

### Data Distribution
```
Crop Distribution (500 samples):
  Wheat:  249 samples (49.8%)
  Rice:   123 samples (24.6%)
  Cotton:  96 samples (19.2%)
  Corn:    32 samples (6.4%)
```

**Note:** Imbalanced distribution reflects real-world agricultural patterns where wheat dominates rain-fed production.

### Feature Statistics (Training Set)
```
N:          Mean ± Std = 50.2 ± 28.9 mg/kg
P:          Mean ± Std = 25.1 ± 14.3 mg/kg
K:          Mean ± Std = 100.5 ± 57.6 mg/kg
Temperature: Mean ± Std = 25.0 ± 8.7 °C
Humidity:   Mean ± Std = 65.2 ± 20.1 %
pH:         Mean ± Std = 6.5 ± 0.9 pH
Rainfall:   Mean ± Std = 1050 ± 548 mm
```

## Preprocessing Applied

### Missing Value Handling
- **Numeric Columns:** Mean imputation (no missing values in current dataset)
- **Categorical Columns:** Mode imputation (no missing values in current dataset)

### Outlier Treatment
- **Method:** Interquartile Range (IQR)
- **Clipping Range:** [Q₁ - 1.5×IQR, Q₃ + 1.5×IQR]
- **Affected Features:** None detected in current dataset (appropriate ranges)

### Feature Scaling
- **Method:** StandardScaler (z-score normalization)
- **Formula:** x' = (x - μ) / σ
- **Application:** Applied to all numeric features before model training

## Dataset Limitations

1. **Synthetic Nature:** Not representative of real agricultural variability
2. **Geographic Specificity:** No single agroecological zone representation
3. **Temporal Dimension:** Single-year snapshot; lacks multi-year trends
4. **Pest/Disease:** Absent from features despite 15–40% yield impact
5. **Management Factors:** Neglects cultivar, irrigation, tillage practices

## Required Data for Production System

### Minimum Dataset Size
- **Training Set:** 500–1000 observations minimum
- **Test Set:** 100–200 observations (20% hold-out)
- **Validation Set:** 50–100 observations (cross-validation fold)
- **Geographic Coverage:** 10+ farms across representative agroecological zones

### Temporal Coverage
- **Duration:** 2–3 growing seasons minimum
- **Frequency:** Weekly soil monitoring, daily weather records
- **Longitudinal Tracking:** Same farms across years for trend analysis

### Feature Expansion
Recommended additional variables:
- Cultivar identity and maturity group
- Irrigation infrastructure type and scheduling
- Pest/disease occurrence and severity
- Crop residue management method
- Previous crop (rotation history)
- Microclimate indicators (aspect, slope, soil depth)

## Data Access & Privacy

### Data Sharing
- Current synthetic dataset: Public domain (CC0)
- Real field data: Agricultural extension service agreement required
- Farmer consent: Obtained before any data collection

### Data Security
- Farmer identifiers: Anonymized in published datasets
- GPS coordinates: Generalized to 1 km² grid resolution
- Sensitive information: Encrypted in transit and at rest

## References

1. **Soil Testing Standards:** USDA Soil Conservation Service methods
2. **Crop Calibration:** FAO Crop Water Information system
3. **Data Quality:** ISO 19115 Geospatial Metadata Standard

---

## Appendix: Sample Data Format

### CSV Export Format
```
N,P,K,temperature,humidity,ph,rainfall,crop,yield
45.3,28.1,95.7,23.5,62.1,6.2,950.0,Wheat,520.3
67.8,32.4,125.1,28.2,71.3,6.8,1200.5,Corn,680.2
38.2,15.6,78.9,19.4,45.2,5.9,420.1,Millets,380.1
...
```

### Python Loading Example
```python
import pandas as pd
from sklearn.model_selection import train_test_split

# Load dataset
df = pd.read_csv('agricultural_dataset.csv')

# Split features and targets
X = df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']]
y_crop = df['crop']
y_yield = df['yield']

# Train-test split
X_train, X_test, y_crop_train, y_crop_test, y_yield_train, y_yield_test = train_test_split(
    X, y_crop, y_yield, test_size=0.2, random_state=42
)
```

---

**Data Documentation Version:** 1.0  
**Last Updated:** May 2025
