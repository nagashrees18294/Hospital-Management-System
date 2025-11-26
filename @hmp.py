# hms.py
import sqlite3
from datetime import datetime

DB = "hospital.db"

def connect():
    return sqlite3.connect(DB)

def init_db():
    conn = connect()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS patients (
        patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        phone TEXT,
        address TEXT,
        disease TEXT,
        date_admitted TEXT
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS doctors (
        doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        specialization TEXT,
        phone TEXT,
        available_time TEXT
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS appointments (
        appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        doctor_id INTEGER,
        date TEXT,
        time TEXT,
        status TEXT DEFAULT 'Booked',
        FOREIGN KEY(patient_id) REFERENCES patients(patient_id),
        FOREIGN KEY(doctor_id) REFERENCES doctors(doctor_id)
    )""")
    cur.execute("""
    CREATE TABLE IF NOT EXISTS bills (
        bill_id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        doctor_fee REAL,
        medicine_charge REAL,
        total_amount REAL,
        date TEXT,
        FOREIGN KEY(patient_id) REFERENCES patients(patient_id)
    )""")
    conn.commit()
    conn.close()

# ---------- Patient functions ----------
def add_patient():
    name = input("Name: ").strip()
    age = safe_int_input("Age: ")
    gender = input("Gender: ").strip()
    phone = input("Phone: ").strip()
    address = input("Address: ").strip()
    disease = input("Disease/Complaint: ").strip()
    date_admitted = datetime.now().strftime("%Y-%m-%d")
    conn = connect()
    cur = conn.cursor()
    cur.execute("""INSERT INTO patients (name, age, gender, phone, address, disease, date_admitted)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (name, age, gender, phone, address, disease, date_admitted))
    conn.commit()
    pid = cur.lastrowid
    conn.close()
    print(f"Patient added with ID: {pid}")

def view_patients():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT * FROM patients")
    rows = cur.fetchall()
    conn.close()
    if not rows:
        print("No patients found.")
        return
    print_rows(rows, ["ID","Name","Age","Gender","Phone","Address","Disease","DateAdmitted"])

def search_patient():
    key = input("Enter patient name or ID to search: ").strip()
    conn = connect()
    cur = conn.cursor()
    if key.isdigit():
        cur.execute("SELECT * FROM patients WHERE patient_id = ?", (int(key),))
    else:
        cur.execute("SELECT * FROM patients WHERE name LIKE ?", ('%'+key+'%',))
    rows = cur.fetchall()
    conn.close()
    if not rows:
        print("No matching patient found.")
        return
    print_rows(rows, ["ID","Name","Age","Gender","Phone","Address","Disease","DateAdmitted"])

# ---------- Doctor functions ----------
def add_doctor():
    name = input("Doctor Name: ").strip()
    specialization = input("Specialization: ").strip()
    phone = input("Phone: ").strip()
    available_time = input("Available Time (e.g. 10:00-14:00): ").strip()
    conn = connect()
    cur = conn.cursor()
    cur.execute("""INSERT INTO doctors (name, specialization, phone, available_time)
                   VALUES (?, ?, ?, ?)""",
                (name, specialization, phone, available_time))
    conn.commit()
    did = cur.lastrowid
    conn.close()
    print(f"Doctor added with ID: {did}")

def view_doctors():
    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT * FROM doctors")
    rows = cur.fetchall()
    conn.close()
    if not rows:
        print("No doctors found.")
        return
    print_rows(rows, ["ID","Name","Specialization","Phone","AvailableTime"])

# ---------- Appointment functions ----------
def book_appointment():
    print("Book appointment:")
    view_patients()
    pid = safe_int_input("Enter Patient ID: ")
    view_doctors()
    did = safe_int_input("Enter Doctor ID: ")
    date = input("Date (YYYY-MM-DD): ").strip()
    time = input("Time (HH:MM) : ").strip()
    # check double booking: same doctor, same date and time, and status 'Booked'
    conn = connect()
    cur = conn.cursor()
    cur.execute("""SELECT * FROM appointments
                   WHERE doctor_id=? AND date=? AND time=? AND status='Booked'""",
                (did, date, time))
    if cur.fetchone():
        print("That doctor already has an appointment at that date/time. Choose another slot.")
        conn.close()
        return
    cur.execute("""INSERT INTO appointments (patient_id, doctor_id, date, time)
                   VALUES (?, ?, ?, ?)""", (pid, did, date, time))
    conn.commit()
    aid = cur.lastrowid
    conn.close()
    print(f"Appointment booked with ID: {aid}")

def view_appointments():
    conn = connect()
    cur = conn.cursor()
    cur.execute("""SELECT a.appointment_id, p.name, d.name, a.date, a.time, a.status
                   FROM appointments a
                   LEFT JOIN patients p ON a.patient_id = p.patient_id
                   LEFT JOIN doctors d ON a.doctor_id = d.doctor_id
                   ORDER BY a.date, a.time""")
    rows = cur.fetchall()
    conn.close()
    if not rows:
        print("No appointments.")
        return
    print_rows(rows, ["AppID","Patient","Doctor","Date","Time","Status"])

def cancel_appointment():
    view_appointments()
    aid = safe_int_input("Enter Appointment ID to cancel: ")
    conn = connect()
    cur = conn.cursor()
    cur.execute("UPDATE appointments SET status='Cancelled' WHERE appointment_id = ?", (aid,))
    conn.commit()
    conn.close()
    print("Appointment cancelled (if ID existed).")

# ---------- Billing ----------
def create_bill():
    view_patients()
    pid = safe_int_input("Enter Patient ID for billing: ")
    doctor_fee = safe_float_input("Doctor Fee: ")
    medicine_charge = safe_float_input("Medicine Charge: ")
    total = doctor_fee + medicine_charge
    date = datetime.now().strftime("%Y-%m-%d")
    conn = connect()
    cur = conn.cursor()
    cur.execute("""INSERT INTO bills (patient_id, doctor_fee, medicine_charge, total_amount, date)
                   VALUES (?, ?, ?, ?, ?)""", (pid, doctor_fee, medicine_charge, total, date))
    conn.commit()
    bid = cur.lastrowid
    conn.close()
    print(f"Bill created. Bill ID: {bid}. Total: {total:.2f}")

def view_bills():
    conn = connect()
    cur = conn.cursor()
    cur.execute("""SELECT b.bill_id, p.name, b.doctor_fee, b.medicine_charge, b.total_amount, b.date
                   FROM bills b
                   LEFT JOIN patients p ON b.patient_id = p.patient_id
                   ORDER BY b.date DESC""")
    rows = cur.fetchall()
    conn.close()
    if not rows:
        print("No bills.")
        return
    print_rows(rows, ["BillID","Patient","DoctorFee","MedicineCharge","Total","Date"])

# ---------- Helpers ----------
def print_rows(rows, headers):
    # simple table printer
    col_widths = [max(len(str(cell)) for cell in col) for col in zip(*([headers] + [list(map(str,row)) for row in rows]))]
    # header
    header_line = " | ".join(h.ljust(w) for h,w in zip(headers, col_widths))
    print(header_line)
    print("-" * len(header_line))
    for row in rows:
        print(" | ".join(str(cell).ljust(w) for cell,w in zip(row, col_widths)))
    print()

def safe_int_input(prompt):
    while True:
        s = input(prompt).strip()
        if s.isdigit():
            return int(s)
        print("Please enter a valid integer.")

def safe_float_input(prompt):
    while True:
        s = input(prompt).strip()
        try:
            return float(s)
        except:
            print("Please enter a valid number (e.g. 100.50).")

def main_menu():
    init_db()
    while True:
        print("\n--- Hospital Management System ---")
        print("1. Add Patient")
        print("2. View Patients")
        print("3. Search Patient")
        print("4. Add Doctor")
        print("5. View Doctors")
        print("6. Book Appointment")
        print("7. View Appointments")
        print("8. Cancel Appointment")
        print("9. Create Bill")
        print("10. View Bills")
        print("0. Exit")
        choice = input("Choose: ").strip()
        if choice == '1': add_patient()
        elif choice == '2': view_patients()
        elif choice == '3': search_patient()
        elif choice == '4': add_doctor()
        elif choice == '5': view_doctors()
        elif choice == '6': book_appointment()
        elif choice == '7': view_appointments()
        elif choice == '8': cancel_appointment()
        elif choice == '9': create_bill()
        elif choice == '10': view_bills()
        elif choice == '0': 
            print("Goodbye.")
            break
        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    main_menu()
