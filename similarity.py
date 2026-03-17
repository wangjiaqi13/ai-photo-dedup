"""
similarity.py - AI 相似度分析模块

使用感知哈希进行相似度分组，
支持可配置的汉明距离阈值。
"""

from pathlib import Path
from collections import defaultdict
from tqdm import tqdm

from hasher import md5_hash, perceptual_hash, hamming_distance, scan_images


class DuplicateFinder:
    """
    重复照片查找器
    
    两阶段检测：
    1. MD5 精确匹配（完全相同的文件）
    2. pHash 相似匹配（视觉相似的图片）
    """

    def __init__(self, threshold: int = 10):
        """
        Args:
            threshold: pHash 汉明距离阈值，越小越严格
                       0  = 完全相同（像素级）
                       ≤5 = 非常相似（轻微压缩/缩放）
                       ≤10 = 相似（不同尺寸/轻微编辑）
        """
        self.threshold = threshold
        self._exact_groups: list[list[Path]] = []
        self._similar_groups: list[list[Path]] = []

    def find_duplicates(self, directory: str | Path, recursive: bool = True) -> dict:
        """
        扫描目录并查找重复/相似照片
        
        Returns:
            {
                'exact': [[path1, path2, ...], ...],   # 完全相同
                'similar': [[path1, path2, ...], ...], # 视觉相似
                'total_files': int,
                'duplicate_count': int,
                'wasted_bytes': int,
            }
        """
        images = scan_images(directory, recursive)
        print(f"📷 发现 {len(images)} 张照片，开始分析...")

        # 阶段 1：MD5 精确去重
        md5_map: dict[str, list[Path]] = defaultdict(list)
        print("\n🔍 阶段 1/2：精确哈希匹配...")
        for img in tqdm(images, desc="计算 MD5"):
            try:
                h = md5_hash(img)
                md5_map[h].append(img)
            except (OSError, PermissionError):
                pass

        exact_groups = [paths for paths in md5_map.values() if len(paths) > 1]
        exact_files = {p for group in exact_groups for p in group[1:]}  # 保留每组第一个

        # 阶段 2：pHash 相似去重（排除已精确匹配的）
        remaining = [img for img in images if img not in exact_files]
        phash_map: list[tuple[Path, object]] = []

        print("\n🧠 阶段 2/2：感知哈希相似度分析...")
        for img in tqdm(remaining, desc="计算 pHash"):
            h = perceptual_hash(img)
            if h is not None:
                phash_map.append((img, h))

        similar_groups = self._cluster_by_phash(phash_map)

        # 统计
        wasted = self._calc_wasted_bytes(exact_groups, similar_groups)

        self._exact_groups = exact_groups
        self._similar_groups = similar_groups

        return {
            'exact': exact_groups,
            'similar': similar_groups,
            'total_files': len(images),
            'duplicate_count': sum(len(g) - 1 for g in exact_groups + similar_groups),
            'wasted_bytes': wasted,
        }

    def _cluster_by_phash(
        self, phash_list: list[tuple[Path, object]]
    ) -> list[list[Path]]:
        """将图片按感知哈希聚类"""
        visited = set()
        groups = []

        for i, (path_i, hash_i) in enumerate(phash_list):
            if i in visited:
                continue
            group = [path_i]
            for j, (path_j, hash_j) in enumerate(phash_list):
                if j <= i or j in visited:
                    continue
                if hamming_distance(hash_i, hash_j) <= self.threshold:
                    group.append(path_j)
                    visited.add(j)
            if len(group) > 1:
                visited.add(i)
                groups.append(group)

        return groups

    @staticmethod
    def _calc_wasted_bytes(
        exact_groups: list[list[Path]],
        similar_groups: list[list[Path]],
    ) -> int:
        """估算可释放的存储空间（字节）"""
        total = 0
        for group in exact_groups + similar_groups:
            # 保留最大的文件，删除其余
            sizes = []
            for p in group:
                try:
                    sizes.append(p.stat().st_size)
                except OSError:
                    sizes.append(0)
            if sizes:
                total += sum(sizes) - max(sizes)
        return total
