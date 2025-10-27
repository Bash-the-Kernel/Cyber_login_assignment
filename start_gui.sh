#!/bin/bash

echo "================================================"
echo "  Secure Login System - GUI Application"
echo "================================================"
echo ""
echo "Starting the application..."
echo ""

python3 gui_login.py

if [ $? -ne 0 ]; then
    echo ""
    echo "ERROR: Failed to start the application."
    echo ""
    echo "Please ensure:"
    echo "1. Python 3 is installed"
    echo "2. Required packages are installed:"
    echo "   pip3 install argon2-cffi cryptography"
    echo "3. tkinter is installed (try: sudo apt-get install python3-tk)"
    echo ""
    read -p "Press Enter to continue..."
fi
