# Bank Management System

A comprehensive bank management system with both command-line and web interfaces, featuring secure authentication, transaction management, and modern banking operations.

## 🚀 Features

### Core Banking Operations
- **Account Creation** - Create new bank accounts with validation
- **Money Deposit** - Deposit money with limits and validation
- **Money Withdrawal** - Withdraw money with balance checking
- **Account Details** - View comprehensive account information
- **Account Updates** - Update personal information and PIN
- **Account Deletion** - Safely delete accounts with balance checks

### Advanced Features
- **Money Transfer** - Transfer money between accounts
- **Transaction History** - View detailed transaction logs
- **Admin Dashboard** - Bank-wide summary and statistics
- **PIN Security** - SHA-256 hashed PIN storage
- **Email Validation** - Proper email format checking
- **Duplicate Prevention** - Prevent duplicate email accounts

## 📁 Project Structure

```
Bank-Management/
├── app.py              # Streamlit web application
├── hello.py            # Main Bank class with all functionality
├── main.py             # Command-line interface
├── data.json           # JSON database for accounts
├── test_improvements.py # Test script for verification
├── migrate_data.py     # Data migration script
└── README.md           # This file
```

## 🛠️ Installation & Setup

1. **Install Dependencies**
   ```bash
   pip install streamlit
   ```

2. **Clone/Download the Project**
   ```bash
   # If using git
   git clone <repository-url>
   cd Bank-Management
   ```

## 🎯 How to Run

### Web Interface (Recommended)
```bash
streamlit run app.py
```
Then open your browser to `http://localhost:8501`

### Command Line Interface
```bash
python main.py
```

### Run Tests
```bash
python test_improvements.py
```

## 💾 Data Migration

If you have existing data with unhashed PINs, run the migration script:
```bash
python migrate_data.py
```

## 🔐 Security Features

### PIN Security
- All PINs are hashed using SHA-256
- No plain text PIN storage
- Secure authentication for all operations

### Data Validation
- Email format validation using regex
- Age restrictions (18+ only)
- PIN format validation (exactly 4 digits)
- Duplicate email prevention

### Data Integrity
- Atomic file operations to prevent corruption
- Automatic backup creation on data corruption
- File locking on Unix systems (when available)
- Temporary file usage for safe writes

## 🌟 New Features Added

### Transaction History
- Detailed transaction logs for each account
- Timestamps and descriptions for all operations
- Balance tracking after each transaction

### Money Transfer
- Transfer money between any two accounts
- Validation for sender and recipient
- Transaction logging for both parties

### Admin Features
- Bank-wide account summary
- Total balance calculations
- Account creation timestamps
- Comprehensive account listing

### Enhanced Web Interface
- Modern Streamlit interface
- Real-time balance updates
- Transaction history viewing
- Admin dashboard
- Better error handling and user feedback

## 📊 Account Data Structure

```json
{
    "name": "John Doe",
    "age": 25,
    "email": "john@example.com",
    "pin": "hashed_pin_value",
    "accountNo.": "ABC123",
    "balance": 1000,
    "created_at": "2025-09-13T19:14:12.678437",
    "transactions": [
        {
            "type": "deposit",
            "amount": 500,
            "balance_after": 1000,
            "timestamp": "2025-09-13T19:14:12.698468",
            "description": "Deposited $500"
        }
    ]
}
```

## 🔧 Configuration

### Database
- **File**: `data.json`
- **Format**: JSON array of account objects
- **Backup**: Automatic backup on corruption

### Limits
- **Deposit Limit**: $10,000 per transaction
- **Minimum Age**: 18 years
- **PIN Format**: Exactly 4 digits

## 🧪 Testing

The project includes comprehensive tests:
- Security validation testing
- Banking operations testing
- New features testing
- Data persistence testing

Run all tests with:
```bash
python test_improvements.py
```

## 🐛 Troubleshooting

### Common Issues

1. **"fcntl not found" error**
   - This is normal on Windows systems
   - File locking is automatically disabled on Windows

2. **Corrupted data.json**
   - The system will automatically create a backup
   - Check for `.backup_*` files in the directory

3. **Old accounts not working**
   - Run the migration script: `python migrate_data.py`
   - This will hash existing PINs and update the data structure

## 🔄 Upgrading from Previous Version

If you have an existing Bank Management System:

1. **Backup your data**:
   ```bash
   cp data.json data.json.manual_backup
   ```

2. **Run migration**:
   ```bash
   python migrate_data.py
   ```

3. **Test the system**:
   ```bash
   python test_improvements.py
   ```

## 📝 API Reference

### Main Bank Class Methods

- `create_account(name, age, email, pin)` - Create new account
- `find_user(acc_no, pin)` - Find user by account and PIN
- `deposit(acc_no, pin, amount)` - Deposit money
- `withdraw(acc_no, pin, amount)` - Withdraw money
- `transfer_money(from_acc, from_pin, to_acc, amount)` - Transfer money
- `update_user(acc_no, pin, name, email, new_pin)` - Update account
- `delete_user(acc_no, pin)` - Delete account
- `get_transaction_history(acc_no, pin, limit)` - Get transaction history
- `get_all_accounts_summary()` - Get bank summary

## 🤝 Contributing

Feel free to contribute to this project by:
- Reporting bugs
- Suggesting new features
- Submitting pull requests
- Improving documentation

## 📄 License

This project is open source and available under the MIT License.

---

**Happy Banking! 🏦**