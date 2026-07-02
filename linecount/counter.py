'''Core line counting helpers.'''
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator, Optional, Tuple

COMMENT_PREFIXES = {
    '.py': ('#',),
    '.sh': ('#',),
    '.bash': ('#',),
}


@dataclass(frozen=True)
class CountStats:
    code: int = 0
    comment: int = 0
    blank: int = 0

    def __add__(self, other: 'CountStats') -> 'CountStats':
        return CountStats(
            code=self.code + other.code,
            comment=self.comment + other.comment,
            blank=self.blank + other.blank,
        )

    @property
    def total(self) -> int:
        return self.code + self.comment + self.blank


def normalize_extensions(values: Iterable[str]) -> set[str]:
    extensions = set()
    for value in values:
        cleaned = value.strip().lower()
        if not cleaned:
            continue
        if not cleaned.startswith('.'):
            cleaned = '.' + cleaned
        extensions.add(cleaned)
    return extensions


def comment_prefixes(extension: str) -> Tuple[str, ...]:
    return COMMENT_PREFIXES.get(extension.lower(), ())


def count_text(text: str, extension: str) -> CountStats:
    prefixes = comment_prefixes(extension)
    code = comment = blank = 0
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            blank += 1
        elif prefixes and stripped.startswith(prefixes):
            comment += 1
        else:
            code += 1
    return CountStats(code=code, comment=comment, blank=blank)


def count_file(path: Path, extension: Optional[str] = None) -> CountStats:
    suffix = (extension or path.suffix).lower()
    text = path.read_text(encoding='utf-8', errors='replace')
    return count_text(text, suffix)


def iter_source_files(root: Path, extensions: set[str]) -> Iterator[Path]:
    if root.is_file():
        if root.suffix.lower() in extensions:
            yield root
        return
    for path in sorted(root.rglob('*')):
        if not path.is_file():
            continue
        if any(part.startswith('.') for part in path.relative_to(root).parts):
            continue
        if path.suffix.lower() in extensions:
            yield path
