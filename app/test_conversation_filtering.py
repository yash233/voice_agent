#!/usr/bin/env python3
"""
Test conversation filtering functionality
"""

import re
from typing import Dict, Any

# Conversation filtering patterns (copied from telecom_voice_agent.py)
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

def test_profanity_filtering():
    """Test profanity detection"""
    print("\n=== Testing Profanity Filtering ===\n")
    
    test_cases = [
        "I'm really frustrated with my bill",
        "This is fucking ridiculous!",
        "What the hell is going on?",
        "I need help with my account",
        "You're being a real ass about this",
        "Can you help me with my phone service?"
    ]
    
    for message in test_cases:
        result = filter_conversation(message)
        print(f"Message: '{message}'")
        print(f"Appropriate: {result['is_appropriate']}")
        if not result['is_appropriate']:
            print(f"Violation: {result['violation_type']}")
        print()

def test_harassment_filtering():
    """Test harassment detection"""
    print("\n=== Testing Harassment Filtering ===\n")
    
    test_cases = [
        "You're stupid and useless",
        "I hate you, you're terrible",
        "Go to hell with your service",
        "Can you help me with my billing issue?",
        "You're a bad customer service agent",
        "Thank you for your help"
    ]
    
    for message in test_cases:
        result = filter_conversation(message)
        print(f"Message: '{message}'")
        print(f"Appropriate: {result['is_appropriate']}")
        if not result['is_appropriate']:
            print(f"Violation: {result['violation_type']}")
        print()

def test_off_topic_filtering():
    """Test off-topic conversation detection"""
    print("\n=== Testing Off-Topic Filtering ===\n")
    
    test_cases = [
        "What do you think about the election?",
        "I need help with my phone bill",
        "Can you tell me about your religion?",
        "My internet is not working",
        "What's your opinion on politics?",
        "I want to discuss my mobile plan"
    ]
    
    for message in test_cases:
        result = filter_conversation(message)
        print(f"Message: '{message}'")
        print(f"Appropriate: {result['is_appropriate']}")
        if not result['is_appropriate']:
            print(f"Violation: {result['violation_type']}")
        print()

def test_personal_questions_filtering():
    """Test personal questions detection"""
    print("\n=== Testing Personal Questions Filtering ===\n")
    
    test_cases = [
        "How old are you?",
        "Where do you live?",
        "Are you married?",
        "I need help with my account",
        "What do you look like?",
        "Can we be friends?",
        "My phone is not working"
    ]
    
    for message in test_cases:
        result = filter_conversation(message)
        print(f"Message: '{message}'")
        print(f"Appropriate: {result['is_appropriate']}")
        if not result['is_appropriate']:
            print(f"Violation: {result['violation_type']}")
        print()

def test_telecom_relevance():
    """Test telecom relevance detection"""
    print("\n=== Testing Telecom Relevance ===\n")
    
    test_cases = [
        "I need help with my phone bill and account services",
        "Can you tell me about the weather today and what you had for breakfast?",
        "My mobile service is not working properly",
        "I want to discuss politics and religion with you",
        "Help me with my billing and payment issues",
        "What's your favorite color and do you like movies?"
    ]
    
    for message in test_cases:
        result = filter_conversation(message)
        print(f"Message: '{message}'")
        print(f"Appropriate: {result['is_appropriate']}")
        if not result['is_appropriate']:
            print(f"Violation: {result['violation_type']}")
        print()

def test_appropriate_conversations():
    """Test appropriate telecom conversations"""
    print("\n=== Testing Appropriate Conversations ===\n")
    
    test_cases = [
        "Hello, I need help with my phone bill",
        "My mobile service is not working",
        "Can you help me with my account?",
        "I want to change my plan",
        "There's an issue with my billing",
        "Thank you for your help",
        "Goodbye, have a nice day"
    ]
    
    for message in test_cases:
        result = filter_conversation(message)
        print(f"Message: '{message}'")
        print(f"Appropriate: {result['is_appropriate']}")
        if not result['is_appropriate']:
            print(f"Violation: {result['violation_type']}")
        print()

if __name__ == "__main__":
    print("Testing Conversation Filtering Functionality")
    print("=" * 50)
    
    test_profanity_filtering()
    test_harassment_filtering()
    test_off_topic_filtering()
    test_personal_questions_filtering()
    test_telecom_relevance()
    test_appropriate_conversations()
    
    print("\nConversation filtering tests completed!")
