import json
from datetime import datetime
from typing import Dict, List, Tuple

class FinanceCalculator:
    """Handles all financial calculations"""
    
    def __init__(self):
        self.tax_rates = {
            'income_tax': 0.15,  # 15% base rate
            'sales_tax': 0.10,   # 10% VAT
            'corporate_tax': 0.25 # 25% corporate tax
        }
    
    def calculate_profit(self, income: float, expenditure: float) -> Dict:
        """Calculate profit/loss"""
        profit = income - expenditure
        profit_margin = (profit / income * 100) if income > 0 else 0
        
        return {
            'income': income,
            'expenditure': expenditure,
            'profit': profit,
            'profit_margin': round(profit_margin, 2),
            'status': 'Profit' if profit > 0 else 'Loss' if profit < 0 else 'Break-even'
        }
    
    def calculate_income_tax(self, income: float, deductions: float = 0) -> Dict:
        """Calculate income tax after deductions"""
        taxable_income = max(0, income - deductions)
        tax_amount = taxable_income * self.tax_rates['income_tax']
        
        return {
            'gross_income': income,
            'deductions': deductions,
            'taxable_income': taxable_income,
            'tax_rate': f"{self.tax_rates['income_tax'] * 100}%",
            'tax_amount': round(tax_amount, 2),
            'net_income': round(income - tax_amount, 2)
        }
    
    def calculate_commission(self, sales_amount: float, commission_rate: float) -> Dict:
        """Calculate commission based on percentage"""
        commission = sales_amount * (commission_rate / 100)
        
        return {
            'sales_amount': sales_amount,
            'commission_rate': f"{commission_rate}%",
            'commission_earned': round(commission, 2),
            'net_sales': round(sales_amount - commission, 2)
        }
    
    def calculate_expense_breakdown(self, expenses: Dict[str, float]) -> Dict:
        """Break down expenses by category"""
        total = sum(expenses.values())
        breakdown = {}
        
        for category, amount in expenses.items():
            percentage = (amount / total * 100) if total > 0 else 0
            breakdown[category] = {
                'amount': amount,
                'percentage': round(percentage, 2)
            }
        
        return {
            'total_expenses': total,
            'breakdown': breakdown
        }
    
    def forecast_profit(self, historical_data: List[float], growth_rate: float, periods: int = 3) -> List[Dict]:
        """Simple profit forecasting"""
        if not historical_data:
            return []
        
        last_profit = historical_data[-1]
        forecasts = []
        
        for i in range(1, periods + 1):
            forecasted = last_profit * (1 + growth_rate/100) ** i
            forecasts.append({
                'period': f"Month +{i}",
                'forecasted_profit': round(forecasted, 2),
                'assumed_growth_rate': f"{growth_rate}%"
            })
        
        return forecasts