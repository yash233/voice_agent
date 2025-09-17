#!/usr/bin/env python3
"""
Database initialization script for Telecom CRM
Creates the database schema and populates with sample data
"""

import sqlite3
import os
import uuid
from datetime import datetime, date, timedelta
import json

class DatabaseInitializer:
    def __init__(self, db_path="telecom_crm.db"):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """Connect to SQLite database"""
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        # Enable foreign key constraints
        self.cursor.execute("PRAGMA foreign_keys = ON")
    
    def disconnect(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def create_schema(self):
        """Create database schema from SQL file"""
        schema_file = os.path.join(os.path.dirname(__file__), "schema.sql")
        
        if not os.path.exists(schema_file):
            raise FileNotFoundError(f"Schema file not found: {schema_file}")
        
        with open(schema_file, 'r') as f:
            schema_sql = f.read()
        
        # Execute the entire schema as one statement
        try:
            self.cursor.executescript(schema_sql)
            self.conn.commit()
            print("Database schema created successfully!")
        except sqlite3.Error as e:
            print(f"Error creating schema: {e}")
            raise
    
    def generate_uuid(self):
        """Generate a UUID string"""
        return str(uuid.uuid4())
    
    def insert_sample_data(self):
        """Insert sample data into the database"""
        print("Inserting sample data...")
        
        # 1. Insert sample customers
        customers_data = [
            (self.generate_uuid(), "John", "Doe", "1990-05-15", "john.doe@email.com", "+1234567890", "active"),
            (self.generate_uuid(), "Jane", "Smith", "1985-08-22", "jane.smith@email.com", "+1234567891", "active"),
            (self.generate_uuid(), "Bob", "Johnson", "1978-12-10", "bob.johnson@email.com", "+1234567892", "active"),
            (self.generate_uuid(), "Alice", "Brown", "1992-03-28", "alice.brown@email.com", "+1234567893", "inactive"),
            (self.generate_uuid(), "Charlie", "Wilson", "1980-07-14", "charlie.wilson@email.com", "+1234567894", "active"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO customers (customer_id, first_name, last_name, dob, primary_email, primary_phone, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, customers_data)
        
        # 2. Insert sample accounts
        accounts_data = [
            (self.generate_uuid(), customers_data[0][0], "postpaid", "Premium", 1000.00, "2023-01-15", "active"),
            (self.generate_uuid(), customers_data[1][0], "prepaid", "Basic", 500.00, "2023-02-20", "active"),
            (self.generate_uuid(), customers_data[2][0], "enterprise", "Enterprise", 5000.00, "2023-03-10", "active"),
            (self.generate_uuid(), customers_data[3][0], "postpaid", "Standard", 750.00, "2023-01-05", "suspended"),
            (self.generate_uuid(), customers_data[4][0], "prepaid", "Basic", 300.00, "2023-04-12", "active"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO accounts (account_id, customer_id, account_type, brand, credit_limit, start_date, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, accounts_data)
        
        # 3. Insert sample services
        services_data = [
            (self.generate_uuid(), accounts_data[0][0], "msisdn", "+12345678900", "2023-01-15", "active"),
            (self.generate_uuid(), accounts_data[1][0], "msisdn", "+12345678901", "2023-02-20", "active"),
            (self.generate_uuid(), accounts_data[2][0], "broadband", "BB001", "2023-03-10", "active"),
            (self.generate_uuid(), accounts_data[2][0], "iptv", "TV001", "2023-03-10", "active"),
            (self.generate_uuid(), accounts_data[3][0], "msisdn", "+12345678902", "2023-01-05", "suspended"),
            (self.generate_uuid(), accounts_data[4][0], "msisdn", "+12345678903", "2023-04-12", "active"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO services (service_id, account_id, service_type, service_number, activation_date, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, services_data)
        
        # 4. Insert sample plans
        plans_data = [
            (self.generate_uuid(), "PLAN001", "Premium Unlimited", "combo", 99.99, 50.0, 1000, 500, 100, False),
            (self.generate_uuid(), "PLAN002", "Basic Plan", "voice", 29.99, 5.0, 300, 100, 10, False),
            (self.generate_uuid(), "PLAN003", "Data Only", "data", 49.99, 25.0, 0, 0, 0, False),
            (self.generate_uuid(), "PLAN004", "Enterprise Bundle", "combo", 199.99, 100.0, 2000, 1000, 200, False),
            (self.generate_uuid(), "PLAN005", "Student Plan", "combo", 19.99, 10.0, 200, 50, 25, True),
        ]
        
        self.cursor.executemany("""
            INSERT INTO plans (plan_id, plan_code, plan_name, type, monthly_cost, data_limit_gb, voice_minutes, sms_limit, speed_mbps, is_promotional)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, plans_data)
        
        # 5. Insert sample agents
        agents_data = [
            (self.generate_uuid(), "Sarah Johnson", "sarah.johnson@company.com", "+1987654321", "Senior Support", "active"),
            (self.generate_uuid(), "Mike Davis", "mike.davis@company.com", "+1987654322", "Technical Support", "active"),
            (self.generate_uuid(), "Lisa Chen", "lisa.chen@company.com", "+1987654323", "Billing Support", "active"),
            (self.generate_uuid(), "Tom Wilson", "tom.wilson@company.com", "+1987654324", "Sales Agent", "active"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO agents (agent_id, name, email, phone, role, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, agents_data)
        
        # 6. Insert sample roles
        roles_data = [
            (self.generate_uuid(), "admin", "System Administrator"),
            (self.generate_uuid(), "support_agent", "Customer Support Agent"),
            (self.generate_uuid(), "technical_support", "Technical Support Specialist"),
            (self.generate_uuid(), "billing_support", "Billing Support Specialist"),
            (self.generate_uuid(), "sales_agent", "Sales Agent"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO roles (role_id, role_name, description)
            VALUES (?, ?, ?)
        """, roles_data)
        
        # 7. Insert sample permissions
        permissions_data = [
            (self.generate_uuid(), "view_customers", "View customer information"),
            (self.generate_uuid(), "edit_customers", "Edit customer information"),
            (self.generate_uuid(), "view_billing", "View billing information"),
            (self.generate_uuid(), "process_payments", "Process payments"),
            (self.generate_uuid(), "manage_support", "Manage support tickets"),
            (self.generate_uuid(), "view_reports", "View reports and analytics"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO permissions (permission_id, perm_name, description)
            VALUES (?, ?, ?)
        """, permissions_data)
        
        # 8. Insert sample support tickets
        tickets_data = [
            (self.generate_uuid(), customers_data[0][0], accounts_data[0][0], services_data[0][0], "billing", "medium", "open", "call", "Billing inquiry"),
            (self.generate_uuid(), customers_data[1][0], accounts_data[1][0], services_data[1][0], "technical", "high", "in_progress", "chat", "Network connectivity issue"),
            (self.generate_uuid(), customers_data[2][0], accounts_data[2][0], services_data[2][0], "network", "low", "resolved", "email", "Service upgrade request"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO support_tickets (ticket_id, customer_id, account_id, service_id, category, priority, status, channel, subject)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, tickets_data)
        
        # 9. Insert sample AI session logs
        ai_sessions_data = [
            (self.generate_uuid(), customers_data[0][0], "call", "billing_inquiry", "resolved"),
            (self.generate_uuid(), customers_data[1][0], "chat", "technical_support", "escalated"),
            (self.generate_uuid(), customers_data[2][0], "call", "service_upgrade", "resolved"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO ai_session_logs (session_id, customer_id, channel, intent_detected, resolution_status)
            VALUES (?, ?, ?, ?, ?)
        """, ai_sessions_data)
        
        # 10. Insert sample customer preferences
        preferences_data = [
            (self.generate_uuid(), customers_data[0][0], True, True, False, "en", "America/New_York", "v1.0"),
            (self.generate_uuid(), customers_data[1][0], True, False, True, "en", "America/Los_Angeles", "v1.0"),
            (self.generate_uuid(), customers_data[2][0], False, True, False, "en", "America/Chicago", "v1.0"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO customer_preferences (pref_id, customer_id, opt_email, opt_sms, opt_whatsapp, language, timezone, marketing_consent_version)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, preferences_data)
        
        # 11. Insert sample billing cycles
        current_date = date.today()
        billing_cycles_data = [
            (self.generate_uuid(), accounts_data[0][0], current_date - timedelta(days=30), current_date, current_date + timedelta(days=15)),
            (self.generate_uuid(), accounts_data[1][0], current_date - timedelta(days=30), current_date, current_date + timedelta(days=15)),
            (self.generate_uuid(), accounts_data[2][0], current_date - timedelta(days=30), current_date, current_date + timedelta(days=15)),
        ]
        
        self.cursor.executemany("""
            INSERT INTO billing_cycles (billing_cycle_id, account_id, cycle_start_date, cycle_end_date, due_date)
            VALUES (?, ?, ?, ?, ?)
        """, billing_cycles_data)
        
        # 12. Insert sample bills
        bills_data = [
            (self.generate_uuid(), billing_cycles_data[0][0], "BILL001", 99.99, 8.50, 108.49, "open"),
            (self.generate_uuid(), billing_cycles_data[1][0], "BILL002", 29.99, 2.55, 32.54, "paid"),
            (self.generate_uuid(), billing_cycles_data[2][0], "BILL003", 199.99, 17.00, 216.99, "open"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO bills (bill_id, billing_cycle_id, bill_number, subtotal_amount, tax_amount, total_amount, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, bills_data)
        
        # 13. Insert sample network nodes
        network_nodes_data = [
            (self.generate_uuid(), "Downtown Tower", "tower", "High Capacity", "active"),
            (self.generate_uuid(), "Suburban Router", "router", "Medium Capacity", "active"),
            (self.generate_uuid(), "Data Center Switch", "switch", "High Capacity", "active"),
        ]
        
        self.cursor.executemany("""
            INSERT INTO network_nodes (node_id, location, type, capacity, status)
            VALUES (?, ?, ?, ?, ?)
        """, network_nodes_data)
        
        # 14. Insert sample knowledge base
        kb_data = [
            (self.generate_uuid(), "How to check your bill", "https://help.company.com/billing", "billing", "bill,payment,check", True),
            (self.generate_uuid(), "Network troubleshooting", "https://help.company.com/network", "technical", "network,connectivity,issue", True),
            (self.generate_uuid(), "Plan upgrade process", "https://help.company.com/upgrade", "account", "upgrade,plan,change", True),
        ]
        
        self.cursor.executemany("""
            INSERT INTO knowledge_base (kb_id, title, content_url, category, keywords, is_published)
            VALUES (?, ?, ?, ?, ?, ?)
        """, kb_data)
        
        self.conn.commit()
        print("Sample data inserted successfully!")
    
    def verify_database(self):
        """Verify that the database was created correctly"""
        print("Verifying database...")
        
        # Check table count
        self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = self.cursor.fetchall()
        print(f"Created {len(tables)} tables:")
        for table in tables:
            print(f"  - {table[0]}")
        
        # Check sample data
        self.cursor.execute("SELECT COUNT(*) FROM customers")
        customer_count = self.cursor.fetchone()[0]
        print(f"Sample customers: {customer_count}")
        
        self.cursor.execute("SELECT COUNT(*) FROM accounts")
        account_count = self.cursor.fetchone()[0]
        print(f"Sample accounts: {account_count}")
        
        self.cursor.execute("SELECT COUNT(*) FROM services")
        service_count = self.cursor.fetchone()[0]
        print(f"Sample services: {service_count}")
        
        self.cursor.execute("SELECT COUNT(*) FROM agents")
        agent_count = self.cursor.fetchone()[0]
        print(f"Sample agents: {agent_count}")
        
        self.cursor.execute("SELECT COUNT(*) FROM support_tickets")
        ticket_count = self.cursor.fetchone()[0]
        print(f"Sample support tickets: {ticket_count}")
        
        print("Database verification completed!")
    
    def initialize_database(self):
        """Complete database initialization process"""
        try:
            print("Starting database initialization...")
            self.connect()
            self.create_schema()
            self.insert_sample_data()
            self.verify_database()
            print(f"Database initialized successfully at: {self.db_path}")
        except Exception as e:
            print(f"Error initializing database: {e}")
            raise
        finally:
            self.disconnect()

def main():
    """Main function to run database initialization"""
    initializer = DatabaseInitializer()
    initializer.initialize_database()

if __name__ == "__main__":
    main()
