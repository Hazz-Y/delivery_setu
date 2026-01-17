import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
import logging

class RiskModel:
    def __init__(self):
        pass

    def calculate_rule_based_risk(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates risk_score using the weighted formula:
        0.40 * address + 0.20 * mobile + 0.20 * bio + 0.20 * ratio
        """
        # Ensure features are present
        required = ['address_update_rate', 'mobile_update_rate', 'biometric_update_rate', 'update_ratio']
        for col in required:
            if col not in df.columns:
                raise ValueError(f"Missing required column for rule-based model: {col}")
        
        df['risk_score'] = (
            0.40 * df['address_update_rate'] +
            0.20 * df['mobile_update_rate'] +
            0.20 * df['biometric_update_rate'] +
            0.20 * df['update_ratio']
        )
        return df

    def perform_clustering(self, df: pd.DataFrame, features: list, k: int = 3) -> pd.DataFrame:
        """
        Performs K-Means clustering.
        """
        X = df[features].fillna(0)
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        df['cluster_id'] = kmeans.fit_predict(X)
        return df

    def classify_risk_level(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Classifies risk into Low, Medium, High based on risk_score.
        """
        def get_level(score):
            if score < 0.33:
                return 'Low'
            elif score < 0.66:
                return 'Medium'
            else:
                return 'High'
        
        df['risk_level'] = df['risk_score'].apply(get_level)
        return df

    def run(self, df: pd.DataFrame, ml_features: list) -> pd.DataFrame:
        """
        Runs the full modeling pipeline.
        """
        logging.info("Running Rule-Based Risk Model...")
        df = self.calculate_rule_based_risk(df)
        
        logging.info(f"Running K-Means Clustering on features: {ml_features}...")
        df = self.perform_clustering(df, ml_features)
        
        logging.info("Classifying Risk Levels...")
        df = self.classify_risk_level(df)
        
        return df
