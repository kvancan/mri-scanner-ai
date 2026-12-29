import unittest

from streamlit.testing.v1 import AppTest


class AppTests(unittest.TestCase):
    def test_demo_page_loads(self):
        app = AppTest.from_file("app.py").run(timeout=30)
        self.assertEqual(len(app.exception), 0)
        self.assertIn("MRI Scanner AI", app.title[0].value)


if __name__ == "__main__":
    unittest.main()
