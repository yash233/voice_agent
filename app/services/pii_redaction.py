#!/usr/bin/env python3
"""
PII Redaction Layer for Telecom Voice Agent
Simplified version using regex patterns for telecom-specific PII detection
"""

import re
import uuid
import hashlib
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime
from dataclasses import dataclass, field


@dataclass
class TelecomPIITypes:
    """Telecom-specific PII types and their patterns"""
    
    # Phone numbers (10-15 digits, international format)
    PHONE_PATTERNS = [
        r'\+?[1-9]\d{1,14}',  # International format
        r'\b\d{10,15}\b',     # General phone numbers
        r'\b\d{3}-\d{3}-\d{4}\b',  # US format
        r'\b\d{3}\.\d{3}\.\d{4}\b',  # US format with dots
    ]
    
    # Account/Customer IDs
    ACCOUNT_ID_PATTERNS = [
        r'\b[A-Z0-9]{8,16}\b',  # Alphanumeric IDs
        r'\b\d{8,12}\b',        # Numeric account IDs
    ]
    
    # Email addresses
    EMAIL_PATTERN = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    
    # Payment identifiers
    PAYMENT_PATTERNS = [
        r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',  # Credit card
        r'\bUPI[A-Za-z0-9]{8,16}\b',  # UPI IDs
        r'\b[A-Z]{2}[0-9]{2}[A-Z0-9]{4}[0-9]{7}\b',  # IBAN
    ]
    
    # SIM/Network IDs
    SIM_PATTERNS = [
        r'\b\d{19,20}\b',  # ICCID (19-20 digits)
        r'\b\d{14,15}\b',  # IMSI (14-15 digits)
        r'\b\d{15}\b',     # IMEI (15 digits)
    ]
    
    # Government IDs (India-specific)
    GOVT_ID_PATTERNS = [
        r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b',  # PAN
        r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',  # Aadhaar (masked)
    ]
    
    # IP/MAC addresses
    NETWORK_PATTERNS = [
        r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',  # IPv4
        r'\b([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})\b',  # MAC address
    ]
    
    # OTP/PIN codes
    OTP_PATTERNS = [
        r'\b\d{4,6}\b',  # 4-6 digit OTP/PIN
        r'\b[A-Z0-9]{6,8}\b',  # Alphanumeric OTP
    ]
    
    # Postal addresses (basic patterns)
    ADDRESS_PATTERNS = [
        r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Drive|Dr)\b',
        r'\b[A-Za-z\s]+\s+\d{5,6}\b',  # City + ZIP
    ]


@dataclass
class RedactionSession:
    """Session for managing redaction mappings"""
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
    token_mapping: Dict[str, str] = field(default_factory=dict)
    reverse_mapping: Dict[str, str] = field(default_factory=dict)
    redaction_count: int = 0
    
    def add_mapping(self, original: str, token: str) -> None:
        """Add a mapping between original value and redaction token"""
        self.token_mapping[original] = token
        self.reverse_mapping[token] = original
        self.redaction_count += 1
    
    def get_original(self, token: str) -> Optional[str]:
        """Get original value from redaction token"""
        return self.reverse_mapping.get(token)
    
    def get_token(self, original: str) -> Optional[str]:
        """Get redaction token from original value"""
        return self.token_mapping.get(original)
    
    def reset(self) -> None:
        """Reset session mappings"""
        self.token_mapping.clear()
        self.reverse_mapping.clear()
        self.redaction_count = 0


class TelecomPIIRedactor:
    """
    Telecom-specific PII redactor using regex patterns
    Handles phone numbers, account IDs, payment info, SIM IDs, etc.
    """
    
    def __init__(self, session: Optional[RedactionSession] = None):
        self.session = session or RedactionSession()
        self.pii_types = TelecomPIITypes()
        
        # Compile regex patterns
        self.compiled_patterns = self._compile_patterns()
    
    def _compile_patterns(self) -> Dict[str, List[re.Pattern]]:
        """Compile all regex patterns for efficient matching"""
        patterns = {
            'phone': [re.compile(p, re.IGNORECASE) for p in self.pii_types.PHONE_PATTERNS],
            'account_id': [re.compile(p, re.IGNORECASE) for p in self.pii_types.ACCOUNT_ID_PATTERNS],
            'email': [re.compile(self.pii_types.EMAIL_PATTERN, re.IGNORECASE)],
            'payment': [re.compile(p, re.IGNORECASE) for p in self.pii_types.PAYMENT_PATTERNS],
            'sim': [re.compile(p, re.IGNORECASE) for p in self.pii_types.SIM_PATTERNS],
            'govt_id': [re.compile(p, re.IGNORECASE) for p in self.pii_types.GOVT_ID_PATTERNS],
            'network': [re.compile(p, re.IGNORECASE) for p in self.pii_types.NETWORK_PATTERNS],
            'otp': [re.compile(p, re.IGNORECASE) for p in self.pii_types.OTP_PATTERNS],
            'address': [re.compile(p, re.IGNORECASE) for p in self.pii_types.ADDRESS_PATTERNS],
        }
        return patterns
    
    def _generate_token(self, pii_type: str, original: str) -> str:
        """Generate a redaction token for PII"""
        # Create a consistent token format: TYPE_HASH
        hash_part = hashlib.md5(original.encode()).hexdigest()[-8:]  # Last 8 chars of hash
        return f"[{pii_type.upper()}_{hash_part}]"
    
    def _find_pii_matches(self, text: str) -> List[Tuple[str, str, int, int]]:
        """Find all PII matches in text with their positions"""
        matches = []
        
        for pii_type, patterns in self.compiled_patterns.items():
            for pattern in patterns:
                for match in pattern.finditer(text):
                    original = match.group()
                    start, end = match.span()
                    matches.append((pii_type, original, start, end))
        
        # Sort by position to handle overlapping matches
        matches.sort(key=lambda x: x[2])
        return matches
    
    def anonymize(self, text: str) -> str:
        """
        Anonymize text by replacing PII with tokens
        Returns redacted text for LLM/logs
        """
        if not text:
            return text
        
        redacted_text = text
        matches = self._find_pii_matches(redacted_text)
        
        # Process matches in reverse order to maintain positions
        for pii_type, original, start, end in reversed(matches):
            # Check if already redacted
            if redacted_text[start:end].startswith('[') and redacted_text[start:end].endswith(']'):
                continue
            
            # Generate token and add to mapping
            token = self._generate_token(pii_type, original)
            self.session.add_mapping(original, token)
            
            # Replace in text
            redacted_text = redacted_text[:start] + token + redacted_text[end:]
        
        return redacted_text
    
    def deanonymize(self, text_to_deanonymize: str) -> str:
        """
        Deanonymize text by replacing tokens with original values
        Returns original text for MCP tool calls
        """
        if not text_to_deanonymize:
            return text_to_deanonymize
        
        result = text_to_deanonymize
        for token, original in self.session.reverse_mapping.items():
            result = result.replace(token, original)
        
        return result
    
    def reset_mapping(self) -> None:
        """Reset the session mapping"""
        self.session.reset()
    
    def get_original_for_mcp(self, text: str, pii_types: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Extract original PII values for MCP tool calls
        Returns structured data with original values
        """
        if not text:
            return {}
        
        extracted_pii = {}
        matches = self._find_pii_matches(text)
        
        for pii_type, original, start, end in matches:
            if pii_types and pii_type not in pii_types:
                continue
            
            if pii_type not in extracted_pii:
                extracted_pii[pii_type] = []
            
            extracted_pii[pii_type].append({
                'value': original,
                'position': (start, end),
                'token': self.session.get_token(original)
            })
        
        return extracted_pii
    
    def get_session_info(self) -> Dict[str, Any]:
        """Get session information for monitoring"""
        return {
            'session_id': self.session.session_id,
            'created_at': self.session.created_at.isoformat(),
            'redaction_count': self.session.redaction_count,
            'pii_types_found': list(set(
                [pii_type for pii_type, _, _, _ in self._find_pii_matches("") if pii_type]
            ))
        }


class PIIRedactionMiddleware:
    """
    Middleware for handling PII redaction in the voice agent pipeline
    """
    
    def __init__(self):
        self.sessions: Dict[str, RedactionSession] = {}
        self.redactor = TelecomPIIRedactor()
    
    def create_session(self, session_id: Optional[str] = None) -> str:
        """Create a new redaction session"""
        if not session_id:
            session_id = str(uuid.uuid4())
        
        self.sessions[session_id] = RedactionSession(session_id)
        return session_id
    
    def get_session(self, session_id: str) -> Optional[RedactionSession]:
        """Get session by ID"""
        return self.sessions.get(session_id)
    
    def process_transcript(self, session_id: str, raw_transcript: str) -> Dict[str, Any]:
        """
        Process raw transcript through PII redaction
        Returns both redacted and original values
        """
        if session_id not in self.sessions:
            session_id = self.create_session(session_id)
        
        session = self.sessions[session_id]
        self.redactor.session = session
        
        # Redact the transcript
        redacted_text = self.redactor.anonymize(raw_transcript)
        
        # Extract PII for MCP tools
        extracted_pii = self.redactor.get_original_for_mcp(raw_transcript)
        
        return {
            'session_id': session_id,
            'raw_transcript': raw_transcript,
            'redacted_transcript': redacted_text,
            'extracted_pii': extracted_pii,
            'session_info': self.redactor.get_session_info()
        }
    
    def get_original_values(self, session_id: str, pii_types: List[str]) -> Dict[str, List[str]]:
        """Get original PII values for specific types from session"""
        session = self.get_session(session_id)
        if not session:
            return {}
        
        original_values = {}
        for pii_type in pii_types:
            values = []
            for original, token in session.token_mapping.items():
                # Simple type detection (in production, use more sophisticated matching)
                if pii_type == 'phone' and re.match(r'\+?[1-9]\d{1,14}', original):
                    values.append(original)
                elif pii_type == 'email' and '@' in original:
                    values.append(original)
                elif pii_type == 'account_id' and re.match(r'[A-Z0-9]{8,16}', original):
                    values.append(original)
            
            if values:
                original_values[pii_type] = values
        
        return original_values
    
    def cleanup_session(self, session_id: str) -> bool:
        """Clean up session data"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False


# Example usage and testing
def test_pii_redaction():
    """Test the PII redaction functionality"""
    
    # Sample telecom conversation
    sample_text = """
    Hi, my name is John Doe and my phone number is +1234567890. 
    My account ID is ABC123456789 and email is john.doe@email.com.
    I need to pay my bill using UPI ID UPI123456789. 
    My SIM card ICCID is 89014103211118510720.
    Please send OTP to 123456 for verification.
    """
    
    print("=== PII Redaction Test ===\n")
    
    # Initialize middleware
    middleware = PIIRedactionMiddleware()
    session_id = middleware.create_session()
    
    # Process transcript
    result = middleware.process_transcript(session_id, sample_text)
    
    print("Original Text:")
    print(result['raw_transcript'])
    print("\n" + "="*50 + "\n")
    
    print("Redacted Text (for LLM/logs):")
    print(result['redacted_transcript'])
    print("\n" + "="*50 + "\n")
    
    print("Extracted PII (for MCP tools):")
    for pii_type, items in result['extracted_pii'].items():
        print(f"{pii_type.upper()}:")
        for item in items:
            print(f"  - {item['value']} (token: {item['token']})")
    
    print("\n" + "="*50 + "\n")
    
    # Test deanonymization
    redactor = TelecomPIIRedactor(middleware.get_session(session_id))
    deanonymized = redactor.deanonymize(result['redacted_transcript'])
    
    print("Deanonymized Text (for MCP tools):")
    print(deanonymized)
    
    print("\n" + "="*50 + "\n")
    
    # Test getting specific PII types
    phone_numbers = middleware.get_original_values(session_id, ['phone'])
    print("Phone numbers for MCP tools:")
    print(phone_numbers)


if __name__ == "__main__":
    test_pii_redaction()
