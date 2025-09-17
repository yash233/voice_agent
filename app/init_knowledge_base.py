#!/usr/bin/env python3
"""
Initialize Telecom Knowledge Base
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_environment():
    """Check if required environment variables are set"""
    print("🔍 Checking environment variables...")
    
    required_vars = ["PINECONE_API_KEY", "OPENAI_API_KEY"]
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("\nPlease add these to your .env file:")
        for var in missing_vars:
            print(f"   {var}=your_{var.lower()}")
        return False
    
    print("✅ All environment variables found")
    return True

def initialize_knowledge_base():
    """Initialize the knowledge base"""
    print("\n🧠 Initializing Telecom Knowledge Base...")
    
    try:
        from knowledge_base import get_knowledge_base
        
        # Get knowledge base instance
        kb = get_knowledge_base()
        print("✅ Knowledge base instance created")
        
        # Initialize the knowledge base
        kb.initialize_knowledge_base()
        print("✅ Knowledge base initialized successfully")
        
        # Test search functionality
        print("\n🔍 Testing search functionality...")
        test_query = "How do I pay my phone bill?"
        results = kb.search_knowledge(test_query, top_k=3)
        
        if results:
            print(f"✅ Search test successful - found {len(results)} results")
            print(f"   Top result: {results[0]['title']} (Score: {results[0]['score']:.3f})")
        else:
            print("⚠️  Search test returned no results")
        
        return True
        
    except Exception as e:
        print(f"❌ Error initializing knowledge base: {e}")
        return False

def main():
    """Main initialization function"""
    print("🚀 Telecom Knowledge Base Initialization")
    print("=" * 50)
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    # Initialize knowledge base
    if not initialize_knowledge_base():
        sys.exit(1)
    
    print("\n🎉 Knowledge base initialization completed successfully!")
    print("\n📋 Next steps:")
    print("1. Start the MCP server: python mcp_server.py")
    print("2. Test the system: python test_knowledge_base.py")
    print("3. Run the voice agent: python telecom_voice_agent.py")

if __name__ == "__main__":
    main()

