#!/usr/bin/env python3
"""
ETL Script - Loads CSV data into SQLite database
ver 20251020050703.2

VERSION HISTORY:
20251020050703.2 - Initial version with SQLite loading from CSV
"""

import csv
import sqlite3
import os
import sys
from pathlib import Path
from datetime import datetime

# Configuration
INDEX_DIR = os.environ.get('PROJSCAN_INDEX_DIR', os.path.expanduser('~/Projects/_INDEX'))
CSV_FILE = os.path.join(INDEX_DIR, 'registry.csv')
DB_FILE = os.path.join(INDEX_DIR, 'registry.db')

def log(message):
    """Log message with timestamp"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{timestamp}] {message}")

def create_database():
    """Create database and table if they don't exist"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Create projects table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            abs_path TEXT PRIMARY KEY,
            a_now TEXT,
            name TEXT,
            is_git TEXT,
            git_branch TEXT,
            git_ahead INTEGER,
            git_behind INTEGER,
            git_dirty INTEGER,
            git_last_commit_epoch INTEGER,
            remote_url TEXT,
            fs_last_epoch INTEGER,
            size_kb INTEGER,
            files_count INTEGER,
            hash_fingerprint TEXT,
            last_indexed_at TEXT
        )
    ''')
    
    # Create index on common query fields
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_name ON projects(name)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_is_git ON projects(is_git)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_hash ON projects(hash_fingerprint)
    ''')
    
    conn.commit()
    return conn

def load_csv_to_db(conn):
    """Load CSV data into database"""
    cursor = conn.cursor()
    
    if not os.path.exists(CSV_FILE):
        log(f"❌ CSV file not found: {CSV_FILE}")
        return 0
    
    loaded_count = 0
    current_time = datetime.now().isoformat()
    
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            try:
                # Clean the abs_path (primary key)
                abs_path = row['abs_path'].strip()
                
                # Convert numeric fields
                for field in ['git_ahead', 'git_behind', 'git_dirty', 'git_last_commit_epoch', 
                             'fs_last_epoch', 'size_kb', 'files_count']:
                    try:
                        row[field] = int(row[field])
                    except (ValueError, KeyError):
                        row[field] = 0
                
                # Upsert (insert or replace)
                cursor.execute('''
                    INSERT OR REPLACE INTO projects 
                    (abs_path, a_now, name, is_git, git_branch, git_ahead, git_behind, 
                     git_dirty, git_last_commit_epoch, remote_url, fs_last_epoch, 
                     size_kb, files_count, hash_fingerprint, last_indexed_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    abs_path,
                    row['a_now'],
                    row['name'],
                    row['is_git'],
                    row['git_branch'],
                    row['git_ahead'],
                    row['git_behind'],
                    row['git_dirty'],
                    row['git_last_commit_epoch'],
                    row['remote_url'],
                    row['fs_last_epoch'],
                    row['size_kb'],
                    row['files_count'],
                    row['hash_fingerprint'],
                    current_time
                ))
                
                loaded_count += 1
                
            except Exception as e:
                log(f"⚠️  Error loading row for {row.get('abs_path', 'unknown')}: {e}")
                continue
    
    conn.commit()
    return loaded_count

def get_stats(conn):
    """Get database statistics"""
    cursor = conn.cursor()
    
    stats = {}
    
    # Total projects
    cursor.execute('SELECT COUNT(*) FROM projects')
    stats['total'] = cursor.fetchone()[0]
    
    # Git projects
    cursor.execute('SELECT COUNT(*) FROM projects WHERE is_git = "yes"')
    stats['git_projects'] = cursor.fetchone()[0]
    
    # Projects with duplicates (same hash)
    cursor.execute('''
        SELECT hash_fingerprint, COUNT(*) as count 
        FROM projects 
        GROUP BY hash_fingerprint 
        HAVING count > 1
    ''')
    duplicates = cursor.fetchall()
    stats['duplicate_hashes'] = len(duplicates)
    stats['duplicate_projects'] = sum(count for _, count in duplicates)
    
    # Total size
    cursor.execute('SELECT SUM(size_kb) FROM projects')
    stats['total_size_mb'] = (cursor.fetchone()[0] or 0) / 1024
    
    return stats

def main():
    """Main ETL process"""
    log("Starting ETL process...")
    
    # Create database
    log("Initializing database...")
    conn = create_database()
    
    # Load CSV data
    log("Loading CSV data...")
    loaded_count = load_csv_to_db(conn)
    log(f"✅ Loaded {loaded_count} projects into database")
    
    # Get statistics
    stats = get_stats(conn)
    log(f"📊 Database statistics:")
    log(f"   Total projects: {stats['total']}")
    log(f"   Git projects: {stats['git_projects']}")
    log(f"   Non-git projects: {stats['total'] - stats['git_projects']}")
    log(f"   Duplicate hash groups: {stats['duplicate_hashes']}")
    log(f"   Total storage: {stats['total_size_mb']:.2f} MB")
    
    # Close connection
    conn.close()
    log("✅ ETL complete")

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        log(f"❌ ETL failed: {e}")
        sys.exit(1)

