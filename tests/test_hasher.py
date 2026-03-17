"""
tests/test_hasher.py - 哈希模块单元测试
"""

import os
import tempfile
import unittest
from pathlib import Path
from PIL import Image

from hasher import md5_hash, perceptual_hash, hamming_distance, is_image, scan_images


class TestMd5Hash(unittest.TestCase):
    def test_same_content_same_hash(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix='.bin') as f:
            f.write(b'hello world')
            path1 = f.name
        with tempfile.NamedTemporaryFile(delete=False, suffix='.bin') as f:
            f.write(b'hello world')
            path2 = f.name
        try:
            self.assertEqual(md5_hash(path1), md5_hash(path2))
        finally:
            os.unlink(path1)
            os.unlink(path2)

    def test_different_content_different_hash(self):
        with tempfile.NamedTemporaryFile(delete=False, suffix='.bin') as f:
            f.write(b'hello')
            path1 = f.name
        with tempfile.NamedTemporaryFile(delete=False, suffix='.bin') as f:
            f.write(b'world')
            path2 = f.name
        try:
            self.assertNotEqual(md5_hash(path1), md5_hash(path2))
        finally:
            os.unlink(path1)
            os.unlink(path2)


class TestPerceptualHash(unittest.TestCase):
    def _make_image(self, color=(255, 0, 0), size=(100, 100)) -> str:
        img = Image.new('RGB', size, color)
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as f:
            img.save(f.name)
            return f.name

    def test_same_image_zero_distance(self):
        path = self._make_image()
        try:
            h1 = perceptual_hash(path)
            h2 = perceptual_hash(path)
            self.assertEqual(hamming_distance(h1, h2), 0)
        finally:
            os.unlink(path)

    def test_different_images_nonzero_distance(self):
        path1 = self._make_image(color=(255, 0, 0))
        path2 = self._make_image(color=(0, 0, 255))
        try:
            h1 = perceptual_hash(path1)
            h2 = perceptual_hash(path2)
            self.assertGreater(hamming_distance(h1, h2), 0)
        finally:
            os.unlink(path1)
            os.unlink(path2)


class TestIsImage(unittest.TestCase):
    def test_jpg_is_image(self):
        self.assertTrue(is_image('photo.jpg'))
        self.assertTrue(is_image('photo.JPG'))

    def test_png_is_image(self):
        self.assertTrue(is_image('photo.png'))

    def test_txt_not_image(self):
        self.assertFalse(is_image('document.txt'))

    def test_pdf_not_image(self):
        self.assertFalse(is_image('file.pdf'))


class TestScanImages(unittest.TestCase):
    def test_scan_finds_images(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            # 创建测试图片
            for name in ['a.jpg', 'b.png', 'c.txt']:
                path = Path(tmpdir) / name
                if name.endswith(('.jpg', '.png')):
                    Image.new('RGB', (10, 10)).save(str(path))
                else:
                    path.write_text('not an image')

            images = scan_images(tmpdir, recursive=False)
            names = {p.name for p in images}
            self.assertIn('a.jpg', names)
            self.assertIn('b.png', names)
            self.assertNotIn('c.txt', names)


if __name__ == '__main__':
    unittest.main()
