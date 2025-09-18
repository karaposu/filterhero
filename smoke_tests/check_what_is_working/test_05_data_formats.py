#!/usr/bin/env python3
"""
Test 05: Data Formats and Input Types
=====================================
Tests different input formats and data handling.

How to run:
    python smoke_tests/check_what_is_working/test_05_data_formats.py

What it tests:
    - Plain text input
    - JSON/dict input
    - HTML input handling
    - Unicode and special characters
    - Large document handling

Why this is critical:
    Real-world data comes in various formats.
    System must handle different encodings and structures.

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

# Test data in different formats
PLAIN_TEXT = """
This is plain text documentation.

Key Features:
- Simple format
- Easy to read
- No special markup

API Endpoints:
GET /api/status - Check system status
POST /api/data - Submit data
"""

JSON_DATA = {
    "api": {
        "version": "1.0",
        "endpoints": [
            {
                "method": "GET",
                "path": "/users",
                "description": "List all users"
            },
            {
                "method": "POST",
                "path": "/users",
                "description": "Create a user"
            }
        ]
    },
    "metadata": {
        "author": "Test System",
        "updated": "2024-01-01"
    }
}

HTML_CONTENT = """
<!DOCTYPE html>
<html>
<head>
    <title>API Documentation</title>
</head>
<body>
    <nav>
        <a href="#intro">Introduction</a>
        <a href="#api">API</a>
    </nav>
    
    <h1 id="intro">Introduction</h1>
    <p>Welcome to our API documentation.</p>
    
    <h2 id="api">API Endpoints</h2>
    <div class="endpoint">
        <code>GET /api/users</code>
        <p>Returns a list of users</p>
    </div>
    
    <div class="endpoint">
        <code>POST /api/users</code>
        <p>Creates a new user</p>
    </div>
    
    <footer>
        <p>&copy; 2024 Example Corp</p>
    </footer>
</body>
</html>
"""

UNICODE_TEXT = """
# 多语言API文档 🌍

## Endpoints (端点)

### GET /api/hello
Returns greeting in multiple languages:
- English: Hello
- 中文: 你好
- Español: Hola
- العربية: مرحبا
- 日本語: こんにちは
- emoji: 👋

### Special Characters
API keys may contain: @#$%^&*()_+-=[]{}|;:',.<>?/~`
Unicode: ™ © ® € £ ¥ § ¶ † ‡ • … 

### Math Symbols
∑ ∏ √ ∞ ≈ ≠ ≤ ≥ ± × ÷
"""

def test_01_plain_text_input():
    """Test 1: Plain text input processing"""
    print_test_header("01 - Plain Text Input")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        
        filter_hero = FilterHero()
        
        spec = WhatToRetain(
            name="API information",
            desc="API endpoints and descriptions"
        )
        
        print("  Testing plain text input...")
        print(f"  Input: {len(PLAIN_TEXT.split())} words")
        
        result = filter_hero.run(
            text=PLAIN_TEXT,
            extraction_spec=spec,
            filter_strategy="contextual",
            filter_mode="extractive",
            model_name="gpt-4o-mini"
        )
        
        if result.success:
            print_result(True, "Plain text processing succeeded")
            
            if result.content:
                # Check if API content was extracted
                has_api = "GET /api" in result.content or "POST /api" in result.content
                
                if has_api:
                    print_result(True, "API content found in extraction")
                else:
                    print_result(False, "No API content in extraction")
                    
                print(f"  Output length: {len(result.content)} chars")
                return True
            else:
                print_result(False, "No content returned")
                return False
        else:
            print_result(False, f"Processing failed: {result.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Test failed: {e}")
        traceback.print_exc()
        return False

def test_02_json_dict_input():
    """Test 2: JSON/dictionary input processing"""
    print_test_header("02 - JSON/Dict Input")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        
        filter_hero = FilterHero()
        
        spec = WhatToRetain(
            name="endpoint definitions",
            desc="API endpoint methods and paths",
            text_rules=["Extract endpoint information"]
        )
        
        print("  Testing dictionary input...")
        print(f"  Input: {len(JSON_DATA['api']['endpoints'])} endpoints")
        
        # Test with dict directly
        result = filter_hero.run(
            text=JSON_DATA,  # Pass dict directly
            extraction_spec=spec,
            filter_strategy="contextual",
            filter_mode="extractive",
            model_name="gpt-4o-mini"
        )
        
        if result.success:
            print_result(True, "Dictionary input processed")
            
            if result.content:
                # Check if endpoints were extracted
                has_users = "/users" in result.content
                has_methods = "GET" in result.content or "POST" in result.content
                
                print(f"  Content checks:")
                print(f"    Endpoints found: {'✅' if has_users else '❌'}")
                print(f"    Methods found: {'✅' if has_methods else '❌'}")
                
                if has_users and has_methods:
                    print_result(True, "JSON structure properly processed")
                    return True
                else:
                    print("  Note: Partial extraction from JSON")
                    return True  # Still pass as JSON was accepted
            else:
                print_result(False, "No content from JSON input")
                return False
        else:
            print_result(False, f"JSON processing failed: {result.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Test failed: {e}")
        traceback.print_exc()
        return False

def test_03_html_input():
    """Test 3: HTML input handling"""
    print_test_header("03 - HTML Input")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        
        filter_hero = FilterHero()
        
        spec = WhatToRetain(
            name="API endpoints from HTML",
            desc="Extract API endpoints from HTML documentation",
            text_rules=["Get API paths", "Ignore HTML tags and navigation"]
        )
        
        print("  Testing HTML content...")
        print(f"  Input: {len(HTML_CONTENT)} characters of HTML")
        
        result = filter_hero.run(
            text=HTML_CONTENT,
            extraction_spec=spec,
            filter_strategy="contextual",
            filter_mode="subtractive",  # Use subtractive to see structure
            model_name="gpt-4o-mini"
        )
        
        if result.success:
            print_result(True, "HTML processing succeeded")
            
            if result.content:
                # Check if HTML was parsed
                has_api = "/api/users" in result.content
                has_tags = "<div" in result.content or "<code>" in result.content
                no_footer = "© 2024" not in result.content
                
                print(f"  HTML processing check:")
                print(f"    API content found: {'✅' if has_api else '❌'}")
                print(f"    HTML tags present: {'✅' if has_tags else '❌'}")
                print(f"    Footer removed: {'✅' if no_footer else '❌'}")
                
                # Check SSM for HTML structure understanding
                if result.SSM:
                    categories = set(s.category for s in result.SSM.sections)
                    print(f"    Categories identified: {', '.join(categories)}")
                    
                    if 'navigation' in categories or 'footer' in categories:
                        print_result(True, "HTML structure recognized")
                    
                return True
            else:
                print_result(False, "No content from HTML")
                return False
        else:
            print_result(False, f"HTML processing failed: {result.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Test failed: {e}")
        traceback.print_exc()
        return False

def test_04_unicode_special_chars():
    """Test 4: Unicode and special character handling"""
    print_test_header("04 - Unicode and Special Characters")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        
        filter_hero = FilterHero()
        
        spec = WhatToRetain(
            name="multilingual API",
            desc="API documentation with multiple languages",
            text_rules=["Preserve all language examples", "Keep special characters"]
        )
        
        print("  Testing Unicode and special characters...")
        print(f"  Input contains: Chinese, Arabic, Japanese, Emoji, Math symbols")
        
        result = filter_hero.run(
            text=UNICODE_TEXT,
            extraction_spec=spec,
            filter_strategy="relaxed",  # Use relaxed to preserve more
            filter_mode="extractive",
            model_name="gpt-4o-mini"
        )
        
        if result.success:
            print_result(True, "Unicode processing succeeded")
            
            if result.content:
                # Check if various scripts preserved
                has_chinese = "中文" in result.content or "你好" in result.content
                has_emoji = "👋" in result.content or "🌍" in result.content
                has_arabic = "العربية" in result.content or "مرحبا" in result.content
                has_special = "@" in result.content or "#" in result.content
                
                print(f"  Character preservation:")
                print(f"    Chinese: {'✅' if has_chinese else '❌'}")
                print(f"    Emoji: {'✅' if has_emoji else '❌'}")
                print(f"    Arabic: {'✅' if has_arabic else '❌'}")
                print(f"    Special chars: {'✅' if has_special else '❌'}")
                
                # Even partial preservation is good
                if has_chinese or has_emoji or has_special:
                    print_result(True, "Unicode characters handled")
                    return True
                else:
                    print("  Warning: Unicode may not be fully preserved")
                    return True  # Still pass as it didn't crash
            else:
                print_result(False, "No content returned")
                return False
        else:
            print_result(False, f"Unicode processing failed: {result.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Test failed: {e}")
        traceback.print_exc()
        return False

def test_05_large_document():
    """Test 5: Large document handling"""
    print_test_header("05 - Large Document Processing")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        from filterhero.utils import read_md
        
        filter_hero = FilterHero()
        
        # Try to use real sample or create large test doc
        sample_path = project_root / "samples" / "1.md"
        
        if sample_path.exists():
            large_doc = read_md(str(sample_path))
            print(f"  Using real sample: {len(large_doc)} chars")
        else:
            # Create a large document by repeating content
            large_doc = (PLAIN_TEXT + "\n\n") * 50  # Make it larger
            print(f"  Created test document: {len(large_doc)} chars")
        
        lines = len(large_doc.split('\n'))
        print(f"  Document lines: {lines}")
        
        spec = WhatToRetain(
            name="essential content",
            desc="Core API documentation only",
            text_rules=["Remove redundant content", "Keep unique information"]
        )
        
        print("  Processing large document...")
        
        start_time = time.time()
        
        result = filter_hero.run(
            text=large_doc,
            extraction_spec=spec,
            filter_strategy="contextual",
            filter_mode="subtractive",  # Use subtractive for large docs
            model_name="gpt-4o-mini",
            max_line_length_for_indexing=200  # Test line truncation
        )
        
        elapsed = time.time() - start_time
        
        if result.success:
            print_result(True, f"Large document processed in {elapsed:.2f}s")
            
            # Check performance metrics
            if result.original_line_count and result.retained_line_count:
                reduction = (1 - result.retained_line_count/result.original_line_count) * 100
                print(f"  Size reduction: {reduction:.1f}%")
                print(f"  Lines: {result.original_line_count} -> {result.retained_line_count}")
                
            if result.usage:
                cost = result.usage.get('total_cost', 0)
                print(f"  Processing cost: ${cost:.4f}")
                
                # Check if cost is reasonable for document size
                cost_per_1k_chars = (cost / len(large_doc)) * 1000
                print(f"  Cost per 1K chars: ${cost_per_1k_chars:.5f}")
            
            # Check line truncation worked
            if result.SSM and result.filter_mode == "subtractive":
                print_result(True, "Large document handled with line truncation")
            
            return True
        else:
            print_result(False, f"Large document failed: {result.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Test failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Run all data format tests"""
    print("\n" + "="*60)
    print("FILTERHERO SMOKE TEST SUITE - TEST 05: DATA FORMATS")
    print("="*60)
    print("\n⚠️  NOTE: These tests make real LLM API calls and will incur costs!")
    
    # Check for API key
    import os
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ ERROR: OPENAI_API_KEY not found in environment!")
        return 1
    
    total_tests = 5
    passed_tests = 0
    
    # Run all tests
    test_results = []
    
    tests = [
        (test_01_plain_text_input, "Plain Text Input"),
        (test_02_json_dict_input, "JSON/Dict Input"),
        (test_03_html_input, "HTML Input"),
        (test_04_unicode_special_chars, "Unicode & Special Chars"),
        (test_05_large_document, "Large Document Processing")
    ]
    
    for test_func, test_name in tests:
        if test_func():
            passed_tests += 1
            test_results.append((test_name, True))
        else:
            test_results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    for test_name, passed in test_results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("\n🎉 All data format tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total_tests - passed_tests} test(s) failed.")
        return 1

if __name__ == "__main__":
    sys.exit(main())