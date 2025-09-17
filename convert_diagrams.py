#!/usr/bin/env python3
"""
Script to convert Mermaid diagrams from ARCHITECTURE_DIAGRAM.md to images
"""

import re
import os
import subprocess
import requests
import json
from pathlib import Path

def extract_mermaid_diagrams(markdown_file):
    """Extract all Mermaid diagrams from markdown file"""
    with open(markdown_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find all mermaid code blocks
    pattern = r'```mermaid\s*\n(.*?)\n```'
    diagrams = re.findall(pattern, content, re.DOTALL)
    
    # Also find diagram titles
    title_pattern = r'##\s*(.*?)\s*\n\s*```mermaid'
    titles = re.findall(title_pattern, content, re.DOTALL)
    
    return list(zip(titles, diagrams))

def convert_via_mermaid_live_api(diagram_code, output_file, format='png'):
    """Convert diagram using Mermaid Live API"""
    url = "https://mermaid.ink/img/"
    
    # Encode the diagram
    import base64
    import zlib
    import urllib.parse
    
    # Compress and encode the diagram
    compressed = zlib.compress(diagram_code.encode('utf-8'))
    encoded = base64.urlsafe_b64encode(compressed).decode('ascii')
    
    # Create the URL
    mermaid_url = f"{url}{encoded}.{format}"
    
    print(f"Generated URL: {mermaid_url}")
    print(f"Download diagram to: {output_file}")
    
    # Download the image
    try:
        response = requests.get(mermaid_url)
        response.raise_for_status()
        
        with open(output_file, 'wb') as f:
            f.write(response.content)
        print(f"✅ Successfully saved: {output_file}")
        return True
    except Exception as e:
        print(f"❌ Error downloading: {e}")
        return False

def convert_via_local_mermaid(diagram_code, output_file, format='png'):
    """Convert diagram using local mermaid-cli (if installed)"""
    try:
        # Check if mmdc is available
        result = subprocess.run(['mmdc', '--version'], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ mermaid-cli not found. Install with: npm install -g @mermaid-js/mermaid-cli")
            return False
        
        # Create temporary input file
        temp_input = f"temp_diagram_{hash(diagram_code)}.mmd"
        with open(temp_input, 'w') as f:
            f.write(diagram_code)
        
        # Convert using mmdc
        cmd = [
            'mmdc',
            '-i', temp_input,
            '-o', output_file,
            '-f', format
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        # Clean up temp file
        os.remove(temp_input)
        
        if result.returncode == 0:
            print(f"✅ Successfully created: {output_file}")
            return True
        else:
            print(f"❌ Error: {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("❌ mermaid-cli not installed")
        return False

def create_html_viewer(diagrams, output_dir):
    """Create an HTML file to view all diagrams"""
    html_content = """
<!DOCTYPE html>
<html>
<head>
    <title>Telecom Voice Agent - Architecture Diagrams</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .diagram { margin: 30px 0; border: 1px solid #ddd; padding: 20px; }
        .diagram h2 { color: #333; border-bottom: 2px solid #007acc; padding-bottom: 10px; }
        .diagram img { max-width: 100%; height: auto; border: 1px solid #eee; }
        .nav { position: fixed; top: 20px; right: 20px; background: #f5f5f5; padding: 10px; border-radius: 5px; }
        .nav a { display: block; margin: 5px 0; color: #007acc; text-decoration: none; }
        .nav a:hover { text-decoration: underline; }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
</head>
<body>
    <h1>Telecom Voice Agent - Architecture Diagrams</h1>
    
    <div class="nav">
        <h3>Navigation</h3>
"""
    
    # Add navigation links
    for i, (title, _) in enumerate(diagrams):
        safe_title = re.sub(r'[^a-zA-Z0-9\s-]', '', title).replace(' ', '-').lower()
        html_content += f'        <a href="#diagram-{i}">{title}</a>\n'
    
    html_content += "    </div>\n\n"
    
    # Add diagrams
    for i, (title, diagram_code) in enumerate(diagrams):
        safe_title = re.sub(r'[^a-zA-Z0-9\s-]', '', title).replace(' ', '-').lower()
        html_content += f"""
    <div class="diagram" id="diagram-{i}">
        <h2>{title}</h2>
        <div class="mermaid">
{diagram_code}
        </div>
    </div>
"""
    
    html_content += """
    <script>
        mermaid.initialize({ startOnLoad: true });
    </script>
</body>
</html>
"""
    
    html_file = os.path.join(output_dir, "architecture_diagrams.html")
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ Created HTML viewer: {html_file}")
    return html_file

def main():
    """Main function to convert diagrams"""
    markdown_file = "ARCHITECTURE_DIAGRAM.md"
    output_dir = "diagrams"
    
    # Create output directory
    Path(output_dir).mkdir(exist_ok=True)
    
    # Extract diagrams
    print("📖 Extracting Mermaid diagrams from markdown file...")
    diagrams = extract_mermaid_diagrams(markdown_file)
    
    if not diagrams:
        print("❌ No Mermaid diagrams found in the markdown file")
        return
    
    print(f"✅ Found {len(diagrams)} diagrams")
    
    # Create HTML viewer
    print("\n🌐 Creating HTML viewer...")
    html_file = create_html_viewer(diagrams, output_dir)
    
    # Convert each diagram
    print("\n🖼️ Converting diagrams to images...")
    
    for i, (title, diagram_code) in enumerate(diagrams):
        print(f"\n📊 Processing: {title}")
        
        # Clean filename
        safe_title = re.sub(r'[^a-zA-Z0-9\s-]', '', title).replace(' ', '_').lower()
        
        # Try local mermaid-cli first, then online API
        png_file = os.path.join(output_dir, f"{safe_title}.png")
        svg_file = os.path.join(output_dir, f"{safe_title}.svg")
        
        # Convert to PNG
        if not convert_via_local_mermaid(diagram_code, png_file, 'png'):
            print("🔄 Trying online API...")
            convert_via_mermaid_live_api(diagram_code, png_file, 'png')
        
        # Convert to SVG
        if not convert_via_local_mermaid(diagram_code, svg_file, 'svg'):
            convert_via_mermaid_live_api(diagram_code, svg_file, 'svg')
    
    print(f"\n🎉 Conversion complete! Check the '{output_dir}' directory for images.")
    print(f"📄 Open '{html_file}' in your browser to view all diagrams interactively.")

if __name__ == "__main__":
    main()

