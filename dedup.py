"""
dedup.py - AI 智能清理重复照片 主程序

用法：
    python dedup.py --dir ~/Pictures
    python dedup.py --dir ~/Pictures --auto-clean
    python dedup.py --dir ~/Pictures --dry-run --report report.html
"""

import sys
from pathlib import Path

import click

from similarity import DuplicateFinder
from cleaner import SafeCleaner
from reporter import generate_report


def format_bytes(n: int) -> str:
    """格式化字节数为人类可读格式"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


@click.command()
@click.option('--dir', 'directory', required=True,
              help='要扫描的照片目录', type=click.Path(exists=True))
@click.option('--threshold', default=10, show_default=True,
              help='pHash 汉明距离阈值（0-64，越小越严格）')
@click.option('--auto-clean', is_flag=True, default=False,
              help='自动清理重复照片（移入回收站）')
@click.option('--dry-run', is_flag=True, default=False,
              help='预览模式，不执行实际删除')
@click.option('--keep', default='largest', show_default=True,
              type=click.Choice(['largest', 'newest', 'oldest']),
              help='保留策略：largest=最大文件 newest=最新 oldest=最旧')
@click.option('--report', default=None,
              help='生成 HTML 报告到指定路径')
@click.option('--no-recursive', is_flag=True, default=False,
              help='不递归扫描子目录')
def main(directory, threshold, auto_clean, dry_run, keep, report, no_recursive):
    """🖼️  AI 智能清理重复照片 — 释放你的存储空间"""

    click.echo(click.style("\n🖼️  AI 智能重复照片清理工具", fg='cyan', bold=True))
    click.echo(f"📁 扫描目录：{directory}")
    click.echo(f"⚙️  相似阈值：{threshold}  保留策略：{keep}")
    if dry_run:
        click.echo(click.style("👁️  预览模式（不会删除任何文件）", fg='yellow'))
    click.echo()

    # 查找重复
    finder = DuplicateFinder(threshold=threshold)
    result = finder.find_duplicates(directory, recursive=not no_recursive)

    # 打印摘要
    click.echo(f"\n{'='*50}")
    click.echo(f"📊 扫描完成！")
    click.echo(f"   总照片数：{result['total_files']}")
    click.echo(f"   精确重复组：{len(result['exact'])} 组")
    click.echo(f"   相似照片组：{len(result['similar'])} 组")
    click.echo(f"   可删除文件：{result['duplicate_count']} 张")
    click.echo(f"   可释放空间：{format_bytes(result['wasted_bytes'])}")
    click.echo(f"{'='*50}\n")

    if result['duplicate_count'] == 0:
        click.echo(click.style("✅ 没有发现重复照片，你的照片库很整洁！", fg='green'))
        return

    # 生成报告
    if report:
        generate_report(result, report)

    # 清理
    if auto_clean or dry_run:
        cleaner = SafeCleaner(dry_run=dry_run)
        all_groups = result['exact'] + result['similar']
        stats = cleaner.clean_groups(all_groups, keep_strategy=keep)

        if dry_run:
            click.echo(click.style(
                f"👁️  预览：将删除 {stats['deleted']} 张，释放 {format_bytes(stats['freed_bytes'])}",
                fg='yellow'
            ))
        else:
            click.echo(click.style(
                f"✅ 已移入回收站：{stats['deleted']} 张，释放 {format_bytes(stats['freed_bytes'])}",
                fg='green'
            ))
            if stats['errors']:
                click.echo(click.style(f"⚠️  {stats['errors']} 个文件处理失败", fg='red'))

        # 保存操作日志
        log_path = Path(directory) / 'dedup_log.json'
        cleaner.save_log(log_path)
        click.echo(f"📝 操作日志：{log_path}")
    else:
        click.echo("💡 使用 --auto-clean 自动清理，或 --dry-run 预览将要删除的文件")


if __name__ == '__main__':
    main()
