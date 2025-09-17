# Telecom CRM MCP Server

A comprehensive Model Context Protocol (MCP) server for Telecom CRM operations, built with [FastMCP](https://gofastmcp.com/getting-started/quickstart). This server provides 41 tools covering all aspects of telecom customer service, billing, and support operations.

## 🚀 Features

### 🧑‍💼 Identity, Security & Session (7 tools)
- **authenticate_customer** - Verify customer using phone/PIN/OTP
- **send_otp** - Store and send OTP for authentication
- **verify_otp** - Confirm OTP validity
- **check_security_alerts** - Detect suspicious activity
- **begin_session** - Open a support session for tracking
- **append_session_note** - Add notes/context during conversation
- **end_session** - Close support session with resolution status

### 👤 Customer 360 (3 tools)
- **get_customer_profile** - Fetch complete customer profile
- **get_linked_accounts** - Show family/corporate linked accounts
- **update_contact_info** - Update customer's email/phone/address

### 💰 Billing, Invoices & Discrepancy (3 tools)
- **get_billing_summary** - Show outstanding balance & due date
- **list_invoices** - Fetch past invoices for a customer
- **get_invoice_details** - Detailed charges, taxes, adjustments

### 💳 Payments (2 tools)
- **get_payment_history** - Show recent payment history
- **make_payment** - Record new payment entry

### 📊 Usage & Proof (1 tool)
- **get_usage_summary** - Usage (voice/SMS/data vs quota)

### 🛠️ Support & Complaints (2 tools)
- **raise_ticket** - Log a support complaint
- **get_ticket_status** - Fetch ticket progress

### 📞 Plans, Orders & Offers (1 tool)
- **get_available_plans** - List eligible plans for upgrade/downgrade

### 📱 SIM & Device (2 tools)
- **get_sim_status** - Get SIM status (active, barred, lost)
- **block_sim** - Block lost/stolen SIM

### 📑 Compliance & Docs (1 tool)
- **generate_account_statement** - Generate summary of bills, payments, adjustments

### 📚 General Queries (1 tool)
- **query_knowledge_base** - Retrieve answer from knowledge base embeddings

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- FastMCP library
- SQLite database (already created)

### Setup
1. **Install FastMCP:**
   ```bash
   pip install fastmcp
   ```

2. **Ensure database is initialized:**
   ```bash
   cd app/database
   python init_db.py
   ```

3. **Verify database exists:**
   ```bash
   python db_info.py
   ```

## 🚀 Usage

### Running the Server

#### Method 1: Direct Python execution
```bash
cd app
python mcp_server.py
```

#### Method 2: Using FastMCP CLI
```bash
cd app
fastmcp run mcp_server.py:mcp
```

### Testing the Server

Run the comprehensive test client:
```bash
cd app
python test_mcp_simple.py
```

### Using with MCP Clients

The server can be used with any MCP-compatible client:

```python
import asyncio
from fastmcp import Client

async def main():
    client = Client("mcp_server.py:mcp")
    
    async with client:
        # Authenticate customer
        result = await client.call_tool("authenticate_customer", {
            "phone_number": "+1234567890",
            "pin": "1234"
        })
        print(result)

asyncio.run(main())
```

## 📋 Tool Reference

### Authentication Tools

#### `authenticate_customer`
```python
{
    "phone_number": "+1234567890",
    "pin": "1234",  # optional
    "otp": "123456"  # optional
}
```

#### `send_otp`
```python
{
    "phone_number": "+1234567890"
}
```

#### `verify_otp`
```python
{
    "phone_number": "+1234567890",
    "otp": "123456"
}
```

### Customer Management Tools

#### `get_customer_profile`
```python
{
    "customer_id": "uuid-string"
}
```

#### `update_contact_info`
```python
{
    "customer_id": "uuid-string",
    "email": "new@email.com",  # optional
    "phone": "+1234567890",    # optional
    "address": {               # optional
        "type": "billing",
        "street": "123 Main St",
        "city": "New York",
        "state": "NY",
        "postal_code": "10001",
        "country": "USA"
    }
}
```

### Billing Tools

#### `get_billing_summary`
```python
{
    "customer_id": "uuid-string"
}
```

#### `list_invoices`
```python
{
    "customer_id": "uuid-string",
    "limit": 10
}
```

#### `get_invoice_details`
```python
{
    "bill_id": "uuid-string"
}
```

### Payment Tools

#### `make_payment`
```python
{
    "bill_id": "uuid-string",
    "amount": 99.99,
    "payment_method": "card",
    "processor_ref": "TXN123456"  # optional
}
```

### Support Tools

#### `raise_ticket`
```python
{
    "customer_id": "uuid-string",
    "category": "billing",
    "subject": "Billing inquiry",
    "description": "Customer has questions about charges",
    "priority": "medium"
}
```

#### `get_ticket_status`
```python
{
    "ticket_id": "uuid-string"
}
```

### Session Management Tools

#### `begin_session`
```python
{
    "customer_id": "uuid-string",
    "agent_id": "uuid-string",  # optional
    "channel": "voice"
}
```

#### `append_session_note`
```python
{
    "session_id": "uuid-string",
    "note": "Customer called about billing",
    "agent_id": "uuid-string"  # optional
}
```

#### `end_session`
```python
{
    "session_id": "uuid-string",
    "resolution_status": "resolved",
    "summary": "Issue resolved successfully"  # optional
}
```

## 🔧 Configuration

### Database Connection
The server automatically connects to the SQLite database at `app/database/telecom_crm.db`.

### Demo Credentials
For testing purposes, the following demo credentials are available:
- **Phone**: `+1234567890`
- **PIN**: `1234`
- **OTP**: `123456`

## 📊 Database Integration

The MCP server integrates with the comprehensive SQLite database containing:
- 51 tables covering all telecom operations
- Sample data for testing
- Proper foreign key relationships
- Optimized queries for performance

### Key Tables Used
- `customers` - Customer information
- `accounts` - Customer accounts
- `services` - Individual services
- `bills` - Billing information
- `payments` - Payment records
- `support_tickets` - Support tickets
- `ai_session_logs` - AI session tracking
- `knowledge_base` - Support knowledge base

## 🧪 Testing

### Automated Tests
The `test_mcp_simple.py` file provides comprehensive testing of all tools:

1. **Authentication Flow**
   - Customer authentication with PIN
   - OTP generation and verification
   - Security alert checking

2. **Customer Operations**
   - Profile retrieval
   - Contact information updates
   - Linked accounts

3. **Billing Operations**
   - Billing summary
   - Invoice listing
   - Payment processing

4. **Support Operations**
   - Ticket creation
   - Status tracking
   - Session management

5. **Usage & Plans**
   - Usage summary
   - Available plans
   - SIM status

### Manual Testing
You can test individual tools using the FastMCP client:

```python
from fastmcp import Client

async def test_specific_tool():
    client = Client("mcp_server.py:mcp")
    async with client:
        result = await client.call_tool("tool_name", {
            "param1": "value1",
            "param2": "value2"
        })
        print(result)
```

## 🔒 Security Features

- **Authentication**: Multi-factor authentication with PIN and OTP
- **Session Management**: Secure session tracking and notes
- **Security Alerts**: Suspicious activity detection
- **Data Validation**: Input validation and sanitization
- **Error Handling**: Comprehensive error handling and logging

## 🚀 Performance

- **Optimized Queries**: Efficient SQL queries with proper indexing
- **Connection Pooling**: Database connection management
- **Async Operations**: Non-blocking async/await operations
- **Caching**: Strategic caching for frequently accessed data

## 🔧 Development

### Adding New Tools
To add a new tool to the MCP server:

1. **Define the tool function:**
   ```python
   @mcp.tool
   def new_tool(param1: str, param2: int) -> Dict[str, Any]:
       """Tool description."""
       try:
           # Implementation
           return {"success": True, "data": result}
       except Exception as e:
           return {"success": False, "error": str(e)}
   ```

2. **Add to appropriate section** in the server file

3. **Update documentation** and tests

### Database Schema Changes
If you modify the database schema:
1. Update the schema file
2. Re-run database initialization
3. Update tool implementations as needed
4. Update tests

## 📊 Project Structure Integration

The MCP server is a core component in the complete telecom voice agent system:

```
telecom-voice-agent/
├── app/
│   ├── mcp_server.py             # MCP server (1890 lines)
│   ├── telecom_voice_agent.py    # Voice agent (1394 lines)
│   ├── services/pii_redaction.py # PII redaction (367 lines)
│   ├── database/                 # Database management
│   │   ├── schema.sql            # Database schema (645 lines)
│   │   ├── init_db.py            # Database initialization (301 lines)
│   │   ├── connection.py         # Database connection (353 lines)
│   │   ├── db_info.py            # Database utilities (139 lines)
│   │   ├── test_db.py            # Database testing (171 lines)
│   │   └── telecom_crm.db        # Database file (564KB)
│   ├── test_mcp_simple.py        # MCP server tests (125 lines)
│   └── test_*.py                 # Other test files (7 files)
└── data/
    └── telecom_crm.db            # Database backup
```

## 🔄 Pipeline Integration

The MCP server is integrated into the complete telecom voice agent pipeline:

```
Audio Input → LiveKit STT → Raw Transcript → PII Redaction → Redacted Transcript → LLM → TTS → Audio Output
                                                      ↓
                                              Original Values → MCP Tools → Database
```

### MCP Server Role in Pipeline:
1. **Tool Execution**: Execute 41 telecom-specific tools
2. **Database Operations**: Perform CRUD operations on 51 tables
3. **Data Retrieval**: Fetch customer, billing, and service information
4. **Business Logic**: Handle complex telecom operations
5. **Security**: Manage authentication and authorization

## 📚 Resources

- [FastMCP Documentation](https://gofastmcp.com/getting-started/quickstart)
- [MCP Protocol Specification](https://modelcontextprotocol.io/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add your changes
4. Update tests and documentation
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Check the FastMCP documentation
- Review the test files for examples
- Ensure the database is properly initialized
- Verify all dependencies are installed
