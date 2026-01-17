import os
import glob
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def load_data_from_folder(folder_path: str) -> pd.DataFrame:
    """
    Loads all CSV files from a folder and concatenates them into a single DataFrame.
    
    Args:
        folder_path (str): The directory path containing CSV files.
        
    Returns:
        pd.DataFrame: Concatenated DataFrame of all CSVs in the folder.
    """
    all_files = glob.glob(os.path.join(folder_path, "*.csv"))
    
    if not all_files:
        logging.warning(f"No CSV files found in {folder_path}")
        return pd.DataFrame()
    
    df_list = []
    for filename in all_files:
        try:
            df = pd.read_csv(filename)
            df_list.append(df)
            logging.info(f"Loaded: {os.path.basename(filename)} with shape {df.shape}")
        except Exception as e:
            logging.error(f"Error loading {filename}: {e}")
            
    if df_list:
        combined_df = pd.concat(df_list, ignore_index=True)
        logging.info(f"Total records loaded from {os.path.basename(folder_path)}: {combined_df.shape}")
        return combined_df
    else:
        return pd.DataFrame()

def load_all_datasets(enrolment_path: str, demographic_path: str, biometric_path: str):
    """
    Loads enrolment, demographic, and biometric datasets.
    
    Returns:
        tuple: (enrolment_df, demographic_df, biometric_df)
    """
    logging.info("Loading Enrolment Data...")
    enrolment_df = load_data_from_folder(enrolment_path)
    
    logging.info("Loading Demographic Data...")
    demographic_df = load_data_from_folder(demographic_path)
    
    logging.info("Loading Biometric Data...")
    biometric_df = load_data_from_folder(biometric_path)
    
    return enrolment_df, demographic_df, biometric_df
