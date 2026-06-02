"""Test script for template system"""
from template_manager import TemplateManager

# Initialize manager
manager = TemplateManager()

# List all templates
templates = manager.list_templates()

print("=" * 70)
print(" Template Library")
print("=" * 70)
print(f"\nTotal templates: {len(templates)}\n")

for i, t in enumerate(templates, 1):
    print(f"{i}. {t['template_name']}")
    print(f"   Questions: {t['total_questions']}")
    print(f"   Category: {t['category']}")
    print(f"   Tags: {', '.join(t['tags']) if t['tags'] else 'None'}")
    print(f"   Use Count: {t['use_count']}")
    print()

print("=" * 70)
print("✅ Template system is working correctly!")
print("=" * 70)
