"""Test PDF generation to identify the error"""
import sys
import traceback

try:
    print("=" * 70)
    print("Testing PDF Generation")
    print("=" * 70)

    # Import modules
    print("\n1. Importing modules...")
    from template_manager import TemplateManager
    from omr_sheet_generator import OMRSheetGenerator

    print("   [OK] Modules imported")

    # Initialize manager
    print("\n2. Initializing template manager...")
    manager = TemplateManager()
    print("   [OK] Manager initialized")

    # List templates
    print("\n3. Loading templates...")
    templates = manager.list_templates()
    print(f"   [OK] Found {len(templates)} templates")

    if not templates:
        print("   [ERROR] No templates available!")
        sys.exit(1)

    # Select first template
    print("\n4. Loading template data...")
    template_info = templates[0]
    print(f"   Template: {template_info['template_name']}")
    print(f"   Template ID: {template_info['template_id']}")

    template = manager.load_template(template_info['template_id'])
    print("   [OK] Template loaded")

    # Create generator
    print("\n5. Creating PDF generator...")
    generator = OMRSheetGenerator(template)
    print("   [OK] Generator created")

    # Generate single sheet image
    print("\n6. Generating test sheet image...")
    sheet_img = generator.generate_sheet(sheet_number=1)
    print(f"   [OK] Image generated: {sheet_img.size if sheet_img else 'None'}")

    # Generate PDF
    print("\n7. Generating PDF file...")
    output_file = "test_output.pdf"

    try:
        generator.generate_pdf(
            output_path=output_file,
            num_sheets=2,
            student_list=None
        )
        print(f"   [OK] PDF generated: {output_file}")

    except Exception as pdf_error:
        print(f"   [ERROR] PDF generation failed!")
        print(f"\nError Type: {type(pdf_error).__name__}")
        print(f"Error Message: {str(pdf_error)}")
        print("\nFull Traceback:")
        traceback.print_exc()
        sys.exit(1)

    print("\n" + "=" * 70)
    print("[SUCCESS] All tests passed!")
    print("=" * 70)

except Exception as e:
    print(f"\n[ERROR] Test failed!")
    print(f"\nError Type: {type(e).__name__}")
    print(f"Error Message: {str(e)}")
    print("\nFull Traceback:")
    traceback.print_exc()
    sys.exit(1)
