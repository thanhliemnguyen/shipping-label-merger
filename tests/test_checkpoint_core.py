"""
Checkpoint smoke test: verify core logic modules work correctly.

Tests:
1. image_processor.py can be imported
2. pdf_generator.py can be imported
3. A test image processed through process_image produces valid output
4. Four processed images passed to generate_merged_pdf produce valid PDF bytes
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from io import BytesIO
from PIL import Image


def create_test_image(width=800, height=600, color=(255, 0, 0)):
    """Create a test image and return it as a BytesIO file-like object."""
    img = Image.new('RGB', (width, height), color=color)
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    # Add a filename attribute to simulate Flask FileStorage
    buffer.filename = 'test_image.png'
    return buffer


def test_import_image_processor():
    """Test that image_processor module can be imported."""
    from image_processor import validate_image, resize_to_fit, process_image
    assert callable(validate_image)
    assert callable(resize_to_fit)
    assert callable(process_image)


def test_import_pdf_generator():
    """Test that pdf_generator module can be imported."""
    from pdf_generator import generate_merged_pdf
    assert callable(generate_merged_pdf)


def test_process_image_produces_valid_output():
    """Test that process_image returns a valid Pillow Image."""
    from image_processor import process_image, QUADRANT_WIDTH_PX, QUADRANT_HEIGHT_PX

    test_file = create_test_image(1600, 1200)
    result = process_image(test_file)

    assert isinstance(result, Image.Image)
    assert result.mode == 'RGB'
    # Result should fit within quadrant dimensions
    assert result.size[0] <= QUADRANT_WIDTH_PX
    assert result.size[1] <= QUADRANT_HEIGHT_PX


def test_generate_merged_pdf_produces_valid_pdf():
    """Test that generate_merged_pdf returns valid PDF bytes from 4 images."""
    from image_processor import process_image
    from pdf_generator import generate_merged_pdf

    # Create 4 test images with different sizes/colors
    colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]
    sizes = [(800, 600), (1200, 900), (400, 800), (1000, 1000)]

    processed_images = []
    for (w, h), color in zip(sizes, colors):
        test_file = create_test_image(w, h, color)
        processed = process_image(test_file)
        processed_images.append(processed)

    assert len(processed_images) == 4

    # Generate PDF
    pdf_bytes = generate_merged_pdf(processed_images)

    # Verify it's valid PDF bytes
    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 0
    # PDF files start with %PDF
    assert pdf_bytes[:4] == b'%PDF', f"Output doesn't start with PDF header. Got: {pdf_bytes[:20]}"

    # Verify it's parseable with PyPDF2
    from PyPDF2 import PdfReader
    reader = PdfReader(BytesIO(pdf_bytes))
    assert len(reader.pages) == 1, f"Expected 1 page, got {len(reader.pages)}"


if __name__ == '__main__':
    print("Running checkpoint smoke tests...")
    tests = [
        test_import_image_processor,
        test_import_pdf_generator,
        test_process_image_produces_valid_output,
        test_generate_merged_pdf_produces_valid_pdf,
    ]

    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"  PASS {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"  FAIL {test.__name__}: {e}")
            failed += 1

    print(f"\nResults: {passed} passed, {failed} failed")
    sys.exit(0 if failed == 0 else 1)
