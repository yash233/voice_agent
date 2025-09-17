# Telecom Voice Agent

A customer support voice agent for telecommunications using LiveKit for real-time voice communication and OpenAI for intelligent conversation handling.

## Features

- **LiveKit Voice Agent**: Production-ready voice AI with real-time audio processing
- **MCP Server Integration**: 41 telecom-specific tools for database operations
- **PII Redaction**: Secure handling of sensitive customer data with automatic detection
- **Comprehensive CRM Database**: SQLite database with 51 tables covering all aspects of telecom operations
- **Customer Authentication**: Multi-factor verification with phone + PIN/OTP
- **Billing & Payments**: Full billing cycle management and payment processing
- **Usage Monitoring**: Real-time voice, data, and SMS usage tracking
- **Support Tickets**: Automated ticket creation and escalation
- **SIM Management**: Status checks, blocking, and replacement
- **Plan Management**: Available plans, upgrades, and changes
- **AI-Powered Support**: OpenAI GPT integration for intelligent customer support
- **Multi-language Support**: Configurable language preferences
- **Call Analytics**: Sentiment analysis and intent extraction
- **Session Management**: Secure conversation context handling
- **Background Audio**: Professional office ambiance and thinking sounds

## Project Structure

```
telecom-voice-agent/
├── app/                          # Main application directory
│   ├── __init__.py
│   ├── telecom_voice_agent.py    # LiveKit voice agent (1394 lines)
│   ├── mcp_server.py             # MCP server with 41 tools (1890 lines)
│   ├── api_server.py             # FastAPI server for REST endpoints
│   ├── env_config.py             # Environment configuration setup
│   ├── telecom_crm.db            # SQLite database file
│   ├── database/                 # Database management
│   │   ├── __init__.py
│   │   ├── schema.sql            # Database schema (51 tables, 645 lines)
│   │   ├── init_db.py            # Database initialization (301 lines)
│   │   ├── connection.py         # Database connection management (353 lines)
│   │   ├── db_info.py            # Database information utilities (139 lines)
│   │   ├── test_db.py            # Database testing (171 lines)
│   │   ├── telecom_crm.db        # Database file
│   │   └── README.md             # Database documentation
│   ├── services/                 # Core services
│   │   ├── __init__.py
│   │   ├── pii_redaction.py      # PII redaction service (367 lines)
│   │   └── PII_README.md         # PII redaction documentation
│   ├── utils/                    # Utility functions
│   │   └── __init__.py
│   ├── test_*.py                 # Comprehensive test suite
│   │   ├── test_complete_setup.py        # Complete system test (318 lines)
│   │   ├── test_voice_agent_setup.py     # Voice agent setup test (261 lines)
│   │   ├── test_pii_redaction.py         # PII redaction tests (259 lines)
│   │   ├── test_mcp_simple.py            # MCP server tests (125 lines)
│   │   ├── test_billing_basic.py         # Basic billing tests (210 lines)
│   │   ├── test_billing_complex.py       # Complex billing scenarios (385 lines)
│   │   ├── test_billing_escalation.py    # Billing escalation tests (455 lines)
│   │   ├── test_enhanced_prompt.py       # Enhanced prompt tests (72 lines)
│   │   └── run_billing_tests.py          # Billing test runner (153 lines)
│   ├── MCP_README.md             # MCP server documentation
│   ├── VOICE_AGENT_README.md     # Voice agent documentation
│   └── __pycache__/              # Python cache
├── data/                         # Data directory
│   └── telecom_crm.db            # Database backup
├── KMS/                          # Key Management System
│   └── logs/                     # KMS logs
├── venv/                         # Virtual environment (created by setup)
├── requirements.txt              # Full dependencies (23 packages)
├── requirements-minimal.txt      # Essential dependencies (9 packages)
├── setup.sh                      # Automated setup script (87 lines)
├── SETUP_GUIDE.md               # Detailed setup guide
└── README.md                     # This file
```

## Prerequisites

- Python 3.8+
- LiveKit server (self-hosted or cloud)
- OpenAI API key
- Deepgram API key
- ElevenLabs API key (optional)
- Virtual environment

## Installation

### Automated Setup (Recommended)

```bash
# Navigate to project directory
cd ~/Desktop/telecom-voice-agent

# Run automated setup script
./setup.sh
```

### Manual Setup

1. **Clone and navigate to the project:**
   ```bash
   cd ~/Desktop/telecom-voice-agent
   ```

2. **Create and activate virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   # Install minimal dependencies first
   pip install -r requirements-minimal.txt
   
   # Install full dependencies (including LiveKit)
   pip install -r requirements.txt
   ```

4. **Initialize the database:**
   ```bash
   cd app
   python database/init_db.py
   cd ..
   ```

5. **Set up environment variables:**
   ```bash
   cd app
   python env_config.py
   ```

## Usage

### Complete System Setup

```bash
# 1. Run automated setup
./setup.sh

# 2. Activate virtual environment
source venv/bin/activate

# 3. Navigate to app directory
cd app

# 4. Set up environment variables
python env_config.py

# 5. Test complete system
python test_complete_setup.py

# 6. Start MCP server (in background)
fastmcp run mcp_server.py:mcp --transport http --host 127.0.0.1 --port 8000 &

# 7. Run voice agent
python telecom_voice_agent.py dev
```

### Voice Agent (Recommended)

The telecom voice agent provides a complete voice AI solution for customer service:

```bash
# Start voice agent in development mode
python telecom_voice_agent.py dev

# Start voice agent in production mode
python telecom_voice_agent.py
```

### API Server (Alternative)

For RESTful API access:

```bash
# Start the FastAPI server
python api_server.py
```

The server will start on `http://localhost:8000`

### API Documentation

Once the server is running, you can access:
- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## Testing

### Comprehensive Test Suite

The project includes extensive testing:

```bash
# Test complete system setup
python test_complete_setup.py

# Test voice agent setup
python test_voice_agent_setup.py

# Test PII redaction
python test_pii_redaction.py

# Test MCP server
python test_mcp_simple.py

# Test database operations
python database/test_db.py

# Run billing tests
python run_billing_tests.py

# Test specific billing scenarios
python test_billing_basic.py
python test_billing_complex.py
python test_billing_escalation.py
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `LIVEKIT_URL` | LiveKit server URL | `wss://your-livekit-server.com` |
| `LIVEKIT_API_KEY` | LiveKit API key | `your-api-key` |
| `LIVEKIT_API_SECRET` | LiveKit API secret | `your-api-secret` |
| `OPENAI_API_KEY` | OpenAI API key | `your-openai-api-key` |
| `DEEPGRAM_API_KEY` | Deepgram API key | `your-deepgram-api-key` |
| `SARVAM_API_KEY` | Sarvam API key (primary TTS) | `your-sarvam-api-key` |
| `SARVAM_VOICE` | Sarvam voice speaker | `anushka` |
| `ELEVENLABS_API_KEY` | ElevenLabs API key (fallback TTS) | `your-elevenlabs-api-key` |
| `TTS_VOICE_ID` | ElevenLabs voice ID | `21m00Tcm4TlvDq8ikWAM` |
| `TTS_MODEL` | ElevenLabs model | `eleven_turbo_v2` |
| `TTS_FALLBACK_VOICE` | OpenAI TTS voice (final fallback) | `nova` |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `8000` |
| `DEBUG` | Debug mode | `True` |

## Architecture

### Complete Pipeline
```
Audio Input → LiveKit STT → Raw Transcript → PII Redaction → Redacted Transcript → LLM → TTS → Audio Output
                                                      ↓
                                              Original Values → MCP Tools → Database
```

### Data Flow Security
```
Raw Audio → STT → Raw Transcript → PII Redaction → Redacted Transcript → LLM (sees redacted)
                                                      ↓
                                              Original Values → MCP Tools (get originals) → Database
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

## Features in Detail

### AI-Powered Support

The system uses OpenAI's GPT models to:
- Generate contextual responses
- Analyze customer sentiment
- Extract customer intent
- Provide step-by-step solutions
- Escalate to human agents when needed

### LiveKit Integration

- Real-time voice communication
- Room management
- Access token generation
- WebSocket connections
- Audio streaming

### Call Management

- Complete call lifecycle tracking
- Conversation history
- Call analytics
- Status management
- Session persistence

### Security Features

- **PII Redaction**: Automatic detection and masking of sensitive data
- **Session Management**: Secure conversation context handling
- **Data Protection**: Redacted transcripts for logs, original data for operations
- **Authentication**: Multi-factor customer verification

## Development

### Adding New Features

1. **New API Endpoints**: Add to `app/api_server.py`
2. **New Services**: Create in `app/services/`
3. **New MCP Tools**: Add to `app/mcp_server.py`
4. **New Tests**: Create in `app/test_*.py`

### Code Structure

- **Voice Agent**: `app/telecom_voice_agent.py` (1394 lines)
- **MCP Server**: `app/mcp_server.py` (1890 lines)
- **Database**: `app/database/` directory
- **PII Redaction**: `app/services/pii_redaction.py` (367 lines)
- **Tests**: Multiple test files covering all functionality

## Production Deployment

1. **Set up LiveKit server** (self-hosted or cloud)
2. **Configure environment variables**
3. **Set up reverse proxy** (nginx)
4. **Enable HTTPS**
5. **Set up monitoring and logging**
6. **Configure CORS properly**

## Troubleshooting

### Common Issues

1. **Import errors**: Make sure virtual environment is activated
2. **LiveKit connection**: Verify LiveKit server is running and credentials are correct
3. **OpenAI errors**: Check API key and quota
4. **Port conflicts**: Change port in environment variables
5. **Database errors**: Run `python database/init_db.py` to reinitialize

### Logs

Check console output for detailed error messages and debugging information.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions:
- Check the API documentation at `/docs`
- Review the logs for error messages
- Ensure all dependencies are installed
- Verify environment variables are set correctly
- Run `python test_complete_setup.py` to diagnose issues

## Documentation

- **Main Setup**: `SETUP_GUIDE.md`
- **Voice Agent**: `app/VOICE_AGENT_README.md`
- **MCP Server**: `app/MCP_README.md`
- **PII Redaction**: `app/services/PII_README.md`
- **Database**: `app/database/README.md`
