import json
import random
import string
import hashlib
import re
import os
from pathlib import Path
from datetime import datetime

try:
    import fcntl
except ImportError:
    fcntl = None  # Not available on Windows


class Bank:
    database = 'data.json'
    
    @classmethod
    def load_data(cls):
        try:
            if Path(cls.database).exists():
                with open(cls.database, 'r') as fs:
                    if fcntl and os.name != 'nt':  # Unix-like systems
                        fcntl.flock(fs.fileno(), fcntl.LOCK_SH)  # Shared lock for reading
                    content = fs.read().strip()
                    if content:
                        return json.loads(content)
            return []
        except (json.JSONDecodeError, FileNotFoundError) as e:
            print(f"Error loading data: {e}")
            # Create backup of corrupted file
            if Path(cls.database).exists():
                backup_name = f"{cls.database}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                Path(cls.database).rename(backup_name)
                print(f"Corrupted file backed up as: {backup_name}")
            return []
        except Exception as e:
            print(f"Unexpected error loading data: {e}")
            return []

    @classmethod
    def save_data(cls, data):
        temp_file = f"{cls.database}.temp"
        try:
            # Create a temporary file first for atomic write
            with open(temp_file, 'w') as fs:
                if fcntl and os.name != 'nt':  # Unix-like systems
                    fcntl.flock(fs.fileno(), fcntl.LOCK_EX)  # Exclusive lock for writing
                json.dump(data, fs, indent=4)
                fs.flush()
                os.fsync(fs.fileno())  # Force write to disk
            
            # Atomic replacement
            if os.name == 'nt':  # Windows
                if Path(cls.database).exists():
                    Path(cls.database).unlink()
            Path(temp_file).rename(cls.database)
            
        except Exception as e:
            print(f"Error saving data: {e}")
            # Clean up temp file if it exists
            if Path(temp_file).exists():
                Path(temp_file).unlink()
            raise

    @classmethod
    def generate_account_number(cls):
        chars = random.choices(string.ascii_letters, k=3) + \
                random.choices(string.digits, k=3) + \
                random.choices("!@#$%^&*", k=1)
        random.shuffle(chars)
        return ''.join(chars)

    @classmethod
    def validate_email(cls, email):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @classmethod
    def hash_pin(cls, pin):
        return hashlib.sha256(str(pin).encode()).hexdigest()
    
    @classmethod
    def check_duplicate_email(cls, email):
        data = cls.load_data()
        return any(user['email'].lower() == email.lower() for user in data)
    
    @classmethod
    def create_account(cls, name, age, email, pin):
        data = cls.load_data()
        
        # Validation checks
        if age < 18:
            return None, "Age must be 18 or above"
        if len(str(pin)) != 4:
            return None, "PIN must be exactly 4 digits"
        if not cls.validate_email(email):
            return None, "Please enter a valid email address"
        if cls.check_duplicate_email(email):
            return None, "An account with this email already exists"
        if not name.strip():
            return None, "Name cannot be empty"
            
        acc_no = cls.generate_account_number()
        while any(user['accountNo.'] == acc_no for user in data):
            acc_no = cls.generate_account_number()  # Ensure unique account number
            
        user = {
            "name": name.strip(),
            "age": age,
            "email": email.lower(),
            "pin": cls.hash_pin(pin),
            "accountNo.": acc_no,
            "balance": 0,
            "created_at": datetime.now().isoformat(),
            "transactions": []
        }
        data.append(user)
        cls.save_data(data)
        
        # Return user data without hashed PIN for display
        display_user = user.copy()
        display_user['pin'] = pin
        return display_user, "Account created successfully"

    @classmethod
    def find_user(cls, acc_no, pin):
        data = cls.load_data()
        hashed_pin = cls.hash_pin(pin)
        for user in data:
            if user['accountNo.'] == acc_no and user['pin'] == hashed_pin:
                return user
        return None

    @classmethod
    def add_transaction(cls, user, transaction_type, amount, description=""):
        transaction = {
            "type": transaction_type,
            "amount": amount,
            "balance_after": user['balance'],
            "timestamp": datetime.now().isoformat(),
            "description": description
        }
        if 'transactions' not in user:
            user['transactions'] = []
        user['transactions'].append(transaction)
    
    @classmethod
    def deposit(cls, acc_no, pin, amount):
        data = cls.load_data()
        hashed_pin = cls.hash_pin(pin)
        for user in data:
            if user['accountNo.'] == acc_no and user['pin'] == hashed_pin:
                if amount <= 0:
                    return False, "Amount must be greater than 0"
                if amount > 10000:
                    return False, "Maximum deposit limit is $10,000"
                    
                user['balance'] += amount
                cls.add_transaction(user, "deposit", amount, f"Deposited ${amount}")
                cls.save_data(data)
                return True, f"Deposit successful. New balance: ${user['balance']}"
        return False, "Invalid account number or PIN"

    @classmethod
    def withdraw(cls, acc_no, pin, amount):
        data = cls.load_data()
        hashed_pin = cls.hash_pin(pin)
        for user in data:
            if user['accountNo.'] == acc_no and user['pin'] == hashed_pin:
                if amount <= 0:
                    return False, "Amount must be greater than 0"
                if user['balance'] < amount:
                    return False, f"Insufficient balance. Available: ${user['balance']}"
                    
                user['balance'] -= amount
                cls.add_transaction(user, "withdrawal", amount, f"Withdrew ${amount}")
                cls.save_data(data)
                return True, f"Withdrawal successful. New balance: ${user['balance']}"
        return False, "Invalid account number or PIN"

    @classmethod
    def update_user(cls, acc_no, pin, name=None, email=None, new_pin=None):
        data = cls.load_data()
        hashed_pin = cls.hash_pin(pin)
        for user in data:
            if user['accountNo.'] == acc_no and user['pin'] == hashed_pin:
                # Validate new email if provided
                if email and not cls.validate_email(email):
                    return False, "Invalid email format"
                if email and cls.check_duplicate_email(email) and email.lower() != user['email']:
                    return False, "Email already exists for another account"
                if new_pin and len(str(new_pin)) != 4:
                    return False, "New PIN must be exactly 4 digits"
                    
                if name:
                    user['name'] = name.strip()
                if email:
                    user['email'] = email.lower()
                if new_pin:
                    user['pin'] = cls.hash_pin(new_pin)
                    
                cls.save_data(data)
                return True, "Account details updated successfully"
        return False, "Invalid account number or PIN"

    @classmethod
    def delete_user(cls, acc_no, pin):
        data = cls.load_data()
        hashed_pin = cls.hash_pin(pin)
        for i, user in enumerate(data):
            if user['accountNo.'] == acc_no and user['pin'] == hashed_pin:
                if user['balance'] > 0:
                    return False, f"Cannot delete account with remaining balance of ${user['balance']}"
                data.pop(i)
                cls.save_data(data)
    @classmethod
    def get_transaction_history(cls, acc_no, pin, limit=10):
        data = cls.load_data()
        hashed_pin = cls.hash_pin(pin)
        for user in data:
            if user['accountNo.'] == acc_no and user['pin'] == hashed_pin:
                transactions = user.get('transactions', [])
                return transactions[-limit:] if transactions else []
        return None
    
    @classmethod
    def transfer_money(cls, from_acc, from_pin, to_acc, amount):
        data = cls.load_data()
        hashed_pin = cls.hash_pin(from_pin)
        
        # Find sender
        sender = None
        recipient = None
        
        for user in data:
            if user['accountNo.'] == from_acc and user['pin'] == hashed_pin:
                sender = user
            elif user['accountNo.'] == to_acc:
                recipient = user
                
        if not sender:
            return False, "Invalid sender account or PIN"
        if not recipient:
            return False, "Recipient account not found"
        if sender['accountNo.'] == recipient['accountNo.']:
            return False, "Cannot transfer to the same account"
        if amount <= 0:
            return False, "Transfer amount must be greater than 0"
        if sender['balance'] < amount:
            return False, f"Insufficient balance. Available: ${sender['balance']}"
            
        # Perform transfer
        sender['balance'] -= amount
        recipient['balance'] += amount
        
        # Add transaction records
        cls.add_transaction(sender, "transfer_out", amount, f"Transfer to {recipient['name']} ({to_acc})")
        cls.add_transaction(recipient, "transfer_in", amount, f"Transfer from {sender['name']} ({from_acc})")
        
        cls.save_data(data)
        return True, f"Transfer successful. ${amount} sent to {recipient['name']}. New balance: ${sender['balance']}"

    @classmethod
    def get_all_accounts_summary(cls):
        data = cls.load_data()
        summary = {
            "total_accounts": len(data),
            "total_balance": sum(user['balance'] for user in data),
            "accounts": [{
                "name": user['name'],
                "account_no": user['accountNo.'],
                "balance": user['balance'],
                "created_at": user.get('created_at', 'N/A')
            } for user in data]
        }
    @classmethod
    def get_monthly_transaction_summary(cls, acc_no, pin, year=None, month=None):
        """Get transaction summary for a specific month"""
        data = cls.load_data()
        hashed_pin = cls.hash_pin(pin)
        
        for user in data:
            if user['accountNo.'] == acc_no and user['pin'] == hashed_pin:
                transactions = user.get('transactions', [])
                
                # Use current month if not specified
                if year is None or month is None:
                    now = datetime.now()
                    year = now.year
                    month = now.month
                
                # Filter transactions for the specified month
                monthly_transactions = []
                deposits = 0
                withdrawals = 0
                transfers_in = 0
                transfers_out = 0
                
                for txn in transactions:
                    try:
                        txn_date = datetime.fromisoformat(txn['timestamp'])
                        if txn_date.year == year and txn_date.month == month:
                            monthly_transactions.append(txn)
                            
                            if txn['type'] == 'deposit':
                                deposits += txn['amount']
                            elif txn['type'] == 'withdrawal':
                                withdrawals += txn['amount']
                            elif txn['type'] == 'transfer_in':
                                transfers_in += txn['amount']
                            elif txn['type'] == 'transfer_out':
                                transfers_out += txn['amount']
                    except (ValueError, KeyError):
                        continue
                
                return {
                    'transactions': monthly_transactions,
                    'deposits': deposits,
                    'withdrawals': withdrawals,
                    'transfers_in': transfers_in,
                    'transfers_out': transfers_out,
                    'net_change': deposits + transfers_in - withdrawals - transfers_out,
                    'month': month,
                    'year': year
                }
        return None
