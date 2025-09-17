#!/bin/bash

# Telecom Voice Agent - Diagram Conversion Script
# This script provides multiple ways to convert Mermaid diagrams to images

echo "🎨 Telecom Voice Agent - Diagram Conversion Tools"
echo "=================================================="

# Check if Python script exists
if [ -f "convert_diagrams.py" ]; then
    echo ""
    echo "🚀 Method 1: Automated Python Script (Recommended)"
    echo "   Run: python3 convert_diagrams.py"
    echo "   This will:"
    echo "   - Extract all diagrams from ARCHITECTURE_DIAGRAM.md"
    echo "   - Convert to PNG and SVG formats"
    echo "   - Create an interactive HTML viewer"
    echo ""
fi

echo "🌐 Method 2: Online Mermaid Live Editor"
echo "   Visit: https://mermaid.live/"
echo "   Copy any diagram code from ARCHITECTURE_DIAGRAM.md"
echo "   Paste into the editor and download as PNG/SVG/PDF"
echo ""

echo "📱 Method 3: VS Code Extension"
echo "   Install: 'Mermaid Preview' extension"
echo "   Open ARCHITECTURE_DIAGRAM.md"
echo "   Right-click → 'Open Preview'"
echo ""

echo "🖥️ Method 4: Command Line (if mermaid-cli installed)"
echo "   Install: npm install -g @mermaid-js/mermaid-cli"
echo "   Usage: mmdc -i input.mmd -o output.png"
echo ""

echo "📄 Method 5: GitHub/GitLab"
echo "   Push to GitHub/GitLab repository"
echo "   Mermaid diagrams render automatically in markdown"
echo ""

echo "🔧 Quick Commands:"
echo ""

# Check if mermaid-cli is installed
if command -v mmdc &> /dev/null; then
    echo "✅ mermaid-cli is installed"
    echo "   Quick convert: mmdc -i diagram.mmd -o diagram.png"
else
    echo "❌ mermaid-cli not installed"
    echo "   Install with: npm install -g @mermaid-js/mermaid-cli"
fi

echo ""
echo "📋 Available Diagrams in ARCHITECTURE_DIAGRAM.md:"
echo "   1. System Architecture Overview"
echo "   2. Complete Data Flow Diagram"
echo "   3. Voice Agent Core Architecture"
echo "   4. MCP Server Architecture"
echo "   5. PII Redaction Architecture"
echo "   6. Database Architecture"
echo "   7. Detailed Conversation Flow"
echo "   8. Security Architecture"
echo "   9. Performance & Scalability Architecture"
echo "   10. Deployment Architecture"
echo ""

echo "💡 Tips:"
echo "   - PNG format is best for presentations"
echo "   - SVG format is best for web and scaling"
echo "   - Use the HTML viewer for interactive exploration"
echo ""

# Offer to run the Python script
if [ -f "convert_diagrams.py" ]; then
    read -p "🤔 Would you like to run the automated conversion now? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "🚀 Running automated conversion..."
        python3 convert_diagrams.py
    fi
fi

