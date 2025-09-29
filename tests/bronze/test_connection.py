#!/usr/bin/env python3
"""
Test script for PostgreSQL connection
"""

import sys
from pathlib import Path

# Add the parent directory to the path
sys.path.append(str(Path(__file__).parent.parent.parent))

from bronze.extractors.postgres_connector import PostgresConnector
import logging

def test_connection():
    """Test PostgreSQL connection"""
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    try:
        # Initialize connector
        connector = PostgresConnector()
        
        # Test connection
        logger.info("Testing database connection...")
        if connector.test_connection():
            logger.info("✅ Database connection successful!")
            
            # Test a simple query
            logger.info("Testing simple query...")
            result = connector.execute_query("SELECT current_database(), current_user, now()")
            logger.info(f"Query result: {result.iloc[0].to_dict()}")
            
            return True
        else:
            logger.error("❌ Database connection failed!")
            return False
            
    except Exception as e:
        logger.error(f"❌ Error testing connection: {e}")
        return False
    finally:
        try:
            connector.close()
        except:
            pass

if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)