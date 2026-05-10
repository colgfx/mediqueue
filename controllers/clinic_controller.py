from database.connection import execute_query
from controllers.auth_controller import hash_password
from datetime import datetime, timedelta
import json


def get_all_active_clinics():
    """Get all active clinics with their subscription status"""
    return execute_query(
        """
        SELECT c.id, c.name, c.description, c.address, c.phone, c.email, c.logo_url,
               sp.name AS subscription_plan, c.is_active, c.is_verified, c.services
        FROM clinics c
        LEFT JOIN clinic_subscriptions cs ON cs.clinic_id = c.id AND cs.is_active = TRUE
        LEFT JOIN subscription_plans sp ON sp.id = cs.plan_id
        WHERE c.is_active = TRUE
        ORDER BY c.name
        """,
        fetch='all'
    ) or []


def get_clinic_details(clinic_id):
    """Get full clinic details including services"""
    clinic = execute_query(
        """
        SELECT c.id, c.name, c.description, c.address, c.phone, c.email, c.logo_url,
               c.is_verified, c.services,
               cs.start_date AS subscription_start_date,
               cs.end_date   AS subscription_end_date,
               sp.name       AS subscription_plan
        FROM clinics c
        LEFT JOIN clinic_subscriptions cs ON cs.clinic_id = c.id AND cs.is_active = TRUE
        LEFT JOIN subscription_plans sp ON sp.id = cs.plan_id
        WHERE c.id = %s AND c.is_active = TRUE
        """,
        (clinic_id,), fetch='one'
    )
    
    if not clinic:
        return None
    
    if clinic['services']:
        try:
            clinic['services'] = json.loads(clinic['services'])
        except:
            clinic['services'] = []
    else:
        clinic['services'] = []
    
    doctors_count = execute_query(
        "SELECT COUNT(*) as cnt FROM doctors WHERE clinic_id = %s",
        (clinic_id,), fetch='one'
    )
    clinic['doctors_count'] = doctors_count['cnt'] if doctors_count else 0
    
    stats = execute_query(
        "SELECT status, COUNT(*) as cnt FROM appointments WHERE clinic_id = %s GROUP BY status",
        (clinic_id,), fetch='all'
    ) or []
    clinic['appointment_stats'] = {s['status']: s['cnt'] for s in stats}
    
    return clinic


def get_clinic_services(clinic_id):
    services = execute_query(
        """
        SELECT id, service_name, description, is_active
        FROM clinic_services
        WHERE clinic_id = %s AND is_active = TRUE
        ORDER BY service_name
        """,
        (clinic_id,), fetch='all'
    )
    return services or []


def register_clinic(name, email, phone, address, admin_name, admin_password):
    try:
        clinic_id = execute_query(
            """
            INSERT INTO clinics (name, email, phone, address, is_active, is_verified)
            VALUES (%s, %s, %s, %s, TRUE, FALSE)
            """,
            (name.strip(), email.strip().lower(), phone.strip(), address.strip())
        )
        
        pw_hash = hash_password(admin_password)
        admin_id = execute_query(
            """
            INSERT INTO users (clinic_id, full_name, email, phone, password_hash, 
                              role, is_active)
            VALUES (%s, %s, %s, %s, %s, 'clinic_admin', TRUE)
            """,
            (clinic_id, admin_name.strip(), email.strip().lower(), phone.strip(), pw_hash)
        )
        
        return True, clinic_id, admin_id
    except Exception as e:
        return False, None, str(e)


def subscribe_clinic(clinic_id, plan_name):
    try:
        plan = execute_query(
            "SELECT id, duration_days FROM subscription_plans WHERE name = %s AND is_active = TRUE",
            (plan_name,), fetch='one'
        )
        if not plan:
            return False, "Invalid plan"
        
        start_date = datetime.now()
        end_date   = start_date + timedelta(days=plan['duration_days']) if plan['duration_days'] > 0 else start_date
        
        execute_query(
            "UPDATE clinic_subscriptions SET is_active = FALSE WHERE clinic_id = %s AND is_active = TRUE",
            (clinic_id,)
        )
        
        execute_query(
            """
            INSERT INTO clinic_subscriptions (clinic_id, plan_id, start_date, end_date, is_active)
            VALUES (%s, %s, %s, %s, TRUE)
            """,
            (clinic_id, plan['id'], start_date, end_date)
        )
        
        return True, f"Subscription to {plan_name} plan activated"
    except Exception as e:
        return False, str(e)


def add_clinic_service(clinic_id, service_name, description=""):
    try:
        service_id = execute_query(
            """
            INSERT INTO clinic_services (clinic_id, service_name, description, is_active)
            VALUES (%s, %s, %s, TRUE)
            """,
            (clinic_id, service_name.strip(), description.strip())
        )
        return True, service_id
    except Exception as e:
        return False, str(e)


def get_subscription_plans():
    plans = execute_query(
        """
        SELECT id, name, price, duration_days, features
        FROM subscription_plans
        WHERE is_active = TRUE
        ORDER BY price
        """,
        fetch='all'
    ) or []
    
    for plan in plans:
        if plan['features']:
            try:
                plan['features'] = json.loads(plan['features'])
            except:
                plan['features'] = []
    return plans


def check_subscription_validity(clinic_id):
    sub = execute_query(
        """
        SELECT sp.name AS plan_name, cs.end_date
        FROM clinic_subscriptions cs
        JOIN subscription_plans sp ON sp.id = cs.plan_id
        WHERE cs.clinic_id = %s AND cs.is_active = TRUE
        ORDER BY cs.start_date DESC LIMIT 1
        """,
        (clinic_id,), fetch='one'
    )
    
    if not sub:
        return False, "No active subscription"
    
    if sub['plan_name'].lower() == 'free':
        return True, "Free plan"
    
    if sub['end_date'] and sub['end_date'] < datetime.now():
        return False, "Subscription expired"
    
    return True, "Active"
