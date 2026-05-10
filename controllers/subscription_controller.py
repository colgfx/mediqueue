# ============================================================
#  MediQueue - Subscription Controller
# ============================================================

from datetime import date, timedelta
from database.connection import execute_query

# ── Plan Definitions ─────────────────────────────────────────
PLANS = {
    'trial': {
        'name':          'Free Trial',
        'tagline':       '30 days free, no card required',
        'price_monthly': 0,
        'price_annual':  0,
        'duration_days': 30,
        'max_doctors':   5,
        'color':         '#2D9E6B',
        'icon':          '🎁',
        'features': [
            'Up to 5 doctors',
            'Unlimited appointments',
            'All platform features',
            'Patient self-registration',
            'No credit card required',
        ],
    },
    'starter': {
        'name':          'Starter',
        'tagline':       'Perfect for small clinics',
        'price_monthly': 19,
        'price_annual':  190,
        'duration_days': 30,
        'max_doctors':   10,
        'color':         '#1A7A9E',
        'icon':          '🏥',
        'features': [
            'Up to 10 doctors',
            'Unlimited appointments',
            'All platform features',
            'Email support',
            'Monthly billing',
        ],
    },
    'growth': {
        'name':          'Growth',
        'tagline':       'For growing hospitals',
        'price_monthly': 49,
        'price_annual':  490,
        'duration_days': 30,
        'max_doctors':   30,
        'color':         '#E05C2A',
        'icon':          '🚀',
        'features': [
            'Up to 30 doctors',
            'Unlimited appointments',
            'Priority support',
            'Appointment analytics',
            'Save 17% with annual',
        ],
        'popular': True,
    },
    'enterprise': {
        'name':          'Enterprise',
        'tagline':       'For large hospital networks',
        'price_monthly': 99,
        'price_annual':  990,
        'duration_days': 30,
        'max_doctors':   9999,
        'color':         '#0B4F6C',
        'icon':          '🏨',
        'features': [
            'Unlimited doctors',
            'Unlimited appointments',
            '24/7 dedicated support',
            'Advanced analytics',
            'Custom integrations',
        ],
    },
}


def activate_trial(clinic_id: int):
    """Activate 30-day free trial for a newly registered clinic."""
    expiry = date.today() + timedelta(days=30)
    execute_query(
        """
        UPDATE clinics SET
            subscription_plan   = 'trial',
            subscription_status = 'trial',
            trial_started_at    = NOW(),
            subscription_expiry = %s
        WHERE id = %s
        """,
        (expiry, clinic_id)
    )


def get_subscription(clinic_id: int):
    """Get current subscription info for a clinic."""
    return execute_query(
        """
        SELECT subscription_plan, subscription_status,
               billing_cycle, subscription_expiry, trial_started_at
        FROM clinics WHERE id = %s
        """,
        (clinic_id,), fetch='one'
    )


def is_subscription_active(clinic_id: int) -> bool:
    """Return True if clinic subscription is valid (trial or active and not expired)."""
    row = execute_query(
        "SELECT subscription_status, subscription_expiry FROM clinics WHERE id=%s",
        (clinic_id,), fetch='one'
    )
    if not row:
        return False
    if row['subscription_status'] in ('trial', 'active'):
        if row['subscription_expiry']:
            return date.today() <= row['subscription_expiry']
        return True
    return False


def days_remaining(clinic_id: int) -> int:
    """Return days left in current subscription period."""
    row = execute_query(
        "SELECT subscription_expiry FROM clinics WHERE id=%s",
        (clinic_id,), fetch='one'
    )
    if not row or not row['subscription_expiry']:
        return 0
    delta = row['subscription_expiry'] - date.today()
    return max(0, delta.days)


def upgrade_plan(clinic_id: int, plan: str, billing_cycle: str):
    """Upgrade or change a clinic's subscription plan."""
    if plan not in PLANS:
        return False, "Invalid plan."
    duration = 30 if billing_cycle == 'monthly' else 365
    expiry   = date.today() + timedelta(days=duration)
    try:
        execute_query(
            """
            UPDATE clinics SET
                subscription_plan   = %s,
                subscription_status = 'active',
                billing_cycle       = %s,
                subscription_expiry = %s
            WHERE id = %s
            """,
            (plan, billing_cycle, expiry, clinic_id)
        )
        return True, f"Upgraded to {PLANS[plan]['name']}."
    except Exception as e:
        return False, str(e)