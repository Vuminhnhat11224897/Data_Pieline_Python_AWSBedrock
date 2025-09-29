#!/usr/bin/env python3
"""
Advanced test script for PostgreSQL connector
Tests all advanced features of the new postgres_connector
"""

import sys
import logging
from pathlib import Path

# Add the parent directory to the path
sys.path.append(str(Path(__file__).parent.parent.parent))

from bronze.extractors.postgres_connector import PostgresConnector

def test_advanced_features():
    """Test advanced features of PostgresConnector"""
    logging.basicConfig(level=logging.INFO, 
                       format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    logger = logging.getLogger(__name__)
    
    try:
        # Test with context manager
        logger.info("=== Testing Context Manager ===")
        with PostgresConnector() as conn:
            logger.info("✅ Context manager initialized")
            
            # Test database stats
            logger.info("=== Testing Database Stats ===")
            stats = conn.get_database_stats()
            logger.info(f"📊 Database: {stats['db_info']['database_name']}")
            logger.info(f"📊 Size: {stats['db_size']['database_size']}")
            logger.info(f"📊 Tables: {stats['table_count']}")
            logger.info(f"📊 Active connections: {stats['connection_info']['active_connections']}")
            
            # Test list tables
            logger.info("=== Testing List Tables ===")
            tables = conn.list_tables()
            logger.info(f"📋 Found {len(tables)} tables: {', '.join(tables[:5])}...")
            
            # Test table info for a specific table
            logger.info("=== Testing Table Info ===")
            if 'profiles' in tables:
                table_info = conn.get_table_info('profiles')
                logger.info(f"🔍 Table 'profiles' has {table_info['row_count']} rows")
                logger.info(f"🔍 Columns: {[col['name'] for col in table_info['columns']]}")
                logger.info(f"🔍 Primary key: {table_info['primary_key']}")
            
            # Test batch queries
            logger.info("=== Testing Batch Queries ===")
            batch_queries = {
                'table_count': "SELECT count(*) as total_tables FROM information_schema.tables WHERE table_schema = 'public'",
                'profile_types': "SELECT profile_type, count(*) as count FROM profiles GROUP BY profile_type",
                'recent_wallets': "SELECT count(*) as recent_wallets FROM wallets WHERE created_at > NOW() - INTERVAL '30 days'"
            }
            
            batch_results = conn.execute_batch_queries(batch_queries)
            for query_name, result_df in batch_results.items():
                logger.info(f"📊 {query_name}: {result_df.iloc[0].to_dict()}")
            
            # Test extract table with conditions
            logger.info("=== Testing Conditional Extract ===")
            kid_profiles = conn.extract_table(
                'profiles', 
                condition="profile_type = 'kid'", 
                columns=['id', 'full_name', 'gender'],
                limit=5
            )
            logger.info(f"👥 Extracted {len(kid_profiles)} kid profiles (limited to 5)")
            logger.info(f"👥 Sample names: {kid_profiles['full_name'].tolist()}")
            
        logger.info("✅ All advanced tests completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Advanced test failed: {e}")
        return False

def test_error_handling():
    """Test error handling capabilities"""
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("=== Testing Error Handling ===")
        
        # Test with invalid query
        with PostgresConnector() as conn:
            try:
                conn.execute_query("SELECT * FROM non_existent_table")
            except Exception as e:
                logger.info(f"✅ Properly caught invalid table error: {type(e).__name__}")
            
            # Test with invalid table info
            try:
                conn.get_table_info('non_existent_table')
            except Exception as e:
                logger.info(f"✅ Properly caught table info error: {type(e).__name__}")
        
        logger.info("✅ Error handling tests completed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error handling test failed: {e}")
        return False

def main():
    """Run all advanced tests"""
    logger = logging.getLogger(__name__)
    logger.info("🚀 Starting Advanced PostgresConnector Tests")
    
    success = True
    
    # Test advanced features
    if not test_advanced_features():
        success = False
    
    # Test error handling
    if not test_error_handling():
        success = False
    
    if success:
        logger.info("🎉 All tests passed successfully!")
    else:
        logger.error("❌ Some tests failed!")
    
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