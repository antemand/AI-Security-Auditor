#!/usr/bin/env python3
"""
Comprehensive test suite for the scanner module
"""

import sys
import os
import tempfile
import shutil
from pathlib import Path

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.scanner.repository_scanner import RepositoryScanner, FileType, FileInfo, RepositoryScanResult
from app.scanner.language_detector import LanguageDetector, ProgrammingLanguage
from app.scanner.file_collector import FileCollector

def test_repository_scanner():
    """Test the repository scanner functionality"""
    print("Testing Repository Scanner...")

    # Create a temporary test repository
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create some test files
        test_files = {
            'main.py': 'print("Hello World")',
            'utils/helper.py': 'def helper(): pass',
            'config/settings.json': '{"debug": true}',
            'README.md': '# Test Repository',
            'tests/test_main.py': 'def test_main(): assert True'
        }

        for filename, content in test_files.items():
            file_path = os.path.join(temp_dir, filename)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w') as f:
                f.write(content)

        # Test scanner
        scanner = RepositoryScanner()
        result = scanner.scan_repository(temp_dir)

        # Verify results
        assert isinstance(result, RepositoryScanResult)
        assert result.base_path == temp_dir
        assert len(result.files) == len(test_files)
        assert result.total_files == len(test_files)
        assert result.total_lines > 0

        # Check Python files
        python_files = [f for f in result.files if f.file_type == FileType.PYTHON]
        assert len(python_files) == 2  # main.py and test_main.py

        # Test file info
        main_py = next(f for f in result.files if f.relative_path == 'main.py')
        assert main_py.name == 'main.py'
        assert main_py.file_type == FileType.PYTHON
        assert main_py.line_count == 1

        # Test AST parsing
        ast_tree = scanner.parse_python_ast(main_py)
        assert ast_tree is not None

        print("✓ Repository scanner tests passed!")
        return True

def test_language_detector():
    """Test the language detector functionality"""
    print("Testing Language Detector...")

    detector = LanguageDetector()

    # Test file extension detection
    assert detector.detect_language('test.py') == ProgrammingLanguage.PYTHON
    assert detector.detect_language('app.js') == ProgrammingLanguage.JAVASCRIPT
    assert detector.detect_language('config.ts') == ProgrammingLanguage.TYPESCRIPT
    assert detector.detect_language('unknown.xyz') == ProgrammingLanguage.UNKNOWN

    # Test content-based detection
    python_code = 'def hello(): pass'
    assert detector.detect_language('test.txt', python_code) == ProgrammingLanguage.PYTHON

    js_code = 'function hello() {}'
    assert detector.detect_language('test.txt', js_code) == ProgrammingLanguage.JAVASCRIPT

    # Test shebang detection
    bash_code = '#!/bin/bash\necho "hello"'
    assert detector.detect_language('test.txt', bash_code) == ProgrammingLanguage.BASH

    # Test supported languages
    supported = detector.get_supported_languages()
    assert 'python' in supported
    assert 'javascript' in supported

    print("✓ Language detector tests passed!")
    return True

def test_file_collector():
    """Test the file collector functionality"""
    print("Testing File Collector...")

    with tempfile.TemporaryDirectory() as temp_dir:
        # Create test structure
        test_structure = {
            'src/main.py': 'print("main")',
            'src/utils/helper.py': 'def helper(): pass',
            'tests/test_main.py': 'def test(): pass',
            'config/settings.json': '{}',
            'node_modules/package.json': '{}',  # Should be excluded
            '.git/config': '[core]',  # Should be excluded
            'README.md': '# Readme'
        }

        for filename, content in test_structure.items():
            file_path = os.path.join(temp_dir, filename)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w') as f:
                f.write(content)

        # Test file collection
        collector = FileCollector()
        files = collector.collect_files(temp_dir)

        # Should exclude .git and node_modules
        assert len(files) == len(test_structure) - 2  # Exclude .git and node_modules

        # Test filtering
        py_files = collector.filter_by_extensions(files, {'.py'})
        assert len(py_files) == 3  # main.py, helper.py, test_main.py

        # Test content filtering
        content_files = collector.filter_by_content(files, ['def '])
        assert len(content_files) == 2  # Files with 'def '

        print("✓ File collector tests passed!")
        return True

def test_integration():
    """Test integration between scanner components"""
    print("Testing Component Integration...")

    with tempfile.TemporaryDirectory() as temp_dir:
        # Create a Python project structure
        project_files = {
            'main.py': '''
import os
from utils.helper import helper

def main():
    helper()
    print("Hello")
''',
            'utils/__init__.py': '',
            'utils/helper.py': '''
def helper():
    print("Helper function")
''',
            'requirements.txt': 'requests==2.28.1',
            'README.md': '# Python Project'
        }

        for filename, content in project_files.items():
            file_path = os.path.join(temp_dir, filename)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w') as f:
                f.write(content)

        # Test full scanning workflow
        scanner = RepositoryScanner()
        detector = LanguageDetector()
        collector = FileCollector()

        # Step 1: Collect files
        files = collector.collect_files(temp_dir)
        assert len(files) == len(project_files)

        # Step 2: Scan repository
        scan_result = scanner.scan_repository(temp_dir)
        assert scan_result.total_files == len(project_files)

        # Step 3: Detect languages
        for file_path in files:
            if file_path.endswith('.py'):
                lang = detector.detect_language(file_path)
                assert lang == ProgrammingLanguage.PYTHON

        # Step 4: Parse Python files
        python_files = [f for f in scan_result.python_files]
        for py_file in python_files:
            ast_tree = scanner.parse_python_ast(py_file)
            assert ast_tree is not None

        print("✓ Integration tests passed!")
        return True

def run_all_tests():
    """Run all scanner tests"""
    print("AI Security Auditor - Scanner Test Suite")
    print("=" * 50)

    tests = [
        test_repository_scanner,
        test_language_detector,
        test_file_collector,
        test_integration
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"✗ Test failed with error: {str(e)}")
            failed += 1

    print("\n" + "=" * 50)
    print(f"Test Results: {passed} passed, {failed} failed")

    if failed == 0:
        print("✓ All scanner tests passed successfully!")
        return True
    else:
        print("✗ Some tests failed!")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)