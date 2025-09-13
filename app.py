import streamlit as st
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
from hello import Bank

st.set_page_config(page_title="Simple Bank App", layout="centered")
st.title("🏦 Welcome to Streamlit Bank")

menu = st.sidebar.selectbox("Choose Action", ["Create Account", "Deposit", "Withdraw", "Show Details", "Update Info", "Delete Account", "Transfer Money", "Transaction History", "Admin Summary"])

if menu == "Create Account":
    st.subheader("Create New Account")
    name = st.text_input("Your Name")
    age = st.number_input("Your Age", min_value=0, step=1)
    email = st.text_input("Your Email")
    pin = st.text_input("4-digit PIN", type="password")
    
    if st.button("Create"):
        if name and email and pin:
            try:
                user, msg = Bank.create_account(name, int(age), email, int(pin))
                if user:
                    st.success(msg)
                    st.info(f"Your Account Number: {user['accountNo.']}")
                    st.balloons()
                else:
                    st.error(msg)
            except ValueError:
                st.error("Please enter a valid 4-digit PIN")
        else:
            st.warning("Please fill all fields")

elif menu == "Deposit":
    st.subheader("Deposit Money")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")
    amount = st.number_input("Amount", min_value=1)
    
    if st.button("Deposit"):
        try:
            success, msg = Bank.deposit(acc_no, int(pin), int(amount))
            if success:
                st.success(msg)
            else:
                st.error(msg)
        except ValueError:
            st.error("Please enter valid PIN and amount")

elif menu == "Withdraw":
    st.subheader("Withdraw Money")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")
    amount = st.number_input("Amount", min_value=1)
    
    if st.button("Withdraw"):
        try:
            success, msg = Bank.withdraw(acc_no, int(pin), int(amount))
            if success:
                st.success(msg)
            else:
                st.error(msg)
        except ValueError:
            st.error("Please enter valid PIN and amount")

elif menu == "Show Details":
    st.subheader("📊 Account Details")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        acc_no = st.text_input("Account Number", placeholder="Enter your account number")
        pin = st.text_input("PIN", type="password", placeholder="Enter your 4-digit PIN")
    
    with col2:
        st.markdown("### 💡 Tip")
        st.info("Enter your credentials to view detailed account information and monthly transaction analysis.")

    if st.button("🔍 Show Account Details", type="primary"):
        try:
            user = Bank.find_user(acc_no, int(pin))
            if user:
                # Create tabs for different views
                tab1, tab2, tab3 = st.tabs(["📋 Account Info", "📈 Monthly Analysis", "📜 Recent Transactions"])
                
                with tab1:
                    # Account Information in an attractive card format
                    st.markdown("### 👤 Account Information")
                    
                    # Create columns for better layout
                    info_col1, info_col2 = st.columns(2)
                    
                    with info_col1:
                        st.metric("💰 Current Balance", f"${user['balance']:,.2f}")
                        st.markdown(f"**👤 Name:** {user['name']}")
                        st.markdown(f"**📧 Email:** {user['email']}")
                    
                    with info_col2:
                        st.metric("🏦 Account Number", user['accountNo.'])
                        st.markdown(f"**🎂 Age:** {user['age']} years")
                        st.markdown(f"**📅 Account Created:** {user.get('created_at', 'N/A')[:10] if user.get('created_at') else 'N/A'}")
                    
                    # Account status indicator
                    if user['balance'] > 1000:
                        st.success("✅ Account Status: Excellent")
                    elif user['balance'] > 100:
                        st.info("ℹ️ Account Status: Good")
                    else:
                        st.warning("⚠️ Account Status: Low Balance")
                
                with tab2:
                    # Monthly transaction analysis
                    st.markdown("### 📊 Current Month Analysis")
                    
                    monthly_data = Bank.get_monthly_transaction_summary(acc_no, int(pin))
                    
                    if monthly_data and (monthly_data['deposits'] > 0 or monthly_data['withdrawals'] > 0 or 
                                       monthly_data['transfers_in'] > 0 or monthly_data['transfers_out'] > 0):
                        
                        # Display metrics
                        metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                        
                        with metric_col1:
                            st.metric("💵 Deposits", f"${monthly_data['deposits']:,.2f}")
                        with metric_col2:
                            st.metric("💸 Withdrawals", f"${monthly_data['withdrawals']:,.2f}")
                        with metric_col3:
                            st.metric("📤 Transfers Out", f"${monthly_data['transfers_out']:,.2f}")
                        with metric_col4:
                            st.metric("📥 Transfers In", f"${monthly_data['transfers_in']:,.2f}")
                        
                        # Net change indicator
                        net_change = monthly_data['net_change']
                        if net_change > 0:
                            st.success(f"📈 Net Gain this month: +${net_change:,.2f}")
                        elif net_change < 0:
                            st.error(f"📉 Net Loss this month: ${abs(net_change):,.2f}")
                        else:
                            st.info("⚖️ No net change this month")
                        
                        # Create pie chart for transaction types
                        chart_data = []
                        if monthly_data['deposits'] > 0:
                            chart_data.append({'Type': 'Deposits', 'Amount': monthly_data['deposits'], 'Color': '#2E8B57'})
                        if monthly_data['withdrawals'] > 0:
                            chart_data.append({'Type': 'Withdrawals', 'Amount': monthly_data['withdrawals'], 'Color': '#DC143C'})
                        if monthly_data['transfers_in'] > 0:
                            chart_data.append({'Type': 'Transfers In', 'Amount': monthly_data['transfers_in'], 'Color': '#4169E1'})
                        if monthly_data['transfers_out'] > 0:
                            chart_data.append({'Type': 'Transfers Out', 'Amount': monthly_data['transfers_out'], 'Color': '#FF8C00'})
                        
                        if chart_data:
                            df = pd.DataFrame(chart_data)
                            
                            # Create pie chart
                            fig = px.pie(df, values='Amount', names='Type', 
                                       title=f"Transaction Breakdown - {datetime.now().strftime('%B %Y')}",
                                       color_discrete_map={
                                           'Deposits': '#2E8B57',
                                           'Withdrawals': '#DC143C', 
                                           'Transfers In': '#4169E1',
                                           'Transfers Out': '#FF8C00'
                                       })
                            
                            fig.update_traces(textposition='inside', textinfo='percent+label')
                            fig.update_layout(showlegend=True, height=400)
                            
                            st.plotly_chart(fig, use_container_width=True)
                        
                        # Transaction count summary
                        st.markdown("### 📊 Transaction Summary")
                        summary_col1, summary_col2 = st.columns(2)
                        
                        with summary_col1:
                            st.info(f"**Total Transactions:** {len(monthly_data['transactions'])}")
                        with summary_col2:
                            avg_transaction = (monthly_data['deposits'] + monthly_data['withdrawals'] + 
                                             monthly_data['transfers_in'] + monthly_data['transfers_out']) / max(len(monthly_data['transactions']), 1)
                            st.info(f"**Average Transaction:** ${avg_transaction:.2f}")
                    
                    else:
                        st.warning("📭 No transactions found for this month")
                        st.balloons()
                
                with tab3:
                    # Recent transactions
                    st.markdown("### 📜 Recent Transactions")
                    
                    transactions = Bank.get_transaction_history(acc_no, int(pin), 10)
                    if transactions:
                        for i, txn in enumerate(reversed(transactions), 1):
                            # Create a card-like container for each transaction
                            with st.container():
                                txn_col1, txn_col2, txn_col3 = st.columns([2, 2, 1])
                                
                                with txn_col1:
                                    # Transaction type with emoji
                                    type_emoji = {
                                        'deposit': '💵',
                                        'withdrawal': '💸', 
                                        'transfer_in': '📥',
                                        'transfer_out': '📤'
                                    }
                                    st.markdown(f"**{type_emoji.get(txn['type'], '💰')} {txn['type'].title()}**")
                                    st.caption(f"{txn.get('description', '')}")
                                
                                with txn_col2:
                                    # Amount with color coding
                                    if txn['type'] in ['deposit', 'transfer_in']:
                                        st.success(f"+ ${txn['amount']:.2f}")
                                    else:
                                        st.error(f"- ${txn['amount']:.2f}")
                                    st.caption(f"Balance: ${txn['balance_after']:.2f}")
                                
                                with txn_col3:
                                    # Timestamp
                                    try:
                                        timestamp = datetime.fromisoformat(txn['timestamp'])
                                        st.caption(timestamp.strftime('%m/%d %H:%M'))
                                    except:
                                        st.caption('N/A')
                                
                                st.divider()
                    else:
                        st.info("📭 No transaction history available")
                        
            else:
                st.error("❌ Invalid account number or PIN")
                st.warning("Please check your credentials and try again.")
        except ValueError:
            st.error("❌ Please enter a valid 4-digit PIN")

elif menu == "Update Info":
    st.subheader("Update Your Info")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("Current PIN", type="password")
    
    name = st.text_input("New Name (Optional)")
    email = st.text_input("New Email (Optional)")
    new_pin = st.text_input("New PIN (Optional)", type="password")

    if st.button("Update"):
        try:
            current_pin = int(pin) if pin else None
            new_pin_int = int(new_pin) if new_pin else None
            
            success, msg = Bank.update_user(acc_no, current_pin, name, email, new_pin_int)
            if success:
                st.success(msg)
            else:
                st.error(msg)
        except ValueError:
            st.error("Please enter valid PIN values")

elif menu == "Delete Account":
    st.subheader("Delete Account")
    st.warning("⚠️ This action cannot be undone!")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")
    confirm = st.checkbox("I understand this will permanently delete my account")

    if st.button("Delete", disabled=not confirm):
        try:
            success, msg = Bank.delete_user(acc_no, int(pin))
            if success:
                st.success(msg)
            else:
                st.error(msg)
        except ValueError:
            st.error("Please enter a valid PIN")

elif menu == "Transfer Money":
    st.subheader("Transfer Money")
    from_acc = st.text_input("Your Account Number")
    pin = st.text_input("Your PIN", type="password")
    to_acc = st.text_input("Recipient Account Number")
    amount = st.number_input("Amount to Transfer", min_value=1)
    
    if st.button("Transfer"):
        try:
            success, msg = Bank.transfer_money(from_acc, int(pin), to_acc, int(amount))
            if success:
                st.success(msg)
            else:
                st.error(msg)
        except ValueError:
            st.error("Please enter valid PIN and amount")

elif menu == "Transaction History":
    st.subheader("Transaction History")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")
    limit = st.selectbox("Number of transactions", [5, 10, 20, 50])
    
    if st.button("Show History"):
        try:
            transactions = Bank.get_transaction_history(acc_no, int(pin), limit)
            if transactions is not None:
                if transactions:
                    for i, txn in enumerate(reversed(transactions), 1):
                        st.write(f"**{i}. {txn['type'].title()}**")
                        st.write(f"Amount: ${txn['amount']}")
                        st.write(f"Balance After: ${txn['balance_after']}")
                        st.write(f"Time: {txn['timestamp']}")
                        if txn['description']:
                            st.write(f"Description: {txn['description']}")
                        st.write("---")
                else:
                    st.info("No transactions found")
            else:
                st.error("Invalid account number or PIN")
        except ValueError:
            st.error("Please enter a valid PIN")

elif menu == "Admin Summary":
    st.subheader("Bank Summary (Admin View)")
    if st.button("Show Summary"):
        summary = Bank.get_all_accounts_summary()
        st.metric("Total Accounts", summary['total_accounts'])
        st.metric("Total Bank Balance", f"${summary['total_balance']}")
        
        st.subheader("All Accounts")
        for account in summary['accounts']:
            with st.expander(f"{account['name']} - {account['account_no']}"):
                st.write(f"Balance: ${account['balance']}")
                st.write(f"Created: {account['created_at']}")
