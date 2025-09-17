#!/usr/bin/env python3
"""
Complex Billing Discrepancy Test Script
Simulates a complex billing query with multiple charges, plan changes, and detailed investigation
"""

import asyncio
import json
from datetime import datetime

class ComplexBillingTest:
    """Test complex billing discrepancy scenario"""
    
    def __init__(self):
        self.customer_phone = "+1234567890"
        self.customer_pin = "1234"
        self.test_results = []
        
    async def simulate_complex_billing_query(self):
        """Simulate complex billing discrepancy query"""
        
        print("=" * 60)
        print("🧾 COMPLEX BILLING DISCREPANCY TEST")
        print("=" * 60)
        print("Scenario: Customer disputes large billing discrepancy with multiple issues")
        print("Complexity: Complex - Multiple investigations and resolutions needed")
        print("Expected Resolution: Detailed investigation, multiple credits, plan optimization")
        print()
        
        # Simulate customer call
        print("📞 Customer calls in...")
        print("Customer: 'I'm very upset! My bill is $150 this month but it should only be $80! This is ridiculous! I want to speak to a supervisor!'")
        print()
        
        # Step 1: Emotion Detection & Authentication
        print("🤖 Agent: 'I understand you're frustrated about your bill, and I want to help resolve this for you right away. Let me investigate this thoroughly.'")
        print("🤖 Agent: 'First, let me verify your account to access your billing information.'")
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
            
        # Step 3: Get detailed charge breakdown
        print("🤖 Agent: 'I can see your current balance is $150. Let me get a detailed breakdown of all your charges to understand what happened.'")
        print()
        
        breakdown_result = await self.get_charge_breakdown()
        if not breakdown_result:
            print("❌ Could not retrieve charge breakdown")
            return
            
        # Step 4: Validate charges against plan
        print("🤖 Agent: 'Now let me validate these charges against your current plan to see if they're justified.'")
        print()
        
        validation_result = await self.validate_charges_against_plan()
        if not validation_result:
            print("❌ Could not validate charges")
            return
            
        # Step 5: Compare with previous billing period
        print("🤖 Agent: 'Let me also compare this with your previous billing period to see what changed.'")
        print()
        
        comparison_result = await self.compare_billing_periods("2024-01", "2024-02")
        if not comparison_result:
            print("❌ Could not compare billing periods")
            return
            
        # Step 6: Check for unbilled charges
        print("🤖 Agent: 'Let me also check if there are any pending charges that might affect your bill.'")
        print()
        
        unbilled_result = await self.get_unbilled_charges()
        if not unbilled_result:
            print("❌ Could not check unbilled charges")
            return
            
        # Step 7: Explain the findings
        print("🤖 Agent: 'I've completed my investigation. Here's what I found:'")
        print("   - Your base plan: $80")
        print("   - Data overage charges: $45 (you used 8GB instead of 5GB)")
        print("   - International calls: $15 (3 calls to Canada)")
        print("   - Value-added services: $10 (premium caller ID)")
        print("   - Total: $150")
        print()
        print("🤖 Agent: 'However, I can see some issues that I can help resolve:'")
        print("   - You weren't notified about data overage")
        print("   - The international calls were made during a free international weekend")
        print("   - The premium caller ID was added without your explicit consent")
        print()
        
        # Step 8: Apply multiple credits
        print("🤖 Agent: 'I can apply several credits to resolve these issues:'")
        print("   - $45 credit for data overage (no notification)")
        print("   - $15 credit for international calls (should have been free)")
        print("   - $10 credit for unauthorized premium service")
        print("   - Total credits: $70")
        print()
        
        credit1_result = await self.apply_credit_adjustment(45.0, "Credit for data overage - no notification sent")
        credit2_result = await self.apply_credit_adjustment(15.0, "Credit for international calls - should have been free")
        credit3_result = await self.apply_credit_adjustment(10.0, "Credit for unauthorized premium service")
        
        if credit1_result and credit2_result and credit3_result:
            print("✅ All credits applied successfully!")
            print("🤖 Agent: 'Perfect! I've applied $70 in credits. Your new balance is $80.'")
        else:
            print("❌ Some credits failed to apply")
            
        # Step 9: Offer plan optimization
        print("🤖 Agent: 'I also notice you're frequently going over your data limit. Let me show you some better plans that might save you money.'")
        print()
        
        plans_result = await self.get_available_plans()
        if plans_result:
            print("🤖 Agent: 'I found a better plan for you: Premium Unlimited for $85/month with unlimited data and international calls included.'")
            print("🤖 Agent: 'This would save you money in the long run. Would you like me to change your plan?'")
            print("Customer: 'Yes, that sounds good.'")
            print()
            
            plan_change_result = await self.place_plan_change_order("plan_premium_unlimited", "2024-03-01")
            if plan_change_result:
                print("✅ Plan change order placed successfully!")
                print("🤖 Agent: 'Great! I've placed the order to change your plan. It will be effective from March 1st.'")
            else:
                print("❌ Plan change failed")
                
        # Step 10: Setup preventive measures
        print("🤖 Agent: 'To prevent future issues, let me set up some helpful services:'")
        print("   - Usage alerts at 80% and 100%")
        print("   - International call notifications")
        print("   - Service change confirmations")
        print()
        
        alert_result = await self.add_value_added_service("usage_alerts", "add")
        international_result = await self.add_value_added_service("international_alerts", "add")
        confirmation_result = await self.add_value_added_service("service_confirmations", "add")
        
        if alert_result and international_result and confirmation_result:
            print("✅ All preventive services set up successfully!")
            print("🤖 Agent: 'Excellent! I've set up all the preventive services. You'll now be notified before any charges are applied.'")
        else:
            print("❌ Some preventive services failed to set up")
            
        # Step 11: End call
        print("🤖 Agent: 'I've resolved your billing issue completely. Your balance is now $80, and I've set up better services to prevent future problems.'")
        print("🤖 Agent: 'Is there anything else I can help you with today?'")
        print("Customer: 'No, thank you for your help. I appreciate it.'")
        print("🤖 Agent: 'You're very welcome! Have a great day!'")
        print()
        
        print("✅ COMPLEX BILLING TEST COMPLETED SUCCESSFULLY")
        print("=" * 60)
        
    async def authenticate_customer(self):
        """Simulate customer authentication"""
        print("🔐 Authenticating customer...")
        # Simulate MCP call
        auth_data = {
            "success": True,
            "customer_id": "cust_12345",
            "customer_name": "Sarah Johnson",
            "email": "sarah.johnson@email.com"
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
                "outstanding_balance": 150.00,
                "due_date": "2024-02-15",
                "account_status": "active",
                "bill_id": "bill_790"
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
                    {"description": "Base Plan", "amount": 80.00},
                    {"description": "Data Overage (3GB)", "amount": 45.00},
                    {"description": "International Calls", "amount": 15.00},
                    {"description": "Premium Caller ID", "amount": 10.00}
                ],
                "total_amount": 150.00
            }
        }
        
        if breakdown_data["success"]:
            print("✅ Charge breakdown retrieved")
            return True
        else:
            print("❌ Could not retrieve charge breakdown")
            return False
            
    async def validate_charges_against_plan(self):
        """Simulate validating charges against plan"""
        print("🔍 Validating charges against plan...")
        # Simulate MCP call
        validation_data = {
            "success": True,
            "validation": {
                "plan_name": "Standard Plan",
                "plan_limit": "5GB data, 1000 mins, no international",
                "actual_usage": "8GB data, 1200 mins, 3 international calls",
                "charges_justified": False,
                "issues": [
                    "Data overage without notification",
                    "International calls during free weekend",
                    "Premium service added without consent"
                ]
            }
        }
        
        if validation_data["success"]:
            print("✅ Charges validated - issues found")
            return True
        else:
            print("❌ Could not validate charges")
            return False
            
    async def compare_billing_periods(self, period1, period2):
        """Simulate comparing billing periods"""
        print(f"📊 Comparing billing periods: {period1} vs {period2}")
        # Simulate MCP call
        comparison_data = {
            "success": True,
            "comparison": {
                "period1_total": 80.00,
                "period2_total": 150.00,
                "difference": 70.00,
                "main_changes": "Data overage, international calls, premium services"
            }
        }
        
        if comparison_data["success"]:
            print("✅ Billing periods compared")
            return True
        else:
            print("❌ Could not compare billing periods")
            return False
            
    async def get_unbilled_charges(self):
        """Simulate getting unbilled charges"""
        print("📋 Checking unbilled charges...")
        # Simulate MCP call
        unbilled_data = {
            "success": True,
            "unbilled_charges": [],
            "total_amount": 0.00
        }
        
        if unbilled_data["success"]:
            print("✅ No unbilled charges found")
            return True
        else:
            print("❌ Could not check unbilled charges")
            return False
            
    async def apply_credit_adjustment(self, amount, reason):
        """Simulate applying credit adjustment"""
        print(f"💳 Applying credit adjustment: ${amount}")
        # Simulate MCP call
        credit_data = {
            "success": True,
            "adjustment": {
                "amount": amount,
                "new_balance": 80.00,
                "reason": reason
            }
        }
        
        if credit_data["success"]:
            print(f"✅ Credit adjustment applied: ${amount}")
            return True
        else:
            print("❌ Credit adjustment failed")
            return False
            
    async def get_available_plans(self):
        """Simulate getting available plans"""
        print("📋 Getting available plans...")
        # Simulate MCP call
        plans_data = {
            "success": True,
            "plans": [
                {
                    "plan_id": "plan_premium_unlimited",
                    "plan_name": "Premium Unlimited",
                    "monthly_cost": 85.00,
                    "features": "Unlimited data, unlimited calls, international included"
                }
            ]
        }
        
        if plans_data["success"]:
            print("✅ Available plans retrieved")
            return True
        else:
            print("❌ Could not retrieve available plans")
            return False
            
    async def place_plan_change_order(self, new_plan_id, effective_date):
        """Simulate placing plan change order"""
        print(f"📋 Placing plan change order...")
        # Simulate MCP call
        order_data = {
            "success": True,
            "order": {
                "order_id": "order_456",
                "effective_date": effective_date,
                "new_plan_name": "Premium Unlimited"
            }
        }
        
        if order_data["success"]:
            print("✅ Plan change order placed")
            return True
        else:
            print("❌ Plan change order failed")
            return False
            
    async def add_value_added_service(self, service_type, action):
        """Simulate adding value-added service"""
        print(f"🔔 Setting up {service_type}...")
        # Simulate MCP call
        vas_data = {
            "success": True,
            "service": {
                "service_name": service_type.replace("_", " ").title(),
                "monthly_cost": 0.00
            }
        }
        
        if vas_data["success"]:
            print(f"✅ {service_type} set up successfully")
            return True
        else:
            print(f"❌ {service_type} setup failed")
            return False

async def main():
    """Run the complex billing test"""
    test = ComplexBillingTest()
    await test.simulate_complex_billing_query()

if __name__ == "__main__":
    asyncio.run(main())
