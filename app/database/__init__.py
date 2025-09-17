"""
Database module for Telecom CRM
Provides database schema, connection management, and utility functions
"""

from .connection import DatabaseManager, get_db_manager
from .init_db import DatabaseInitializer

__all__ = ['DatabaseManager', 'get_db_manager', 'DatabaseInitializer']
