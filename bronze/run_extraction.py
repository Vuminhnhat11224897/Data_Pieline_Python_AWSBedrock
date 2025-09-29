#!/usr/bin/env python3
"""
Bronze Layer Data Extraction Script

This script extracts raw data from PostgreSQL database and saves it
along with metadata for further processing in Silver Layer.
"""

import sys
import logging
from pathlib import Path
from datetime import datetime

# Add the parent directory to the path to import modules
sys.path.append(str(Path(__file__).parent.parent))

from extractors.postgres_connector import PostgresConnector
from extractors.data_extractor import DataExtractor
from metadata.metadata_tracker import MetadataTracker

def setup_logging():
    """Setup logging configuration"""
    log_dir = Path(__file__).parent / "logs"
    log_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"bronze_extraction_{timestamp}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return log_file

def main():
    """Main extraction process"""
    try:
        # Setup logging
        log_file = setup_logging()
        logger = logging.getLogger(__name__)
        logger.info("Starting Bronze Layer data extraction...")
        
        # Initialize components
        logger.info("Initializing extraction components...")
        extractor = DataExtractor()
        metadata_tracker = MetadataTracker()
        
        # Extract all data
        logger.info("Extracting data from PostgreSQL...")
        start_time = datetime.now()
        
        dataframes = extractor.extract_all()
        
        end_time = datetime.now()
        extraction_duration = (end_time - start_time).total_seconds()
        
        logger.info(f"Data extraction completed in {extraction_duration:.2f} seconds")
        
        # Save raw data
        logger.info("Saving raw data files...")
        saved_files = extractor.save_raw_data(dataframes)
        
        # Save metadata
        logger.info("Saving extraction metadata...")
        extraction_info = {
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "duration_seconds": extraction_duration,
            "log_file": str(log_file),
            "saved_files": saved_files
        }
        
        metadata_path = metadata_tracker.save_extraction_metadata(
            dataframes, 
            extraction_info
        )
        
        # Generate data quality report
        logger.info("Generating data quality report...")
        quality_report_path = metadata_tracker.save_data_quality_report(dataframes)
        
        # Summary
        logger.info("=== EXTRACTION SUMMARY ===")
        logger.info(f"Total tables extracted: {len(dataframes)}")
        logger.info(f"Total rows extracted: {sum(len(df) for df in dataframes.values())}")
        logger.info(f"Duration: {extraction_duration:.2f} seconds")
        logger.info(f"Metadata saved to: {metadata_path}")
        logger.info(f"Quality report saved to: {quality_report_path}")
        
        # Print table details
        for name, df in dataframes.items():
            logger.info(f"  {name}: {len(df)} rows, {len(df.columns)} columns")
        
        logger.info("Bronze Layer extraction completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Bronze Layer extraction failed: {e}")
        raise
        
if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nExtraction interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)
