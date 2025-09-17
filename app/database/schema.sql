-- Telecom CRM Database Schema
-- Based on the ERD diagram for service provider system

-- Enable foreign key constraints
PRAGMA foreign_keys = ON;

-- 1. Core Entities

-- Customers table
CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    dob DATE,
    primary_email TEXT UNIQUE,
    primary_phone TEXT UNIQUE,
    status TEXT CHECK(status IN ('active', 'inactive', 'fraud')) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Accounts table
CREATE TABLE accounts (
    account_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    account_type TEXT CHECK(account_type IN ('prepaid', 'postpaid', 'enterprise')) NOT NULL,
    brand TEXT,
    credit_limit NUMERIC DEFAULT 0,
    start_date DATE NOT NULL,
    status TEXT CHECK(status IN ('active', 'suspended', 'closed', 'due_block')) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

-- Services table
CREATE TABLE services (
    service_id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    service_type TEXT CHECK(service_type IN ('msisdn', 'broadband', 'iptv', 'iot')) NOT NULL,
    service_number TEXT UNIQUE NOT NULL,
    activation_date DATE NOT NULL,
    status TEXT CHECK(status IN ('active', 'suspended', 'terminated', 'pending_activation')) DEFAULT 'pending_activation',
    FOREIGN KEY (account_id) REFERENCES accounts(account_id) ON DELETE CASCADE
);

-- 2. Customer-Related Entities

-- Customer KYC table
CREATE TABLE customer_kyc (
    kyc_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    doc_type TEXT CHECK(doc_type IN ('passport', 'national_id', 'dl', 'other')) NOT NULL,
    doc_number TEXT NOT NULL,
    verification_status TEXT CHECK(verification_status IN ('pending', 'verified', 'rejected')) DEFAULT 'pending',
    verified_at TIMESTAMP,
    rejection_reason TEXT,
    document_url TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

-- Customer sentiment history table
CREATE TABLE customer_sentiment_history (
    sentiment_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    source TEXT CHECK(source IN ('call', 'chat', 'email', 'app')) NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sentiment_score NUMERIC,
    notes TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

-- Addresses table
CREATE TABLE addresses (
    address_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    type TEXT CHECK(type IN ('billing', 'service', 'shipping')) NOT NULL,
    street TEXT NOT NULL,
    city TEXT NOT NULL,
    state TEXT,
    postal_code TEXT,
    country TEXT NOT NULL,
    is_primary BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

-- Customer login table
CREATE TABLE customer_login (
    login_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    username TEXT UNIQUE NOT NULL,
    hashed_password TEXT NOT NULL,
    mfa_enabled BOOLEAN DEFAULT FALSE,
    last_login_timestamp TIMESTAMP,
    status TEXT CHECK(status IN ('active', 'locked', 'disabled')) DEFAULT 'active',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

-- Customer preferences table
CREATE TABLE customer_preferences (
    pref_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    opt_email BOOLEAN DEFAULT TRUE,
    opt_sms BOOLEAN DEFAULT TRUE,
    opt_whatsapp BOOLEAN DEFAULT FALSE,
    language TEXT DEFAULT 'en',
    timezone TEXT DEFAULT 'UTC',
    marketing_consent_version TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

-- Call logs table
CREATE TABLE call_logs (
    call_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    agent_id TEXT,
    call_start TIMESTAMP NOT NULL,
    call_end TIMESTAMP,
    call_summary TEXT,
    recording_url TEXT,
    sentiment_score NUMERIC,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id) ON DELETE SET NULL
);

-- Chat logs table
CREATE TABLE chat_logs (
    chat_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    agent_id TEXT,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP,
    transcript_url TEXT,
    sentiment_score NUMERIC,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id) ON DELETE SET NULL
);

-- Payment methods table
CREATE TABLE payment_methods (
    method_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    type TEXT CHECK(type IN ('card', 'upi', 'netbanking')) NOT NULL,
    masked_details TEXT NOT NULL,
    expiry_date DATE,
    is_default BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

-- Customer segments table
CREATE TABLE customer_segments (
    segment_map_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    segment TEXT CHECK(segment IN ('VIP', 'HighARPU', 'ChurnRisk', 'Student', 'Senior', 'SMB')) NOT NULL,
    score NUMERIC,
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

-- 3. Account and Billing-Related Entities

-- Billing cycles table
CREATE TABLE billing_cycles (
    billing_cycle_id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    cycle_start_date DATE NOT NULL,
    cycle_end_date DATE NOT NULL,
    due_date DATE NOT NULL,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (account_id) REFERENCES accounts(account_id) ON DELETE CASCADE
);

-- Contracts table
CREATE TABLE contracts (
    contract_id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    contract_version TEXT NOT NULL,
    term_months INTEGER NOT NULL,
    early_termination_fee NUMERIC DEFAULT 0,
    start_date DATE NOT NULL,
    end_date DATE,
    auto_renew BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (account_id) REFERENCES accounts(account_id) ON DELETE CASCADE
);

-- Plans table
CREATE TABLE plans (
    plan_id TEXT PRIMARY KEY,
    plan_code TEXT UNIQUE NOT NULL,
    plan_name TEXT NOT NULL,
    type TEXT CHECK(type IN ('voice', 'data', 'broadband', 'combo')) NOT NULL,
    monthly_cost NUMERIC NOT NULL,
    data_limit_gb NUMERIC,
    voice_minutes INTEGER,
    sms_limit INTEGER,
    speed_mbps INTEGER,
    is_promotional BOOLEAN DEFAULT FALSE
);

-- Account plans table
CREATE TABLE account_plans (
    account_plan_id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    plan_id TEXT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    status TEXT CHECK(status IN ('active', 'cancelled', 'expired')) DEFAULT 'active',
    FOREIGN KEY (account_id) REFERENCES accounts(account_id) ON DELETE CASCADE,
    FOREIGN KEY (plan_id) REFERENCES plans(plan_id) ON DELETE CASCADE
);

-- Bills table
CREATE TABLE bills (
    bill_id TEXT PRIMARY KEY,
    billing_cycle_id TEXT NOT NULL,
    bill_number TEXT UNIQUE NOT NULL,
    subtotal_amount NUMERIC NOT NULL,
    tax_amount NUMERIC DEFAULT 0,
    total_amount NUMERIC NOT NULL,
    status TEXT CHECK(status IN ('open', 'paid', 'overdue', 'void')) DEFAULT 'open',
    issued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (billing_cycle_id) REFERENCES billing_cycles(billing_cycle_id) ON DELETE CASCADE
);

-- Bill items table
CREATE TABLE bill_items (
    bill_item_id TEXT PRIMARY KEY,
    bill_id TEXT NOT NULL,
    item_type TEXT CHECK(item_type IN ('plan', 'addon', 'usage', 'fee', 'discount', 'tax', 'adjustment')) NOT NULL,
    description TEXT NOT NULL,
    quantity NUMERIC DEFAULT 1,
    unit_price NUMERIC NOT NULL,
    amount NUMERIC NOT NULL,
    related_id TEXT,
    FOREIGN KEY (bill_id) REFERENCES bills(bill_id) ON DELETE CASCADE
);

-- Payments table
CREATE TABLE payments (
    payment_id TEXT PRIMARY KEY,
    bill_id TEXT NOT NULL,
    amount NUMERIC NOT NULL,
    payment_method TEXT CHECK(payment_method IN ('card', 'upi', 'netbanking', 'cash', 'cheque')) NOT NULL,
    processor_ref TEXT,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT CHECK(status IN ('pending', 'settled', 'failed', 'refunded')) DEFAULT 'pending',
    FOREIGN KEY (bill_id) REFERENCES bills(bill_id) ON DELETE CASCADE
);

-- Tax details table
CREATE TABLE tax_details (
    tax_id TEXT PRIMARY KEY,
    bill_id TEXT NOT NULL,
    tax_type TEXT NOT NULL,
    rate_percent NUMERIC NOT NULL,
    tax_amount NUMERIC NOT NULL,
    FOREIGN KEY (bill_id) REFERENCES bills(bill_id) ON DELETE CASCADE
);

-- Credit adjustments table
CREATE TABLE credit_adjustments (
    adjustment_id TEXT PRIMARY KEY,
    bill_id TEXT NOT NULL,
    reason TEXT NOT NULL,
    amount NUMERIC NOT NULL,
    approved_by TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (bill_id) REFERENCES bills(bill_id) ON DELETE CASCADE
);

-- 4. Service-Related Entities

-- Network nodes table
CREATE TABLE network_nodes (
    node_id TEXT PRIMARY KEY,
    location TEXT NOT NULL,
    type TEXT CHECK(type IN ('tower', 'router', 'switch', 'olt', 'poc')) NOT NULL,
    capacity TEXT,
    status TEXT CHECK(status IN ('active', 'maintenance', 'down')) DEFAULT 'active'
);

-- Outages table
CREATE TABLE outages (
    outage_id TEXT PRIMARY KEY,
    node_id TEXT NOT NULL,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP,
    reason TEXT,
    status TEXT CHECK(status IN ('ongoing', 'resolved', 'planned')) DEFAULT 'ongoing',
    FOREIGN KEY (node_id) REFERENCES network_nodes(node_id) ON DELETE CASCADE
);

-- Network quality table
CREATE TABLE network_quality (
    quality_id TEXT PRIMARY KEY,
    node_id TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    rstp_dbm NUMERIC,
    sine_db NUMERIC,
    latency_ms NUMERIC,
    throughput_mbps NUMERIC,
    drop_rate_pct NUMERIC,
    FOREIGN KEY (node_id) REFERENCES network_nodes(node_id) ON DELETE CASCADE
);

-- Service network map table
CREATE TABLE service_network_map (
    map_id TEXT PRIMARY KEY,
    service_id TEXT NOT NULL,
    node_id TEXT NOT NULL,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE CASCADE,
    FOREIGN KEY (node_id) REFERENCES network_nodes(node_id) ON DELETE CASCADE
);

-- Number portability table
CREATE TABLE number_portability (
    map_id TEXT PRIMARY KEY,
    service_id TEXT NOT NULL,
    direction TEXT CHECK(direction IN ('port_in', 'port_out')) NOT NULL,
    donor_operator TEXT,
    recipient_operator TEXT,
    requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    status TEXT CHECK(status IN ('pending', 'completed', 'rejected')) DEFAULT 'pending',
    reason_code TEXT,
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE CASCADE
);

-- Devices table
CREATE TABLE devices (
    device_id TEXT PRIMARY KEY,
    service_id TEXT NOT NULL,
    imei TEXT,
    serial_number TEXT,
    model TEXT,
    brand TEXT,
    purchase_date DATE,
    status TEXT CHECK(status IN ('active', 'in_repair', 'replaced')) DEFAULT 'active',
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE CASCADE
);

-- Device repairs table
CREATE TABLE device_repairs (
    repair_id TEXT PRIMARY KEY,
    device_id TEXT NOT NULL,
    issue TEXT NOT NULL,
    warranty BOOLEAN DEFAULT FALSE,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    returned_at TIMESTAMP,
    status TEXT CHECK(status IN ('pending', 'repairing', 'completed', 'replaced')) DEFAULT 'pending',
    notes TEXT,
    FOREIGN KEY (device_id) REFERENCES devices(device_id) ON DELETE CASCADE
);

-- Discounts table
CREATE TABLE discounts (
    discount_id TEXT PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    type TEXT CHECK(type IN ('percent', 'fixed')) NOT NULL,
    value NUMERIC NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    conditions TEXT
);

-- Discount applications table
CREATE TABLE discount_applications (
    discount_app_id TEXT PRIMARY KEY,
    discount_id TEXT NOT NULL,
    bill_id TEXT NOT NULL,
    applied_amount NUMERIC NOT NULL,
    FOREIGN KEY (discount_id) REFERENCES discounts(discount_id) ON DELETE CASCADE,
    FOREIGN KEY (bill_id) REFERENCES bills(bill_id) ON DELETE CASCADE
);

-- Service status history table
CREATE TABLE service_status_history (
    status_hist_id TEXT PRIMARY KEY,
    service_id TEXT NOT NULL,
    old_status TEXT NOT NULL,
    new_status TEXT NOT NULL,
    reason TEXT,
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    changed_by TEXT NOT NULL,
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE CASCADE
);

-- Usage details table
CREATE TABLE usage_details (
    usage_id TEXT PRIMARY KEY,
    service_id TEXT NOT NULL,
    billing_cycle_id TEXT NOT NULL,
    usage_type TEXT CHECK(usage_type IN ('voice', 'sms', 'data')) NOT NULL,
    quantity NUMERIC NOT NULL,
    unit TEXT CHECK(unit IN ('minutes', 'counts', 'mb')) NOT NULL,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP NOT NULL,
    rated_amount NUMERIC,
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE CASCADE,
    FOREIGN KEY (billing_cycle_id) REFERENCES billing_cycles(billing_cycle_id) ON DELETE CASCADE
);

-- SIM cards table
CREATE TABLE sim_cards (
    sim_id TEXT PRIMARY KEY,
    service_id TEXT NOT NULL,
    iccid TEXT UNIQUE NOT NULL,
    imsi TEXT UNIQUE NOT NULL,
    pin TEXT,
    puk TEXT,
    status TEXT CHECK(status IN ('assigned', 'available', 'lost', 'replaced', 'blocked')) DEFAULT 'available',
    linked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE CASCADE
);

-- Service addons table
CREATE TABLE service_addons (
    addon_id TEXT PRIMARY KEY,
    service_id TEXT NOT NULL,
    addon_name TEXT NOT NULL,
    cost NUMERIC NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    status TEXT CHECK(status IN ('active', 'cancelled', 'expired')) DEFAULT 'active',
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE CASCADE
);

-- Bundle packages table
CREATE TABLE bundle_packages (
    bundle_id TEXT PRIMARY KEY,
    bundle_code TEXT UNIQUE NOT NULL,
    bundle_name TEXT NOT NULL,
    description TEXT,
    discount_percent NUMERIC NOT NULL
);

-- Bundle items table
CREATE TABLE bundle_items (
    bundle_item_id TEXT PRIMARY KEY,
    bundle_id TEXT NOT NULL,
    plan_id TEXT NOT NULL,
    FOREIGN KEY (bundle_id) REFERENCES bundle_packages(bundle_id) ON DELETE CASCADE,
    FOREIGN KEY (plan_id) REFERENCES plans(plan_id) ON DELETE CASCADE
);

-- 5. Support and Agent-Related Entities

-- Agents table
CREATE TABLE agents (
    agent_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    role TEXT,
    status TEXT CHECK(status IN ('active', 'inactive')) DEFAULT 'active'
);

-- Roles table
CREATE TABLE roles (
    role_id TEXT PRIMARY KEY,
    role_name TEXT UNIQUE NOT NULL,
    description TEXT
);

-- Agent roles table
CREATE TABLE agent_roles (
    agent_role_id TEXT PRIMARY KEY,
    agent_id TEXT NOT NULL,
    role_id TEXT NOT NULL,
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id) ON DELETE CASCADE,
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE CASCADE
);

-- Permissions table
CREATE TABLE permissions (
    permission_id TEXT PRIMARY KEY,
    perm_name TEXT UNIQUE NOT NULL,
    description TEXT
);

-- Role permissions table
CREATE TABLE role_permissions (
    role_perm_id TEXT PRIMARY KEY,
    role_id TEXT NOT NULL,
    permission_id TEXT NOT NULL,
    FOREIGN KEY (role_id) REFERENCES roles(role_id) ON DELETE CASCADE,
    FOREIGN KEY (permission_id) REFERENCES permissions(permission_id) ON DELETE CASCADE
);

-- Support tickets table
CREATE TABLE support_tickets (
    ticket_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    account_id TEXT,
    service_id TEXT,
    category TEXT CHECK(category IN ('billing', 'network', 'technical', 'account', 'sales')) NOT NULL,
    priority TEXT CHECK(priority IN ('low', 'medium', 'high', 'urgent')) DEFAULT 'medium',
    status TEXT CHECK(status IN ('open', 'in_progress', 'waiting_on_customer', 'resolved', 'closed')) DEFAULT 'open',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP,
    channel TEXT CHECK(channel IN ('call', 'chat', 'email', 'app')) NOT NULL,
    subject TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE,
    FOREIGN KEY (account_id) REFERENCES accounts(account_id) ON DELETE SET NULL,
    FOREIGN KEY (service_id) REFERENCES services(service_id) ON DELETE SET NULL
);

-- Ticket updates table
CREATE TABLE ticket_updates (
    update_id TEXT PRIMARY KEY,
    ticket_id TEXT NOT NULL,
    agent_id TEXT,
    update_text TEXT NOT NULL,
    public_to_customer BOOLEAN DEFAULT TRUE,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status_after TEXT,
    FOREIGN KEY (ticket_id) REFERENCES support_tickets(ticket_id) ON DELETE CASCADE,
    FOREIGN KEY (agent_id) REFERENCES agents(agent_id) ON DELETE SET NULL
);

-- Escalation rules table
CREATE TABLE escalation_rules (
    rule_id TEXT PRIMARY KEY,
    applies_to TEXT CHECK(applies_to IN ('ticket', 'call', 'chat', 'ai_session')) NOT NULL,
    condition_expression TEXT NOT NULL,
    escalate_to_role TEXT NOT NULL,
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Knowledge base table
CREATE TABLE knowledge_base (
    kb_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    content_url TEXT,
    category TEXT,
    keywords TEXT,
    is_published BOOLEAN DEFAULT FALSE,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 6. AI Integration Entities

-- AI session logs table
CREATE TABLE ai_session_logs (
    session_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    end_time TIMESTAMP,
    channel TEXT CHECK(channel IN ('call', 'chat')) NOT NULL,
    intent_detected TEXT,
    resolution_status TEXT CHECK(resolution_status IN ('resolved', 'escalated', 'abandoned')) DEFAULT 'abandoned',
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE
);

-- AI feedback table
CREATE TABLE ai_feedback (
    feedback_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    rated_by TEXT CHECK(rated_by IN ('customer', 'agent', 'qa')) NOT NULL,
    rating INTEGER CHECK(rating >= 1 AND rating <= 5) NOT NULL,
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES ai_session_logs(session_id) ON DELETE CASCADE
);

-- AI NLP extractions table
CREATE TABLE ai_nlp_extractions (
    nlp_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    entities_json TEXT,
    intents_json TEXT,
    confidence NUMERIC,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES ai_session_logs(session_id) ON DELETE CASCADE
);

-- AI action history table
CREATE TABLE ai_action_history (
    action_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    action_type TEXT NOT NULL,
    parameters_json TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    result TEXT CHECK(result IN ('success', 'failure', 'partial')) DEFAULT 'success',
    FOREIGN KEY (session_id) REFERENCES ai_session_logs(session_id) ON DELETE CASCADE
);

-- 7. Administrative and Policy Entities

-- Data retention policies table
CREATE TABLE data_retention_policies (
    policy_id TEXT PRIMARY KEY,
    entity TEXT NOT NULL,
    retention_days INTEGER NOT NULL,
    active BOOLEAN DEFAULT TRUE
);

-- Audit logs table
CREATE TABLE audit_logs (
    audit_id TEXT PRIMARY KEY,
    actor_type TEXT CHECK(actor_type IN ('agent', 'ai', 'system')) NOT NULL,
    actor_id TEXT,
    entity TEXT NOT NULL,
    entity_id TEXT,
    action TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    old_value TEXT,
    new_value TEXT
);

-- Create indexes for better performance
CREATE INDEX idx_customers_email ON customers(primary_email);
CREATE INDEX idx_customers_phone ON customers(primary_phone);
CREATE INDEX idx_customers_status ON customers(status);
CREATE INDEX idx_accounts_customer_id ON accounts(customer_id);
CREATE INDEX idx_accounts_status ON accounts(status);
CREATE INDEX idx_services_account_id ON services(account_id);
CREATE INDEX idx_services_number ON services(service_number);
CREATE INDEX idx_bills_billing_cycle_id ON bills(billing_cycle_id);
CREATE INDEX idx_bills_status ON bills(status);
CREATE INDEX idx_payments_bill_id ON payments(bill_id);
CREATE INDEX idx_support_tickets_customer_id ON support_tickets(customer_id);
CREATE INDEX idx_support_tickets_status ON support_tickets(status);
CREATE INDEX idx_ai_session_logs_customer_id ON ai_session_logs(customer_id);
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(timestamp);
CREATE INDEX idx_audit_logs_entity ON audit_logs(entity, entity_id);

-- Create triggers for updated_at timestamps
CREATE TRIGGER update_customers_updated_at 
    AFTER UPDATE ON customers
    BEGIN
        UPDATE customers SET updated_at = CURRENT_TIMESTAMP WHERE customer_id = NEW.customer_id;
    END;

CREATE TRIGGER update_customer_preferences_updated_at 
    AFTER UPDATE ON customer_preferences
    BEGIN
        UPDATE customer_preferences SET updated_at = CURRENT_TIMESTAMP WHERE pref_id = NEW.pref_id;
    END;
