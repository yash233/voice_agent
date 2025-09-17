# Telecom Knowledge Base System

## Overview

The telecom voice agent now includes a comprehensive knowledge base system that provides intelligent responses to general telecom questions while maintaining the ability to handle user-specific account queries. The system uses OpenAI embeddings and Pinecone vector database for semantic search capabilities.

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Voice Agent   │    │   MCP Server    │    │  Knowledge Base │
│                 │    │                 │    │                 │
│ • search_kb()   │───▶│ • search_kb()   │───▶│ • Pinecone DB   │
│ • get_kb()      │    │ • get_kb()      │    │ • OpenAI Embed  │
│ • handle user   │    │ • initialize()  │    │ • Telecom Data  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Features

### 1. **Comprehensive Telecom Knowledge**
- **Billing & Payment**: Bill structure, payment methods, data usage
- **Network & Coverage**: 5G information, signal troubleshooting
- **Account Management**: Online portal, family plans
- **Device Support**: Troubleshooting, SIM management
- **Plan Features**: Plan details, upgrades, changes
- **Security & Privacy**: Account security, data protection

### 2. **Semantic Search**
- Uses OpenAI's text-embedding-ada-002 model
- 1536-dimensional embeddings for high accuracy
- Cosine similarity for relevance scoring
- Configurable top-k results

### 3. **Vector Database Storage**
- Pinecone serverless vector database
- Automatic index creation and management
- Batch processing for efficient storage
- Metadata storage for categorization

### 4. **Intelligent Query Routing**
- **General Questions**: Use knowledge base search
- **Account-Specific**: Use existing MCP tools
- **Hybrid Approach**: Combine both when appropriate

## Setup Instructions

### 1. **Environment Variables**
Add these to your `.env` file:
```bash
PINECONE_API_KEY=your_pinecone_api_key
OPENAI_API_KEY=your_openai_api_key
```

### 2. **Install Dependencies**
```bash
pip install pinecone-client openai
```

### 3. **Initialize Knowledge Base**
```bash
cd app
python knowledge_base.py
```

### 4. **Start MCP Server**
```bash
python mcp_server.py
```

### 5. **Test the System**
```bash
python test_knowledge_base.py
```

## Knowledge Base Content

### Billing & Payment
- **Understanding Your Phone Bill**: Components, charges, fees
- **How to Pay Your Bill**: Multiple payment methods
- **Data Usage and Overages**: Usage tracking, prevention

### Network & Coverage
- **Network Coverage Issues**: Signal troubleshooting
- **5G Network Information**: Features, availability, requirements

### Account Management
- **Managing Your Account Online**: Portal features
- **Adding Family Members**: Family plan management

### Device Support
- **Troubleshooting Common Issues**: Performance, battery, connectivity
- **SIM Card Management**: Replacement, security

### Plan Features
- **Understanding Your Plan**: Features, limits, rollover
- **Upgrading or Changing Plans**: Options, process, fees

### Security & Privacy
- **Account Security**: Protection measures, authentication
- **Data Privacy**: Rights, settings, transparency

## API Endpoints

### MCP Server Tools

#### `search_knowledge_base`
```python
@mcp.tool
def search_knowledge_base(query: str, top_k: int = 5) -> Dict[str, Any]:
    """Search the telecom knowledge base for general information."""
```

**Parameters:**
- `query`: Search query string
- `top_k`: Number of results to return (default: 5)

**Returns:**
```json
{
    "success": true,
    "query": "How do I pay my phone bill?",
    "results": [
        {
            "id": "kb_1_abc123",
            "score": 0.95,
            "title": "How to Pay Your Bill",
            "category": "billing",
            "tags": ["payment", "pay", "due date"]
        }
    ],
    "total_results": 1
}
```

#### `get_knowledge_content`
```python
@mcp.tool
def get_knowledge_content(knowledge_id: str) -> Dict[str, Any]:
    """Get the full content of a specific knowledge entry."""
```

**Parameters:**
- `knowledge_id`: ID of the knowledge entry

**Returns:**
```json
{
    "success": true,
    "knowledge_id": "kb_1_abc123",
    "content": "You can pay your phone bill through multiple methods...",
    "retrieved_at": "2024-01-01T12:00:00"
}
```

#### `initialize_knowledge_base`
```python
@mcp.tool
def initialize_knowledge_base() -> Dict[str, Any]:
    """Initialize the knowledge base with telecom knowledge."""
```

**Returns:**
```json
{
    "success": true,
    "message": "Knowledge base initialized successfully",
    "initialized_at": "2024-01-01T12:00:00"
}
```

## Voice Agent Integration

### Knowledge Base Tools

#### `search_knowledge_base`
```python
async def search_knowledge_base(
    self,
    query: Annotated[str, Field(description="Search query for knowledge base")],
    top_k: Annotated[int, Field(description="Number of top results to return")] = 5,
    context: RunContext_T
) -> str:
    """Search the telecom knowledge base for general information"""
```

#### `get_knowledge_content`
```python
async def get_knowledge_content(
    self,
    knowledge_id: Annotated[str, Field(description="Knowledge base entry ID")],
    context: RunContext_T
) -> str:
    """Get the full content of a specific knowledge base entry"""
```

### Agent Instructions
The agent now includes knowledge base integration guidelines:

```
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
```

## Usage Examples

### General Questions (Knowledge Base)
**Customer**: "How do I pay my phone bill?"
**Agent Response**:
1. Use `search_knowledge_base("How do I pay my phone bill?")`
2. Retrieve content with `get_knowledge_content()`
3. Provide detailed payment information
4. Offer to help with specific account issues

### Account-Specific Questions (MCP Tools)
**Customer**: "What's my current bill amount?"
**Agent Response**:
1. Authenticate customer
2. Use `get_billing_summary()` for account-specific data
3. Provide personalized billing information

### Hybrid Questions
**Customer**: "How do I pay my bill and what's my current balance?"
**Agent Response**:
1. Use knowledge base for payment methods
2. Use MCP tools for account-specific balance
3. Combine both responses

## Testing

### Run Knowledge Base Tests
```bash
python test_knowledge_base.py
```

### Test Categories
- Knowledge base creation
- Embedding generation
- Pinecone integration
- Knowledge search
- MCP integration

### Sample Test Queries
- "How do I pay my phone bill?"
- "What is 5G network?"
- "How to troubleshoot slow phone?"
- "How to add family members to plan?"
- "What are data overages?"

## Configuration

### Pinecone Settings
```python
index_name = "telecom-knowledge-base"
dimension = 1536  # OpenAI ada-002 embedding dimension
metric = "cosine"
cloud = "aws"
region = "us-east-1"
```

### OpenAI Settings
```python
model = "text-embedding-ada-002"
temperature = 0.3
```

### Search Parameters
```python
top_k = 5  # Default number of results
similarity_threshold = 0.7  # Minimum relevance score
```

## Monitoring and Analytics

### Logging
- Knowledge base initialization
- Search queries and results
- Embedding generation
- Pinecone operations

### Metrics
- Search accuracy
- Response relevance
- Knowledge base coverage
- Query patterns

### Performance
- Embedding generation time
- Search response time
- Pinecone latency
- Memory usage

## Troubleshooting

### Common Issues

#### Pinecone Connection Error
```
Error: Failed to initialize Pinecone index
```
**Solution**: Check PINECONE_API_KEY environment variable

#### OpenAI API Error
```
Error: Failed to generate embedding
```
**Solution**: Check OPENAI_API_KEY and API quota

#### Index Not Found
```
Error: Index 'telecom-knowledge-base' not found
```
**Solution**: Run `initialize_knowledge_base()` to create index

#### Search Returns No Results
**Possible Causes**:
- Index not populated
- Query too specific
- Embedding generation failed

**Solutions**:
- Check index status
- Try broader queries
- Verify OpenAI API access

### Debug Mode
Enable debug logging:
```python
import logging
logging.getLogger("knowledge_base").setLevel(logging.DEBUG)
```

## Future Enhancements

### Planned Features
1. **Dynamic Knowledge Updates**: Real-time knowledge base updates
2. **Multi-language Support**: Support for multiple languages
3. **Context-Aware Search**: Consider conversation context
4. **Knowledge Feedback**: Learn from user interactions
5. **Custom Knowledge**: Allow custom knowledge base entries

### Performance Optimizations
1. **Caching**: Cache frequently accessed embeddings
2. **Batch Processing**: Optimize bulk operations
3. **Index Optimization**: Tune Pinecone index settings
4. **Query Optimization**: Improve search algorithms

### Integration Enhancements
1. **External Knowledge Sources**: Integrate with external APIs
2. **Document Processing**: Auto-generate knowledge from documents
3. **Voice-to-Text**: Direct voice query processing
4. **Analytics Dashboard**: Knowledge base usage analytics

## Security Considerations

### Data Protection
- All knowledge content is encrypted in transit
- Pinecone provides enterprise-grade security
- No sensitive customer data in knowledge base

### Access Control
- API key management
- Rate limiting
- Audit logging

### Privacy Compliance
- GDPR compliance for data handling
- Data retention policies
- User consent management

## Support

### Documentation
- This README
- Code comments
- API documentation

### Testing
- Automated test suite
- Manual testing procedures
- Performance benchmarks

### Monitoring
- Health checks
- Error tracking
- Performance metrics

For additional support, refer to the main project documentation or contact the development team.

