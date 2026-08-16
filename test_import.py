# test_import.py
import sys
import os

print(f"Current directory: {os.getcwd()}")
print(f"Python sys.path: {sys.path}")

# Add current directory to Python path if not already there
if '.' not in sys.path:
    sys.path.insert(0, '.')

try:
    from utils.data_processor import DataProcessor
    print("\n✅ SUCCESS: Imported DataProcessor!")
    print(f"Module location: {DataProcessor.__module__}")
    
    # Test instantiation
    processor = DataProcessor()
    print(f"✅ Created instance: {processor}")
    
except ImportError as e:
    print(f"\n❌ Import failed: {e}")
    print("\nTroubleshooting steps:")
    print("1. Make sure you're in 'corruption_tracker_ds' folder")
    print("2. Check 'utils' folder contains __init__.py and data_processor.py")
    print("3. Try: pip install -e .  (to install your project)")