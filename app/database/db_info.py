#!/usr/bin/env python3
"""
Database Information Script
Displays database statistics and information
"""

import sqlite3
import os
from datetime import datetime

def get_database_info():
    """Get comprehensive database information"""
    db_path = "telecom_crm.db"
    
    if not os.path.exists(db_path):
        print(f"Database file not found: {db_path}")
        return
    
    # Get file size
    file_size = os.path.getsize(db_path)
    file_size_mb = file_size / (1024 * 1024)
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("=== Telecom CRM Database Information ===\n")
    
    # Database file info
    print(f"Database File: {db_path}")
    print(f"File Size: {file_size_mb:.2f} MB")
    print(f"Created: {datetime.fromtimestamp(os.path.getctime(db_path))}")
    print(f"Last Modified: {datetime.fromtimestamp(os.path.getmtime(db_path))}")
    
    print("\n=== Database Schema ===\n")
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = cursor.fetchall()
    
    print(f"Total Tables: {len(tables)}")
    print("\nTable List:")
    for i, table in enumerate(tables, 1):
        table_name = table[0]
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"  {i:2d}. {table_name:<30} - {count:>5} records")
    
    print("\n=== Sample Data Summary ===\n")
    
    # Key statistics
    stats = [
        ("customers", "Total Customers"),
        ("accounts", "Total Accounts"),
        ("services", "Total Services"),
        ("agents", "Total Agents"),
        ("support_tickets", "Total Support Tickets"),
        ("ai_session_logs", "Total AI Sessions"),
        ("bills", "Total Bills"),
        ("plans", "Total Plans"),
        ("network_nodes", "Total Network Nodes"),
        ("knowledge_base", "Total KB Articles")
    ]
    
    for table, description in stats:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"{description:<25}: {count:>5}")
        except sqlite3.OperationalError:
            print(f"{description:<25}: N/A")
    
    print("\n=== Database Health Check ===\n")
    
    # Check foreign key constraints
    cursor.execute("PRAGMA foreign_key_check")
    fk_errors = cursor.fetchall()
    if fk_errors:
        print("❌ Foreign key constraint violations found:")
        for error in fk_errors:
            print(f"   - {error}")
    else:
        print("✅ Foreign key constraints: OK")
    
    # Check for orphaned records
    orphaned_checks = [
        ("accounts", "customers", "customer_id"),
        ("services", "accounts", "account_id"),
        ("bills", "billing_cycles", "billing_cycle_id"),
        ("support_tickets", "customers", "customer_id")
    ]
    
    print("\nOrphaned Record Check:")
    for child_table, parent_table, fk_column in orphaned_checks:
        try:
            cursor.execute(f"""
                SELECT COUNT(*) FROM {child_table} c
                LEFT JOIN {parent_table} p ON c.{fk_column} = p.{fk_column}
                WHERE p.{fk_column} IS NULL
            """)
            orphaned_count = cursor.fetchone()[0]
            if orphaned_count == 0:
                print(f"   ✅ {child_table} -> {parent_table}: No orphaned records")
            else:
                print(f"   ❌ {child_table} -> {parent_table}: {orphaned_count} orphaned records")
        except sqlite3.OperationalError:
            print(f"   ⚠️  {child_table} -> {parent_table}: Check skipped")
    
    # Check indexes
    cursor.execute("SELECT name FROM sqlite_master WHERE type='index'")
    indexes = cursor.fetchall()
    print(f"\nIndexes: {len(indexes)} total")
    
    # Database version and settings
    print("\n=== Database Configuration ===\n")
    
    cursor.execute("SELECT sqlite_version()")
    version = cursor.fetchone()[0]
    print(f"SQLite Version: {version}")
    
    cursor.execute("PRAGMA foreign_keys")
    fk_enabled = cursor.fetchone()[0]
    print(f"Foreign Keys: {'Enabled' if fk_enabled else 'Disabled'}")
    
    cursor.execute("PRAGMA journal_mode")
    journal_mode = cursor.fetchone()[0]
    print(f"Journal Mode: {journal_mode}")
    
    cursor.execute("PRAGMA synchronous")
    sync_mode = cursor.fetchone()[0]
    print(f"Synchronous Mode: {sync_mode}")
    
    conn.close()
    
    print("\n=== Database Information Complete ===")

if __name__ == "__main__":
    get_database_info()
