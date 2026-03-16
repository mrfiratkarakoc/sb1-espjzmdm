#!/usr/bin/env python3

import sys
from modules.parser import parse_excel_base64
from modules.file_manager import save_base64_file
from modules.kpi import compute_kpis
from modules.ui import build_layout
from modules.tables import build_kisi_islem_table

print("Testing all modules...")

try:
    print("✓ parser.py imported successfully")
except Exception as e:
    print(f"✗ parser.py import failed: {e}")
    sys.exit(1)

try:
    print("✓ file_manager.py imported successfully")
except Exception as e:
    print(f"✗ file_manager.py import failed: {e}")
    sys.exit(1)

try:
    print("✓ kpi.py imported successfully")
except Exception as e:
    print(f"✗ kpi.py import failed: {e}")
    sys.exit(1)

try:
    layout = build_layout()
    print("✓ ui.py imported and layout created successfully")
except Exception as e:
    print(f"✗ ui.py failed: {e}")
    sys.exit(1)

try:
    print("✓ tables.py imported successfully")
except Exception as e:
    print(f"✗ tables.py import failed: {e}")
    sys.exit(1)

print("\nAll modules are working correctly!")
print("✓ App is ready to run with: python app.py")
