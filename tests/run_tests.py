#!/usr/bin/env python3
"""
Test runner for all tests in the project
Runs all tests and provides comprehensive reporting
"""

import sys
import logging
import subprocess
from pathlib import Path
from datetime import datetime

class TestRunner:
    """Test runner for the entire project"""
    
    def __init__(self):
        self.setup_logging()
        self.logger = logging.getLogger(__name__)
        self.python_exec = "D:/AI/AI/Scripts/python.exe"
        self.project_root = Path(__file__).parent.parent
        self.test_results = {}
        
    def setup_logging(self):
        """Setup logging for test runner"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def run_test_script(self, script_path: Path, test_name: str) -> bool:
        """Run a single test script and return success status"""
        try:
            self.logger.info(f"🧪 Running {test_name}...")
            
            start_time = datetime.now()
            result = subprocess.run(
                [self.python_exec, str(script_path)],
                capture_output=True,
                text=True,
                cwd=str(self.project_root)
            )
            end_time = datetime.now()
            
            duration = (end_time - start_time).total_seconds()
            
            if result.returncode == 0:
                self.logger.info(f"✅ {test_name} PASSED ({duration:.2f}s)")
                self.test_results[test_name] = {
                    'status': 'PASSED',
                    'duration': duration,
                    'output': result.stdout,
                    'error': result.stderr
                }
                return True
            else:
                self.logger.error(f"❌ {test_name} FAILED ({duration:.2f}s)")
                self.logger.error(f"Error output: {result.stderr}")
                self.test_results[test_name] = {
                    'status': 'FAILED',
                    'duration': duration,
                    'output': result.stdout,
                    'error': result.stderr
                }
                return False
                
        except Exception as e:
            self.logger.error(f"❌ {test_name} ERROR: {e}")
            self.test_results[test_name] = {
                'status': 'ERROR',
                'duration': 0,
                'output': '',
                'error': str(e)
            }
            return False
    
    def run_bronze_tests(self) -> bool:
        """Run all Bronze layer tests"""
        self.logger.info("🔶 Running Bronze Layer Tests...")
        
        bronze_tests = [
            (Path(__file__).parent / "bronze" / "test_connection.py", "Connection Test"),
            (Path(__file__).parent / "bronze" / "test_advanced_connector.py", "Advanced Connector Test"),
            (Path(__file__).parent / "bronze" / "test_extraction.py", "Data Extraction Test")
        ]
        
        all_passed = True
        
        for script_path, test_name in bronze_tests:
            if script_path.exists():
                if not self.run_test_script(script_path, test_name):
                    all_passed = False
            else:
                self.logger.warning(f"⚠️ Test script not found: {script_path}")
                all_passed = False
        
        return all_passed
    
    def run_integration_tests(self) -> bool:
        """Run integration tests"""
        self.logger.info("🔗 Running Integration Tests...")
        
        # Test main.py execution
        main_script = self.project_root / "main.py"
        if main_script.exists():
            return self.run_test_script(main_script, "Main Pipeline Integration Test")
        else:
            self.logger.error("❌ main.py not found!")
            return False
    
    def print_summary(self):
        """Print test summary report"""
        self.logger.info("=" * 60)
        self.logger.info("📊 TEST SUMMARY REPORT")
        self.logger.info("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result['status'] == 'PASSED')
        failed_tests = sum(1 for result in self.test_results.values() if result['status'] == 'FAILED')
        error_tests = sum(1 for result in self.test_results.values() if result['status'] == 'ERROR')
        
        total_duration = sum(result['duration'] for result in self.test_results.values())
        
        self.logger.info(f"Total Tests: {total_tests}")
        self.logger.info(f"✅ Passed: {passed_tests}")
        self.logger.info(f"❌ Failed: {failed_tests}")
        self.logger.info(f"🔥 Errors: {error_tests}")
        self.logger.info(f"⏱️ Total Duration: {total_duration:.2f}s")
        
        # Detailed results
        self.logger.info("\n📋 DETAILED RESULTS:")
        for test_name, result in self.test_results.items():
            status_emoji = "✅" if result['status'] == 'PASSED' else "❌" if result['status'] == 'FAILED' else "🔥"
            self.logger.info(f"{status_emoji} {test_name}: {result['status']} ({result['duration']:.2f}s)")
        
        # Success rate
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        self.logger.info(f"\n🎯 Success Rate: {success_rate:.1f}%")
        
        if success_rate == 100:
            self.logger.info("🎉 ALL TESTS PASSED! 🎉")
        elif success_rate >= 80:
            self.logger.info("🟡 Most tests passed, but some issues remain.")
        else:
            self.logger.info("🔴 Many tests failed. Please review the issues.")
        
        self.logger.info("=" * 60)
    
    def run_all_tests(self) -> bool:
        """Run all tests in the project"""
        self.logger.info("🚀 Starting Comprehensive Test Suite")
        self.logger.info(f"📁 Project root: {self.project_root}")
        
        start_time = datetime.now()
        
        all_passed = True
        
        # Run Bronze layer tests
        if not self.run_bronze_tests():
            all_passed = False
        
        # Run integration tests
        if not self.run_integration_tests():
            all_passed = False
        
        end_time = datetime.now()
        total_duration = (end_time - start_time).total_seconds()
        
        self.logger.info(f"⏱️ Total test suite duration: {total_duration:.2f}s")
        
        # Print summary
        self.print_summary()
        
        return all_passed

def main():
    """Main test runner entry point"""
    runner = TestRunner()
    
    try:
        success = runner.run_all_tests()
        return 0 if success else 1
        
    except KeyboardInterrupt:
        print("\n🛑 Tests interrupted by user")
        return 1
    except Exception as e:
        print(f"💥 Fatal error in test runner: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())