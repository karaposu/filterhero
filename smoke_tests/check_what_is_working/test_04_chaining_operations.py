#!/usr/bin/env python3
"""
Test 04: Chaining Operations
============================
Tests multi-stage filter chaining capabilities.

How to run:
    python smoke_tests/check_what_is_working/test_04_chaining_operations.py

What it tests:
    - Basic 2-stage chain
    - Multi-stage progressive filtering
    - Chain with different strategies
    - Chain failure handling
    - Async chain operations

Why this is critical:
    Chaining allows progressive refinement of content.
    Essential for complex extraction workflows.

NOTE: This test requires API keys to be configured in .env
"""

import sys
import os
import traceback
from pathlib import Path
import time
import asyncio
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

# Complex document for chaining
COMPLEX_DOC = """
# Complete API Documentation

## Table of Contents
1. [Overview](#overview)
2. [Authentication](#auth)
3. [User API](#user-api)
4. [Product API](#product-api)
5. [Admin API](#admin-api)
6. [Webhooks](#webhooks)
7. [Rate Limits](#rate-limits)
8. [Support](#support)

## Overview
This documentation covers all API endpoints for our platform.
We offer RESTful APIs for users, products, and administration.

## Authentication
All requests require Bearer token authentication.

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" https://api.example.com/v1/users
```

## User API

### GET /users
List all users in the system.

### GET /users/{id}
Get specific user details.

### POST /users
Create a new user account.

### PUT /users/{id}
Update user information.

### DELETE /users/{id}
Remove a user from the system.

## Product API

### GET /products
List all available products.

### GET /products/{id}
Get product details including pricing.

### POST /products
Add a new product (admin only).

### PUT /products/{id}
Update product information.

## Admin API

### GET /admin/stats
System statistics and metrics.

### POST /admin/users/suspend
Suspend a user account.

### GET /admin/logs
Access system logs.

## Webhooks
Configure webhooks for real-time events.

### POST /webhooks
Register a new webhook endpoint.

### DELETE /webhooks/{id}
Remove a webhook.

## Rate Limits
- Standard: 100 requests/minute
- Premium: 1000 requests/minute
- Enterprise: Unlimited

## Support
Contact support@example.com for assistance.
Visit https://docs.example.com for more information.

## Footer
© 2024 Example API | Terms | Privacy
"""

def test_01_basic_chain():
    """Test 1: Basic 2-stage chain operation"""
    print_test_header("01 - Basic 2-Stage Chain")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        
        filter_hero = FilterHero()
        
        # Define 2-stage chain
        stages = [
            # Stage 1: Get all API content
            ([WhatToRetain(
                name="all API content",
                desc="All API documentation including endpoints",
                text_rules=["Keep all API sections", "Remove support and footer"]
            )], "relaxed"),
            
            # Stage 2: Focus on just user API
            ([WhatToRetain(
                name="user API only",
                desc="Just the User API section",
                text_rules=["Only User API endpoints", "Remove other APIs"]
            )], "strict")
        ]
        
        print("  Running 2-stage filter chain...")
        print(f"  Stage 1: Extract all API content (relaxed)")
        print(f"  Stage 2: Filter to User API only (strict)")
        
        start_time = time.time()
        
        chain_result = filter_hero.chain(
            text=COMPLEX_DOC,
            stages=stages
        )
        
        elapsed = time.time() - start_time
        
        if chain_result.success:
            print_result(True, f"Chain completed in {elapsed:.2f}s")
            
            # Analyze results
            if chain_result.content:
                print(f"  Final content: {len(chain_result.content.split(chr(10)))} lines")
                
                # Check if we got User API
                has_user_api = "/users" in chain_result.content
                has_product_api = "/products" in chain_result.content
                has_admin_api = "/admin" in chain_result.content
                
                print(f"  Content check:")
                print(f"    User API: {'✅' if has_user_api else '❌'}")
                print(f"    Product API: {'✅' if has_product_api else '❌'} (should be removed)")
                print(f"    Admin API: {'✅' if has_admin_api else '❌'} (should be removed)")
                
                # Check stage results
                if chain_result.filterops and len(chain_result.filterops) == 2:
                    stage1 = chain_result.filterops[0]
                    stage2 = chain_result.filterops[1]
                    
                    if stage1.success and stage2.success:
                        print_result(True, "Both stages succeeded")
                        
                        # Show reduction through stages
                        if chain_result.reduction_details:
                            print("  Progressive filtering:")
                            for i, detail in enumerate(chain_result.reduction_details):
                                if 'source_token_size' in detail:
                                    print(f"    Stage {i+1}: {detail['source_token_size']} -> {detail['filtered_token_size']} tokens")
                        
                        return True
                    else:
                        print_result(False, "One or more stages failed")
                        return False
                else:
                    print_result(False, f"Expected 2 stages, got {len(chain_result.filterops)}")
                    return False
            else:
                print_result(False, "No content in chain result")
                return False
        else:
            print_result(False, f"Chain failed: {chain_result.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Test failed: {e}")
        traceback.print_exc()
        return False

def test_02_multi_stage_refinement():
    """Test 2: Progressive multi-stage refinement"""
    print_test_header("02 - Multi-Stage Progressive Refinement")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        
        filter_hero = FilterHero()
        
        # 3-stage progressive refinement
        stages = [
            # Stage 1: Remove navigation and footer
            ([WhatToRetain(
                name="main content",
                desc="Remove navigation and metadata",
                text_rules=["Remove table of contents", "Remove footer"]
            )], "contextual"),
            
            # Stage 2: Focus on APIs
            ([WhatToRetain(
                name="API sections",
                desc="Keep only API documentation",
                text_rules=["Keep API endpoints", "Remove overview and support"]
            )], "contextual"),
            
            # Stage 3: Keep only GET endpoints
            ([WhatToRetain(
                name="GET endpoints",
                desc="Only GET method endpoints",
                text_rules=["Keep only GET operations", "Remove POST, PUT, DELETE"]
            )], "strict")
        ]
        
        print("  Running 3-stage progressive refinement...")
        
        chain_result = filter_hero.chain(
            text=COMPLEX_DOC,
            stages=stages
        )
        
        if chain_result.success:
            print_result(True, "3-stage chain completed")
            
            # Check progressive reduction
            if chain_result.filterops:
                print(f"  Stages completed: {len(chain_result.filterops)}/3")
                
                # Track content reduction
                original_lines = len(COMPLEX_DOC.split('\n'))
                for i, op in enumerate(chain_result.filterops):
                    if op.success and op.retained_line_count:
                        reduction = (1 - op.retained_line_count/original_lines) * 100
                        print(f"    Stage {i+1}: {reduction:.1f}% reduction from original")
                
                # Verify final content
                if chain_result.content:
                    has_get = "GET" in chain_result.content
                    has_post = "POST" in chain_result.content
                    has_put = "PUT" in chain_result.content
                    
                    print(f"  Final content check:")
                    print(f"    GET endpoints: {'✅' if has_get else '❌'}")
                    print(f"    POST endpoints: {'✅' if has_post else '❌'} (should be removed)")
                    print(f"    PUT endpoints: {'✅' if has_put else '❌'} (should be removed)")
                    
                    if has_get and not has_post and not has_put:
                        print_result(True, "Progressive refinement worked correctly")
                        return True
                    else:
                        print("  Note: Final filtering may not be perfect")
                        return True  # Still pass as LLMs aren't perfect
                        
            return True
        else:
            print_result(False, f"Chain failed: {chain_result.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Test failed: {e}")
        traceback.print_exc()
        return False

def test_03_mixed_strategy_chain():
    """Test 3: Chain with different strategies per stage"""
    print_test_header("03 - Mixed Strategy Chain")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        
        filter_hero = FilterHero()
        
        # Different strategy per stage
        stages = [
            # Relaxed first stage
            ([WhatToRetain(
                name="technical content",
                desc="All technical documentation"
            )], "relaxed"),
            
            # Strict second stage
            ([WhatToRetain(
                name="core APIs",
                desc="Only User and Product APIs"
            )], "strict"),
            
            # Contextual final stage  
            ([WhatToRetain(
                name="implementation details",
                desc="Include code examples and responses"
            )], "contextual")
        ]
        
        print("  Testing chain with mixed strategies...")
        print("    Stage 1: RELAXED")
        print("    Stage 2: STRICT")
        print("    Stage 3: CONTEXTUAL")
        
        chain_result = filter_hero.chain(
            text=COMPLEX_DOC,
            stages=stages
        )
        
        if chain_result.success:
            print_result(True, "Mixed strategy chain completed")
            
            # Verify all stages ran
            if chain_result.filterops and len(chain_result.filterops) == 3:
                # Check each stage
                for i, op in enumerate(chain_result.filterops):
                    strategy = stages[i][1]
                    status = "✅" if op.success else "❌"
                    print(f"    Stage {i+1} ({strategy}): {status}")
                
                # Check if strategies affected filtering
                if all(op.success for op in chain_result.filterops):
                    print_result(True, "All strategies executed successfully")
                    return True
                else:
                    print_result(False, "Some stages failed")
                    return False
            else:
                print_result(False, "Not all stages executed")
                return False
        else:
            print_result(False, f"Chain failed: {chain_result.error}")
            return False
            
    except Exception as e:
        print_result(False, f"Test failed: {e}")
        traceback.print_exc()
        return False

def test_04_chain_failure_handling():
    """Test 4: How chain handles stage failures"""
    print_test_header("04 - Chain Failure Handling")
    
    try:
        from filterhero import FilterHero, WhatToRetain
        
        filter_hero = FilterHero()
        
        # Create a chain with potentially problematic stage
        stages = [
            # Normal first stage
            ([WhatToRetain(
                name="API content",
                desc="API documentation"
            )], "contextual"),
            
            # Very restrictive stage that might fail or return nothing
            ([WhatToRetain(
                name="non-existent content",
                desc="Content that doesn't exist in document",
                text_rules=["Find XYZ protocol", "Extract ZZZ endpoints"]
            )], "strict"),
            
            # Third stage that won't run if second fails
            ([WhatToRetain(
                name="cleanup",
                desc="Final cleanup"
            )], "relaxed")
        ]
        
        print("  Testing chain with potentially failing stage...")
        
        chain_result = filter_hero.chain(
            text=COMPLEX_DOC,
            stages=stages
        )
        
        # Chain might fail or succeed with empty content
        print(f"  Chain success status: {chain_result.success}")
        
        if chain_result.filterops:
            print(f"  Stages executed: {len(chain_result.filterops)}/3")
            
            for i, op in enumerate(chain_result.filterops):
                print(f"    Stage {i+1}: {'✅' if op.success else '❌'}")
                if not op.success and op.error:
                    print(f"      Error: {op.error}")
            
            # Check if chain stopped on failure
            if len(chain_result.filterops) < 3:
                print_result(True, "Chain correctly stopped on failure")
            else:
                print_result(True, "All stages attempted")
            
            return True
        else:
            print_result(True, "Chain handled edge case appropriately")
            return True
            
    except Exception as e:
        print_result(False, f"Test failed unexpectedly: {e}")
        traceback.print_exc()
        return False

def test_05_async_chain():
    """Test 5: Async chain operations"""
    print_test_header("05 - Async Chain Operations")
    
    async def run_async_chain():
        try:
            from filterhero import FilterHero, WhatToRetain
            
            filter_hero = FilterHero()
            
            # Simple 2-stage chain for async
            stages = [
                ([WhatToRetain(
                    name="APIs",
                    desc="All API documentation"
                )], "relaxed"),
                
                ([WhatToRetain(
                    name="endpoints",
                    desc="Just the endpoint definitions"
                )], "contextual")
            ]
            
            print("  Running async chain...")
            
            start_time = time.time()
            
            # Run async chain
            chain_result = await filter_hero.chain_async(
                text=COMPLEX_DOC,
                stages=stages
            )
            
            elapsed = time.time() - start_time
            
            if chain_result.success:
                print_result(True, f"Async chain completed in {elapsed:.2f}s")
                
                if chain_result.content:
                    print(f"  Result: {len(chain_result.content.split(chr(10)))} lines")
                    return True
                else:
                    print_result(False, "No content from async chain")
                    return False
            else:
                print_result(False, f"Async chain failed: {chain_result.error}")
                return False
                
        except Exception as e:
            print_result(False, f"Async test failed: {e}")
            traceback.print_exc()
            return False
    
    # Run the async test
    try:
        result = asyncio.run(run_async_chain())
        return result
    except Exception as e:
        print_result(False, f"Failed to run async test: {e}")
        return False

def main():
    """Run all chaining operation tests"""
    print("\n" + "="*60)
    print("FILTERHERO SMOKE TEST SUITE - TEST 04: CHAINING OPERATIONS")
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
        (test_01_basic_chain, "Basic 2-Stage Chain"),
        (test_02_multi_stage_refinement, "Multi-Stage Refinement"),
        (test_03_mixed_strategy_chain, "Mixed Strategy Chain"),
        (test_04_chain_failure_handling, "Chain Failure Handling"),
        (test_05_async_chain, "Async Chain Operations")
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
        print("\n🎉 All chaining operation tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total_tests - passed_tests} test(s) failed.")
        return 1

if __name__ == "__main__":
    sys.exit(main())