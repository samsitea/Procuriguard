# ProcuriGuard ADK (Application Development Kit)

## Overview

The ProcuriGuard ADK provides a unified command-line interface and enhanced interactive UI for running the ProcuriGuard compliance auditing application.

## Installation

Install the ADK as a package:

```bash
pip install -e .
```

This will install the `adk` command-line tool.

## Usage

### Basic Usage

Run the application using the ADK:

```bash
adk run
```

This will start the ProcuriGuard Streamlit application on the default port (8501).

### Advanced Usage

```bash
# Run on a specific port
adk run --port 8502

# Run on a specific host
adk run --host 0.0.0.0

# Run on custom host and port
adk run --host 0.0.0.0 --port 8502
```

## Features

### Enhanced Interactive UI

The ADK provides an enhanced interactive user interface with:

1. **Real-time Filtering**: Filter results by status, risk level, and search terms
2. **Interactive Search**: Search across requirements, vendor responses, and evidence
3. **Dynamic Sorting**: Sort results by risk level, status, or clause ID
4. **Live Statistics**: Real-time metrics showing filtered vs total results
5. **Quick Actions**: Clear filters and export filtered results with one click
6. **Interactive Charts**: Plotly charts with hover details and interactions
7. **Progress Indicators**: Step-by-step progress with visual feedback

### Command-Line Interface

- `adk run`: Launch the application
- `adk run --port <port>`: Specify custom port
- `adk run --host <host>`: Specify custom host

## Architecture

```
adk/
├── __init__.py      # Package initialization
├── cli.py          # Command-line interface
└── runner.py       # Main execution logic
```

## Migration from Direct Streamlit

If you were previously running:

```bash
streamlit run streamlit_app.py
```

You can now use:

```bash
adk run
```

The ADK provides the same functionality with enhanced features and better integration.

## Development

To develop or modify the ADK:

1. Edit files in the `adk/` directory
2. Reinstall: `pip install -e .`
3. Test: `adk run`

## Benefits

- **Unified Entry Point**: Single command to run the application
- **Enhanced Interactivity**: More interactive UI features
- **Better UX**: Improved user experience with real-time filtering and search
- **Extensible**: Easy to add new commands and features
- **Professional**: Standard CLI interface for enterprise use

