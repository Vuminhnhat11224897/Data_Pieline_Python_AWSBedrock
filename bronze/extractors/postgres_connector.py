import pandas as pd
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import SQLAlchemyError
import yaml
import os
from pathlib import Path
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

class PostgresConnector:
    """
    Enhanced PostgreSQL connector for Bronze Layer data extraction
    
    Features:
    - Robust connection management
    - Query execution with error handling
    - Schema inspection capabilities
    - Connection pooling support
    - Comprehensive logging
    """
    
    def __init__(self, config_path: Optional[str] = None, **kwargs):
        """
        Initialize PostgreSQL connector
        
        Args:
            config_path (str): Path to database configuration file
            **kwargs: Override configuration parameters
        """
        self.logger = logging.getLogger(__name__)
        
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Override config with kwargs if provided
        if kwargs:
            self.config['postgres'].update(kwargs)
            
        # Build connection string
        self.connection_string = self._build_connection_string()
        
        # Initialize engine
        self.engine = None
        self._connection_pool_size = self.config.get('connection_pool_size', 5)
        self._max_overflow = self.config.get('max_overflow', 10)
        
        self.logger.info("PostgresConnector initialized")
        
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load database configuration from YAML file"""
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "db_config.yaml"
            
        try:
            with open(config_path, 'r', encoding='utf-8') as file:
                config = yaml.safe_load(file)
                self.logger.debug(f"Configuration loaded from {config_path}")
                return config
        except FileNotFoundError:
            self.logger.error(f"Configuration file not found: {config_path}")
            raise
        except yaml.YAMLError as e:
            self.logger.error(f"Error parsing YAML configuration: {e}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error loading configuration: {e}")
            raise
            
    def _build_connection_string(self) -> str:
        """Build PostgreSQL connection string with connection pooling"""
        pg_config = self.config['postgres']
        
        required_keys = ['user', 'password', 'host', 'port', 'database']
        for key in required_keys:
            if key not in pg_config:
                raise ValueError(f"Missing required configuration key: {key}")
        
        connection_string = (
            f"postgresql+psycopg2://{pg_config['user']}:{pg_config['password']}"
            f"@{pg_config['host']}:{pg_config['port']}/{pg_config['database']}"
        )
        
        self.logger.debug("Connection string built successfully")
        return connection_string
    
    def connect(self) -> None:
        """Establish database connection with connection pooling"""
        try:
            if self.engine is None:
                self.engine = create_engine(
                    self.connection_string,
                    pool_size=self._connection_pool_size,
                    max_overflow=self._max_overflow,
                    pool_pre_ping=True,  # Verify connections before use
                    pool_recycle=3600,   # Recycle connections after 1 hour
                    echo=False  # Set to True for SQL debugging
                )
                
            # Test the connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                
            self.logger.info("Database connection established successfully")
            
        except SQLAlchemyError as e:
            self.logger.error(f"SQLAlchemy error connecting to database: {e}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error connecting to database: {e}")
            raise
            
    def execute_query(self, query: str, params: Optional[Dict] = None) -> pd.DataFrame:
        """
        Execute SQL query and return DataFrame
        
        Args:
            query (str): SQL query to execute
            params (dict): Query parameters for parameterized queries
            
        Returns:
            pd.DataFrame: Query results
        """
        if not self.engine:
            self.connect()
            
        try:
            self.logger.debug(f"Executing query: {query[:100]}...")
            
            start_time = datetime.now()
            
            if params:
                result_df = pd.read_sql_query(text(query), self.engine, params=params)
            else:
                result_df = pd.read_sql_query(text(query), self.engine)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            self.logger.info(f"Query executed successfully. "
                           f"Rows: {len(result_df)}, "
                           f"Columns: {len(result_df.columns)}, "
                           f"Time: {execution_time:.3f}s")
            
            return result_df
            
        except SQLAlchemyError as e:
            self.logger.error(f"SQL execution error: {e}")
            raise
        except pd.errors.DatabaseError as e:
            self.logger.error(f"Pandas database error: {e}")
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error executing query: {e}")
            raise
    
    def extract_table(self, table_name: str, condition: Optional[str] = None, 
                     columns: Optional[List[str]] = None, limit: Optional[int] = None) -> pd.DataFrame:
        """
        Extract data from specific table with optional filtering
        
        Args:
            table_name (str): Name of the table
            condition (str): Optional WHERE condition
            columns (list): Optional list of specific columns to select
            limit (int): Optional LIMIT clause
            
        Returns:
            pd.DataFrame: Table data
        """
        # Build column list
        if columns:
            column_str = ", ".join(columns)
        else:
            column_str = "*"
            
        # Build query
        query = f"SELECT {column_str} FROM {table_name}"
        
        if condition:
            query += f" WHERE {condition}"
            
        if limit:
            query += f" LIMIT {limit}"
        
        self.logger.debug(f"Extracting from table: {table_name}")
        return self.execute_query(query)
    
    def get_table_info(self, table_name: str) -> Dict[str, Any]:
        """
        Get detailed information about a table
        
        Args:
            table_name (str): Name of the table
            
        Returns:
            dict: Table information including columns, types, etc.
        """
        if not self.engine:
            self.connect()
            
        try:
            inspector = inspect(self.engine)
            
            # Get basic table info
            columns_info = inspector.get_columns(table_name)
            pk_constraint = inspector.get_pk_constraint(table_name)
            foreign_keys = inspector.get_foreign_keys(table_name)
            indexes = inspector.get_indexes(table_name)
            
            # Get row count
            count_query = f"SELECT COUNT(*) as row_count FROM {table_name}"
            row_count = self.execute_query(count_query).iloc[0]['row_count']
            
            table_info = {
                'table_name': table_name,
                'row_count': row_count,
                'columns': [
                    {
                        'name': col['name'],
                        'type': str(col['type']),
                        'nullable': col['nullable'],
                        'default': col.get('default')
                    } for col in columns_info
                ],
                'primary_key': pk_constraint['constrained_columns'] if pk_constraint else [],
                'foreign_keys': [
                    {
                        'constrained_columns': fk['constrained_columns'],
                        'referenced_table': fk['referred_table'],
                        'referenced_columns': fk['referred_columns']
                    } for fk in foreign_keys
                ],
                'indexes': [
                    {
                        'name': idx['name'],
                        'columns': idx['column_names'],
                        'unique': idx['unique']
                    } for idx in indexes
                ]
            }
            
            self.logger.info(f"Retrieved info for table: {table_name}")
            return table_info
            
        except Exception as e:
            self.logger.error(f"Error getting table info for {table_name}: {e}")
            raise
    
    def list_tables(self, schema: Optional[str] = None) -> List[str]:
        """
        List all tables in the database or specific schema
        
        Args:
            schema (str): Optional schema name
            
        Returns:
            list: List of table names
        """
        if not self.engine:
            self.connect()
            
        try:
            inspector = inspect(self.engine)
            tables = inspector.get_table_names(schema=schema)
            
            self.logger.info(f"Found {len(tables)} tables in {'schema ' + schema if schema else 'database'}")
            return tables
            
        except Exception as e:
            self.logger.error(f"Error listing tables: {e}")
            raise
    
    def test_connection(self) -> bool:
        """
        Test database connection
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            if not self.engine:
                self.connect()
            
            # Test with a simple query
            test_query = "SELECT current_database(), current_user, now() as current_time"
            result = self.execute_query(test_query)
            
            self.logger.info("Database connection test successful")
            self.logger.debug(f"Connection details: {result.iloc[0].to_dict()}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Database connection test failed: {e}")
            return False
    
    def execute_batch_queries(self, queries: Dict[str, str]) -> Dict[str, pd.DataFrame]:
        """
        Execute multiple queries in batch
        
        Args:
            queries (dict): Dictionary of query_name -> query_sql
            
        Returns:
            dict: Dictionary of query_name -> DataFrame results
        """
        results = {}
        
        for query_name, query_sql in queries.items():
            try:
                self.logger.info(f"Executing batch query: {query_name}")
                results[query_name] = self.execute_query(query_sql)
            except Exception as e:
                self.logger.error(f"Error in batch query '{query_name}': {e}")
                raise
        
        self.logger.info(f"Batch execution completed. {len(results)} queries processed.")
        return results
    
    def get_database_stats(self) -> Dict[str, Any]:
        """
        Get database statistics and information
        
        Returns:
            dict: Database statistics
        """
        stats_queries = {
            'db_info': "SELECT current_database() as database_name, current_user as current_user, version() as postgres_version",
            'db_size': "SELECT pg_size_pretty(pg_database_size(current_database())) as database_size",
            'connection_info': "SELECT count(*) as active_connections FROM pg_stat_activity WHERE state = 'active'"
        }
        
        try:
            stats = {}
            for stat_name, query in stats_queries.items():
                result = self.execute_query(query)
                stats[stat_name] = result.iloc[0].to_dict()
            
            # Get table count
            tables = self.list_tables()
            stats['table_count'] = len(tables)
            
            self.logger.info("Database statistics retrieved successfully")
            return stats
            
        except Exception as e:
            self.logger.error(f"Error getting database stats: {e}")
            raise
    
    def close(self) -> None:
        """Close database connection and dispose of connection pool"""
        if self.engine:
            try:
                self.engine.dispose()
                self.engine = None
                self.logger.info("Database connection closed and pool disposed")
            except Exception as e:
                self.logger.error(f"Error closing database connection: {e}")
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
    
    def __del__(self):
        """Destructor to ensure connection is closed"""
        try:
            self.close()
        except:
            pass  # Ignore errors during cleanup
