# app.py - Web-based Finance Chatbot "Aku Sika"
import streamlit as st
import sys
import os
from datetime import datetime
import pandas as pd
import plotly.express as px

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import your chatbot modules
from chatbot import FinanceChatbot
from finance_calculator import FinanceCalculator
from data_manager import DataManager

# Page configuration - UPDATED TITLE
st.set_page_config(
    page_title="Aku Sika - Your Financial Companion",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .stTextInput > div > div > input {
        font-size: 16px;
    }
    .chat-message {
        padding: 10px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .user-message {
        background-color: #e3f2fd;
        text-align: right;
    }
    .bot-message {
        background-color: #f5f5f5;
        text-align: left;
    }
    .main-header {
        text-align: center;
        padding: 30px;
        background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%);
        border-radius: 10px;
        color: #1a1a1a;
        margin-bottom: 20px;
    }
    .main-header h1 {
        font-size: 3em;
        margin: 0;
        color: #1a1a1a;
    }
    .main-header p {
        font-size: 1.2em;
        margin: 10px 0 0 0;
        color: #333;
    }
    .subtitle {
        text-align: center;
        color: #666;
        margin-bottom: 30px;
    }
    .ghs-currency {
        font-weight: bold;
        color: #FFA500;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chatbot' not in st.session_state:
    st.session_state.chatbot = FinanceChatbot()
    st.session_state.calculator = FinanceCalculator()
    st.session_state.data_manager = DataManager()
    st.session_state.messages = []
    st.session_state.user_id = "web_user_001"

# Sidebar Dashboard
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 10px;">
        <h2 style="color: #FFA500;">💰 Aku Sika</h2>
        <p style="color: #666;">Your Financial Companion<br>🇬🇭 Ghana</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    
    summary = st.session_state.data_manager.get_summary()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("💰 Total Income", f"GHS {summary['total_income']:,.2f}", delta=None)
    with col2:
        st.metric("💸 Expenses", f"GHS {summary['total_expenses']:,.2f}", delta=None)
    with col3:
        profit_color = "normal" if summary['profit'] >= 0 else "inverse"
        st.metric("📊 Net Profit", f"GHS {summary['profit']:,.2f}", 
                 delta=f"{summary['profit']/summary['total_income']*100:.1f}%" if summary['total_income'] > 0 else None,
                 delta_color=profit_color)
    
    st.markdown("---")
    
    st.subheader("⚡ Quick Actions")
    
    quick_income = st.number_input("Quick Add Income (GHS)", min_value=0.0, step=100.0, key="quick_income")
    income_category = st.selectbox("Category", ["Freelance", "Salary", "Business", "Investment"], key="income_cat")
    if st.button("➕ Add Income", use_container_width=True):
        if quick_income > 0:
            st.session_state.data_manager.add_transaction('income', quick_income, income_category.lower())
            st.success(f"Added GHS {quick_income:,.2f} as {income_category}")
            st.rerun()
    
    quick_expense = st.number_input("Quick Add Expense (GHS)", min_value=0.0, step=50.0, key="quick_expense")
    expense_category = st.selectbox("Category", ["Rent", "Transport", "Electricity", "Food", "Marketing"], key="expense_cat")
    if st.button("➖ Add Expense", use_container_width=True):
        if quick_expense > 0:
            st.session_state.data_manager.add_transaction('expense', quick_expense, expense_category.lower())
            st.success(f"Added GHS {quick_expense:,.2f} as {expense_category}")
            st.rerun()
    
    st.markdown("---")
    
    st.subheader("📋 Recent Transactions")
    transactions = st.session_state.data_manager.data['transactions']
    if transactions:
        for trans in transactions[-5:]:
            emoji = "💰" if trans['type'] == 'income' else "💸" if trans['type'] == 'expense' else "🛒"
            st.text(f"{emoji} {trans['type'].title()}: GHS {trans['amount']:,.2f}")
    else:
        st.info("No transactions yet")

# Main chat area - UPDATED HEADER
st.markdown("""
<div class="main-header">
    <h1>💰 Aku Sika</h1>
    <p>Your Intelligent Financial Assistant | Made in Ghana 🇬🇭</p>
</div>
""", unsafe_allow_html=True)

st.markdown('<p class="subtitle">Ask me anything about your finances in Ghana Cedis (GHS) - profit, taxes, commissions, and more!</p>', unsafe_allow_html=True)

# Chat container
chat_container = st.container()

with chat_container:
    for message in st.session_state.messages:
        if message["role"] == "user":
            st.markdown(f'<div class="chat-message user-message">🙋‍♂️ <strong>You:</strong><br>{message["content"]}</div>', 
                       unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-message bot-message">🤖 <strong>Aku Sika:</strong><br>{message["content"]}</div>', 
                       unsafe_allow_html=True)

# Input area
st.markdown("---")
col1, col2 = st.columns([5, 1])

with col1:
    user_input = st.text_input("Ask me about your finances (in GHS):", key="user_input", 
                               placeholder="Example: Sales GHS 300, spent GHS 200, what is my profit?")

with col2:
    send_button = st.button("Send 📤", use_container_width=True)

if send_button and user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    response = st.session_state.chatbot.process_input(user_input, st.session_state.user_id)
    st.session_state.messages.append({"role": "bot", "content": response})
    st.rerun()

if st.button("🗑️ Clear Chat", use_container_width=True):
    st.session_state.messages = []
    st.rerun()

# Charts and Analytics
st.markdown("---")
st.subheader("📈 Financial Analytics (GHS)")

tab1, tab2, tab3 = st.tabs(["Income vs Expenses", "Profit Trend", "Category Breakdown"])

with tab1:
    if summary['total_income'] > 0 or summary['total_expenses'] > 0:
        fig_data = pd.DataFrame({
            'Category': ['Income', 'Expenses'],
            'Amount (GHS)': [summary['total_income'], summary['total_expenses']]
        })
        fig = px.bar(fig_data, x='Category', y='Amount (GHS)', title='Income vs Expenses (GHS)',
                    color='Category', color_discrete_map={'Income': '#2ecc71', 'Expenses': '#e74c3c'})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Add some transactions to see charts!")

with tab2:
    transactions = st.session_state.data_manager.data['transactions']
    if len(transactions) > 1:
        df = pd.DataFrame(transactions)
        df['date'] = pd.to_datetime(df['date'])
        daily_profit = df.groupby(df['date'].dt.date).apply(
            lambda x: x[x['type'] == 'income']['amount'].sum() - x[x['type'] == 'expense']['amount'].sum()
        ).reset_index()
        daily_profit.columns = ['Date', 'Profit (GHS)']
        
        fig = px.line(daily_profit, x='Date', y='Profit (GHS)', title='Daily Profit Trend (GHS)',
                     markers=True, color_discrete_sequence=['#3498db'])
        fig.add_hline(y=0, line_dash="dash", line_color="red")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Need more transaction data for trend analysis")

with tab3:
    expenses = [t for t in transactions if t['type'] == 'expense']
    if expenses:
        expense_df = pd.DataFrame(expenses)
        category_expenses = expense_df.groupby('category')['amount'].sum().reset_index()
        fig = px.pie(category_expenses, values='amount', names='category', title='Expense Distribution (GHS)',
                    color_discrete_sequence=px.colors.qualitative.Set3)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No expenses recorded yet")

st.markdown("---")
st.caption("💡 **Aku Sika** - Your trusted financial companion. 🇬🇭 Made in Ghana")