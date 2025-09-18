#!/usr/bin/env python3
"""
Test 01: Initialization and Basic Setup
========================================
Tests basic imports, initialization, and component availability.

How to run:
    python smoke_tests/check_what_is_working/test_01_initialization.py

What it tests:
    - Can we import all required modules?
    - Can we initialize core classes?
    - Are dependencies available?
    - Can we create basic data structures?
    - Is the environment properly configured?

Why this is critical:
    Without proper initialization, nothing else will work.
    This establishes our baseline for all other tests.
"""

import sys
import os
import traceback
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

def print_test_header(test_name):
    """Print a formatted test header"""
    print("\n" + "="*60)
    print(f"TEST: {test_name}")
    print("="*60)

def print_result(success, details=""):
    """Print test result with formatting"""
    if success:
        print(f"✅ PASS: {details}")
    else:
        print(f"❌ FAIL: {details}")
    return success

def test_01_basic_imports():
    """Test 1: Can we import the main modules?"""
    print_test_header("01 - Basic Module Imports")
    
    all_passed = True
    
    # Test core imports
    modules_to_test = [
        "filterhero",
        "filterhero.filterhero",
        "filterhero.filter_engine", 
        "filterhero.myllmservice",
        "filterhero.schemas",
        "filterhero.prompts",
        "filterhero.utils"
    ]
    
    for module in modules_to_test:
        try:
            print(f"  Importing {module}...", end=" ")
            exec(f"import {module}")
            print_result(True, f"{module} imported successfully")
        except ImportError as e:
            all_passed = False
            print_result(False, f"Failed to import {module}: {e}")
        except Exception as e:
            all_passed = False
            print_result(False, f"Unexpected error importing {module}: {e}")
    
    return all_passed

def test_02_class_initialization():
    """Test 2: Can we initialize core classes?"""
    print_test_header("02 - Core Class Initialization")
    
    all_passed = True
    
    try:
        print("  Testing FilterHero initialization...")
        from filterhero import FilterHero
        
        # Initialize without LLM service (should create default)
        fh1 = FilterHero()
        print_result(True, "FilterHero() initialized with defaults")
        
        # Check if it has expected attributes
        if hasattr(fh1, 'llm') and hasattr(fh1, 'engine'):
            print_result(True, "FilterHero has expected attributes (llm, engine)")
        else:
            all_passed = False
            print_result(False, "FilterHero missing expected attributes")
            
    except Exception as e:
        all_passed = False
        print_result(False, f"FilterHero initialization failed: {e}")
        traceback.print_exc()
    
    try:
        print("\n  Testing FilterEngine initialization...")
        from filterhero.filter_engine import FilterEngine
        
        engine = FilterEngine()
        print_result(True, "FilterEngine() initialized")
        
        if hasattr(engine, 'llm'):
            print_result(True, "FilterEngine has LLM service")
        else:
            all_passed = False
            print_result(False, "FilterEngine missing LLM service")
            
    except Exception as e:
        all_passed = False
        print_result(False, f"FilterEngine initialization failed: {e}")
        traceback.print_exc()
    
    try:
        print("\n  Testing MyLLMService initialization...")
        from filterhero.myllmservice import MyLLMService
        
        llm = MyLLMService()
        print_result(True, "MyLLMService() initialized")
        
        # Check for expected methods
        expected_methods = ['filter_via_llm', 'parse_via_llm', 'get_content_toc']
        for method in expected_methods:
            if hasattr(llm, method):
                print_result(True, f"MyLLMService has method: {method}")
            else:
                all_passed = False
                print_result(False, f"MyLLMService missing method: {method}")
                
    except Exception as e:
        all_passed = False
        print_result(False, f"MyLLMService initialization failed: {e}")
        traceback.print_exc()
    
    return all_passed

def test_03_schema_creation():
    """Test 3: Can we create schema objects?"""
    print_test_header("03 - Schema Object Creation")
    
    all_passed = True
    
    try:
        print("  Testing WhatToRetain schema...")
        from filterhero import WhatToRetain
        
        # Simple schema
        spec1 = WhatToRetain(
            name="test_content",
            desc="Test description"
        )
        print_result(True, "Basic WhatToRetain created")
        
        # Complex schema with all fields
        spec2 = WhatToRetain(
            name="complex_content",
            desc="Complex test",
            include_context_chunk=True,
            custom_context_chunk_desc="Custom context",
            text_rules=["Rule 1", "Rule 2"],
            example="Example text"
        )
        print_result(True, "Complex WhatToRetain created with all fields")
        
        # Test compile method
        compiled = spec2.compile()
        if compiled and isinstance(compiled, str):
            print_result(True, f"WhatToRetain.compile() works - output length: {len(compiled)}")
        else:
            all_passed = False
            print_result(False, "WhatToRetain.compile() failed")
            
    except Exception as e:
        all_passed = False
        print_result(False, f"WhatToRetain creation failed: {e}")
        traceback.print_exc()
    
    try:
        print("\n  Testing FilterOp schema...")
        from filterhero.schemas import FilterOp
        
        # Create a basic FilterOp
        filter_op = FilterOp(
            success=True,
            content="Test content",
            usage={"tokens": 100},
            elapsed_time=1.5
        )
        print_result(True, "Basic FilterOp created")
        
        # Create FilterOp with all fields
        filter_op2 = FilterOp.from_result(
            content="Test",
            usage={"total_cost": 0.01},
            start_time=0,
            success=True,
            filter_mode="extractive",
            original_line_count=100,
            retained_line_count=50
        )
        print_result(True, "FilterOp.from_result() works")
        
    except Exception as e:
        all_passed = False
        print_result(False, f"FilterOp creation failed: {e}")
        traceback.print_exc()
    
    return all_passed

def test_04_dependencies_check():
    """Test 4: Are all required dependencies available?"""
    print_test_header("04 - Dependencies Availability")
    
    all_passed = True
    
    dependencies = [
        ("tiktoken", "Token counting library"),
        ("pydantic", "Data validation"),
        ("llmservice", "LLM service wrapper"),
        ("dotenv", "Environment variables"),
        ("json", "JSON processing"),
        ("asyncio", "Async support")
    ]
    
    for dep_name, description in dependencies:
        try:
            exec(f"import {dep_name}")
            print_result(True, f"{dep_name} ({description}) available")
        except ImportError:
            all_passed = False
            print_result(False, f"{dep_name} ({description}) NOT available")
        except Exception as e:
            all_passed = False
            print_result(False, f"{dep_name} import error: {e}")
    
    # Special check for OpenAI tokenizer
    try:
        import tiktoken
        encoding = tiktoken.encoding_for_model("gpt-4o-mini")
        test_tokens = encoding.encode("Test string")
        print_result(True, f"Tiktoken encoding works - 'Test string' = {len(test_tokens)} tokens")
    except Exception as e:
        all_passed = False
        print_result(False, f"Tiktoken encoding failed: {e}")
    
    return all_passed

def test_05_environment_config():
    """Test 5: Is the environment properly configured?"""
    print_test_header("05 - Environment Configuration")
    
    all_passed = True
    
    # Check for .env file
    env_path = project_root / ".env"
    if env_path.exists():
        print_result(True, f".env file found at {env_path}")
    else:
        print_result(False, ".env file not found (may use system env vars)")
    
    # Check for sample files
    samples_dir = project_root / "samples"
    if samples_dir.exists():
        sample_files = list(samples_dir.glob("*.md"))
        if sample_files:
            print_result(True, f"Found {len(sample_files)} sample .md files")
            for sf in sample_files[:3]:  # Show first 3
                print(f"    - {sf.name}")
        else:
            all_passed = False
            print_result(False, "No sample .md files found")
    else:
        all_passed = False
        print_result(False, "samples directory not found")
    
    # Check for HTML samples
    html_samples = project_root / "samples" / "html_samples"
    if html_samples.exists():
        print_result(True, "HTML samples directory exists")
    else:
        print_result(False, "HTML samples directory not found")
    
    # Check Python version
    import sys
    py_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    if sys.version_info >= (3, 7):
        print_result(True, f"Python version {py_version} meets requirement (>= 3.7)")
    else:
        all_passed = False
        print_result(False, f"Python version {py_version} below requirement (>= 3.7)")
    
    # Check if we can read a sample file
    try:
        from filterhero.utils import read_md
        sample_1 = project_root / "samples" / "1.md"
        if sample_1.exists():
            content = read_md(str(sample_1))
            lines = len(content.split('\n'))
            print_result(True, f"Successfully read sample file: {lines} lines")
        else:
            print_result(False, "Sample file 1.md not found")
    except Exception as e:
        all_passed = False
        print_result(False, f"Failed to read sample file: {e}")
    
    return all_passed

def main():
    """Run all initialization tests"""
    print("\n" + "="*60)
    print("FILTERHERO SMOKE TEST SUITE - TEST 01: INITIALIZATION")
    print("="*60)
    
    total_tests = 5
    passed_tests = 0
    
    # Run all tests
    test_results = []
    
    if test_01_basic_imports():
        passed_tests += 1
        test_results.append(("Basic Imports", True))
    else:
        test_results.append(("Basic Imports", False))
    
    if test_02_class_initialization():
        passed_tests += 1
        test_results.append(("Class Initialization", True))
    else:
        test_results.append(("Class Initialization", False))
    
    if test_03_schema_creation():
        passed_tests += 1
        test_results.append(("Schema Creation", True))
    else:
        test_results.append(("Schema Creation", False))
    
    if test_04_dependencies_check():
        passed_tests += 1
        test_results.append(("Dependencies Check", True))
    else:
        test_results.append(("Dependencies Check", False))
    
    if test_05_environment_config():
        passed_tests += 1
        test_results.append(("Environment Config", True))
    else:
        test_results.append(("Environment Config", False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    for test_name, passed in test_results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("\n🎉 All initialization tests passed! System is ready for use.")
        return 0
    else:
        print(f"\n⚠️  {total_tests - passed_tests} test(s) failed. Review output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())