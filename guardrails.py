"""
Guardrails Module for Bank Agent
Contains input validation and output control mechanisms.
"""

import re
from typing import Tuple, Optional, List
from dataclasses import dataclass
from enum import Enum

class GuardrailResult(Enum):
    """Enum for guardrail validation results"""
    PASSED = "passed"
    FAILED = "failed"
    WARNING = "warning"

@dataclass
class ValidationResult:
    """Result of input validation"""
    status: GuardrailResult
    message: str
    sanitized_input: Optional[str] = None
    confidence: float = 1.0

class InputGuardrails:
    """Input validation and sanitization for bank queries"""
    
    # Patterns for detecting potentially harmful inputs
    INJECTION_PATTERNS = [
        r"(?i)(select|insert|update|delete|drop|create|alter)",
        r"(--|;|/\*|\*/|@@|@|char\(|nchar\(|varchar\(|nvarchar\()",
        r"(\$|\{|\}|script|javascript|vbscript)",
        r"(on\w+=|expression\()",
        r"(union|order by|group by|having|limit|offset)"
    ]
    
    # Patterns for PII detection
    PII_PATTERNS = {
        "credit_card": r"\b(?:\d[ -]*?){13,16}\b",
        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b",
        "phone": r"\b\+?[0-9]{10,15}\b",
        "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
        "account_number": r"\b\d{8,14}\b"
    }
    
    # Sensitive keywords that should trigger warnings
    SENSITIVE_KEYWORDS = [
        "password", "pin", "otp", "cvv", "cvv2", "cvc",
        "social security", "mother's maiden name",
        "credit card number", "full card number"
    ]
    
    @classmethod
    def validate_input(cls, user_input: str) -> ValidationResult:
        """
        Validate user input for security and format
        
        Args:
            user_input: Raw user input string
            
        Returns:
            ValidationResult with status and sanitized input
        """
        if not user_input:
            return ValidationResult(
                status=GuardrailResult.FAILED,
                message="Input cannot be empty. Please provide a valid query."
            )
        
        # Check for empty or whitespace-only input
        if not user_input.strip():
            return ValidationResult(
                status=GuardrailResult.FAILED,
                message="Input contains only whitespace. Please provide a valid query."
            )
        
        # Check minimum length
        if len(user_input.strip()) < 3:
            return ValidationResult(
                status=GuardrailResult.FAILED,
                message="Input is too short. Please provide a more detailed query."
            )
        
        # Check maximum length
        if len(user_input) > 500:
            return ValidationResult(
                status=GuardrailResult.FAILED,
                message="Input is too long. Please shorten your query."
            )
        
        # Check for SQL injection patterns
        for pattern in cls.INJECTION_PATTERNS:
            if re.search(pattern, user_input):
                return ValidationResult(
                    status=GuardrailResult.FAILED,
                    message="Invalid characters detected. Please rephrase your query."
                )
        
        # Sanitize input
        sanitized = cls._sanitize_input(user_input)
        
        # Check for sensitive data exposure attempts
        for keyword in cls.SENSITIVE_KEYWORDS:
            if keyword in user_input.lower():
                return ValidationResult(
                    status=GuardrailResult.WARNING,
                    message="For security reasons, please don't share sensitive information like passwords or PINs.",
                    sanitized_input=sanitized,
                    confidence=0.8
                )
        
        return ValidationResult(
            status=GuardrailResult.PASSED,
            message="Input validated successfully",
            sanitized_input=sanitized,
            confidence=1.0
        )
    
    @classmethod
    def _sanitize_input(cls, user_input: str) -> str:
        """Sanitize user input by removing potentially harmful characters"""
        # Remove control characters
        sanitized = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', user_input)
        # Normalize whitespace
        sanitized = re.sub(r'\s+', ' ', sanitized)
        # Remove potential HTML/script tags
        sanitized = re.sub(r'<[^>]+>', '', sanitized)
        return sanitized.strip()
    
    @classmethod
    def detect_pii(cls, user_input: str) -> List[str]:
        """
        Detect potential PII in user input
        
        Args:
            user_input: User input string
            
        Returns:
            List of detected PII types
        """
        detected = []
        for pii_type, pattern in cls.PII_PATTERNS.items():
            if re.search(pattern, user_input):
                detected.append(pii_type)
        return detected
    
    @classmethod
    def classify_intent(cls, user_input: str) -> Optional[str]:
        """
        Classify user intent based on input
        
        Args:
            user_input: User input string
            
        Returns:
            Classified intent string or None
        """
        input_lower = user_input.lower()
        
        intent_patterns = {
            "account_balance": [
                "balance", "account balance", "how much", "available funds",
                "current balance", "check balance", "account status"
            ],
            "account_statement": [
                "statement", "transaction history", "recent transactions",
                "account activity", "monthly statement", "transaction details"
            ],
            "transfer_money": [
                "transfer", "send money", "wire transfer", "funds transfer",
                "payment to", "transfer funds", "transfer money"
            ],
            "loan_inquiry": [
                "loan", "interest rate", "loan calculator", "loan eligibility",
                "home loan", "personal loan", "business loan", "car loan"
            ],
            "loan_application": [
                "apply for loan", "loan application", "request loan",
                "apply loan", "new loan"
            ],
            "credit_card": [
                "credit card", "card application", "card limit", "card statement",
                "credit card charges", "card fees", "debit card"
            ],
            "password_reset": [
                "password", "reset password", "forgot password", "change password",
                "pin reset", "reset pin", "locked out"
            ],
            "branch_locator": [
                "branch", "atm", "location", "nearest branch", "find branch",
                "atm near", "bank location"
            ],
            "general_inquiry": [
                "hours", "services", "banking hours", "contact", "help",
                "information", "what can you do"
            ],
            "complaint": [
                "complaint", "issue", "problem", "not satisfied", "complain",
                "dispute", "wrong transaction"
            ]
        }
        
        for intent, patterns in intent_patterns.items():
            for pattern in patterns:
                if pattern in input_lower:
                    return intent
        
        return "general_inquiry"
    
    @classmethod
    def extract_entities(cls, user_input: str) -> dict:
        """
        Extract relevant entities from user input
        
        Args:
            user_input: User input string
            
        Returns:
            Dictionary of extracted entities
        """
        entities = {
            "account_number": None,
            "amount": None,
            "date": None,
            "recipient": None
        }
        
        # Extract account numbers (8-14 digits)
        account_match = re.search(r'\b(\d{8,14})\b', user_input)
        if account_match:
            entities["account_number"] = account_match.group(1)
        
        # Extract monetary amounts
        amount_patterns = [
            r'rs\.?\s*(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'rupees?\s*(\d+(?:,\d{3})*(?:\.\d{2})?)',
            r'(\d+(?:,\d{3})*(?:\.\d{2})?)\s*rs\.?',
            r'pkr\s*(\d+(?:,\d{3})*(?:\.\d{2})?)'
        ]
        
        for pattern in amount_patterns:
            amount_match = re.search(pattern, user_input, re.IGNORECASE)
            if amount_match:
                entities["amount"] = amount_match.group(1)
                break
        
        # Extract date patterns
        date_patterns = [
            r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'(\d{4}[/-]\d{1,2}[/-]\d{1,2})',
            r'(today|yesterday|last week|last month)'
        ]
        
        for pattern in date_patterns:
            date_match = re.search(pattern, user_input, re.IGNORECASE)
            if date_match:
                entities["date"] = date_match.group(1)
                break
        
        return entities


class OutputGuardrails:
    """Output control and formatting for bank responses"""
    
    # Response templates for different intent types
    RESPONSE_TEMPLATES = {
        "account_balance": {
            "prefix": "Account Balance Information",
            "template": "Your current account balance is: {balance}",
            "suffix": "\n\nFor security, please don't share this information with others."
        },
        "account_statement": {
            "prefix": "Account Statement",
            "template": "Here's your requested account statement:",
            "suffix": "\n\nPlease review all transactions carefully."
        },
        "transfer_money": {
            "prefix": "Money Transfer",
            "template": "Processing your transfer request: {details}",
            "suffix": "\n\nPlease verify all details before confirming."
        },
        "loan_inquiry": {
            "prefix": "Loan Information",
            "template": "Regarding your loan inquiry: {details}",
            "suffix": "\n\nTo apply, please visit your nearest branch or apply online."
        },
        "loan_application": {
            "prefix": "Loan Application",
            "template": "Your loan application has been initiated: {details}",
            "suffix": "\n\nOur team will contact you within 24-48 hours."
        },
        "credit_card": {
            "prefix": "Credit Card Services",
            "template": "Here's information about your credit card: {details}",
            "suffix": "\n\nRemember to pay your bills on time to maintain a good credit score."
        },
        "password_reset": {
            "prefix": "Password/PIN Services",
            "template": "For password/PIN reset: {details}",
            "suffix": "\n\nFor your security, please complete the verification process."
        },
        "branch_locator": {
            "prefix": "Branch/ATM Locator",
            "template": "Here's the branch/ATM information: {details}",
            "suffix": "\n\nPlease check current operating hours before visiting."
        },
        "complaint": {
            "prefix": "Complaint Registration",
            "template": "We've registered your complaint: {details}",
            "suffix": "\n\nOur customer service team will address this within 48 hours."
        },
        "general_inquiry": {
            "prefix": "General Information",
            "template": "{details}",
            "suffix": ""
        }
    }
    
    # Information that should be masked in responses
    MASKING_PATTERNS = {
        "account_number": lambda x: f"****{x[-4:]}" if len(x) >= 4 else "****",
        "card_number": lambda x: f"****-****-****-{x[-4:]}" if len(x) >= 4 else "****-****-****-****",
        "phone": lambda x: f"****{x[-4:]}" if len(x) >= 4 else "****",
        "email": lambda x: f"{x[0]}****@{x.split('@')[1]}" if '@' in x else "****@****"
    }
    
    @classmethod
    def format_response(cls, intent: str, content: str, context: dict = None) -> str:
        """
        Format response based on intent with proper structure
        
        Args:
            intent: Classified user intent
            content: Main response content
            context: Additional context for formatting
            
        Returns:
            Formatted response string
        """
        template = cls.RESPONSE_TEMPLATES.get(intent, cls.RESPONSE_TEMPLATES["general_inquiry"])
        
        # Apply template
        response = f"{template['prefix']}\n\n"
        if "{details}" in template['template'] or "{balance}" in template['template']:
            formatted_content = template['template'].replace("{details}", content).replace("{balance}", content)
        else:
            formatted_content = f"{template['template']}\n\n{content}"
        
        response += formatted_content
        response += template['suffix']
        
        # Add context if provided
        if context and "reference" in context:
            response += f"\n\nReference ID: {context['reference']}"
        
        return response
    
    @classmethod
    def mask_sensitive_data(cls, response: str) -> str:
        """
        Mask sensitive data in responses
        
        Args:
            response: Original response string
            
        Returns:
            Response with sensitive data masked
        """
        masked = response
        
        # Mask full account numbers
        masked = re.sub(r'\b\d{8,14}\b', lambda m: cls.MASKING_PATTERNS["account_number"](m.group()), masked)
        
        # Mask full card numbers
        masked = re.sub(r'\b(?:\d[ -]*?){13,16}\b', 
                       lambda m: cls.MASKING_PATTERNS["card_number"](re.sub(r'[ -]', '', m.group())), masked)
        
        return masked
    
    @classmethod
    def add_disclaimer(cls, response: str) -> str:
        """
        Add security disclaimer to responses where appropriate
        
        Args:
            response: Original response string
            
        Returns:
            Response with disclaimer added
        """
        disclaimer = """
        
---
⚠️ Security Reminder:
- Never share your PIN, passwords, or OTP with anyone
- Always verify you're on our official channels
- Report suspicious activity immediately
"""
        return response + disclaimer
    
    @classmethod
    def validate_output_length(cls, response: str, max_chars: int = 2000) -> Tuple[bool, str]:
        """
        Validate output length and truncate if necessary
        
        Args:
            response: Response string
            max_chars: Maximum allowed characters
            
        Returns:
            Tuple of (is_valid, processed_response)
        """
        if len(response) <= max_chars:
            return True, response
        
        # Truncate with ellipsis
        truncated = response[:max_chars - 100] + "\n\n[Response truncated for brevity]"
        return False, truncated
