import os
import sys
import pandas as pd
import logging
from data_loader.loader import load_all_datasets
from processing.cleaner import clean_and_merge_data, normalize_columns
from feature_engineering.features import engineer_features, calculate_volatility
from models.risk_model import RiskModel
from dashboard.charts import generate_all_plots

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("pipeline.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

# Configuration - Paths
DATA_ROOT = r"D:\UIDAI_hackathon\data_set"
ENROLMENT_PATH = os.path.join(DATA_ROOT, "api_data_aadhar_enrolment")
DEMOGRAPHIC_PATH = os.path.join(DATA_ROOT, "api_data_aadhar_demographic")
BIOMETRIC_PATH = os.path.join(DATA_ROOT, "api_data_aadhar_biometric")
OUTPUT_DIR = r"D:\UIDAI_hackathon\DeliverySetu\output"
PLOTS_DIR = os.path.join(OUTPUT_DIR, "plots")

def main():
    logging.info("Starting DeliverySetu Pipeline...")
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(PLOTS_DIR, exist_ok=True)
    
    # 1. Load Data
    enrol_df, demo_df, bio_df = load_all_datasets(ENROLMENT_PATH, DEMOGRAPHIC_PATH, BIOMETRIC_PATH)
    
    if enrol_df.empty or demo_df.empty or bio_df.empty:
        logging.error("Failed to load one or more datasets. Exiting.")
        return

    # Normalize cols for volatility calculation consistency
    enrol_df = normalize_columns(enrol_df)
    
    # 2. Calculate Volatility (before aggregation)
    logging.info("Calculating Seasonal Volatility from raw enrolment data...")
    # Pass dictionary of raw dfs to calculate_volatility
    volatility_df = calculate_volatility({'enrol': enrol_df})
    
    # 3. Clean & Merge (Aggregates to Zone Level)
    merged_df = clean_and_merge_data(enrol_df, demo_df, bio_df)
    
    # Merge Volatility back into Aggregated Data
    if not volatility_df.empty:
        logging.info("Merging Volatility features...")
        merged_df = pd.merge(merged_df, volatility_df, on=['state', 'district'], how='left')
    
    # 4. Feature Engineering
    logging.info("Engineering Features...")
    processed_df = engineer_features(merged_df)
    
    # 5. Modeling
    risk_model = RiskModel()
    ml_features = [
        'address_update_rate', 'mobile_update_rate', 'biometric_update_rate',
        'update_ratio', 'demographic_stability_index', 'seasonal_volatility',
        'enrolment_growth_rate'
    ]
    
    final_df = risk_model.run(processed_df, ml_features)
    
    # 6. Save Output
    output_path = os.path.join(OUTPUT_DIR, "zone_risk_output.csv")
    final_df.to_csv(output_path, index=False)
    logging.info(f"Risk analysis saved to {output_path}")
    
    # 7. Generate Plots
    generate_all_plots(final_df, PLOTS_DIR, ml_features)
    logging.info("Plots generated successfully.")
    
    logging.info("Pipeline Completed Successfully.")

if __name__ == "__main__":
    main()
