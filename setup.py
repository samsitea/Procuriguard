"""
Setup script for ProcuriGuard ADK
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_file = Path(__file__).parent / "README.md"
try:
    long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""
except Exception:
    long_description = ""

setup(
    name="procuriguard-adk",
    version="1.0.0",
    description="ProcuriGuard Application Development Kit - AI-powered compliance auditor",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="ProcuriGuard Team",
    packages=find_packages(),
    install_requires=[
        "streamlit>=1.28.0",
        "google-generativeai>=0.8.0",
        "PyPDF2>=3.0.1",
        "python-docx>=1.1.0",
        "pydantic>=2.5.0",
        "python-dotenv>=1.0.0",
        "plotly>=5.17.0",
        "pandas>=2.0.0",
    ],
    entry_points={
        "console_scripts": [
            "adk=adk.cli:main",
        ],
    },
    python_requires=">=3.9",
)

