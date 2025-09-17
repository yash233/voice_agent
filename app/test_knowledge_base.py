#!/usr/bin/env python3
"""
Test Knowledge Base Functionality
"""

import os
import sys
import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_knowledge_base_creation():
    """Test knowledge base creation and initialization"""
    print("=== Testing Knowledge Base Creation ===\n")
    
    try:
        from knowledge_base import get_knowledge_base
        
        # Check environment variables
        if not os.getenv("PINECONE_API_KEY"):
            print("❌ PINECONE_API_KEY not found in environment variables")
            return False
        
        if not os.getenv("OPENAI_API_KEY"):
            print("❌ OPENAI_API_KEY not found in environment variables")
            return False
        
        print("✅ Environment variables found")
        
        # Create knowledge base instance
        kb = get_knowledge_base()
        print("✅ Knowledge base instance created")
        
        # Generate knowledge entries
        knowledge_entries = kb.generate_telecom_knowledge()
        print(f"✅ Generated {len(knowledge_entries)} knowledge entries")
        
        # Display some sample entries
        print("\nSample knowledge entries:")
        for i, entry in enumerate(knowledge_entries[:3]):
            print(f"{i+1}. {entry.title} (Category: {entry.category})")
            print(f"   Tags: {', '.join(entry.tags)}")
            print(f"   Content length: {len(entry.content)} characters")
            print()
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating knowledge base: {e}")
        return False

def test_embedding_generation():
    """Test embedding generation"""
    print("=== Testing Embedding Generation ===\n")
    
    try:
        from knowledge_base import get_knowledge_base
        
        kb = get_knowledge_base()
        
        # Test embedding generation
        test_text = "How do I pay my phone bill?"
        embedding = kb.generate_embeddings(test_text)
        
        print(f"✅ Generated embedding for: '{test_text}'")
        print(f"   Embedding dimension: {len(embedding)}")
        print(f"   First 5 values: {embedding[:5]}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error generating embeddings: {e}")
        return False

def test_pinecone_integration():
    """Test Pinecone integration"""
    print("=== Testing Pinecone Integration ===\n")
    
    try:
        from knowledge_base import get_knowledge_base
        
        kb = get_knowledge_base()
        
        # Check if index exists
        index_names = kb.pc.list_indexes().names()
        print(f"✅ Available Pinecone indexes: {index_names}")
        
        if kb.index_name in index_names:
            print(f"✅ Index '{kb.index_name}' exists")
        else:
            print(f"⚠️  Index '{kb.index_name}' does not exist (will be created during initialization)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error with Pinecone integration: {e}")
        return False

def test_knowledge_search():
    """Test knowledge base search functionality"""
    print("=== Testing Knowledge Base Search ===\n")
    
    try:
        from knowledge_base import get_knowledge_base
        
        kb = get_knowledge_base()
        
        # Test queries
        test_queries = [
            "How do I pay my phone bill?",
            "What is 5G network?",
            "How to troubleshoot slow phone?",
            "How to add family members to plan?",
            "What are data overages?"
        ]
        
        for query in test_queries:
            print(f"Searching for: '{query}'")
            try:
                results = kb.search_knowledge(query, top_k=3)
                print(f"   Found {len(results)} results")
                for i, result in enumerate(results, 1):
                    print(f"   {i}. {result['title']} (Score: {result['score']:.3f})")
                print()
            except Exception as e:
                print(f"   ❌ Search failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing knowledge search: {e}")
        return False

async def test_mcp_integration():
    """Test MCP server integration"""
    print("=== Testing MCP Integration ===\n")
    
    try:
        import httpx
        
        # Test MCP server endpoints
        base_url = "http://127.0.0.1:8000"
        
        # Test search endpoint
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/tools/search_knowledge_base",
                json={
                    "query": "How do I pay my phone bill?",
                    "top_k": 3
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                print("✅ MCP search endpoint working")
                print(f"   Query: {result.get('query')}")
                print(f"   Results: {result.get('total_results')}")
            else:
                print(f"❌ MCP search endpoint failed: {response.status_code}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing MCP integration: {e}")
        return False

def main():
    """Run all tests"""
    print("🧠 Testing Telecom Knowledge Base System")
    print("=" * 50)
    
    # Run synchronous tests
    tests = [
        ("Knowledge Base Creation", test_knowledge_base_creation),
        ("Embedding Generation", test_embedding_generation),
        ("Pinecone Integration", test_pinecone_integration),
        ("Knowledge Search", test_knowledge_search),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running: {test_name}")
        print("-" * 30)
        
        try:
            if test_func():
                print(f"✅ {test_name} PASSED")
                passed += 1
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} FAILED with exception: {e}")
    
    # Run async test
    print(f"\n🔍 Running: MCP Integration")
    print("-" * 30)
    
    try:
        if asyncio.run(test_mcp_integration()):
            print("✅ MCP Integration PASSED")
            passed += 1
        else:
            print("❌ MCP Integration FAILED")
        total += 1
    except Exception as e:
        print(f"❌ MCP Integration FAILED with exception: {e}")
        total += 1
    
    # Summary
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Knowledge base system is ready.")
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
    
    # Instructions
    print(f"\n📋 Next Steps:")
    print("1. Set up environment variables (PINECONE_API_KEY, OPENAI_API_KEY)")
    print("2. Run: python knowledge_base.py to initialize the knowledge base")
    print("3. Start the MCP server: python mcp_server.py")
    print("4. Test with the voice agent")

if __name__ == "__main__":
    main()

