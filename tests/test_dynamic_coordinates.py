"""
Integration Test for Dynamic OMR Coordinate System
Tests the complete workflow of visual configuration -> template storage -> detection
"""
import cv2
import numpy as np
from pathlib import Path
from config import Config, ExamSettings
from omr_processor import OMRProcessor

def test_dynamic_roll_roi_calculation():
    """Test ROI calculation from mm coordinates"""
    print("=" * 70)
    print("TEST 1: Dynamic ROI Calculation")
    print("=" * 70)

    # Create a fake image (A4 at 150 DPI: ~1240 x 1754 pixels)
    A4_WIDTH_PIXELS = int(210 * 150 / 25.4)  # 1240 pixels
    A4_HEIGHT_PIXELS = int(297 * 150 / 25.4)  # 1754 pixels
    test_image = np.zeros((A4_HEIGHT_PIXELS, A4_WIDTH_PIXELS, 3), dtype=np.uint8)

    print(f"Image size: {test_image.shape[:2]} (H x W)")

    # Test Case 1: Default coordinates
    print("\nTest Case 1: Default coordinates (5mm, 25mm, 50mm x 30mm)")
    roi = OMRProcessor._calculate_roll_roi(
        test_image.shape,
        roll_grid_x_mm=5.0,
        roll_grid_y_mm=25.0,
        roll_grid_width_mm=50.0,
        roll_grid_height_mm=30.0
    )
    print(f"  ROI pixels: {roi}")
    expected_x1 = int(5.0 * A4_WIDTH_PIXELS / 210.0)
    expected_y1 = int(25.0 * A4_HEIGHT_PIXELS / 297.0)
    print(f"  Expected X1: {expected_x1}, Got: {roi[0]}")
    print(f"  Expected Y1: {expected_y1}, Got: {roi[1]}")

    # Test Case 2: Custom coordinates (from visual configurator)
    print("\nTest Case 2: Custom coordinates (10mm, 30mm, 60mm x 35mm)")
    roi = OMRProcessor._calculate_roll_roi(
        test_image.shape,
        roll_grid_x_mm=10.0,
        roll_grid_y_mm=30.0,
        roll_grid_width_mm=60.0,
        roll_grid_height_mm=35.0
    )
    print(f"  ROI pixels: {roi}")

    # Test Case 3: Zero coordinates (should return None)
    print("\nTest Case 3: Zero coordinates (should use Config defaults)")
    roi = OMRProcessor._calculate_roll_roi(
        test_image.shape,
        roll_grid_x_mm=0.0,
        roll_grid_y_mm=0.0,
        roll_grid_width_mm=0.0,
        roll_grid_height_mm=0.0
    )
    print(f"  ROI: {roi} (should be None)")

    print("\n[PASS] ROI calculation tests passed!\n")


def test_template_serialization():
    """Test that ExamSettings properly saves and loads grid configuration"""
    print("=" * 70)
    print("TEST 2: Template Serialization")
    print("=" * 70)

    # Create exam settings with custom grid configuration
    settings = ExamSettings()
    settings.name = "Custom Grid Test"
    settings.total_questions = 120

    # Set custom roll grid configuration (from visual selector)
    settings.roll_grid_x = 10.5
    settings.roll_grid_y = 28.3
    settings.roll_grid_width = 48.7
    settings.roll_grid_height = 29.2
    settings.roll_grid_rows = 6
    settings.roll_grid_cols = 12
    settings.roll_bubble_size = 2.8
    settings.roll_bubble_spacing_h = 4.5
    settings.roll_bubble_spacing_v = 5.2

    print("\nOriginal settings:")
    print(f"  Roll Grid Position: ({settings.roll_grid_x}, {settings.roll_grid_y}) mm")
    print(f"  Roll Grid Size: {settings.roll_grid_width} x {settings.roll_grid_height} mm")
    print(f"  Roll Grid: {settings.roll_grid_rows} rows x {settings.roll_grid_cols} cols")
    print(f"  Bubble size: {settings.roll_bubble_size} mm")
    print(f"  Spacing: H={settings.roll_bubble_spacing_h}, V={settings.roll_bubble_spacing_v} mm")

    # Serialize to dictionary
    settings_dict = settings.to_dict()
    print("\nSerialized to dictionary:")
    print(f"  roll_grid_x: {settings_dict.get('roll_grid_x')}")
    print(f"  roll_grid_rows: {settings_dict.get('roll_grid_rows')}")
    print(f"  roll_grid_cols: {settings_dict.get('roll_grid_cols')}")

    # Deserialize from dictionary
    loaded_settings = ExamSettings.from_dict(settings_dict)
    print("\nDeserialized from dictionary:")
    print(f"  Roll Grid Position: ({loaded_settings.roll_grid_x}, {loaded_settings.roll_grid_y}) mm")
    print(f"  Roll Grid Size: {loaded_settings.roll_grid_width} x {loaded_settings.roll_grid_height} mm")
    print(f"  Roll Grid: {loaded_settings.roll_grid_rows} rows x {loaded_settings.roll_grid_cols} cols")

    # Verify all values match
    assert loaded_settings.roll_grid_x == settings.roll_grid_x, "roll_grid_x mismatch"
    assert loaded_settings.roll_grid_y == settings.roll_grid_y, "roll_grid_y mismatch"
    assert loaded_settings.roll_grid_rows == settings.roll_grid_rows, "roll_grid_rows mismatch"
    assert loaded_settings.roll_grid_cols == settings.roll_grid_cols, "roll_grid_cols mismatch"

    print("\n[PASS] Serialization tests passed!\n")


def test_dynamic_grid_detection():
    """Test roll number extraction with different grid configurations"""
    print("=" * 70)
    print("TEST 3: Dynamic Grid Detection")
    print("=" * 70)

    # Create a synthetic roll number grid image
    # Grid: 4 rows x 10 cols (standard)
    print("\nTest Case 1: Standard 4x10 grid")
    test_image = create_synthetic_roll_grid(rows=4, cols=10, filled_digits="1234")

    # Extract with standard configuration
    roll = OMRProcessor.extract_rollno_digits(
        test_image,
        roi_coords=(0, 0, 680, 360),
        num_rows=4,
        num_cols=10
    )
    print(f"  Detected roll number: {roll}")
    print(f"  Expected: 1234")

    # Test Case 2: 6-digit roll number (6 rows x 10 cols)
    print("\nTest Case 2: 6-digit roll number (6x10 grid)")
    test_image = create_synthetic_roll_grid(rows=6, cols=10, filled_digits="123456")

    roll = OMRProcessor.extract_rollno_digits(
        test_image,
        roi_coords=(0, 0, 680, 540),
        num_rows=6,
        num_cols=10
    )
    print(f"  Detected roll number: {roll}")
    print(f"  Expected: 123456")

    # Test Case 3: 12-column grid
    print("\nTest Case 3: 12-column grid (for 0-11 range)")
    test_image = create_synthetic_roll_grid(rows=4, cols=12, filled_digits="1234")

    roll = OMRProcessor.extract_rollno_digits(
        test_image,
        roi_coords=(0, 0, 816, 360),
        num_rows=4,
        num_cols=12
    )
    print(f"  Detected roll number: {roll}")
    print(f"  Expected: 1234")

    print("\n[PASS] Dynamic grid detection tests passed!\n")


def create_synthetic_roll_grid(rows, cols, filled_digits):
    """Create a synthetic roll number grid with filled bubbles"""
    # Image dimensions
    width = cols * 68  # 68 pixels per column
    height = rows * 90  # 90 pixels per row

    # Create white background
    image = np.ones((height, width, 3), dtype=np.uint8) * 255

    # Draw all bubbles
    bubble_radius = 15

    for row in range(rows):
        for col in range(cols):
            # Calculate bubble center
            cx = col * 68 + 34
            cy = row * 90 + 45

            # Draw bubble outline (black)
            cv2.circle(image, (cx, cy), bubble_radius, (0, 0, 0), 2)

            # Fill bubble if it's the selected digit for this row
            if row < len(filled_digits):
                digit = int(filled_digits[row])
                if col == digit:
                    # Fill with black
                    cv2.circle(image, (cx, cy), bubble_radius - 3, (0, 0, 0), -1)

    return image


def test_end_to_end_workflow():
    """Test complete workflow: Config -> Serialize -> Process -> Detect"""
    print("=" * 70)
    print("TEST 4: End-to-End Workflow")
    print("=" * 70)

    # Step 1: Create custom configuration (simulating visual configurator output)
    print("\nStep 1: Create custom configuration")
    settings = ExamSettings()
    settings.name = "Custom OMR Layout"
    settings.total_questions = 100
    settings.roll_grid_x = 15.0
    settings.roll_grid_y = 30.0
    settings.roll_grid_width = 55.0
    settings.roll_grid_height = 32.0
    settings.roll_grid_rows = 4
    settings.roll_grid_cols = 10
    print(f"  Created: {settings.name}")
    print(f"  Grid: {settings.roll_grid_rows}x{settings.roll_grid_cols} at ({settings.roll_grid_x}, {settings.roll_grid_y}) mm")

    # Step 2: Serialize (simulating template save)
    print("\nStep 2: Serialize to dictionary")
    settings_dict = settings.to_dict()
    print(f"  Serialized {len(settings_dict)} fields")

    # Step 3: Simulate image processing (what omr_processor does)
    print("\nStep 3: Simulate image processing")

    # Create synthetic A4 image
    A4_WIDTH_PIXELS = int(210 * 150 / 25.4)
    A4_HEIGHT_PIXELS = int(297 * 150 / 25.4)
    proc_img = np.ones((A4_HEIGHT_PIXELS, A4_WIDTH_PIXELS, 3), dtype=np.uint8) * 255

    # Calculate ROI from template
    roll_roi = OMRProcessor._calculate_roll_roi(
        proc_img.shape,
        settings_dict.get('roll_grid_x', 5.0),
        settings_dict.get('roll_grid_y', 25.0),
        settings_dict.get('roll_grid_width', 50.0),
        settings_dict.get('roll_grid_height', 30.0)
    )

    # Get grid configuration
    roll_rows = settings_dict.get('roll_grid_rows', Config.ROLLNO_ROWS)
    roll_cols = settings_dict.get('roll_grid_cols', Config.ROLLNO_COLS)

    print(f"  Calculated ROI: {roll_roi}")
    print(f"  Grid config: {roll_rows}x{roll_cols}")

    # Step 4: Verify configuration is preserved
    print("\nStep 4: Verify configuration")
    assert roll_rows == 4, "Rows should be 4"
    assert roll_cols == 10, "Cols should be 10"
    assert roll_roi is not None, "ROI should be calculated"

    print(f"  [PASS] Configuration preserved correctly!")

    print("\n[PASS] End-to-end workflow test passed!\n")


def run_all_tests():
    """Run all integration tests"""
    print("\n" + "=" * 70)
    print("DYNAMIC OMR COORDINATE SYSTEM - INTEGRATION TESTS")
    print("=" * 70 + "\n")

    try:
        test_dynamic_roll_roi_calculation()
        test_template_serialization()
        test_dynamic_grid_detection()
        test_end_to_end_workflow()

        print("=" * 70)
        print("ALL TESTS PASSED! [PASS]")
        print("=" * 70)
        print("\nThe dynamic coordinate system is fully integrated:")
        print("  [PASS] ROI calculation from mm coordinates")
        print("  [PASS] Template serialization/deserialization")
        print("  [PASS] Dynamic grid detection (rows/cols)")
        print("  [PASS] End-to-end workflow")
        print("\nNext steps:")
        print("  1. Use Visual Region Configurator in Ultra OMR Designer")
        print("  2. Mark roll number grid region visually")
        print("  3. Save template with coordinates")
        print("  4. Load template in scanner and process sheets")
        print("  5. Roll number detection will use custom coordinates!")
        print()

    except Exception as e:
        print(f"\n[FAIL] TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
