# Bank Agent Project

A comprehensive Bank Agent mini project with proper guardrails and handoff agents for banking operations.

## 📋 Project Overview

This project demonstrates a banking chatbot system with:
- ✅ **Proper Input Guardrails** - Validate and sanitize user inputs
- ✅ **Proper Output Guardrails** - Control and format agent responses
- ✅ **2+ Handoff Agents** - Specialized agents for different banking functions
- ✅ **Clear Context** - Maintains conversation state and context

## 🏗️ Project Structure

```
bank-agent/
├── package.json              # Node.js configuration (optional)
├── requirements.txt           # Python dependencies
├── config.py                  # Bank configuration settings
├── guardrails.py              # Input/output guardrails module
├── bank_agent.py              # Main bank agent orchestrator
├── main.py                    # Entry point for interaction
├── README.md                  # This file
│
└── agents/
    ├── __init__.py           # Agents package
    ├── account_agent.py      # Account services handoff agent
    ├── loans_agent.py        # Loans services handoff agent
    └── general_agent.py      # General services handoff agent
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- OpenAI API key (optional for demo)

### Installation

1. Clone or navigate to the project directory
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set environment variable (optional):
```bash
export OPENAI_API_KEY="your-api-key"
```

### Running the Project

**Interactive Mode (Default):**
```bash
python main.py
```

**Demo Mode:**
```bash
python main.py --demo
```

**Direct Demo:**
```bash
python bank_agent.py
```

## 🛡️ Guardrails Implementation

### Input Guardrails
- **Input Validation**: Checks for empty inputs, length limits
- **SQL Injection Prevention**: Detects and blocks malicious patterns
- **PII Detection**: Identifies sensitive data in inputs
- **Sensitive Keyword Warning**: Alerts users not to share passwords/PINs
- **Input Sanitization**: Removes harmful characters

### Output Guardrails
- **Response Formatting**: Structured templates for different intents
- **Sensitive Data Masking**: Masks account/card numbers
- **Security Disclaimers**: Adds security reminders
- **Length Validation**: Truncates overly long responses

## 🔄 Handoff Agents

### 1. Account Agent
Handles:
- Account balance inquiries
- Account statements
- Money transfers
- Transaction history

### 2. Loans Agent
Handles:
- Loan product inquiries
- Loan eligibility checks
- EMI calculations
- Loan applications
- Application status tracking

### 3. General Agent
Handles:
- General banking inquiries
- Complaint registration
- Branch/ATM locator
- Password/PIN reset
- Customer feedback

## 📝 Supported Intents

| Intent | Description | Handoff Agent |
|--------|-------------|---------------|
| `account_balance` | Check account balance | Account Agent |
| `account_statement` | Get account statement | Account Agent |
| `transfer_money` | Transfer funds | Account Agent |
| `transaction_history` | View transaction history | Account Agent |
| `loan_inquiry` | Inquire about loans | Loans Agent |
| `loan_application` | Apply for loan | Loans Agent |
| `credit_card` | Credit card inquiries | Loans Agent |
| `password_reset` | Reset password/PIN | General Agent |
| `branch_locator` | Find branches/ATMs | General Agent |
| `general_inquiry` | General questions | General Agent |
| `complaint` | File complaint | General Agent |

## 🎯 Usage Examples

### Example 1: Balance Inquiry
```
User: "What's my account balance?"
→ Intent: account_balance
→ Handoff: Account Agent
→ Response: Account balance information
```

### Example 2: Loan Application
```
User: "I want to apply for a home loan of 5 million"
→ Intent: loan_application
→ Handoff: Loans Agent
→ Response: Loan application initiation
```

### Example 3: Complaint
```
User: "I have a complaint about a transaction"
→ Intent: complaint
→ Handoff: General Agent
→ Response: Complaint registration
```

## 🔧 Configuration

Edit `config.py` to customize:
- Bank name and details
- Operating hours
- Allowed intents
- Guardrail settings
- Response templates

## 📚 API Reference

### BankAgent
```python
agent = BankAgent()
response = agent.process_message(user_input, context)
```

### ConversationContext
```python
context = agent.create_context(session_id)
context.add_to_history("user", message)
```

### InputGuardrails
```python
result = InputGuardrails.validate_input(user_input)
intent = InputGuardrails.classify_intent(user_input)
entities = InputGuardrails.extract_entities(user_input)
```

### OutputGuardrails
```python
response = OutputGuardrails.format_response(intent, content)
masked = OutputGuardrails.mask_sensitive_data(response)
```

## ⚠️ Security Notes

- This is a demonstration project for educational purposes
- In production, integrate with actual banking systems
- Never expose sensitive data in responses
- Always use proper authentication
- Follow banking regulations and compliance

## 📄 License

This project is for educational purposes.

## 🤝 Contributing

For improvements or questions, please contact the instructor.

