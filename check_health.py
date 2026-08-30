#!/usr/bin/env python3
"""
Health check script for ProcuriGuard
Usage: python check_health.py [--url URL]
"""

import sys
import argparse
import requests
from pathlib import Path

def check_health(url="http://localhost:8501"):
    """Check if ProcuriGuard is running and healthy."""
    try:
        health_url = f"{url}/_stcore/health"
        response = requests.get(health_url, timeout=5)
        
        if response.status_code == 200:
            print("✅ ProcuriGuard is healthy")
            print(f"   Status: {response.status_code}")
            print(f"   URL: {url}")
            return 0
        else:
            print(f"❌ Health check failed: Status {response.status_code}")
            return 1
            
    except requests.exceptions.ConnectionError:
        print(f"❌ Cannot connect to ProcuriGuard at {url}")
        print("   Make sure the application is running")
        return 1
    except requests.exceptions.Timeout:
        print(f"❌ Health check timed out for {url}")
        return 1
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return 1

def check_env():
    """Check if environment variables are set."""
    env_file = Path(__file__).parent / ".env"
    
    if not env_file.exists():
        print("⚠️  Warning: .env file not found")
        print(f"   Expected at: {env_file}")
        return False
    
    with open(env_file) as f:
        content = f.read()
        if "GOOGLE_API_KEY" not in content:
            print("⚠️  Warning: GOOGLE_API_KEY not found in .env file")
            return False
    
    print("✅ Environment file found")
    return True

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Check ProcuriGuard health")
    parser.add_argument(
        "--url",
        default="http://localhost:8501",
        help="Base URL of ProcuriGuard (default: http://localhost:8501)"
    )
    parser.add_argument(
        "--check-env",
        action="store_true",
        help="Also check environment configuration"
    )
    
    args = parser.parse_args()
    
    if args.check_env:
        check_env()
        print()
    
    exit_code = check_health(args.url)
    sys.exit(exit_code)

