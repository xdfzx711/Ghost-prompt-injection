#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""GhostLens data collection interfaces."""

__version__ = "2.0.0"
__all__ = ['DataCollectionManager']


def __getattr__(name):
    """Load the interactive manager only when explicitly requested."""
    if name == "DataCollectionManager":
        from .collect_data import DataCollectionManager

        return DataCollectionManager
    raise AttributeError(name)



