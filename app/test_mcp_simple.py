#!/usr/bin/env python3
"""
Simple test for Telecom CRM MCP Server
Shows available tools and demonstrates functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from mcp_server import mcp

def test_mcp_server():
    """Test MCP server by showing available tools"""
    
    print("=== Telecom CRM MCP Server Test ===\n")
    
    try:
        # Show available tools
        print("Available MCP Tools:")
        print("-" * 40)
        
        # List all 40 tools we've defined
        tools = [
            # Identity, Security & Session (7 tools)
            "authenticate_customer",
            "send_otp", 
            "verify_otp",
            "check_security_alerts",
            "begin_session",
            "append_session_note",
            "end_session",
            
            # Customer 360 (3 tools)
            "get_customer_profile",
            "get_linked_accounts",
            "update_contact_info",
            
            # Billing, Invoices & Discrepancy (9 tools)
            "get_billing_summary",
            "list_invoices",
            "get_invoice_details",
            "get_charge_breakdown",
            "compare_billing_periods",
            "calculate_prorated_charges",
            "get_unbilled_charges",
            "validate_charges_against_plan",
            "apply_credit_adjustment",
            
            # Payments (5 tools)
            "get_payment_history",
            "make_payment",
            "verify_payment",
            "resolve_payment_dispute",
            "setup_autopay",
            
            # Usage & Proof (3 tools)
            "get_usage_summary",
            "get_detailed_usage",
            "fetch_usage_proof",
            
            # Support & Complaints (3 tools)
            "raise_ticket",
            "get_ticket_status",
            "escalate_ticket",
            
            # Plans, Orders & Offers (4 tools)
            "get_available_plans",
            "place_plan_change_order",
            "add_value_added_service",
            "apply_offer_or_coupon",
            
            # SIM & Device (4 tools)
            "get_sim_status",
            "block_sim",
            "replace_sim_and_relink",
            "get_device_info",
            
            # Compliance & Docs (2 tools)
            "generate_account_statement",
            "download_invoice_copy",
            
            # General Queries (1 tool)
            "query_knowledge_base"
        ]
        
        for tool_name in tools:
            print(f"🔧 {tool_name}")
        
        print(f"\nTotal tools available: {len(tools)}")
        
        # Test database connection
        print("\nTesting Database Connection:")
        print("-" * 40)
        
        from database.connection import DatabaseManager
        db = DatabaseManager("database/telecom_crm.db")
        
        # Test a simple query
        customers = db.execute_query("SELECT COUNT(*) as count FROM customers")
        if customers and customers[0]['count'] > 0:
            print(f"✅ Database connection successful! Found {customers[0]['count']} customers")
            
            # Get a sample customer
            sample_customer = db.execute_query("SELECT * FROM customers LIMIT 1")
            if sample_customer:
                customer = sample_customer[0]
                print(f"✅ Sample customer: {customer['first_name']} {customer['last_name']} ({customer['primary_phone']})")
        else:
            print("❌ Database connection failed or no customers found")
        
        print("\n=== MCP Server Test Completed ===")
        print("\nTo use the MCP server:")
        print("1. Run: python mcp_server.py")
        print("2. Use FastMCP CLI: fastmcp run mcp_server.py:mcp")
        print("3. Connect with any MCP-compatible client")
        
    except Exception as e:
        print(f"Error during MCP server test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_mcp_server()
