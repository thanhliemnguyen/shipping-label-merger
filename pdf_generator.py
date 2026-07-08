"""
PDF Generator module for Shipping Label Merger.

Creates an A4-sized PDF with 2-4 shipping label images arranged in a 2x2 grid layout.
Each image is centered within its quadrant.
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from PIL import Image
from io import BytesIO

# A4 dimensions in points (reportlab uses points: 1pt = 1/72 inch)
A4_WIDTH, A4_HEIGHT = A4  # 595.27, 841.89 points

# Quadrant dimensions in points
QUADRANT_W = A4_WIDTH / 2
QUADRANT_H = A4_HEIGHT / 2


def generate_merged_pdf(images: list[Image.Image]) -> bytes:
    """
    Place 2-4 images in a 2x2 grid on an A4 page.

    Grid layout (positions are quadrant indices):
    +----------+----------+
    | images[0]| images[1]|
    +----------+----------+
    | images[2]| images[3]|
    +----------+----------+

    For 2 images: top-left and top-right
    For 3 images: top-left, top-right, bottom-left
    For 4 images: all four quadrants

    Each image is centered within its quadrant.

    Args:
        images: List of 2-4 Pillow Image objects (already resized)
    Returns:
        PDF file content as bytes
    """
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)

    # Define quadrant origins (bottom-left corner of each quadrant)
    # reportlab uses bottom-left as origin (0,0)
    quadrant_positions = [
        (0, QUADRANT_H),            # top-left
        (QUADRANT_W, QUADRANT_H),   # top-right
        (0, 0),                     # bottom-left
        (QUADRANT_W, 0),            # bottom-right
    ]

    for i, image in enumerate(images):
        qx, qy = quadrant_positions[i]
        _place_image_in_quadrant(c, image, qx, qy, QUADRANT_W, QUADRANT_H)

    c.showPage()
    c.save()

    return buffer.getvalue()


def _place_image_in_quadrant(c: canvas.Canvas, image: Image.Image,
                             quadrant_x: float, quadrant_y: float,
                             quadrant_w: float, quadrant_h: float):
    """
    Place a single image centered within its quadrant on the canvas.
    Converts Pillow image to a reportlab-compatible format via BytesIO.

    Args:
        c: reportlab Canvas object
        image: Pillow Image to place
        quadrant_x: x-coordinate of the quadrant's bottom-left corner (points)
        quadrant_y: y-coordinate of the quadrant's bottom-left corner (points)
        quadrant_w: width of the quadrant (points)
        quadrant_h: height of the quadrant (points)
    """
    # Convert Pillow image to reportlab-compatible format
    img_buffer = BytesIO()
    image.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    img_reader = ImageReader(img_buffer)

    # Get image dimensions in pixels
    img_width_px, img_height_px = image.size

    # Scale image to fit within the quadrant while preserving aspect ratio
    # Calculate scaling factor
    scale_x = quadrant_w / img_width_px
    scale_y = quadrant_h / img_height_px
    scale = min(scale_x, scale_y)

    # Calculate drawn dimensions in points
    draw_width = img_width_px * scale
    draw_height = img_height_px * scale

    # Center the image within the quadrant
    offset_x = (quadrant_w - draw_width) / 2
    offset_y = (quadrant_h - draw_height) / 2

    # Calculate final position (bottom-left corner of image)
    x = quadrant_x + offset_x
    y = quadrant_y + offset_y

    # Draw image on canvas
    c.drawImage(img_reader, x, y, width=draw_width, height=draw_height)
