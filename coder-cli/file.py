"""
file.py

提供三个对外函数：

- get_root_dir() -> str
    返回当前命令行所在目录所属的“顶级” Git 仓库根目录，如果不在 Git 仓库中，则返回当前目录。

- scan_file_tree() -> list[dict]
    从 get_root_dir() 开始扫描文件树，返回类似前端 mockFileTree 的数据结构。

- get_type(path: str) -> str
    判断文件类型，返回 'text' / 'image' / 'other' 三种之一。

实现说明概要：
- Git 根目录检测：向上查找包含 .git (目录或文件) 的最顶层目录。
- 忽略规则：
    * 支持 ~/.gitignore_global
    * 支持 <repo>/.git/info/exclude
    * 支持任意层级的 .gitignore
    * 规则顺序 & 优先级尽可能接近 Git：
        - 全局忽略 -> info/exclude -> 各级 .gitignore（从高到低目录层级）
        - 后出现规则可以用 '!' 否决之前的规则
    * 隐藏文件（.xxx）默认包含
    * 始终排除 .git 目录（无论主仓还是子仓）
- 符号链接：
    * 跟随符号链接（使用 stat(follow_symlinks=True)）
    * 用 (st_dev, st_ino) 记录已访问 inode，防止目录循环
    * 失效的符号链接视为普通文件并归类为 'other'
- 类型判断：
    * 若有扩展名，优先用 mimetypes.guess_type
    * 若未识别或无扩展名，使用 python-magic（magic.from_file(..., mime=True)）
    * 若 magic 不可用或失败，则用简单的 UTF-8 可读性检测判断 text / other
"""

from __future__ import annotations

import os
import stat
import mimetypes
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

try:
    import magic  # type: ignore
except ImportError:  # python-magic 可能不存在，后续会做降级处理
    magic = None


# ============================================================
# 对外函数
# ============================================================


def get_root_dir() -> str:
    """
    返回当前命令行所在目录所属的“顶级” Git 仓库根目录（最外层），
    如果当前目录不在任何 Git 仓库内，则返回当前目录的绝对路径。
    """
    cwd = os.path.abspath(os.getcwd())
    git_root = _find_topmost_git_root(cwd)
    return git_root if git_root is not None else cwd


def scan_file_tree() -> List[Dict[str, Any]]:
    """
    从 get_root_dir() 开始扫描文件树，返回类似：

    [
        {
            "name": "src",
            "type": "folder",
            "path": "src",
            "children": [...]
        },
        {
            "name": "package.json",
            "type": "text",
            "path": "package.json"
        },
        ...
    ]

    - path 为相对于根目录的 POSIX 风格路径（用 '/' 分隔）
    - 对于不可识别 / 二进制文件，type = "other" 且附带 "disabled": True
    - .git 目录始终被排除
    - 符号链接被跟随，使用 inode 集避免循环
    - .gitignore / .git/info/exclude / ~/.gitignore_global 按 Git 规则尽量处理
    """
    root_dir = os.path.abspath(get_root_dir())

    # 初始化忽略规则
    ignore_patterns: List[_IgnorePattern] = []
    _init_ignore_patterns(root_dir, ignore_patterns)

    # 记录已访问的目录 inode，防止符号链接导致的循环
    visited_inodes: Set[Tuple[int, int]] = set()
    try:
        st_root = os.stat(root_dir)
        visited_inodes.add((st_root.st_dev, st_root.st_ino))
    except OSError:
        # 根目录不可访问时，返回空
        return []

    return _scan_directory(
        abs_dir=root_dir,
        rel_dir="",
        root_dir=root_dir,
        ignore_patterns=ignore_patterns,
        visited_inodes=visited_inodes,
    )


def get_type(path: str) -> str:
    """
    根据文件路径判断类型，返回:
        - 'image'
        - 'text'
        - 'other'

    逻辑：
    1. 若路径包含扩展名：
        - 使用 mimetypes.guess_type(path)
        - 若能得到 MIME，则根据 MIME 映射为 image/text/other
    2. 否则（或上述失败）：
        - 使用 python-magic (magic.from_file(path, mime=True))
        - 若得到 MIME，同样进行映射
    3. 若 python-magic 不可用或失败：
        - 尝试读取前 2048 字节并按 UTF-8 解码，成功视为 'text'，否则 'other'
    """
    mime_type: Optional[str] = None

    # 1. 根据扩展名使用 mimetypes
    _, ext = os.path.splitext(path)
    if ext:
        try:
            mime_type, _encoding = mimetypes.guess_type(path)
        except Exception:
            mime_type = None

    if mime_type:
        return _mime_to_simple_type(mime_type)

    # 2. 使用 python-magic
    if magic is not None:
        try:
            mime_type = magic.from_file(path, mime=True)  # type: ignore[arg-type]
        except Exception:
            mime_type = None
        if mime_type:
            return _mime_to_simple_type(mime_type)

    # 3. 回退：尝试判断是否为 UTF-8 文本
    try:
        with open(path, "rb") as f:
            chunk = f.read(2048)
        # 空文件当作文本
        if not chunk:
            return "text"
        chunk.decode("utf-8")
        return "text"
    except Exception:
        return "other"


# ============================================================
# Git 根目录 & .git 相关
# ============================================================


def _find_topmost_git_root(start_path: str) -> Optional[str]:
    """
    从 start_path 向上搜索，找到最外层（距离文件系统根最近的）包含 .git 的目录。
    若未找到，返回 None。
    """
    path = os.path.abspath(start_path)
    topmost: Optional[str] = None

    while True:
        git_entry = os.path.join(path, ".git")
        if os.path.isdir(git_entry) or os.path.isfile(git_entry):
            topmost = path

        parent = os.path.dirname(path)
        if parent == path:  # 到达文件系统根
            break
        path = parent

    return topmost


def _find_git_dir(repo_root: str) -> Optional[str]:
    """
    给定仓库工作区根目录，返回实际的 .git 目录路径。
    支持:
    - .git 为目录
    - .git 为文件，文件内容形如 "gitdir: <path>"（子模块等）
    """
    git_path = os.path.join(repo_root, ".git")
    if os.path.isdir(git_path):
        return git_path

    if os.path.isfile(git_path):
        try:
            with open(git_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
        except OSError:
            return None

        if content.startswith("gitdir:"):
            gitdir = content[7:].strip()
            if not os.path.isabs(gitdir):
                gitdir = os.path.normpath(os.path.join(repo_root, gitdir))
            if os.path.isdir(gitdir):
                return gitdir

    return None


# ============================================================
# 忽略规则实现（尽量模拟 Git）
# ============================================================


@dataclass
class _IgnorePattern:
    pattern: str          # 归一化后、基于仓库根目录的模式（POSIX）
    regex: re.Pattern     # 用于匹配仓库根目录相对路径
    negation: bool        # 该规则是否为取反（以 '!' 开头）
    dir_only: bool        # 是否仅匹配目录（原始模式以 '/' 结尾）


def _init_ignore_patterns(root_dir: str, patterns: List[_IgnorePattern]) -> None:
    """
    初始化忽略规则列表：
    - ~/.gitignore_global
    - <root>/.git/info/exclude（若 root 是 Git 仓库）
    - 各级 .gitignore 会在递归扫描目录时再加载
    """
    # 1. 全局忽略 ~/.gitignore_global
    global_ignore = os.path.join(os.path.expanduser("~"), ".gitignore_global")
    if os.path.isfile(global_ignore):
        _load_ignore_file(
            file_path=global_ignore,
            root_dir=root_dir,
            base_dir_rel="",
            patterns=patterns,
        )

    # 2. 仓库 info/exclude
    git_dir = _find_git_dir(root_dir)
    if git_dir:
        info_exclude = os.path.join(git_dir, "info", "exclude")
        if os.path.isfile(info_exclude):
            _load_ignore_file(
                file_path=info_exclude,
                root_dir=root_dir,
                base_dir_rel="",
                patterns=patterns,
            )


def _load_ignore_file(
    file_path: str,
    root_dir: str,
    base_dir_rel: Optional[str],
    patterns: List[_IgnorePattern],
) -> None:
    """
    读取 .gitignore / info/exclude / 全局忽略文件，并追加规则到 patterns。

    - file_path: 忽略文件的绝对路径
    - root_dir:  仓库根目录绝对路径
    - base_dir_rel:
        * None:     表示 file_path 所在目录在根目录下，使用其真正相对路径
        * "":       表示模式相对于仓库根目录（info/exclude 或全局忽略）
        * 其他字符串: 表示显式指定相对于根目录的目录（很少用）
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except (OSError, UnicodeDecodeError):
        return

    # 计算该忽略文件所在目录相对于根目录的路径
    if base_dir_rel is not None:
        rel_dir = base_dir_rel
    else:
        dir_path = os.path.dirname(file_path)
        rel_dir = os.path.relpath(dir_path, root_dir)
        if rel_dir == ".":
            rel_dir = ""
    rel_dir = _to_posix(rel_dir)

    for raw_line in lines:
        line = raw_line.rstrip("\n\r")
        if not line:
            continue

        stripped = line.lstrip()
        if not stripped:
            continue
        # 注释行（首个非空白字符为 #）
        if stripped.startswith("#"):
            continue

        negation = False
        # 只在行首为 '!' 时视为取反
        if line[0] == "!":
            negation = True
            line = line[1:]
        line = line.strip()
        if not line:
            continue

        dir_only = line.endswith("/")
        if dir_only:
            line = line[:-1]
            if not line:
                continue

        # 归一化 pattern（使其基于 root_dir 的相对路径）
        normalized = _normalize_ignore_pattern(line, rel_dir)
        regex = _pattern_to_regex(normalized)

        patterns.append(
            _IgnorePattern(
                pattern=normalized,
                regex=regex,
                negation=negation,
                dir_only=dir_only,
            )
        )


def _normalize_ignore_pattern(pat: str, rel_dir: str) -> str:
    """
    将 .gitignore 中的 pattern 转换为基于仓库根目录的 POSIX 路径 pattern。

    简化实现（尽量接近 Git 的行为）：
    - rel_dir 为 .gitignore 所在目录相对 root 的路径（POSIX）
    - 规则：
        * 若 pattern 以 '/' 开头：只在该 .gitignore 所在目录下匹配
            - 例如 path='src', .gitignore 在 src；pattern='/build' =>
              最终 pattern='src/build'
        * 若 pattern 不以 '/' 开头 且包含 '/'：
            - 以 .gitignore 所在目录为根，相对匹配
            - 例如 .gitignore 在 src；pattern='build/*.o' =>
              最终 pattern='src/build/*.o'
        * 若 pattern 不含 '/'：
            - 在该目录及其子目录下的任意层级匹配同名文件/目录
            - 例如 .gitignore 在 src；pattern='node_modules' =>
              最终 pattern='src/**/node_modules'
    """
    pat = _to_posix(pat)
    base = _to_posix(rel_dir) if rel_dir else ""

    if pat.startswith("/"):
        # anchored to .gitignore directory
        pat = pat[1:]
        if base:
            normalized = f"{base}/{pat}"
        else:
            normalized = pat
    else:
        if "/" in pat:
            # 相对 .gitignore 所在目录
            if base:
                normalized = f"{base}/{pat}"
            else:
                normalized = pat
        else:
            # 无 '/'，在目录树中任意层级匹配该名字
            if base:
                normalized = f"{base}/**/{pat}"
            else:
                normalized = f"**/{pat}"

    return normalized


def _pattern_to_regex(pat: str) -> re.Pattern:
    """
    将带有 *, ?, ** 的简单 Git-style glob 转换为正则。
    - '*'  -> 匹配除 '/' 之外的任意字符（0+）
    - '?'  -> 匹配除 '/' 之外的任意单字符
    - '**' -> 匹配任意多级目录（包括 '/'）
    """
    # 我们只在 POSIX 路径上匹配
    pat = _to_posix(pat)

    i = 0
    n = len(pat)
    res = ""

    while i < n:
        c = pat[i]
        if c == "*":
            if i + 1 < n and pat[i + 1] == "*":
                # '**'
                res += ".*"
                i += 2
            else:
                # '*'
                res += "[^/]*"
                i += 1
        elif c == "?":
            res += "[^/]"
            i += 1
        else:
            if c in ".^$+{}[]|()":
                res += "\\" + c
            else:
                res += c
            i += 1

    return re.compile(r"^" + res + r"$")


def _is_ignored(
    rel_path_posix: str,
    is_dir: bool,
    patterns: Sequence[_IgnorePattern],
) -> bool:
    """
    根据所有已加载的忽略规则判断路径是否被忽略。
    - rel_path_posix: 相对于 root 的 POSIX 风格路径
    - is_dir: 是否为目录
    - patterns: 所有规则按顺序存储，后出现规则可覆盖前者
    """
    ignored: Optional[bool] = None

    for p in patterns:
        if p.dir_only and not is_dir:
            continue
        if p.regex.match(rel_path_posix):
            ignored = not p.negation

    return bool(ignored)


# ============================================================
# 目录扫描逻辑
# ============================================================


def _scan_directory(
    abs_dir: str,
    rel_dir: str,
    root_dir: str,
    ignore_patterns: List[_IgnorePattern],
    visited_inodes: Set[Tuple[int, int]],
) -> List[Dict[str, Any]]:
    """
    深度优先扫描 abs_dir 对应目录，生成该目录下节点列表。
    - abs_dir: 当前目录绝对路径
    - rel_dir: 当前目录相对 root_dir 的 POSIX 路径（根目录为空字符串）
    """
    entries: List[Dict[str, Any]] = []

    # 在进入该目录时立即读取该目录下的 .gitignore（即使 .gitignore 可能自身被忽略）
    gitignore_path = os.path.join(abs_dir, ".gitignore")
    if os.path.isfile(gitignore_path):
        _load_ignore_file(
            file_path=gitignore_path,
            root_dir=root_dir,
            base_dir_rel=None,
            patterns=ignore_patterns,
        )

    try:
        with os.scandir(abs_dir) as it:
            dir_entries = sorted(it, key=lambda e: e.name.lower())
    except OSError:
        return entries

    for entry in dir_entries:
        name = entry.name

        # 排除 .git 目录（包括主仓、子仓等）
        try:
            is_dot_git_dir = name == ".git" and entry.is_dir(follow_symlinks=False)
        except OSError:
            is_dot_git_dir = False
        if is_dot_git_dir:
            continue

        abs_path = entry.path
        rel_path = f"{rel_dir}/{name}" if rel_dir else name
        rel_path_posix = _to_posix(rel_path)

        # 跟随符号链接获取真实类型；失效链接会抛异常
        try:
            st = entry.stat(follow_symlinks=True)
            is_dir = stat.S_ISDIR(st.st_mode)
        except FileNotFoundError:
            st = None
            is_dir = False

        # 目录循环检测：仅对目录记录 inode
        if st is not None and is_dir:
            inode_key = (st.st_dev, st.st_ino)
            if inode_key in visited_inodes:
                # 已访问过的目录（通过符号链接）不再进入，防止循环
                continue
            visited_inodes.add(inode_key)

        # 判断是否被忽略
        if _is_ignored(rel_path_posix, is_dir=is_dir, patterns=ignore_patterns):
            continue

        if is_dir:
            # 递归扫描子目录
            children = _scan_directory(
                abs_dir=abs_path,
                rel_dir=rel_path_posix,
                root_dir=root_dir,
                ignore_patterns=ignore_patterns,
                visited_inodes=visited_inodes,
            )
            node: Dict[str, Any] = {
                "name": name,
                "type": "folder",
                "path": rel_path_posix,
                "children": children,
            }
            entries.append(node)
        else:
            # 普通文件或失效符号链接
            ftype = get_type(abs_path)
            node = {
                "name": name,
                "type": ftype,
                "path": rel_path_posix,
            }
            # 对于无法以文本方式打开的二进制等，标记 disabled 以便前端禁用
            if ftype == "other":
                node["disabled"] = True
            entries.append(node)

    return entries


# ============================================================
# 辅助函数：MIME -> 简单类型，路径工具
# ============================================================


def _mime_to_simple_type(mime_type: str) -> str:
    """
    将 MIME 类型映射为简化后的 'image' / 'text' / 'other'。
    一些 application/*（如 json / xml / javascript 等）也视为文本。
    """
    if not mime_type:
        return "other"

    mime_type = mime_type.lower()

    if mime_type.startswith("image/"):
        return "image"

    if mime_type.startswith("text/"):
        return "text"

    if mime_type.startswith("application/"):
        subtype = mime_type.split("/", 1)[1]

        # 常见文本型 application 子类型
        if subtype in {
            "json",
            "xml",
            "javascript",
            "x-javascript",
            "x-sh",
            "x-shellscript",
            "x-www-form-urlencoded",
            "x-yaml",
            "yaml",
        }:
            return "text"

        if subtype.endswith("+json") or subtype.endswith("+xml"):
            return "text"

    return "other"


def _to_posix(path: str) -> str:
    """将路径中的分隔符统一转换为 POSIX 风格 '/'。"""
    return path.replace(os.sep, "/") if os.sep != "/" else path


__all__ = ["get_root_dir", "scan_file_tree", "get_type"]