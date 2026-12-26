"""A bounded walk for a stationary example tree. Run only on a temporary fixture."""
from collections import deque
from dataclasses import dataclass, field
import os
from pathlib import Path
import stat
from tempfile import TemporaryDirectory


@dataclass
class Summary:
    visits: int = 0
    files: int = 0
    size: int = 0
    skipped: int = 0
    skipped_paths: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    limited: bool = False

    @property
    def complete(self):
        return not self.limited and not self.errors


def is_link(info):
    attr = getattr(info, "st_file_attributes", 0)
    return stat.S_ISLNK(info.st_mode) or bool(attr & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def walk(root, limit=32):
    """Count ordinary file entries. Links and Windows reparse points are out of scope."""
    if type(limit) is not int or not 0 <= limit <= 500:
        raise ValueError("limit")
    root = Path(root)
    result = Summary()
    try:
        info = root.lstat()
        if is_link(info) or not stat.S_ISDIR(info.st_mode):
            result.errors.append("root")
            return result
    except OSError as exc:
        result.errors.append(type(exc).__name__)
        return result

    queue = deque([root])
    while queue:
        folder = queue.popleft()
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    # One lookahead distinguishes an exact fit from extra work.
                    if result.visits == limit:
                        result.limited = True
                        return result
                    result.visits += 1
                    try:
                        info = entry.stat(follow_symlinks=False)
                    except OSError as exc:
                        result.errors.append(type(exc).__name__)
                        continue
                    if is_link(info):
                        result.skipped += 1
                        result.skipped_paths.append(Path(entry.path).relative_to(root).as_posix())
                    elif stat.S_ISDIR(info.st_mode):
                        queue.append(entry.path)
                    elif stat.S_ISREG(info.st_mode):
                        result.files += 1
                        result.size += info.st_size
                    else:
                        result.errors.append("unsupported")
        except OSError as exc:
            result.errors.append(type(exc).__name__)
    return result


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        base = Path(temp)
        for letter in "ABCDE":
            (base / (letter + ".txt")).write_bytes(b"demo")
        for maximum in (2, 5):
            report = walk(base, maximum)
            status = "complete / vollstaendig" if report.complete else "partial / unvollstaendig"
            print(f"{maximum} -> {report.files} files / Dateien, {report.size} B, {status}")
