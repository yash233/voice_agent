#!/usr/bin/env python3
"""
Telecom Knowledge Base System
Generates telecom knowledge, converts to embeddings, and stores in Pinecone
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import openai
try:
    from pinecone import Pinecone, ServerlessSpec
except ImportError:
    # Fallback for older pinecone-client package
    import pinecone
    Pinecone = pinecone
    ServerlessSpec = None
import hashlib
from datetime import datetime

logger = logging.getLogger(__name__)

@dataclass
class KnowledgeEntry:
    """Represents a knowledge base entry"""
    id: str
    title: str
    content: str
    category: str
    tags: List[str]
    created_at: str
    embedding: Optional[List[float]] = None

class TelecomKnowledgeBase:
    """Telecom knowledge base with Pinecone integration"""
    
    def __init__(self):
        self.pinecone_api_key = os.getenv("PINECONE_API_KEY")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.index_name = "telecom-knowledge-base"
        
        if not self.pinecone_api_key:
            raise ValueError("PINECONE_API_KEY environment variable is required")
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        # Initialize Pinecone
        self.pc = Pinecone(api_key=self.pinecone_api_key)
        self.index = None
        self._initialize_index()
        
        # Initialize OpenAI
        openai.api_key = self.openai_api_key
        
    def _initialize_index(self):
        """Initialize Pinecone index"""
        try:
            # Check if index exists
            if self.index_name not in self.pc.list_indexes().names():
                # Create index
                if ServerlessSpec:
                    # New Pinecone SDK
                    self.pc.create_index(
                        name=self.index_name,
                        dimension=1536,  # OpenAI ada-002 embedding dimension
                        metric="cosine",
                        spec=ServerlessSpec(
                            cloud="aws",
                            region="us-east-1"
                        )
                    )
                else:
                    # Old pinecone-client
                    self.pc.create_index(
                        name=self.index_name,
                        dimension=1536,
                        metric="cosine"
                    )
                logger.info(f"Created Pinecone index: {self.index_name}")
            
            # Connect to index
            if hasattr(self.pc, 'Index'):
                # New Pinecone SDK
                self.index = self.pc.Index(self.index_name)
            else:
                # Old pinecone-client
                self.index = self.pc.Index(self.index_name)
            logger.info(f"Connected to Pinecone index: {self.index_name}")
            
        except Exception as e:
            logger.error(f"Failed to initialize Pinecone index: {e}")
            raise
    
    def generate_telecom_knowledge(self) -> List[KnowledgeEntry]:
        """Generate comprehensive telecom knowledge base"""
        
        knowledge_entries = []
        
        # Billing and Payment Knowledge
        billing_knowledge = [
            {
                "title": "Understanding Your Phone Bill",
                "content": """Your phone bill consists of several components:
1. Base Plan Charges: Your monthly plan fee
2. Data Usage: Charges for data consumption beyond your plan
3. Voice Calls: Charges for calls beyond your plan minutes
4. Text Messages: Charges for SMS beyond your plan
5. Value Added Services: Additional services like caller ID, voicemail
6. Taxes and Fees: Government taxes and regulatory fees
7. Equipment Charges: Phone installment payments if applicable

To understand your bill better, check the detailed breakdown in your monthly statement.""",
                "category": "billing",
                "tags": ["bill", "payment", "charges", "plan", "data", "calls", "sms"]
            },
            {
                "title": "How to Pay Your Bill",
                "content": """You can pay your phone bill through multiple methods:
1. Online Payment: Visit our website or mobile app
2. Auto-Pay: Set up automatic payments from your bank account
3. Phone Payment: Call our automated payment system
4. In-Store: Visit any of our retail locations
5. Mail: Send check or money order to our billing address

Payment due dates are typically 21 days after your billing cycle ends. Late payments may incur additional fees.""",
                "category": "billing",
                "tags": ["payment", "pay", "due date", "auto-pay", "online", "store"]
            },
            {
                "title": "Data Usage and Overages",
                "content": """Data usage is measured in MB (megabytes) or GB (gigabytes):
- 1 GB = 1024 MB
- Typical activities use:
  * Email: 1-5 MB per email
  * Web browsing: 1-5 MB per page
  * Social media: 10-50 MB per hour
  * Video streaming: 250 MB - 1 GB per hour
  * Music streaming: 50-100 MB per hour

To avoid overages:
1. Monitor usage in your account
2. Set up usage alerts
3. Connect to WiFi when available
4. Use data-saving features on apps""",
                "category": "data",
                "tags": ["data", "usage", "overage", "MB", "GB", "wifi", "streaming"]
            }
        ]
        
        # Network and Coverage Knowledge
        network_knowledge = [
            {
                "title": "Network Coverage and Signal Issues",
                "content": """Network coverage depends on several factors:
1. Location: Urban areas typically have better coverage
2. Building Materials: Concrete and metal can block signals
3. Distance from Tower: Further distance means weaker signal
4. Weather: Severe weather can affect signal quality
5. Network Congestion: High usage times may slow speeds

To improve signal:
1. Move to higher ground or near windows
2. Check coverage map on our website
3. Enable WiFi calling if available
4. Restart your device
5. Check for network outages in your area""",
                "category": "network",
                "tags": ["coverage", "signal", "network", "tower", "wifi calling", "outage"]
            },
            {
                "title": "5G Network Information",
                "content": """5G is the latest generation of mobile network technology:
- Faster speeds: Up to 10x faster than 4G
- Lower latency: Better for gaming and video calls
- More capacity: Better performance in crowded areas
- Coverage: Available in major cities and expanding

To use 5G:
1. Ensure your device supports 5G
2. Check if 5G is available in your area
3. Update your device software
4. Contact us to upgrade your plan if needed

Note: 5G coverage is still expanding and may not be available everywhere.""",
                "category": "network",
                "tags": ["5G", "network", "speed", "coverage", "upgrade", "device"]
            }
        ]
        
        # Account Management Knowledge
        account_knowledge = [
            {
                "title": "Managing Your Account Online",
                "content": """Our online account portal allows you to:
1. View and pay bills
2. Check usage and data consumption
3. Change your plan
4. Add or remove services
5. Update personal information
6. Set up usage alerts
7. Download bills and statements
8. Manage multiple lines on family plans

To access your account:
1. Visit our website
2. Click 'Sign In' or 'My Account'
3. Enter your phone number and password
4. If you forgot your password, use the 'Forgot Password' link""",
                "category": "account",
                "tags": ["account", "online", "portal", "login", "password", "manage"]
            },
            {
                "title": "Adding Family Members to Your Plan",
                "content": """Family plans allow you to share data and minutes:
- Primary account holder manages the plan
- Each family member gets their own line
- Shared data pool for all members
- Individual usage tracking available
- Cost savings compared to individual plans

To add a family member:
1. Log into your account
2. Go to 'Manage Plan' or 'Add Line'
3. Choose the new line option
4. Select a device (BYOD or purchase)
5. Complete the activation process

Family members can be added or removed at any time.""",
                "category": "account",
                "tags": ["family", "plan", "add line", "shared", "data pool", "activation"]
            }
        ]
        
        # Device and Technical Support Knowledge
        device_knowledge = [
            {
                "title": "Troubleshooting Common Phone Issues",
                "content": """Common phone issues and solutions:

Slow Performance:
1. Restart your device
2. Clear cache and temporary files
3. Update apps and software
4. Check available storage space
5. Close unused apps

Battery Issues:
1. Check battery health in settings
2. Close background apps
3. Reduce screen brightness
4. Turn off unnecessary features
5. Consider battery replacement if old

Connectivity Problems:
1. Toggle airplane mode on/off
2. Restart your device
3. Check network settings
4. Update carrier settings
5. Contact support if persistent""",
                "category": "technical",
                "tags": ["troubleshoot", "slow", "battery", "connectivity", "restart", "update"]
            },
            {
                "title": "SIM Card Management",
                "content": """SIM cards store your account information:
- Keep your SIM card secure
- Don't share your SIM with others
- Contact us immediately if lost or stolen
- SIM cards can be transferred to new devices
- Some devices use eSIM (digital SIM)

To replace a SIM card:
1. Contact customer service
2. Verify your identity
3. Request a replacement SIM
4. Activate the new SIM when received
5. Transfer contacts and data if needed

Lost or stolen SIM cards will be deactivated immediately for security.""",
                "category": "technical",
                "tags": ["SIM", "card", "replace", "lost", "stolen", "activate", "eSIM"]
            }
        ]
        
        # Plan and Service Knowledge
        plan_knowledge = [
            {
                "title": "Understanding Your Plan Features",
                "content": """Your plan includes various features:
- Voice Minutes: Talk time included monthly
- Data Allowance: Internet usage included
- Text Messages: SMS/MMS included
- Rollover: Unused minutes/data carried over
- Mobile Hotspot: Share data with other devices
- International Features: Calls/texts to other countries
- Value Added Services: Voicemail, caller ID, etc.

To check your plan details:
1. Log into your account
2. View 'My Plan' section
3. Check usage against your limits
4. Contact us to modify your plan

Plan changes typically take effect at the start of your next billing cycle.""",
                "category": "plans",
                "tags": ["plan", "features", "minutes", "data", "text", "rollover", "hotspot"]
            },
            {
                "title": "Upgrading or Changing Your Plan",
                "content": """You can change your plan at any time:
1. Log into your account online
2. Call customer service
3. Visit a retail store
4. Use our mobile app

Plan change options:
- Upgrade to higher data/more minutes
- Downgrade to lower-cost plan
- Switch to unlimited plans
- Add family members
- Change to prepaid plans

Important notes:
- Changes take effect next billing cycle
- Early termination fees may apply
- Device payments continue separately
- International features may change""",
                "category": "plans",
                "tags": ["upgrade", "change plan", "downgrade", "unlimited", "prepaid", "fees"]
            }
        ]
        
        # Security and Privacy Knowledge
        security_knowledge = [
            {
                "title": "Protecting Your Account Security",
                "content": """Keep your account secure:
1. Use strong, unique passwords
2. Enable two-factor authentication
3. Don't share account credentials
4. Monitor account activity regularly
5. Report suspicious activity immediately
6. Keep your device software updated
7. Use secure WiFi networks
8. Be cautious of phishing attempts

Security features available:
- Account PIN for customer service
- Usage alerts for unusual activity
- Device location tracking
- Remote device lock/wipe
- Fraud protection services

Contact us immediately if you suspect unauthorized access.""",
                "category": "security",
                "tags": ["security", "password", "authentication", "fraud", "phishing", "unauthorized"]
            },
            {
                "title": "Data Privacy and Usage",
                "content": """We protect your privacy:
- Personal information is encrypted
- Usage data is anonymized when possible
- We don't sell your personal data
- You control your privacy settings
- Opt-out options available for marketing
- Data retention policies are transparent

Your rights:
- Access your personal data
- Request data correction
- Delete your account data
- Control marketing communications
- File privacy complaints

Privacy settings can be managed in your account portal.""",
                "category": "security",
                "tags": ["privacy", "data", "encryption", "personal", "rights", "settings"]
            }
        ]
        
        # Combine all knowledge
        all_knowledge = (
            billing_knowledge + 
            network_knowledge + 
            account_knowledge + 
            device_knowledge + 
            plan_knowledge + 
            security_knowledge
        )
        
        # Convert to KnowledgeEntry objects
        for i, entry in enumerate(all_knowledge):
            knowledge_entry = KnowledgeEntry(
                id=f"kb_{i+1}_{hashlib.md5(entry['title'].encode()).hexdigest()[:8]}",
                title=entry['title'],
                content=entry['content'],
                category=entry['category'],
                tags=entry['tags'],
                created_at=datetime.now().isoformat()
            )
            knowledge_entries.append(knowledge_entry)
        
        return knowledge_entries
    
    def generate_embeddings(self, text: str) -> List[float]:
        """Generate embeddings using OpenAI"""
        try:
            response = openai.embeddings.create(
                input=text,
                model="text-embedding-ada-002"
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
            raise
    
    def store_knowledge_in_pinecone(self, knowledge_entries: List[KnowledgeEntry]):
        """Store knowledge entries in Pinecone"""
        try:
            vectors_to_upsert = []
            
            for entry in knowledge_entries:
                # Generate embedding for the content
                embedding = self.generate_embeddings(entry.content)
                
                # Create metadata
                metadata = {
                    'title': entry.title,
                    'category': entry.category,
                    'tags': ','.join(entry.tags),
                    'created_at': entry.created_at,
                    'content_length': len(entry.content)
                }
                
                # Prepare vector for upsert
                vector = {
                    'id': entry.id,
                    'values': embedding,
                    'metadata': metadata
                }
                vectors_to_upsert.append(vector)
            
            # Upsert vectors in batches
            batch_size = 100
            for i in range(0, len(vectors_to_upsert), batch_size):
                batch = vectors_to_upsert[i:i + batch_size]
                self.index.upsert(vectors=batch)
                logger.info(f"Upserted batch {i//batch_size + 1} of {(len(vectors_to_upsert) + batch_size - 1)//batch_size}")
            
            logger.info(f"Successfully stored {len(knowledge_entries)} knowledge entries in Pinecone")
            
        except Exception as e:
            logger.error(f"Failed to store knowledge in Pinecone: {e}")
            raise
    
    def search_knowledge(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search knowledge base using semantic similarity"""
        try:
            # Generate embedding for the query
            query_embedding = self.generate_embeddings(query)
            
            # Search in Pinecone
            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True
            )
            
            # Format results
            formatted_results = []
            for match in results.matches:
                formatted_results.append({
                    'id': match.id,
                    'score': match.score,
                    'title': match.metadata.get('title', ''),
                    'category': match.metadata.get('category', ''),
                    'tags': match.metadata.get('tags', '').split(',') if match.metadata.get('tags') else [],
                    'content_length': match.metadata.get('content_length', 0)
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Failed to search knowledge base: {e}")
            return []
    
    def get_knowledge_content(self, knowledge_id: str) -> Optional[str]:
        """Get the full content of a knowledge entry"""
        try:
            # This would typically be stored in a database
            # For now, we'll regenerate the knowledge and find the matching entry
            knowledge_entries = self.generate_telecom_knowledge()
            
            for entry in knowledge_entries:
                if entry.id == knowledge_id:
                    return entry.content
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get knowledge content: {e}")
            return None
    
    def initialize_knowledge_base(self):
        """Initialize the knowledge base with telecom knowledge"""
        try:
            logger.info("Initializing telecom knowledge base...")
            
            # Generate knowledge entries
            knowledge_entries = self.generate_telecom_knowledge()
            logger.info(f"Generated {len(knowledge_entries)} knowledge entries")
            
            # Store in Pinecone
            self.store_knowledge_in_pinecone(knowledge_entries)
            
            logger.info("Knowledge base initialization completed successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize knowledge base: {e}")
            raise

# Global knowledge base instance
KNOWLEDGE_BASE = None

def get_knowledge_base() -> TelecomKnowledgeBase:
    """Get or create the global knowledge base instance"""
    global KNOWLEDGE_BASE
    if KNOWLEDGE_BASE is None:
        KNOWLEDGE_BASE = TelecomKnowledgeBase()
    return KNOWLEDGE_BASE

if __name__ == "__main__":
    # Initialize knowledge base
    kb = get_knowledge_base()
    kb.initialize_knowledge_base()
    
    # Test search
    test_query = "How do I pay my phone bill?"
    results = kb.search_knowledge(test_query)
    print(f"Search results for '{test_query}':")
    for result in results:
        print(f"- {result['title']} (Score: {result['score']:.3f})")
