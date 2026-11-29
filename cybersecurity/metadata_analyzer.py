
import os
import hashlib
from PIL import Image, ExifTags


def calculate_sha256(file_path):
    """Generate a SHA-256 hash for an evidence file."""
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def analyze_image(file_path):
    """Extract image metadata and identify missing information."""

    if not os.path.isfile(file_path):
        raise FileNotFoundError("Evidence image not found.")

    file_size = os.path.getsize(file_path)

    if file_size == 0:
        raise ValueError("The evidence file is empty.")

    with Image.open(file_path) as image:
        image.verify()

    with Image.open(file_path) as image:
        metadata = {
            "filename": os.path.basename(file_path),
            "format": image.format,
            "dimensions": f"{image.width} x {image.height}",
            "file_size_bytes": file_size,
            "sha256": calculate_sha256(file_path),
            "exif": {}
        }

        exif_data = image.getexif()

        for tag_id, value in exif_data.items():
            tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
            metadata["exif"][tag_name] = str(value)

    warnings = []

    if not metadata["exif"]:
        warnings.append("No EXIF metadata found.")

    if "DateTimeOriginal" not in metadata["exif"]:
        warnings.append("Original capture date is unavailable.")

    if "Make" not in metadata["exif"] or "Model" not in metadata["exif"]:
        warnings.append("Camera device information is incomplete.")

    metadata["warnings"] = warnings
    metadata["metadata_status"] = (
        "Review Recommended" if warnings else "Metadata Available"
    )

    return metadata
