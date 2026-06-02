"""
Quick test to verify custom roll grid integration
"""

from enhanced_omr_designer import EnhancedOMRConfig, UltraOMRGenerator
from config import RollNumberRowConfig


def test_custom_roll_grid():
    """Test custom roll grid configuration and PDF generation"""

    print("=" * 60)
    print("TESTING CUSTOM ROLL GRID INTEGRATION")
    print("=" * 60)

    # Create config
    config = EnhancedOMRConfig()

    # Set up basic config
    config.total_questions = 50
    config.num_columns = 2

    # Test 1: Default (no custom grid)
    print("\nTest 1: Default configuration (no custom grid)")
    print(f"  enable_custom_roll_grid: {config.enable_custom_roll_grid}")
    print(f"  roll_row_configs: {config.roll_row_configs}")

    # Generate PDF with default
    generator = UltraOMRGenerator(config)
    generator.generate_pdf("test_default.pdf", num_sheets=1)
    print("  Generated: test_default.pdf")

    # Test 2: Enable custom grid
    print("\nTest 2: Custom roll grid configuration")
    config.enable_custom_roll_grid = True

    # Add custom rows
    config.roll_row_configs = [
        RollNumberRowConfig(
            row_index=0,
            character_set="ABCDEFGHIJ",
            num_columns=10,
            label="Letter"
        ),
        RollNumberRowConfig(
            row_index=1,
            character_set="0123456789",
            num_columns=10,
            label="Digit 1"
        ),
        RollNumberRowConfig(
            row_index=2,
            character_set="0123456789",
            num_columns=10,
            label="Digit 2"
        ),
        RollNumberRowConfig(
            row_index=3,
            character_set="0123456789",
            num_columns=10,
            label="Digit 3"
        ),
    ]

    print(f"  enable_custom_roll_grid: {config.enable_custom_roll_grid}")
    print(f"  Number of row configs: {len(config.roll_row_configs)}")
    for row_config in config.roll_row_configs:
        print(f"    Row {row_config.row_index}: {row_config.character_set} - {row_config.label}")

    # Generate PDF with custom grid
    generator = UltraOMRGenerator(config)
    generator.generate_pdf("test_custom.pdf", num_sheets=1)
    print("  Generated: test_custom.pdf")

    print("\n" + "=" * 60)
    print("TEST COMPLETE!")
    print("Check the generated PDFs:")
    print("  1. test_default.pdf - Should have standard 0-9 roll grid")
    print("  2. test_custom.pdf - Should have custom A-J, 0-9, 0-9, 0-9 grid")
    print("=" * 60)


if __name__ == "__main__":
    test_custom_roll_grid()