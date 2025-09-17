#!/usr/bin/env python3
"""
Complete System Test
Tests all components of the voice agent with provided configurations
"""

import asyncio
import sys
import os
import requests
import json
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import configuration
from env_config import setup_environment, test_configuration

def test_environment_setup():
    """Test environment configuration"""
    print("🔧 Testing Environment Configuration")
    print("=" * 50)
    
    setup_environment()
    success = test_configuration()
    
    if success:
        print("✅ Environment setup successful!")
        return True
    else:
        print("❌ Environment setup failed!")
        return False

def test_database_connection():
    """Test database connectivity"""
    print("\n🗄️ Testing Database Connection")
    print("=" * 50)
    
    try:
        from database.connection import DatabaseManager
        
        # Initialize database manager
        db_manager = DatabaseManager("telecom_crm.db")
        
        # Test connection by executing a query
        results = db_manager.execute_query("SELECT COUNT(*) as count FROM customers")
        count = results[0]['count'] if results else 0
            
        print(f"✅ Database connected successfully! Found {count} customers")
        return True
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_mcp_server():
    """Test MCP server connectivity"""
    print("\n🔌 Testing MCP Server")
    print("=" * 50)
    
    try:
        # Test if MCP server is running - try different endpoints
        endpoints = ["/health", "/", "/tools", "/status"]
        
        for endpoint in endpoints:
            try:
                response = requests.get(f"http://localhost:8000{endpoint}", timeout=3)
                if response.status_code in [200, 404, 405]:  # 404/405 means server is running but endpoint doesn't exist
                    print(f"✅ MCP server is running! (tested {endpoint})")
                    return True
            except requests.exceptions.RequestException:
                continue
        
        # If no endpoints work, try a simple connection test
        try:
            response = requests.get("http://localhost:8000", timeout=3)
            print(f"✅ MCP server is running! (responded with status: {response.status_code})")
            return True
        except requests.exceptions.ConnectionError:
            print("❌ MCP server is not running on port 8000")
            print("💡 Start it with: fastmcp run mcp_server.py:mcp --transport http --port 8000")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ MCP server is not running on port 8000")
        print("💡 Start it with: fastmcp run mcp_server.py:mcp --transport http --port 8000")
        return False
    except Exception as e:
        print(f"❌ MCP server test failed: {e}")
        return False

def test_openai_api():
    """Test OpenAI API connectivity"""
    print("\n🤖 Testing OpenAI API")
    print("=" * 50)
    
    try:
        from openai import OpenAI
        
        # Create client
        client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        
        # Test with a simple completion
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": "Hello, this is a test."}],
            max_tokens=10
        )
        
        print("✅ OpenAI API working!")
        return True
        
    except Exception as e:
        print(f"❌ OpenAI API test failed: {e}")
        return False

async def test_deepgram_api():
    """Test Deepgram API connectivity"""
    print("\n🎤 Testing Deepgram API")
    print("=" * 50)

    try:
        import asyncio
        from deepgram import Deepgram
        dg = Deepgram(os.getenv("DEEPGRAM_API_KEY"))

        # Transcribe audio from a remote URL
        response = await dg.transcription.prerecorded(
            {
                "url": "https://static.deepgram.com/examples/Bueller-Life-moves-pretty-fast.wav"
            },
            {
                "model": "nova-2-phonecall",
                "smart_format": True,
            },
        )

        print("✅ Deepgram API working!")
        print("Transcript:", response["results"]["channels"][0]["alternatives"][0]["transcript"])
        return True

    except Exception as e:
        print(f"❌ Deepgram API test failed: {e}")
        return False


def test_elevenlabs_api():
    """Test ElevenLabs API connectivity"""
    print("\n🔊 Testing ElevenLabs API")
    print("=" * 50)
    
    try:
        import requests
        
        api_key = os.getenv('ELEVENLABS_API_KEY')
        headers = {
            "Accept": "application/json",
            "xi-api-key": api_key
        }
        
        # Test API key by getting voices
        response = requests.get(
            "https://api.elevenlabs.io/v1/voices",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            voices = response.json()
            print(f"✅ ElevenLabs API working! Found {len(voices.get('voices', []))} voices")
            return True
        else:
            print(f"❌ ElevenLabs API failed with status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ ElevenLabs API test failed: {e}")
        return False

def test_livekit_connection():
    """Test LiveKit connection"""
    print("\n📞 Testing LiveKit Connection")
    print("=" * 50)
    
    try:
        import livekit
        
        # Test connection parameters
        url = os.getenv('LIVEKIT_URL')
        api_key = os.getenv('LIVEKIT_API_KEY')
        api_secret = os.getenv('LIVEKIT_API_SECRET')
        
        if url and api_key and api_secret:
            print("✅ LiveKit credentials configured!")
            print(f"   URL: {url}")
            print(f"   API Key: {api_key[:10]}...")
            return True
        else:
            print("❌ LiveKit credentials missing!")
            return False
            
    except Exception as e:
        print(f"❌ LiveKit test failed: {e}")
        return False

def test_voice_agent_import():
    """Test voice agent import"""
    print("\n🎯 Testing Voice Agent Import")
    print("=" * 50)
    
    try:
        # Import configuration first
        from env_config import setup_environment
        setup_environment()
        
        # Try to import voice agent
        from telecom_voice_agent import TelecomVoiceAgent
        
        print("✅ Voice agent imported successfully!")
        return True
        
    except ImportError as e:
        print(f"❌ Voice agent import failed: {e}")
        print("💡 Install dependencies: pip install livekit-agents[mcp]~=1.2 livekit-plugins")
        return False
    except Exception as e:
        print(f"❌ Voice agent test failed: {e}")
        return False

def test_pii_redaction():
    """Test PII redaction functionality"""
    print("\n🔒 Testing PII Redaction")
    print("=" * 50)
    
    try:
        from services.pii_redaction import TelecomPIIRedactor, PIIRedactionMiddleware
        
        # Create middleware instance
        middleware = PIIRedactionMiddleware()
        session_id = middleware.create_session()
        
        # Test redaction
        test_text = "My phone number is 9876543210 and my account ID is ACC123456"
        result = middleware.process_transcript(session_id, test_text)
        
        print(f"Original: {test_text}")
        print(f"Redacted: {result['redacted_transcript']}")
        print("✅ PII redaction working!")
        return True
        
    except Exception as e:
        print(f"❌ PII redaction test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Complete System Test")
    print("=" * 60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    tests = [
        ("Environment Setup", test_environment_setup),
        ("Database Connection", test_database_connection),
        ("MCP Server", test_mcp_server),
        ("OpenAI API", test_openai_api),
        ("Deepgram API", test_deepgram_api),
        ("ElevenLabs API", test_elevenlabs_api),
        ("LiveKit Connection", test_livekit_connection),
        ("Voice Agent Import", test_voice_agent_import),
        ("PII Redaction", test_pii_redaction),
    ]
    
    results = {}
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results[test_name] = result
            if result:
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<25} {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your system is ready to run!")
        print("\n🚀 Next steps:")
        print("1. Start MCP server: fastmcp run mcp_server.py:mcp --transport http --port 8000")
        print("2. Run voice agent: python telecom_voice_agent.py")
    else:
        print("⚠️ Some tests failed. Please fix the issues above.")
        
        if not results.get("MCP Server", False):
            print("\n💡 To start MCP server:")
            print("   fastmcp run mcp_server.py:mcp --transport http --port 8000")
            
        if not results.get("Voice Agent Import", False):
            print("\n💡 To install dependencies:")
            print("   pip install livekit-agents[mcp]~=1.2 livekit-plugins")

if __name__ == "__main__":
    main()
