"""
Database connection module for Telecom CRM
Provides database connection management and utility functions
"""

import sqlite3
import os
from contextlib import contextmanager
from typing import Optional, Dict, Any, List, Tuple
import json
from datetime import datetime
import uuid

class DatabaseConnection:
    """Database connection manager for SQLite"""
    
    def __init__(self, db_path: str = "telecom_crm.db"):
        self.db_path = db_path
        self._connection = None
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        if self._connection is None:
            self._connection = sqlite3.connect(self.db_path)
            # Enable foreign key constraints
            self._connection.execute("PRAGMA foreign_keys = ON")
            # Set row factory to return dictionaries
            self._connection.row_factory = sqlite3.Row
        return self._connection
    
    def close_connection(self):
        """Close database connection"""
        if self._connection:
            self._connection.close()
            self._connection = None
    
    @contextmanager
    def get_cursor(self):
        """Context manager for database cursor"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()

class DatabaseManager:
    """Database manager with utility functions"""
    
    def __init__(self, db_path: str = "telecom_crm.db"):
        self.db_connection = DatabaseConnection(db_path)
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Execute a SELECT query and return results as list of dictionaries"""
        with self.db_connection.get_cursor() as cursor:
            cursor.execute(query, params)
            results = cursor.fetchall()
            return [dict(row) for row in results]
    
    def execute_update(self, query: str, params: tuple = ()) -> int:
        """Execute an INSERT, UPDATE, or DELETE query and return affected rows"""
        with self.db_connection.get_cursor() as cursor:
            cursor.execute(query, params)
            return cursor.rowcount
    
    def execute_many(self, query: str, params_list: List[tuple]) -> int:
        """Execute multiple INSERT, UPDATE, or DELETE queries"""
        with self.db_connection.get_cursor() as cursor:
            cursor.executemany(query, params_list)
            return cursor.rowcount
    
    def get_customer_by_id(self, customer_id: str) -> Optional[Dict[str, Any]]:
        """Get customer by ID"""
        query = """
            SELECT c.*, 
                   COUNT(a.account_id) as account_count,
                   COUNT(s.service_id) as service_count
            FROM customers c
            LEFT JOIN accounts a ON c.customer_id = a.customer_id
            LEFT JOIN services s ON a.account_id = s.account_id
            WHERE c.customer_id = ?
            GROUP BY c.customer_id
        """
        results = self.execute_query(query, (customer_id,))
        return results[0] if results else None
    
    def get_customer_accounts(self, customer_id: str) -> List[Dict[str, Any]]:
        """Get all accounts for a customer"""
        query = """
            SELECT a.*, 
                   COUNT(s.service_id) as service_count,
                   SUM(CASE WHEN s.status = 'active' THEN 1 ELSE 0 END) as active_services
            FROM accounts a
            LEFT JOIN services s ON a.account_id = s.account_id
            WHERE a.customer_id = ?
            GROUP BY a.account_id
            ORDER BY a.created_at DESC
        """
        return self.execute_query(query, (customer_id,))
    
    def get_customer_services(self, customer_id: str) -> List[Dict[str, Any]]:
        """Get all services for a customer"""
        query = """
            SELECT s.*, a.account_type, a.brand
            FROM services s
            JOIN accounts a ON s.account_id = a.account_id
            WHERE a.customer_id = ?
            ORDER BY s.activation_date DESC
        """
        return self.execute_query(query, (customer_id,))
    
    def get_customer_bills(self, customer_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent bills for a customer"""
        query = """
            SELECT b.*, bc.cycle_start_date, bc.cycle_end_date, bc.due_date
            FROM bills b
            JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
            JOIN accounts a ON bc.account_id = a.account_id
            WHERE a.customer_id = ?
            ORDER BY b.issued_at DESC
            LIMIT ?
        """
        return self.execute_query(query, (customer_id, limit))
    
    def get_customer_support_tickets(self, customer_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent support tickets for a customer"""
        query = """
            SELECT st.*, a.account_type, s.service_type, s.service_number
            FROM support_tickets st
            LEFT JOIN accounts a ON st.account_id = a.account_id
            LEFT JOIN services s ON st.service_id = s.service_id
            WHERE st.customer_id = ?
            ORDER BY st.created_at DESC
            LIMIT ?
        """
        return self.execute_query(query, (customer_id, limit))
    
    def get_customer_ai_sessions(self, customer_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent AI sessions for a customer"""
        query = """
            SELECT asl.*, 
                   COUNT(af.feedback_id) as feedback_count,
                   AVG(af.rating) as avg_rating
            FROM ai_session_logs asl
            LEFT JOIN ai_feedback af ON asl.session_id = af.session_id
            WHERE asl.customer_id = ?
            GROUP BY asl.session_id
            ORDER BY asl.start_time DESC
            LIMIT ?
        """
        return self.execute_query(query, (customer_id, limit))
    
    def search_customers(self, search_term: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search customers by name, email, or phone"""
        query = """
            SELECT c.*, 
                   COUNT(a.account_id) as account_count,
                   COUNT(s.service_id) as service_count
            FROM customers c
            LEFT JOIN accounts a ON c.customer_id = a.customer_id
            LEFT JOIN services s ON a.account_id = s.account_id
            WHERE c.first_name LIKE ? OR c.last_name LIKE ? 
               OR c.primary_email LIKE ? OR c.primary_phone LIKE ?
            GROUP BY c.customer_id
            ORDER BY c.created_at DESC
            LIMIT ?
        """
        search_pattern = f"%{search_term}%"
        return self.execute_query(query, (search_pattern, search_pattern, search_pattern, search_pattern, limit))
    
    def get_active_support_tickets(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get active support tickets"""
        query = """
            SELECT st.*, 
                   c.first_name, c.last_name, c.primary_email, c.primary_phone,
                   a.account_type, s.service_type, s.service_number
            FROM support_tickets st
            JOIN customers c ON st.customer_id = c.customer_id
            LEFT JOIN accounts a ON st.account_id = a.account_id
            LEFT JOIN services s ON st.service_id = s.service_id
            WHERE st.status IN ('open', 'in_progress', 'waiting_on_customer')
            ORDER BY 
                CASE st.priority 
                    WHEN 'urgent' THEN 1 
                    WHEN 'high' THEN 2 
                    WHEN 'medium' THEN 3 
                    WHEN 'low' THEN 4 
                END,
                st.created_at ASC
            LIMIT ?
        """
        return self.execute_query(query, (limit,))
    
    def get_billing_summary(self, account_id: str) -> Optional[Dict[str, Any]]:
        """Get billing summary for an account"""
        query = """
            SELECT 
                a.account_id,
                a.account_type,
                a.credit_limit,
                COUNT(b.bill_id) as total_bills,
                SUM(CASE WHEN b.status = 'open' THEN 1 ELSE 0 END) as open_bills,
                SUM(CASE WHEN b.status = 'paid' THEN 1 ELSE 0 END) as paid_bills,
                SUM(CASE WHEN b.status = 'overdue' THEN 1 ELSE 0 END) as overdue_bills,
                SUM(CASE WHEN b.status = 'open' THEN b.total_amount ELSE 0 END) as open_amount,
                SUM(CASE WHEN b.status = 'overdue' THEN b.total_amount ELSE 0 END) as overdue_amount
            FROM accounts a
            LEFT JOIN billing_cycles bc ON a.account_id = bc.account_id
            LEFT JOIN bills b ON bc.billing_cycle_id = b.billing_cycle_id
            WHERE a.account_id = ?
            GROUP BY a.account_id
        """
        results = self.execute_query(query, (account_id,))
        return results[0] if results else None
    
    def get_service_usage(self, service_id: str, billing_cycle_id: str) -> List[Dict[str, Any]]:
        """Get usage details for a service in a billing cycle"""
        query = """
            SELECT ud.*, 
                   CASE ud.usage_type
                       WHEN 'voice' THEN 'minutes'
                       WHEN 'sms' THEN 'counts'
                       WHEN 'data' THEN 'mb'
                   END as unit_display
            FROM usage_details ud
            WHERE ud.service_id = ? AND ud.billing_cycle_id = ?
            ORDER BY ud.start_time DESC
        """
        return self.execute_query(query, (service_id, billing_cycle_id))
    
    def get_network_status(self) -> List[Dict[str, Any]]:
        """Get network nodes status"""
        query = """
            SELECT nn.*, 
                   COUNT(o.outage_id) as active_outages,
                   AVG(nq.latency_ms) as avg_latency,
                   AVG(nq.throughput_mbps) as avg_throughput
            FROM network_nodes nn
            LEFT JOIN outages o ON nn.node_id = o.node_id AND o.status = 'ongoing'
            LEFT JOIN network_quality nq ON nn.node_id = nq.node_id
            GROUP BY nn.node_id
            ORDER BY nn.status, nn.location
        """
        return self.execute_query(query)
    
    def get_ai_session_analytics(self, days: int = 30) -> Dict[str, Any]:
        """Get AI session analytics for the last N days"""
        query = """
            SELECT 
                COUNT(*) as total_sessions,
                COUNT(CASE WHEN resolution_status = 'resolved' THEN 1 END) as resolved_sessions,
                COUNT(CASE WHEN resolution_status = 'escalated' THEN 1 END) as escalated_sessions,
                COUNT(CASE WHEN resolution_status = 'abandoned' THEN 1 END) as abandoned_sessions,
                AVG(CAST((julianday(end_time) - julianday(start_time)) * 24 * 60 AS INTEGER)) as avg_session_duration_minutes,
                COUNT(CASE WHEN channel = 'call' THEN 1 END) as call_sessions,
                COUNT(CASE WHEN channel = 'chat' THEN 1 END) as chat_sessions
            FROM ai_session_logs
            WHERE start_time >= datetime('now', '-{} days')
        """.format(days)
        
        results = self.execute_query(query)
        return results[0] if results else {}
    
    def create_customer(self, customer_data: Dict[str, Any]) -> str:
        """Create a new customer"""
        customer_id = customer_data.get('customer_id') or str(uuid.uuid4())
        query = """
            INSERT INTO customers (customer_id, first_name, last_name, dob, primary_email, primary_phone, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            customer_id,
            customer_data['first_name'],
            customer_data['last_name'],
            customer_data.get('dob'),
            customer_data.get('primary_email'),
            customer_data.get('primary_phone'),
            customer_data.get('status', 'active')
        )
        self.execute_update(query, params)
        return customer_id
    
    def update_customer(self, customer_id: str, customer_data: Dict[str, Any]) -> bool:
        """Update customer information"""
        query = """
            UPDATE customers 
            SET first_name = ?, last_name = ?, dob = ?, primary_email = ?, primary_phone = ?, status = ?
            WHERE customer_id = ?
        """
        params = (
            customer_data['first_name'],
            customer_data['last_name'],
            customer_data.get('dob'),
            customer_data.get('primary_email'),
            customer_data.get('primary_phone'),
            customer_data.get('status', 'active'),
            customer_id
        )
        return self.execute_update(query, params) > 0
    
    def create_support_ticket(self, ticket_data: Dict[str, Any]) -> str:
        """Create a new support ticket"""
        ticket_id = ticket_data.get('ticket_id') or str(uuid.uuid4())
        query = """
            INSERT INTO support_tickets (ticket_id, customer_id, account_id, service_id, category, priority, status, channel, subject)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            ticket_id,
            ticket_data['customer_id'],
            ticket_data.get('account_id'),
            ticket_data.get('service_id'),
            ticket_data['category'],
            ticket_data.get('priority', 'medium'),
            ticket_data.get('status', 'open'),
            ticket_data['channel'],
            ticket_data['subject']
        )
        self.execute_update(query, params)
        return ticket_id
    
    def log_ai_session(self, session_data: Dict[str, Any]) -> str:
        """Log an AI session"""
        session_id = session_data.get('session_id') or str(uuid.uuid4())
        query = """
            INSERT INTO ai_session_logs (session_id, customer_id, channel, intent_detected, resolution_status)
            VALUES (?, ?, ?, ?, ?)
        """
        params = (
            session_id,
            session_data['customer_id'],
            session_data['channel'],
            session_data.get('intent_detected'),
            session_data.get('resolution_status', 'abandoned')
        )
        self.execute_update(query, params)
        return session_id
    
    def close(self):
        """Close database connection"""
        self.db_connection.close_connection()

# Global database manager instance
db_manager = DatabaseManager()

def get_db_manager() -> DatabaseManager:
    """Get the global database manager instance"""
    return db_manager
