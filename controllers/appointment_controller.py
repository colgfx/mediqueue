from datetime import datetime, date, timedelta
from database.connection import execute_query


def submit_appointment_request(patient_id, clinic_id, condition,
                                preferred_date, preferred_time_of_day):
    try:
        appt_id = execute_query(
            """
            INSERT INTO appointments
                (clinic_id, patient_id, condition_description,
                 preferred_date, preferred_time_of_day, status)
            VALUES (%s, %s, %s, %s, %s, 'pending')
            """,
            (clinic_id, patient_id, condition.strip(),
             preferred_date, preferred_time_of_day)
        )
        return True, appt_id
    except Exception as e:
        return False, str(e)


def get_patient_appointments(patient_id):
    return execute_query(
        """
        SELECT a.*, c.name AS clinic_name,
               u.full_name AS doctor_name,
               s.name      AS specialization
        FROM       appointments a
        JOIN       clinics      c ON c.id = a.clinic_id
        LEFT JOIN  doctors      d ON d.id = a.doctor_id
        LEFT JOIN  users        u ON u.id = d.user_id
        LEFT JOIN  specializations s ON s.id = d.specialization_id
        WHERE  a.patient_id = %s
        ORDER  BY a.requested_at DESC
        """,
        (patient_id,), fetch='all'
    )


def get_pending_appointments(clinic_id):
    return execute_query(
        """
        SELECT a.*, u.full_name AS patient_name, u.phone AS patient_phone,
               u.gender AS patient_gender, u.date_of_birth AS patient_dob
        FROM   appointments a
        JOIN   users u ON u.id = a.patient_id
        WHERE  a.clinic_id = %s AND a.status = 'pending'
        ORDER  BY a.requested_at ASC
        """,
        (clinic_id,), fetch='all'
    )


def get_clinic_appointments(clinic_id, status=None):
    base = """
        SELECT a.*, u.full_name AS patient_name, u.phone AS patient_phone,
               du.full_name AS doctor_name, s.name AS specialization,
               ru.full_name AS receptionist_name
        FROM       appointments a
        JOIN       users u  ON u.id  = a.patient_id
        LEFT JOIN  doctors d   ON d.id  = a.doctor_id
        LEFT JOIN  users  du   ON du.id = d.user_id
        LEFT JOIN  specializations s ON s.id = d.specialization_id
        LEFT JOIN  users  ru   ON ru.id = a.receptionist_id
        WHERE  a.clinic_id = %s
    """
    params = [clinic_id]
    if status:
        base += " AND a.status = %s"
        params.append(status)
    base += " ORDER BY a.preferred_date DESC, a.requested_at DESC"
    return execute_query(base, tuple(params), fetch='all')


def approve_appointment(appointment_id, receptionist_id, doctor_id,
                         confirmed_date, confirmed_time_slot):
    conflict = execute_query(
        """
        SELECT id FROM appointments
        WHERE  doctor_id = %s AND confirmed_date = %s
          AND  confirmed_time_slot = %s
          AND  status IN ('confirmed','completed')
        """,
        (doctor_id, confirmed_date, confirmed_time_slot),
        fetch='one'
    )
    if conflict:
        return False, "This time slot is already booked for this doctor."
    try:
        execute_query(
            """
            UPDATE appointments SET
                receptionist_id     = %s,
                doctor_id           = %s,
                confirmed_date      = %s,
                confirmed_time_slot = %s,
                status              = 'confirmed',
                reviewed_at         = NOW()
            WHERE id = %s
            """,
            (receptionist_id, doctor_id, confirmed_date,
             confirmed_time_slot, appointment_id)
        )
        return True, "Appointment confirmed successfully."
    except Exception as e:
        return False, str(e)


def reject_appointment(appointment_id, receptionist_id, rejection_note):
    try:
        execute_query(
            """
            UPDATE appointments SET
                receptionist_id = %s,
                status          = 'cancelled',
                rejection_note  = %s,
                reviewed_at     = NOW()
            WHERE id = %s
            """,
            (receptionist_id, rejection_note.strip(), appointment_id)
        )
        return True, "Appointment rejected."
    except Exception as e:
        return False, str(e)


def get_doctor_appointments(doctor_id, target_date=None):
    base = """
        SELECT a.*, u.full_name AS patient_name, u.phone AS patient_phone,
               u.gender AS patient_gender, u.date_of_birth AS patient_dob
        FROM   appointments a
        JOIN   users u ON u.id = a.patient_id
        WHERE  a.doctor_id = %s AND a.status IN ('confirmed','completed','no_show')
    """
    params = [doctor_id]
    if target_date:
        base += " AND a.confirmed_date = %s"
        params.append(target_date)
    base += " ORDER BY a.confirmed_date ASC, a.confirmed_time_slot ASC"
    return execute_query(base, tuple(params), fetch='all')


def update_appointment_status(appointment_id, new_status):
    valid = ('completed','no_show','confirmed','cancelled')
    if new_status not in valid:
        return False, "Invalid status."
    try:
        execute_query(
            """
            UPDATE appointments SET
                status       = %s,
                completed_at = IF(%s = 'completed', NOW(), completed_at)
            WHERE id = %s
            """,
            (new_status, new_status, appointment_id)
        )
        return True, f"Status updated to {new_status}."
    except Exception as e:
        return False, str(e)


def get_available_slots(doctor_id, target_date):
    dt          = datetime.strptime(target_date, "%Y-%m-%d").date()
    day_of_week = dt.weekday()

    schedule = execute_query(
        """
        SELECT ds.start_time, ds.end_time, d.slot_duration_mins
        FROM   doctor_schedules ds
        JOIN   doctors d ON d.id = ds.doctor_id
        WHERE  ds.doctor_id = %s AND ds.day_of_week = %s AND ds.is_active = TRUE
        """,
        (doctor_id, day_of_week), fetch='one'
    )
    if not schedule:
        return []

    blocked = execute_query(
        "SELECT id FROM doctor_blocked_dates WHERE doctor_id=%s AND blocked_date=%s",
        (doctor_id, target_date), fetch='one'
    )
    if blocked:
        return []

    start    = (datetime.min + schedule['start_time']).time()
    end      = (datetime.min + schedule['end_time']).time()
    duration = timedelta(minutes=schedule['slot_duration_mins'])

    all_slots = []
    current   = datetime.combine(dt, start)
    end_dt    = datetime.combine(dt, end)
    while current + duration <= end_dt:
        all_slots.append(current.strftime("%H:%M"))
        current += duration

    booked_rows = execute_query(
        """
        SELECT TIME_FORMAT(confirmed_time_slot, '%%H:%%i') AS slot
        FROM   appointments
        WHERE  doctor_id = %s AND confirmed_date = %s
          AND  status IN ('confirmed','completed')
        """,
        (doctor_id, target_date), fetch='all'
    )
    booked = {r['slot'] for r in booked_rows}
    return [s for s in all_slots if s not in booked]