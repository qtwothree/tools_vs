# -*- coding: utf-8 -*-
"""
从文件夹 a 中删除与文件夹 b 同名的文件。

用法：
    直接运行后按提示输入路径，或使用命令行参数：
    python same_file_del.py <文件夹a> <文件夹b>

说明：
    - 默认递归搜索 a 中所有子文件夹；与 b 中任意文件同名（不含扩展名）即视为匹配。
    - 匹配比较不区分大小写（Windows 文件系统特性）。
    - 删除前会显示待删除的文件数量，并由用户确认是否执行。
    - 删除操作不可恢复，请谨慎使用。
"""

import sys
from pathlib import Path


def collect_stems(folder: Path, recursive: bool = True) -> dict:
    """收集文件夹中所有文件名的主干（不含最后扩展名）-> 文件路径列表 的映射（主干小写作为键）。"""
    pattern = "**/*" if recursive else "*"
    files = {}
    for p in folder.glob(pattern):
        if p.is_file():
            files.setdefault(p.stem.lower(), []).append(p)
    return files


def confirm_execution(action: str, count: int) -> bool:
    """显示待处理文件数量并询问用户是否执行操作。"""
    try:
        answer = input(
            f"共找到 {count} 个文件需要{action}，是否执行？输入 y 确认，其他任意键取消: "
        ).strip().lower()
    except EOFError:
        return False
    return answer in ("y", "yes")


def delete_same_name_files(dir_a: Path, dir_b: Path) -> None:
    if not dir_a.is_dir():
        raise NotADirectoryError(f"文件夹 a 不存在: {dir_a}")
    if not dir_b.is_dir():
        raise NotADirectoryError(f"文件夹 b 不存在: {dir_b}")

    names_in_b = set(collect_stems(dir_b).keys())
    files_in_a = collect_stems(dir_a)

    targets = [
        src
        for name, paths in files_in_a.items()
        if name in names_in_b
        for src in paths
    ]

    print("-" * 50)
    if not targets:
        print("没有需要删除的文件。")
        return
    if not confirm_execution("删除", len(targets)):
        print("已取消，未删除任何文件。")
        return

    deleted = 0
    for src in targets:
        src.unlink()
        print(f"已删除: {src}")
        deleted += 1

    # 统计 b 中有但 a 中没有的文件名
    missing = names_in_b - set(files_in_a.keys())
    skipped = len(missing)

    print("-" * 50)
    print(f"完成！共从 {dir_a} 删除 {deleted} 个文件。")
    if skipped:
        print(f"有 {skipped} 个文件名在 a 中未找到（已跳过）。")


def main():
    if len(sys.argv) >= 3:
        dir_a = Path(sys.argv[1])
        dir_b = Path(sys.argv[2])
    else:
        dir_a = Path(input("请输入文件夹 a 的路径: ").strip().strip('"'))
        dir_b = Path(input("请输入文件夹 b 的路径: ").strip().strip('"'))

    delete_same_name_files(dir_a, dir_b)


if __name__ == "__main__":
    main()
