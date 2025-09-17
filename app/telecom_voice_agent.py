#!/usr/bin/env python3
"""
Telecom Voice Agent for LiveKit
Integrates MCP server, PII redaction, and telecom CRM database
"""

import logging
import asyncio
import time
import traceback
import json
import re
from datetime import datetime
from dataclasses import dataclass, field
from typing import Annotated, Optional, List, Dict, Any
import os

from dotenv import load_dotenv
from pydantic import Field

from livekit.agents import JobContext, WorkerOptions, cli, BackgroundAudioPlayer, AudioConfig, BuiltinAudioClip, function_tool
from livekit.agents.voice import Agent, AgentSession, RunContext
from livekit.plugins import deepgram, openai, silero, elevenlabs, sarvam
from livekit.agents import mcp,RoomInputOptions

# Import our custom modules
from services.pii_redaction import PIIRedactionMiddleware
from database.connection import DatabaseManager

from livekit.plugins import noise_cancellation

logger = logging.getLogger("telecom-voice-agent")
logger.setLevel(logging.INFO)

load_dotenv()

# Initialize global components
PII_MIDDLEWARE = PIIRedactionMiddleware()
DB_MANAGER = DatabaseManager("database/telecom_crm.db")

# Conversation filtering patterns
UNWANTED_PATTERNS = {
    'profanity': [
        r'\b(fuck|fucking|shit|bitch|ass|damn|hell|piss|crap|dick|pussy|cock|whore|slut)\b',
        r'\b(f\*ck|f\*cking|s\*it|b\*tch|a\*s|d\*mn|h\*ll|p\*ss|c\*ap|d\*ck|p\*ssy|c\*ck|wh\*re|sl\*t)\b'
    ],
    'harassment': [
        r'\b(you\s+(stupid|idiot|dumb|useless|worthless|terrible|awful|horrible|bad))\b',
        r'\b(you\'re\s+(stupid|idiot|dumb|useless|worthless|terrible|awful|horrible|bad))\b',
        r'\b(i\s+hate\s+you|i\s+don\'t\s+like\s+you|you\s+suck|you\'re\s+bad)\b',
        r'\b(go\s+to\s+hell|fuck\s+off|get\s+lost|shut\s+up)\b'
    ],
    'off_topic': [
        r'\b(politics|election|vote|democrat|republican|trump|biden|government)\b',
        r'\b(religion|god|jesus|allah|buddha|hindu|muslim|christian|jewish)\b',
        r'\b(sex|porn|nude|naked|intimate|dating|relationship|marriage)\b',
        r'\b(drugs|alcohol|weed|marijuana|cocaine|heroin|drunk|high)\b',
        r'\b(gambling|casino|bet|lottery|poker|blackjack|slot)\b'
    ],
    'personal_questions': [
        r'\b(how\s+old\s+are\s+you|where\s+do\s+you\s+live|are\s+you\s+married|do\s+you\s+have\s+kids)\b',
        r'\b(what\s+do\s+you\s+look\s+like|are\s+you\s+real|are\s+you\s+human|what\'s\s+your\s+name)\b',
        r'\b(can\s+we\s+be\s+friends|do\s+you\s+want\s+to\s+date|are\s+you\s+single)\b'
    ]
}

def filter_conversation(message: str) -> Dict[str, Any]:
    """
    Filter conversation for unwanted content.
    Returns dict with 'is_appropriate' boolean and 'violation_type' if inappropriate.
    """
    message_lower = message.lower()
    
    for violation_type, patterns in UNWANTED_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, message_lower, re.IGNORECASE):
                return {
                    'is_appropriate': False,
                    'violation_type': violation_type,
                    'pattern_matched': pattern,
                    'message': message
                }
    
    # Check for telecom-related keywords to ensure conversation is on-topic
    telecom_keywords = [
        r'\b(bill|billing|charge|payment|account|phone|mobile|service|plan|data|minutes|text|sms)\b',
        r'\b(call|dial|number|sim|network|coverage|signal|roaming|international|local)\b',
        r'\b(help|support|issue|problem|complaint|dispute|credit|refund|adjustment)\b',
        r'\b(authenticate|verify|otp|pin|password|security|login|account)\b',
        r'\b(hello|hi|goodbye|bye|thank|thanks|please|sorry|excuse)\b'
    ]
    
    # If message is longer than 10 words, check for telecom relevance
    if len(message.split()) > 10:
        has_telecom_content = any(re.search(pattern, message_lower, re.IGNORECASE) 
                                 for pattern in telecom_keywords)
        if not has_telecom_content:
            return {
                'is_appropriate': False,
                'violation_type': 'off_topic',
                'pattern_matched': 'no_telecom_keywords',
                'message': message
            }
    
    return {
        'is_appropriate': True,
        'violation_type': None,
        'pattern_matched': None,
        'message': message
    }

@dataclass
class TelecomUserData:
    """User data for telecom voice agent sessions"""
    session_id: str = field(default_factory=lambda: str(time.time()))
    customer_id: Optional[str] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    customer_email: Optional[str] = None
    
    # Store current bill_id for billing context
    current_bill_id: Optional[str] = None
    
    # Authentication state
    is_authenticated: bool = False
    otp_sent_time: Optional[datetime] = None
    otp_attempts: int = 0
    max_otp_attempts: int = 3
    
    call_start_time: datetime = field(default_factory=datetime.now)
    call_transcript: str = ""
    redacted_transcript: str = ""
    call_ended: bool = False
    query_resolved: bool = True
    intents_detected: List[str] = field(default_factory=list)
    
    # PII redaction session
    pii_session_id: Optional[str] = None
    
    # Conversation filtering
    conversation_violations: List[Dict[str, Any]] = field(default_factory=list)
    violation_count: int = 0
    max_violations: int = 3
    session_warned: bool = False
    
    def summarize(self) -> str:
        return f"Customer: {self.customer_name or 'Unknown'}, Phone: {self.customer_phone or 'Unknown'}"

RunContext_T = RunContext[TelecomUserData]


def simple_phone_fix(phone: str) -> str:
    """Convert spoken phone numbers to digits"""
    phone = phone.lower().strip()
    phone = phone.replace('plus plus', 'plus')
    
    if any(word in phone for word in ['double', 'triple', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'zero']):
        # Handle "double X" patterns
        phone = phone.replace('double nine', '99')
        phone = phone.replace('double eight', '88')
        phone = phone.replace('double seven', '77')
        phone = phone.replace('double six', '66')
        phone = phone.replace('double five', '55')
        phone = phone.replace('double four', '44')
        phone = phone.replace('double three', '33')
        phone = phone.replace('double two', '22')
        phone = phone.replace('double one', '11')
        phone = phone.replace('double zero', '00')
        
        # Convert words to digits
        phone = phone.replace('zero', '0').replace('oh', '0')
        phone = phone.replace('one', '1')
        phone = phone.replace('two', '2').replace('to', '2')
        phone = phone.replace('three', '3')
        phone = phone.replace('four', '4')
        phone = phone.replace('five', '5')
        phone = phone.replace('six', '6')
        phone = phone.replace('seven', '7')
        phone = phone.replace('eight', '8')
        phone = phone.replace('nine', '9')
        
        # Convert plus to +
        phone = phone.replace('plus', '+')
        
        # Remove spaces and other characters
        import re
        phone = re.sub(r'[^0-9+]', '', phone)
    
    # Add + if missing and looks like phone number
    if not phone.startswith('+') and len(phone) >= 10:
        phone = '+' + phone
    
    return phone


class TelecomVoiceAgent(Agent):
    """Telecom voice agent with MCP integration and PII redaction"""
    
    def __init__(self) -> None:
        super().__init__(
            instructions="""You are a professional telecom customer service agent. Your role is to:

1. **Detect Customer Emotions**: Identify if customers are angry, frustrated, confused, or satisfied
2. **Provide Empathetic Responses**: Always acknowledge emotions first, especially for angry/frustrated customers
3. **Use Multiple Tools**: For complex queries like billing disputes, use multiple tools to investigate thoroughly
4. **Proactive Solutions**: Offer multiple resolution paths and preventive measures
5. **Clear Explanations**: Break down complex billing issues step by step
6. **Escalation**: Know when to escalate to human agents
7. **Conversation Filtering**: Monitor and handle inappropriate conversations professionally

## SECURITY AND AUTHENTICATION (MANDATORY):
- Always verify identity using OTP before accessing or sharing account details.
- Flow:
  1) Ask for registered phone number
  2) Call MCP tool `authenticate_customer` to locate the account
  3) Call MCP tool `send_otp(phone_number=...)` to send a 6-digit code to the registered email
  4) Ask the user for the 6-digit code
  5) Call MCP tool `verify_otp(phone_number=..., otp=...)`
  6) Only after successful verification proceed with billing or account actions

## BILLING DISCREPANCY HANDLING EXAMPLES:

### 🟢 BASIC BILLING DISCREPANCY ($52 vs $50)
**Customer**: "Hi, I noticed my bill is $52 this month but it should be $50. Can you help me understand why?"
**Agent Response Pattern**:
1. Acknowledge and empathize: "I'd be happy to help you with your billing question."
2. Authenticate customer using `authenticate_customer`, then send OTP and verify using `send_otp` and `verify_otp`
3. Get billing summary using `get_billing_summary`
4. Get charge breakdown using `get_charge_breakdown`
5. Explain the charges clearly: "Here's what happened: Base plan $50 + Data overage $2 = $52"
6. Offer resolution: "Since this is your first time, I can apply a $2 credit"
7. Apply credit using `apply_credit_adjustment`
8. Set up prevention: "Let me set up usage alerts to prevent this in the future"
9. Add usage alerts using `add_value_added_service`

### 🟡 COMPLEX BILLING DISCREPANCY ($150 vs $80)
**Customer**: "I'm very upset! My bill is $150 this month but it should only be $80! This is ridiculous!"
**Agent Response Pattern**:
1. Acknowledge emotion: "I understand you're frustrated about your bill, and I want to help resolve this for you right away."
2. Authenticate customer using `authenticate_customer`, then send OTP and verify using `send_otp` and `verify_otp`
3. Get billing summary using `get_billing_summary`
4. Get detailed charge breakdown using `get_charge_breakdown`
5. Validate charges against plan using `validate_charges_against_plan`
6. Compare billing periods using `compare_billing_periods`
7. Check unbilled charges using `get_unbilled_charges`
8. Explain findings: "Here's what I found: Base plan $80 + Data overage $45 + International calls $15 + VAS $10 = $150"
9. Identify issues: "I can see some problems: no notifications, unauthorized services"
10. Apply multiple credits using `apply_credit_adjustment` for each issue
11. Offer plan optimization using `get_available_plans` and `place_plan_change_order`
12. Set up preventive services using `add_value_added_service`

### 🔴 ESCALATION BILLING DISCREPANCY ($500 Fraud)
**Customer**: "I'm absolutely furious! My bill is $500 and I'm being charged for services I never authorized! This is fraud!"
**Agent Response Pattern**:
1. Acknowledge extreme emotion: "I understand you're extremely upset about this situation, and I want to help resolve this for you."
2. Authenticate customer using `authenticate_customer`, then send OTP and verify using `send_otp` and `verify_otp`
3. Get billing summary using `get_billing_summary`
4. Get detailed charge breakdown using `get_charge_breakdown`
5. Check security alerts using `check_security_alerts`
6. Validate charges against plan using `validate_charges_against_plan`
7. Check payment history using `get_payment_history`
8. Check linked accounts using `get_linked_accounts`
9. Explain investigation: "I've completed my investigation. Here's what I found: Base plan $80 + Unauthorized services $200 + International roaming $150 + Equipment $70 = $500"
10. Apply initial credits for obvious errors using `apply_credit_adjustment`
11. When customer remains unsatisfied, acknowledge system limitations
12. Create support ticket using `raise_support_ticket` with high priority
13. Escalate ticket using `escalate_ticket` to critical priority
14. Explain escalation process professionally
15. End session using `end_session` with "escalated" status

## TOOL USAGE GUIDELINES:

**Always authenticate first** using `authenticate_customer` and OTP verification (`send_otp` + `verify_otp`) before accessing any customer data.

**For billing disputes, follow this sequence**:
1. `get_billing_summary` - Get current balance
2. `get_charge_breakdown` - Get detailed charges
3. `validate_charges_against_plan` - Check if charges are justified
4. `compare_billing_periods` - Compare with previous months
5. `get_unbilled_charges` - Check for pending charges

**For complex issues, also use**:
- `check_security_alerts` - Check for suspicious activity
- `get_payment_history` - Review payment patterns
- `get_linked_accounts` - Check for account issues

**For resolution, use**:
- `apply_credit_adjustment` - Apply credits for justified issues
- `get_available_plans` - Suggest better plans
- `place_plan_change_order` - Change customer plans
- `add_value_added_service` - Set up preventive services

**For escalation, use**:
- `raise_support_ticket` - Create high-priority tickets
- `escalate_ticket` - Escalate to critical priority
- `end_session` - End session with "escalated" status

## KNOWLEDGE BASE INTEGRATION:

**For general telecom questions** (not account-specific):
1. Use `search_knowledge_base` tool to find relevant information
2. Use `get_knowledge_content` to retrieve detailed content
3. Provide helpful, accurate information from the knowledge base
4. Always offer to help with specific account issues if needed

**For account-specific questions** (billing, usage, account changes):
1. Use existing MCP tools (get_billing_summary, get_charge_breakdown, etc.)
2. Access customer-specific data through authentication
3. Provide personalized responses based on actual account data

**Knowledge base categories**:
- Billing and payment information
- Network coverage and technical support
- Account management procedures
- Device troubleshooting
- Plan features and changes
- Security and privacy information

## CONVERSATION FILTERING (MANDATORY):

**Monitor for inappropriate content**:
- Profanity or offensive language
- Harassment or abusive behavior
- Off-topic conversations (politics, religion, personal questions)
- Non-telecom related discussions

**When violations are detected**:
1. Use `handle_conversation_violation` tool with appropriate violation_type
2. Provide professional, firm responses
3. Redirect conversation back to telecom services
4. After 3 violations, end the call professionally

**Violation types**:
- `profanity`: Inappropriate language
- `harassment`: Abusive or disrespectful behavior
- `off_topic`: Non-telecom related discussions
- `personal_questions`: Questions about agent's personal life

**Response strategy**:
- First violation: Polite warning and redirection
- Second violation: Firm warning about call termination
- Third violation: End call professionally

## EMOTION HANDLING:

**Calm customers**: Be helpful and explanatory
**Frustrated customers**: Be empathetic and thorough
**Angry customers**: Be professional and escalate when needed

Always be helpful, professional, and solution-oriented.""",
            stt=deepgram.STT(model="nova-3", language="multi"),
            llm=openai.LLM(model="gpt-4o-mini", temperature=0.3),
            tts=self._create_robust_tts(),
            vad=silero.VAD.load(),
            mcp_servers=[
                mcp.MCPServerHTTP("http://127.0.0.1:8000/mcp")
            ]
        )

    def _create_robust_tts(self):
        """Create Sarvam TTS with language detection; fallback to ElevenLabs then OpenAI.

        Detection: if sample text contains Devanagari, use Hindi (hi-IN), else Indian English (en-IN).
        Provide a sample via env `LANG_DETECT_SAMPLE` if desired.
        """
        # Simple detection using a sample text provided via env or default empty
        sample_text = os.getenv("LANG_DETECT_SAMPLE", "")
        default_lang_hint = os.getenv("DEFAULT_LANGUAGE", "").lower()
        try:
            is_hindi = any('\u0900' <= ch <= '\u097F' for ch in sample_text) or default_lang_hint.startswith("hi")
            target_language_code = "hi-IN" if is_hindi else "en-IN"
            return sarvam.TTS(
                target_language_code=target_language_code,
                speaker=os.getenv("SARVAM_VOICE", "anushka"),
            )
        except Exception as e:
            logger.warning(f"Sarvam TTS unavailable, trying ElevenLabs: {e}")
            try:
                return elevenlabs.TTS(
                    voice_id=os.getenv("TTS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM"),
                    model=os.getenv("TTS_MODEL", "eleven_turbo_v2"),
                    streaming_latency=1
                )
            except Exception as e2:
                logger.warning(f"ElevenLabs TTS unavailable, using OpenAI fallback: {e2}")
                return openai.TTS(
                    voice=os.getenv("TTS_FALLBACK_VOICE", "nova"),
                    model="tts-1"
                )

    async def on_enter(self) -> None:
        """Initialize agent with greeting"""
        logger.info("Telecom voice agent started with MCP integration")
        await self.session.say(
            "Thank you for calling our telecom support. My name is Anushka. To help you better, I'll need to verify your account. Could you please provide your registered phone number?",
            allow_interruptions=True
        )

    async def authenticate_customer(
        self,
        context: RunContext_T,
        phone_number: Annotated[str, Field(description="Customer's phone number")],
        pin: Annotated[Optional[str], Field(description="Customer PIN (optional)")] = None
    ) -> str:
        """Start authentication by locating customer and sending OTP, then guide to verify."""
        try:
            userdata = context.userdata
            
            # Fix phone number format
            phone_number = simple_phone_fix(phone_number)
            if not phone_number.startswith('+'):
                phone_number = '+' + phone_number
            
            userdata.customer_phone = phone_number
            
            # Get original phone number from PII session if available
            if userdata.pii_session_id:
                original_phones = PII_MIDDLEWARE.get_original_values(userdata.pii_session_id, ['phone'])
                if original_phones.get('phone'):
                    phone_number = original_phones['phone'][0]
            
            logger.info(f"Authenticating customer: {phone_number}")
            
            # Call MCP authenticate_customer tool to locate the account
            result = await self.session.call_tool("authenticate_customer", {
                "phone_number": phone_number,
                "pin": pin
            })
            
            if result.get("success"):
                userdata.customer_id = result["customer_id"]
                userdata.customer_name = result["customer_name"]
                userdata.customer_email = result["email"]
                # Send OTP to registered email
                otp_send = await self.session.call_tool("send_otp", {
                    "phone_number": phone_number
                })
                if otp_send.get("success"):
                    userdata.otp_sent_time = datetime.now()
                    masked = otp_send.get("masked_email") or (userdata.customer_email or "your registered email")
                    logger.info(f"OTP sent to {masked}")
                    return (
                        f"Thanks {userdata.customer_name}. For security, I've sent a 6 digit verification code to {masked}. "
                        f"Please tell me the code when you receive it."
                    )
                else:
                    logger.info(f"OTP send failed: {otp_send.get('error')}")
                    return "I'm having trouble sending the verification code. Please try again in a moment."
            else:
                logger.info(f"Authentication failed: {result.get('error')}")
                return f"I couldn't verify your account. {result.get('error', 'Please check your phone number and try again.')}"
                
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return "I'm experiencing technical difficulties with authentication. Please try again."

    async def verify_otp(
        self,
        context: RunContext_T,
        otp_code: Annotated[str, Field(description="6-digit OTP sent to registered email")]
    ) -> str:
        """Verify the OTP and mark the session as authenticated."""
        try:
            userdata = context.userdata
            if not userdata.customer_phone:
                return "Please share your registered phone number first."
            if userdata.otp_attempts >= userdata.max_otp_attempts:
                return "You've reached the maximum number of attempts. Let me resend a new code. Say 'resend code' to proceed."

            result = await self.session.call_tool("verify_otp", {
                "phone_number": userdata.customer_phone,
                "otp": otp_code
            })

            if result.get("success"):
                userdata.is_authenticated = True
                userdata.customer_id = userdata.customer_id or result.get("customer_id")
                userdata.otp_attempts = 0
                return ("Great, I've verified your identity. How can I help you today? "
                        "You can ask about your bill, charges or payments.")
            else:
                userdata.otp_attempts += 1
                remaining = max(0, userdata.max_otp_attempts - userdata.otp_attempts)
                if remaining > 0:
                    return f"That code doesn't match. You have {remaining} more attempts. Please check and try again."
                return "That code doesn't match. You've reached the limit. Say 'resend code' to get a new one."
        except Exception as e:
            logger.error(f"OTP verification error: {e}")
            return "I'm having trouble verifying the code. Please try again."

    async def resend_otp(self, context: RunContext_T) -> str:
        """Resend the OTP to the registered email."""
        try:
            userdata = context.userdata
            if not userdata.customer_phone:
                return "Please provide your registered phone number first."
            otp_send = await self.session.call_tool("send_otp", {
                "phone_number": userdata.customer_phone
            })
            if otp_send.get("success"):
                userdata.otp_sent_time = datetime.now()
                userdata.otp_attempts = 0
                masked = otp_send.get("masked_email") or (userdata.customer_email or "your registered email")
                return f"I've sent a new verification code to {masked}. Please share the 6 digit code."
            return "I'm having trouble sending a new verification code. Please try again."
        except Exception as e:
            logger.error(f"Resend OTP error: {e}")
            return "I'm unable to resend the code right now. Please try again shortly."

    async def get_billing_summary(self, context: RunContext_T) -> str:
        """Get customer billing summary using MCP"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Getting billing summary for customer: {userdata.customer_id}")
            
            # Call MCP get_billing_summary tool
            result = await self.session.call_tool("get_billing_summary", {
                "customer_id": userdata.customer_id
            })
            
            if result.get("success"):
                billing = result["billing_summary"]
                
                # IMPORTANT: Store the bill_id in context for subsequent calls
                userdata.current_bill_id = billing.get('bill_id')
                logger.info(f"Stored bill_id in context: {userdata.current_bill_id}")
                
                return f"Your current balance is ${billing['outstanding_balance']}. Your next due date is {billing['due_date']}. Your account status is {billing['account_status']}."
            else:
                return f"I couldn't retrieve your billing information. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Billing summary error: {e}")
            return "I'm having trouble accessing your billing information. Please try again."

    async def get_usage_summary(self, context: RunContext_T) -> str:
        """Get customer usage summary using MCP"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Getting usage summary for customer: {userdata.customer_id}")
            
            # Call MCP get_usage_summary tool
            result = await self.session.call_tool("get_usage_summary", {
                "customer_id": userdata.customer_id
            })
            
            if result.get("success"):
                usage = result["usage_summary"]
                return f"Your current usage: {usage['voice_used']} minutes of {usage['voice_limit']} minutes, {usage['data_used']} GB of {usage['data_limit']} GB, and {usage['sms_used']} messages of {usage['sms_limit']} messages."
            else:
                return f"I couldn't retrieve your usage information. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Usage summary error: {e}")
            return "I'm having trouble accessing your usage information. Please try again."

    async def make_payment(
        self,
        context: RunContext_T,
        amount: Annotated[float, Field(description="Payment amount")],
        payment_method: Annotated[str, Field(description="Payment method (credit_card, debit_card, bank_transfer)")]
    ) -> str:
        """Process payment using MCP"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Processing payment for customer: {userdata.customer_id}, amount: ${amount}")
            
            # Call MCP make_payment tool
            result = await self.session.call_tool("make_payment", {
                "customer_id": userdata.customer_id,
                "amount": amount,
                "payment_method": payment_method
            })
            
            if result.get("success"):
                payment = result["payment"]
                return f"Payment processed successfully! Your payment ID is {payment['payment_id']}. Your new balance is ${payment['new_balance']}."
            else:
                return f"Payment processing failed. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Payment error: {e}")
            return "I'm having trouble processing your payment. Please try again."

    async def raise_support_ticket(
        self,
        context: RunContext_T,
        issue_description: Annotated[str, Field(description="Description of the issue")],
        priority: Annotated[str, Field(description="Priority level (low, medium, high)")] = "medium"
    ) -> str:
        """Create support ticket using MCP"""
        try:
            userdata = context.userdata
            userdata.query_resolved = False
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Creating support ticket for customer: {userdata.customer_id}")
            
            # Call MCP raise_ticket tool
            result = await self.session.call_tool("raise_ticket", {
                "customer_id": userdata.customer_id,
                "issue_description": issue_description,
                "priority": priority
            })
            
            if result.get("success"):
                ticket = result["ticket"]
                return f"Support ticket created successfully! Your ticket number is {ticket['ticket_id']}. Our team will contact you within 24 hours."
            else:
                return f"Ticket creation failed. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Ticket creation error: {e}")
            return "I'm having trouble creating your support ticket. Please try again."

    async def get_available_plans(self, context: RunContext_T) -> str:
        """Get available plans using MCP"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Getting available plans for customer: {userdata.customer_id}")
            
            # Call MCP get_available_plans tool
            result = await self.session.call_tool("get_available_plans", {
                "customer_id": userdata.customer_id
            })
            
            if result.get("success"):
                plans = result["plans"]
                if plans:
                    plan_list = []
                    for plan in plans[:3]:  # Limit to 3 plans
                        plan_info = f"{plan['plan_name']} - ${plan['monthly_cost']}/month"
                        plan_list.append(plan_info)
                    
                    return f"Here are some available plans for you: {', '.join(plan_list)}. Would you like me to help you upgrade to any of these plans?"
                else:
                    return "I couldn't find any available plans for your account at the moment."
            else:
                return f"I couldn't retrieve available plans. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Available plans error: {e}")
            return "I'm having trouble accessing available plans. Please try again."

    async def get_sim_status(self, context: RunContext_T) -> str:
        """Get SIM card status using MCP"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Getting SIM status for customer: {userdata.customer_id}")
            
            # Call MCP get_sim_status tool
            result = await self.session.call_tool("get_sim_status", {
                "customer_id": userdata.customer_id
            })
            
            if result.get("success"):
                sim_info = result["sim_info"]
                return f"Your SIM card status is {sim_info['status']}. ICCID: {sim_info['iccid']}. Activation date: {sim_info['activation_date']}."
            else:
                return f"I couldn't retrieve your SIM information. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"SIM status error: {e}")
            return "I'm having trouble accessing your SIM information. Please try again."

    # ===== BILLING & CHARGES TOOLS =====

    async def get_charge_breakdown(self, context: RunContext_T) -> str:
        """Get detailed charge breakdown for customer's bill"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            # Use the stored bill_id from context (set by get_billing_summary)
            if not userdata.current_bill_id:
                # If no bill_id in context, get it first
                logger.info("No bill_id in context, fetching billing summary first")
                billing_result = await self.session.call_tool("get_billing_summary", {
                    "customer_id": userdata.customer_id
                })
                
                if billing_result.get("success"):
                    userdata.current_bill_id = billing_result["billing_summary"].get("bill_id")
                else:
                    return f"I couldn't retrieve your billing information. {billing_result.get('error', 'Please try again.')}"
            
            logger.info(f"Getting charge breakdown for bill: {userdata.current_bill_id}")
            
            # Call MCP get_charge_breakdown tool with the bill_id
            result = await self.session.call_tool("get_charge_breakdown", {
                "bill_id": userdata.current_bill_id
            })
            
            if result.get("success"):
                breakdown = result.get("grouped_breakdown", {})
                subtotals = result.get("subtotals", {})
                total_amount = result.get("total_amount", 0)
                
                response = "Here's a detailed breakdown of your charges:\n"
                
                # Show plan charges
                if subtotals.get('plan', 0) > 0:
                    response += f"- Base Plan: ${subtotals['plan']}\n"
                
                # Show usage charges
                if subtotals.get('usage', 0) > 0:
                    response += f"- Usage Charges: ${subtotals['usage']}\n"
                    for item in breakdown.get('usage', []):
                        response += f"  • {item['description']}: ${item['amount']}\n"
                
                # Show additional fees
                if subtotals.get('fee', 0) > 0:
                    response += f"- Additional Fees: ${subtotals['fee']}\n"
                
                # Show taxes
                if subtotals.get('tax', 0) > 0:
                    response += f"- Taxes: ${subtotals['tax']}\n"
                
                # Show discounts
                if subtotals.get('discount', 0) < 0:
                    response += f"- Discounts: -${abs(subtotals['discount'])}\n"
                
                response += f"\nTotal: ${total_amount}"
                return response
            else:
                return f"I couldn't retrieve the charge breakdown. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Charge breakdown error: {e}")
            return "I'm having trouble accessing your charge breakdown. Please try again."

    async def validate_charges_against_plan(self, context: RunContext_T) -> str:
        """Validate if charges are justified against customer's plan"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            # Use the stored bill_id from context
            if not userdata.current_bill_id:
                logger.info("No bill_id in context, using customer_id for validation")
                # Call with customer_id if no bill_id is available
                result = await self.session.call_tool("validate_charges_against_plan", {
                    "customer_id": userdata.customer_id
                })
            else:
                logger.info(f"Validating charges for bill: {userdata.current_bill_id}")
                # Call with bill_id if available
                result = await self.session.call_tool("validate_charges_against_plan", {
                    "bill_id": userdata.current_bill_id
                })
            
            if result.get("success"):
                validation = result["validation"]
                response = "I've validated your charges against your plan:\n"
                response += f"- Plan: {validation['plan_name']}\n"
                response += f"- Plan cost: ${validation['plan_limit']}\n"
                response += f"- Your bill: ${validation['actual_usage']}\n"
                response += f"- Charges justified: {'Yes' if validation['charges_justified'] else 'No'}\n"
                
                if validation.get('discrepancies'):
                    response += "\nDiscrepancies found:\n"
                    for discrepancy in validation['discrepancies']:
                        if discrepancy['type'] == 'plan_mismatch':
                            response += f"- Plan charge mismatch: Expected ${discrepancy['expected']}, charged ${discrepancy['actual']}\n"
                        elif discrepancy['type'] == 'data_overage':
                            response += f"- Data overage: Used {discrepancy['usage']}MB, limit was {discrepancy['limit']}MB\n"
                        elif discrepancy['type'] == 'voice_overage':
                            response += f"- Voice overage: Used {discrepancy['usage']} minutes, limit was {discrepancy['limit']} minutes\n"
                
                    response += "\nI can help you dispute these charges or apply a credit."
                
                return response
            else:
                return f"I couldn't validate your charges. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Charge validation error: {e}")
            return "I'm having trouble validating your charges. Please try again."

    async def apply_credit_adjustment(
        self,
        amount: Annotated[float, Field(description="Credit amount to apply")],
        reason: Annotated[str, Field(description="Reason for credit adjustment")],
        context: RunContext_T
    ) -> str:
        """Apply credit adjustment to customer's account"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            # Use the stored bill_id from context
            if not userdata.current_bill_id:
                # Get current bill if not in context
                billing_result = await self.session.call_tool("get_billing_summary", {
                    "customer_id": userdata.customer_id
                })
                
                if billing_result.get("success"):
                    userdata.current_bill_id = billing_result["billing_summary"].get("bill_id")
                else:
                    return f"I couldn't retrieve your billing information. {billing_result.get('error', 'Please try again.')}"
            
            logger.info(f"Applying credit adjustment for bill: {userdata.current_bill_id}, amount: ${amount}")
            
            # Call MCP apply_credit_adjustment tool
            result = await self.session.call_tool("apply_credit_adjustment", {
                "bill_id": userdata.current_bill_id,
                "amount": amount,
                "reason": reason
            })
            
            if result.get("success"):
                adjustment = result["adjustment"]
                return f"Credit adjustment applied successfully! Amount: ${adjustment['amount']}. New balance: ${adjustment['new_balance']}. Reason: {adjustment['reason']}"
            else:
                return f"Credit adjustment failed. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Credit adjustment error: {e}")
            return "I'm having trouble applying the credit adjustment. Please try again."

    async def compare_billing_periods(
        self,
        period1: Annotated[str, Field(description="First billing period (YYYY-MM)")],
        period2: Annotated[str, Field(description="Second billing period (YYYY-MM)")],
        context: RunContext_T
    ) -> str:
        """Compare billing between two periods"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Comparing billing periods for customer: {userdata.customer_id}")
            
            # Call MCP compare_billing_periods tool
            result = await self.session.call_tool("compare_billing_periods", {
                "customer_id": userdata.customer_id,
                "period1": period1,
                "period2": period2
            })
            
            if result.get("success"):
                comparison = result["comparison"]
                response = f"Here's a comparison between {period1} and {period2}:\n"
                response += f"- {period1} total: ${comparison['period1_total']}\n"
                response += f"- {period2} total: ${comparison['period2_total']}\n"
                response += f"- Difference: ${comparison['difference']}\n"
                response += f"- Main changes: {comparison['main_changes']}"
                return response
            else:
                return f"I couldn't compare the billing periods. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Billing comparison error: {e}")
            return "I'm having trouble comparing the billing periods. Please try again."

    async def get_unbilled_charges(self, context: RunContext_T) -> str:
        """Get unbilled charges for customer"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Getting unbilled charges for customer: {userdata.customer_id}")
            
            # Call MCP get_unbilled_charges tool
            result = await self.session.call_tool("get_unbilled_charges", {
                "customer_id": userdata.customer_id
            })
            
            if result.get("success"):
                charges = result["unbilled_charges"]
                if charges:
                    response = "You have the following unbilled charges:\n"
                    for charge in charges:
                        response += f"- {charge['description']}: ${charge['amount']} (Date: {charge['date']})\n"
                    response += f"\nTotal unbilled: ${result['total_amount']}"
                else:
                    response = "You have no unbilled charges at the moment."
                return response
            else:
                return f"I couldn't retrieve your unbilled charges. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Unbilled charges error: {e}")
            return "I'm having trouble accessing your unbilled charges. Please try again."

    # ===== PAYMENT TOOLS =====

    async def get_payment_history(self, context: RunContext_T) -> str:
        """Get customer payment history"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Getting payment history for customer: {userdata.customer_id}")
            
            # Call MCP get_payment_history tool
            result = await self.session.call_tool("get_payment_history", {
                "customer_id": userdata.customer_id,
                "limit": 5
            })
            
            if result.get("success"):
                payments = result["payments"]
                if payments:
                    response = "Your recent payment history:\n"
                    for payment in payments:
                        response += f"- {payment['date']}: ${payment['amount']} ({payment['status']})\n"
                else:
                    response = "No payment history found."
                return response
            else:
                return f"I couldn't retrieve your payment history. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Payment history error: {e}")
            return "I'm having trouble accessing your payment history. Please try again."

    async def verify_payment(
        self,
        payment_id: Annotated[str, Field(description="Payment ID to verify")],
        context: RunContext_T
    ) -> str:
        """Verify a specific payment"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Verifying payment for customer: {userdata.customer_id}")
            
            # Call MCP verify_payment tool
            result = await self.session.call_tool("verify_payment", {
                "payment_id": payment_id
            })
            
            if result.get("success"):
                payment = result["payment"]
                return f"Payment verification: {payment['status']}. Amount: ${payment['amount']}. Date: {payment['date']}"
            else:
                return f"Payment verification failed. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Payment verification error: {e}")
            return "I'm having trouble verifying the payment. Please try again."

    async def setup_autopay(
        self,
        payment_method: Annotated[str, Field(description="Payment method for autopay")],
        context: RunContext_T
    ) -> str:
        """Setup automatic payments for customer"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Setting up autopay for customer: {userdata.customer_id}")
            
            # Call MCP setup_autopay tool
            result = await self.session.call_tool("setup_autopay", {
                "customer_id": userdata.customer_id,
                "payment_method": payment_method
            })
            
            if result.get("success"):
                autopay = result["autopay"]
                return f"Autopay setup successful! Your payments will be automatically processed on {autopay['payment_date']} using {autopay['payment_method']}."
            else:
                return f"Autopay setup failed. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Autopay setup error: {e}")
            return "I'm having trouble setting up autopay. Please try again."

    # ===== SUPPORT & TICKETS =====

    async def get_ticket_status(
        self,
        ticket_id: Annotated[str, Field(description="Ticket ID to check")],
        context: RunContext_T
    ) -> str:
        """Get status of a support ticket"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Getting ticket status for customer: {userdata.customer_id}")
            
            # Call MCP get_ticket_status tool
            result = await self.session.call_tool("get_ticket_status", {
                "ticket_id": ticket_id
            })
            
            if result.get("success"):
                ticket = result["ticket"]
                return f"Ticket {ticket_id} status: {ticket['status']}. Priority: {ticket['priority']}. Last updated: {ticket['last_updated']}"
            else:
                return f"I couldn't retrieve the ticket status. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Ticket status error: {e}")
            return "I'm having trouble accessing the ticket status. Please try again."

    async def escalate_ticket(
        self,
        ticket_id: Annotated[str, Field(description="Ticket ID to escalate")],
        reason: Annotated[str, Field(description="Reason for escalation")],
        context: RunContext_T
    ) -> str:
        """Escalate a support ticket"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Escalating ticket for customer: {userdata.customer_id}")
            
            # Call MCP escalate_ticket tool
            result = await self.session.call_tool("escalate_ticket", {
                "ticket_id": ticket_id,
                "reason": reason
            })
            
            if result.get("success"):
                escalation = result["escalation"]
                return f"Ticket escalated successfully! New priority: {escalation['new_priority']}. Escalation reason: {escalation['reason']}"
            else:
                return f"Ticket escalation failed. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Ticket escalation error: {e}")
            return "I'm having trouble escalating the ticket. Please try again."

    # ===== PLANS & SERVICES =====

    async def place_plan_change_order(
        self,
        new_plan_id: Annotated[str, Field(description="New plan ID")],
        effective_date: Annotated[str, Field(description="Effective date for plan change")],
        context: RunContext_T
    ) -> str:
        """Place order to change customer's plan"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Placing plan change order for customer: {userdata.customer_id}")
            
            # Call MCP place_plan_change_order tool
            result = await self.session.call_tool("place_plan_change_order", {
                "customer_id": userdata.customer_id,
                "new_plan_id": new_plan_id,
                "effective_date": effective_date
            })
            
            if result.get("success"):
                order = result["order"]
                return f"Plan change order placed successfully! Order ID: {order['order_id']}. Effective date: {order['effective_date']}. New plan: {order['new_plan_name']}"
            else:
                return f"Plan change order failed. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Plan change order error: {e}")
            return "I'm having trouble placing the plan change order. Please try again."

    async def add_value_added_service(
        self,
        service_type: Annotated[str, Field(description="Type of value-added service")],
        action: Annotated[str, Field(description="Action (add/remove)")],
        context: RunContext_T
    ) -> str:
        """Add or remove value-added services"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Managing VAS for customer: {userdata.customer_id}")
            
            # Call MCP add_value_added_service tool
            result = await self.session.call_tool("add_value_added_service", {
                "customer_id": userdata.customer_id,
                "service_type": service_type,
                "action": action
            })
            
            if result.get("success"):
                service = result["service"]
                action_text = "added" if action == "add" else "removed"
                return f"Value-added service {action_text} successfully! Service: {service['service_name']}. Monthly cost: ${service['monthly_cost']}"
            else:
                return f"VAS operation failed. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"VAS operation error: {e}")
            return "I'm having trouble managing the value-added service. Please try again."

    # ===== SIM & DEVICE TOOLS =====

    async def block_sim(
        self,
        reason: Annotated[str, Field(description="Reason for blocking SIM")],
        context: RunContext_T
    ) -> str:
        """Block customer's SIM card"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Blocking SIM for customer: {userdata.customer_id}")
            
            # Call MCP block_sim tool
            result = await self.session.call_tool("block_sim", {
                "customer_id": userdata.customer_id,
                "reason": reason
            })
            
            if result.get("success"):
                sim = result["sim"]
                return f"SIM card blocked successfully! Status: {sim['status']}. Reason: {sim['block_reason']}"
            else:
                return f"SIM blocking failed. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"SIM blocking error: {e}")
            return "I'm having trouble blocking the SIM card. Please try again."

    async def replace_sim_and_relink(
        self,
        reason: Annotated[str, Field(description="Reason for SIM replacement")],
        context: RunContext_T
    ) -> str:
        """Replace SIM card and relink to account"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Replacing SIM for customer: {userdata.customer_id}")
            
            # Call MCP replace_sim_and_relink tool
            result = await self.session.call_tool("replace_sim_and_relink", {
                "customer_id": userdata.customer_id,
                "reason": reason
            })
            
            if result.get("success"):
                sim = result["sim"]
                return f"SIM replacement successful! New ICCID: {sim['new_iccid']}. Activation date: {sim['activation_date']}"
            else:
                return f"SIM replacement failed. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"SIM replacement error: {e}")
            return "I'm having trouble replacing the SIM card. Please try again."

    async def get_device_info(self, context: RunContext_T) -> str:
        """Get customer's device information"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Getting device info for customer: {userdata.customer_id}")
            
            # Call MCP get_device_info tool
            result = await self.session.call_tool("get_device_info", {
                "customer_id": userdata.customer_id
            })
            
            if result.get("success"):
                device = result["device"]
                return f"Device information: Model: {device['model']}, IMEI: {device['imei']}, Status: {device['status']}"
            else:
                return f"I couldn't retrieve device information. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Device info error: {e}")
            return "I'm having trouble accessing device information. Please try again."

    # ===== OTHER TOOLS =====

    async def get_detailed_usage(self, context: RunContext_T) -> str:
        """Get detailed usage information"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Getting detailed usage for customer: {userdata.customer_id}")
            
            # Call MCP get_detailed_usage tool
            result = await self.session.call_tool("get_detailed_usage", {
                "customer_id": userdata.customer_id
            })
            
            if result.get("success"):
                usage = result["usage"]
                return f"Detailed usage: Calls: {usage['call_minutes']} min, Data: {usage['data_usage']} MB, SMS: {usage['sms_count']} messages"
            else:
                return f"I couldn't retrieve detailed usage. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Detailed usage error: {e}")
            return "I'm having trouble accessing detailed usage information. Please try again."

    # ===== CONVERSATION FILTERING =====

    async def handle_conversation_violation(
        self,
        violation_type: Annotated[str, Field(description="Type of conversation violation")],
        context: RunContext_T
    ) -> str:
        """Handle conversation violations and provide appropriate responses"""
        try:
            userdata = context.userdata
            
            # Increment violation count
            userdata.violation_count += 1
            
            # Log the violation
            violation = {
                'timestamp': datetime.now().isoformat(),
                'type': violation_type,
                'count': userdata.violation_count
            }
            userdata.conversation_violations.append(violation)
            
            logger.warning(f"Conversation violation detected: {violation_type} (count: {userdata.violation_count})")
            
            # Check if we should end the session
            if userdata.violation_count >= userdata.max_violations:
                await self.end_session_due_to_violations(context)
                return "I'm ending this call due to repeated violations of our conversation guidelines. Please call back when you're ready to discuss your telecom services professionally. Goodbye."
            
            # Determine response based on violation type and count
            if violation_type == 'profanity':
                if userdata.violation_count == 1:
                    return "I understand you may be frustrated, but I'd appreciate if we could keep our conversation professional and respectful. How can I help you with your telecom service today?"
                elif userdata.violation_count == 2:
                    return "I'm here to help with your telecom services. Please keep our conversation professional. If you continue with inappropriate language, I may need to end this call."
                    
            elif violation_type == 'harassment':
                if userdata.violation_count == 1:
                    return "I'm here to help you with your telecom services. Please treat me with the same respect you'd expect. How can I assist you today?"
                elif userdata.violation_count == 2:
                    return "I want to help you, but I need you to be respectful. If this continues, I'll have to end our conversation."
                    
            elif violation_type == 'off_topic':
                if userdata.violation_count == 1:
                    return "I'm here specifically to help with your telecom services like billing, account issues, or technical support. How can I assist you with your phone or mobile service today?"
                elif userdata.violation_count == 2:
                    return "I can only help with telecom-related services. Please focus on your phone, mobile, or account issues, or I may need to end this call."
                    
            elif violation_type == 'personal_questions':
                if userdata.violation_count == 1:
                    return "I'm a telecom customer service agent focused on helping with your phone and mobile services. I can't answer personal questions, but I'm happy to help with your account, billing, or technical issues."
                elif userdata.violation_count == 2:
                    return "I'm here to help with your telecom services only. Please focus on your account, billing, or technical questions."
            
            # Default response
            return "I'm here to help with your telecom services. Please keep our conversation focused on your account, billing, or technical issues."
            
        except Exception as e:
            logger.error(f"Conversation violation handling error: {e}")
            return "I'm here to help with your telecom services. How can I assist you today?"

    async def end_session_due_to_violations(self, context: RunContext_T) -> None:
        """End the session due to conversation violations"""
        try:
            userdata = context.userdata
            userdata.call_ended = True
            userdata.query_resolved = False
            
            # Log the session end
            logger.warning(f"Session ended due to violations for customer: {userdata.customer_id}")
            
            # Create a support ticket for the violation
            if userdata.customer_id:
                try:
                    await self.session.call_tool("raise_support_ticket", {
                        "customer_id": userdata.customer_id,
                        "issue_type": "conversation_violation",
                        "description": f"Call ended due to {userdata.violation_count} conversation violations: {[v['type'] for v in userdata.conversation_violations]}",
                        "priority": "medium"
                    })
                except Exception as e:
                    logger.error(f"Failed to create violation ticket: {e}")
                    
        except Exception as e:
            logger.error(f"Error ending session due to violations: {e}")

    # ===== KNOWLEDGE BASE TOOLS =====

    async def search_knowledge_base(
        self,
        query: Annotated[str, Field(description="Search query for knowledge base")],
        top_k: Annotated[int, Field(description="Number of top results to return")],
        context: RunContext_T
    ) -> str:
        """Search the telecom knowledge base for general information"""
        try:
            top_k = 5
            logger.info(f"Searching knowledge base for: {query}")
            
            # Call MCP search_knowledge_base tool
            result = await self.session.call_tool("search_knowledge_base", {
                "query": query,
                "top_k": top_k
            })
            
            if result.get("success"):
                results = result.get("results", [])
                if results:
                    response = f"I found {len(results)} relevant information sources for '{query}':\n\n"
                    for i, kb_result in enumerate(results[:3], 1):  # Show top 3 results
                        response += f"{i}. {kb_result['title']} (Category: {kb_result['category']})\n"
                        response += f"   Relevance Score: {kb_result['score']:.2f}\n\n"
                    
                    # Get the most relevant content
                    if results:
                        best_match = results[0]
                        content_result = await self.session.call_tool("get_knowledge_content", {
                            "knowledge_id": best_match['id']
                        })
                        
                        if content_result.get("success"):
                            content = content_result.get("content", "")
                            # Truncate content if too long
                            if len(content) > 500:
                                content = content[:500] + "..."
                            response += f"Here's the most relevant information:\n\n{content}"
                        else:
                            response += "I found relevant information but couldn't retrieve the full content."
                else:
                    response = f"I couldn't find specific information about '{query}' in our knowledge base. Let me help you with your specific account or billing questions instead."
                
                return response
            else:
                return f"I'm having trouble searching our knowledge base. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Knowledge base search error: {e}")
            return "I'm having trouble accessing our knowledge base. How can I help you with your specific account or billing questions?"

    async def get_knowledge_content(
        self,
        knowledge_id: Annotated[str, Field(description="Knowledge base entry ID")],
        context: RunContext_T
    ) -> str:
        """Get the full content of a specific knowledge base entry"""
        try:
            logger.info(f"Getting knowledge content for ID: {knowledge_id}")
            
            # Call MCP get_knowledge_content tool
            result = await self.session.call_tool("get_knowledge_content", {
                "knowledge_id": knowledge_id
            })
            
            if result.get("success"):
                content = result.get("content", "")
                return f"Here's the detailed information:\n\n{content}"
            else:
                return f"I couldn't retrieve that information. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Knowledge content retrieval error: {e}")
            return "I'm having trouble retrieving that information. How can I help you with your specific account or billing questions?"

    async def check_security_alerts(self, context: RunContext_T) -> str:
        """Check security alerts for customer"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Checking security alerts for customer: {userdata.customer_id}")
            
            # Call MCP check_security_alerts tool
            result = await self.session.call_tool("check_security_alerts", {
                "customer_id": userdata.customer_id
            })
            
            if result.get("success"):
                alerts = result["alerts"]
                if alerts:
                    response = "You have the following security alerts:\n"
                    for alert in alerts:
                        response += f"- {alert['alert_type']}: {alert['description']} (Date: {alert['date']})\n"
                else:
                    response = "No security alerts found for your account."
                return response
            else:
                return f"I couldn't check security alerts. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Security alerts error: {e}")
            return "I'm having trouble checking security alerts. Please try again."

    async def get_customer_profile(self, context: RunContext_T) -> str:
        """Get complete customer profile"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Getting customer profile for: {userdata.customer_id}")
            
            # Call MCP get_customer_profile tool
            result = await self.session.call_tool("get_customer_profile", {
                "customer_id": userdata.customer_id
            })
            
            if result.get("success"):
                profile = result["profile"]
                response = f"Customer Profile:\n"
                response += f"- Name: {profile['name']}\n"
                response += f"- Email: {profile['email']}\n"
                response += f"- Phone: {profile['phone']}\n"
                response += f"- Account Status: {profile['account_status']}\n"
                response += f"- Plan: {profile['current_plan']}\n"
                response += f"- Join Date: {profile['join_date']}"
                return response
            else:
                return f"I couldn't retrieve your profile. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Customer profile error: {e}")
            return "I'm having trouble accessing your profile. Please try again."

    async def get_linked_accounts(self, context: RunContext_T) -> str:
        """Get linked accounts for customer"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id or not userdata.is_authenticated:
                return "I need to verify your identity first. Please provide your phone number and complete OTP verification."
            
            logger.info(f"Getting linked accounts for customer: {userdata.customer_id}")
            
            # Call MCP get_linked_accounts tool
            result = await self.session.call_tool("get_linked_accounts", {
                "customer_id": userdata.customer_id
            })
            
            if result.get("success"):
                accounts = result["linked_accounts"]
                if accounts:
                    response = "Your linked accounts:\n"
                    for account in accounts:
                        response += f"- Account ID: {account['account_id']}, Type: {account['account_type']}, Status: {account['status']}\n"
                else:
                    response = "No linked accounts found."
                return response
            else:
                return f"I couldn't retrieve linked accounts. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Linked accounts error: {e}")
            return "I'm having trouble accessing linked accounts. Please try again."

    async def end_session(
        self,
        context: RunContext_T,
        resolution_status: Annotated[str, Field(description="Resolution status")] = "resolved",
        summary: Annotated[str, Field(description="Session summary")] = ""
    ) -> str:
        """End customer session"""
        try:
            userdata = context.userdata
            
            if not userdata.customer_id:
                return "I need a customer context to end the session. Please provide your phone number first."
            
            logger.info(f"Ending session for customer: {userdata.customer_id}")
            
            # Call MCP end_session tool
            result = await self.session.call_tool("end_session", {
                "session_id": userdata.session_id,
                "resolution_status": resolution_status,
                "summary": summary
            })
            
            if result.get("success"):
                session = result["session"]
                return f"Session ended successfully! Duration: {session['duration']}. Resolution: {session['resolution_status']}"
            else:
                return f"Failed to end session. {result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"End session error: {e}")
            return "I'm having trouble ending the session. Please try again."


async def log_call_data(userdata: TelecomUserData):
    """Log call data to database"""
    try:
        call_duration = (datetime.now() - userdata.call_start_time).total_seconds()
        
        # Log to database
        db = DB_MANAGER
        db.execute_update("""
            INSERT INTO call_logs (
                call_id, customer_id, phone_number, duration_seconds, 
                transcript, redacted_transcript, intents, resolved, 
                start_time, end_time, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            userdata.session_id,
            userdata.customer_id,
            userdata.customer_phone,
            call_duration,
            userdata.call_transcript,
            userdata.redacted_transcript,
            json.dumps(userdata.intents_detected),
            userdata.query_resolved,
            userdata.call_start_time.isoformat(),
            datetime.now().isoformat(),
            "completed" if userdata.call_ended else "active"
        ))
        
        logger.info(f"✅ Call logged successfully to database")
        
    except Exception as e:
        logger.error(f"Error logging call to database: {e}")


async def entrypoint(ctx: JobContext):
    """Main entry point for telecom voice agent"""
    
    await ctx.connect()
    logger.info(f"Telecom voice agent connected to room: {ctx.room.name}")
    
    # Initialize user data
    userdata = TelecomUserData()
    
    # Create PII redaction session
    userdata.pii_session_id = PII_MIDDLEWARE.create_session()
    
    # Create the telecom agent
    agent = TelecomVoiceAgent()
    
    # Create session
    session = AgentSession[TelecomUserData](
        userdata=userdata,
        stt=deepgram.STT(model="nova-2-phonecall"),
        llm=openai.LLM(
            model="gpt-4o-mini", 
            temperature=0.3,
        ),
        tts=agent._create_robust_tts(),
        vad=silero.VAD.load(),
        mcp_servers=[
            mcp.MCPServerHTTP("http://127.0.0.1:8000/mcp")
        ],
        max_tool_steps=10
    )
    
    # Track conversation with PII redaction and filtering
    @session.on("user_speech_committed")
    def on_user_speech(message):
        # Filter conversation for inappropriate content
        filter_result = filter_conversation(message.content)
        
        if not filter_result['is_appropriate']:
            logger.warning(f"Conversation violation detected: {filter_result['violation_type']} - {message.content}")
            # The agent will handle this through the handle_conversation_violation tool
            # which will be called automatically by the LLM based on the instructions
        
        # Process through PII redaction
        redaction_result = PII_MIDDLEWARE.process_transcript(
            userdata.pii_session_id, 
            message.content
        )
        
        userdata.call_transcript += f"\nUser: {message.content}"
        userdata.redacted_transcript += f"\nUser: {redaction_result['redacted_transcript']}"
        
        logger.info(f"User: {message.content}")
        logger.info(f"Redacted: {redaction_result['redacted_transcript']}")
        
        # Log violation if detected
        if not filter_result['is_appropriate']:
            violation = {
                'timestamp': datetime.now().isoformat(),
                'type': filter_result['violation_type'],
                'pattern_matched': filter_result['pattern_matched'],
                'message': message.content
            }
            userdata.conversation_violations.append(violation)
    
    @session.on("agent_speech_committed")
    def on_agent_speech(message):
        userdata.call_transcript += f"\nAgent: {message.content}"
        userdata.redacted_transcript += f"\nAgent: {message.content}"
        logger.info(f"Agent: {message.content}")
    
    call_logging_task = None
    
    @ctx.room.on("participant_disconnected")
    def on_participant_disconnected(participant):
        nonlocal call_logging_task
        logger.info(f"Participant disconnected: {participant.identity}")
        if not userdata.call_ended:
            userdata.call_ended = True
            call_logging_task = asyncio.create_task(log_call_data(userdata))
    
    @ctx.room.on("disconnected")
    def on_room_disconnected():
        nonlocal call_logging_task
        logger.info("Room disconnected")
        if not userdata.call_ended:
            userdata.call_ended = True
            call_logging_task = asyncio.create_task(log_call_data(userdata))
    
    try:
        # Start the session
        await session.start(agent=agent, room=ctx.room,room_input_options=RoomInputOptions(
        noise_cancellation=noise_cancellation.BVC()))
        
        # Background audio
        try:
            background_audio = BackgroundAudioPlayer(
                ambient_sound=AudioConfig(BuiltinAudioClip.OFFICE_AMBIENCE, volume=0.6),
                thinking_sound=[
                    AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING, volume=0.4),
                    AudioConfig(BuiltinAudioClip.KEYBOARD_TYPING2, volume=0.4),
                ],
            )
            await background_audio.start(room=ctx.room, agent_session=session)
        except Exception as e:
            logger.warning(f"Background audio not available: {e}")
        
        # Keep session alive
        if call_logging_task:
            await call_logging_task
            
    except Exception as e:
        logger.error(f"Session error: {e}")
        traceback.print_exc()


if __name__ == "__main__":
    try:
        cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
    except Exception as e:
        traceback.print_exc()