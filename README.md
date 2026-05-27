# Website Scanner

## Overview
Website Scanner is a comprehensive terminal-based web reconnaissance utility featuring a modern Terminal User Interface (TUI). It allows users to execute deep analytical scans on target websites, audit server security headers, track redirection chains, and perform automated port, DNS, and WHOIS lookups. All scan logs and history are persistently stored within an optimized database with robust search, filtering, and cross-format export capabilities.

## Features
- **Centralized Website Analysis:** Execute multi-module analytical scans including HTTP, DNS, WHOIS, SSL, and open port reconnaissance.
- **Modern TUI App:** Smooth, fluid terminal user interface powered by `textual` and `rich` featuring custom color highlighters.
- **Smart Journal System:** Search and filter through historical entries via interactive query controls.
- **Dynamic Switch Highlights:** Toggle real-time search string highlighting featuring strict color overrides for absolute readability.
- **Robust Export System:** Export collected analytical reports seamlessly into clean structured JSON or formatted text files.

## Hotkeys
- `Ctrl + A` - Analyze target site from the Input field
- `Ctrl + C` - Smart contextual copy to clipboard
- `Ctrl + F` - Focus directly onto the Journal search query input
- `Ctrl + X` - Clear log outputs inside the active workspace tab
- `Ctrl + Q` - Quit the application interface cleanly

## Deployment Instructions

Execute the following sequential commands in your Linux terminal to initialize and spin up the utility environment:

```bash
# Project root
cd website-scanner

# Install system dependencies
sudo apt update
sudo apt install python3-full python3-venv -y

# Create virtual environment
python3 -m venv venv

# Activate environment
source venv/bin/activate

# Install Python packages
pip install -r requirements.txt

# Run app
python3 run_app.py

# Exit virtual environment
deactivate