import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import os
import logging

def set_style():
    sns.set_style("whitegrid")
    plt.rcParams["figure.figsize"] = (10, 6)

def plot_top_risky_districts(df: pd.DataFrame, output_dir: str):
    """
    Bar chart of top 20 districts by risk score.
    """
    top_20 = df.sort_values(by='risk_score', ascending=False).head(20)
    plt.figure()
    sns.barplot(data=top_20, x='risk_score', y='district', hue='risk_level', palette='viridis')
    plt.title('Top 20 High-Risk Districts')
    plt.xlabel('Risk Score')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'top_20_risky_districts.png'))
    plt.close()

def plot_risk_distribution(df: pd.DataFrame, output_dir: str):
    """
    Histogram of risk scores.
    """
    plt.figure()
    sns.histplot(df['risk_score'], bins=30, kde=True, color='blue')
    plt.title('Risk Score Distribution')
    plt.savefig(os.path.join(output_dir, 'risk_score_distribution.png'))
    plt.close()

def plot_correlation_matrix(df: pd.DataFrame, features: list, output_dir: str):
    """
    Correlation heatmap of features.
    """
    corr = df[features].corr()
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr, annot=True, cmap='coolwarm', fmt=".2f")
    plt.title('Feature Correlation Matrix')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'feature_correlation.png'))
    plt.close()

def plot_clusters(df: pd.DataFrame, output_dir: str):
    """
    Scatter plot of zones colored by cluster.
    """
    plt.figure()
    # Using first two numeric features or risk_score vs stability for 2D visualization
    sns.scatterplot(data=df, x='risk_score', y='demographic_stability_index', hue='cluster_id', palette='deep', s=100)
    plt.title('Cluster Analysis: Risk vs Stability')
    plt.savefig(os.path.join(output_dir, 'cluster_scatter.png'))
    plt.close()

def generate_all_plots(df: pd.DataFrame, output_dir: str, features: list):
    set_style()
    os.makedirs(output_dir, exist_ok=True)
    
    logging.info("Generating Top 20 Risky Districts Plot...")
    plot_top_risky_districts(df, output_dir)
    
    logging.info("Generating Risk Distribution Plot...")
    plot_risk_distribution(df, output_dir)
    
    logging.info("Generating Correlation Matrix...")
    plot_correlation_matrix(df, features, output_dir)
    
    logging.info("Generating Cluster Plot...")
    plot_clusters(df, output_dir)
