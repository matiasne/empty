#!/usr/bin/env python3
"""Validation script for Customer Services API implementation."""

import importlib
import sys
from pathlib import Path

def validate_imports():
    """Validate that all modules can be imported."""
    print("🔍 Validating imports...")
    
    modules_to_check = [
        "app.core.customers",
        "app.core.accounts",
        "app.core.transactions",
        "app.core.integrations",
        "app.api.api_v1.endpoints.customer_services",
        "app.api.api_v1.api",
        "app.models.customer",
        "app.models.account",
        "app.models.transaction",
        "app.schemas.customer",
    ]
    
    failed = []
    for module_name in modules_to_check:
        try:
            importlib.import_module(module_name)
            print(f"  ✅ {module_name}")
        except Exception as e:
            print(f"  ❌ {module_name}: {str(e)}")
            failed.append((module_name, str(e)))
    
    return failed

def validate_files():
    """Validate that all required files exist."""
    print("\n📁 Validating files...")
    
    required_files = [
        "app/core/customers.py",
        "app/core/accounts.py",
        "app/core/transactions.py",
        "app/core/integrations.py",
        "app/api/api_v1/endpoints/customer_services.py",
        "tests/test_customer_services.py",
        "API_DOCUMENTATION.md",
        "IMPLEMENTATION.md",
        "CUSTOMER_SERVICES_API_SUMMARY.md",
    ]
    
    failed = []
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path} NOT FOUND")
            failed.append(file_path)
    
    return failed

def validate_structure():
    """Validate API structure."""
    print("\n🏗️  Validating API structure...")
    
    try:
        # Check that endpoints are registered
        from app.api.api_v1.api import api_router
        
        # Get all routes
        routes = api_router.routes
        endpoint_prefixes = set()
        
        for route in routes:
            if hasattr(route, 'path'):
                endpoint_prefixes.add(route.path.split('/')[1] if len(route.path.split('/')) > 1 else '')
        
        print(f"  ✅ Found {len(routes)} routes")
        print(f"  ✅ Endpoint prefixes: {', '.join(sorted(filter(None, endpoint_prefixes)))}")
        
        # Check for customer-services router
        has_customer_services = any('customer-services' in str(route.path) for route in routes)
        if has_customer_services:
            print(f"  ✅ Customer Services endpoint registered")
        else:
            print(f"  ⚠️  Customer Services endpoint may not be registered")
        
        return []
    except Exception as e:
        print(f"  ❌ Validation error: {str(e)}")
        return [("structure", str(e))]

def validate_endpoints():
    """Validate Customer Services endpoints."""
    print("\n📡 Validating Customer Services endpoints...")
    
    try:
        from app.api.api_v1.endpoints import customer_services
        
        # Check for required endpoint functions
        required_functions = [
            "create_customer_service",
            "list_customers_service",
            "get_customer_service",
            "update_customer_service",
            "delete_customer_service",
            "search_customers_service",
            "get_customer_profile_with_accounts",
            "sync_customer_to_external_system",
            "validate_customer_with_external_system",
            "fetch_customer_from_external_system",
            "bulk_create_customers",
            "export_customers",
        ]
        
        failed = []
        for func_name in required_functions:
            if hasattr(customer_services, func_name):
                print(f"  ✅ {func_name}")
            else:
                print(f"  ❌ {func_name} NOT FOUND")
                failed.append(func_name)
        
        return failed
    except Exception as e:
        print(f"  ❌ Error checking endpoints: {str(e)}")
        return [("endpoint_check", str(e))]

def main():
    """Run all validations."""
    print("=" * 60)
    print("Customer Services API - Implementation Validation")
    print("=" * 60)
    
    all_issues = []
    
    # Run validations
    file_issues = validate_files()
    all_issues.extend([("file", f) for f in file_issues])
    
    import_issues = validate_imports()
    all_issues.extend(import_issues)
    
    structure_issues = validate_structure()
    all_issues.extend(structure_issues)
    
    endpoint_issues = validate_endpoints()
    all_issues.extend([("endpoint", e) for e in endpoint_issues])
    
    # Summary
    print("\n" + "=" * 60)
    if all_issues:
        print(f"❌ Validation FAILED with {len(all_issues)} issue(s)")
        for issue_type, issue in all_issues:
            print(f"  - [{issue_type}] {issue}")
        return 1
    else:
        print("✅ All validations PASSED!")
        print("\n🎉 Customer Services API is ready for use!")
        print("\nNext steps:")
        print("  1. Set up environment variables in .env")
        print("  2. Run database migrations: alembic upgrade head")
        print("  3. Start the server: uvicorn app.main:app --reload")
        print("  4. Access API docs at: http://localhost:8000/docs")
        return 0

if __name__ == "__main__":
    sys.exit(main())
