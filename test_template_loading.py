"""
Test script to verify template loading and character set configuration
"""
import json
from config import ExamSettings

# Load the scanner template
template_path = "19+160 NEW DESIGN ULTRA_scanner.json"

print("=" * 80)
print(f"Loading template: {template_path}")
print("=" * 80)

# Read raw JSON
with open(template_path, 'r') as f:
    raw_data = json.load(f)

print("\n1. RAW JSON DATA:")
print(f"   enable_custom_roll_grid: {raw_data.get('enable_custom_roll_grid')}")
print(f"   roll_row_configs count: {len(raw_data.get('roll_row_configs', []))}")
print(f"   roll_row_configs:")
for i, config in enumerate(raw_data.get('roll_row_configs', [])):
    print(f"      Row {i}: {config}")

# Load via ExamSettings
settings = ExamSettings.load_template(template_path)

print("\n2. LOADED ExamSettings OBJECT:")
print(f"   enable_custom_roll_grid: {settings.enable_custom_roll_grid}")
print(f"   roll_row_configs count: {len(settings.roll_row_configs)}")
print(f"   roll_row_configs:")
for i, config in enumerate(settings.roll_row_configs):
    print(f"      Row {i}: row_index={config.row_index}, character_set='{config.character_set}', label='{config.label}'")

# Convert back to dict (simulate what scanner does)
settings_dict = settings.to_dict()

print("\n3. CONVERTED TO DICT (settings.to_dict()):")
print(f"   enable_custom_roll_grid: {settings_dict.get('enable_custom_roll_grid')}")
print(f"   roll_row_configs count: {len(settings_dict.get('roll_row_configs', []))}")
print(f"   roll_row_configs:")
for i, config in enumerate(settings_dict.get('roll_row_configs', [])):
    print(f"      Row {i}: {config}")

print("\n4. VERIFICATION:")
if settings_dict.get('enable_custom_roll_grid'):
    print("   ✓ Custom roll grid is ENABLED")
else:
    print("   ✗ Custom roll grid is DISABLED")

if len(settings_dict.get('roll_row_configs', [])) > 0:
    print(f"   ✓ Found {len(settings_dict['roll_row_configs'])} row configs")
    row_0 = settings_dict['roll_row_configs'][0]
    if row_0.get('character_set') == 'ABCDEFGHIJ':
        print("   ✓ Row 0 has correct character set: ABCDEFGHIJ")
    else:
        print(f"   ✗ Row 0 has wrong character set: {row_0.get('character_set')}")
else:
    print("   ✗ No roll_row_configs found!")

print("=" * 80)
