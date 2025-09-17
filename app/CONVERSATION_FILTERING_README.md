# Conversation Filtering System

## Overview

The telecom voice agent now includes a comprehensive conversation filtering system to prevent unwanted, inappropriate, or off-topic conversations. This system ensures that the agent maintains professional boundaries and focuses on telecom-related services only.

## Features

### 1. **Profanity Detection**
- Detects common profane words and phrases
- Handles both spelled-out and censored versions (e.g., "fuck" and "f*ck")
- Examples: "fuck", "shit", "damn", "hell", etc.

### 2. **Harassment Detection**
- Identifies abusive or disrespectful language directed at the agent
- Detects patterns like "you're stupid", "I hate you", "go to hell"
- Prevents verbal abuse and maintains professional environment

### 3. **Off-Topic Conversation Filtering**
- Blocks discussions about politics, religion, personal topics
- Prevents conversations about drugs, gambling, or other non-telecom topics
- Ensures focus on telecom services only

### 4. **Personal Questions Filtering**
- Blocks questions about the agent's personal life
- Prevents questions like "How old are you?", "Where do you live?", "Are you married?"
- Maintains professional boundaries

### 5. **Telecom Relevance Checking**
- For longer messages (>10 words), checks for telecom-related keywords
- Ensures conversations stay focused on phone, mobile, billing, or account services
- Redirects off-topic discussions back to telecom services

## Implementation Details

### Filter Function
```python
def filter_conversation(message: str) -> Dict[str, Any]:
    """
    Filter conversation for unwanted content.
    Returns dict with 'is_appropriate' boolean and 'violation_type' if inappropriate.
    """
```

### Violation Types
- `profanity`: Inappropriate language
- `harassment`: Abusive or disrespectful behavior
- `off_topic`: Non-telecom related discussions
- `personal_questions`: Questions about agent's personal life

### Response Strategy
The system implements a progressive response strategy:

1. **First Violation**: Polite warning and redirection
2. **Second Violation**: Firm warning about call termination
3. **Third Violation**: End call professionally

### User Data Tracking
```python
@dataclass
class TelecomUserData:
    # ... existing fields ...
    
    # Conversation filtering
    conversation_violations: List[Dict[str, Any]] = field(default_factory=list)
    violation_count: int = 0
    max_violations: int = 3
    session_warned: bool = False
```

## Agent Tools

### `handle_conversation_violation`
Handles detected violations with appropriate responses based on:
- Violation type (profanity, harassment, off_topic, personal_questions)
- Violation count (1st, 2nd, or 3rd occurrence)
- Context and severity

### `end_session_due_to_violations`
Automatically ends the session when maximum violations are reached:
- Sets call_ended = True
- Creates support ticket for violation tracking
- Logs the incident for review

## Integration Points

### User Speech Handler
```python
@session.on("user_speech_committed")
def on_user_speech(message):
    # Filter conversation for inappropriate content
    filter_result = filter_conversation(message.content)
    
    if not filter_result['is_appropriate']:
        logger.warning(f"Conversation violation detected: {filter_result['violation_type']} - {message.content}")
        # The agent will handle this through the handle_conversation_violation tool
```

### Agent Instructions
The agent's instructions now include conversation filtering guidelines:
- Monitor for inappropriate content
- Use `handle_conversation_violation` tool when violations detected
- Provide professional, firm responses
- Redirect conversation back to telecom services
- End call after 3 violations

## Testing

Run the conversation filtering tests:
```bash
cd app
python test_conversation_filtering.py
```

The test suite covers:
- Profanity detection
- Harassment detection
- Off-topic filtering
- Personal questions filtering
- Telecom relevance checking
- Appropriate conversation validation

## Configuration

### Pattern Customization
The filtering patterns can be customized by modifying the `UNWANTED_PATTERNS` dictionary:

```python
UNWANTED_PATTERNS = {
    'profanity': [
        r'\b(fuck|fucking|shit|bitch|ass|damn|hell|piss|crap|dick|pussy|cock|whore|slut)\b',
        # Add more patterns as needed
    ],
    'harassment': [
        r'\b(you\s+(stupid|idiot|dumb|useless|worthless|terrible|awful|horrible|bad))\b',
        # Add more patterns as needed
    ],
    # ... other categories
}
```

### Telecom Keywords
Telecom relevance is checked against these keyword categories:
- Billing: bill, billing, charge, payment, account
- Services: phone, mobile, service, plan, data, minutes, text, sms
- Technical: call, dial, number, sim, network, coverage, signal
- Support: help, support, issue, problem, complaint, dispute
- Security: authenticate, verify, otp, pin, password, security
- Courtesy: hello, hi, goodbye, bye, thank, thanks, please, sorry

## Benefits

1. **Professional Environment**: Maintains respectful, professional conversations
2. **Focus on Services**: Ensures discussions stay relevant to telecom services
3. **Boundary Setting**: Prevents inappropriate personal questions
4. **Escalation Management**: Provides clear escalation path for violations
5. **Audit Trail**: Logs violations for review and improvement
6. **Customer Protection**: Protects customers from inappropriate agent responses

## Monitoring and Analytics

The system provides comprehensive logging:
- Violation detection with timestamps
- Violation types and patterns matched
- Session termination reasons
- Support ticket creation for violations

This data can be used for:
- Pattern analysis and improvement
- Agent training and development
- Customer behavior insights
- System optimization

## Future Enhancements

Potential improvements:
1. **Machine Learning**: Train models on conversation patterns
2. **Context Awareness**: Consider conversation context for better filtering
3. **Cultural Sensitivity**: Add cultural and regional pattern recognition
4. **Real-time Learning**: Update patterns based on new violation types
5. **Customizable Thresholds**: Allow different violation limits per customer segment

