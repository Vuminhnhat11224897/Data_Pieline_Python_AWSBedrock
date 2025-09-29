"""
Test suite for AI Data Pipeline Project

This package contains all tests for the Bronze, Silver, and Gold layers
of the data processing pipeline.

Test Structure:
- bronze/: Tests for Bronze Layer (data extraction)
- silver/: Tests for Silver Layer (data transformation)
- gold/: Tests for Gold Layer (inference and loading)

Usage:
    # Run all tests
    python tests/run_tests.py
    
    # Run specific layer tests
    python tests/bronze/test_connection.py
    python tests/bronze/test_extraction.py
    python tests/bronze/test_advanced_connector.py
"""

__version__ = "1.0.0"
__author__ = "AI Data Pipeline Team"