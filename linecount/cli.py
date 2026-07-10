'''Command line entry point for linecount.'''
import argparse
import json
import sys
from pathlib import Path
from typing import Optional, Sequence

from .counter import CountStats, count_file, iter_source_files, normalize_extensions


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='linecount',
        description='Count code, comment, and blank lines for selected extensions.',
    )
    parser.add_argument('path', nargs='?', default='.', help='file or directory to scan')
    parser.add_argument(
        '--ext',
        default='py,sh',
        help='comma separated extensions (default: py,sh)',
    )
    parser.add_argument('--json', action='store_true', help='print machine readable JSON')
    return parser


def parse_extensions(raw: str) -> set[str]:
    extensions = normalize_extensions(raw.split(','))
    if not extensions:
        raise ValueError('at least one extension is required')
    return extensions


def collect(path: Path, extensions: set[str]) -> dict[Path, CountStats]:
    results = {}
    for file_path in iter_source_files(path, extensions):
        results[file_path] = count_file(file_path)
    return results


def total_stats(results: dict[Path, CountStats]) -> CountStats:
    total = CountStats()
    for stats in results.values():
        total = total + stats
    return total


def print_table(results: dict[Path, CountStats], total: CountStats) -> None:
    header = 'file'.ljust(36) + 'code'.rjust(7) + 'comment'.rjust(9) + 'blank'.rjust(7)
    print(header)
    for path, stats in results.items():
        row = str(path).ljust(36) + str(stats.code).rjust(7) + str(stats.comment).rjust(9) + str(stats.blank).rjust(7)
        print(row)
    print('-' * 60)
    total_row = 'total'.ljust(36) + str(total.code).rjust(7) + str(total.comment).rjust(9) + str(total.blank).rjust(7)
    print(total_row)


def print_json(results: dict[Path, CountStats], total: CountStats) -> None:
    payload = {
        'files': [
            {
                'path': str(path),
                'code': stats.code,
                'comment': stats.comment,
                'blank': stats.blank,
            }
            for path, stats in results.items()
        ],
        'total': {
            'code': total.code,
            'comment': total.comment,
            'blank': total.blank,
        },
    }
    print(json.dumps(payload, indent=2))


def run(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        extensions = parse_extensions(args.ext)
    except ValueError as exc:
        parser.error(str(exc))
        return 2
    root = Path(args.path)
    if not root.exists():
        print(f'linecount: path not found: {root}', file=sys.stderr)
        return 2
    results = collect(root, extensions)
    if not results:
        missing = ', '.join(sorted(extensions))
        print('linecount: no files matched ' + missing, file=sys.stderr)
        return 1
    total = total_stats(results)
    if args.json:
        print_json(results, total)
    else:
        print_table(results, total)
    return 0


def main() -> None:
    raise SystemExit(run(sys.argv[1:]))


if __name__ == '__main__':
    main()
