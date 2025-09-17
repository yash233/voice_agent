# Telecom Voice Agent - Architecture & Flow Diagrams

## 🏗️ System Architecture Overview

```mermaid
graph TB
    %% External Components
    subgraph "External Services"
        LIVEKIT[LiveKit Cloud/Server]
        OPENAI[OpenAI API]
        DEEPGRAM[Deepgram STT]
        SARVAM[Sarvam TTS]
        ELEVENLABS[ElevenLabs TTS]
        SMTP[SMTP Server]
    end

    %% Core Application Components
    subgraph "Telecom Voice Agent System"
        subgraph "Voice Agent Layer"
            VA[Telecom Voice Agent]
            VA_SESSION[Agent Session]
            VA_USERDATA[User Data Management]
        end

        subgraph "API Layer"
            API_SERVER[FastAPI Server]
            TOKEN_GEN[Token Generator]
        end

        subgraph "MCP Server Layer"
            MCP_SERVER[MCP Server]
            MCP_TOOLS[41 Telecom Tools]
        end

        subgraph "Security Layer"
            PII_REDACTION[PII Redaction Service]
            PII_SESSION[Redaction Sessions]
        end

        subgraph "Database Layer"
            DB_MANAGER[Database Manager]
            SQLITE[SQLite Database]
            DB_SCHEMA[51 Tables Schema]
        end

        subgraph "Services Layer"
            AUTH_SERVICE[Authentication Service]
            BILLING_SERVICE[Billing Service]
            SUPPORT_SERVICE[Support Service]
            USAGE_SERVICE[Usage Service]
        end
    end

    %% User Interface
    subgraph "Client Layer"
        WEB_CLIENT[Web Client]
        MOBILE_APP[Mobile App]
        PHONE[Phone Call]
    end

    %% Data Flow Connections
    WEB_CLIENT --> API_SERVER
    MOBILE_APP --> API_SERVER
    PHONE --> LIVEKIT

    API_SERVER --> TOKEN_GEN
    TOKEN_GEN --> LIVEKIT

    LIVEKIT --> VA
    VA --> VA_SESSION
    VA --> VA_USERDATA

    VA --> DEEPGRAM
    VA --> OPENAI
    VA --> SARVAM
    VA --> ELEVENLABS

    VA --> PII_REDACTION
    PII_REDACTION --> PII_SESSION

    VA --> MCP_SERVER
    MCP_SERVER --> MCP_TOOLS

    MCP_TOOLS --> DB_MANAGER
    DB_MANAGER --> SQLITE
    SQLITE --> DB_SCHEMA

    MCP_TOOLS --> AUTH_SERVICE
    MCP_TOOLS --> BILLING_SERVICE
    MCP_TOOLS --> SUPPORT_SERVICE
    MCP_TOOLS --> USAGE_SERVICE

    AUTH_SERVICE --> SMTP

    %% Styling
    classDef external fill:#e1f5fe
    classDef core fill:#f3e5f5
    classDef service fill:#e8f5e8
    classDef database fill:#fff3e0
    classDef client fill:#fce4ec

    class LIVEKIT,OPENAI,DEEPGRAM,SARVAM,ELEVENLABS,SMTP external
    class VA,VA_SESSION,VA_USERDATA,API_SERVER,TOKEN_GEN,MCP_SERVER,MCP_TOOLS,PII_REDACTION,PII_SESSION core
    class AUTH_SERVICE,BILLING_SERVICE,SUPPORT_SERVICE,USAGE_SERVICE service
    class DB_MANAGER,SQLITE,DB_SCHEMA database
    class WEB_CLIENT,MOBILE_APP,PHONE client
```

## 🔄 Complete Data Flow Diagram

```mermaid
sequenceDiagram
    participant User as Customer
    participant Client as Web/Mobile Client
    participant API as FastAPI Server
    participant LiveKit as LiveKit Server
    participant VA as Voice Agent
    participant STT as Deepgram STT
    participant PII as PII Redaction
    participant LLM as OpenAI LLM
    participant MCP as MCP Server
    participant DB as Database
    participant TTS as TTS Services
    participant SMTP as Email Server

    %% Initial Connection
    User->>Client: Access voice agent
    Client->>API: Request access token
    API->>LiveKit: Generate JWT token
    LiveKit-->>API: Return token
    API-->>Client: Return token + room info
    Client->>LiveKit: Connect with token
    LiveKit->>VA: Initialize agent session

    %% Voice Processing Loop
    loop Voice Conversation
        User->>LiveKit: Speak
        LiveKit->>VA: Audio stream
        VA->>STT: Convert speech to text
        STT-->>VA: Raw transcript
        
        %% PII Redaction
        VA->>PII: Process transcript
        PII->>PII: Detect sensitive data
        PII-->>VA: Redacted transcript + mappings
        
        %% LLM Processing
        VA->>LLM: Send redacted transcript
        LLM->>LLM: Analyze intent & context
        LLM-->>VA: Response with tool calls
        
        %% Tool Execution
        VA->>MCP: Execute telecom tools
        MCP->>DB: Query/update database
        DB-->>MCP: Return data
        MCP-->>VA: Tool results
        
        %% Response Generation
        VA->>LLM: Send tool results
        LLM-->>VA: Final response
        
        %% TTS Processing
        VA->>TTS: Convert response to speech
        alt Primary TTS (Sarvam)
            TTS->>TTS: Sarvam TTS
        else Fallback 1 (ElevenLabs)
            TTS->>TTS: ElevenLabs TTS
        else Fallback 2 (OpenAI)
            TTS->>TTS: OpenAI TTS
        end
        TTS-->>VA: Audio response
        VA->>LiveKit: Send audio
        LiveKit->>User: Play response
    end

    %% Authentication Flow
    Note over User,DB: Authentication Process
    VA->>MCP: authenticate_customer(phone)
    MCP->>DB: Query customer by phone
    DB-->>MCP: Customer data
    MCP->>SMTP: Send OTP email
    SMTP-->>User: OTP email
    User->>VA: Provide OTP
    VA->>MCP: verify_otp(phone, otp)
    MCP->>DB: Verify OTP
    DB-->>MCP: Verification result
    MCP-->>VA: Authentication success

    %% Billing Flow Example
    Note over User,DB: Billing Inquiry Example
    VA->>MCP: get_billing_summary(customer_id)
    MCP->>DB: Query billing data
    DB-->>MCP: Billing information
    MCP-->>VA: Billing summary
    VA->>LLM: Generate billing response
    LLM-->>VA: Natural language response
```

## 🧩 Component Architecture Details

### 1. Voice Agent Core (`telecom_voice_agent.py`)

```mermaid
graph TD
    subgraph "Voice Agent Core"
        MAIN[Main Agent Class]
        SESSION[Session Management]
        USERDATA[User Data Handler]
        AUDIO[Audio Processing]
        CONVERSATION[Conversation Flow]
    end

    subgraph "Session Components"
        AUTH[Authentication State]
        TRANSCRIPT[Transcript Management]
        PII_SESSION[PII Session ID]
        CALL_DATA[Call Metadata]
    end

    subgraph "Audio Pipeline"
        STT_HANDLER[STT Handler]
        TTS_HANDLER[TTS Handler]
        VAD[Voice Activity Detection]
        NOISE[Noise Cancellation]
    end

    subgraph "Integration Points"
        MCP_INTEGRATION[MCP Integration]
        PII_INTEGRATION[PII Integration]
        DB_INTEGRATION[Database Integration]
    end

    MAIN --> SESSION
    MAIN --> USERDATA
    MAIN --> AUDIO
    MAIN --> CONVERSATION

    SESSION --> AUTH
    SESSION --> TRANSCRIPT
    SESSION --> PII_SESSION
    SESSION --> CALL_DATA

    AUDIO --> STT_HANDLER
    AUDIO --> TTS_HANDLER
    AUDIO --> VAD
    AUDIO --> NOISE

    MAIN --> MCP_INTEGRATION
    MAIN --> PII_INTEGRATION
    MAIN --> DB_INTEGRATION
```

### 2. MCP Server Architecture (`mcp_server.py`)

```mermaid
graph TD
    subgraph "MCP Server Core"
        FASTMCP[FastMCP Server]
        TOOL_REGISTRY[Tool Registry]
        REQUEST_HANDLER[Request Handler]
        RESPONSE_FORMATTER[Response Formatter]
    end

    subgraph "Telecom Tools (41 Tools)"
        subgraph "Customer Management"
            AUTH_TOOL[authenticate_customer]
            PROFILE_TOOL[get_customer_profile]
            UPDATE_TOOL[update_contact_info]
        end

        subgraph "Billing & Payments"
            BILLING_TOOL[get_billing_summary]
            INVOICE_TOOL[list_invoices]
            PAYMENT_TOOL[make_payment]
            HISTORY_TOOL[get_payment_history]
        end

        subgraph "Usage & Monitoring"
            USAGE_TOOL[get_usage_summary]
            DETAILED_TOOL[get_detailed_usage]
            PROOF_TOOL[fetch_usage_proof]
        end

        subgraph "Support & Tickets"
            TICKET_TOOL[raise_ticket]
            STATUS_TOOL[get_ticket_status]
            ESCALATE_TOOL[escalate_ticket]
        end

        subgraph "Plans & Services"
            PLANS_TOOL[get_available_plans]
            CHANGE_TOOL[place_plan_change_order]
            VAS_TOOL[add_value_added_service]
        end

        subgraph "SIM & Devices"
            SIM_TOOL[get_sim_status]
            BLOCK_TOOL[block_sim]
            DEVICE_TOOL[get_device_info]
        end
    end

    subgraph "Database Layer"
        DB_MANAGER[Database Manager]
        CONNECTION_POOL[Connection Pool]
        QUERY_BUILDER[Query Builder]
    end

    subgraph "External Services"
        SMTP_SERVICE[SMTP Service]
        OTP_STORE[OTP Store]
        EMAIL_SENDER[Email Sender]
    end

    FASTMCP --> TOOL_REGISTRY
    TOOL_REGISTRY --> REQUEST_HANDLER
    REQUEST_HANDLER --> RESPONSE_FORMATTER

    REQUEST_HANDLER --> AUTH_TOOL
    REQUEST_HANDLER --> PROFILE_TOOL
    REQUEST_HANDLER --> UPDATE_TOOL
    REQUEST_HANDLER --> BILLING_TOOL
    REQUEST_HANDLER --> INVOICE_TOOL
    REQUEST_HANDLER --> PAYMENT_TOOL
    REQUEST_HANDLER --> HISTORY_TOOL
    REQUEST_HANDLER --> USAGE_TOOL
    REQUEST_HANDLER --> DETAILED_TOOL
    REQUEST_HANDLER --> PROOF_TOOL
    REQUEST_HANDLER --> TICKET_TOOL
    REQUEST_HANDLER --> STATUS_TOOL
    REQUEST_HANDLER --> ESCALATE_TOOL
    REQUEST_HANDLER --> PLANS_TOOL
    REQUEST_HANDLER --> CHANGE_TOOL
    REQUEST_HANDLER --> VAS_TOOL
    REQUEST_HANDLER --> SIM_TOOL
    REQUEST_HANDLER --> BLOCK_TOOL
    REQUEST_HANDLER --> DEVICE_TOOL

    AUTH_TOOL --> DB_MANAGER
    PROFILE_TOOL --> DB_MANAGER
    UPDATE_TOOL --> DB_MANAGER
    BILLING_TOOL --> DB_MANAGER
    INVOICE_TOOL --> DB_MANAGER
    PAYMENT_TOOL --> DB_MANAGER
    HISTORY_TOOL --> DB_MANAGER
    USAGE_TOOL --> DB_MANAGER
    DETAILED_TOOL --> DB_MANAGER
    PROOF_TOOL --> DB_MANAGER
    TICKET_TOOL --> DB_MANAGER
    STATUS_TOOL --> DB_MANAGER
    ESCALATE_TOOL --> DB_MANAGER
    PLANS_TOOL --> DB_MANAGER
    CHANGE_TOOL --> DB_MANAGER
    VAS_TOOL --> DB_MANAGER
    SIM_TOOL --> DB_MANAGER
    BLOCK_TOOL --> DB_MANAGER
    DEVICE_TOOL --> DB_MANAGER

    AUTH_TOOL --> SMTP_SERVICE
    SMTP_SERVICE --> OTP_STORE
    SMTP_SERVICE --> EMAIL_SENDER

    DB_MANAGER --> CONNECTION_POOL
    DB_MANAGER --> QUERY_BUILDER
```

### 3. PII Redaction Architecture (`pii_redaction.py`)

```mermaid
graph TD
    subgraph "PII Redaction Service"
        PII_MIDDLEWARE[PII Redaction Middleware]
        SESSION_MANAGER[Session Manager]
        PATTERN_DETECTOR[Pattern Detector]
        TOKEN_GENERATOR[Token Generator]
        MAPPING_STORE[Mapping Store]
    end

    subgraph "PII Patterns"
        PHONE_PATTERNS[Phone Number Patterns]
        EMAIL_PATTERNS[Email Patterns]
        ACCOUNT_PATTERNS[Account ID Patterns]
        PAYMENT_PATTERNS[Payment Patterns]
        SIM_PATTERNS[SIM/Network Patterns]
        GOVT_PATTERNS[Government ID Patterns]
        ADDRESS_PATTERNS[Address Patterns]
    end

    subgraph "Redaction Process"
        INPUT[Input Transcript]
        DETECTION[PII Detection]
        TOKENIZATION[Token Generation]
        REDACTION[Text Redaction]
        OUTPUT[Redacted Transcript]
        MAPPINGS[Original Mappings]
    end

    subgraph "Session Management"
        SESSION_ID[Session ID]
        TOKEN_MAP[Token Mapping]
        REVERSE_MAP[Reverse Mapping]
        REDACTION_COUNT[Redaction Count]
    end

    PII_MIDDLEWARE --> SESSION_MANAGER
    PII_MIDDLEWARE --> PATTERN_DETECTOR
    PII_MIDDLEWARE --> TOKEN_GENERATOR
    PII_MIDDLEWARE --> MAPPING_STORE

    PATTERN_DETECTOR --> PHONE_PATTERNS
    PATTERN_DETECTOR --> EMAIL_PATTERNS
    PATTERN_DETECTOR --> ACCOUNT_PATTERNS
    PATTERN_DETECTOR --> PAYMENT_PATTERNS
    PATTERN_DETECTOR --> SIM_PATTERNS
    PATTERN_DETECTOR --> GOVT_PATTERNS
    PATTERN_DETECTOR --> ADDRESS_PATTERNS

    INPUT --> DETECTION
    DETECTION --> TOKENIZATION
    TOKENIZATION --> REDACTION
    REDACTION --> OUTPUT
    REDACTION --> MAPPINGS

    SESSION_MANAGER --> SESSION_ID
    SESSION_MANAGER --> TOKEN_MAP
    SESSION_MANAGER --> REVERSE_MAP
    SESSION_MANAGER --> REDACTION_COUNT

    TOKEN_GENERATOR --> TOKEN_MAP
    MAPPING_STORE --> REVERSE_MAP
```

### 4. Database Architecture (`database/`)

```mermaid
graph TD
    subgraph "Database Layer"
        DB_MANAGER[Database Manager]
        CONNECTION[Connection Handler]
        SCHEMA[Schema Manager]
        INIT[Database Initializer]
    end

    subgraph "Database Schema (51 Tables)"
        subgraph "Core Entities"
            CUSTOMERS[customers]
            ACCOUNTS[accounts]
            SERVICES[services]
        end

        subgraph "Customer Management"
            CUSTOMER_KYC[customer_kyc]
            CUSTOMER_SENTIMENT[customer_sentiment_history]
            ADDRESSES[addresses]
            CUSTOMER_LOGIN[customer_login]
            CUSTOMER_PREFERENCES[customer_preferences]
        end

        subgraph "Billing & Payments"
            BILLS[bills]
            INVOICES[invoices]
            PAYMENTS[payments]
            PAYMENT_METHODS[payment_methods]
            BILLING_CYCLES[billing_cycles]
        end

        subgraph "Usage & Monitoring"
            USAGE_LOGS[usage_logs]
            DATA_USAGE[data_usage]
            VOICE_USAGE[voice_usage]
            SMS_USAGE[sms_usage]
        end

        subgraph "Support & Tickets"
            TICKETS[tickets]
            TICKET_HISTORY[ticket_history]
            ESCALATIONS[escalations]
            KNOWLEDGE_BASE[knowledge_base]
        end

        subgraph "Plans & Services"
            PLANS[plans]
            PLAN_FEATURES[plan_features]
            SERVICE_PACKAGES[service_packages]
            VALUE_ADDED_SERVICES[value_added_services]
        end

        subgraph "SIM & Devices"
            SIM_CARDS[sim_cards]
            DEVICES[devices]
            DEVICE_INVENTORY[device_inventory]
            SIM_INVENTORY[sim_inventory]
        end

        subgraph "Network & Infrastructure"
            NETWORK_NODES[network_nodes]
            TOWERS[towers]
            ROAMING_PARTNERS[roaming_partners]
        end

        subgraph "Security & Compliance"
            SECURITY_ALERTS[security_alerts]
            AUDIT_LOGS[audit_logs]
            COMPLIANCE_REPORTS[compliance_reports]
        end

        subgraph "Analytics & Reporting"
            CALL_LOGS[call_logs]
            PERFORMANCE_METRICS[performance_metrics]
            CUSTOMER_ANALYTICS[customer_analytics]
        end
    end

    DB_MANAGER --> CONNECTION
    DB_MANAGER --> SCHEMA
    DB_MANAGER --> INIT

    CONNECTION --> CUSTOMERS
    CONNECTION --> ACCOUNTS
    CONNECTION --> SERVICES
    CONNECTION --> CUSTOMER_KYC
    CONNECTION --> CUSTOMER_SENTIMENT
    CONNECTION --> ADDRESSES
    CONNECTION --> CUSTOMER_LOGIN
    CONNECTION --> CUSTOMER_PREFERENCES
    CONNECTION --> BILLS
    CONNECTION --> INVOICES
    CONNECTION --> PAYMENTS
    CONNECTION --> PAYMENT_METHODS
    CONNECTION --> BILLING_CYCLES
    CONNECTION --> USAGE_LOGS
    CONNECTION --> DATA_USAGE
    CONNECTION --> VOICE_USAGE
    CONNECTION --> SMS_USAGE
    CONNECTION --> TICKETS
    CONNECTION --> TICKET_HISTORY
    CONNECTION --> ESCALATIONS
    CONNECTION --> KNOWLEDGE_BASE
    CONNECTION --> PLANS
    CONNECTION --> PLAN_FEATURES
    CONNECTION --> SERVICE_PACKAGES
    CONNECTION --> VALUE_ADDED_SERVICES
    CONNECTION --> SIM_CARDS
    CONNECTION --> DEVICES
    CONNECTION --> DEVICE_INVENTORY
    CONNECTION --> SIM_INVENTORY
    CONNECTION --> NETWORK_NODES
    CONNECTION --> TOWERS
    CONNECTION --> ROAMING_PARTNERS
    CONNECTION --> SECURITY_ALERTS
    CONNECTION --> AUDIT_LOGS
    CONNECTION --> COMPLIANCE_REPORTS
    CONNECTION --> CALL_LOGS
    CONNECTION --> PERFORMANCE_METRICS
    CONNECTION --> CUSTOMER_ANALYTICS
```

## 🔄 Detailed Conversation Flow

```mermaid
stateDiagram-v2
    [*] --> InitialGreeting
    InitialGreeting --> AuthenticationRequest
    AuthenticationRequest --> PhoneNumberInput
    PhoneNumberInput --> PhoneValidation
    PhoneValidation --> OTPRequest
    OTPRequest --> OTPInput
    OTPInput --> OTPValidation
    OTPValidation --> AuthenticationSuccess
    OTPValidation --> AuthenticationFailure
    AuthenticationFailure --> OTPRequest
    AuthenticationSuccess --> ServiceMenu
    ServiceMenu --> BillingInquiry
    ServiceMenu --> UsageInquiry
    ServiceMenu --> SupportRequest
    ServiceMenu --> PlanManagement
    ServiceMenu --> SIMManagement
    ServiceMenu --> PaymentProcessing
    
    BillingInquiry --> GetBillingSummary
    GetBillingSummary --> BillingResponse
    BillingResponse --> AdditionalBillingHelp
    AdditionalBillingHelp --> PaymentProcessing
    AdditionalBillingHelp --> ServiceMenu
    
    UsageInquiry --> GetUsageSummary
    GetUsageSummary --> UsageResponse
    UsageResponse --> UsageDetails
    UsageDetails --> ServiceMenu
    
    SupportRequest --> CreateTicket
    CreateTicket --> TicketConfirmation
    TicketConfirmation --> ServiceMenu
    
    PlanManagement --> GetAvailablePlans
    GetAvailablePlans --> PlanSelection
    PlanSelection --> PlanChangeOrder
    PlanChangeOrder --> ServiceMenu
    
    SIMManagement --> GetSIMStatus
    GetSIMStatus --> SIMAction
    SIMAction --> ServiceMenu
    
    PaymentProcessing --> ProcessPayment
    ProcessPayment --> PaymentConfirmation
    PaymentConfirmation --> ServiceMenu
    
    ServiceMenu --> CallEnd
    CallEnd --> [*]
```

## 🛡️ Security Architecture

```mermaid
graph TD
    subgraph "Security Layers"
        subgraph "Authentication Layer"
            PHONE_AUTH[Phone Authentication]
            OTP_AUTH[OTP Verification]
            SESSION_AUTH[Session Management]
        end

        subgraph "Data Protection Layer"
            PII_DETECTION[PII Detection]
            PII_REDACTION[PII Redaction]
            ENCRYPTION[Data Encryption]
        end

        subgraph "Access Control Layer"
            TOOL_ACCESS[Tool Access Control]
            DB_ACCESS[Database Access Control]
            API_ACCESS[API Access Control]
        end

        subgraph "Audit Layer"
            AUDIT_LOGGING[Audit Logging]
            SECURITY_ALERTS[Security Alerts]
            COMPLIANCE[Compliance Monitoring]
        end
    end

    subgraph "Data Flow Security"
        RAW_DATA[Raw User Input]
        REDACTED_DATA[Redacted Data]
        PROCESSED_DATA[Processed Data]
        STORED_DATA[Stored Data]
    end

    RAW_DATA --> PII_DETECTION
    PII_DETECTION --> PII_REDACTION
    PII_REDACTION --> REDACTED_DATA
    REDACTED_DATA --> PROCESSED_DATA
    PROCESSED_DATA --> ENCRYPTION
    ENCRYPTION --> STORED_DATA

    PHONE_AUTH --> OTP_AUTH
    OTP_AUTH --> SESSION_AUTH
    SESSION_AUTH --> TOOL_ACCESS
    TOOL_ACCESS --> DB_ACCESS
    DB_ACCESS --> API_ACCESS

    AUDIT_LOGGING --> SECURITY_ALERTS
    SECURITY_ALERTS --> COMPLIANCE
```

## 📊 Performance & Scalability Architecture

```mermaid
graph TD
    subgraph "Performance Optimization"
        subgraph "Caching Layer"
            REDIS_CACHE[Redis Cache]
            MEMORY_CACHE[Memory Cache]
            SESSION_CACHE[Session Cache]
        end

        subgraph "Load Balancing"
            LOAD_BALANCER[Load Balancer]
            MCP_CLUSTER[MCP Server Cluster]
            DB_CLUSTER[Database Cluster]
        end

        subgraph "Async Processing"
            ASYNC_QUEUE[Async Queue]
            BACKGROUND_TASKS[Background Tasks]
            EVENT_DRIVEN[Event-Driven Processing]
        end

        subgraph "Monitoring"
            METRICS[Performance Metrics]
            LOGGING[Structured Logging]
            ALERTING[Alerting System]
        end
    end

    subgraph "Scalability Components"
        HORIZONTAL_SCALE[Horizontal Scaling]
        VERTICAL_SCALE[Vertical Scaling]
        AUTO_SCALE[Auto Scaling]
        FAILOVER[Failover Systems]
    end

    LOAD_BALANCER --> MCP_CLUSTER
    MCP_CLUSTER --> DB_CLUSTER
    DB_CLUSTER --> REDIS_CACHE
    REDIS_CACHE --> MEMORY_CACHE
    MEMORY_CACHE --> SESSION_CACHE

    ASYNC_QUEUE --> BACKGROUND_TASKS
    BACKGROUND_TASKS --> EVENT_DRIVEN

    METRICS --> LOGGING
    LOGGING --> ALERTING

    HORIZONTAL_SCALE --> AUTO_SCALE
    VERTICAL_SCALE --> FAILOVER
```

## 🔧 Deployment Architecture

```mermaid
graph TD
    subgraph "Development Environment"
        DEV_VA[Voice Agent Dev]
        DEV_MCP[MCP Server Dev]
        DEV_DB[SQLite Dev]
        DEV_API[API Server Dev]
    end

    subgraph "Production Environment"
        PROD_VA[Voice Agent Prod]
        PROD_MCP[MCP Server Prod]
        PROD_DB[PostgreSQL Prod]
        PROD_API[API Server Prod]
        PROD_REDIS[Redis Cache]
        PROD_LB[Load Balancer]
    end

    subgraph "Cloud Services"
        LIVEKIT_CLOUD[LiveKit Cloud]
        OPENAI_CLOUD[OpenAI Cloud]
        DEEPGRAM_CLOUD[Deepgram Cloud]
        SARVAM_CLOUD[Sarvam Cloud]
    end

    subgraph "Monitoring & Logging"
        PROMETHEUS[Prometheus]
        GRAFANA[Grafana]
        ELK_STACK[ELK Stack]
        ALERT_MANAGER[Alert Manager]
    end

    DEV_VA --> DEV_MCP
    DEV_MCP --> DEV_DB
    DEV_API --> DEV_VA

    PROD_LB --> PROD_VA
    PROD_LB --> PROD_MCP
    PROD_LB --> PROD_API
    PROD_VA --> PROD_DB
    PROD_MCP --> PROD_DB
    PROD_VA --> PROD_REDIS
    PROD_MCP --> PROD_REDIS

    PROD_VA --> LIVEKIT_CLOUD
    PROD_VA --> OPENAI_CLOUD
    PROD_VA --> DEEPGRAM_CLOUD
    PROD_VA --> SARVAM_CLOUD

    PROMETHEUS --> GRAFANA
    ELK_STACK --> ALERT_MANAGER
    PROD_VA --> PROMETHEUS
    PROD_MCP --> PROMETHEUS
    PROD_DB --> PROMETHEUS
```

## 📋 System Requirements & Dependencies

### Core Dependencies
- **Python 3.9+**: Main runtime environment
- **LiveKit Agents**: Voice AI framework
- **FastMCP**: MCP server implementation
- **SQLite/PostgreSQL**: Database management
- **FastAPI**: REST API framework

### External API Dependencies
- **LiveKit Cloud**: Real-time communication
- **OpenAI API**: LLM and TTS services
- **Deepgram API**: Speech-to-text
- **Sarvam API**: Primary TTS (Hindi/English)
- **ElevenLabs API**: Fallback TTS
- **SMTP Server**: Email notifications

### Security Dependencies
- **PII Redaction**: Custom implementation
- **JWT Tokens**: Authentication
- **Encryption**: Data protection
- **Audit Logging**: Compliance

### Performance Dependencies
- **Redis**: Caching and session storage
- **Async Processing**: Background tasks
- **Load Balancing**: Scalability
- **Monitoring**: Performance tracking

---

**Total Components**: 15+ core components
**Total Tools**: 41 MCP tools
**Database Tables**: 51 tables
**Security Layers**: 4 layers
**External APIs**: 6 services
**Deployment Options**: 2 environments (Dev/Prod)
