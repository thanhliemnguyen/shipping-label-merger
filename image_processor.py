"""Image processing module for the Shipping Label Merger.

Handles validation, opening, and resizing of shipping label images
to fit within A4 quadrants for 2x2 grid printing.
Supports PNG, JPG, JPEG image files and PDF files (first page rendered as image).
"""

from PIL import Image
from io import BytesIO
import fitz  # PyMuPDF

# A4 quadrant dimensions at 300 DPI
QUADRANT_WIDTH_MM = 105.0    # Half of A4 width (210mm / 2)
QUADRANT_HEIGHT_MM = 148.5   # Half of A4 height (297mm / 2)
DPI = 300                    # Print quality

QUADRANT_WIDTH_PX = int(QUADRANT_WIDTH_MM * DPI / 25.4)   # ~1240px
QUADRANT_HEIGHT_PX = int(QUADRANT_HEIGHT_MM * DPI / 25.4)  # ~1752px

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


def validate_image(file_storage) -> tuple[bool, str]:
    """
    Validate that a file is a supported format and within size limit.

    Checks:
    1. File extension is in ALLOWED_EXTENSIONS (png, jpg, jpeg, pdf)
    2. File size does not exceed MAX_FILE_SIZE
    3. File can be opened (Pillow for images, PyMuPDF for PDFs)

    Args:
        file_storage: A Flask FileStorage object (or similar with .filename and .read()/.seek())

    Returns:
        Tuple of (is_valid, error_message). If valid, error_message is empty string.
    """
    # Check file extension
    filename = file_storage.filename or ''
    if '.' not in filename:
        return False, f"File '{filename}' has no extension. Supported formats: PNG, JPG, JPEG, PDF"

    extension = filename.rsplit('.', 1)[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        return False, (
            f"File '{filename}' has unsupported format '.{extension}'. "
            f"Supported formats: PNG, JPG, JPEG, PDF"
        )

    # Check file size
    file_storage.seek(0, 2)  # Seek to end
    file_size = file_storage.tell()
    file_storage.seek(0)  # Reset to beginning

    if file_size > MAX_FILE_SIZE:
        size_mb = file_size / (1024 * 1024)
        return False, (
            f"File '{filename}' is too large ({size_mb:.1f}MB). "
            f"Maximum allowed size is 10MB"
        )

    # Attempt to open to verify validity
    try:
        file_storage.seek(0)
        if extension == 'pdf':
            data = file_storage.read()
            doc = fitz.open(stream=data, filetype="pdf")
            if doc.page_count == 0:
                return False, f"File '{filename}' is an empty PDF (no pages)"
            doc.close()
        else:
            img = Image.open(file_storage)
            img.verify()  # Verify image integrity without fully decoding
        file_storage.seek(0)  # Reset for subsequent reads
    except Exception:
        return False, f"File '{filename}' is not valid or is corrupted"

    return True, ''


def resize_to_fit(image: Image.Image, max_width: int, max_height: int) -> Image.Image:
    """
    Resize image to fit within max dimensions, preserving aspect ratio.

    The image is scaled so that it fits entirely within the bounding box
    defined by (max_width, max_height). At least one dimension of the result
    will equal its corresponding maximum (the image is as large as possible
    within bounds).

    Uses Image.LANCZOS for high-quality resampling.

    Args:
        image: A Pillow Image object to resize
        max_width: Maximum allowed width in pixels
        max_height: Maximum allowed height in pixels

    Returns:
        Resized image that fits within (max_width, max_height)
    """
    orig_width, orig_height = image.size

    # Calculate scale factor to fit within bounds
    width_ratio = max_width / orig_width
    height_ratio = max_height / orig_height
    scale = min(width_ratio, height_ratio)

    new_width = int(orig_width * scale)
    new_height = int(orig_height * scale)

    # Ensure at least 1px dimensions
    new_width = max(1, new_width)
    new_height = max(1, new_height)

    return image.resize((new_width, new_height), Image.LANCZOS)


def pdf_to_image(file_storage) -> Image.Image:
    """
    Convert the first page of a PDF file to a Pillow Image.
    Renders at 300 DPI for print quality.

    Args:
        file_storage: A Flask FileStorage object containing a PDF.

    Returns:
        A Pillow Image object of the first page.
    """
    file_storage.seek(0)
    data = file_storage.read()
    doc = fitz.open(stream=data, filetype="pdf")
    page = doc[0]

    # Render at 300 DPI (default is 72 DPI, so scale factor = 300/72)
    zoom = DPI / 72.0
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)

    # Convert to Pillow Image
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    doc.close()

    return img


def trim_whitespace(image: Image.Image, threshold: int = 250) -> Image.Image:
    """
    Trim white/near-white borders from the image.
    This removes excess margins around shipping labels.

    Args:
        image: A Pillow Image in RGB mode
        threshold: Pixel value above which is considered "white" (0-255)

    Returns:
        Cropped image with whitespace removed. Returns original if no trim needed.
    """
    import numpy as np

    # Convert to numpy array for fast processing
    arr = np.array(image)

    # Find non-white pixels (any channel below threshold)
    non_white = np.any(arr < threshold, axis=2)

    # Find bounding box of non-white content
    rows = np.any(non_white, axis=1)
    cols = np.any(non_white, axis=0)

    if not rows.any() or not cols.any():
        # Entire image is white, return as-is
        return image

    rmin, rmax = np.where(rows)[0][[0, -1]]
    cmin, cmax = np.where(cols)[0][[0, -1]]

    # Add small padding (2% of dimensions) to avoid cutting too close
    h, w = arr.shape[:2]
    pad_x = max(5, int(w * 0.01))
    pad_y = max(5, int(h * 0.01))

    rmin = max(0, rmin - pad_y)
    rmax = min(h - 1, rmax + pad_y)
    cmin = max(0, cmin - pad_x)
    cmax = min(w - 1, cmax + pad_x)

    return image.crop((cmin, rmin, cmax + 1, rmax + 1))


def process_image(file_storage) -> Image.Image:
    """
    Open file (image or PDF), convert to RGB, and resize to fit within a quadrant.

    This is the main processing pipeline for each uploaded file:
    1. If PDF: render first page to image at 300 DPI
    2. If image: open directly with Pillow
    3. Convert to RGB mode (required for PDF embedding)
    4. Resize to fit within quadrant dimensions while preserving aspect ratio

    Args:
        file_storage: A Flask FileStorage object (or similar with .read()/.seek())

    Returns:
        A Pillow Image object in RGB mode, sized to fit within quadrant dimensions.

    Raises:
        Exception: If the file cannot be opened or processed.
    """
    # Determine file type
    filename = getattr(file_storage, 'filename', '') or ''
    extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''

    if extension == 'pdf':
        image = pdf_to_image(file_storage)
    else:
        file_storage.seek(0)
        image = Image.open(file_storage)

    # Convert to RGB (handles RGBA, palette, grayscale, etc.)
    if image.mode != 'RGB':
        image = image.convert('RGB')

    # Trim whitespace borders to maximize label content
    image = trim_whitespace(image)

    # Resize to fit within quadrant (fills as much as possible while keeping aspect ratio)
    image = resize_to_fit(image, QUADRANT_WIDTH_PX, QUADRANT_HEIGHT_PX)

    return image
