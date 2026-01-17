import pandas as pd
import logging
import re

def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalizes column names: lowercase, strip spaces, replace spaces/special chars with underscores.
    """
    df.columns = df.columns.str.lower().str.strip().str.replace(r'[^a-zA-Z0-9]', '_', regex=True)
    return df

def aggregate_data(df: pd.DataFrame, group_cols: list) -> pd.DataFrame:
    """
    Aggregates data by State and District, summing numeric columns.
    """
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    # Ensure group_cols are not in numeric_cols to avoid ambiguity
    agg_cols = [col for col in numeric_cols if col not in group_cols and col != 'pincode']
    
    if not agg_cols:
        return df[group_cols].drop_duplicates()
        
    return df.groupby(group_cols)[agg_cols].sum().reset_index()

def normalize_state_names(df: pd.DataFrame, state_col: str = 'state') -> pd.DataFrame:
    """
    Standardizes state names to handle duplicates and variations.
    """
    if state_col not in df.columns:
        return df
        
    # Mapping dictionary for normalization
    state_map = {
        'chhatisgarh': 'chhattisgarh',
        'chatishgarh': 'chhattisgarh',
        'orissa': 'odisha',
        'pondicherry': 'puducherry',
        'uttaranchal': 'uttarakhand',
        'jammu & kashmir': 'jammu and kashmir',
        'j & k': 'jammu and kashmir',
        'j and k': 'jammu and kashmir',
        'dadra & nagar haveli': 'dadra and nagar haveli and daman and diu',
        'dadra and nagar haveli': 'dadra and nagar haveli and daman and diu',
        'daman & diu': 'dadra and nagar haveli and daman and diu',
        'daman and diu': 'dadra and nagar haveli and daman and diu',
        'andaman & nicobar islands': 'andaman and nicobar islands',
        'andaman & nicobar': 'andaman and nicobar islands',
        'a & n islands': 'andaman and nicobar islands',
        'delhi': 'nct of delhi',
        'new delhi': 'nct of delhi',
        'west bangal': 'west bengal',
        'west bengli': 'west bengal',
        'westbengal': 'west bengal',
        'tamilnadu': 'tamil nadu',
        'telangana': 'telangana'
    }
    
    # Apply mapping: Lowercase first, squash spaces, then map
    df[state_col] = df[state_col].astype(str).str.lower().str.replace(r'\s+', ' ', regex=True).str.strip()
    df[state_col] = df[state_col].replace(state_map)
    
    return df

def clean_garbage_rows(df: pd.DataFrame) -> pd.DataFrame:
    """
    Removes rows where State or District contain invalid characters or look like garbage.
    """
    original_count = len(df)
    
    # State Cleaning
    if 'state' in df.columns:
        # Drop if 'state' has digits
        df = df[~df['state'].str.contains(r'\d', na=False)]
        # Drop if too short or special chars
        df = df[df['state'].str.len() > 2]
        df = df[~df['state'].str.contains(r'[?@!#$%^&*()=<>/{}]', regex=True)]
        # Garbage starts
        garbage_starts = ['raja', 'test', 'demo', '123', 'xyz']
        df = df[~df['state'].str.lower().str.startswith(tuple(garbage_starts))]
    
    # District Cleaning
    if 'district' in df.columns:
        # Normalize: Lower, space squash
        df['district'] = df['district'].astype(str).str.lower().str.replace(r'\s+', ' ', regex=True).str.strip()
        # Drop pure numbers (e.g. "1000")
        df = df[~df['district'].str.match(r'^\d+$', na=False)]
        # Drop garbage starts
        garbage_starts_dist = ['test', 'demo', 'xyz', 'raja']
        df = df[~df['district'].str.startswith(tuple(garbage_starts_dist))]
        # Drop weird chars
        df = df[~df['district'].str.contains(r'[?@!#$%^&*()=<>/{}]', regex=True)]
    
    dropped = original_count - len(df)
    if dropped > 0:
        logging.warning(f"Dropped {dropped} garbage rows.")
        
    return df

def clean_and_merge_data(enrolment_df, demographic_df, biometric_df):
    """
    Cleans, normalizes, aggregates, and merges the three datasets on State and District.
    """
    # 1. Normalize Columns
    enrolment_df = normalize_columns(enrolment_df)
    demographic_df = normalize_columns(demographic_df)
    biometric_df = normalize_columns(biometric_df)
    
    # 1.5 Normalize State Names
    enrolment_df = normalize_state_names(enrolment_df)
    demographic_df = normalize_state_names(demographic_df)
    biometric_df = normalize_state_names(biometric_df)
    
    # 1.6 Remove Garbage & Normalize Districts
    enrolment_df = clean_garbage_rows(enrolment_df)
    demographic_df = clean_garbage_rows(demographic_df)
    biometric_df = clean_garbage_rows(biometric_df)
    
    # 2. Check keys
    join_keys = ['state', 'district']
    for df, name in zip([enrolment_df, demographic_df, biometric_df], ['Enrolment', 'Demographic', 'Biometric']):
        missing = [key for key in join_keys if key not in df.columns]
        if missing:
            raise KeyError(f"Missing join keys {missing} in {name} dataset.")

    # 3. Aggregate at Zone Level
    logging.info("Aggregating datasets to Zone level (State + District)...")
    enrol_agg = aggregate_data(enrolment_df, join_keys)
    demo_agg = aggregate_data(demographic_df, join_keys)
    bio_agg = aggregate_data(biometric_df, join_keys)
    
    # 4. Merge
    logging.info("Merging datasets...")
    merged_df = pd.merge(enrol_agg, demo_agg, on=join_keys, how='outer', suffixes=('_enrol', '_demo'))
    merged_df = pd.merge(merged_df, bio_agg, on=join_keys, how='outer')
    
    # Fill NaNs
    merged_df.fillna(0, inplace=True)
    
    # 5. Clean text columns (Title Case)
    merged_df['state'] = merged_df['state'].astype(str).str.title()
    merged_df['district'] = merged_df['district'].astype(str).str.title()
    
    logging.info(f"Final Merged Data Shape: {merged_df.shape}")
    return merged_df
