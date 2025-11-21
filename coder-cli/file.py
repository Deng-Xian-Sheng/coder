from __future__ import annotations

import fnmatch
import mimetypes
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

# 尝试导入 python-magic，用于更精确的 MIME 检测
try:
    import magic as _magic  # type: ignore
except Exception:  # ImportError 或其它异常都视为不可用
    _magic = None


# ---- 公共 API -----------------------------------------------------------------


def get_root_dir() -> str:
    """
    获取“根目录”的绝对路径：
    1. 优先使用 `git rev-parse --show-toplevel` 判断当前目录是否在 Git 仓库中，
       若是则返回该工作区根目录（主仓库或子仓库）。
    2. 若 git 不可用或不在仓库中，则向上查找包含 `.git` 的最高目录作为根目录。
    3. 若仍未找到，则返回当前工作目录。
    """
    cwd = Path(os.getcwd()).resolve()

    # 1. 尝试使用 Git 命令
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            check=False,
        )
        if result.returncode == 0:
            out = result.stdout.strip()
            if out:
                return str(Path(out).resolve())
    except (OSError, subprocess.SubprocessError):
        # git 不存在或调用失败，走文件系统方式
        pass

    # 2. 文件系统方式：向上查找包含 .git 的“最高”目录
    git_root = _find_git_root_by_fs(cwd)
    if git_root is not None:
        return str(git_root)

    # 3. 找不到 git 仓库，则返回当前目录
    return str(cwd)


def scan_file_tree(disabled_image: bool = False) -> List[Dict[str, Any]]:
    """
    扫描根目录下的文件树，返回前端期望的数据结构。

    - disabled_image=True 时，除 type="other" 的文件 disabled=True 外，
      还会对 type="image" 的文件设置 disabled=True。
    - 自动识别 .gitignore / .git/info/exclude / ~/.gitignore_global，尽量模拟 git 的忽略行为。
    - 跟随符号链接，并避免符号链接形成的循环。
    - path 字段为相对根目录的 POSIX 风格路径（使用 '/' 作为分隔符）。
    """
    root_dir = Path(get_root_dir()).resolve()

    # 初始忽略规则：~/.gitignore_global 和 根目录的 .git/info/exclude
    ignore_rules: List[_IgnoreRule] = _build_initial_ignore_rules(root_dir)

    tree: List[Dict[str, Any]] = []

    # ancestors_inodes：当前递归路径上已经访问过的目录 inode 集合，防止符号链接循环
    _scan_dir(
        abs_dir=root_dir,
        rel_dir=Path("."),
        inherited_rules=ignore_rules,
        ancestors_inodes=set(),
        out_list=tree,
        root_dir=root_dir,
        disabled_image=disabled_image,
    )

    return tree


def get_type(path: str) -> str:
    """
    根据给定文件的绝对路径，返回该文件的类型：'text' | 'image' | 'other'。

    规则：
    1. 若文件有扩展名：
       - 使用 `mimetypes.guess_type` 推断 MIME。
       - 若能得到 MIME，则根据 MIME 做类型映射并直接返回。
    2. 若 1 失败（无扩展名或 MIME 为 None），则尝试使用 python-magic 检测 MIME。
    3. 若仍失败，则通过简单的二进制/文本启发式判断：
       - 含有 NUL 字节或大量不可打印字符则视为 'other'（二进制）。
       - 否则视为 'text'。
    """
    p = Path(path)

    # 目录不应传入此函数，如有则抛异常更明确
    if p.is_dir():
        raise IsADirectoryError(f"get_type() expects a file path, got directory: {path!r}")

    # 失效的符号链接，当作 other
    if p.is_symlink():
        try:
            p.stat()
        except OSError:
            return "other"

    # 1. 通过扩展名 + mimetypes
    if p.suffix:
        mime_type, _encoding = mimetypes.guess_type(str(p))
        if mime_type:
            return _mime_to_type(mime_type)

    # 2. 通过 python-magic
    mime_type: Optional[str] = None
    if _magic is not None:
        try:
            mime_type = _magic.from_file(str(p), mime=True)  # type: ignore[arg-type]
        except Exception:
            mime_type = None

    if mime_type:
        return _mime_to_type(mime_type)

    # 3. 启发式判断：二进制 or 文本
    if _looks_binary(p):
        return "other"
    else:
        return "text"


# ---- 内部工具：Git 根目录探测 ---------------------------------------------------


def _find_git_root_by_fs(start: Path) -> Optional[Path]:
    """
    从 start 开始向上查找，返回包含 .git 的“最高”一层目录。
    若未找到则返回 None。
    """
    current = start
    candidate: Optional[Path] = None

    while True:
        git_path = current / ".git"
        if git_path.exists():
            candidate = current
        parent = current.parent
        if parent == current:
            break
        current = parent

    return candidate


# ---- 内部工具：.gitignore 规则 --------------------------------------------------


@dataclass
class _IgnoreRule:
    """表示一条忽略规则（来自 .gitignore / exclude / ~/.gitignore_global）。"""

    pattern: str  # 去除 '!'、去除尾部 '/'、去除前导 '/' 后的模式
    base_dir: Path  # 该规则生效的“基准目录”（相对于根目录）
    negative: bool  # 是否为否定规则（以 '!' 开头）
    dir_only: bool  # 是否仅匹配目录（原始模式以 '/' 结尾）
    anchored: bool  # 是否以 '/' 开头，表示锚定到 base_dir 根

    source: str  # 规则来源文件路径，仅用于调试
    lineno: int  # 行号，仅用于调试

    def matches(self, path_rel_root: Path, is_dir: bool) -> bool:
        """
        判断此规则是否匹配给定路径。

        :param path_rel_root: 相对 git 根目录的路径（Path）
        :param is_dir: 目标是否为目录
        """
        if self.dir_only and not is_dir:
            return False

        # 确保 path 在 base_dir 子树中
        try:
            rel = path_rel_root.relative_to(self.base_dir)
        except ValueError:
            return False

        rel_str = rel.as_posix()

        # 针对空路径（极少见）
        if rel_str == "":
            target_name = ""
        else:
            target_name = rel.name

        # 无锚点且模式中不含 '/'：按 basename 匹配（例如 "venv", "__pycache__"）
        if not self.anchored and "/" not in self.pattern:
            to_match = target_name
        else:
            # 带 '/' 或以 '/' 开头的模式：相对于 base_dir 的完整相对路径匹配
            to_match = rel_str

        return fnmatch.fnmatch(to_match, self.pattern)


def _read_ignore_file(file_path: Path, base_dir: Path) -> List[_IgnoreRule]:
    """
    读取 ignore 文件（.gitignore / exclude / ~/.gitignore_global），
    解析为 _IgnoreRule 列表。
    """
    rules: List[_IgnoreRule] = []

    try:
        with file_path.open("r", encoding="utf-8") as f:
            for lineno, line in enumerate(f, 1):
                # 去掉行尾换行，但保留其它空白，以尽量接近 git 行为
                line = line.rstrip("\n")

                # 空行或注释
                if not line.strip() or line.lstrip().startswith("#"):
                    continue

                pattern = line

                negative = pattern.startswith("!")
                if negative:
                    pattern = pattern[1:]
                    if not pattern:
                        continue  # 只有 '!' 的行无效

                dir_only = pattern.endswith("/")
                if dir_only:
                    pattern = pattern[:-1]
                    if not pattern:
                        continue  # 只有 '/' 的行无效

                # Windows 兼容：把 '\' 视作路径分隔符
                pattern = pattern.replace("\\", "/")

                # 前导 '/' 表示锚定到 base_dir
                anchored = pattern.startswith("/")
                if anchored:
                    pattern = pattern[1:]

                if not pattern:
                    continue

                rule = _IgnoreRule(
                    pattern=pattern,
                    base_dir=base_dir,
                    negative=negative,
                    dir_only=dir_only,
                    anchored=anchored,
                    source=str(file_path),
                    lineno=lineno,
                )
                rules.append(rule)
    except OSError:
        # 文件不存在或不可读，视为无规则
        return []

    return rules


def _build_initial_ignore_rules(root_dir: Path) -> List[_IgnoreRule]:
    """
    构建初始忽略规则：
    1. ~/.gitignore_global
    2. <root>/.git/info/exclude（包括 .git 为文件的情况）
    说明：这些规则优先级低于各级 .gitignore。
    """
    rules: List[_IgnoreRule] = []

    # 1. 全局 ignore
    global_ignore = Path.home() / ".gitignore_global"
    if global_ignore.is_file():
        rules.extend(_read_ignore_file(global_ignore, base_dir=Path(".")))

    # 2. 仓库级 exclude：.git/info/exclude
    git_dir = root_dir / ".git"
    info_exclude: Optional[Path] = None

    if git_dir.is_dir():
        info_exclude = git_dir / "info" / "exclude"
    elif git_dir.is_file():
        # 处理子模块等 .git 为文件的情况：读取 gitdir 指向
        try:
            text = git_dir.read_text(encoding="utf-8")
            gitdir_path: Optional[Path] = None
            for line in text.splitlines():
                line = line.strip()
                if line.startswith("gitdir:"):
                    target = line[len("gitdir:") :].strip()
                    if not target:
                        continue
                    if os.path.isabs(target):
                        gitdir_path = Path(target).resolve()
                    else:
                        gitdir_path = (root_dir / target).resolve()
                    break
            if gitdir_path is not None:
                info_exclude_candidate = gitdir_path / "info" / "exclude"
                if info_exclude_candidate.is_file():
                    info_exclude = info_exclude_candidate
        except OSError:
            info_exclude = None

    if info_exclude and info_exclude.is_file():
        rules.extend(_read_ignore_file(info_exclude, base_dir=Path(".")))

    return rules


def _is_ignored(path_rel_root: Path, is_dir: bool, rules: Sequence[_IgnoreRule]) -> bool:
    """
    根据规则列表判断一个路径是否被忽略。
    规则按顺序应用，最后匹配的规则决定结果（与 git 类似）。
    """
    ignored = False
    for rule in rules:
        if rule.matches(path_rel_root, is_dir):
            ignored = not rule.negative
    return ignored


# ---- 内部工具：目录扫描 --------------------------------------------------------


def _scan_dir(
    abs_dir: Path,
    rel_dir: Path,
    inherited_rules: Sequence[_IgnoreRule],
    ancestors_inodes: Set[Tuple[int, int]],
    out_list: List[Dict[str, Any]],
    root_dir: Path,
    disabled_image: bool,
) -> None:
    """
    深度优先扫描目录，构建文件树节点。
    - abs_dir: 当前目录绝对路径
    - rel_dir: 当前目录相对根目录路径（Path）
    - inherited_rules: 从祖先目录继承的所有 ignore 规则
    - ancestors_inodes: 当前递归路径上所有目录 inode（用于检测符号链接循环）
    """
    try:
        dir_stat = abs_dir.stat()
    except OSError:
        return

    dir_inode = (dir_stat.st_dev, dir_stat.st_ino)
    if dir_inode in ancestors_inodes:
        # 检测到符号链接导致的循环
        return

    # 新的祖先集合（只在当前递归路径有效）
    new_ancestors = set(ancestors_inodes)
    new_ancestors.add(dir_inode)

    # 当前目录的 .gitignore（优先级高于全局和 exclude）
    gitignore_path = abs_dir / ".gitignore"
    if rel_dir == Path("."):
        base_dir = Path(".")
    else:
        base_dir = rel_dir

    local_rules = list(inherited_rules)
    if gitignore_path.is_file():
        local_rules.extend(_read_ignore_file(gitignore_path, base_dir=base_dir))

    # 遍历当前目录
    try:
        entries = list(abs_dir.iterdir())
    except OSError:
        return

    # 稳定输出：按名字排序
    entries.sort(key=lambda p: p.name.lower())

    for entry in entries:
        name = entry.name

        # 跳过 . 和 ..（理论上不会出现在 iterdir 中）
        if name in (".", ".."):
            continue

        # 无论是否 git 仓库，都跳过 .git 目录/文件
        if name == ".git":
            continue

        abs_path = entry
        rel_path = rel_dir / name  # 相对于根目录的 Path

        # 判断是否目录（跟随符号链接）
        is_dir = False
        try:
            is_dir = abs_path.is_dir()
        except OSError:
            is_dir = False

        # 应用 ignore 规则
        if _is_ignored(rel_path, is_dir=is_dir, rules=local_rules):
            continue

        rel_str = rel_path.as_posix()

        if is_dir:
            # 目录节点
            children: List[Dict[str, Any]] = []
            node: Dict[str, Any] = {
                "name": name,
                "type": "folder",
                "path": rel_str,
                "children": children,
            }
            out_list.append(node)

            # 递归子目录（跟随符号链接，避免循环）
            _scan_dir(
                abs_dir=abs_path,
                rel_dir=rel_path,
                inherited_rules=local_rules,
                ancestors_inodes=new_ancestors,
                out_list=children,
                root_dir=root_dir,
                disabled_image=disabled_image,
            )
        else:
            # 普通文件或符号链接（指向文件或失效）
            try:
                # 若是符号链接，则 stat() 会跟随到目标
                abs_path.stat()
                file_type = get_type(str(abs_path))
            except OSError:
                # 失效的符号链接
                file_type = "other"

            leaf: Dict[str, Any] = {
                "name": name,
                "type": file_type,
                "path": rel_str,
            }

            if file_type == "other" or (disabled_image and file_type == "image"):
                leaf["disabled"] = True

            out_list.append(leaf)


# ---- 内部工具：MIME -> 自定义 type 映射 ----------------------------------------


_TEXT_MIME_OVERRIDES = {
    # 一些常见的“虽然是 application/*，但其实是文本”的类型
    "application/json",
    "application/xml",
    "application/xhtml+xml",
    "application/javascript",
    "application/x-javascript",
    "application/x-sh",
    "application/x-shellscript",
    "application/x-yaml",
    "application/x-latex",
    "application/x-httpd-php",
    "application/x-python",
    "application/x-python-code",
    "inode/x-empty",
}


def _mime_to_type(mime: str) -> str:
    """
    把 MIME 类型映射为自定义的 'text' / 'image' / 'other'。
    """
    mime = mime.lower()

    if mime.startswith("image/"):
        return "image"

    if mime.startswith("text/"):
        return "text"

    if mime in _TEXT_MIME_OVERRIDES:
        return "text"

    # 某些 +xml / +json 也视为文本
    if mime.endswith("+xml") or mime.endswith("+json"):
        return "text"

    return "other"


def _looks_binary(path: Path, blocksize: int = 2048) -> bool:
    """
    简单启发式判断文件是否为二进制：
    - 若包含 NUL 字节，认为是二进制。
    - 否则统计不可打印字符比例，超过阈值则认为是二进制。
    """
    try:
        with path.open("rb") as f:
            chunk = f.read(blocksize)
    except OSError:
        # 打不开的文件，保守认为是二进制
        return True

    if not chunk:
        # 空文件视为文本
        return False

    if b"\x00" in chunk:
        return True

    # 统计不可打印字符
    text_bytes = (
        b"\n\r\t\b\f" + bytes(range(32, 127))
    )  # 常见可打印 ASCII 加上若干控制字符
    nontext = 0
    for b in chunk:
        if b not in text_bytes:
            nontext += 1

    # 非文本字符超过 30% 则认为是二进制
    return (nontext / len(chunk)) > 0.30

__all__ = ["get_type", "scan_file_tree", "get_root_dir"]