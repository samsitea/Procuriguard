#!/usr/bin/env python3
"""
Quick run script for ProcuriGuard
Usage: python run.py [--port PORT] [--host HOST]
"""

import argparse
import sys
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Run ProcuriGuard")
    parser.add_argument(
        "--port",
        type=int,
        default=8080,
        help="Port to run the application on (default: 8080)"
    )
    parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="Host to bind to (default: 127.0.0.1)"
    )
    
    args = parser.parse_args()
    
    # Check for .env file
    env_file = Path(__file__).parent / ".env"
    if not env_file.exists():
        print("⚠️  WARNING: .env file not found!")
        print(f"   Please create .env file with: GOOGLE_API_KEY=your_key")
        print("   You can copy .env.example to .env as a template")
        print("   Continuing anyway...\n")
    
    # Import and run
    try:
        from web_frontend.flask_app import create_app
        app = create_app()
        
        print("🚀 Starting ProcuriGuard...")
        print(f"🌐 Server: http://{args.host}:{args.port}")
        print("📝 Press Ctrl+C to stop")
        print("-" * 50)
        
        app.run(host=args.host, port=args.port, debug=False)
    except KeyboardInterrupt:
        print("\n\n👋 ProcuriGuard stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error starting ProcuriGuard: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

