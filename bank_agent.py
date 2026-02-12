"""
Main Bank Agent - Orchestrates all banking operations
Handles user interactions, handoffs to specialized agents, and maintains context.
"""

from typing import Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json

from config import bank_config
from guardrails import InputGuardrails, OutputGuardrails, GuardrailResult, ValidationResult
from agents.account_agent import AccountAgent
from agents.loans_agent import LoansAgent
from agents.general_agent import GeneralAgent


@dataclass
class ConversationContext:
    """Maintains conversation context and state"""
    session_id: str
    user_id: Optional[str] = None
    current_agent: str = "main"
    intent: str = None
    entities: Dict = field(default_factory=dict)
    conversation_history: list = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    last_updated: datetime = field(default_factory=datetime.now)
    
    def add_to_history(self, role: str, message: str):
        """Add message to conversation history"""
        self.conversation_history.append({
            "role": role,
            "message": message,
            "timestamp": datetime.now().isoformat()
        })
        self.last_updated = datetime.now()


class BankAgent:
    """
    Main Bank Agent that orchestrates all banking operations.
    Acts as the entry point and handles handoffs to specialized agents.
    """
    
    def __init__(self):
        self.config = bank_config
        self.input_guardrails = InputGuardrails
        self.output_guardrails = OutputGuardrails
        
        # Initialize handoff agents
        self.account_agent = AccountAgent()
        self.loans_agent = LoansAgent()
        self.general_agent = GeneralAgent()
        
        # Agent routing mapping
        self.agent_routing = {
            "account_balance": ("account", self.account_agent),
            "account_statement": ("account", self.account_agent),
            "transfer_money": ("account", self.account_agent),
            "transaction_history": ("account", self.account_agent),
            "loan_inquiry": ("loans", self.loans_agent),
            "loan_application": ("loans", self.loans_agent),
            "credit_card": ("loans", self.loans_agent),
            "password_reset": ("general", self.general_agent),
            "branch_locator": ("general", self.general_agent),
            "general_inquiry": ("general", self.general_agent),
            "complaint": ("general", self.general_agent),
        }
    
    def get_welcome_message(self) -> str:
        """Get the welcome message for new users"""
        return f"""
        Welcome to {self.config.bank_name} Digital Assistant!
        
        {self.config.get_welcome_message()}
        
        {self.config.get_disclaimer()}
        
        How Can I Help You Today?
        
        - Accounts & Transactions
        - Loans & Financing
        - Cards & Services
        - Branch & ATM Locations
        - Complaints & Feedback
        
        Just describe what you need, and I'll connect you with the right specialist!
        """
    
    def get_help_message(self) -> str:
        """Get help message with available services"""
        return """
        Help & Available Services
        
        I'm here to assist you with various banking needs. Here's what I can help with:
        
        ====================
        ACCOUNT SERVICES
        ====================
        - Check account balance
        - View account statements
        - Transaction history
        - Transfer money
        - Account inquiries
        
        ====================
        LOAN SERVICES
        ====================
        - Personal loans
        - Home loans (mortgage)
        - Car loans
        - Business loans
        - Loan eligibility check
        - EMI calculator
        
        ====================
        CARD SERVICES
        ====================
        - Credit card inquiries
        - Card applications
        - Card features & benefits
        
        ====================
        GENERAL SERVICES
        ====================
        - Branch/ATM locations
        - Bank hours
        - Password/PIN reset
        - File complaints
        - General inquiries
        
        ====================
        SECURITY
        ====================
        - Report suspicious activity
        - Card blocking
        - Fraud reporting
        
        Just type your query naturally, and I'll assist you!
        """
    
    def process_message(self, user_input: str, context: ConversationContext = None) -> Dict:
        """
        Process user message through the complete pipeline
        
        Args:
            user_input: Raw user input
            context: Optional conversation context
            
        Returns:
            Dictionary with agent response and updated context
        """
        # Step 1: Input Validation (Guardrails)
        validation = self.input_guardrails.validate_input(user_input)
        
        if validation.status == GuardrailResult.FAILED:
            return {
                "success": False,
                "response": validation.message,
                "intent": "input_error",
                "actions": ["retry"],
                "context": context
            }
        
        # Step 2: Classify Intent
        intent = self.input_guardrails.classify_intent(validation.sanitized_input)
        
        # Step 3: Extract Entities
        entities = self.input_guardrails.extract_entities(validation.sanitized_input)
        
        # Create default context if None
        if context is None:
            context = self.create_context("default")
        
        # Step 4: Route to appropriate agent
        response = self._route_to_agent(intent, validation.sanitized_input, entities, context)
        
        # Step 5: Format output (Guardrails)
        formatted_response = self.output_guardrails.format_response(
            intent,
            response["response"],
            context={"reference": response.get("reference")}
        )
        
        # Step 6: Add disclaimer where appropriate
        if intent in ["account_balance", "transfer_money", "password_reset"]:
            formatted_response = self.output_guardrails.add_disclaimer(formatted_response)
        
        # Step 7: Validate output length
        is_valid, final_response = self.output_guardrails.validate_output_length(formatted_response)
        
        return {
            "success": response.get("status") == "success",
            "response": final_response,
            "intent": intent,
            "actions": response.get("actions", []),
            "handoff_agent": response.get("agent"),
            "context": context
        }
    
    def _route_to_agent(self, intent: str, user_input: str, entities: Dict, 
                        context: ConversationContext = None) -> Dict:
        """
        Route query to the appropriate handoff agent
        
        Args:
            intent: Classified user intent
            user_input: User input
            entities: Extracted entities
            context: Conversation context
            
        Returns:
            Response from the appropriate agent
        """
        # Get the appropriate agent
        agent_info = self.agent_routing.get(intent)
        
        if agent_info:
            agent_name, agent = agent_info
            return agent.route_query(self._get_query_type(intent), self._prepare_params(intent, entities, user_input))
        
        # Default to general agent for unknown intents
        return self.general_agent.route_query("general_inquiry", {"query": user_input})
    
    def _get_query_type(self, intent: str) -> str:
        """Map intent to query type for agents"""
        query_mapping = {
            "account_balance": "account_balance",
            "account_statement": "account_statement",
            "transfer_money": "transfer_money",
            "transaction_history": "transaction_history",
            "loan_inquiry": "loan_inquiry",
            "loan_application": "loan_application",
            "credit_card": "loan_inquiry",
            "password_reset": "password_reset",
            "branch_locator": "branch_locator",
            "general_inquiry": "general_inquiry",
            "complaint": "complaint"
        }
        return query_mapping.get(intent, "general_inquiry")
    
    def _prepare_params(self, intent: str, entities: Dict, user_input: str) -> Dict:
        """Prepare parameters for agent handlers"""
        params = {}
        
        # Account-related parameters
        if intent in ["account_balance", "account_statement", "transaction_history"]:
            params["account_number"] = entities.get("account_number") if entities else None
            
        if intent == "transfer_money":
            params["from_account"] = entities.get("account_number") if entities else None
            params["to_account"] = None  # Would need extraction
            params["amount"] = self._parse_amount(entities.get("amount") if entities else None)
            
        # Loan-related parameters
        if intent in ["loan_inquiry", "loan_application"]:
            params["loan_type"] = self._extract_loan_type(user_input)
            if intent == "loan_application":
                params["amount"] = self._parse_amount(entities.get("amount") if entities else None)
                params["tenure_months"] = 12  # Default
        
        # General inquiry parameters
        if intent in ["general_inquiry"]:
            params["query"] = user_input
        
        if intent == "password_reset":
            params["service"] = "online_banking"
        
        if intent == "branch_locator":
            params["location"] = user_input
        
        if intent == "complaint":
            params["category"] = self._extract_complaint_category(user_input)
            params["description"] = user_input
            params["priority"] = "normal"
        
        return params
    
    def _parse_amount(self, amount_str: str) -> float:
        """Parse amount string to float"""
        if not amount_str:
            return 0.0
        try:
            return float(amount_str.replace(",", ""))
        except ValueError:
            return 0.0
    
    def _extract_loan_type(self, user_input: str) -> str:
        """Extract loan type from user input"""
        input_lower = user_input.lower()
        
        if "home" in input_lower or "mortgage" in input_lower:
            return "home"
        elif "car" in input_lower or "auto" in input_lower:
            return "car"
        elif "business" in input_lower:
            return "business"
        elif "education" in input_lower or "student" in input_lower:
            return "education"
        else:
            return "personal"
    
    def _extract_complaint_category(self, user_input: str) -> str:
        """Extract complaint category from user input"""
        input_lower = user_input.lower()
        
        if "transaction" in input_lower or "money" in input_lower:
            return "Transaction Issue"
        elif "staff" in input_lower or "behavior" in input_lower:
            return "Service Complaint"
        elif "account" in input_lower:
            return "Account Issue"
        elif "card" in input_lower or "atm" in input_lower:
            return "Card/ATM Issue"
        else:
            return "General Complaint"
    
    def handle_handoff(self, from_agent: str, to_agent: str, context: Dict) -> str:
        """
        Handle handoff between agents
        
        Args:
            from_agent: Current agent name
            to_agent: Target agent name
            context: Context information
            
        Returns:
            Handoff message
        """
        agent_names = {
            "account": "Account Specialist",
            "loans": "Loans Specialist",
            "general": "General Banking Specialist"
        }
        
        return f"""
        Transferring you to {agent_names.get(to_agent, to_agent)}
        
        I'm handing over your query to a specialist who can better assist you.
        
        Previous context: {context.get('summary', 'General inquiry')}
        
        Please wait while I connect you...
        """
    
    def create_context(self, session_id: str) -> ConversationContext:
        """
        Create a new conversation context
        
        Args:
            session_id: Unique session identifier
            
        Returns:
            New ConversationContext instance
        """
        return ConversationContext(session_id=session_id)


# Example usage and demonstration
def demo():
    """Demonstrate the Bank Agent functionality"""
    agent = BankAgent()
    
    print("=" * 60)
    print("BANK AGENT - DEMONSTRATION")
    print("=" * 60)
    
    # Welcome message
    print("\n", agent.get_welcome_message())
    
    # Test queries
    test_queries = [
        "What's my account balance?",
        "I want to apply for a home loan",
        "Where is the nearest branch?",
        "I have a complaint about my transaction",
        "How do I reset my password?",
        "Show me recent transactions"
    ]
    
    print("\n" + "=" * 60)
    print("TESTING SAMPLE QUERIES")
    print("=" * 60)
    
    context = agent.create_context("demo-session")
    
    for i, query in enumerate(test_queries, 1):
        print(f"\nQuery {i}: {query}")
        print("-" * 40)
        result = agent.process_message(query, context)
        print(f"Intent: {result['intent']}")
        print(f"Response received: {len(result['response'])} characters")


if __name__ == "__main__":
    demo()
