#!/usr/bin/env python3
"""
Test 02: Extraction Modes (Extractive vs Subtractive)
======================================================
Tests both filtering modes with real data and real LLM calls.

How to run:
    python smoke_tests/check_what_is_working/test_02_extraction_modes.py

What it tests:
    - Basic extractive filtering with small text
    - Basic subtractive filtering with small text  
    - Extractive mode with larger documents
    - Subtractive mode with larger documents
    - Semantic Section Mapping (SSM) output

Why this is critical:
    The dual-mode filtering is the core innovation of FilterHero.
    We need to verify both modes work and produce expected outputs.

NOTE: This test requires API keys to be configured in .env
"""

import sys
import os
import traceback
from pathlib import Path
import time
import json
from dotenv import load_dotenv

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Load environment variables
load_dotenv(project_root / ".env")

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

# Sample test data
SMALL_TEST_DOC = """
# API Documentation

## Overview
This is a test API for demonstration purposes.

## Authentication
Use Bearer tokens for authentication.
Set the Authorization header: Bearer YOUR_TOKEN

## Endpoints

### GET /users
Returns a list of all users.

### POST /users
Creates a new user.
Body: { "name": "string", "email": "string" }

### GET /products
Returns product catalog.

## Footer
Contact support@example.com for help.
Copyright 2024 Example Corp.
"""

def test_01_extractive_mode_basic():
    """Test 1: Basic extractive filtering with small document"""
    print_test_header("01 - Basic Extractive Mode")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        
        # Initialize
        filter_hero = FilterHero()
        
        # Define what to extract
        spec = WhatToRetain(
            name="API endpoints",
            desc="All API endpoint definitions and their descriptions",
            text_rules=["Keep endpoint paths and methods", "Keep request/response details"]
        )
        
        print("  Running extractive filter on small document...")
        print(f"  Document size: {len(SMALL_TEST_DOC.split())} words")
        
        start_time = time.time()
        
        # Run extraction (this makes real LLM call)
        result = filter_hero.run(
            text=SMALL_TEST_DOC,
            extraction_spec=spec,
            filter_strategy="contextual",
            filter_mode="extractive",
            model_name="gpt-4o-mini"  # Use cheapest model for testing
        )
        
        elapsed = time.time() - start_time
        
        if result.success:
            print_result(True, f"Extractive filtering succeeded in {elapsed:.2f}s")
            
            # Verify we got content
            if result.content:
                lines_out = len(result.content.split('\n'))
                print(f"  Output: {lines_out} lines")
                print(f"  First 200 chars: {result.content[:200]}")
                
                # Check if endpoints were extracted
                if "/users" in result.content or "GET" in result.content:
                    print_result(True, "Endpoints found in extracted content")
                else:
                    print_result(False, "No endpoints found in extraction")
            else:
                print_result(False, "No content in result")
                
            # Check metrics
            if result.usage:
                cost = result.usage.get('total_cost', 0)
                print(f"  Cost: ${cost:.4f}")
                
            return True
        else:
            print_result(False, f"Extraction failed: {result.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Test failed with exception: {e}")
        traceback.print_exc()
        return False

def test_02_subtractive_mode_basic():
    """Test 2: Basic subtractive filtering with small document"""
    print_test_header("02 - Basic Subtractive Mode")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        
        # Initialize
        filter_hero = FilterHero()
        
        # Define what to keep
        spec = WhatToRetain(
            name="API endpoints",
            desc="All API endpoint definitions and their descriptions",
            text_rules=["Keep endpoint paths and methods", "Remove footer and contact info"]
        )
        
        print("  Running subtractive filter on small document...")
        print(f"  Document lines: {len(SMALL_TEST_DOC.split(chr(10)))}")
        
        start_time = time.time()
        
        # Run subtractive filtering
        result = filter_hero.run(
            text=SMALL_TEST_DOC,
            extraction_spec=spec,
            filter_strategy="contextual",
            filter_mode="subtractive",
            model_name="gpt-4o-mini"
        )
        
        elapsed = time.time() - start_time
        
        if result.success:
            print_result(True, f"Subtractive filtering succeeded in {elapsed:.2f}s")
            
            # Check metrics
            if result.original_line_count and result.retained_line_count:
                print(f"  Lines: {result.original_line_count} -> {result.retained_line_count}")
                print(f"  Removed: {result.lines_removed} lines")
                
            # Check SSM output
            if result.SSM:
                print_result(True, "Semantic Section Mapping (SSM) generated")
                print(f"  Sections identified: {len(result.SSM.sections)}")
                
                # Print section categories
                categories = set(s.category for s in result.SSM.sections)
                print(f"  Categories found: {', '.join(categories)}")
                
                # Check for expected sections
                has_content = any(s.is_content for s in result.SSM.sections)
                has_navigation = any(s.is_navigation for s in result.SSM.sections)
                
                if has_content:
                    print_result(True, "Content sections identified")
                else:
                    print_result(False, "No content sections identified")
                    
            # Check deletions
            if result.deletions_applied:
                print(f"  Deletion operations: {len(result.deletions_applied)}")
                for deletion in result.deletions_applied[:2]:  # Show first 2
                    print(f"    - Lines {deletion['start_line']}-{deletion['end_line']}: {deletion.get('name', 'Unknown')}")
                    
            return True
        else:
            print_result(False, f"Subtractive filtering failed: {result.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Test failed with exception: {e}")
        traceback.print_exc()
        return False

def test_03_extractive_with_sample_doc():
    """Test 3: Extractive mode with real sample document"""
    print_test_header("03 - Extractive Mode with Sample Document")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        from filterhero.utils import read_md
        
        # Try to load sample document
        sample_path = project_root / "samples" / "1.md"
        
        if not sample_path.exists():
            print_result(False, f"Sample file not found: {sample_path}")
            print("  Creating minimal test document...")
            test_doc = SMALL_TEST_DOC * 10  # Repeat to make larger
        else:
            test_doc = read_md(str(sample_path))
            print(f"  Loaded sample: {len(test_doc.split())} words")
        
        # Initialize
        filter_hero = FilterHero()
        
        # Technical content extraction
        spec = WhatToRetain(
            name="technical content",
            desc="API documentation, code examples, technical specifications",
            text_rules=[
                "Keep all code blocks",
                "Keep API endpoint definitions",
                "Keep technical parameters",
                "Remove navigation and marketing content"
            ]
        )
        
        print("  Running extractive filter on larger document...")
        
        start_time = time.time()
        
        result = filter_hero.run(
            text=test_doc,
            extraction_spec=spec,
            filter_strategy="contextual",
            filter_mode="extractive",
            model_name="gpt-4o-mini"
        )
        
        elapsed = time.time() - start_time
        
        if result.success:
            print_result(True, f"Large doc extraction succeeded in {elapsed:.2f}s")
            
            if result.content:
                original_lines = len(test_doc.split('\n'))
                output_lines = len(result.content.split('\n'))
                reduction = (1 - output_lines/original_lines) * 100
                
                print(f"  Size reduction: {reduction:.1f}%")
                print(f"  Lines: {original_lines} -> {output_lines}")
                
                if result.usage:
                    cost = result.usage.get('total_cost', 0)
                    print(f"  Cost: ${cost:.4f}")
                    
            return True
        else:
            print_result(False, f"Extraction failed: {result.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Test failed with exception: {e}")
        traceback.print_exc()
        return False

def test_04_subtractive_with_sample_doc():
    """Test 4: Subtractive mode with real sample document"""
    print_test_header("04 - Subtractive Mode with Sample Document")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        from filterhero.utils import read_md
        
        # Try to load sample document
        sample_path = project_root / "samples" / "2.md"
        
        if not sample_path.exists():
            print_result(False, f"Sample file not found: {sample_path}")
            print("  Using test document...")
            test_doc = SMALL_TEST_DOC * 10
        else:
            test_doc = read_md(str(sample_path))
            print(f"  Loaded sample: {len(test_doc.split(chr(10)))} lines")
        
        # Initialize
        filter_hero = FilterHero()
        
        # Technical content retention
        spec = WhatToRetain(
            name="technical API content",
            desc="Keep all technical API documentation",
            text_rules=[
                "Keep code examples",
                "Keep endpoint descriptions",
                "Remove navigation elements",
                "Remove footer information"
            ]
        )
        
        print("  Running subtractive filter...")
        
        start_time = time.time()
        
        result = filter_hero.run(
            text=test_doc,
            extraction_spec=spec,
            filter_strategy="contextual",
            filter_mode="subtractive",
            model_name="gpt-4o-mini"
        )
        
        elapsed = time.time() - start_time
        
        if result.success:
            print_result(True, f"Subtractive filtering succeeded in {elapsed:.2f}s")
            
            # Analyze SSM
            if result.SSM:
                sections = result.SSM.sections
                print(f"  SSM sections: {len(sections)}")
                
                # Count section types
                content_sections = sum(1 for s in sections if s.is_content)
                nav_sections = sum(1 for s in sections if s.is_navigation)
                
                print(f"  Content sections: {content_sections}")
                print(f"  Navigation sections: {nav_sections}")
                
                # Show category distribution
                from collections import Counter
                categories = Counter(s.category for s in sections)
                print("  Category distribution:")
                for cat, count in categories.most_common():
                    print(f"    - {cat}: {count}")
                    
            # Show efficiency
            if result.usage:
                cost = result.usage.get('total_cost', 0)
                print(f"  Cost: ${cost:.4f}")
                
            # Compare with extractive cost (if we have it from previous test)
            print(f"  Lines retained: {result.retained_line_count}/{result.original_line_count}")
            
            return True
        else:
            print_result(False, f"Subtractive filtering failed: {result.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Test failed with exception: {e}")
        traceback.print_exc()
        return False

def test_05_mode_comparison():
    """Test 5: Compare extractive vs subtractive on same content"""
    print_test_header("05 - Mode Comparison (Extractive vs Subtractive)")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        
        filter_hero = FilterHero()
        
        # Use consistent test document
        test_doc = SMALL_TEST_DOC
        
        # Same extraction spec for both
        spec = WhatToRetain(
            name="endpoints only",
            desc="Just the API endpoints, nothing else",
            text_rules=["Keep only endpoint definitions", "Remove all other content"]
        )
        
        print("  Running EXTRACTIVE mode...")
        start_e = time.time()
        result_extractive = filter_hero.run(
            text=test_doc,
            extraction_spec=spec,
            filter_strategy="strict",
            filter_mode="extractive",
            model_name="gpt-4o-mini"
        )
        time_extractive = time.time() - start_e
        
        print("  Running SUBTRACTIVE mode...")
        start_s = time.time()
        result_subtractive = filter_hero.run(
            text=test_doc,
            extraction_spec=spec,
            filter_strategy="strict",
            filter_mode="subtractive",
            model_name="gpt-4o-mini"
        )
        time_subtractive = time.time() - start_s
        
        # Compare results
        print("\n  COMPARISON RESULTS:")
        print("  " + "-"*40)
        
        if result_extractive.success and result_subtractive.success:
            # Time comparison
            print(f"  Time - Extractive: {time_extractive:.2f}s")
            print(f"  Time - Subtractive: {time_subtractive:.2f}s")
            time_diff = (time_subtractive - time_extractive) / time_extractive * 100
            print(f"  Time difference: {time_diff:+.1f}%")
            
            # Cost comparison
            if result_extractive.usage and result_subtractive.usage:
                cost_e = result_extractive.usage.get('total_cost', 0)
                cost_s = result_subtractive.usage.get('total_cost', 0)
                print(f"  Cost - Extractive: ${cost_e:.5f}")
                print(f"  Cost - Subtractive: ${cost_s:.5f}")
                if cost_e > 0:
                    cost_savings = (1 - cost_s/cost_e) * 100
                    print(f"  Cost savings: {cost_savings:.1f}%")
            
            # Content comparison
            if result_extractive.content and result_subtractive.content:
                lines_e = len(result_extractive.content.split('\n'))
                lines_s = len(result_subtractive.content.split('\n'))
                print(f"  Output lines - Extractive: {lines_e}")
                print(f"  Output lines - Subtractive: {lines_s}")
                
                # Check if both found endpoints
                endpoints_in_e = "/users" in result_extractive.content
                endpoints_in_s = "/users" in result_subtractive.content
                
                if endpoints_in_e and endpoints_in_s:
                    print_result(True, "Both modes successfully extracted endpoints")
                else:
                    print_result(False, f"Endpoint extraction - E:{endpoints_in_e}, S:{endpoints_in_s}")
                    
            # Special subtractive features
            if result_subtractive.SSM:
                print(f"\n  Subtractive mode bonus features:")
                print(f"    - Semantic sections: {len(result_subtractive.SSM.sections)}")
                print(f"    - Deletion tracking: {len(result_subtractive.deletions_applied)} operations")
                print_result(True, "Subtractive mode provides additional insights")
                
            return True
        else:
            print_result(False, "One or both modes failed")
            if not result_extractive.success:
                print(f"  Extractive error: {result_extractive.error}")
            if not result_subtractive.success:
                print(f"  Subtractive error: {result_subtractive.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Comparison test failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Run all extraction mode tests"""
    print("\n" + "="*60)
    print("FILTERHERO SMOKE TEST SUITE - TEST 02: EXTRACTION MODES")
    print("="*60)
    print("\n⚠️  NOTE: These tests make real LLM API calls and will incur costs!")
    print("Make sure your API keys are configured in .env file.\n")
    
    # Check for API key
    import os
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ ERROR: OPENAI_API_KEY not found in environment!")
        print("Please set it in .env file or environment variables.")
        return 1
    
    total_tests = 5
    passed_tests = 0
    
    # Run all tests
    test_results = []
    
    if test_01_extractive_mode_basic():
        passed_tests += 1
        test_results.append(("Basic Extractive Mode", True))
    else:
        test_results.append(("Basic Extractive Mode", False))
    
    if test_02_subtractive_mode_basic():
        passed_tests += 1
        test_results.append(("Basic Subtractive Mode", True))
    else:
        test_results.append(("Basic Subtractive Mode", False))
    
    if test_03_extractive_with_sample_doc():
        passed_tests += 1
        test_results.append(("Extractive with Sample", True))
    else:
        test_results.append(("Extractive with Sample", False))
    
    if test_04_subtractive_with_sample_doc():
        passed_tests += 1
        test_results.append(("Subtractive with Sample", True))
    else:
        test_results.append(("Subtractive with Sample", False))
    
    if test_05_mode_comparison():
        passed_tests += 1
        test_results.append(("Mode Comparison", True))
    else:
        test_results.append(("Mode Comparison", False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    for test_name, passed in test_results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("\n🎉 All extraction mode tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total_tests - passed_tests} test(s) failed.")
        return 1

if __name__ == "__main__":
    sys.exit(main())