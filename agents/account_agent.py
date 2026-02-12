"""
Account Agent - Handoff Agent for Account-related queries
Handles account balance, statements, transactions, and account management.
"""

from typing import Dict, Optional
from dataclasses import dataclass
from datetime import datetime

@dataclass
class AccountInfo:
    """Data class for account information"""
    account_number: str
    account_type: str
    account_holder: str
    balance: float
    currency: str = "PKR"
    status: str = "Active"
    last_updated: datetime = None
    
    def __post_init__(self):
        if self.last_updated is None:
            self.last_updated = datetime.now()


class AccountAgent:
    """
    Account Agent for handling all account-related queries.
    This agent is specialized in account management operations.
    """
    
    # Account type descriptions
    ACCOUNT_TYPES = {
        "savings": "Savings Account - Earn competitive interest on your savings",
        "current": "Current Account - For daily banking transactions",
        "fixed": "Fixed Deposit Account - Higher returns for fixed tenure",
        "salary": "Salary Account - Specially designed for salary earners",
        "student": "Student Account - Banking solutions for students"
    }
    
    def __init__(self):
        self.agent_name = "Account Specialist"
        self.specialization = ["account_balance", "account_statement", "transfer_money", "transaction_history"]
        
    def get_capabilities(self) -> str:
        """Get the capabilities of this agent"""
        return """
        Account Services I Can Help With:
        
        1. Account Balance Inquiry
           - Check current balance
           - Available funds
           - Account status
        
        2. Account Statements
           - Download statements
           - Transaction history
           - Monthly statements
        
        3. Money Transfers
           - Internal transfers
           - Inter-bank transfers
           - Bill payments
        
        4. Transaction Management
           - Transaction history
           - Search transactions
           - Export transactions
        
        5. Account Services
           - Account type information
           - Account upgrades
           - Account closure requests
        """
    
    def handle_balance_inquiry(self, account_number: str = None) -> Dict:
        """
        Handle account balance inquiry
        
        Args:
            account_number: Optional account number
            
        Returns:
            Dictionary with balance information
        """
        # In a real implementation, this would query a database
        return {
            "status": "success",
            "response": f"""
            Account Balance
            
            Account Number: {account_number if account_number else '****1234'}
            Account Type: Savings Account
            Current Balance: PKR 125,000.00
            Available Balance: PKR 120,000.00
            Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}
            
            Note: For accurate balance, please visit our ATM or online banking.
            """,
            "actions": ["view_detailed_balance", "mini_statement", "transfer_funds"]
        }
    
    def handle_statement_request(self, account_number: str, period: str = "monthly") -> Dict:
        """
        Handle account statement request
        
        Args:
            account_number: Account number
            period: Statement period (weekly, monthly, yearly)
            
        Returns:
            Dictionary with statement information
        """
        return {
            "status": "success",
            "response": f"""
            Account Statement
            
            Account: {account_number}
            Period: Last {period}
            Statement Date: {datetime.now().strftime('%Y-%m-%d')}
            
            Recent Transactions:
            1. ATM Withdrawal - PKR 10,000 - 2024-01-15
            2. Salary Credit - PKR 85,000 - 2024-01-01
            3. Bill Payment - PKR 5,000 - 2023-12-28
            4. POS Purchase - PKR 2,500 - 2023-12-25
            
            Total Credits: PKR 95,000.00
            Total Debits: PKR 18,500.00
            
            To download full statement, please visit online banking.
            """,
            "actions": ["download_pdf", "email_statement", "view_detailed"]
        }
    
    def handle_transfer_request(self, from_account: str, to_account: str, amount: float) -> Dict:
        """
        Handle money transfer request
        
        Args:
            from_account: Source account
            to_account: Destination account
            amount: Transfer amount
            
        Returns:
            Dictionary with transfer details
        """
        # Validate transfer amount
        if amount <= 0:
            return {
                "status": "error",
                "response": "Invalid transfer amount. Please enter a positive amount.",
                "actions": []
            }
        
        if amount > 100000:
            return {
                "status": "warning",
                "response": f"Large Transfer Alert: PKR {amount:,.2f}\n\nFor transfers above PKR 100,000, please verify through:\n1. OTP verification\n2. Security questions\n3. Branch verification",
                "actions": ["verify_otp", "proceed_transfer", "cancel"]
            }
        
        return {
            "status": "success",
            "response": f"""
            Transfer Request Received
            
            From Account: {from_account}
            To Account: {to_account}
            Amount: PKR {amount:,.2f}
            
            Transfer Type: Standard (1-2 business days)
            Charges: PKR 0 (Free within Bank)
            
            Please confirm to proceed with the transfer.
            """,
            "actions": ["confirm_transfer", "modify_details", "cancel"]
        }
    
    def handle_transaction_history(self, account_number: str, filters: Dict = None) -> Dict:
        """
        Handle transaction history request
        
        Args:
            account_number: Account number
            filters: Optional filters (date range, transaction type, etc.)
            
        Returns:
            Dictionary with transaction history
        """
        return {
            "status": "success",
            "response": """
            Transaction History
            
            Showing last 10 transactions:
            
            1. 2024-01-15 | ATM Withdrawal | -PKR 10,000
            2. 2024-01-14 | POS Purchase | -PKR 2,500
            3. 2024-01-12 | Bill Payment | -PKR 5,000
            4. 2024-01-10 | Transfer In | +PKR 15,000
            5. 2024-01-08 | Salary Credit | +PKR 85,000
            6. 2024-01-05 | POS Purchase | -PKR 1,200
            7. 2024-01-03 | Bank Transfer | -PKR 20,000
            8. 2024-01-02 | Interest Credit | +PKR 250
            9. 2023-12-30 | ATM Withdrawal | -PKR 15,000
            10. 2023-12-28 | POS Purchase | -PKR 3,000
            
            Use filters to narrow down your search.
            """,
            "actions": ["export_csv", "apply_filters", "view_graph"]
        }
    
    def route_query(self, query_type: str, params: Dict) -> Dict:
        """
        Route query to appropriate handler
        
        Args:
            query_type: Type of query
            params: Query parameters
            
        Returns:
            Handler response
        """
        handlers = {
            "account_balance": self.handle_balance_inquiry,
            "account_statement": self.handle_statement_request,
            "transfer_money": self.handle_transfer_request,
            "transaction_history": self.handle_transaction_history
        }
        
        handler = handlers.get(query_type)
        if handler:
            return handler(**params)
        
        return {
            "status": "error",
            "response": "I couldn't understand your request. Please try again.",
            "actions": []
        }
