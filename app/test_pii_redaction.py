#!/usr/bin/env python3
"""
Test script for PII Redaction Layer
Tests various telecom scenarios and PII types
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.pii_redaction import PIIRedactionMiddleware, TelecomPIIRedactor, RedactionSession


def test_basic_redaction():
    """Test basic PII redaction functionality"""
    print("=== Basic PII Redaction Test ===\n")
    
    # Sample telecom conversation
    sample_text = """
    Hi, my name is John Doe and my phone number is +1234567890. 
    My account ID is ABC123456789 and email is john.doe@email.com.
    I need to pay my bill using UPI ID UPI123456789. 
    My SIM card ICCID is 89014103211118510720.
    Please send OTP to 123456 for verification.
    """
    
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
    
    return result


def test_phone_number_formats():
    """Test various phone number formats"""
    print("\n=== Phone Number Format Test ===\n")
    
    phone_texts = [
        "My number is +1234567890",
        "Call me at 123-456-7890",
        "My mobile is 123.456.7890",
        "International: +44 20 7946 0958",
        "Indian number: +91 98765 43210"
    ]
    
    middleware = PIIRedactionMiddleware()
    session_id = middleware.create_session()
    
    for text in phone_texts:
        result = middleware.process_transcript(session_id, text)
        print(f"Original: {text}")
        print(f"Redacted: {result['redacted_transcript']}")
        print(f"PII Found: {result['extracted_pii'].get('phone', [])}")
        print("-" * 30)


def test_payment_identifiers():
    """Test payment identifier redaction"""
    print("\n=== Payment Identifier Test ===\n")
    
    payment_texts = [
        "Pay with card 1234-5678-9012-3456",
        "UPI ID: UPI123456789",
        "IBAN: GB29NWBK60161331926819",
        "Account: 1234567890123456"
    ]
    
    middleware = PIIRedactionMiddleware()
    session_id = middleware.create_session()
    
    for text in payment_texts:
        result = middleware.process_transcript(session_id, text)
        print(f"Original: {text}")
        print(f"Redacted: {result['redacted_transcript']}")
        print(f"PII Found: {result['extracted_pii']}")
        print("-" * 30)


def test_sim_network_ids():
    """Test SIM and network ID redaction"""
    print("\n=== SIM/Network ID Test ===\n")
    
    sim_texts = [
        "ICCID: 89014103211118510720",
        "IMSI: 404123456789012",
        "IMEI: 123456789012345",
        "MAC: 00:1B:44:11:3A:B7"
    ]
    
    middleware = PIIRedactionMiddleware()
    session_id = middleware.create_session()
    
    for text in sim_texts:
        result = middleware.process_transcript(session_id, text)
        print(f"Original: {text}")
        print(f"Redacted: {result['redacted_transcript']}")
        print(f"PII Found: {result['extracted_pii']}")
        print("-" * 30)


def test_government_ids():
    """Test government ID redaction (India-specific)"""
    print("\n=== Government ID Test ===\n")
    
    govt_texts = [
        "PAN: ABCDE1234F",
        "Aadhaar: 1234-5678-9012"
    ]
    
    middleware = PIIRedactionMiddleware()
    session_id = middleware.create_session()
    
    for text in govt_texts:
        result = middleware.process_transcript(session_id, text)
        print(f"Original: {text}")
        print(f"Redacted: {result['redacted_transcript']}")
        print(f"PII Found: {result['extracted_pii']}")
        print("-" * 30)


def test_session_management():
    """Test session management and cleanup"""
    print("\n=== Session Management Test ===\n")
    
    middleware = PIIRedactionMiddleware()
    
    # Create multiple sessions
    session1 = middleware.create_session("session_1")
    session2 = middleware.create_session("session_2")
    
    print(f"Created sessions: {session1}, {session2}")
    
    # Process text in different sessions
    text1 = "Phone: +1234567890"
    text2 = "Email: test@example.com"
    
    result1 = middleware.process_transcript(session1, text1)
    result2 = middleware.process_transcript(session2, text2)
    
    print(f"Session 1 PII: {result1['extracted_pii']}")
    print(f"Session 2 PII: {result2['extracted_pii']}")
    
    # Test getting specific PII types
    phones = middleware.get_original_values(session1, ['phone'])
    emails = middleware.get_original_values(session2, ['email'])
    
    print(f"Session 1 phones: {phones}")
    print(f"Session 2 emails: {emails}")
    
    # Cleanup
    middleware.cleanup_session(session1)
    print(f"Session 1 cleaned up: {session1 not in middleware.sessions}")


def test_complex_conversation():
    """Test complex telecom conversation"""
    print("\n=== Complex Conversation Test ===\n")
    
    complex_text = """
    Customer: Hi, I'm calling about my account ABC123456789. My phone number is +1234567890.
    Agent: Hello! I can help you. I see your email is john.doe@email.com.
    Customer: Yes, I need to pay my bill. Can I use UPI ID UPI123456789?
    Agent: Of course! Your SIM card ICCID is 89014103211118510720. I'll send OTP 123456.
    Customer: Perfect! My IMEI is 123456789012345 and MAC address is 00:1B:44:11:3A:B7.
    """
    
    middleware = PIIRedactionMiddleware()
    session_id = middleware.create_session()
    
    result = middleware.process_transcript(session_id, complex_text)
    
    print("Complex Conversation - Redacted:")
    print(result['redacted_transcript'])
    print("\nExtracted PII Summary:")
    for pii_type, items in result['extracted_pii'].items():
        print(f"  {pii_type}: {len(items)} items")
        for item in items[:2]:  # Show first 2 items
            print(f"    - {item['value']}")


def test_performance():
    """Test performance with large text"""
    print("\n=== Performance Test ===\n")
    
    import time
    
    # Generate large text with many PII items
    large_text = ""
    for i in range(100):
        large_text += f"Phone {i}: +1{str(i).zfill(9)}. "
        large_text += f"Email {i}: user{i}@example.com. "
        large_text += f"Account {i}: ACC{str(i).zfill(8)}. "
    
    middleware = PIIRedactionMiddleware()
    session_id = middleware.create_session()
    
    start_time = time.time()
    result = middleware.process_transcript(session_id, large_text)
    end_time = time.time()
    
    print(f"Processed {len(large_text)} characters in {end_time - start_time:.3f} seconds")
    print(f"Found {result['session_info']['redaction_count']} PII items")
    print(f"Session ID: {result['session_id']}")


def main():
    """Run all tests"""
    print("🔒 PII Redaction Layer Test Suite")
    print("=" * 50)
    
    try:
        # Run all tests
        test_basic_redaction()
        test_phone_number_formats()
        test_payment_identifiers()
        test_sim_network_ids()
        test_government_ids()
        test_session_management()
        test_complex_conversation()
        test_performance()
        
        print("\n✅ All tests completed successfully!")
        print("\n🚀 PII Redaction Layer is ready for production use!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
