#!/usr/bin/env python3
"""
Main Entry Point for Bank Agent System
Run this file to start the Bank Agent interaction.
"""

import sys
from datetime import datetime
from bank_agent import BankAgent, ConversationContext


def print_welcome():
    """Print welcome header"""
    print("""
+================================================================+
|                                                                |
|          BANK AGENT - BANKING ASSISTANT                        |
|                                                                |
|                    Welcome Message                             |
|                                                                |
+================================================================+
    """)


def print_help():
    """Print help information"""
    print("""
+--------------------------------------------------------------+
|                     AVAILABLE COMMANDS                        |
+--------------------------------------------------------------+
| /help     - Show this help message                           |
| /balance  - Check account balance                           |
| /statement - Get account statement                          |
| /transfer  - Transfer money                                 |
| /loan      - Loan inquiries and applications                 |
| /branch    - Find nearest branch                             |
| /complaint - File a complaint                                |
| /clear     - Clear conversation history                      |
| /exit      - Exit the chat                                   |
+--------------------------------------------------------------+
    """)


def format_timestamp():
    """Get formatted timestamp"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def run_interactive_chat():
    """Run the interactive chat session"""
    print_welcome()
    
    # Initialize the bank agent
    agent = BankAgent()
    
    # Create session context
    session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    context = agent.create_context(session_id)
    
    # Print welcome message
    print(f"\n[{format_timestamp()}] AGENT:")
    print(agent.get_welcome_message())
    
    # Print help
    print_help()
    
    # Main interaction loop
    while True:
        try:
            print("\n" + "-" * 60)
            user_input = input(f"[{format_timestamp()}] YOU: ").strip()
            
            # Handle empty input
            if not user_input:
                print("\nAGENT: Please enter a message or use /help for assistance.")
                continue
            
            # Check for commands
            if user_input.startswith('/'):
                command = user_input.lower()
                
                if command == '/exit' or command == '/quit':
                    print(f"\n[{format_timestamp()}] AGENT: Thank you for using Bank Agent!")
                    print("           Have a great day!")
                    break
                
                elif command == '/help':
                    print(f"\n[{format_timestamp()}] AGENT:")
                    print_help()
                    continue
                
                elif command == '/clear':
                    context = agent.create_context(session_id)
                    print(f"\n[{format_timestamp()}] AGENT: Conversation cleared! Starting fresh.")
                    continue
                
                elif command == '/balance':
                    user_input = "What's my account balance?"
                
                elif command == '/statement':
                    user_input = "Get my account statement"
                
                elif command == '/transfer':
                    user_input = "I want to transfer money"
                
                elif command == '/loan':
                    user_input = "Tell me about loan options"
                
                elif command == '/branch':
                    user_input = "Find nearest bank branch"
                
                elif command == '/complaint':
                    user_input = "I want to file a complaint"
                
                else:
                    print(f"\n[{format_timestamp()}] AGENT: Unknown command. Type /help for available commands.")
                    continue
            
            # Check for exit keywords
            if user_input.lower() in ['exit', 'quit', 'bye', 'goodbye']:
                print(f"\n[{format_timestamp()}] AGENT: Thank you for using Bank Agent!")
                print("           Have a great day!")
                break
            
            # Process the message
            print(f"\n[{format_timestamp()}] PROCESSING...")
            
            result = agent.process_message(user_input, context)
            
            # Update context if provided
            if result['context']:
                context = result['context']
            
            # Print response
            print(f"\n[{format_timestamp()}] AGENT:")
            print(result['response'])
            
            # Print intent detection
            print(f"\n   [Debug] Detected Intent: {result['intent']}")
            if result.get('handoff_agent'):
                print(f"   [Debug] Handoff Agent: {result['handoff_agent']}")
        
        except KeyboardInterrupt:
            print("\n\nAGENT: Chat interrupted. Type /exit to quit.")
            continue
        
        except Exception as e:
            print(f"\nAGENT: An error occurred: {str(e)}")
            print("          Please try again or contact support.")


def run_demo():
    """Run demonstration mode"""
    print_welcome()
    
    agent = BankAgent()
    
    print("\nDEMONSTRATION MODE")
    print("=" * 60)
    print("This demo will show you how the Bank Agent handles")
    print("different types of banking queries.\n")
    
    # Demo scenarios
    scenarios = [
        {
            "name": "Account Balance Inquiry",
            "query": "What is my current account balance?",
            "description": "Checking account balance with proper validation"
        },
        {
            "name": "Loan Inquiry",
            "query": "What are the home loan interest rates?",
            "description": "Inquiry about loan products"
        },
        {
            "name": "Transfer Money",
            "query": "Transfer 50000 rupees to account 12345678",
            "description": "Money transfer request with entity extraction"
        },
        {
            "name": "Complaint Registration",
            "query": "I want to complain about an unauthorized transaction",
            "description": "Filing a complaint"
        },
        {
            "name": "Branch Locator",
            "query": "Where is the nearest ATM branch?",
            "description": "Finding branch/ATM locations"
        },
        {
            "name": "Input Validation",
            "query": "   ",  # Empty input
            "description": "Testing input guardrails"
        }
    ]
    
    context = agent.create_context("demo")
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n{'=' * 60}")
        print(f"SCENARIO {i}: {scenario['name']}")
        print(f"{'=' * 60}")
        print(f"Description: {scenario['description']}")
        print(f"\nQuery: \"{scenario['query']}\"")
        print("-" * 60)
        
        result = agent.process_message(scenario['query'], context)
        
        print(f"\nDetected Intent: {result['intent']}")
        print(f"Response:")
        print(result['response'])
        
        input("\nPress Enter to continue to next scenario...")
    
    print(f"\n{'=' * 60}")
    print("DEMO COMPLETE")
    print(f"{'=' * 60}")
    print("\nTo run the interactive chat, run: python main.py")
    print("Or try: python main.py --interactive")


def main():
    """Main function"""
    if len(sys.argv) > 1:
        if sys.argv[1] == '--demo':
            run_demo()
        elif sys.argv[1] == '--interactive':
            run_interactive_chat()
        else:
            print("Usage: python main.py [--demo|--interactive]")
    else:
        # Default: run interactive chat
        run_interactive_chat()


if __name__ == "__main__":
    main()
