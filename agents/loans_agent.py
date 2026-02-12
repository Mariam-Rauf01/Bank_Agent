"""
Loans Agent - Handoff Agent for Loan-related queries
Handles loan inquiries, applications, eligibility, and loan management.
"""

from typing import Dict, Optional
from dataclasses import dataclass
from datetime import datetime

@dataclass
class LoanInfo:
    """Data class for loan information"""
    loan_type: str
    principal_amount: float
    interest_rate: float
    tenure_months: int
    monthly_payment: float
    eligibility_score: int = 0
    status: str = "Pending"


class LoansAgent:
    """
    Loans Agent for handling all loan-related queries.
    This agent is specialized in loan products and applications.
    """
    
    # Available loan products
    LOAN_PRODUCTS = {
        "personal": {
            "name": "Personal Loan",
            "min_amount": 50000,
            "max_amount": 2000000,
            "min_rate": 12.0,
            "max_rate": 18.0,
            "max_tenure": 60,  # months
            "features": ["Quick approval", "No collateral", "Flexible tenure"]
        },
        "home": {
            "name": "Home Loan",
            "min_amount": 500000,
            "max_amount": 10000000,
            "min_rate": 8.0,
            "max_rate": 12.0,
            "max_tenure": 240,
            "features": ["Low interest rate", "Tax benefits", "Long tenure"]
        },
        "car": {
            "name": "Car Loan",
            "min_amount": 200000,
            "max_amount": 3000000,
            "min_rate": 10.0,
            "max_rate": 14.0,
            "max_tenure": 84,
            "features": ["Competitive rates", "Easy documentation", "Fast approval"]
        },
        "business": {
            "name": "Business Loan",
            "min_amount": 100000,
            "max_amount": 10000000,
            "min_rate": 14.0,
            "max_rate": 20.0,
            "max_tenure": 120,
            "features": ["Working capital", "Expansion", "Equipment financing"]
        },
        "education": {
            "name": "Education Loan",
            "min_amount": 50000,
            "max_amount": 5000000,
            "min_rate": 9.0,
            "max_rate": 12.0,
            "max_tenure": 180,
            "features": ["Study abroad", "Low rates", "Deferred payments"]
        }
    }
    
    def __init__(self):
        self.agent_name = "Loans Specialist"
        self.specialization = ["loan_inquiry", "loan_application", "loan_calculator", "loan_status"]
    
    def get_capabilities(self) -> str:
        """Get the capabilities of this agent"""
        return """
        Loan Services I Can Help With:
        
        1. Loan Products Information
           - Personal Loans
           - Home Loans (Mortgage)
           - Car/Auto Loans
           - Business Loans
           - Education Loans
        
        2. Loan Calculator
           - EMI calculations
           - Interest rate comparison
           - Tenure options
        
        3. Loan Eligibility
           - Eligibility check
           - Required documents
           - Credit score inquiry
        
        4. Loan Application
           - Apply for new loan
           - Track application status
           - Document submission
        
        5. Existing Loans
           - Loan balance inquiry
           - Prepayment options
           - Loan restructuring
        """
    
    def handle_loan_inquiry(self, loan_type: str = None) -> Dict:
        """
        Handle loan product inquiry
        
        Args:
            loan_type: Type of loan (personal, home, car, business, education)
            
        Returns:
            Dictionary with loan information
        """
        if loan_type and loan_type.lower() in self.LOAN_PRODUCTS:
            product = self.LOAN_PRODUCTS[loan_type.lower()]
            return {
                "status": "success",
                "response": f"""
                {product['name']}
                
                Loan Amount: PKR {product['min_amount']:,} - PKR {product['max_amount']:,}
                Interest Rate: {product['min_rate']}% - {product['max_rate']}% per annum
                Maximum Tenure: {product['max_tenure']} months
                
                Key Features:
                {"".join([f"- {feature}\n" for feature in product['features']])}
                
                Eligibility Criteria:
                - Minimum monthly income: PKR 30,000
                - Age: 21-65 years
                - Credit score: 650+
                
                Apply now and get approval within 48 hours!
                """,
                "actions": ["calculate_emi", "check_eligibility", "apply_now"]
            }
        
        # List all loan products
        products_list = "\n".join([
            f"- {info['name']}: PKR {info['min_amount']:,} - PKR {info['max_amount']:,}"
            for info in self.LOAN_PRODUCTS.values()
        ])
        
        return {
            "status": "success",
            "response": f"""
            Available Loan Products
            
            {products_list}
            
            For more details on any loan product, please specify the type.
            """,
            "actions": ["personal_loan", "home_loan", "car_loan", "business_loan", "education_loan"]
        }
    
    def handle_loan_calculator(self, loan_type: str, amount: float, tenure_months: int, 
                                rate: float = None) -> Dict:
        """
        Handle loan EMI calculation
        
        Args:
            loan_type: Type of loan
            amount: Loan amount
            tenure_months: Loan tenure in months
            rate: Interest rate (optional, uses default if not provided)
            
        Returns:
            Dictionary with EMI calculation
        """
        if loan_type.lower() not in self.LOAN_PRODUCTS:
            return {
                "status": "error",
                "response": "Invalid loan type. Please select from: personal, home, car, business, education",
                "actions": []
            }
        
        product = self.LOAN_PRODUCTS[loan_type.lower()]
        
        # Use provided rate or default to max rate
        annual_rate = rate if rate else product["max_rate"]
        monthly_rate = annual_rate / 12 / 100
        
        # EMI calculation formula: EMI = P x r x (1 + r)^n / ((1 + r)^n - 1)
        emi = amount * monthly_rate * (1 + monthly_rate) ** tenure_months
        emi = emi / ((1 + monthly_rate) ** tenure_months - 1)
        
        total_interest = (emi * tenure_months) - amount
        total_payment = amount + total_interest
        
        return {
            "status": "success",
            "response": f"""
            Loan Calculator Results
            
            Loan Type: {product['name']}
            Loan Amount: PKR {amount:,.2f}
            Interest Rate: {annual_rate}% per annum
            Tenure: {tenure_months} months ({tenure_months // 12} years)
            
            Monthly EMI: PKR {emi:,.2f}
            Total Interest: PKR {total_interest:,.2f}
            Total Payment: PKR {total_payment:,.2f}
            
            Amortization Schedule:
            Year 1: PKR {emi * 12:,.2f} (Principal: varies)
            Year 2: PKR {emi * 12:,.2f} (Principal: varies)
            
            Note: Actual EMI may vary based on final approval.
            """,
            "actions": ["recalculate", "apply_now", "compare_rates"]
        }
    
    def handle_eligibility_check(self, monthly_income: float, existing_emi: float = 0,
                                 age: int = None) -> Dict:
        """
        Check loan eligibility
        
        Args:
            monthly_income: Monthly income
            existing_emi: Existing monthly EMI commitments
            age: Applicant age
            
        Returns:
            Dictionary with eligibility assessment
        """
        # Basic eligibility criteria
        min_income = 30000
        max_emi_ratio = 0.4  # 40% of income can go to EMI
        
        if monthly_income < min_income:
            return {
                "status": "warning",
                "response": f"""
                Eligibility Assessment
                
                Your Monthly Income: PKR {monthly_income:,.2f}
                Minimum Required: PKR {min_income:,}
                
                Unfortunately, your income doesn't meet the minimum requirement.
                Suggestions:
                - Consider a lower loan amount
                - Apply with a co-applicant
                - Explore other banking options
                """,
                "actions": ["apply_with_coapplicant", "check_other_loans", "consult_advisor"]
            }
        
        # Calculate maximum affordable EMI
        max_affordable_emi = monthly_income * max_emi_ratio - existing_emi
        
        # Estimate eligibility score
        if monthly_income >= 100000:
            eligibility_score = 85
        elif monthly_income >= 50000:
            eligibility_score = 70
        else:
            eligibility_score = 55
        
        # Add points for age (21-35 is ideal)
        if age and 21 <= age <= 45:
            eligibility_score += 10
        elif age and 45 < age <= 60:
            eligibility_score += 5
        
        eligibility_score = min(eligibility_score, 100)
        
        # Estimate max loan amount based on EMI
        max_loan_amount = max_affordable_emi * 100  # Rough estimate
        
        return {
            "status": "success",
            "response": f"""
            Eligibility Assessment Results
            
            Your Profile:
            - Monthly Income: PKR {monthly_income:,.2f}
            - Existing EMI: PKR {existing_emi:,.2f}
            - Age: {age if age else 'Not specified'}
            
            Eligibility Score: {eligibility_score}/100
            Max Affordable EMI: PKR {max_affordable_emi:,.2f}
            Est. Max Loan Amount: PKR {min(max_loan_amount, 10000000):,.2f}
            
            Recommendation: {'Likely Eligible' if eligibility_score >= 60 else 'May Need Additional Documentation'}
            
            Next Steps:
            1. Complete online application
            2. Submit required documents
            3. Await approval (48-72 hours)
            """,
            "actions": ["apply_now", "view_required_docs", "calculate_loan"]
        }
    
    def handle_loan_application(self, loan_type: str, amount: float, 
                                tenure_months: int, personal_info: Dict) -> Dict:
        """
        Handle new loan application
        
        Args:
            loan_type: Type of loan
            amount: Loan amount requested
            tenure_months: Requested tenure
            personal_info: Personal information
            
        Returns:
            Dictionary with application confirmation
        """
        application_id = f"LN-{datetime.now().strftime('%Y%m%d')}-{id('') % 100000:05d}"
        
        return {
            "status": "success",
            "response": f"""
            Loan Application Submitted Successfully!
            
            Application ID: {application_id}
            
            Application Details:
            - Loan Type: {loan_type.title()} Loan
            - Amount Requested: PKR {amount:,.2f}
            - Tenure: {tenure_months} months
            
            Applicant Information:
            - Name: {personal_info.get('name', 'Not provided')}
            - CNIC: {personal_info.get('cnic', 'Not provided')}
            - Phone: {personal_info.get('phone', 'Not provided')}
            
            Required Documents:
            1. CNIC Copy
            2. Proof of Income (Salary slip/Business proof)
            3. Bank Statements (Last 6 months)
            4. photographs
            
            Next Steps:
            - Document Verification: 24-48 hours
            - Approval Decision: Within 5 business days
            - Disbursement: After approval
            
            Track your application using the Application ID.
            """,
            "actions": ["upload_documents", "track_application", "cancel_application"]
        }
    
    def handle_loan_status(self, application_id: str) -> Dict:
        """
        Check loan application status
        
        Args:
            application_id: Loan application ID
            
        Returns:
            Dictionary with application status
        """
        return {
            "status": "success",
            "response": f"""
            Loan Application Status
            
            Application ID: {application_id}
            
            Current Status: Under Review
            
            Timeline:
            - Application Submitted
            - Document Verification (In Progress)
            - Credit Assessment
            - Final Approval
            - Disbursement
            
            Expected Completion: 5-7 business days
            
            Our team will contact you if additional information is needed.
            """,
            "actions": ["contact_agent", "upload_documents", "cancel_application"]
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
            "loan_inquiry": self.handle_loan_inquiry,
            "loan_calculator": self.handle_loan_calculator,
            "eligibility_check": self.handle_eligibility_check,
            "loan_application": self.handle_loan_application,
            "loan_status": self.handle_loan_status
        }
        
        handler = handlers.get(query_type)
        if handler:
            return handler(**params)
        
        return {
            "status": "error",
            "response": "I couldn't understand your loan request. Please try again.",
            "actions": []
        }
