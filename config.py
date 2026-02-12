"""
Bank Agent Configuration Module
Contains all configuration settings for the Bank Agent system.
"""

import os
from dataclasses import dataclass
from typing import List

@dataclass
class BankConfig:
    """Main configuration class for Bank Agent"""
    
    # API Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    model: str = "gpt-4"
    temperature: float = 0.3
    max_tokens: int = 1000
    
    # Bank Context
    bank_name: str = "Bank Agent"
    bank_address: str = "123 Financial District"
    bank_phone: str = "+92-21-12345678"
    bank_email: str = "support@bankagent.com"
    bank_website: str = "www.bankagent.com"
    
    # Operating Hours
    operating_hours: str = "Mon-Fri: 9:00 AM - 5:00 PM"
    timezone: str = "Asia/Karachi"
    
    # Guardrail Settings
    max_input_length: int = 500
    min_input_length: int = 3
    allowed_intents: List[str] = None
    
    def __post_init__(self):
        self.allowed_intents = [
            "account_balance",
            "account_statement",
            "transfer_money",
            "loan_inquiry",
            "loan_application",
            "credit_card",
            "password_reset",
            "branch_locator",
            "general_inquiry",
            "complaint",
            "transaction_history"
        ]
    
    def get_welcome_message(self) -> str:
        """Get the welcome message for the bank"""
        return f"""
        Welcome to {self.bank_name}!
        
        We're here to help you with all your banking needs.
        
        Bank Details:
        - Address: {self.bank_address}
        - Phone: {self.bank_phone}
        - Email: {self.bank_email}
        - Website: {self.bank_website}
        - Operating Hours: {self.operating_hours} ({self.timezone})
        
        How can we assist you today?
        """
    
    def get_disclaimer(self) -> str:
        """Get the standard disclaimer message"""
        return """
        [SECURITY NOTICE]
        - Never share your PIN, passwords, or OTP with anyone
        - Our bank will never ask for your credentials via phone/email
        - Always verify you're on our official website
        
        For your security, please ensure you're using our official channels.
        """

# Create global config instance
bank_config = BankConfig()
