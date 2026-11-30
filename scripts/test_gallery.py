"""Exercise editing gallery folders without changing any website code."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from PIL import Image
from gallery import build_gallery, FOLDERS

class GalleryTest(unittest.TestCase):
    def test_add_remove_replace_and_empty(self):
        with TemporaryDirectory() as temp:
            root = Path(temp) / "gallery"
            for name in FOLDERS.values():
                (root / name).mkdir(parents=True)
            property_dir = root / FOLDERS["property"]
            green_dir = root / FOLDERS["green"]
            def photo(path, color):
                Image.new("RGB", (40, 30), color).save(path)
            a = property_dir / "001.jpg"
            b = property_dir / "002.PNG"
            photo(a, "red")
            photo(b, "blue")
            (green_dir / "ignore.txt").write_text("not a photo")
            initial = build_gallery(root, Path(temp) / "out1")
            self.assertEqual(len(initial["property"]), 2)
            self.assertEqual(initial["green"], [])
            self.assertEqual(len(initial["all"]), 2)
            (green_dir / "copy.jpg").write_bytes(a.read_bytes())
            photo(property_dir / "003.webp", "green")
            second = build_gallery(root, Path(temp) / "out2")
            self.assertEqual(len(second["property"]), 3)
            self.assertEqual(len(second["green"]), 1)
            self.assertEqual(len(second["all"]), 3)
            self.assertEqual(second["property"][:2], initial["property"])
            b.unlink()
            photo(a, "yellow")
            third = build_gallery(root, Path(temp) / "out3")
            self.assertEqual(len(third["property"]), 2)
            self.assertNotEqual(third["property"][0], initial["property"][0])
            self.assertNotIn(initial["property"][1], third["all"])
            a.unlink()
            (property_dir / "003.webp").unlink()
            fourth = build_gallery(root, Path(temp) / "out4")
            self.assertEqual(fourth["property"], [])
            self.assertEqual(len(fourth["all"]), 1)

if __name__ == "__main__":
    unittest.main()
