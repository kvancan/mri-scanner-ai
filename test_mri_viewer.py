import unittest
from io import BytesIO

import numpy as np
from PIL import Image

from mri_viewer import demo_volume, load_volume, render_slice


class ViewerTests(unittest.TestCase):
    def test_demo_shape(self):
        volume = demo_volume()
        self.assertEqual(volume.shape, (25, 256, 256))
        self.assertTrue(np.isfinite(volume).all())

    def test_png_roundtrip(self):
        buffer = BytesIO()
        Image.new("L", (12, 8), 100).save(buffer, format="PNG")
        volume = load_volume(buffer.getvalue(), "sample.png")
        self.assertEqual(volume.shape, (1, 8, 12))

    def test_window_clips(self):
        frame = np.array([[-10, 0, 50, 100, 120]], dtype=np.float32)
        image = render_slice(frame, 0, 100)
        self.assertEqual(list(image.getdata()), [0, 0, 127, 255, 255])


if __name__ == "__main__":
    unittest.main()
