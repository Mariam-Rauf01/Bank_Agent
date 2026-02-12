"""
General Agent - Handoff Agent for General Banking Queries
Handles general inquiries, complaints, branch information, and miscellaneous services.
"""

from typing import Dict, Optional
from dataclasses import dataclass
from datetime import datetime

@dataclass
class ComplaintInfo:
    """Data class for complaint information"""
    complaint_id: str
    category: str
    description: str
    status: str = "Registered"
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()


class GeneralAgent:
    """
    General Agent for handling general banking queries.
    This agent handles complaints, general inquiries, and miscellaneous services.
    """
    
    # Bank services information
    SERVICES = {
        "personal_banking": [
            "Savings Accounts",
            "Current Accounts",
            "Fixed Deposits",
            "Personal Loans",
            "Credit Cards"
        ],
        "business_banking": [
            "Business Accounts",
            "Business Loans",
            "Merchant Services",
            "Payroll Solutions",
            "Corporate Cards"
        ],
        "digital_banking": [
            "Online Banking",
            "Mobile App",
            "SMS Banking",
            "Bill Payments",
            "Quick Transfer"
        ]
    }
    
    def __init__(self):
        self.agent_name = "General Banking Specialist"
        self.specialization = [
            "general_inquiry", "complaint", "branch_locator", 
            "password_reset", "feedback", "technical_support"
        ]
    
    def get_capabilities(self) -> str:
        """Get the capabilities of this agent"""
        return """
        General Banking Services I Can Help With:
        
        1. General Information
           - Bank hours and locations
           - Contact information
           - Service overview
           - FAQ
        
        2. Account Services
           - Password/PIN reset
           - Account unlocking
           - Statement requests
        
        3. Complaints & Feedback
           - File a complaint
           - Track complaint status
           - Provide feedback
           - Escalation requests
        
        4. Branch & ATM
           - Find nearest branch
           - ATM locations
           - Branch hours
           - Services available at branch
        
        5. Technical Support
           - Login issues
           - Transaction problems
           - App support
           - Security concerns
        """
    
    def handle_general_inquiry(self, query: str) -> Dict:
        """
        Handle general banking inquiries
        
        Args:
            query: User's general inquiry
            
        Returns:
            Dictionary with response
        """
        query_lower = query.lower()
        
        # Check for common inquiries
        if "hours" in query_lower or "timing" in query_lower:
            return {
                "status": "success",
                "response": """
                Bank Operating Hours
                
                Main Branches:
                - Monday - Friday: 9:00 AM - 5:00 PM
                - Saturday: 9:00 AM - 1:00 PM
                - Sunday: Closed
                
                ATMs:
                - Available 24/7
                
                Digital Banking:
                - Available 24/7
                
                Customer Care:
                - 24/7 Helpline: +92-21-12345678
                - Email: support@bankagent.com
                """,
                "actions": ["find_branch", "contact_us", "online_banking"]
            }
        
        if "contact" in query_lower or "phone" in query_lower or "email" in query_lower:
            return {
                "status": "success",
                "response": """
                Contact Information
                
                Bank Agent Customer Care
                
                Phone:
                - Helpline: +92-21-12345678
                - Toll-free: 0800-BANK
                
                Email:
                - General: support@bankagent.com
                - Complaints: complaints@bankagent.com
                - Loans: loans@bankagent.com
                
                Head Office:
                123 Financial District
                
                Website: www.bankagent.com
                
                Mobile App: Bank Agent Mobile
                """,
                "actions": ["call_helpline", "send_email", "visit_website"]
            }
        
        if "fees" in query_lower or "charges" in query_lower or "rate" in query_lower:
            return {
                "status": "success",
                "response": """
                Banking Charges & Fees
                
                Account Maintenance:
                - Savings Account: PKR 100/month (waived with PKR 10,000 minimum balance)
                - Current Account: PKR 200/month
                
                ATM Transactions:
                - Bank ATM: Free
                - Other Bank ATM: PKR 18/transaction
                
                Digital Banking:
                - Online Banking: Free
                - Mobile App: Free
                - SMS Alerts: PKR 50/month
                
                Fund Transfers:
                - Intra-bank: Free
                - Inter-bank (IBFT): PKR 0-200 depending on amount
                
                For detailed fee schedule, please visit our website.
                """,
                "actions": ["download_fee_schedule", "online_banking", "contact_us"]
            }
        
        return {
            "status": "success",
            "response": """
            How Can I Help You?
            
            I'm here to assist with all your banking needs. You can ask me about:
            
            - Account balances and transactions
            - Loan products and applications
            - Branch and ATM locations
            - Banking hours and contact information
            - Filing complaints or providing feedback
            
            Please describe your query in more detail.
            """,
            "actions": ["account_help", "loan_help", "find_branch", "contact_us"]
        }
    
    def handle_complaint(self, category: str, description: str, priority: str = "normal") -> Dict:
        """
        Handle complaint registration
        
        Args:
            category: Complaint category
            description: Complaint description
            priority: Priority level (low, normal, high, urgent)
            
        Returns:
            Dictionary with complaint confirmation
        """
        complaint_id = f"CM-{datetime.now().strftime('%Y%m%d')}-{id('') % 100000:05d}"
        
        # Priority-based response
        priority_indicators = {
            "urgent": "URGENT",
            "high": "HIGH",
            "normal": "NORMAL",
            "low": "LOW"
        }
        
        indicator = priority_indicators.get(priority, "NORMAL")
        
        return {
            "status": "success",
            "response": f"""
            Complaint Registered Successfully
            
            Complaint ID: {complaint_id}
            Category: {category}
            Priority: {indicator}
            Status: Registered
            
            Your Complaint:
            {description}
            
            Complaint Timeline:
            - Complaint Received
            - Under Review (Expected: 24-48 hours)
            - Resolution (Expected: 5-7 business days)
            
            We appreciate your feedback and will work to resolve your issue promptly.
            
            For urgent matters, please call our 24/7 helpline.
            """,
            "actions": ["track_complaint", "add_details", "escalate", "close_complaint"]
        }
    
    def handle_complaint_status(self, complaint_id: str) -> Dict:
        """
        Check complaint status
        
        Args:
            complaint_id: Complaint ID
            
        Returns:
            Dictionary with complaint status
        """
        return {
            "status": "success",
            "response": f"""
            Complaint Status
            
            Complaint ID: {complaint_id}
            
            Current Status: In Progress
            
            Complaint Timeline:
            - Registered: [Date]
            - Under Review: [Date] (In Progress)
            - Investigation: Pending
            - Resolution: Pending
            - Closure: Pending
            
            Last Update: Today
            
            If you have additional information, please provide it.
            Our team is working on your complaint.
            """,
            "actions": ["add_information", "escalate", "close_ticket"]
        }
    
    def handle_branch_locator(self, location: str = None, service: str = None) -> Dict:
        """
        Handle branch/ATM locator query
        
        Args:
            location: Location to search
            service: Specific service needed
            
        Returns:
            Dictionary with branch/ATM information
        """
        # Sample branch data
        branches = [
            {
                "name": "Main Branch",
                "address": "123 Financial District",
                "phone": "+92-21-12345678",
                "hours": "Mon-Fri: 9AM-5PM, Sat: 9AM-1PM",
                "services": ["All Services", "Loans", "Accounts", "Safe Deposit"],
                "atm": True
            },
            {
                "name": "Lahore Branch",
                "address": "456 Mall Road, Lahore",
                "phone": "+92-42-98765432",
                "hours": "Mon-Fri: 9AM-5PM, Sat: 9AM-1PM",
                "services": ["All Services", "Loans"],
                "atm": True
            },
            {
                "name": "Islamabad Branch",
                "address": "789 Blue Area, Islamabad",
                "phone": "+92-51-55555555",
                "hours": "Mon-Fri: 9AM-5PM",
                "services": ["All Services", "Corporate Banking"],
                "atm": True
            }
        ]
        
        return {
            "status": "success",
            "response": f"""
            Nearest Branches & ATMs
            
            {chr(10).join([f'''
            - {branch['name']}
              Address: {branch['address']}
              Phone: {branch['phone']}
              Hours: {branch['hours']}
              Services: {', '.join(branch['services'])}
              ATM: {'Available' if branch['atm'] else 'Not Available'}
            ''' for branch in branches])}
            
            To find more branches near you:
            - Visit www.bankagent.com/locations
            - Use our Mobile App
            - Call 0800-BANK
            """,
            "actions": ["get_directions", "book_appointment", "find_atm", "view_all_branches"]
        }
    
    def handle_password_reset(self, service: str = "online_banking") -> Dict:
        """
        Handle password/PIN reset requests
        
        Args:
            service: Service for which to reset password
            
        Returns:
            Dictionary with reset instructions
        """
        return {
            "status": "success",
            "response": """
            Password/PIN Reset Options
            
            For your security, please complete verification:
            
            Option 1: Online Banking
            1. Visit www.bankagent.com
            2. Click "Forgot Password"
            3. Enter CNIC and Account Number
            4. Verify with OTP sent to registered mobile
            5. Create new password
            
            Option 2: Mobile App
            1. Open Bank Agent Mobile App
            2. Click "Forgot Password"
            3. Complete biometric verification
            4. Set new password
            
            Option 3: Visit Branch
            1. Visit nearest Bank Agent branch
            2. Fill password reset form
            3. Provide CNIC and proof of account
            4. Reset within 24 hours
            
            Important Security Notes:
            - Never share OTP with anyone
            - Bank never asks for password via phone
            - Use strong, unique passwords
            """,
            "actions": ["reset_online", "reset_mobile", "visit_branch", "contact_support"]
        }
    
    def handle_feedback(self, feedback_type: str, message: str) -> Dict:
        """
        Handle customer feedback
        
        Args:
            feedback_type: Type of feedback
            message: Feedback message
            
        Returns:
            Dictionary with feedback confirmation
        """
        feedback_id = f"FB-{datetime.now().strftime('%Y%m%d')}-{id('') % 100000:05d}"
        
        return {
            "status": "success",
            "response": f"""
            Thank You for Your Feedback!
            
            Feedback ID: {feedback_id}
            Type: {feedback_type}
            
            We appreciate you taking the time to share your thoughts.
            
            Your feedback helps us improve our services.
            We'll review your submission and take appropriate action.
            
            If you'd like to be contacted regarding this feedback, 
            please let us know.
            """,
            "actions": ["submit_more", "track_feedback", "contact_us"]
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
            "general_inquiry": self.handle_general_inquiry,
            "complaint": self.handle_complaint,
            "complaint_status": self.handle_complaint_status,
            "branch_locator": self.handle_branch_locator,
            "password_reset": self.handle_password_reset,
            "feedback": self.handle_feedback
        }
        
        handler = handlers.get(query_type)
        if handler:
            return handler(**params)
        
        return {
            "status": "error",
            "response": "I couldn't understand your request. Please try again.",
            "actions": []
        }
