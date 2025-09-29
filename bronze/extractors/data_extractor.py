from .postgres_connector import PostgresConnector
import pandas as pd
import os
from datetime import datetime
from pathlib import Path
import logging

class DataExtractor:
    """
    Data extractor for Bronze Layer - extracts raw data from PostgreSQL
    """
    
    def __init__(self, connector=None, config_path=None):
        """
        Initialize data extractor
        
        Args:
            connector: PostgresConnector instance
            config_path: Path to configuration file
        """
        self.connector = connector or PostgresConnector(config_path)
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
    def extract_profiles_kid(self):
        """Extract kid profiles from profiles table"""
        try:
            query = self.connector.config['queries']['profiles_kid']
            logging.info("Extracting kid profiles...")
            return self.connector.execute_query(query)
        except Exception as e:
            logging.error(f"Error extracting kid profiles: {e}")
            raise
    
    def extract_wallets(self):
        """Extract all wallets"""
        try:
            query = self.connector.config['queries']['wallets']
            logging.info("Extracting wallets...")
            return self.connector.execute_query(query)
        except Exception as e:
            logging.error(f"Error extracting wallets: {e}")
            raise
    
    def extract_wallet_transactions(self):
        """Extract wallet transactions"""
        try:
            query = self.connector.config['queries']['wallet_transactions']
            logging.info("Extracting wallet transactions...")
            return self.connector.execute_query(query)
        except Exception as e:
            logging.error(f"Error extracting wallet transactions: {e}")
            raise
    
    def extract_profile_transactions(self):
        """Extract profile transactions"""
        try:
            query = self.connector.config['queries']['profile_transactions']
            logging.info("Extracting profile transactions...")
            return self.connector.execute_query(query)
        except Exception as e:
            logging.error(f"Error extracting profile transactions: {e}")
            raise
    
    def extract_missions(self):
        """Extract missions"""
        try:
            query = self.connector.config['queries']['missions']
            logging.info("Extracting missions...")
            return self.connector.execute_query(query)
        except Exception as e:
            logging.error(f"Error extracting missions: {e}")
            raise
    
    def extract_all(self):
        """
        Extract all required data
        
        Returns:
            dict: Dictionary containing all extracted DataFrames
        """
        logging.info("Starting full data extraction...")
        
        try:
            # Test connection first
            if not self.connector.test_connection():
                raise Exception("Database connection test failed")
            
            # Extract all data
            dfs = {
                'profiles_kid': self.extract_profiles_kid(),
                'wallets': self.extract_wallets(),
                'wallet_transactions': self.extract_wallet_transactions(),
                'profile_transactions': self.extract_profile_transactions(),
                'missions': self.extract_missions()
            }
            
            # Log extraction summary
            for name, df in dfs.items():
                logging.info(f"Extracted {len(df)} rows from {name}")
            
            return dfs
            
        except Exception as e:
            logging.error(f"Error in full data extraction: {e}")
            raise
        finally:
            self.connector.close()
    
    def save_raw_data(self, dataframes, output_dir=None):
        """
        Save raw data to files
        
        Args:
            dataframes (dict): Dictionary of DataFrames to save
            output_dir (str): Output directory path
        """
        if output_dir is None:
            output_dir = Path(__file__).parent.parent / "data" / "raw"
        
        output_dir = Path(output_dir)
        os.makedirs(output_dir, exist_ok=True)
        
        saved_files = {}
        
        for name, df in dataframes.items():
            # Convert UUID columns to string for parquet compatibility
            df_copy = df.copy()
            for col in df_copy.columns:
                if df_copy[col].dtype == 'object':
                    # Check if column contains UUID objects
                    non_null_sample = df_copy[col].dropna()
                    if len(non_null_sample) > 0:
                        sample_value = non_null_sample.iloc[0]
                        if hasattr(sample_value, 'hex'):  # UUID objects have hex attribute
                            df_copy[col] = df_copy[col].astype(str)
            
            # Save as parquet for efficiency
            parquet_path = output_dir / f"{name}_{self.timestamp}.parquet"
            try:
                df_copy.to_parquet(parquet_path, index=False)
            except Exception as e:
                logging.warning(f"Failed to save {name} as parquet: {e}. Saving as CSV only.")
                parquet_path = None
            
            # Also save as CSV for readability
            csv_path = output_dir / f"{name}_{self.timestamp}.csv"
            df_copy.to_csv(csv_path, index=False)
            
            saved_files[name] = {
                'csv': str(csv_path),
                'rows': len(df)
            }
            
            if parquet_path:
                saved_files[name]['parquet'] = str(parquet_path)
            
            logging.info(f"Saved {name} data: {len(df)} rows to {csv_path}")
        
        return saved_files