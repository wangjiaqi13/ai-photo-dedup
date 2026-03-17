"""
cleaner.py - 安全删除模块

默认将文件移入系统回收站（可恢复），
而非永久删除。
"""

import json
from datetime import datetime
from pathlib import Path

import send2trash


class SafeCleaner:
    """安全删除器：移入回收站 + 操作日志"""

    def __init__(self, dry_run: bool = False):
        """
        Args:
            dry_run: 预览模式，不执行实际删除
        """
        self.dry_run = dry_run
        self._log: list[dict] = []

    def clean_groups(
        self,
        groups: list[list[Path]],
        keep_strategy: str = 'largest',
    ) -> dict:
        """
        清理重复组，每组保留一个文件
        
        Args:
            groups: 重复文件组列表
            keep_strategy: 保留策略
                - 'largest'  保留最大文件（质量最高）
                - 'newest'   保留最新文件
                - 'oldest'   保留最旧文件
        
        Returns:
            {'deleted': int, 'freed_bytes': int, 'errors': int}
        """
        deleted = 0
        freed_bytes = 0
        errors = 0

        for group in groups:
            keeper = self._select_keeper(group, keep_strategy)
            to_delete = [p for p in group if p != keeper]

            for path in to_delete:
                try:
                    size = path.stat().st_size
                    if not self.dry_run:
                        send2trash.send2trash(str(path))
                    self._log.append({
                        'action': 'trash' if not self.dry_run else 'dry_run',
                        'path': str(path),
                        'kept': str(keeper),
                        'size': size,
                        'timestamp': datetime.now().isoformat(),
                    })
                    deleted += 1
                    freed_bytes += size
                except Exception as e:
                    self._log.append({
                        'action': 'error',
                        'path': str(path),
                        'error': str(e),
                        'timestamp': datetime.now().isoformat(),
                    })
                    errors += 1

        return {'deleted': deleted, 'freed_bytes': freed_bytes, 'errors': errors}

    def save_log(self, output_path: str | Path) -> None:
        """保存操作日志到 JSON 文件"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self._log, f, ensure_ascii=False, indent=2)

    @staticmethod
    def _select_keeper(group: list[Path], strategy: str) -> Path:
        """根据策略选择要保留的文件"""
        if strategy == 'largest':
            return max(group, key=lambda p: p.stat().st_size if p.exists() else 0)
        elif strategy == 'newest':
            return max(group, key=lambda p: p.stat().st_mtime if p.exists() else 0)
        elif strategy == 'oldest':
            return min(group, key=lambda p: p.stat().st_mtime if p.exists() else float('inf'))
        else:
            return group[0]
