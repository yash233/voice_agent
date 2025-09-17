#!/usr/bin/env python3
"""
Test script for Telecom CRM database
Demonstrates database functionality and queries
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connection import get_db_manager

def test_database_queries():
    """Test various database queries"""
    db = get_db_manager()
    
    print("=== Telecom CRM Database Test ===\n")
    
    # Test 1: Get all customers
    print("1. All Customers:")
    customers = db.execute_query("SELECT customer_id, first_name, last_name, primary_email, status FROM customers")
    for customer in customers:
        print(f"   - {customer['first_name']} {customer['last_name']} ({customer['primary_email']}) - {customer['status']}")
    
    print()
    
    # Test 2: Get customer with accounts and services
    print("2. Customer Details with Accounts and Services:")
    customer_details = db.get_customer_by_id(customers[0]['customer_id'])
    if customer_details:
        print(f"   Customer: {customer_details['first_name']} {customer_details['last_name']}")
        print(f"   Accounts: {customer_details['account_count']}")
        print(f"   Services: {customer_details['service_count']}")
    
    print()
    
    # Test 3: Get customer accounts
    print("3. Customer Accounts:")
    accounts = db.get_customer_accounts(customers[0]['customer_id'])
    for account in accounts:
        print(f"   - {account['account_type']} ({account['brand']}) - {account['status']}")
        print(f"     Services: {account['service_count']}, Active: {account['active_services']}")
    
    print()
    
    # Test 4: Get customer services
    print("4. Customer Services:")
    services = db.get_customer_services(customers[0]['customer_id'])
    for service in services:
        print(f"   - {service['service_type']}: {service['service_number']} ({service['status']})")
    
    print()
    
    # Test 5: Get support tickets
    print("5. Active Support Tickets:")
    tickets = db.get_active_support_tickets(5)
    for ticket in tickets:
        print(f"   - {ticket['subject']} ({ticket['priority']} priority)")
        print(f"     Customer: {ticket['first_name']} {ticket['last_name']}")
        print(f"     Status: {ticket['status']}, Channel: {ticket['channel']}")
    
    print()
    
    # Test 6: Get AI session analytics
    print("6. AI Session Analytics (Last 30 days):")
    analytics = db.get_ai_session_analytics(30)
    if analytics:
        print(f"   Total Sessions: {analytics['total_sessions']}")
        print(f"   Resolved: {analytics['resolved_sessions']}")
        print(f"   Escalated: {analytics['escalated_sessions']}")
        print(f"   Abandoned: {analytics['abandoned_sessions']}")
        print(f"   Call Sessions: {analytics['call_sessions']}")
        print(f"   Chat Sessions: {analytics['chat_sessions']}")
    
    print()
    
    # Test 7: Search customers
    print("7. Customer Search (searching for 'john'):")
    search_results = db.search_customers("john", 5)
    for customer in search_results:
        print(f"   - {customer['first_name']} {customer['last_name']} ({customer['primary_email']})")
    
    print()
    
    # Test 8: Get network status
    print("8. Network Status:")
    network_nodes = db.get_network_status()
    for node in network_nodes:
        print(f"   - {node['location']} ({node['type']}) - {node['status']}")
        if node['active_outages']:
            print(f"     Active Outages: {node['active_outages']}")
    
    print()
    
    # Test 9: Get billing summary
    if accounts:
        print("9. Billing Summary for First Account:")
        billing_summary = db.get_billing_summary(accounts[0]['account_id'])
        if billing_summary:
            print(f"   Account Type: {billing_summary['account_type']}")
            print(f"   Total Bills: {billing_summary['total_bills']}")
            print(f"   Open Bills: {billing_summary['open_bills']}")
            print(f"   Overdue Bills: {billing_summary['overdue_bills']}")
            print(f"   Open Amount: ${billing_summary['open_amount'] or 0:.2f}")
            print(f"   Overdue Amount: ${billing_summary['overdue_amount'] or 0:.2f}")
    
    print()
    
    # Test 10: Get plans
    print("10. Available Plans:")
    plans = db.execute_query("SELECT plan_code, plan_name, type, monthly_cost, data_limit_gb, voice_minutes FROM plans")
    for plan in plans:
        print(f"   - {plan['plan_code']}: {plan['plan_name']} ({plan['type']})")
        print(f"     Cost: ${plan['monthly_cost']}, Data: {plan['data_limit_gb']}GB, Voice: {plan['voice_minutes']}min")
    
    print("\n=== Database Test Completed Successfully! ===")

def test_customer_operations():
    """Test customer creation and update operations"""
    db = get_db_manager()
    
    print("\n=== Testing Customer Operations ===\n")
    
    # Test creating a new customer
    new_customer_data = {
        'first_name': 'Test',
        'last_name': 'Customer',
        'dob': '1995-01-01',
        'primary_email': 'test.customer@example.com',
        'primary_phone': '+1234567899',
        'status': 'active'
    }
    
    customer_id = db.create_customer(new_customer_data)
    print(f"Created new customer with ID: {customer_id}")
    
    # Verify customer was created
    customer = db.get_customer_by_id(customer_id)
    if customer:
        print(f"Retrieved customer: {customer['first_name']} {customer['last_name']}")
    
    # Test updating customer
    update_data = {
        'first_name': 'Updated',
        'last_name': 'Customer',
        'dob': '1995-01-01',
        'primary_email': 'updated.customer@example.com',
        'primary_phone': '+1234567899',
        'status': 'active'
    }
    
    success = db.update_customer(customer_id, update_data)
    if success:
        print("Customer updated successfully")
        
        # Verify update
        updated_customer = db.get_customer_by_id(customer_id)
        if updated_customer:
            print(f"Updated customer: {updated_customer['first_name']} {updated_customer['last_name']}")
    
    print("Customer operations test completed!")

if __name__ == "__main__":
    try:
        test_database_queries()
        test_customer_operations()
    except Exception as e:
        print(f"Error during database test: {e}")
        import traceback
        traceback.print_exc()
