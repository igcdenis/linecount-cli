'''Line counting package for the linecount CLI.'''
from .counter import CountStats, count_file, count_text, iter_source_files

__all__ = [
    'CountStats',
    'count_file',
    'count_text',
    'iter_source_files',
]
