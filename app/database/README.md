# Telecom CRM Database

This module contains the SQLite database implementation for the Telecom CRM system, based on the comprehensive ERD diagram provided.

## Database Schema

The database consists of 51 tables organized into 7 main categories:

### 1. Core Entities
- **customers** - Customer information and demographics
- **accounts** - Customer accounts (prepaid, postpaid, enterprise)
- **services** - Individual services (mobile, broadband, IPTV, IoT)

### 2. Customer-Related Entities
- **customer_kyc** - KYC verification documents
- **customer_sentiment_history** - Customer sentiment tracking
- **addresses** - Customer addresses (billing, service, shipping)
- **customer_login** - Customer authentication
- **customer_preferences** - Communication preferences
- **call_logs** - Call history and recordings
- **chat_logs** - Chat conversation history
- **payment_methods** - Customer payment methods
- **customer_segments** - Customer segmentation

### 3. Account and Billing-Related Entities
- **billing_cycles** - Billing cycle management
- **contracts** - Service contracts and terms
- **plans** - Service plans and pricing
- **account_plans** - Plan assignments to accounts
- **bills** - Bill generation and management
- **bill_items** - Individual bill line items
- **payments** - Payment processing
- **tax_details** - Tax calculations
- **credit_adjustments** - Billing adjustments

### 4. Service-Related Entities
- **network_nodes** - Network infrastructure
- **outages** - Network outage tracking
- **network_quality** - Network performance metrics
- **service_network_map** - Service to network mapping
- **number_portability** - Number porting requests
- **devices** - Customer devices
- **device_repairs** - Device repair tracking
- **discounts** - Promotional discounts
- **discount_applications** - Applied discounts
- **service_status_history** - Service status changes
- **usage_details** - Service usage tracking
- **sim_cards** - SIM card management
- **service_addons** - Service add-ons
- **bundle_packages** - Service bundles
- **bundle_items** - Bundle components

### 5. Support and Agent-Related Entities
- **agents** - Support agent information
- **roles** - Agent roles and permissions
- **agent_roles** - Role assignments
- **permissions** - System permissions
- **role_permissions** - Permission assignments
- **support_tickets** - Customer support tickets
- **ticket_updates** - Ticket updates and responses
- **escalation_rules** - Escalation policies
- **knowledge_base** - Support knowledge base

### 6. AI Integration Entities
- **ai_session_logs** - AI conversation sessions
- **ai_feedback** - AI session feedback
- **ai_nlp_extractions** - NLP entity and intent extraction
- **ai_action_history** - AI action tracking

### 7. Administrative and Policy Entities
- **data_retention_policies** - Data retention rules
- **audit_logs** - System audit trail

## Files

- **schema.sql** - Complete database schema with all tables, indexes, and triggers (645 lines)
- **init_db.py** - Database initialization script with sample data (301 lines)
- **connection.py** - Database connection management and utility functions (353 lines)
- **db_info.py** - Database information utilities (139 lines)
- **test_db.py** - Database functionality test script (171 lines)
- **telecom_crm.db** - SQLite database file (564KB)

## Usage

### Initializing the Database

```bash
cd app/database
python init_db.py
```

This will:
1. Create the database schema with all 51 tables
2. Insert sample data for testing
3. Verify the database was created correctly

### Using the Database Manager

```python
from app.database.connection import get_db_manager

# Get database manager instance
db = get_db_manager()

# Query customers
customers = db.execute_query("SELECT * FROM customers")

# Get customer details
customer = db.get_customer_by_id("customer_id")

# Search customers
results = db.search_customers("john", 10)

# Create new customer
customer_id = db.create_customer({
    'first_name': 'John',
    'last_name': 'Doe',
    'primary_email': 'john.doe@example.com',
    'primary_phone': '+1234567890'
})
```

### Testing the Database

```bash
cd app/database
python test_db.py
```

This will run comprehensive tests demonstrating:
- Customer queries and operations
- Account and service management
- Support ticket handling
- AI session analytics
- Network status monitoring
- Billing operations

## Key Features

### Data Integrity
- Foreign key constraints ensure referential integrity
- Check constraints validate data values
- Triggers automatically update timestamps

### Performance
- Strategic indexes on frequently queried columns
- Optimized queries for common operations
- Efficient joins for complex data retrieval

### Scalability
- UUID primary keys for distributed systems
- Normalized schema design
- Flexible data types for future expansion

### Security
- Prepared statements prevent SQL injection
- Row-level access control through queries
- Audit logging for compliance

## Sample Data

The initialization script creates sample data including:
- 5 customers with various statuses
- 5 accounts (prepaid, postpaid, enterprise)
- 6 services (mobile, broadband, IPTV)
- 4 support agents
- 5 service plans
- 3 support tickets
- 3 AI sessions
- Network infrastructure
- Knowledge base articles

## Database Connection

The database uses SQLite for simplicity and portability. The connection manager provides:
- Connection pooling
- Automatic transaction management
- Error handling and rollback
- Dictionary-based result sets

## Integration with Voice Agent

The database integrates with the voice agent system to:
- Store customer information for personalized interactions
- Track AI session history and feedback
- Manage support tickets and escalations
- Provide billing and service information
- Support sentiment analysis and customer segmentation

## Project Structure Integration

The database module is integrated with the complete telecom voice agent system:

```
telecom-voice-agent/
├── app/
│   ├── database/                 # This module
│   │   ├── schema.sql            # Database schema (645 lines)
│   │   ├── init_db.py            # Database initialization (301 lines)
│   │   ├── connection.py         # Database connection (353 lines)
│   │   ├── db_info.py            # Database utilities (139 lines)
│   │   ├── test_db.py            # Database testing (171 lines)
│   │   ├── telecom_crm.db        # Database file (564KB)
│   │   └── README.md             # This documentation
│   ├── telecom_voice_agent.py    # Voice agent (1394 lines)
│   ├── mcp_server.py             # MCP server (1890 lines)
│   ├── services/pii_redaction.py # PII redaction (367 lines)
│   └── test_*.py                 # Test suite (8 files)
└── data/
    └── telecom_crm.db            # Database backup
```

## Pipeline Integration

The database is a core component in the complete telecom voice agent pipeline:

```
Audio Input → LiveKit STT → Raw Transcript → PII Redaction → Redacted Transcript → LLM → TTS → Audio Output
                                                      ↓
                                              Original Values → MCP Tools → Database
```

### Database Operations in Pipeline:
1. **Customer Authentication**: Verify customer identity
2. **Billing Queries**: Retrieve billing information
3. **Usage Monitoring**: Track service usage
4. **Support Tickets**: Create and manage tickets
5. **Session Logging**: Store conversation history
6. **Analytics**: Track AI performance and customer satisfaction

## Future Enhancements

Potential improvements include:
- Migration to PostgreSQL for production use
- Connection pooling for high concurrency
- Caching layer for frequently accessed data
- Backup and recovery procedures
- Performance monitoring and optimization
- Real-time replication for high availability
