#!/usr/bin/env python3
"""
Migration script to update existing accounts with hashed PINs and transaction structure
"""

import json
import hashlib
from datetime import datetime
from pathlib import Path

def hash_pin(pin):
    """Hash a PIN using SHA-256"""
    return hashlib.sha256(str(pin).encode()).hexdigest()

def migrate_data():
    """Migrate existing data to new format"""
    database = 'data.json'
    
    if not Path(database).exists():
        print("No data.json file found. Nothing to migrate.")
        return
    
    # Load existing data
    with open(database, 'r') as f:
        data = json.load(f)
    
    # Create backup
    backup_file = f"{database}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    with open(backup_file, 'w') as f:
        json.dump(data, f, indent=4)
    print(f"Created backup: {backup_file}")
    
    # Migrate each account
    updated_count = 0
    for account in data:
        needs_update = False
        
        # Hash PIN if it's still a number
        if isinstance(account['pin'], int):
            account['pin'] = hash_pin(account['pin'])
            needs_update = True
            print(f"Hashed PIN for account: {account['accountNo.']}")
        
        # Add missing fields
        if 'created_at' not in account:
            account['created_at'] = datetime.now().isoformat()
            needs_update = True
        
        if 'transactions' not in account:
            account['transactions'] = []
            needs_update = True
        
        # Normalize email to lowercase
        if 'email' in account:
            original_email = account['email']
            account['email'] = account['email'].lower()
            if original_email != account['email']:
                needs_update = True
                print(f"Normalized email for account: {account['accountNo.']}")
        
        if needs_update:
            updated_count += 1
    
    # Save updated data
    with open(database, 'w') as f:
        json.dump(data, f, indent=4)
    
    print(f"\nMigration completed!")
    print(f"Updated {updated_count} accounts")
    print(f"Backup saved as: {backup_file}")

if __name__ == "__main__":
    print("=" * 50)
    print("BANK MANAGEMENT SYSTEM - DATA MIGRATION")
    print("=" * 50)
    migrate_data()