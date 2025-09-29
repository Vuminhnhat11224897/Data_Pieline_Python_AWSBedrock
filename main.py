#!/usr/bin/env python3
"""
Main entry point for the data pipeline

This script demonstrates the complete data pipeline from Bronze to Gold layers.
Currently implements Bronze layer data extraction.
"""

import sys
import logging
from pathlib import Path

def setup_logging():
    """Setup basic logging"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )

def run_bronze_layer():
    """Run Bronze layer extraction"""
    logger = logging.getLogger(__name__)
    logger.info("Running Bronze layer extraction...")
    
    try:
        # Import and run bronze extraction directly
        import subprocess
        import sys
        
        python_exec = "D:/AI/AI/Scripts/python.exe"
        script_path = Path(__file__).parent / "bronze" / "run_extraction.py"
        
        result = subprocess.run([python_exec, str(script_path)], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("Bronze layer completed successfully")
            return True
        else:
            logger.error(f"Bronze layer failed: {result.stderr}")
            return False
            
    except Exception as e:
        logger.error(f"Bronze layer failed: {e}")
        return False

def main():
    """Main pipeline entry point"""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    logger.info("=== Starting Data Pipeline ===")
    
    # Run Bronze layer
    bronze_success = run_bronze_layer()
    if not bronze_success:
        logger.error("Bronze layer failed. Pipeline stopped.")
        return False
    
    logger.info("=== Bronze layer completed successfully ===")
    
    # TODO: Add Silver layer
    # TODO: Add Gold layer
    
    logger.info("=== Data Pipeline completed successfully ===")
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nPipeline interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)
