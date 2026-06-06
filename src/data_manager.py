import json
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional
import os

class DataManager:
    """Manages data persistence and retrieval"""
    
    def __init__(self, data_file='data/finance_data.json'):
        self.data_file = data_file
        self.data = self.load_data()
    
    def load_data(self) -> Dict:
        """Load existing data from JSON file"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                return json.load(f)
        return {
            'transactions': [],
            'sales': [],
            'expenses': [],
            'users': {}
        }
    
    def save_data(self):
        """Save data to JSON file"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        with open(self.data_file, 'w') as f:
            json.dump(self.data, f, indent=2)
    
    def add_transaction(self, transaction_type: str, amount: float, category: str, description: str = ""):
        """Add a financial transaction"""
        transaction = {
            'id': len(self.data['transactions']) + 1,
            'type': transaction_type,  # 'income', 'expense', 'sale'
            'amount': amount,
            'category': category,
            'description': description,
            'date': datetime.now().isoformat(),
            'timestamp': datetime.now().timestamp()
        }
        self.data['transactions'].append(transaction)
        self.save_data()
        return transaction
    
    def get_summary(self, period: str = "all") -> Dict:
        """Get financial summary"""
        df = pd.DataFrame(self.data['transactions'])
        
        if df.empty:
            return {'total_income': 0, 'total_expenses': 0, 'profit': 0}
        
        income = df[df['type'] == 'income']['amount'].sum()
        expenses = df[df['type'] == 'expense']['amount'].sum()
        
        return {
            'total_income': income,
            'total_expenses': expenses,
            'profit': income - expenses,
            'transaction_count': len(df)
        }
    
    def get_sales_by_category(self) -> Dict:
        """Get sales grouped by category"""
        df = pd.DataFrame(self.data['transactions'])
        sales_df = df[df['type'] == 'sale']
        
        if sales_df.empty:
            return {}
        
        return sales_df.groupby('category')['amount'].sum().to_dict()