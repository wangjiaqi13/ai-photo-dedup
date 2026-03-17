"""
hasher.py - 照片哈希计算模块

支持：
- MD5 精确哈希（完全相同文件）
- pHash 感知哈希（视觉相似图片）
"""

import hashlib
from pathlib import Path
from PIL import Image
import imagehash


SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.tif'}


def md5_hash(filepath: str | Path) -> str:
    """计算文件 MD5 哈希值"""
    h = hashlib.md5()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()


def perceptual_hash(filepath: str | Path) -> imagehash.ImageHash | None:
    """
    计算图片感知哈希（pHash）
    
    感知哈希对图片的缩放、轻微色彩调整不敏感，
    适合识别"视觉上相同"的图片。
    
    Returns:
        ImageHash 对象，或 None（无法读取时）
    """
    try:
        with Image.open(filepath) as img:
            return imagehash.phash(img)
    except Exception:
        return None


def average_hash(filepath: str | Path) -> imagehash.ImageHash | None:
    """计算平均哈希（aHash），速度更快但精度略低"""
    try:
        with Image.open(filepath) as img:
            return imagehash.average_hash(img)
    except Exception:
        return None


def hamming_distance(hash1: imagehash.ImageHash, hash2: imagehash.ImageHash) -> int:
    """计算两个感知哈希的汉明距离（越小越相似，0 表示完全相同）"""
    return hash1 - hash2


def is_image(filepath: str | Path) -> bool:
    """判断文件是否为支持的图片格式"""
    return Path(filepath).suffix.lower() in SUPPORTED_EXTENSIONS


def scan_images(directory: str | Path, recursive: bool = True) -> list[Path]:
    """
    扫描目录中的所有图片文件
    
    Args:
        directory: 要扫描的目录
        recursive: 是否递归扫描子目录
    
    Returns:
        图片文件路径列表
    """
    directory = Path(directory)
    pattern = '**/*' if recursive else '*'
    
    images = []
    for ext in SUPPORTED_EXTENSIONS:
        images.extend(directory.glob(f'{pattern}{ext}'))
        images.extend(directory.glob(f'{pattern}{ext.upper()}'))
    
    return sorted(set(images))
