import json
import os
from pathlib import Path
from datetime import datetime
import pandas as pd
import logging

class MetadataTracker:
    """
    Metadata tracker for Bronze Layer - tracks extraction metadata
    """
    
    def __init__(self, metadata_dir=None):
        """
        Initialize metadata tracker
        
        Args:
            metadata_dir (str): Directory to store metadata files
        """
        if metadata_dir is None:
            metadata_dir = Path(__file__).parent.parent / "data" / "metadata"
        
        self.metadata_dir = Path(metadata_dir)
        os.makedirs(self.metadata_dir, exist_ok=True)
    
    def save_extraction_metadata(self, dataframes, extraction_info=None):
        """
        Save metadata about extracted dataframes
        
        Args:
            dataframes (dict): Dictionary of extracted DataFrames
            extraction_info (dict): Additional extraction information
            
        Returns:
            str: Path to saved metadata file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        metadata = {
            "extraction_id": f"extraction_{timestamp}",
            "extraction_time": datetime.now().isoformat(),
            "total_tables": len(dataframes),
            "tables": {}
        }
        
        # Add additional extraction info if provided
        if extraction_info:
            metadata.update(extraction_info)
        
        # Generate metadata for each table
        for name, df in dataframes.items():
            table_metadata = {
                "table_name": name,
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": list(df.columns),
                "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
                "memory_usage_mb": round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2),
                "null_counts": df.isnull().sum().to_dict(),
                "duplicate_rows": df.duplicated().sum()
            }
            
            # Add basic statistics for numeric columns
            numeric_columns = df.select_dtypes(include=['number']).columns
            if len(numeric_columns) > 0:
                table_metadata["numeric_summary"] = df[numeric_columns].describe().to_dict()
            
            metadata["tables"][name] = table_metadata
        
        # Calculate total statistics
        metadata["total_rows"] = sum(len(df) for df in dataframes.values())
        metadata["total_memory_mb"] = sum(
            round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2) 
            for df in dataframes.values()
        )
        
        # Save metadata to file
        metadata_path = self.metadata_dir / f"extraction_metadata_{timestamp}.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False, default=str)
            
        logging.info(f"Metadata saved to {metadata_path}")
        return str(metadata_path)
    
    def load_metadata(self, metadata_file):
        """
        Load metadata from file
        
        Args:
            metadata_file (str): Path to metadata file
            
        Returns:
            dict: Metadata dictionary
        """
        try:
            with open(metadata_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logging.error(f"Error loading metadata from {metadata_file}: {e}")
            raise
    
    def get_latest_metadata(self):
        """
        Get the latest extraction metadata
        
        Returns:
            dict: Latest metadata or None if no metadata files found
        """
        try:
            metadata_files = list(self.metadata_dir.glob("extraction_metadata_*.json"))
            if not metadata_files:
                logging.warning("No metadata files found")
                return None
            
            # Get the most recent metadata file
            latest_file = max(metadata_files, key=lambda x: x.stat().st_mtime)
            return self.load_metadata(latest_file)
            
        except Exception as e:
            logging.error(f"Error getting latest metadata: {e}")
            return None
    
    def save_data_quality_report(self, dataframes, report_info=None):
        """
        Save data quality report
        
        Args:
            dataframes (dict): Dictionary of DataFrames to analyze
            report_info (dict): Additional report information
            
        Returns:
            str: Path to saved report file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        quality_report = {
            "report_id": f"quality_report_{timestamp}",
            "report_time": datetime.now().isoformat(),
            "tables": {}
        }
        
        if report_info:
            quality_report.update(report_info)
        
        for name, df in dataframes.items():
            table_quality = {
                "table_name": name,
                "total_rows": len(df),
                "total_columns": len(df.columns),
                "completeness": {
                    "complete_rows": len(df.dropna()),
                    "incomplete_rows": len(df) - len(df.dropna()),
                    "completeness_rate": round((len(df.dropna()) / len(df)) * 100, 2) if len(df) > 0 else 0
                },
                "uniqueness": {
                    "duplicate_rows": df.duplicated().sum(),
                    "unique_rows": len(df) - df.duplicated().sum(),
                    "uniqueness_rate": round(((len(df) - df.duplicated().sum()) / len(df)) * 100, 2) if len(df) > 0 else 0
                },
                "column_details": {}
            }
            
            # Analyze each column
            for col in df.columns:
                col_data = {
                    "dtype": str(df[col].dtype),
                    "null_count": df[col].isnull().sum(),
                    "null_percentage": round((df[col].isnull().sum() / len(df)) * 100, 2) if len(df) > 0 else 0,
                    "unique_values": df[col].nunique(),
                    "unique_percentage": round((df[col].nunique() / len(df)) * 100, 2) if len(df) > 0 else 0
                }
                
                # Add sample values
                non_null_values = df[col].dropna()
                if len(non_null_values) > 0:
                    col_data["sample_values"] = non_null_values.head(5).tolist()
                
                table_quality["column_details"][col] = col_data
            
            quality_report["tables"][name] = table_quality
        
        # Save quality report
        report_path = self.metadata_dir / f"data_quality_report_{timestamp}.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(quality_report, f, indent=2, ensure_ascii=False, default=str)
            
        logging.info(f"Data quality report saved to {report_path}")
        return str(report_path)
