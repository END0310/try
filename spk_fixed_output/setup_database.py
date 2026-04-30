"""
Quick Setup Script - Run this to auto-migrate database to BCNF
File: setup_database.py
Usage: python setup_database.py
"""

import subprocess
import sys
import os

def main():
    print("\n" + "="*70)
    print("SPK AHP DATABASE SETUP - BCNF MIGRATION")
    print("="*70 + "\n")
    
    script_path = os.path.join(os.path.dirname(__file__), 'db_migration_manager.py')
    
    if not os.path.exists(script_path):
        print(f"❌ Error: {script_path} not found!")
        print(f"   Make sure db_migration_manager.py is in the same folder as this script.")
        return False
    
    print(f"📁 Running migration from: {script_path}\n")
    
    try:
        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=False,
            text=True
        )
        return result.returncode == 0
    except Exception as e:
        print(f"❌ Error running migration: {e}")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
