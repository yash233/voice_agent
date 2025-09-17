# Telecom Voice Agent for LiveKit

A production-ready voice AI agent for telecom customer service, built with LiveKit Agents and integrated with MCP server, PII redaction, and telecom CRM database.

## 🏗️ Architecture

### Complete Pipeline
```
Audio Input → LiveKit STT → Raw Transcript → PII Redaction → Redacted Transcript → LLM → TTS → Audio Output
                                                      ↓
                                              Original Values → MCP Tools → Database
```

### Components Integration
- **LiveKit Agents**: Voice AI framework with real-time audio processing
- **MCP Server**: 41 telecom-specific tools for database operations
- **PII Redaction**: Secure handling of sensitive customer data
- **Telecom CRM**: SQLite database with 51 tables and sample data
- **Deepgram STT**: High-accuracy speech-to-text
- **OpenAI LLM**: Advanced reasoning and conversation (receives redacted transcripts)
- **Sarvam TTS**: Primary text-to-speech with language detection (Hindi/English)
- **ElevenLabs TTS**: Fallback TTS option
- **OpenAI TTS**: Final fallback TTS option

## 🚀 Features

### Core Capabilities
- **Customer Authentication**: Phone number + PIN/OTP verification
- **Billing Management**: Balance checks, payment processing, invoice details
- **Usage Monitoring**: Voice, data, and SMS usage tracking
- **Support Tickets**: Issue creation, tracking, and escalation
- **SIM Management**: Status checks, blocking, replacement
- **Plan Management**: Available plans, upgrades, changes
- **Payment Processing**: Multiple payment methods support

### Security & Privacy
- **PII Redaction**: Automatic detection and masking of sensitive data
- **Session Management**: Secure conversation context handling
- **Data Protection**: Redacted transcripts for logs, original data for operations
- **Authentication**: Multi-factor customer verification

### Voice AI Features
- **Real-time Processing**: Live audio streaming and processing
- **Turn Detection**: Natural conversation flow with interruptions
- **Background Audio**: Professional office ambiance
- **Voice Activity Detection**: Efficient audio processing
- **Multi-modal Support**: Voice, text, and visual interactions

## 📦 Installation

### Prerequisites
- Python 3.9+
- LiveKit Cloud account
- OpenAI API key
- Deepgram API key
- Sarvam API key (primary TTS)
- ElevenLabs API key (optional, fallback TTS)

### Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp env.example .env
# Edit .env with your API keys

# Initialize database
python database/init_db.py

# Start MCP server (in background)
fastmcp run mcp_server.py:mcp --transport http --host 127.0.0.1 --port 8000
```

### Environment Variables
```bash
# LiveKit
LIVEKIT_URL=wss://your-livekit-url.com
LIVEKIT_API_KEY=your-api-key
LIVEKIT_API_SECRET=your-api-secret

# OpenAI
OPENAI_API_KEY=your-openai-key

# Deepgram
DEEPGRAM_API_KEY=your-deepgram-key

# Sarvam (Primary TTS)
SARVAM_API_KEY=your-sarvam-key
SARVAM_VOICE=anushka

# ElevenLabs (Fallback TTS)
ELEVENLABS_API_KEY=your-elevenlabs-key
TTS_VOICE_ID=21m00Tcm4TlvDq8ikWAM
TTS_MODEL=eleven_turbo_v2

# OpenAI TTS (Final Fallback)
TTS_FALLBACK_VOICE=nova
```

## 🎯 Usage

### Development Mode
```bash
# Run in development mode
python telecom_voice_agent.py dev
```

### Production Mode
```bash
# Run in production mode
python telecom_voice_agent.py
```

### Testing
```bash
# Test PII redaction
python test_pii_redaction.py

# Test MCP server
python test_mcp_simple.py

# Test database
python database/test_db.py
```

## �� Configuration

### TTS Configuration (Text-to-Speech)

The voice agent uses a robust TTS system with automatic fallbacks:

#### **Primary TTS: Sarvam**
- **Language Detection**: Automatically detects Hindi/English content
- **Voice**: Configurable speaker (default: "anushka")
- **Features**: High-quality Indian accent support
- **Configuration**: `SARVAM_API_KEY`, `SARVAM_VOICE`

#### **Fallback 1: ElevenLabs**
- **Trigger**: When Sarvam is unavailable
- **Voice**: Configurable voice ID (default: "21m00Tcm4TlvDq8ikWAM")
- **Model**: Eleven Turbo v2
- **Configuration**: `ELEVENLABS_API_KEY`, `TTS_VOICE_ID`, `TTS_MODEL`

#### **Fallback 2: OpenAI TTS**
- **Trigger**: When both Sarvam and ElevenLabs are unavailable
- **Voice**: Configurable voice (default: "nova")
- **Model**: TTS-1
- **Configuration**: `TTS_FALLBACK_VOICE`

### Agent Instructions
The agent is configured with comprehensive instructions for telecom customer service:

```python
instructions="""You are a professional telecom customer service agent.

You help customers with:
- Customer authentication and account access
- Billing inquiries and payment processing
- Usage monitoring and plan management
- Support ticket creation and tracking
- SIM and device management
- Plan changes and upgrades

You have access to:
- 41 comprehensive MCP tools for telecom operations
- Real customer database with 51 tables
- PII redaction for secure data handling
- Knowledge base for technical issues
"""
```

### Tool Integration
The agent integrates with MCP tools through LiveKit's MCP support:

```python
mcp_servers=[
    mcp.MCPServerHTTP("http://127.0.0.1:8000")
]
```

### PII Redaction Integration
Automatic PII redaction for all user speech:

```python
@session.on("user_speech_committed")
def on_user_speech(message):
    # Process through PII redaction
    redaction_result = PII_MIDDLEWARE.process_transcript(
        userdata.pii_session_id, 
        message.content
    )
    
    userdata.call_transcript += f"\nUser: {message.content}"
    userdata.redacted_transcript += f"\nUser: {redaction_result['redacted_transcript']}"
```

## 📊 Available Tools

### Customer Management
- `authenticate_customer`: Verify customer identity
- `get_customer_profile`: Retrieve complete customer information
- `update_contact_info`: Update customer contact details

### Billing & Payments
- `get_billing_summary`: Current balance and due dates
- `list_invoices`: Past invoice history
- `make_payment`: Process payments
- `get_payment_history`: Payment transaction history

### Usage & Monitoring
- `get_usage_summary`: Voice, data, SMS usage
- `get_detailed_usage`: Itemized usage logs
- `fetch_usage_proof`: Tower/roaming metadata

### Support & Tickets
- `raise_ticket`: Create support tickets
- `get_ticket_status`: Check ticket progress
- `escalate_ticket`: Escalate to higher level

### Plans & Services
- `get_available_plans`: Eligible plans for customer
- `place_plan_change_order`: Submit plan change requests
- `add_value_added_service`: Activate VAS

### SIM & Devices
- `get_sim_status`: SIM card status
- `block_sim`: Block lost/stolen SIM
- `get_device_info`: Device information

### Security & Compliance
- `check_security_alerts`: Detect suspicious activity
- `generate_account_statement`: Account summary
- `download_invoice_copy`: Invoice for compliance

## 🔄 Conversation Flow

### 1. Initial Greeting
```
Agent: "Thank you for calling our telecom support. My name is Alex. 
       To help you better, I'll need to verify your account. 
       Could you please provide your registered phone number?"
```

### 2. Customer Authentication
```
User: "My number is +1234567890"
Agent: [Calls authenticate_customer tool]
Agent: "Welcome back, John Doe! I've successfully verified your account. 
       How can I help you today?"
```

### 3. Service Request
```
User: "I want to check my bill"
Agent: [Calls get_billing_summary tool]
Agent: "Your current balance is $45.67. Your next due date is March 15th. 
       Your account status is active."
```

### 4. Issue Resolution
```
User: "I'm having trouble with my data"
Agent: [Calls get_usage_summary tool]
Agent: [Calls search_knowledge_base tool]
Agent: "I can see you've used 2.3 GB of your 5 GB data limit. 
       Let me create a support ticket for your data issue."
```

## 🛡️ Security Features

### PII Protection
- **Automatic Detection**: Phone numbers, emails, account IDs, payment info
- **Real-time Redaction**: Sensitive data masked in transcripts
- **Secure Storage**: Original data only accessible to MCP tools
- **Session Isolation**: No cross-conversation data leakage

### Data Flow Security
```
Raw Audio → STT → PII Redaction → LLM (sees redacted) → MCP Tools (get originals) → Database
```

### Authentication
- **Multi-factor**: Phone + PIN/OTP verification
- **Session Management**: Secure conversation context
- **Access Control**: Tools only accessible after authentication

## 📈 Monitoring & Logging

### Call Logging
- **Duration Tracking**: Call start/end times
- **Transcript Storage**: Both original and redacted versions
- **Intent Detection**: Automated intent classification
- **Resolution Tracking**: Query resolution status

### Performance Metrics
- **Response Time**: Tool call latency
- **Accuracy**: STT and intent recognition accuracy
- **Success Rate**: Tool execution success rates
- **User Satisfaction**: Call resolution tracking

### Database Logging
```sql
INSERT INTO call_logs (
    call_id, customer_id, phone_number, duration_seconds,
    transcript, redacted_transcript, intents, resolved,
    start_time, end_time, status
) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
```

## 🚀 Deployment

### Local Development
```bash
# Start all components
python database/init_db.py
fastmcp run mcp_server.py:mcp --transport http --host 127.0.0.1 --port 8000 &
python telecom_voice_agent.py dev
```

### Production Deployment
```bash
# Using LiveKit Cloud
python telecom_voice_agent.py

# Using Docker (if containerized)
docker build -t telecom-voice-agent .
docker run -e LIVEKIT_URL=wss://your-livekit-url.com telecom-voice-agent
```

### Scaling Considerations
- **MCP Server**: Can be deployed separately for load balancing
- **Database**: Consider PostgreSQL for production scale
- **Redis**: Add for session storage and caching
- **Monitoring**: Add Prometheus/Grafana for metrics

## 🧪 Testing

### Unit Tests
```bash
# Test PII redaction
python test_pii_redaction.py

# Test MCP server
python test_mcp_simple.py

# Test database operations
python database/test_db.py
```

### Integration Tests
```bash
# Test complete pipeline
python test_voice_agent_integration.py
```

### Load Testing
```bash
# Test with multiple concurrent calls
python test_load_testing.py
```

## 🔧 Troubleshooting

### Common Issues

#### MCP Server Connection
```bash
# Check if MCP server is running
curl http://127.0.0.1:8000/

# Restart MCP server
pkill -f "fastmcp run"
fastmcp run mcp_server.py:mcp --transport http --host 127.0.0.1 --port 8000
```

#### Database Connection
```bash
# Check database file
ls -la database/telecom_crm.db

# Reinitialize database
python database/init_db.py
```

#### API Keys
```bash
# Verify environment variables
echo $OPENAI_API_KEY
echo $DEEPGRAM_API_KEY
echo $LIVEKIT_URL
```

### Logs
```bash
# View agent logs
tail -f logs/telecom_voice_agent.log

# View MCP server logs
tail -f logs/mcp_server.log
```

## 📚 API Reference

### LiveKit Agents
- [Tool Definition](https://docs.livekit.io/agents/build/tools/)
- [Workflows](https://docs.livekit.io/agents/build/workflows/)
- [MCP Integration](https://docs.livekit.io/agents/build/tools/#model-context-protocol-mcp)

### MCP Server
- [FastMCP Documentation](https://gofastmcp.com/getting-started/quickstart)
- [Tool Reference](app/MCP_README.md)

### PII Redaction
- [Redaction Layer](app/services/PII_README.md)
- [Pattern Detection](app/services/pii_redaction.py)

## 📊 Project Structure Integration

The voice agent is the central component in the complete telecom voice agent system:

```
telecom-voice-agent/
├── app/
│   ├── telecom_voice_agent.py    # Voice agent (1394 lines)
│   ├── mcp_server.py             # MCP server (1890 lines)
│   ├── services/pii_redaction.py # PII redaction (367 lines)
│   ├── database/                 # Database management
│   │   ├── schema.sql            # Database schema (645 lines)
│   │   ├── init_db.py            # Database initialization (301 lines)
│   │   ├── connection.py         # Database connection (353 lines)
│   │   ├── db_info.py            # Database utilities (139 lines)
│   │   ├── test_db.py            # Database testing (171 lines)
│   │   └── telecom_crm.db        # Database file (564KB)
│   ├── test_voice_agent_setup.py # Voice agent setup test (261 lines)
│   ├── test_*.py                 # Other test files (7 files)
│   └── api_server.py             # FastAPI server
└── data/
    └── telecom_crm.db            # Database backup
```

## 🔄 Complete Pipeline Integration

The voice agent orchestrates the complete telecom voice agent pipeline:

```
Audio Input → LiveKit STT → Raw Transcript → PII Redaction → Redacted Transcript → LLM → TTS → Audio Output
                                                      ↓
                                              Original Values → MCP Tools → Database
```

### Voice Agent Role in Pipeline:
1. **Audio Processing**: Handles real-time audio input/output
2. **STT Integration**: Processes speech-to-text with Deepgram
3. **PII Redaction**: Applies security layer to transcripts
4. **Intent Recognition**: Determines customer intent
5. **Tool Orchestration**: Coordinates MCP tool calls
6. **LLM Integration**: Generates contextual responses (receives redacted transcripts)
7. **TTS Processing**: Converts responses to speech using Sarvam (primary), ElevenLabs (fallback), or OpenAI (final fallback)
8. **Session Management**: Maintains conversation context

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

### Code Style
- Follow PEP 8 guidelines
- Add type hints for all functions
- Include docstrings for all classes and methods
- Write comprehensive tests

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Check the troubleshooting section
- Review the API documentation
- Open an issue on GitHub
- Contact the development team

---

**Built with LiveKit Agents** | **MCP Integration** | **PII Redaction** | **Production Ready**
