from database.connection import execute_query

DAYS = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']


def get_clinic_doctors(clinic_id: int):
    return execute_query(
        """
        SELECT d.id AS doctor_id, d.user_id, d.specialization_id,
               d.license_number, d.slot_duration_mins,
               d.max_patients_per_day, d.is_accepting_patients,
               u.full_name, u.email, u.phone, u.gender,
               s.name AS specialization
        FROM   doctors d
        JOIN   users   u ON u.id = d.user_id
        JOIN   specializations s ON s.id = d.specialization_id
        WHERE  d.clinic_id = %s AND u.is_active = TRUE
        ORDER  BY u.full_name
        """,
        (clinic_id,), fetch='all'
    )


def get_doctors_by_specialization(clinic_id: int, specialization_id: int):
    return execute_query(
        """
        SELECT d.id AS doctor_id, u.full_name, u.email, u.phone,
               s.name AS specialization, d.slot_duration_mins,
               d.is_accepting_patients
        FROM   doctors d
        JOIN   users   u ON u.id = d.user_id
        JOIN   specializations s ON s.id = d.specialization_id
        WHERE  d.clinic_id = %s AND d.specialization_id = %s
          AND  d.is_accepting_patients = TRUE AND u.is_active = TRUE
        ORDER  BY u.full_name
        """,
        (clinic_id, specialization_id), fetch='all'
    )


def get_all_specializations():
    return execute_query(
        "SELECT * FROM specializations ORDER BY name",
        fetch='all'
    )


def create_doctor(user_id, clinic_id, specialization_id,
                  license_number=None, bio=None,
                  slot_duration_mins=30, max_patients_per_day=20):
    try:
        doc_id = execute_query(
            """
            INSERT INTO doctors
                (user_id, clinic_id, specialization_id, license_number,
                 bio, slot_duration_mins, max_patients_per_day)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (user_id, clinic_id, specialization_id, license_number,
             bio, slot_duration_mins, max_patients_per_day)
        )
        return True, doc_id
    except Exception as e:
        return False, str(e)


def set_doctor_schedule(doctor_id, day_of_week, start_time, end_time):
    try:
        execute_query(
            """
            INSERT INTO doctor_schedules
                (doctor_id, day_of_week, start_time, end_time, is_active)
            VALUES (%s, %s, %s, %s, TRUE)
            ON DUPLICATE KEY UPDATE
                start_time = VALUES(start_time),
                end_time   = VALUES(end_time),
                is_active  = TRUE
            """,
            (doctor_id, day_of_week, start_time, end_time)
        )
        return True, f"Schedule set for {DAYS[day_of_week]}."
    except Exception as e:
        return False, str(e)


def remove_schedule_day(doctor_id, day_of_week):
    try:
        execute_query(
            "UPDATE doctor_schedules SET is_active=FALSE WHERE doctor_id=%s AND day_of_week=%s",
            (doctor_id, day_of_week)
        )
        return True, f"Removed {DAYS[day_of_week]}."
    except Exception as e:
        return False, str(e)


def get_doctor_schedule(doctor_id):
    return execute_query(
        """
        SELECT day_of_week, start_time, end_time, is_active
        FROM   doctor_schedules
        WHERE  doctor_id = %s ORDER BY day_of_week
        """,
        (doctor_id,), fetch='all'
    )


def block_date(doctor_id, date, reason=None):
    try:
        execute_query(
            "INSERT IGNORE INTO doctor_blocked_dates (doctor_id, blocked_date, reason) VALUES (%s,%s,%s)",
            (doctor_id, date, reason)
        )
        return True, f"Date {date} blocked."
    except Exception as e:
        return False, str(e)


def unblock_date(doctor_id, date):
    try:
        execute_query(
            "DELETE FROM doctor_blocked_dates WHERE doctor_id=%s AND blocked_date=%s",
            (doctor_id, date)
        )
        return True, f"Date {date} unblocked."
    except Exception as e:
        return False, str(e)


def get_blocked_dates(doctor_id):
    return execute_query(
        "SELECT blocked_date, reason FROM doctor_blocked_dates WHERE doctor_id=%s ORDER BY blocked_date",
        (doctor_id,), fetch='all'
    )


def get_doctor_by_user_id(user_id):
    return execute_query(
        """
        SELECT d.*, s.name AS specialization_name
        FROM   doctors d
        JOIN   specializations s ON s.id = d.specialization_id
        WHERE  d.user_id = %s
        """,
        (user_id,), fetch='one'
    )