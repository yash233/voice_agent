#!/usr/bin/env python3
"""
Basic Billing Discrepancy Test Script
Simulates a simple billing query where customer notices a small discrepancy
"""

import asyncio
import json
from datetime import datetime

class BasicBillingTest:
    """Test basic billing discrepancy scenario"""
    
    def __init__(self):
        self.customer_phone = "+1234567890"
        self.customer_pin = "1234"
        self.test_results = []
        
    async def simulate_basic_billing_query(self):
        """Simulate basic billing discrepancy query"""
        
        print("=" * 60)
        print("🧾 BASIC BILLING DISCREPANCY TEST")
        print("=" * 60)
        print("Scenario: Customer notices small billing discrepancy")
        print("Complexity: Basic - Simple explanation needed")
        print("Expected Resolution: Quick clarification and resolution")
        print()
        
        # Simulate customer call
        print("📞 Customer calls in...")
        print("Customer: 'Hi, I noticed my bill is $52 this month but it should be $50. Can you help me understand why?'")
        print()
        
        # Step 1: Authentication
        print("🤖 Agent: 'I'd be happy to help you with your billing question. First, let me verify your account.'")
        print(f"🤖 Agent: 'Please provide your phone number: {self.customer_phone}'")
        print(f"🤖 Agent: 'And your PIN: {self.customer_pin}'")
        print()
        
        auth_result = await self.authenticate_customer()
        if not auth_result:
            print("❌ Authentication failed - test cannot continue")
            return
            
        # Step 2: Get billing summary
        print("🤖 Agent: 'Thank you for verifying your account. Let me check your current billing information.'")
        print()
        
        billing_result = await self.get_billing_summary()
        if not billing_result:
            print("❌ Could not retrieve billing information")
            return
            
        # Step 3: Get charge breakdown
        print("🤖 Agent: 'I can see your current balance is $52. Let me get a detailed breakdown of your charges.'")
        print()
        
        breakdown_result = await self.get_charge_breakdown()
        if not breakdown_result:
            print("❌ Could not retrieve charge breakdown")
            return
            
        # Step 4: Explain the charges
        print("🤖 Agent: 'I found the reason for the $2 difference. Here's what happened:'")
        print("   - Your base plan: $50")
        print("   - Additional data usage: $2 (you used 5.2GB instead of 5GB)")
        print("   - Total: $52")
        print()
        
        # Step 5: Offer resolution
        print("🤖 Agent: 'Since this is your first time going over your data limit, I can apply a one-time credit of $2 to your account.'")
        print()
        
        credit_result = await self.apply_credit_adjustment(2.0, "One-time courtesy credit for first-time data overage")
        if credit_result:
            print("✅ Credit applied successfully!")
            print("🤖 Agent: 'Perfect! I've applied a $2 credit to your account. Your new balance is $50.'")
        else:
            print("❌ Credit application failed")
            
        # Step 6: Proactive solution
        print("🤖 Agent: 'To prevent this in the future, I can set up usage alerts for you. Would you like me to do that?'")
        print("Customer: 'Yes, that would be helpful.'")
        print()
        
        alert_result = await self.add_value_added_service("usage_alerts", "add")
        if alert_result:
            print("✅ Usage alerts set up successfully!")
            print("🤖 Agent: 'Great! I've set up usage alerts. You'll now receive notifications when you reach 80% and 100% of your data limit.'")
        else:
            print("❌ Usage alerts setup failed")
            
        # Step 7: End call
        print("🤖 Agent: 'Is there anything else I can help you with today?'")
        print("Customer: 'No, that's all. Thank you!'")
        print("🤖 Agent: 'You're welcome! Have a great day!'")
        print()
        
        print("✅ BASIC BILLING TEST COMPLETED SUCCESSFULLY")
        print("=" * 60)
        
    async def authenticate_customer(self):
        """Simulate customer authentication"""
        print("🔐 Authenticating customer...")
        # Simulate MCP call
        auth_data = {
            "success": True,
            "customer_id": "cust_12345",
            "customer_name": "John Smith",
            "email": "john.smith@email.com"
        }
        
        if auth_data["success"]:
            print(f"✅ Customer authenticated: {auth_data['customer_name']}")
            return True
        else:
            print("❌ Authentication failed")
            return False
            
    async def get_billing_summary(self):
        """Simulate getting billing summary"""
        print("💰 Getting billing summary...")
        # Simulate MCP call
        billing_data = {
            "success": True,
            "billing_summary": {
                "outstanding_balance": 52.00,
                "due_date": "2024-01-15",
                "account_status": "active",
                "bill_id": "bill_789"
            }
        }
        
        if billing_data["success"]:
            print(f"✅ Billing summary retrieved: ${billing_data['billing_summary']['outstanding_balance']}")
            return True
        else:
            print("❌ Could not retrieve billing summary")
            return False
            
    async def get_charge_breakdown(self):
        """Simulate getting charge breakdown"""
        print("📋 Getting charge breakdown...")
        # Simulate MCP call
        breakdown_data = {
            "success": True,
            "breakdown": {
                "charges": [
                    {"description": "Base Plan", "amount": 50.00},
                    {"description": "Data Overage (0.2GB)", "amount": 2.00}
                ],
                "total_amount": 52.00
            }
        }
        
        if breakdown_data["success"]:
            print("✅ Charge breakdown retrieved")
            return True
        else:
            print("❌ Could not retrieve charge breakdown")
            return False
            
    async def apply_credit_adjustment(self, amount, reason):
        """Simulate applying credit adjustment"""
        print(f"💳 Applying credit adjustment: ${amount}")
        # Simulate MCP call
        credit_data = {
            "success": True,
            "adjustment": {
                "amount": amount,
                "new_balance": 50.00,
                "reason": reason
            }
        }
        
        if credit_data["success"]:
            print(f"✅ Credit adjustment applied: ${amount}")
            return True
        else:
            print("❌ Credit adjustment failed")
            return False
            
    async def add_value_added_service(self, service_type, action):
        """Simulate adding value-added service"""
        print(f"🔔 Setting up {service_type}...")
        # Simulate MCP call
        vas_data = {
            "success": True,
            "service": {
                "service_name": "Usage Alerts",
                "monthly_cost": 0.00
            }
        }
        
        if vas_data["success"]:
            print("✅ Usage alerts set up successfully")
            return True
        else:
            print("❌ Usage alerts setup failed")
            return False

async def main():
    """Run the basic billing test"""
    test = BasicBillingTest()
    await test.simulate_basic_billing_query()

if __name__ == "__main__":
    asyncio.run(main())
