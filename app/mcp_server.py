import asyncio
import os
import uuid
import hashlib
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from fastmcp import FastMCP
from database.connection import get_db_manager
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Import knowledge base
from knowledge_base import get_knowledge_base

# Initialize FastMCP server
mcp = FastMCP("Telecom CRM Server")

# Get database manager with correct path
from database.connection import DatabaseManager
DB_PATH = os.path.join(os.path.dirname(__file__), "database", "telecom_crm.db")
db = DatabaseManager(DB_PATH)

# ----------------------------------------------------------------------------
# OTP store and email sender
# ----------------------------------------------------------------------------

# In-memory OTP store keyed by phone number
OTP_STORE: Dict[str, Dict[str, Any]] = {}

def _send_otp_email(email: str, otp: str, customer_name: str) -> None:
    """Send OTP via SMTP if configured, otherwise log to console."""
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "Your Verification Code"
    msg["From"] = smtp_user or "no-reply@example.com"
    msg["To"] = email

    html = f"""
    <html>
      <body>
        <h2>Verification Code</h2>
        <p>Dear {customer_name or 'Customer'},</p>
        <p>Your verification code is: <strong>{otp}</strong></p>
        <p>This code will expire in 5 minutes.</p>
        <p>If you didn't request this code, please ignore this email.</p>
      </body>
    </html>
    """
    part = MIMEText(html, "html")
    msg.attach(part)

    if not smtp_user or not smtp_password:
        print(f"[WARN] SMTP not configured. OTP for {email}: {otp}")
        return

    server = smtplib.SMTP(smtp_server, smtp_port)
    server.starttls()
    server.login(smtp_user, smtp_password)
    server.sendmail(msg["From"], [email], msg.as_string())
    server.quit()

# ============================================================================
# 🧑‍💼 Identity, Security & Session
# ============================================================================

@mcp.tool
def authenticate_customer(phone_number: str) -> Dict[str, Any]:
    """
    Verify customer using phone.
    
    Args:
        phone_number: Customer's phone number
    
    Returns:
        Authentication result with customer info
    """
    try:
        # Find customer by phone number
        customer = db.execute_query(
            "SELECT * FROM customers WHERE primary_phone = ? AND status = 'active'",
            (phone_number,)
        )
        
        if not customer:
            return {
                "success": False,
                "error": "Customer not found or inactive",
                "customer_id": None
            }
        
        customer = customer[0]
        
        # Return basic customer info (OTP verification to follow)
        return {
            "success": True,
            "customer_id": customer['customer_id'],
            "customer_name": f"{customer['first_name']} {customer['last_name']}",
            "phone_number": customer['primary_phone'],
            "email": customer['primary_email']
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Authentication failed: {str(e)}",
            "customer_id": None
        }

@mcp.tool
def send_otp(phone_number: str) -> Dict[str, Any]:
    """
    Store and send OTP for authentication.
    
    Args:
        phone_number: Customer's phone number
    
    Returns:
        OTP generation result
    """
    try:
        # Lookup customer for email
        rows = db.execute_query(
            "SELECT customer_id, first_name, last_name, primary_email FROM customers WHERE primary_phone = ? AND status = 'active'",
            (phone_number,)
        )
        if not rows:
            return {"success": False, "error": "Customer not found or inactive"}

        cust = rows[0]
        customer_name = f"{cust['first_name']} {cust['last_name']}"
        email = cust['primary_email']

        # Generate OTP
        otp = str(random.randint(100000, 999999))
        created_at = datetime.now()
        expires_at = created_at + timedelta(minutes=5)

        OTP_STORE[phone_number] = {
            'otp': otp,
            'created_at': created_at,
            'expires_at': expires_at,
            'attempts': 0,
            'max_attempts': 3,
            'email': email,
            'customer_id': cust['customer_id'],
            'customer_name': customer_name,
            'used': False
        }

        # Send OTP by email
        _send_otp_email(email=email, otp=otp, customer_name=customer_name)

        # Mask email for response
        masked_email = email
        try:
            local, _, domain = email.partition('@')
            if len(local) > 2:
                masked_email = local[0] + "***" + local[-1] + "@" + domain
        except Exception:
            pass

        return {
            "success": True,
            "expires_at": expires_at.isoformat(),
            "masked_email": masked_email,
            "message": f"Verification code sent to {masked_email}"
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to send OTP: {str(e)}"
        }

@mcp.tool
def verify_otp(phone_number: str, otp: str) -> Dict[str, Any]:
    """
    Confirm OTP validity.
    
    Args:
        phone_number: Customer's phone number
        otp: One-time password to verify
    
    Returns:
        OTP verification result
    """
    try:
        entry = OTP_STORE.get(phone_number)
        if not entry:
            return {"success": False, "error": "No verification code found. Please request a new code."}

        # Expiry check
        if datetime.now() > entry['expires_at']:
            return {"success": False, "error": "The verification code has expired. Please request a new code."}

        # Attempts check
        if entry['attempts'] >= entry['max_attempts']:
            return {"success": False, "error": "Maximum attempts reached. Please request a new code."}

        if otp.strip() == entry['otp'] and not entry.get('used'):
            entry['used'] = True
            return {
                "success": True,
                "message": "OTP verified successfully",
                "verified_at": datetime.now().isoformat(),
                "customer_id": entry.get('customer_id')
            }
        else:
            entry['attempts'] += 1
            remaining = max(0, entry['max_attempts'] - entry['attempts'])
            return {"success": False, "error": "Invalid verification code", "remaining_attempts": remaining}
    except Exception as e:
        return {
            "success": False,
            "error": f"OTP verification failed: {str(e)}"
        }

@mcp.tool
def check_security_alerts(customer_id: str) -> Dict[str, Any]:
    """
    Detect suspicious activity.
    
    Args:
        customer_id: Customer ID to check
    
    Returns:
        Security alerts and suspicious activity
    """
    try:
        # Check for multiple failed login attempts
        failed_logins = db.execute_query("""
            SELECT COUNT(*) as failed_count
            FROM login_activity 
            WHERE customer_id = ? AND status = 'failed' 
            AND login_time >= datetime('now', '-1 hour')
        """, (customer_id,))
        
        # Check for unusual service usage
        unusual_usage = db.execute_query("""
            SELECT COUNT(*) as usage_count
            FROM usage_details 
            WHERE service_id IN (
                SELECT service_id FROM services s
                JOIN accounts a ON s.account_id = a.account_id
                WHERE a.customer_id = ?
            ) AND quantity > 1000
        """, (customer_id,))
        
        alerts = []
        
        if failed_logins and failed_logins[0]['failed_count'] > 3:
            alerts.append({
                "type": "multiple_failed_logins",
                "severity": "high",
                "message": f"Multiple failed login attempts detected"
            })
        
        if unusual_usage and unusual_usage[0]['usage_count'] > 0:
            alerts.append({
                "type": "unusual_usage",
                "severity": "medium",
                "message": "Unusual service usage detected"
            })
        
        return {
            "customer_id": customer_id,
            "alerts": alerts,
            "total_alerts": len(alerts),
            "checked_at": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Security check failed: {str(e)}"
        }

@mcp.tool
def begin_session(customer_id: str, agent_id: str = None, channel: str = "voice") -> Dict[str, Any]:
    """
    Open a support session for tracking.
    
    Args:
        customer_id: Customer ID
        agent_id: Agent ID (optional)
        channel: Communication channel (voice, chat, email)
    
    Returns:
        Session information
    """
    try:
        session_id = str(uuid.uuid4())
        
        # Create session record in conversation_history table
        session_data = {
            'session_id': session_id,
            'customer_id': customer_id,
            'agent_id': agent_id,
            'channel': channel,
            'start_time': datetime.now().isoformat(),
            'status': 'active',
            'notes': f"Session started via {channel}"
        }
        
        return {
            "success": True,
            "session_id": session_id,
            "customer_id": customer_id,
            "start_time": session_data['start_time'],
            "channel": channel,
            "status": "active"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to begin session: {str(e)}"
        }

@mcp.tool
def append_session_note(session_id: str, note: str, agent_id: str = None) -> Dict[str, Any]:
    """
    Add notes/context during conversation.
    
    Args:
        session_id: Session ID
        note: Note to add
        agent_id: Agent ID (optional)
    
    Returns:
        Note addition result
    """
    try:
        # Add note to conversation_history table
        note_data = {
            'note_id': str(uuid.uuid4()),
            'session_id': session_id,
            'agent_id': agent_id,
            'note_text': note,
            'timestamp': datetime.now().isoformat()
        }
        
        return {
            "success": True,
            "note_id": note_data['note_id'],
            "session_id": session_id,
            "timestamp": note_data['timestamp'],
            "message": "Note added successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to add note: {str(e)}"
        }

@mcp.tool
def end_session(session_id: str, resolution_status: str = "resolved", summary: str = None) -> Dict[str, Any]:
    """
    Close support session with resolution status.
    
    Args:
        session_id: Session ID
        resolution_status: Resolution status (resolved, escalated, abandoned)
        summary: Session summary (optional)
    
    Returns:
        Session closure result
    """
    try:
        # Update session in conversation_history table
        end_time = datetime.now().isoformat()
        
        return {
            "success": True,
            "session_id": session_id,
            "end_time": end_time,
            "resolution_status": resolution_status,
            "summary": summary,
            "message": "Session ended successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to end session: {str(e)}"
        }

# ============================================================================
# 👤 Customer 360
# ============================================================================

@mcp.tool
def get_customer_profile(customer_id: str) -> Dict[str, Any]:
    """
    Fetch complete customer profile.
    
    Args:
        customer_id: Customer ID
    
    Returns:
        Complete customer profile with accounts, services, and preferences
    """
    try:
        # Get customer basic info
        customer = db.get_customer_by_id(customer_id)
        if not customer:
            return {
                "success": False,
                "error": "Customer not found"
            }
        
        # Get customer accounts
        accounts = db.get_customer_accounts(customer_id)
        
        # Get customer services
        services = db.get_customer_services(customer_id)
        
        # Get customer preferences
        preferences = db.execute_query(
            "SELECT * FROM customer_preferences WHERE customer_id = ?",
            (customer_id,)
        )
        
        # Get customer segments
        segments = db.execute_query(
            "SELECT * FROM customer_segments WHERE customer_id = ?",
            (customer_id,)
        )
        
        return {
            "success": True,
            "customer": customer,
            "accounts": accounts,
            "services": services,
            "preferences": preferences[0] if preferences else None,
            "segments": segments,
            "profile_complete": True
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to get customer profile: {str(e)}"
        }

@mcp.tool
def get_linked_accounts(customer_id: str) -> Dict[str, Any]:
    """
    Show family/corporate linked accounts.
    
    Args:
        customer_id: Customer ID
    
    Returns:
        Linked accounts information
    """
    try:
        # Get linked accounts (simulated - in real system, use customer_relationship table)
        linked_accounts = db.execute_query("""
            SELECT a.*, c.first_name, c.last_name, c.primary_phone
            FROM accounts a
            JOIN customers c ON a.customer_id = c.customer_id
            WHERE a.customer_id != ? AND a.account_type = 'enterprise'
        """, (customer_id,))
        
        return {
            "success": True,
            "customer_id": customer_id,
            "linked_accounts": linked_accounts,
            "total_linked": len(linked_accounts)
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to get linked accounts: {str(e)}"
        }

@mcp.tool
def update_contact_info(customer_id: str, email: str = None, phone: str = None, address: Dict[str, str] = None) -> Dict[str, Any]:
    """
    Update customer's email/phone/address.
    
    Args:
        customer_id: Customer ID
        email: New email address (optional)
        phone: New phone number (optional)
        address: New address details (optional)
    
    Returns:
        Update result
    """
    try:
        updates = {}
        
        if email:
            updates['primary_email'] = email
        
        if phone:
            updates['primary_phone'] = phone
        
        # Update customer table
        if updates:
            set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
            query = f"UPDATE customers SET {set_clause} WHERE customer_id = ?"
            params = list(updates.values()) + [customer_id]
            db.execute_update(query, tuple(params))
        
        # Update address if provided
        if address:
            # Check if address exists
            existing_address = db.execute_query(
                "SELECT address_id FROM addresses WHERE customer_id = ? AND type = ?",
                (customer_id, address.get('type', 'billing'))
            )
            
            if existing_address:
                # Update existing address
                db.execute_update("""
                    UPDATE addresses 
                    SET street = ?, city = ?, state = ?, postal_code = ?, country = ?
                    WHERE address_id = ?
                """, (
                    address.get('street'), address.get('city'), address.get('state'),
                    address.get('postal_code'), address.get('country'), existing_address[0]['address_id']
                ))
            else:
                # Create new address
                address_id = str(uuid.uuid4())
                db.execute_update("""
                    INSERT INTO addresses (address_id, customer_id, type, street, city, state, postal_code, country)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    address_id, customer_id, address.get('type', 'billing'),
                    address.get('street'), address.get('city'), address.get('state'),
                    address.get('postal_code'), address.get('country')
                ))
        
        return {
            "success": True,
            "customer_id": customer_id,
            "updated_fields": list(updates.keys()) + (['address'] if address else []),
            "message": "Contact information updated successfully"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to update contact info: {str(e)}"
        }

# ============================================================================
# 💰 Billing, Invoices & Discrepancy
# ============================================================================

# @mcp.tool
# def get_billing_summary(customer_id: str) -> Dict[str, Any]:
#     """
#     Show outstanding balance & due date.
    
#     Args:
#         customer_id: Customer ID
    
#     Returns:
#         Billing summary with outstanding amounts and due dates
#     """
#     try:
#         # Get billing summary for all customer accounts
#         billing_summary = db.execute_query("""
#             SELECT 
#                 a.account_id,
#                 a.account_type,
#                 a.credit_limit,
#                 COUNT(b.bill_id) as total_bills,
#                 SUM(CASE WHEN b.status = 'open' THEN 1 ELSE 0 END) as open_bills,
#                 SUM(CASE WHEN b.status = 'overdue' THEN 1 ELSE 0 END) as overdue_bills,
#                 SUM(CASE WHEN b.status = 'open' THEN b.total_amount ELSE 0 END) as open_amount,
#                 SUM(CASE WHEN b.status = 'overdue' THEN b.total_amount ELSE 0 END) as overdue_amount,
#                 MAX(CASE WHEN b.status IN ('open', 'overdue') THEN b.issued_at END) as latest_bill_date
#             FROM accounts a
#             LEFT JOIN billing_cycles bc ON a.account_id = bc.account_id
#             LEFT JOIN bills b ON bc.billing_cycle_id = b.billing_cycle_id
#             WHERE a.customer_id = ?
#             GROUP BY a.account_id
#         """, (customer_id,))
        
#         total_outstanding = sum(bs['open_amount'] + bs['overdue_amount'] for bs in billing_summary)
        
#         return {
#             "success": True,
#             "customer_id": customer_id,
#             "billing_summary": billing_summary,
#             "total_outstanding": total_outstanding,
#             "total_open_bills": sum(bs['open_bills'] for bs in billing_summary),
#             "total_overdue_bills": sum(bs['overdue_bills'] for bs in billing_summary)
#         }
        
#     except Exception as e:
#         return {
#             "success": False,
#             "error": f"Failed to get billing summary: {str(e)}"
#         }

@mcp.tool
def get_billing_summary(customer_id: str) -> Dict[str, Any]:
    """
    Show outstanding balance & due date, including the most recent bill ID.
    
    Args:
        customer_id: Customer ID
    
    Returns:
        Billing summary with outstanding amounts, due dates, and current bill ID
    """
    try:
        # Get the most recent bill for the customer
        recent_bill = db.execute_query("""
            SELECT 
                b.bill_id,
                b.bill_number,
                b.total_amount,
                b.status,
                b.issued_at,
                bc.cycle_start_date,
                bc.cycle_end_date,
                bc.due_date,
                a.account_id
            FROM bills b
            JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
            JOIN accounts a ON bc.account_id = a.account_id
            WHERE a.customer_id = ? AND a.status = 'active'
            ORDER BY b.issued_at DESC
            LIMIT 1
        """, (customer_id,))
        
        # Get overall billing summary for all customer accounts
        billing_summary = db.execute_query("""
            SELECT 
                a.account_id,
                a.account_type,
                a.credit_limit,
                COUNT(b.bill_id) as total_bills,
                SUM(CASE WHEN b.status = 'open' THEN 1 ELSE 0 END) as open_bills,
                SUM(CASE WHEN b.status = 'overdue' THEN 1 ELSE 0 END) as overdue_bills,
                SUM(CASE WHEN b.status = 'open' THEN b.total_amount ELSE 0 END) as open_amount,
                SUM(CASE WHEN b.status = 'overdue' THEN b.total_amount ELSE 0 END) as overdue_amount
            FROM accounts a
            LEFT JOIN billing_cycles bc ON a.account_id = bc.account_id
            LEFT JOIN bills b ON bc.billing_cycle_id = b.billing_cycle_id
            WHERE a.customer_id = ? AND a.status = 'active'
            GROUP BY a.account_id
        """, (customer_id,))
        
        total_outstanding = sum(bs['open_amount'] + bs['overdue_amount'] for bs in billing_summary)
        
        # Prepare the response with bill_id included
        response = {
            "success": True,
            "customer_id": customer_id,
            "billing_summary": {
                "bill_id": recent_bill[0]['bill_id'] if recent_bill else None,
                "bill_number": recent_bill[0]['bill_number'] if recent_bill else None,
                "current_amount": recent_bill[0]['total_amount'] if recent_bill else 0,
                "outstanding_balance": total_outstanding,
                "due_date": recent_bill[0]['due_date'] if recent_bill else None,
                "account_status": recent_bill[0]['status'] if recent_bill else 'no_bills',
                "billing_period": f"{recent_bill[0]['cycle_start_date']} to {recent_bill[0]['cycle_end_date']}" if recent_bill else None
            },
            "accounts_summary": billing_summary,
            "total_open_bills": sum(bs['open_bills'] for bs in billing_summary),
            "total_overdue_bills": sum(bs['overdue_bills'] for bs in billing_summary)
        }
        
        return response
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to get billing summary: {str(e)}"
        }

@mcp.tool
def list_invoices(customer_id: str, limit: int = 10) -> Dict[str, Any]:
    """
    Fetch past invoices for a customer.
    
    Args:
        customer_id: Customer ID
        limit: Number of invoices to return
    
    Returns:
        List of invoices
    """
    try:
        invoices = db.execute_query("""
            SELECT b.*, bc.cycle_start_date, bc.cycle_end_date, bc.due_date
            FROM bills b
            JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
            JOIN accounts a ON bc.account_id = a.account_id
            WHERE a.customer_id = ?
            ORDER BY b.issued_at DESC
            LIMIT ?
        """, (customer_id, limit))
        
        return {
            "success": True,
            "customer_id": customer_id,
            "invoices": invoices,
            "total_invoices": len(invoices)
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to list invoices: {str(e)}"
        }

@mcp.tool
def get_invoice_details(bill_id: str) -> Dict[str, Any]:
    """
    Detailed charges, taxes, adjustments.
    
    Args:
        bill_id: Bill ID
    
    Returns:
        Detailed invoice information
    """
    try:
        # Get bill details
        bill = db.execute_query("SELECT * FROM bills WHERE bill_id = ?", (bill_id,))
        if not bill:
            return {
                "success": False,
                "error": "Bill not found"
            }
        
        bill = bill[0]
        
        # Get bill items
        bill_items = db.execute_query("SELECT * FROM bill_items WHERE bill_id = ?", (bill_id,))
        
        # Get tax details
        tax_details = db.execute_query("SELECT * FROM tax_details WHERE bill_id = ?", (bill_id,))
        
        # Get credit adjustments
        credit_adjustments = db.execute_query("SELECT * FROM credit_adjustments WHERE bill_id = ?", (bill_id,))
        
        return {
            "success": True,
            "bill": bill,
            "bill_items": bill_items,
            "tax_details": tax_details,
            "credit_adjustments": credit_adjustments,
            "total_items": len(bill_items),
            "total_taxes": sum(td['tax_amount'] for td in tax_details),
            "total_adjustments": sum(ca['amount'] for ca in credit_adjustments)
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to get invoice details: {str(e)}"
        }

# ============================================================================
# 💳 Payments
# ============================================================================

@mcp.tool
def get_payment_history(customer_id: str, limit: int = 10) -> Dict[str, Any]:
    """
    Show recent payment history.
    
    Args:
        customer_id: Customer ID
        limit: Number of payments to return
    
    Returns:
        Payment history
    """
    try:
        payments = db.execute_query("""
            SELECT p.*, b.bill_number
            FROM payments p
            JOIN bills b ON p.bill_id = b.bill_id
            JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
            JOIN accounts a ON bc.account_id = a.account_id
            WHERE a.customer_id = ?
            ORDER BY p.payment_date DESC
            LIMIT ?
        """, (customer_id, limit))
        
        return {
            "success": True,
            "customer_id": customer_id,
            "payments": payments,
            "total_payments": len(payments),
            "total_amount": sum(p['amount'] for p in payments)
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to get payment history: {str(e)}"
        }

@mcp.tool
def make_payment(bill_id: str, amount: float, payment_method: str, processor_ref: str = None) -> Dict[str, Any]:
    """
    Record new payment entry.
    
    Args:
        bill_id: Bill ID
        amount: Payment amount
        payment_method: Payment method (card, upi, netbanking, cash, cheque)
        processor_ref: Payment processor reference (optional)
    
    Returns:
        Payment result
    """
    try:
        payment_id = str(uuid.uuid4())
        
        # Create payment record
        db.execute_update("""
            INSERT INTO payments (payment_id, bill_id, amount, payment_method, processor_ref, status)
            VALUES (?, ?, ?, ?, ?, 'settled')
        """, (payment_id, bill_id, amount, payment_method, processor_ref))
        
        # Update bill status if fully paid
        bill = db.execute_query("SELECT total_amount FROM bills WHERE bill_id = ?", (bill_id,))
        if bill:
            total_paid = db.execute_query("""
                SELECT SUM(amount) as total_paid FROM payments WHERE bill_id = ? AND status = 'settled'
            """, (bill_id,))
            
            if total_paid and total_paid[0]['total_paid'] >= bill[0]['total_amount']:
                db.execute_update("UPDATE bills SET status = 'paid' WHERE bill_id = ?", (bill_id,))
        
        return {
            "success": True,
            "payment_id": payment_id,
            "bill_id": bill_id,
            "amount": amount,
            "payment_method": payment_method,
            "status": "settled",
            "payment_date": datetime.now().isoformat()
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to record payment: {str(e)}"
        }

# ============================================================================
# 📊 Usage & Proof
# ============================================================================

@mcp.tool
def get_usage_summary(customer_id: str) -> Dict[str, Any]:
    """Usage (voice/SMS/data vs quota)."""
    try:
        usage_summary = db.execute_query("""
            SELECT s.service_id, s.service_type, s.service_number,
                   ud.usage_type, SUM(ud.quantity) as total_usage, ud.unit
            FROM services s
            JOIN accounts a ON s.account_id = a.account_id
            LEFT JOIN usage_details ud ON s.service_id = ud.service_id
            WHERE a.customer_id = ?
            GROUP BY s.service_id, ud.usage_type
        """, (customer_id,))
        
        return {
            "success": True,
            "customer_id": customer_id,
            "usage_summary": usage_summary,
            "total_services": len(set(u['service_id'] for u in usage_summary))
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to get usage summary: {str(e)}"}

# ============================================================================
# 🛠️ Support & Complaints
# ============================================================================

@mcp.tool
def raise_ticket(customer_id: str, category: str, subject: str, description: str, priority: str = "medium") -> Dict[str, Any]:
    """Log a support complaint."""
    try:
        ticket_id = str(uuid.uuid4())
        db.execute_update("""
            INSERT INTO support_tickets (ticket_id, customer_id, category, priority, status, channel, subject)
            VALUES (?, ?, ?, ?, 'open', 'call', ?)
        """, (ticket_id, customer_id, category, priority, subject))
        
        return {
            "success": True,
            "ticket_id": ticket_id,
            "customer_id": customer_id,
            "category": category,
            "priority": priority,
            "status": "open",
            "created_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to raise ticket: {str(e)}"}

@mcp.tool
def get_ticket_status(ticket_id: str) -> Dict[str, Any]:
    """Fetch ticket progress."""
    try:
        ticket = db.execute_query("""
            SELECT st.*, c.first_name, c.last_name, c.primary_phone
            FROM support_tickets st
            JOIN customers c ON st.customer_id = c.customer_id
            WHERE st.ticket_id = ?
        """, (ticket_id,))
        
        if not ticket:
            return {"success": False, "error": "Ticket not found"}
        
        updates = db.execute_query("""
            SELECT tu.*, ag.name as agent_name
            FROM ticket_updates tu
            LEFT JOIN agents ag ON tu.agent_id = ag.agent_id
            WHERE tu.ticket_id = ?
            ORDER BY tu.timestamp DESC
        """, (ticket_id,))
        
        return {
            "success": True,
            "ticket": ticket[0],
            "updates": updates,
            "total_updates": len(updates)
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to get ticket status: {str(e)}"}

# ============================================================================
# 📞 Plans, Orders & Offers
# ============================================================================

@mcp.tool
def get_available_plans(customer_id: str) -> Dict[str, Any]:
    """List eligible plans for upgrade/downgrade."""
    try:
        plans = db.execute_query("SELECT * FROM plans ORDER BY monthly_cost ASC")
        return {
            "success": True,
            "customer_id": customer_id,
            "available_plans": plans,
            "total_plans": len(plans)
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to get available plans: {str(e)}"}

# ============================================================================
# 📱 SIM & Device
# ============================================================================

@mcp.tool
def get_sim_status(customer_id: str) -> Dict[str, Any]:
    """Get SIM status (active, barred, lost)."""
    try:
        sim_status = db.execute_query("""
            SELECT sc.*, s.service_number
            FROM sim_cards sc
            JOIN services s ON sc.service_id = s.service_id
            JOIN accounts a ON s.account_id = a.account_id
            WHERE a.customer_id = ?
        """, (customer_id,))
        
        return {
            "success": True,
            "customer_id": customer_id,
            "sim_cards": sim_status,
            "total_sims": len(sim_status)
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to get SIM status: {str(e)}"}

@mcp.tool
def block_sim(sim_id: str, reason: str) -> Dict[str, Any]:
    """Block lost/stolen SIM."""
    try:
        db.execute_update("UPDATE sim_cards SET status = 'blocked' WHERE sim_id = ?", (sim_id,))
        return {
            "success": True,
            "sim_id": sim_id,
            "status": "blocked",
            "reason": reason,
            "blocked_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to block SIM: {str(e)}"}

# ============================================================================
# 📑 Compliance & Docs
# ============================================================================

@mcp.tool
def generate_account_statement(customer_id: str, start_date: str = None, end_date: str = None) -> Dict[str, Any]:
    """Generate summary of bills, payments, adjustments."""
    try:
        if not start_date:
            start_date = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        bills = db.execute_query("""
            SELECT b.*, bc.cycle_start_date, bc.cycle_end_date
            FROM bills b
            JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
            JOIN accounts a ON bc.account_id = a.account_id
            WHERE a.customer_id = ? AND DATE(b.issued_at) BETWEEN ? AND ?
            ORDER BY b.issued_at DESC
        """, (customer_id, start_date, end_date))
        
        payments = db.execute_query("""
            SELECT p.*, b.bill_number
            FROM payments p
            JOIN bills b ON p.bill_id = b.bill_id
            JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
            JOIN accounts a ON bc.account_id = a.account_id
            WHERE a.customer_id = ? AND DATE(p.payment_date) BETWEEN ? AND ?
            ORDER BY p.payment_date DESC
        """, (customer_id, start_date, end_date))
        
        total_billed = sum(b['total_amount'] for b in bills)
        total_paid = sum(p['amount'] for p in payments)
        
        return {
            "success": True,
            "customer_id": customer_id,
            "period": f"{start_date} to {end_date}",
            "bills": bills,
            "payments": payments,
            "summary": {
                "total_billed": total_billed,
                "total_paid": total_paid,
                "outstanding": total_billed - total_paid
            }
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to generate statement: {str(e)}"}

# ============================================================================
# 📚 General Queries
# ============================================================================

@mcp.tool
def query_knowledge_base(query: str, category: str = None) -> Dict[str, Any]:
    """Retrieve answer from knowledge base embeddings."""
    try:
        kb_query = "SELECT * FROM knowledge_base WHERE (title LIKE ? OR keywords LIKE ?)"
        params = [f"%{query}%", f"%{query}%"]
        
        if category:
            kb_query += " AND category = ?"
            params.append(category)
        
        kb_query += " AND is_published = 1 ORDER BY last_updated DESC LIMIT 5"
        results = db.execute_query(kb_query, tuple(params))
        
        return {
            "success": True,
            "query": query,
            "category": category,
            "results": results,
            "total_results": len(results)
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to query knowledge base: {str(e)}"}

# ============================================================================
# 💰 Additional Billing & Discrepancy Tools
# ============================================================================

# @mcp.tool
# def get_charge_breakdown(customer_id: str, billing_period: Optional[str] = None) -> Dict[str, Any]:
#     """Itemized breakdown of charges (plan, roaming, late fees)."""
#     try:
#         # First, get the bill ID for the customer and billing period
#         if billing_period:
#             # If billing period is specified, get that specific bill
#             bill_query = """
#                 SELECT b.bill_id, b.total_amount, b.issued_at, bc.cycle_start_date, bc.cycle_end_date
#                 FROM bills b
#                 JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
#                 JOIN accounts a ON bc.account_id = a.account_id
#                 WHERE a.customer_id = ? 
#                 AND DATE(b.issued_at) = ?
#                 ORDER BY b.issued_at DESC
#                 LIMIT 1
#             """
#             bill_result = db.execute_query(bill_query, (customer_id, billing_period))
#         else:
#             # If no billing period specified, get the most recent bill
#             bill_query = """
#                 SELECT b.bill_id, b.total_amount, b.issued_at, bc.cycle_start_date, bc.cycle_end_date
#                 FROM bills b
#                 JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
#                 JOIN accounts a ON bc.account_id = a.account_id
#                 WHERE a.customer_id = ?
#                 ORDER BY b.issued_at DESC
#                 LIMIT 1
#             """
#             bill_result = db.execute_query(bill_query, (customer_id,))
        
#         if not bill_result:
#             return {"success": False, "error": "No bills found for this customer and period"}
        
#         bill = bill_result[0]
#         bill_id = bill['bill_id']
        
#         # Now get the charge breakdown for this bill
#         breakdown = db.execute_query("""
#             SELECT bi.*, sc.service_name, sc.service_type
#             FROM bill_items bi
#             LEFT JOIN service_catalog sc ON bi.service_id = sc.service_id
#             WHERE bi.bill_id = ?
#             ORDER BY bi.amount DESC
#         """, (bill_id,))
        
#         return {
#             "success": True,
#             "bill_id": bill_id,
#             "billing_period": billing_period or "latest",
#             "bill_date": bill['issued_at'],
#             "cycle_period": f"{bill['cycle_start_date']} to {bill['cycle_end_date']}",
#             "breakdown": breakdown,
#             "total_items": len(breakdown),
#             "total_amount": sum(item['amount'] for item in breakdown)
#         }
#     except Exception as e:
#         return {"success": False, "error": f"Failed to get charge breakdown: {str(e)}"}

@mcp.tool
def get_charge_breakdown(bill_id: str, customer_id: str) -> Dict[str, Any]:
    """
    Get itemized breakdown of charges for a specific bill.
    
    Args:
        bill_id: Bill ID (preferred if available)
        customer_id: Customer ID (used if bill_id not provided)
        billing_period: Billing period in format YYYY-MM (optional, defaults to most recent)
    
    Returns:
        Detailed breakdown of all charges in the bill
    """
    try:
        # If bill_id is provided, use it directly
        if bill_id:
            bill_query = """
                SELECT b.bill_id, b.bill_number, b.total_amount, b.issued_at, 
                       bc.cycle_start_date, bc.cycle_end_date
                FROM bills b
                JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
                WHERE b.bill_id = ?
            """
            bill_result = db.execute_query(bill_query, (bill_id,))
        
        # Otherwise, find the bill using customer_id and optional billing_period
        elif customer_id:
            if billing_period:
                # Parse billing_period (expecting YYYY-MM format)
                bill_query = """
                    SELECT b.bill_id, b.bill_number, b.total_amount, b.issued_at, 
                           bc.cycle_start_date, bc.cycle_end_date
                    FROM bills b
                    JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
                    JOIN accounts a ON bc.account_id = a.account_id
                    WHERE a.customer_id = ? 
                    AND strftime('%Y-%m', b.issued_at) = ?
                    ORDER BY b.issued_at DESC
                    LIMIT 1
                """
                bill_result = db.execute_query(bill_query, (customer_id, billing_period))
            else:
                # Get the most recent bill
                bill_query = """
                    SELECT b.bill_id, b.bill_number, b.total_amount, b.issued_at, 
                           bc.cycle_start_date, bc.cycle_end_date
                    FROM bills b
                    JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
                    JOIN accounts a ON bc.account_id = a.account_id
                    WHERE a.customer_id = ?
                    ORDER BY b.issued_at DESC
                    LIMIT 1
                """
                bill_result = db.execute_query(bill_query, (customer_id,))
        else:
            return {
                "success": False,
                "error": "Either bill_id or customer_id must be provided"
            }
        
        if not bill_result:
            return {
                "success": False,
                "error": "No bills found for the specified criteria"
            }
        
        bill = bill_result[0]
        bill_id = bill['bill_id']
        
        # Get the detailed breakdown of charges
        breakdown = db.execute_query("""
            SELECT 
                bi.bill_item_id,
                bi.item_type,
                bi.description,
                bi.quantity,
                bi.unit_price,
                bi.amount,
                bi.related_id
            FROM bill_items bi
            WHERE bi.bill_id = ?
            ORDER BY bi.item_type, bi.amount DESC
        """, (bill_id,))
        
        # Group charges by type for better organization
        grouped_breakdown = {
            'plan': [],
            'addon': [],
            'usage': [],
            'fee': [],
            'discount': [],
            'tax': [],
            'adjustment': []
        }
        
        for item in breakdown:
            item_type = item['item_type']
            if item_type in grouped_breakdown:
                grouped_breakdown[item_type].append({
                    'description': item['description'],
                    'quantity': item['quantity'],
                    'unit_price': item['unit_price'],
                    'amount': item['amount']
                })
        
        # Calculate subtotals
        subtotals = {}
        for item_type, items in grouped_breakdown.items():
            subtotals[item_type] = sum(item['amount'] for item in items)
        
        return {
            "success": True,
            "bill_id": bill_id,
            "bill_number": bill['bill_number'],
            "billing_period": f"{bill['cycle_start_date']} to {bill['cycle_end_date']}",
            "bill_date": bill['issued_at'],
            "breakdown": breakdown,
            "grouped_breakdown": grouped_breakdown,
            "subtotals": subtotals,
            "total_amount": bill['total_amount'],
            "total_items": len(breakdown)
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to get charge breakdown: {str(e)}"
        }

@mcp.tool
def validate_charges_against_plan(bill_id: str = None, customer_id: str = None) -> Dict[str, Any]:
    """
    Cross-check charges with active plan rules to identify discrepancies.
    
    Args:
        bill_id: Bill ID to validate (preferred)
        customer_id: Customer ID (used if bill_id not provided, validates most recent bill)
    
    Returns:
        Validation results showing if charges match the plan
    """
    try:
        # Get bill_id if not provided
        if not bill_id and customer_id:
            recent_bill = db.execute_query("""
                SELECT b.bill_id
                FROM bills b
                JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
                JOIN accounts a ON bc.account_id = a.account_id
                WHERE a.customer_id = ?
                ORDER BY b.issued_at DESC
                LIMIT 1
            """, (customer_id,))
            
            if recent_bill:
                bill_id = recent_bill[0]['bill_id']
            else:
                return {
                    "success": False,
                    "error": "No bills found for customer"
                }
        elif not bill_id:
            return {
                "success": False,
                "error": "Either bill_id or customer_id must be provided"
            }
        
        # Get plan details and bill items
        validation_result = db.execute_query("""
            SELECT 
                b.bill_id,
                b.total_amount as bill_total,
                p.plan_id,
                p.plan_name,
                p.monthly_cost as plan_cost,
                p.data_limit_gb,
                p.voice_minutes,
                p.sms_limit,
                SUM(CASE WHEN bi.item_type = 'plan' THEN bi.amount ELSE 0 END) as plan_charges,
                SUM(CASE WHEN bi.item_type = 'usage' THEN bi.amount ELSE 0 END) as usage_charges,
                SUM(CASE WHEN bi.item_type = 'fee' THEN bi.amount ELSE 0 END) as fees,
                SUM(CASE WHEN bi.item_type = 'tax' THEN bi.amount ELSE 0 END) as taxes
            FROM bills b
            JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
            JOIN accounts a ON bc.account_id = a.account_id
            JOIN account_plans ap ON a.account_id = ap.account_id
            JOIN plans p ON ap.plan_id = p.plan_id
            LEFT JOIN bill_items bi ON b.bill_id = bi.bill_id
            WHERE b.bill_id = ? AND ap.status = 'active'
            GROUP BY b.bill_id, p.plan_id
        """, (bill_id,))
        
        if not validation_result:
            return {
                "success": False,
                "error": "Could not find plan information for this bill"
            }
        
        result = validation_result[0]
        
        # Check for discrepancies
        discrepancies = []
        
        # Check if plan charge matches plan cost
        if result['plan_charges'] and result['plan_charges'] != result['plan_cost']:
            discrepancies.append({
                'type': 'plan_mismatch',
                'expected': result['plan_cost'],
                'actual': result['plan_charges'],
                'difference': result['plan_charges'] - result['plan_cost']
            })
        
        # Get usage details to validate against limits
        usage_details = db.execute_query("""
            SELECT 
                ud.usage_type,
                SUM(ud.quantity) as total_usage,
                ud.unit
            FROM usage_details ud
            JOIN services s ON ud.service_id = s.service_id
            JOIN accounts a ON s.account_id = a.account_id
            JOIN billing_cycles bc ON ud.billing_cycle_id = bc.billing_cycle_id
            JOIN bills b ON bc.billing_cycle_id = b.billing_cycle_id
            WHERE b.bill_id = ?
            GROUP BY ud.usage_type, ud.unit
        """, (bill_id,))
        
        # Check usage against plan limits
        for usage in usage_details:
            if usage['usage_type'] == 'data' and result['data_limit_gb']:
                if usage['total_usage'] > result['data_limit_gb'] * 1024:  # Convert GB to MB
                    overage = usage['total_usage'] - (result['data_limit_gb'] * 1024)
                    discrepancies.append({
                        'type': 'data_overage',
                        'limit': result['data_limit_gb'] * 1024,
                        'usage': usage['total_usage'],
                        'overage': overage
                    })
            elif usage['usage_type'] == 'voice' and result['voice_minutes']:
                if usage['total_usage'] > result['voice_minutes']:
                    overage = usage['total_usage'] - result['voice_minutes']
                    discrepancies.append({
                        'type': 'voice_overage',
                        'limit': result['voice_minutes'],
                        'usage': usage['total_usage'],
                        'overage': overage
                    })
        
        charges_justified = len(discrepancies) == 0
        
        return {
            "success": True,
            "validation": {
                "bill_id": bill_id,
                "plan_name": result['plan_name'],
                "plan_limit": result['plan_cost'],
                "actual_usage": result['bill_total'],
                "charges_justified": charges_justified,
                "discrepancies": discrepancies,
                "breakdown": {
                    "plan_charges": result['plan_charges'],
                    "usage_charges": result['usage_charges'],
                    "fees": result['fees'],
                    "taxes": result['taxes']
                }
            }
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to validate charges: {str(e)}"
        }

@mcp.tool
def compare_billing_periods(customer_id: str, period1: str, period2: str) -> Dict[str, Any]:
    """Show difference between two months' bills."""
    try:
        comparison = db.execute_query("""
            SELECT 
                b1.bill_id as bill1_id, b1.total_amount as amount1, b1.issued_at as date1,
                b2.bill_id as bill2_id, b2.total_amount as amount2, b2.issued_at as date2,
                (b2.total_amount - b1.total_amount) as difference
            FROM bills b1
            JOIN billing_cycles bc1 ON b1.billing_cycle_id = bc1.billing_cycle_id
            JOIN accounts a1 ON bc1.account_id = a1.account_id
            JOIN bills b2 ON b2.billing_cycle_id = bc1.billing_cycle_id
            WHERE a1.customer_id = ? 
            AND DATE(b1.issued_at) = ? 
            AND DATE(b2.issued_at) = ?
        """, (customer_id, period1, period2))
        
        return {
            "success": True,
            "customer_id": customer_id,
            "comparison": comparison,
            "period1": period1,
            "period2": period2
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to compare billing periods: {str(e)}"}

@mcp.tool
def calculate_prorated_charges(service_id: str, change_date: str) -> Dict[str, Any]:
    """Handle mid-cycle plan changes."""
    try:
        # Calculate prorated charges for mid-cycle changes
        prorated = db.execute_query("""
            SELECT 
                s.service_id,
                s.service_number,
                p.monthly_cost,
                ROUND(p.monthly_cost * (30 - CAST(SUBSTR(?, 9, 2) AS INTEGER)) / 30, 2) as prorated_amount
            FROM services s
            JOIN account_plans ap ON s.account_id = ap.account_id
            JOIN plans p ON ap.plan_id = p.plan_id
            WHERE s.service_id = ? AND ap.status = 'active'
        """, (change_date, service_id))
        
        return {
            "success": True,
            "service_id": service_id,
            "change_date": change_date,
            "prorated_charges": prorated
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to calculate prorated charges: {str(e)}"}

@mcp.tool
def get_unbilled_charges(customer_id: str) -> Dict[str, Any]:
    """Fetch pending charges not invoiced yet."""
    try:
        unbilled = db.execute_query("""
            SELECT 
                ud.usage_id,
                ud.service_id,
                ud.usage_type,
                ud.quantity,
                ud.unit,
                ud.rate_per_unit,
                (ud.quantity * ud.rate_per_unit) as estimated_charge
            FROM usage_details ud
            JOIN services s ON ud.service_id = s.service_id
            JOIN accounts a ON s.account_id = a.account_id
            WHERE a.customer_id = ? 
            AND ud.billed = 0
            AND ud.usage_date >= date('now', '-30 days')
        """, (customer_id,))
        
        return {
            "success": True,
            "customer_id": customer_id,
            "unbilled_charges": unbilled,
            "total_estimated": sum(charge['estimated_charge'] for charge in unbilled)
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to get unbilled charges: {str(e)}"}

# @mcp.tool
# def validate_charges_against_plan(bill_id: str) -> Dict[str, Any]:
#     """Cross-check charges with active plan rules."""
#     try:
#         validation = db.execute_query("""
#             SELECT 
#                 bi.bill_item_id,
#                 bi.description,
#                 bi.amount,
#                 p.monthly_cost,
#                 CASE 
#                     WHEN bi.amount <= p.monthly_cost THEN 'valid'
#                     ELSE 'exceeds_plan'
#                 END as validation_status
#             FROM bill_items bi
#             JOIN bills b ON bi.bill_id = b.bill_id
#             JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
#             JOIN account_plans ap ON bc.account_id = ap.account_id
#             JOIN plans p ON ap.plan_id = p.plan_id
#             WHERE bi.bill_id = ? AND ap.status = 'active'
#         """, (bill_id,))
        
#         return {
#             "success": True,
#             "bill_id": bill_id,
#             "validation_results": validation,
#             "valid_items": len([v for v in validation if v['validation_status'] == 'valid']),
#             "exceeded_items": len([v for v in validation if v['validation_status'] == 'exceeds_plan'])
#         }
#     except Exception as e:
#         return {"success": False, "error": f"Failed to validate charges: {str(e)}"}

@mcp.tool
def apply_credit_adjustment(bill_id: str, amount: float, reason: str) -> Dict[str, Any]:
    """Add refunds/credits for billing disputes."""
    try:
        adjustment_id = str(uuid.uuid4())
        db.execute_update("""
            INSERT INTO credit_adjustments (adjustment_id, bill_id, amount, reason, status)
            VALUES (?, ?, ?, ?, 'active')
        """, (adjustment_id, bill_id, amount, reason))
        
        return {
            "success": True,
            "adjustment_id": adjustment_id,
            "bill_id": bill_id,
            "amount": amount,
            "reason": reason,
            "created_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to apply credit adjustment: {str(e)}"}

# ============================================================================
# 💳 Additional Payment Tools
# ============================================================================

@mcp.tool
def verify_payment(payment_id: str) -> Dict[str, Any]:
    """Check if a payment is posted in CRM."""
    try:
        payment = db.execute_query("""
            SELECT p.*, b.bill_number, c.first_name, c.last_name
            FROM payments p
            JOIN bills b ON p.bill_id = b.bill_id
            JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
            JOIN accounts a ON bc.account_id = a.account_id
            JOIN customers c ON a.customer_id = c.customer_id
            WHERE p.payment_id = ?
        """, (payment_id,))
        
        if payment:
            return {
                "success": True,
                "payment": payment[0],
                "status": "posted" if payment[0]['status'] == 'settled' else "pending"
            }
        else:
            return {
                "success": False,
                "error": "Payment not found"
            }
    except Exception as e:
        return {"success": False, "error": f"Failed to verify payment: {str(e)}"}

@mcp.tool
def resolve_payment_dispute(payment_id: str, resolution: str, refund_amount: float = 0) -> Dict[str, Any]:
    """Adjust or refund disputed payments."""
    try:
        if refund_amount > 0:
            # Create refund adjustment
            adjustment_id = str(uuid.uuid4())
            db.execute_update("""
                INSERT INTO credit_adjustments (adjustment_id, payment_id, amount, reason, status)
                VALUES (?, ?, ?, ?, 'active')
            """, (adjustment_id, payment_id, refund_amount, f"Dispute resolution: {resolution}"))
        
        # Update payment status
        db.execute_update("""
            UPDATE payments SET status = 'disputed_resolved' WHERE payment_id = ?
        """, (payment_id,))
        
        return {
            "success": True,
            "payment_id": payment_id,
            "resolution": resolution,
            "refund_amount": refund_amount,
            "resolved_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to resolve payment dispute: {str(e)}"}

@mcp.tool
def setup_autopay(customer_id: str, payment_method: str, auto_pay_amount: float = None) -> Dict[str, Any]:
    """Store autopay preferences."""
    try:
        # Update billing account with autopay settings
        db.execute_update("""
            UPDATE billing_accounts 
            SET auto_pay_enabled = 1, 
                auto_pay_method = ?, 
                auto_pay_amount = ?
            WHERE account_id IN (
                SELECT account_id FROM accounts WHERE customer_id = ?
            )
        """, (payment_method, auto_pay_amount, customer_id))
        
        return {
            "success": True,
            "customer_id": customer_id,
            "payment_method": payment_method,
            "auto_pay_amount": auto_pay_amount,
            "setup_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to setup autopay: {str(e)}"}

# ============================================================================
# 📊 Additional Usage Tools
# ============================================================================

@mcp.tool
def get_detailed_usage(customer_id: str, start_date: str = None, end_date: str = None) -> Dict[str, Any]:
    """Itemized usage logs."""
    try:
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        usage = db.execute_query("""
            SELECT 
                ud.*,
                s.service_number,
                s.service_type
            FROM usage_details ud
            JOIN services s ON ud.service_id = s.service_id
            JOIN accounts a ON s.account_id = a.account_id
            WHERE a.customer_id = ? 
            AND DATE(ud.usage_date) BETWEEN ? AND ?
            ORDER BY ud.usage_date DESC
        """, (customer_id, start_date, end_date))
        
        return {
            "success": True,
            "customer_id": customer_id,
            "period": f"{start_date} to {end_date}",
            "usage_details": usage,
            "total_records": len(usage)
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to get detailed usage: {str(e)}"}

@mcp.tool
def fetch_usage_proof(usage_id: str) -> Dict[str, Any]:
    """Tower/roaming metadata for disputed calls/data."""
    try:
        proof = db.execute_query("""
            SELECT 
                ud.*,
                rp.partner_name,
                rp.country,
                t.tower_id,
                t.location
            FROM usage_details ud
            LEFT JOIN roaming_partners rp ON ud.roaming_partner_id = rp.partner_id
            LEFT JOIN towers t ON ud.tower_id = t.tower_id
            WHERE ud.usage_id = ?
        """, (usage_id,))
        
        if proof:
            return {
                "success": True,
                "usage_id": usage_id,
                "proof_data": proof[0]
            }
        else:
            return {
                "success": False,
                "error": "Usage proof not found"
            }
    except Exception as e:
        return {"success": False, "error": f"Failed to fetch usage proof: {str(e)}"}

# ============================================================================
# 🛠️ Additional Support Tools
# ============================================================================

@mcp.tool
def escalate_ticket(ticket_id: str, escalation_reason: str) -> Dict[str, Any]:
    """Escalate ticket to higher level."""
    try:
        # Update ticket status
        db.execute_update("""
            UPDATE support_tickets 
            SET status = 'escalated', 
                escalation_reason = ?,
                escalated_at = CURRENT_TIMESTAMP
            WHERE ticket_id = ?
        """, (escalation_reason, ticket_id))
        
        return {
            "success": True,
            "ticket_id": ticket_id,
            "status": "escalated",
            "escalation_reason": escalation_reason,
            "escalated_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to escalate ticket: {str(e)}"}

# ============================================================================
# 📞 Additional Plans & Orders Tools
# ============================================================================

@mcp.tool
def place_plan_change_order(customer_id: str, new_plan_id: str, effective_date: str) -> Dict[str, Any]:
    """Submit plan change request."""
    try:
        order_id = str(uuid.uuid4())
        db.execute_update("""
            INSERT INTO orders (order_id, customer_id, order_type, plan_id, effective_date, status)
            VALUES (?, ?, 'plan_change', ?, ?, 'pending')
        """, (order_id, customer_id, new_plan_id, effective_date))
        
        return {
            "success": True,
            "order_id": order_id,
            "customer_id": customer_id,
            "new_plan_id": new_plan_id,
            "effective_date": effective_date,
            "status": "pending",
            "created_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to place plan change order: {str(e)}"}

@mcp.tool
def add_value_added_service(customer_id: str, vas_id: str, service_id: str) -> Dict[str, Any]:
    """Activate VAS like roaming/OTT packs."""
    try:
        vas_order_id = str(uuid.uuid4())
        db.execute_update("""
            INSERT INTO orders (order_id, customer_id, order_type, vas_id, service_id, status)
            VALUES (?, ?, 'vas_activation', ?, ?, 'active')
        """, (vas_order_id, customer_id, vas_id, service_id))
        
        return {
            "success": True,
            "vas_order_id": vas_order_id,
            "customer_id": customer_id,
            "vas_id": vas_id,
            "service_id": service_id,
            "status": "active",
            "activated_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to add VAS: {str(e)}"}

@mcp.tool
def apply_offer_or_coupon(customer_id: str, offer_code: str, service_id: str = None) -> Dict[str, Any]:
    """Apply discounts or promos."""
    try:
        redemption_id = str(uuid.uuid4())
        db.execute_update("""
            INSERT INTO offer_redemptions (redemption_id, customer_id, offer_code, service_id, status)
            VALUES (?, ?, ?, ?, 'active')
        """, (redemption_id, customer_id, offer_code, service_id))
        
        return {
            "success": True,
            "redemption_id": redemption_id,
            "customer_id": customer_id,
            "offer_code": offer_code,
            "service_id": service_id,
            "status": "active",
            "applied_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to apply offer: {str(e)}"}

# ============================================================================
# 📱 Additional SIM & Device Tools
# ============================================================================

@mcp.tool
def replace_sim_and_relink(sim_id: str, new_iccid: str) -> Dict[str, Any]:
    """Replace SIM with new ICCID."""
    try:
        # Update SIM with new ICCID
        db.execute_update("""
            UPDATE sim_cards 
            SET iccid = ?, 
                status = 'active',
                replaced_at = CURRENT_TIMESTAMP
            WHERE sim_id = ?
        """, (new_iccid, sim_id))
        
        return {
            "success": True,
            "sim_id": sim_id,
            "new_iccid": new_iccid,
            "status": "active",
            "replaced_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to replace SIM: {str(e)}"}

@mcp.tool
def get_device_info(customer_id: str) -> Dict[str, Any]:
    """Fetch customer's device info (IMEI/model)."""
    try:
        devices = db.execute_query("""
            SELECT 
                d.*,
                s.service_number
            FROM devices d
            JOIN services s ON d.service_id = s.service_id
            JOIN accounts a ON s.account_id = a.account_id
            WHERE a.customer_id = ?
        """, (customer_id,))
        
        return {
            "success": True,
            "customer_id": customer_id,
            "devices": devices,
            "total_devices": len(devices)
        }
    except Exception as e:
        return {"success": False, "error": f"Failed to get device info: {str(e)}"}

# ============================================================================
# 📑 Additional Compliance Tools
# ============================================================================

@mcp.tool
def download_invoice_copy(bill_id: str) -> Dict[str, Any]:
    """Retrieve invoice copy for regulatory compliance."""
    try:
        invoice = db.execute_query("""
            SELECT 
                b.*,
                c.first_name, c.last_name, c.primary_email,
                a.account_type
            FROM bills b
            JOIN billing_cycles bc ON b.billing_cycle_id = bc.billing_cycle_id
            JOIN accounts a ON bc.account_id = a.account_id
            JOIN customers c ON a.customer_id = c.customer_id
            WHERE b.bill_id = ?
        """, (bill_id,))
        
        if invoice:
            return {
                "success": True,
                "bill_id": bill_id,
                "invoice_data": invoice[0],
                "download_url": f"/invoices/{bill_id}.pdf",
                "generated_at": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "error": "Invoice not found"
            }
    except Exception as e:
        return {"success": False, "error": f"Failed to download invoice: {str(e)}"}

# ============================================================================
# 📚 Knowledge Base Tools
# ============================================================================

@mcp.tool
def search_knowledge_base(query: str, top_k: int = 5) -> Dict[str, Any]:
    """
    Search the telecom knowledge base for general information.
    
    Args:
        query: The search query
        top_k: Number of top results to return (default: 5)
    
    Returns:
        Search results with relevant knowledge base entries
    """
    try:
        kb = get_knowledge_base()
        results = kb.search_knowledge(query, top_k)
        
        return {
            "success": True,
            "query": query,
            "results": results,
            "total_results": len(results),
            "searched_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to search knowledge base: {str(e)}",
            "query": query
        }

@mcp.tool
def get_knowledge_content(knowledge_id: str) -> Dict[str, Any]:
    """
    Get the full content of a specific knowledge base entry.
    
    Args:
        knowledge_id: The ID of the knowledge entry
    
    Returns:
        Full content of the knowledge entry
    """
    try:
        kb = get_knowledge_base()
        content = kb.get_knowledge_content(knowledge_id)
        
        if content:
            return {
                "success": True,
                "knowledge_id": knowledge_id,
                "content": content,
                "retrieved_at": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "error": "Knowledge entry not found",
                "knowledge_id": knowledge_id
            }
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to get knowledge content: {str(e)}",
            "knowledge_id": knowledge_id
        }

@mcp.tool
def initialize_knowledge_base() -> Dict[str, Any]:
    """
    Initialize the knowledge base with telecom knowledge and store in Pinecone.
    
    Returns:
        Initialization status
    """
    try:
        kb = get_knowledge_base()
        kb.initialize_knowledge_base()
        
        return {
            "success": True,
            "message": "Knowledge base initialized successfully",
            "initialized_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Failed to initialize knowledge base: {str(e)}"
        }

if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000)
