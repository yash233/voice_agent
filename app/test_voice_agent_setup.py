#!/usr/bin/env python3
"""
Test script to verify voice agent setup and components
"""

import sys
import os
import asyncio
import logging
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

logger = logging.getLogger("voice-agent-test")
logger.setLevel(logging.INFO)

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        from services.pii_redaction import PIIRedactionMiddleware
        print("✅ PII Redaction imported successfully")
    except ImportError as e:
        print(f"❌ PII Redaction import failed: {e}")
        return False
    
    try:
        from database.connection import DatabaseManager
        print("✅ Database Manager imported successfully")
    except ImportError as e:
        print(f"❌ Database Manager import failed: {e}")
        return False
    
    try:
        from livekit.agents import Agent, AgentSession, RunContext
        print("✅ LiveKit Agents imported successfully")
    except ImportError as e:
        print(f"❌ LiveKit Agents import failed: {e}")
        return False
    
    try:
        from livekit.plugins import deepgram, openai, silero, elevenlabs
        print("✅ LiveKit Plugins imported successfully")
    except ImportError as e:
        print(f"❌ LiveKit Plugins import failed: {e}")
        return False
    
    try:
        from livekit.agents import mcp
        print("✅ LiveKit MCP imported successfully")
    except ImportError as e:
        print(f"❌ LiveKit MCP import failed: {e}")
        return False
    
    return True


def test_database():
    """Test database connection and basic operations"""
    print("\n🗄️ Testing database...")
    
    try:
        from database.connection import DatabaseManager
        
        db = DatabaseManager("database/telecom_crm.db")
        
        # Test basic query
        result = db.execute_query("SELECT COUNT(*) as count FROM customers")
        customer_count = result[0]['count'] if result else 0
        print(f"✅ Database connected successfully. Found {customer_count} customers")
        
        # Test table existence
        tables = db.execute_query("SELECT name FROM sqlite_master WHERE type='table'")
        table_names = [row['name'] for row in tables]
        print(f"✅ Database has {len(table_names)} tables")
        
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False


def test_pii_redaction():
    """Test PII redaction functionality"""
    print("\n🔒 Testing PII redaction...")
    
    try:
        from services.pii_redaction import PIIRedactionMiddleware
        
        middleware = PIIRedactionMiddleware()
        session_id = middleware.create_session()
        
        # Test sample text
        sample_text = "Hi, my phone number is +1234567890 and email is test@example.com"
        result = middleware.process_transcript(session_id, sample_text)
        
        print(f"✅ PII Redaction working. Session ID: {session_id}")
        print(f"   Original: {sample_text}")
        print(f"   Redacted: {result['redacted_transcript']}")
        
        return True
        
    except Exception as e:
        print(f"❌ PII Redaction test failed: {e}")
        return False


async def test_mcp_connection():
    """Test MCP server connection"""
    print("\n🔗 Testing MCP server connection...")
    
    try:
        import httpx
        
        async with httpx.AsyncClient() as client:
            response = await client.get("http://127.0.0.1:8000/", timeout=5.0)
            
            if response.status_code == 200:
                print("✅ MCP server is running and accessible")
                return True
            else:
                print(f"❌ MCP server returned status {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ MCP server connection failed: {e}")
        print("   Make sure to start the MCP server with:")
        print("   fastmcp run mcp_server.py:mcp --transport http --host 127.0.0.1 --port 8000")
        return False


def test_environment_variables():
    """Test if required environment variables are set"""
    print("\n🔧 Testing environment variables...")
    
    required_vars = [
        "OPENAI_API_KEY",
        "DEEPGRAM_API_KEY",
        "LIVEKIT_URL",
        "LIVEKIT_API_KEY",
        "LIVEKIT_API_SECRET"
    ]
    
    optional_vars = [
        "ELEVENLABS_API_KEY",
        "TTS_VOICE_ID",
        "TTS_MODEL"
    ]
    
    missing_required = []
    missing_optional = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_required.append(var)
        else:
            print(f"✅ {var} is set")
    
    for var in optional_vars:
        if not os.getenv(var):
            missing_optional.append(var)
        else:
            print(f"✅ {var} is set (optional)")
    
    if missing_required:
        print(f"❌ Missing required environment variables: {', '.join(missing_required)}")
        return False
    
    if missing_optional:
        print(f"⚠️  Missing optional environment variables: {', '.join(missing_optional)}")
        print("   These are not required but recommended for full functionality")
    
    return True


def test_voice_agent_class():
    """Test if voice agent class can be instantiated"""
    print("\n🤖 Testing voice agent class...")
    
    try:
        from telecom_voice_agent import TelecomVoiceAgent
        
        # Test agent creation (without full initialization)
        agent = TelecomVoiceAgent()
        print("✅ TelecomVoiceAgent class can be instantiated")
        
        return True
        
    except Exception as e:
        print(f"❌ Voice agent class test failed: {e}")
        return False


async def main():
    """Run all tests"""
    print("🚀 Telecom Voice Agent Setup Test")
    print("=" * 50)
    
    tests = [
        ("Imports", test_imports),
        ("Database", test_database),
        ("PII Redaction", test_pii_redaction),
        ("MCP Connection", test_mcp_connection),
        ("Environment Variables", test_environment_variables),
        ("Voice Agent Class", test_voice_agent_class),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your voice agent is ready to run.")
        print("\nNext steps:")
        print("1. Start the MCP server: fastmcp run mcp_server.py:mcp --transport http --host 127.0.0.1 --port 8000")
        print("2. Run the voice agent: python telecom_voice_agent.py dev")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please fix the issues above before running the voice agent.")
    
    return passed == total


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Test failed with unexpected error: {e}")
        sys.exit(1)
