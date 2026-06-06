import re
from typing import Tuple, Optional
from finance_calculator import FinanceCalculator
from data_manager import DataManager

class FinanceChatbot:
    """Main chatbot logic and NLP processing - Aku Sika Financial Assistant"""
    
    def __init__(self):
        self.calculator = FinanceCalculator()
        self.data_manager = DataManager()
        self.user_sessions = {}
    
    def process_input(self, user_input: str, user_id: str = "default") -> str:
        """Process user input and return response"""
        user_input = user_input.lower().strip()
        
        # Initialize session for user if not exists
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {'last_transactions': []}
        
        # Check if this is a one-time calculation (has numbers and asks for profit)
        has_numbers = re.findall(r'(?:ghs\s*)?(\d+(?:\.\d+)?)', user_input)
        has_profit_query = 'profit' in user_input or 'net profit' in user_input
        
        # If user is asking for profit WITH numbers in the same sentence, do a one-time calculation
        if has_profit_query and has_numbers:
            return self.handle_one_time_profit_calculation(user_input)
        
        # Check for contextual profit query (asking for profit without providing numbers)
        if 'profit' in user_input or 'net profit' in user_input:
            return self.calculate_profit_from_transactions(user_id)
        
        # Solo tracking commands
        elif any(word in user_input for word in ['record sale', 'track sale', 'add sale', 'sales of']):
            return self.handle_tracking(user_input)
        
        elif any(word in user_input for word in ['record income', 'add income', 'track income', 'received', 'earned']):
            return self.handle_income_tracking(user_input)
        
        elif any(word in user_input for word in ['record expense', 'add expense', 'track expense', 'spent', 'spend', 'paid', 'cost']):
            return self.handle_expense_tracking(user_input)
        
        # Other commands
        elif 'tax' in user_input:
            return self.handle_tax_calculation(user_input)
        
        elif 'commission' in user_input or 'percent' in user_input or '%' in user_input:
            return self.handle_commission_calculation(user_input)
        
        elif 'summary' in user_input or 'report' in user_input:
            return self.generate_summary()
        
        elif 'forecast' in user_input:
            return self.handle_forecast(user_input)
        
        elif 'transactions' in user_input or 'history' in user_input:
            return self.show_transactions()
        
        elif 'delete' in user_input or 'undo' in user_input or 'remove' in user_input:
            return self.delete_last_transaction()
        
        elif 'clear' in user_input:
            return self.clear_all_transactions()
        
        elif 'help' in user_input:
            return self.show_help()
        
        else:
            return self.handle_general_query(user_input)
    
    def handle_one_time_profit_calculation(self, user_input: str) -> str:
        """Calculate profit from numbers in the current message only (without saving)"""
        
        total_income = 0
        total_expenses = 0
        income_breakdown = []
        expense_breakdown = []
        
        # Extract all numbers with their context (look for GHS or plain numbers)
        number_pattern = r'(?:ghs\s*)?(\d+(?:\.\d+)?)'
        all_matches = list(re.finditer(number_pattern, user_input))
        
        for match in all_matches:
            amount = float(match.group(1))
            amount_pos = match.start()
            amount_end = match.end()
            
            # Look at text before and after the number
            before_text = user_input[max(0, amount_pos - 30):amount_pos]
            after_text = user_input[amount_end:min(len(user_input), amount_end + 30)]
            
            # Determine if this is income or expense
            is_expense = False
            is_income = False
            category = ""
            
            # Income keywords
            income_keywords = ['sales', 'sale', 'income', 'received', 'earned', 'made', 'got', 'revenue']
            for keyword in income_keywords:
                if keyword in before_text or keyword in after_text:
                    is_income = True
                    category = keyword.title()
                    break
            
            # Expense keywords
            expense_keywords = ['spent', 'spend', 'expense', 'paid', 'cost', 'transport', 'rent', 
                               'electricity', 'food', 'marketing', 'supplies', 'fee', 'bill']
            for keyword in expense_keywords:
                if keyword in before_text or keyword in after_text:
                    is_expense = True
                    category = keyword.title()
                    break
            
            # Special handling for common patterns
            if 'sales' in before_text or 'sales' in after_text:
                is_income = True
                is_expense = False
                category = "Sales"
            
            if 'spent' in before_text or 'spend' in before_text:
                is_expense = True
                is_income = False
                category = "Spent"
            
            # Default: if number is first thing in sentence, assume income
            if not is_income and not is_expense:
                if amount_pos < 20:
                    is_income = True
                    category = "Income"
                else:
                    is_expense = True
                    category = "Expense"
            
            # Add to totals
            if is_income and not is_expense:
                total_income += amount
                income_breakdown.append(f"💰 {category}: GHS {amount:,.2f}")
            elif is_expense:
                total_expenses += amount
                expense_breakdown.append(f"💸 {category}: GHS {amount:,.2f}")
        
        # Handle product calculations
        product_pattern = r'(\d+)\s+products?\s+at\s+ghs\s*(\d+(?:\.\d+)?)'
        product_match = re.search(product_pattern, user_input)
        if product_match:
            qty = float(product_match.group(1))
            price = float(product_match.group(2))
            product_total = qty * price
            total_income += product_total
            income_breakdown.append(f"🛒 Product Sales ({int(qty)} × GHS {price:,.2f}): GHS {product_total:,.2f}")
        
        # Calculate result
        if total_income > 0 or total_expenses > 0:
            profit = total_income - total_expenses
            profit_margin = (profit / total_income * 100) if total_income > 0 else 0
            status = "Profit" if profit > 0 else "Loss" if profit < 0 else "Break-even"
            
            response = f"📊 PROFIT CALCULATION (GHS):\n"
            response += f"• Total Income: GHS {total_income:,.2f}\n"
            response += f"• Total Expenses: GHS {total_expenses:,.2f}\n"
            response += f"• {status}: GHS {abs(profit):,.2f}\n"
            response += f"• Profit Margin: {profit_margin:.1f}%"
            
            if income_breakdown:
                response += f"\n\n📝 INCOME:"
                for item in income_breakdown[:5]:
                    response += f"\n  {item}"
            
            if expense_breakdown:
                response += f"\n\n💸 EXPENSES:"
                for item in expense_breakdown[:5]:
                    response += f"\n  {item}"
            
            return response
        else:
            return ("I couldn't find any numbers. Try:\n• 'Sales GHS 300, spent GHS 200, what is my profit?'")
    
    def calculate_profit_from_transactions(self, user_id: str) -> str:
        """Calculate profit based on stored transactions"""
        summary = self.data_manager.get_summary()
        
        if summary['total_income'] == 0 and summary['total_expenses'] == 0:
            return ("📊 No saved transactions found.\n\n"
                   "To save transactions:\n"
                   "  • 'Record sales of GHS 500'\n"
                   "  • 'I spent GHS 200 on transport'\n\n"
                   "Or for a quick calculation:\n"
                   "  • 'Sales GHS 300, spent GHS 200, what is my profit?'")
        
        profit = summary['profit']
        profit_margin = (profit / summary['total_income'] * 100) if summary['total_income'] > 0 else 0
        status = "Profit" if profit > 0 else "Loss" if profit < 0 else "Break-even"
        
        response = f"📊 NET PROFIT (from saved transactions):\n"
        response += f"• Total Income: GHS {summary['total_income']:,.2f}\n"
        response += f"• Total Expenses: GHS {summary['total_expenses']:,.2f}\n"
        response += f"• {status}: GHS {abs(profit):,.2f}\n"
        response += f"• Profit Margin: {profit_margin:.1f}%"
        
        if profit > 0:
            response += f"\n\n✅ Great job! Your business is profitable."
        elif profit < 0:
            response += f"\n\n⚠️ You have a loss. Consider reducing expenses."
        
        return response
    
    def handle_income_tracking(self, user_input: str) -> str:
        """Track income specifically"""
        numbers = re.findall(r'(?:ghs\s*)?(\d+(?:\.\d+)?)', user_input)
        
        if numbers:
            amount = float(numbers[0])
            category = "general"
            for cat in ['freelance', 'salary', 'business', 'investment']:
                if cat in user_input:
                    category = cat
                    break
            
            self.data_manager.add_transaction('income', amount, category)
            summary = self.data_manager.get_summary()
            
            return (f"✅ Income saved: GHS {amount:,.2f}\n"
                   f"📊 Total Income: GHS {summary['total_income']:,.2f}\n"
                   f"📊 Net Profit: GHS {summary['profit']:,.2f}")
        else:
            return "Please specify amount. Example: 'Add income GHS 500'"
    
    def handle_expense_tracking(self, user_input: str) -> str:
        """Track expenses specifically"""
        numbers = re.findall(r'(?:ghs\s*)?(\d+(?:\.\d+)?)', user_input)
        
        if numbers:
            amount = float(numbers[0])
            category = "general"
            for cat in ['rent', 'transport', 'food', 'electricity', 'marketing']:
                if cat in user_input:
                    category = cat
                    break
            
            self.data_manager.add_transaction('expense', amount, category)
            summary = self.data_manager.get_summary()
            
            return (f"✅ Expense saved: GHS {amount:,.2f}\n"
                   f"📊 Total Expenses: GHS {summary['total_expenses']:,.2f}\n"
                   f"📊 Net Profit: GHS {summary['profit']:,.2f}")
        else:
            return "Please specify amount. Example: 'Spent GHS 200 on transport'"
    
    def handle_tracking(self, user_input: str) -> str:
        """Track sales"""
        numbers = re.findall(r'(?:ghs\s*)?(\d+(?:\.\d+)?)', user_input)
        
        if numbers:
            amount = float(numbers[0])
            self.data_manager.add_transaction('sale', amount, 'sales')
            summary = self.data_manager.get_summary()
            
            return (f"✅ Sale saved: GHS {amount:,.2f}\n"
                   f"📊 Total Income: GHS {summary['total_income']:,.2f}\n"
                   f"📊 Net Profit: GHS {summary['profit']:,.2f}")
        else:
            return "Please specify amount. Example: 'Record sales of GHS 500'"
    
    def handle_tax_calculation(self, user_input: str) -> str:
        """Calculate income tax"""
        numbers = re.findall(r'(\d+(?:\.\d+)?)', user_input)
        
        if numbers:
            income = float(numbers[0])
            deductions = float(numbers[1]) if len(numbers) > 1 else 0
            result = self.calculator.calculate_income_tax(income, deductions)
            
            return (f"💰 Tax Calculation (GHS):\n"
                   f"• Gross Income: GHS {result['gross_income']:,.2f}\n"
                   f"• Deductions: GHS {result['deductions']:,.2f}\n"
                   f"• Taxable Income: GHS {result['taxable_income']:,.2f}\n"
                   f"• Tax Rate: {result['tax_rate']}\n"
                   f"• Tax Amount: GHS {result['tax_amount']:,.2f}\n"
                   f"• Net Income: GHS {result['net_income']:,.2f}")
        else:
            return "Example: 'Calculate tax on income GHS 75000'"
    
    def handle_commission_calculation(self, user_input: str) -> str:
        """Calculate commission"""
        numbers = re.findall(r'(\d+(?:\.\d+)?)', user_input)
        
        if len(numbers) >= 2:
            percent_match = re.search(r'(\d+(?:\.\d+)?)\s*%', user_input)
            if percent_match:
                rate = float(percent_match.group(1))
                for num in numbers:
                    if float(num) != rate:
                        sales = float(num)
                        break
                else:
                    sales = float(numbers[0])
                    rate = float(numbers[1])
            else:
                sales = float(numbers[0])
                rate = float(numbers[1])
            
            if rate > 100:
                rate = rate / 100
            
            result = self.calculator.calculate_commission(sales, rate)
            
            return (f"💼 Commission Calculation (GHS):\n"
                   f"• Total Sales: GHS {result['sales_amount']:,.2f}\n"
                   f"• Commission Rate: {result['commission_rate']}\n"
                   f"• Commission Earned: GHS {result['commission_earned']:,.2f}\n"
                   f"• Net Sales: GHS {result['net_sales']:,.2f}")
        else:
            return "Example: 'Calculate 15% commission on GHS 5000'"
    
    def generate_summary(self) -> str:
        """Generate financial summary report"""
        summary = self.data_manager.get_summary()
        
        return (f"📈 FINANCIAL SUMMARY (GHS)\n"
               f"========================\n"
               f"💰 Total Income: GHS {summary['total_income']:,.2f}\n"
               f"💸 Total Expenses: GHS {summary['total_expenses']:,.2f}\n"
               f"📊 Net Profit: GHS {summary['profit']:,.2f}\n"
               f"📝 Transactions: {summary['transaction_count']}")
    
    def show_transactions(self) -> str:
        """Show recent transactions"""
        transactions = self.data_manager.data['transactions']
        
        if not transactions:
            return "No saved transactions."
        
        response = "📋 SAVED TRANSACTIONS (GHS)\n" + "=" * 30 + "\n"
        for trans in transactions[-10:]:
            emoji = "💰" if trans['type'] == 'income' else "💸" if trans['type'] == 'expense' else "🛒"
            response += f"{emoji} {trans['type'].title()}: GHS {trans['amount']:,.2f} ({trans['category']})\n"
        
        return response
    
    def delete_last_transaction(self) -> str:
        """Delete the most recent transaction"""
        transactions = self.data_manager.data['transactions']
        
        if not transactions:
            return "No transactions to delete."
        
        deleted = transactions.pop()
        self.data_manager.save_data()
        
        return f"🗑️ Deleted: {deleted['type'].title()} - GHS {deleted['amount']:,.2f}"
    
    def clear_all_transactions(self) -> str:
        """Clear all saved transactions"""
        self.data_manager.data['transactions'] = []
        self.data_manager.save_data()
        return "🗑️ All transactions cleared!"
    
    def handle_forecast(self, user_input: str) -> str:
        """Generate profit forecast"""
        numbers = re.findall(r'(\d+(?:\.\d+)?)', user_input)
        transactions = self.data_manager.data['transactions']
        profits = [t['amount'] for t in transactions if t['type'] in ['sale', 'income']]
        
        if profits and numbers:
            growth_rate = float(numbers[0])
            forecasts = self.calculator.forecast_profit(profits, growth_rate)
            
            response = "🔮 Profit Forecast (GHS) - Next 3 Months:\n"
            for forecast in forecasts:
                response += f"• {forecast['period']}: GHS {forecast['forecasted_profit']:,.2f} "
                response += f"(at {forecast['assumed_growth_rate']} growth)\n"
            return response
        elif profits:
            return "Please provide growth rate. Example: 'Forecast profits with 5% growth'"
        else:
            return "Not enough historical data for forecasting.\nPlease track some sales or income first."
    
    def handle_general_query(self, user_input: str) -> str:
        """Handle general financial queries"""
        return ("🇬🇭 Aku Sika can help with:\n"
               "• Quick calc: 'Sales GHS 300, spent GHS 200, what is profit?'\n"
               "• Save: 'Record sales of GHS 500' or 'Spent GHS 200'\n"
               "• View: 'What is my net profit?' or 'Show summary'\n"
               "• Tax: 'Calculate tax on GHS 75000'\n"
               "• Commission: '15% commission on GHS 5000'\n\n"
               "All amounts are in Ghana Cedis (GHS) 🇬🇭\n"
               "Type 'help' for more")
    
    def show_help(self) -> str:
        """Show help menu"""
        return """
📚 AKU SIKA HELP - Ghana Cedis (GHS) 🇬🇭
=========================================

💡 QUICK CALCULATION (one-time):
  • "Sales GHS 300, spent GHS 200, what is my profit?"
  • "I made GHS 500 and spent GHS 150"

💾 SAVE TRANSACTIONS:
  • "Record sales of GHS 500"
  • "Spent GHS 200 on transport"
  • "Add income GHS 300 from freelance"

📊 VIEW SAVED DATA:
  • "What is my net profit?" (from saved transactions)
  • "Show summary"
  • "Show transactions"

💰 OTHER CALCULATIONS:
  • "Calculate 15% commission on GHS 5000"
  • "Calculate tax on GHS 75000"
  • "Forecast profits with 5% growth"

🗑️ DELETE:
  • "Delete last transaction"
  • "Clear all"

💡 Tips:
  • Always use 'GHS' before amounts for best results
  • Track transactions regularly for better insights
  • Type 'quit' to exit

🇬🇭 Aku Sika - Your trusted financial companion in Ghana!
"""