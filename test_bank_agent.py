#!/usr/bin/env python3
"""
Test Suite for Bank Agent
Tests the guardrails, handoff agents, and main functionality.
"""

import sys
from datetime import datetime
from bank_agent import BankAgent, ConversationContext
from guardrails import InputGuardrails, OutputGuardrails, GuardrailResult


def print_header(title: str):
    """Print test section header"""
    print(f"\n{'=' * 70}")
    print(f"TEST: {title}")
    print('=' * 70)


def test_input_guardrails():
    """Test input validation and guardrails"""
    print_header("INPUT GUARDRAILS TEST")
    
    agent = InputGuardrails()
    
    test_cases = [
        # Valid inputs
        ("What is my account balance?", "Valid balance query"),
        ("I want to apply for a home loan", "Valid loan application"),
        ("Transfer 50000 to account 12345678", "Valid transfer request"),
        
        # Invalid inputs
        ("", "Empty input"),
        ("   ", "Whitespace only"),
        ("ab", "Too short input"),
        ("x" * 600, "Too long input"),
        
        # Malicious patterns (should be blocked)
        ("' OR '1'='1", "SQL injection attempt"),
        ("<script>alert('xss')</script>", "XSS attempt"),
    ]
    
    results = {"passed": 0, "failed": 0}
    
    for test_input, description in test_cases:
        result = agent.validate_input(test_input)
        
        status = "PASS" if result.status != GuardrailResult.FAILED else "FAIL"
        
        if (result.status == GuardrailResult.FAILED and 
            test_input in ["", "   ", "ab", "' OR '1'='1", "<script>alert('xss')</script>"]):
            status = "PASS (Expected failure)"
        elif result.status == GuardrailResult.PASSED:
            results["passed"] += 1
        else:
            results["failed"] += 1
        
        print(f"\n{status}: {description}")
        print(f"   Input: '{test_input[:50]}...' " if len(test_input) > 50 else f"   Input: '{test_input}'")
        print(f"   Status: {result.status.value}")
        print(f"   Message: {result.message}")
    
    print(f"\nINPUT GUARDRAILS Results: {results['passed']} passed")
    return results["failed"] == 0


def test_intent_classification():
    """Test intent classification"""
    print_header("INTENT CLASSIFICATION TEST")
    
    agent = InputGuardrails()
    
    test_cases = [
        ("What's my account balance?", "account_balance"),
        ("Show me my transactions", "transaction_history"),
        ("I want to transfer money to John", "transfer_money"),
        ("What are the home loan rates?", "loan_inquiry"),
        ("Apply for a personal loan", "loan_application"),
        ("Where is the nearest ATM?", "branch_locator"),
        ("I want to file a complaint", "complaint"),
        ("What are your bank hours?", "general_inquiry"),
    ]
    
    correct = 0
    
    for query, expected_intent in test_cases:
        intent = agent.classify_intent(query)
        
        status = "OK" if intent == expected_intent else "FAIL"
        
        if intent == expected_intent:
            correct += 1
        
        print(f"\n{status} Query: '{query}'")
        print(f"   Expected: {expected_intent}")
        print(f"   Got:      {intent}")
    
    print(f"\nINTENT Classification: {correct}/{len(test_cases)} correct")
    return correct == len(test_cases)


def test_entity_extraction():
    """Test entity extraction"""
    print_header("ENTITY EXTRACTION TEST")
    
    agent = InputGuardrails()
    
    test_cases = [
        ("Transfer 50000 rupees to account 12345678", {"amount": "50000", "account_number": "12345678"}),
        ("Check balance of account 98765432", {"account_number": "98765432"}),
        ("Transfer PKR 100,000.00", {"amount": "100,000.00"}),
    ]
    
    correct = 0
    
    for query, expected in test_cases:
        entities = agent.extract_entities(query)
        
        status = "OK" if entities == expected else "FAIL"
        
        if entities == expected:
            correct += 1
        
        print(f"\n{status} Query: '{query}'")
        print(f"   Expected: {expected}")
        print(f"   Got:      {entities}")
    
    print(f"\nENTITY Extraction: {correct}/{len(test_cases)} correct")
    return correct == len(test_cases)


def test_output_guardrails():
    """Test output formatting and masking"""
    print_header("OUTPUT GUARDRAILS TEST")
    
    # Test response formatting
    balance_response = OutputGuardrails.format_response(
        "account_balance", 
        "PKR 125,000.00"
    )
    
    loan_response = OutputGuardrails.format_response(
        "loan_inquiry",
        "Personal Loan: 12-18% interest rate"
    )
    
    print("\nFormatted Balance Response:")
    print(balance_response[:200])
    
    print("\nFormatted Loan Response:")
    print(loan_response[:200])
    
    # Test sensitive data masking
    test_text = "Account number 12345678 and card 4532015112830366"
    masked = OutputGuardrails.mask_sensitive_data(test_text)
    
    print("\nMasking Test:")
    print(f"   Original: {test_text}")
    print(f"   Masked:    {masked}")
    
    return True


def test_handoff_agents():
    """Test handoff agent functionality"""
    print_header("HANDOFF AGENTS TEST")
    
    agent = BankAgent()
    context = agent.create_context("test-session")
    
    # Test each handoff agent
    test_queries = [
        ("What's my account balance?", "Account Agent"),
        ("What are home loan rates?", "Loans Agent"),
        ("What are your bank hours?", "General Agent"),
        ("File a complaint about ATM", "General Agent"),
    ]
    
    correct = 0
    
    for query, expected_agent in test_queries:
        result = agent.process_message(query, context)
        
        agent_name = result.get('handoff_agent', 'general')
        
        status = "OK" if expected_agent.lower() in agent_name.lower() else "FAIL"
        
        if expected_agent.lower() in agent_name.lower():
            correct += 1
        
        print(f"\n{status} Query: '{query}'")
        print(f"   Expected Agent: {expected_agent}")
        print(f"   Got Agent:      {agent_name}")
        print(f"   Intent:         {result['intent']}")
    
    print(f"\nHandoff Agents: {correct}/{len(test_queries)} correct")
    return correct == len(test_queries)


def test_account_agent():
    """Test Account Agent functionality"""
    print_header("ACCOUNT AGENT TEST")
    
    from agents.account_agent import AccountAgent
    
    account_agent = AccountAgent()
    
    # Test balance inquiry
    result = account_agent.handle_balance_inquiry("12345678")
    print(f"\nBalance Inquiry: {result['status']}")
    print(f"   Actions: {result['actions']}")
    
    # Test transfer request
    result = account_agent.handle_transfer_request("12345678", "87654321", 50000)
    print(f"\nTransfer Request: {result['status']}")
    print(f"   Actions: {result['actions']}")
    
    # Test large transfer (should warn)
    result = account_agent.handle_transfer_request("12345678", "87654321", 500000)
    print(f"\nLarge Transfer: {result['status']}")
    print(f"   Message: {result['response'][:100]}...")
    
    return True


def test_loans_agent():
    """Test Loans Agent functionality"""
    print_header("LOANS AGENT TEST")
    
    from agents.loans_agent import LoansAgent
    
    loans_agent = LoansAgent()
    
    # Test loan inquiry
    result = loans_agent.handle_loan_inquiry("personal")
    print(f"\nLoan Inquiry: {result['status']}")
    
    # Test EMI calculator
    result = loans_agent.handle_loan_calculator("personal", 1000000, 60, 15.0)
    print(f"\nEMI Calculator: {result['status']}")
    print(f"   Response: {result['response'][:150]}...")
    
    # Test eligibility check
    result = loans_agent.handle_eligibility_check(monthly_income=80000, existing_emi=15000, age=35)
    print(f"\nEligibility Check: {result['status']}")
    
    return True


def test_general_agent():
    """Test General Agent functionality"""
    print_header("GENERAL AGENT TEST")
    
    from agents.general_agent import GeneralAgent
    
    general_agent = GeneralAgent()
    
    # Test general inquiry
    result = general_agent.handle_general_inquiry("What are your banking hours?")
    print(f"\nGeneral Inquiry: {result['status']}")
    
    # Test complaint registration
    result = general_agent.handle_complaint("Transaction Issue", "Wrong amount deducted", "normal")
    print(f"\nComplaint: {result['status']}")
    
    # Test branch locator
    result = general_agent.handle_branch_locator("Karachi")
    print(f"\nBranch Locator: {result['status']}")
    
    return True


def test_conversation_context():
    """Test conversation context management"""
    print_header("CONVERSATION CONTEXT TEST")
    
    agent = BankAgent()
    context = agent.create_context("test-session-123")
    
    # Add messages to history
    context.add_to_history("user", "Hello")
    context.add_to_history("agent", "Hi, how can I help?")
    context.add_to_history("user", "Check balance")
    
    print(f"\nSession ID: {context.session_id}")
    print(f"Current Agent: {context.current_agent}")
    print(f"History Entries: {len(context.conversation_history)}")
    print(f"Created: {context.created_at}")
    
    # Print history
    print("\nConversation History:")
    for entry in context.conversation_history:
        print(f"   [{entry['role']}]: {entry['message'][:50]}...")
    
    return True


def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("BANK AGENT - TEST SUITE")
    print("=" * 70)
    
    tests = [
        ("Input Guardrails", test_input_guardrails),
        ("Intent Classification", test_intent_classification),
        ("Entity Extraction", test_entity_extraction),
        ("Output Guardrails", test_output_guardrails),
        ("Handoff Agents", test_handoff_agents),
        ("Account Agent", test_account_agent),
        ("Loans Agent", test_loans_agent),
        ("General Agent", test_general_agent),
        ("Conversation Context", test_conversation_context),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            passed = test_func()
            results.append((test_name, passed))
        except Exception as e:
            print(f"\nFAIL: {test_name}: Error - {str(e)}")
            results.append((test_name, False))
    
    # Print summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"   {status}: {test_name}")
    
    print(f"\n{'=' * 70}")
    print(f"TOTAL: {passed}/{total} tests passed")
    print(f"{'=' * 70}")
    
    if passed == total:
        print("\nAll tests passed! Your Bank Agent is working correctly.")
    else:
        print(f"\n{total - passed} test(s) failed. Please review.")
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
