"""
ADK Runner - Main execution point for ProcuriGuard
Provides the 'adk run' command interface
"""

import sys
import subprocess
import os
from pathlib import Path


def run(port=8080, host="localhost"):
    """
    Main ADK run command - launches the ProcuriGuard Flask web frontend

    Args:
        port: Port to run the application on (default: 8080)
        host: Host to bind to (default: localhost)
    """
    # Get the project root directory
    project_root = Path(__file__).parent.parent

    # Change to the project root
    os.chdir(project_root)

    # Check for .env file
    env_file = project_root / ".env"
    if not env_file.exists():
        print("⚠️  WARNING: .env file not found!")
        print("   Please create .env file with: GOOGLE_API_KEY=your_key")
        print("   Continuing anyway...\n")

    # Start Flask frontend
    try:
        from web_frontend.flask_app import create_app
    except Exception as e:
        print(f"❌ Error importing Flask frontend: {e}")
        sys.exit(1)

    app = create_app()

    print("🚀 Starting ProcuriGuard (Flask frontend) via ADK...")
    print(f"📁 Working directory: {project_root}")
    print(f"🌐 Server: http://{host}:{port}")
    print("-" * 50)

    try:
        app.run(host=host, port=port)
    except KeyboardInterrupt:
        print("\n\n👋 ProcuriGuard stopped by user")


if __name__ == "__main__":
    run()

