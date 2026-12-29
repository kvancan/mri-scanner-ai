"""Image loading and display transforms for a research viewer."""
from io import BytesIO

import numpy as np
import pydicom
from PIL import Image


def load_volume(data: bytes, filename: str) -> np.ndarray:
    """Return grayscale frames as (frames, height, width)."""
    if len(data) > 100 * 1024 * 1024:
        raise ValueError("Dosya 100 MB sınırını aşıyor.")
    if filename.lower().endswith((".dcm", ".dicom")):
        ds = pydicom.dcmread(BytesIO(data))
        if int(getattr(ds, "SamplesPerPixel", 1)) != 1:
            raise ValueError("Yalnızca gri tonlu DICOM destekleniyor.")
        pixels = ds.pixel_array.astype(np.float32)
        pixels = pixels * float(getattr(ds, "RescaleSlope", 1)) + float(getattr(ds, "RescaleIntercept", 0))
        if getattr(ds, "PhotometricInterpretation", "") == "MONOCHROME1":
            pixels = -pixels
    else:
        with Image.open(BytesIO(data)) as image:
            pixels = np.asarray(image.convert("L"), dtype=np.float32)
    if pixels.ndim == 2:
        pixels = pixels[None, ...]
    if pixels.ndim != 3 or not np.isfinite(pixels).all():
        raise ValueError("Desteklenmeyen görüntü boyutu veya piksel değeri.")
    return pixels


def render_slice(frame: np.ndarray, low: float, high: float) -> Image.Image:
    if high <= low:
        high = low + 1
    normalized = np.clip((frame - low) / (high - low), 0, 1)
    return Image.fromarray((normalized * 255).astype(np.uint8))


def demo_volume() -> np.ndarray:
    """Generate an abstract phantom with no patient data."""
    y, x = np.mgrid[-1:1:256j, -1:1:256j]
    frames = []
    for z in np.linspace(-0.8, 0.8, 25):
        radius = (x / 0.78) ** 2 + (y / 0.91) ** 2 + z ** 2
        frame = np.where(radius < 1, 65 + 80 * np.exp(-2 * radius), 0)
        frame += np.where((radius > 0.86) & (radius < 1), 45, 0)
        for center in (-0.23, 0.23):
            detail = ((x - center) / 0.15) ** 2 + ((y + 0.08) / 0.35) ** 2 + z ** 2
            frame -= np.where(detail < 1, 45 * (1 - detail), 0)
        frames.append(frame)
    return np.stack(frames).astype(np.float32)
