"""
tests/test_similarity.py - 相似度分析模块单元测试
"""

import os
import tempfile
import unittest
from pathlib import Path
from PIL import Image

from similarity import DuplicateFinder


def make_image(path: str, color=(255, 0, 0), size=(100, 100)):
    """创建测试用图片"""
    img = Image.new('RGB', size, color)
    img.save(path)
    return path


class TestDuplicateFinder(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.finder = DuplicateFinder(threshold=10)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_exact_duplicates_detected(self):
        """完全相同的文件应被检测为精确重复"""
        p1 = os.path.join(self.tmpdir, 'img1.jpg')
        p2 = os.path.join(self.tmpdir, 'img2.jpg')
        make_image(p1, color=(100, 150, 200))
        # 复制相同内容
        import shutil
        shutil.copy2(p1, p2)

        result = self.finder.find_duplicates(self.tmpdir)
        self.assertGreater(len(result['exact']), 0)
        self.assertEqual(result['duplicate_count'], 1)

    def test_no_duplicates_in_unique_images(self):
        """完全不同的图片不应被检测为重复"""
        colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255)]
        for i, color in enumerate(colors):
            make_image(os.path.join(self.tmpdir, f'img{i}.jpg'), color=color)

        result = self.finder.find_duplicates(self.tmpdir)
        # 不同颜色的纯色图可能有相似哈希，但精确重复应为 0
        self.assertEqual(len(result['exact']), 0)

    def test_empty_directory(self):
        """空目录应返回零结果"""
        result = self.finder.find_duplicates(self.tmpdir)
        self.assertEqual(result['total_files'], 0)
        self.assertEqual(result['duplicate_count'], 0)
        self.assertEqual(result['wasted_bytes'], 0)

    def test_result_structure(self):
        """返回结果应包含所有必要字段"""
        make_image(os.path.join(self.tmpdir, 'img.jpg'))
        result = self.finder.find_duplicates(self.tmpdir)

        self.assertIn('exact', result)
        self.assertIn('similar', result)
        self.assertIn('total_files', result)
        self.assertIn('duplicate_count', result)
        self.assertIn('wasted_bytes', result)

    def test_wasted_bytes_calculation(self):
        """可释放空间应大于等于 0"""
        make_image(os.path.join(self.tmpdir, 'img1.jpg'))
        make_image(os.path.join(self.tmpdir, 'img2.jpg'))
        result = self.finder.find_duplicates(self.tmpdir)
        self.assertGreaterEqual(result['wasted_bytes'], 0)


class TestThreshold(unittest.TestCase):
    def test_strict_threshold_fewer_matches(self):
        """更严格的阈值应产生更少的相似匹配"""
        finder_strict = DuplicateFinder(threshold=0)
        finder_loose = DuplicateFinder(threshold=20)

        with tempfile.TemporaryDirectory() as tmpdir:
            for i in range(3):
                make_image(
                    os.path.join(tmpdir, f'img{i}.jpg'),
                    color=(200 + i * 5, 100, 100),
                    size=(50, 50)
                )

            result_strict = finder_strict.find_duplicates(tmpdir)
            result_loose = finder_loose.find_duplicates(tmpdir)

            strict_total = len(result_strict['exact']) + len(result_strict['similar'])
            loose_total = len(result_loose['exact']) + len(result_loose['similar'])
            self.assertLessEqual(strict_total, loose_total)


if __name__ == '__main__':
    unittest.main()
