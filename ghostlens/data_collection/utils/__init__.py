#!/usr/bin/env python3
# -*- coding: utf-8 -*-


from .path_manager import PathManager
from .logger import setup_logger
from .config_manager import ConfigManager
from .config_loader import ConfigLoader

__all__ = [
    'PathManager', 
    'setup_logger', 
    'ConfigManager',
    'ConfigLoader',
    'ExcelReader'
]


def __getattr__(name):
    """Avoid importing optional spreadsheet dependencies on unrelated paths."""
    if name == "ExcelReader":
        from .excel_reader import ExcelReader

        return ExcelReader
    raise AttributeError(name)
