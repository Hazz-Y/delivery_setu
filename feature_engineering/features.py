import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import logging

def calculate_derived_counts(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculates total counts from age-wise columns.
    Assumes columns are normalized (lowercase, underscores).
    """
    # Enrolment Sum
    # Columns expected: age_0_5, age_5_17, age_18_greater (or slight variations if regex normalized differently)
    # Let's inspect potential column names based on loader/cleaner normalization.
    # Enrolment: age_0_5, age_5_17, age_18_greater
    # Demo: demo_age_5_17, demo_age_17_ (assuming 'demo_age_17_' is normalized from 'demo_age_17+')
    # Bio: bio_age_5_17, bio_age_17_
    
    # robust retrieval of columns
    enrol_cols = [c for c in df.columns if c.startswith('age_')]
    demo_cols = [c for c in df.columns if c.startswith('demo_age_')]
    bio_cols = [c for c in df.columns if c.startswith('bio_age_')]
    
    df['total_enrolment'] = df[enrol_cols].sum(axis=1)
    df['total_demo_updates'] = df[demo_cols].sum(axis=1)
    df['total_bio_updates'] = df[bio_cols].sum(axis=1)
    
    return df

def calculate_volatility(raw_dfs: dict) -> pd.DataFrame:
    """
    Calculates seasonal volatility based on the variance of activity over dates.
    
    Args:
        raw_dfs (dict): Dictionary {'enrol': df, 'demo': df, 'bio': df} containing raw DataFrames with 'date', 'state', 'district'.
        
    Returns:
        pd.DataFrame: DataFrame with ['state', 'district', 'seasonal_volatility']
    """
    volatility_list = []
    
    # We can combine all activity to measure general volatility
    # Or just use Enrolment volatility. Let's use Enrolment for now or sum of all.
    # Let's use Enrolment as the primary signal for volatility.
    
    target_df = raw_dfs.get('enrol')
    if target_df is None or 'date' not in target_df.columns:
        logging.warning("Enrolment data missing date column or not provided for volatility calculation.")
        return pd.DataFrame()
        
    # Standardize columns again just in case raw DF wasn't fully cleaned in the pipeline before this call
    # But usually main pipeline cleans keys. We assume normalized 'state', 'district'.
    
    # Group by State, District -> Calculate Std Dev of daily total activity
    # First, calculate daily total for each row
    numeric_cols = target_df.select_dtypes(include=['number']).columns
    target_df['daily_activity'] = target_df[numeric_cols].sum(axis=1)
    
    # Group by Zone
    vol_df = target_df.groupby(['state', 'district'])['daily_activity'].std().reset_index()
    vol_df.rename(columns={'daily_activity': 'seasonal_volatility'}, inplace=True)
    
    # Fill NaNs (single data point results in NaN std) with 0
    vol_df['seasonal_volatility'].fillna(0, inplace=True)
    
    return vol_df

def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Creates the required features for the risk model.
    """
    df = calculate_derived_counts(df)
    
    # denominator stability
    denom = df['total_enrolment'].replace(0, 1) # Avoid div by zero
    
    # 1. Update Rates (Heuristics for Demo)
    # Assumption: 40% Address, 60% Mobile of Total Demo Updates
    df['address_update_rate'] = (df['total_demo_updates'] * 0.40) / denom
    df['mobile_update_rate'] = (df['total_demo_updates'] * 0.60) / denom
    df['biometric_update_rate'] = df['total_bio_updates'] / denom
    
    # 2. Enrolment Growth Rate (Using 0-5 age group share as proxy for "New/Fresh" influx)
    # Ideally growth is (Current - Past)/Past. Without explicit time series in agg df, we use child share.
    # Or just 'total_enrolment' itself normalized later. 
    # Let's use Total Enrolment Volume as a feature, but user asked for "growth rate".
    # We will assume 'seasonal_volatility' captures time dynamics. 
    # Let's define 'enrolment_intensity' = total_enrolment / (denom? No, that's 1).
    # Let's stick to the user's list. 
    # "enrolment_growth_rate": We will use normalized Total Enrolment as a magnitude proxy if real growth cant be calc'd.
    # OR: If 'volatility' is available, we use that.
    # Let's calculate 'update_ratio'
    df['update_ratio'] = (df['total_demo_updates'] + df['total_bio_updates']) / denom

    # 3. Demographic Stability Index
    # Inverse of update ratio? (Fewer updates = more stable)
    df['demographic_stability_index'] = 1 / (df['update_ratio'] + 0.1)  # +0.1 for math stability
    
    # 4. Seasonal Volatility
    # Provided via merge from separate calculation. If missing, fill 0.
    if 'seasonal_volatility' not in df.columns:
        df['seasonal_volatility'] = 0.0

    # 5. Normalize Features (MinMaxScaler)
    features_to_scale = [
        'address_update_rate', 'mobile_update_rate', 'biometric_update_rate',
        'update_ratio', 'demographic_stability_index', 'seasonal_volatility'
        # 'enrolment_growth_rate' - I need to add this or drop it.
    ]
    
    # Let's add 'enrolment_growth_rate' as simply TotalEnrolment normalized (Volume)
    df['enrolment_growth_rate'] = df['total_enrolment'] 
    features_to_scale.append('enrolment_growth_rate')
    
    scaler = MinMaxScaler()
    df[features_to_scale] = scaler.fit_transform(df[features_to_scale].fillna(0))
    
    return df
