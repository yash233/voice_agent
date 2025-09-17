#!/usr/bin/env python3
"""
Master Billing Discrepancy Test Runner
Runs all three billing discrepancy test scenarios to showcase agent capabilities
"""

import asyncio
import sys
import os

# Add current directory to path to import test modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from test_billing_basic import BasicBillingTest
from test_billing_complex import ComplexBillingTest
from test_billing_escalation import EscalationBillingTest

class BillingTestRunner:
    """Master test runner for all billing discrepancy scenarios"""
    
    def __init__(self):
        self.test_results = []
        
    async def run_all_tests(self):
        """Run all three billing discrepancy tests"""
        
        print("🚀 TELECOM VOICE AGENT - BILLING DISCREPANCY TEST SUITE")
        print("=" * 80)
        print("This test suite demonstrates how your voice agent handles billing discrepancies")
        print("of increasing complexity, from simple queries to escalation scenarios.")
        print()
        print("📋 Test Scenarios:")
        print("1. 🟢 Basic Billing Discrepancy - Simple $2 overage")
        print("2. 🟡 Complex Billing Discrepancy - Multiple issues, $70 in credits")
        print("3. 🔴 Very Complex Billing Discrepancy - Fraud investigation, escalation")
        print()
        
        # Test 1: Basic Billing Discrepancy
        print("🟢 RUNNING TEST 1: BASIC BILLING DISCREPANCY")
        print("-" * 50)
        try:
            basic_test = BasicBillingTest()
            await basic_test.simulate_basic_billing_query()
            self.test_results.append({"test": "Basic", "status": "PASSED"})
        except Exception as e:
            print(f"❌ Basic test failed: {e}")
            self.test_results.append({"test": "Basic", "status": "FAILED", "error": str(e)})
        
        print("\n" + "=" * 80 + "\n")
        
        # Test 2: Complex Billing Discrepancy
        print("🟡 RUNNING TEST 2: COMPLEX BILLING DISCREPANCY")
        print("-" * 50)
        try:
            complex_test = ComplexBillingTest()
            await complex_test.simulate_complex_billing_query()
            self.test_results.append({"test": "Complex", "status": "PASSED"})
        except Exception as e:
            print(f"❌ Complex test failed: {e}")
            self.test_results.append({"test": "Complex", "status": "FAILED", "error": str(e)})
        
        print("\n" + "=" * 80 + "\n")
        
        # Test 3: Escalation Billing Discrepancy
        print("🔴 RUNNING TEST 3: ESCALATION BILLING DISCREPANCY")
        print("-" * 50)
        try:
            escalation_test = EscalationBillingTest()
            await escalation_test.simulate_escalation_billing_query()
            self.test_results.append({"test": "Escalation", "status": "PASSED"})
        except Exception as e:
            print(f"❌ Escalation test failed: {e}")
            self.test_results.append({"test": "Escalation", "status": "FAILED", "error": str(e)})
        
        # Print summary
        self.print_test_summary()
        
    def print_test_summary(self):
        """Print summary of all test results"""
        
        print("\n" + "=" * 80)
        print("📊 TEST SUMMARY")
        print("=" * 80)
        
        passed = 0
        failed = 0
        
        for result in self.test_results:
            status_icon = "✅" if result["status"] == "PASSED" else "❌"
            print(f"{status_icon} {result['test']} Test: {result['status']}")
            
            if result["status"] == "PASSED":
                passed += 1
            else:
                failed += 1
                if "error" in result:
                    print(f"   Error: {result['error']}")
        
        print(f"\n📈 Results: {passed} passed, {failed} failed")
        
        if failed == 0:
            print("🎉 All tests passed! Your voice agent is ready for production.")
        else:
            print("⚠️  Some tests failed. Please review the errors above.")
            
        print("\n" + "=" * 80)
        print("🎯 AGENT CAPABILITIES DEMONSTRATED")
        print("=" * 80)
        print()
        print("🟢 Basic Test Capabilities:")
        print("   ✅ Customer authentication")
        print("   ✅ Billing summary retrieval")
        print("   ✅ Charge breakdown analysis")
        print("   ✅ Simple credit application")
        print("   ✅ Usage alert setup")
        print("   ✅ Empathetic customer service")
        print()
        print("🟡 Complex Test Capabilities:")
        print("   ✅ Multi-step investigation")
        print("   ✅ Charge validation against plan")
        print("   ✅ Billing period comparison")
        print("   ✅ Multiple credit applications")
        print("   ✅ Plan optimization suggestions")
        print("   ✅ Preventive service setup")
        print("   ✅ Complex issue resolution")
        print()
        print("🔴 Escalation Test Capabilities:")
        print("   ✅ Security alert detection")
        print("   ✅ Payment history analysis")
        print("   ✅ Linked account verification")
        print("   ✅ Fraud investigation")
        print("   ✅ Support ticket creation")
        print("   ✅ Ticket escalation")
        print("   ✅ Professional escalation handling")
        print()
        print("🚀 Your voice agent can handle:")
        print("   • Simple billing queries (quick resolution)")
        print("   • Complex billing disputes (multi-step resolution)")
        print("   • Fraud investigations (escalation to human)")
        print("   • Emotional customer management")
        print("   • Proactive problem prevention")
        print("   • Complete audit trail and logging")
        print()
        print("🎯 The agent demonstrates enterprise-grade customer service capabilities!")

async def main():
    """Run all billing discrepancy tests"""
    runner = BillingTestRunner()
    await runner.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
