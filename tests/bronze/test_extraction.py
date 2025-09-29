#!/usr/bin/env python3
"""
Test script for Bronze Layer data extraction
"""

import sys
import logging
from pathlib import Path

# Add the parent directory to the path
sys.path.append(str(Path(__file__).parent.parent.parent))

from bronze.extractors.data_extractor import DataExtractor
from bronze.metadata.metadata_tracker import MetadataTracker

def test_data_extraction():
    """Test data extraction functionality"""
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("=== Testing Data Extraction ===")
        
        # Initialize extractor
        extractor = DataExtractor()
        
        # Test individual extractions
        logger.info("Testing individual table extractions...")
        
        profiles = extractor.extract_profiles_kid()
        logger.info(f"✅ Extracted {len(profiles)} kid profiles")
        
        wallets = extractor.extract_wallets()
        logger.info(f"✅ Extracted {len(wallets)} wallets")
        
        wallet_tx = extractor.extract_wallet_transactions()
        logger.info(f"✅ Extracted {len(wallet_tx)} wallet transactions")
        
        profile_tx = extractor.extract_profile_transactions()
        logger.info(f"✅ Extracted {len(profile_tx)} profile transactions")
        
        missions = extractor.extract_missions()
        logger.info(f"✅ Extracted {len(missions)} missions")
        
        # Test full extraction
        logger.info("Testing full extraction...")
        all_data = extractor.extract_all()
        
        total_rows = sum(len(df) for df in all_data.values())
        logger.info(f"✅ Full extraction completed: {total_rows} total rows")
        
        # Test data quality
        logger.info("Testing data quality checks...")
        for table_name, df in all_data.items():
            if df.empty:
                logger.warning(f"⚠️ {table_name} is empty!")
            else:
                null_cols = df.isnull().sum()
                if null_cols.sum() > 0:
                    logger.info(f"📊 {table_name}: {null_cols.sum()} null values found")
                
        return True
        
    except Exception as e:
        logger.error(f"❌ Data extraction test failed: {e}")
        return False

def test_metadata_tracking():
    """Test metadata tracking functionality"""
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("=== Testing Metadata Tracking ===")
        
        # Initialize components
        extractor = DataExtractor()
        metadata_tracker = MetadataTracker()
        
        # Extract some data
        data = extractor.extract_all()
        
        # Test metadata saving
        logger.info("Testing metadata saving...")
        metadata_path = metadata_tracker.save_extraction_metadata(data)
        logger.info(f"✅ Metadata saved to: {metadata_path}")
        
        # Test quality report
        logger.info("Testing quality report generation...")
        quality_path = metadata_tracker.save_data_quality_report(data)
        logger.info(f"✅ Quality report saved to: {quality_path}")
        
        # Test metadata loading
        logger.info("Testing metadata loading...")
        loaded_metadata = metadata_tracker.load_metadata(metadata_path)
        logger.info(f"✅ Loaded metadata for {loaded_metadata['total_tables']} tables")
        
        # Test latest metadata
        logger.info("Testing latest metadata retrieval...")
        latest = metadata_tracker.get_latest_metadata()
        if latest:
            logger.info(f"✅ Latest metadata: {latest['extraction_id']}")
        else:
            logger.warning("⚠️ No latest metadata found")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Metadata tracking test failed: {e}")
        return False

def test_data_saving():
    """Test data saving functionality"""
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("=== Testing Data Saving ===")
        
        # Initialize extractor
        extractor = DataExtractor()
        
        # Extract data
        data = extractor.extract_all()
        
        # Test saving
        logger.info("Testing data saving...")
        saved_files = extractor.save_raw_data(data)
        
        for table_name, file_info in saved_files.items():
            logger.info(f"✅ {table_name}: {file_info['rows']} rows saved")
            if 'parquet' in file_info:
                logger.info(f"   📄 Parquet: {Path(file_info['parquet']).name}")
            logger.info(f"   📄 CSV: {Path(file_info['csv']).name}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Data saving test failed: {e}")
        return False

def main():
    """Run all Bronze layer tests"""
    logger = logging.getLogger(__name__)
    logger.info("🚀 Starting Bronze Layer Tests")
    
    success = True
    
    # Test data extraction
    if not test_data_extraction():
        success = False
    
    # Test metadata tracking
    if not test_metadata_tracking():
        success = False
    
    # Test data saving
    if not test_data_saving():
        success = False
    
    if success:
        logger.info("🎉 All Bronze layer tests passed!")
    else:
        logger.error("❌ Some Bronze layer tests failed!")
    
    return success

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nTests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)