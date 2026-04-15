import sqlite3
import random
from datetime import datetime, timedelta

def setup_db():
    # Connect to database (this will overwrite the old data if we drop tables first)
    conn = sqlite3.connect('clinic.db')
    cursor = conn.cursor()

    # --- 1. CREATE TABLES (Exact schema from assignment) ---
    cursor.executescript("""
        DROP TABLE IF EXISTS invoices;
        DROP TABLE IF EXISTS treatments;
        DROP TABLE IF EXISTS appointments;
        DROP TABLE IF EXISTS doctors;
        DROP TABLE IF EXISTS patients;

        CREATE TABLE patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            date_of_birth DATE,
            gender TEXT,
            city TEXT,
            registered_date DATE
        );

        CREATE TABLE doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT,
            department TEXT,
            phone TEXT
        );

        CREATE TABLE appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            doctor_id INTEGER,
            appointment_date DATETIME,
            status TEXT,
            notes TEXT,
            FOREIGN KEY (patient_id) REFERENCES patients(id),
            FOREIGN KEY (doctor_id) REFERENCES doctors(id)
        );

        CREATE TABLE treatments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            appointment_id INTEGER,
            treatment_name TEXT,
            cost REAL,
            duration_minutes INTEGER,
            FOREIGN KEY (appointment_id) REFERENCES appointments(id)
        );

        CREATE TABLE invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            invoice_date DATE,
            total_amount REAL,
            paid_amount REAL,
            status TEXT,
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        );
    """)

    # --- HELPER DATA & FUNCTIONS ---
    today = datetime.now()
    
    def random_date_past_year():
        days_ago = random.randint(0, 365)
        return today - timedelta(days=days_ago)
        
    def maybe_null(value, probability=0.2):
        # 20% chance to return None (NULL in SQLite) for realistic messy data
        return None if random.random() < probability else value

    # --- 2. INSERT 15 DOCTORS (5 Specializations) ---
    specializations = ["Dermatology", "Cardiology", "Orthopedics", "General", "Pediatrics"]
    doc_last_names = ["Sharma", "Patel", "Singh", "Reddy", "Rao", "Gupta", "Deshmukh", "Joshi", "Verma", "Iyer"]
    
    for i in range(15):
        spec = specializations[i % 5] # Ensure we hit all 5
        name = f"Dr. {random.choice(doc_last_names)}"
        phone = maybe_null(f"98765{random.randint(10000, 99999)}", 0.1)
        cursor.execute("INSERT INTO doctors (name, specialization, department, phone) VALUES (?, ?, ?, ?)",
                       (name, spec, f"{spec} Dept", phone))

    # --- 3. INSERT 200 PATIENTS (Realistic names, 8-10 cities) ---
    first_names = ["Aarav", "Priya", "Rahul", "Neha", "Amit", "Sneha", "Vikram", "Kavya", "Rohan", "Diya", "Aditya", "Ananya"]
    last_names = ["Kumar", "Sharma", "Singh", "Patel", "Gupta", "Verma", "Chawla", "Bose"]
    cities = ["Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad", "Jaipur", "Surat"]
    
    for i in range(200):
        fname = random.choice(first_names)
        lname = random.choice(last_names)
        gender = "M" if fname in ["Aarav", "Rahul", "Amit", "Vikram", "Rohan", "Aditya"] else "F"
        email = maybe_null(f"{fname.lower()}.{lname.lower()}{random.randint(1,99)}@gmail.com", 0.3)
        phone = maybe_null(f"91234{random.randint(10000, 99999)}", 0.2)
        dob = (today - timedelta(days=random.randint(20*365, 60*365))).strftime('%Y-%m-%d')
        reg_date = random_date_past_year().strftime('%Y-%m-%d')
        
        cursor.execute("INSERT INTO patients (first_name, last_name, email, phone, date_of_birth, gender, city, registered_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                       (fname, lname, email, phone, dob, gender, random.choice(cities), reg_date))

    # --- 4. INSERT 500 APPOINTMENTS (Varied statuses, repeat visitors, busy doctors) ---
    # Create weights to simulate repeat patients (some patients get picked more often)
    patient_ids = list(range(1, 201))
    patient_weights = [random.randint(1, 10) for _ in range(200)] 
    
    # Create weights to simulate busy doctors
    doctor_ids = list(range(1, 16))
    doctor_weights = [random.randint(1, 5) for _ in range(15)]

    appointment_statuses = ["Completed", "Completed", "Completed", "Scheduled", "Cancelled", "No-Show"]
    completed_appointment_ids = []

    for i in range(500):
        p_id = random.choices(patient_ids, weights=patient_weights, k=1)[0]
        d_id = random.choices(doctor_ids, weights=doctor_weights, k=1)[0]
        appt_date = random_date_past_year()
        status = random.choice(appointment_statuses)
        notes = maybe_null("Routine checkup", 0.6) # 60% chance of NO notes
        
        cursor.execute("INSERT INTO appointments (patient_id, doctor_id, appointment_date, status, notes) VALUES (?, ?, ?, ?, ?)",
                       (p_id, d_id, appt_date.strftime('%Y-%m-%d %H:%M:%S'), status, notes))
        
        if status == "Completed":
            completed_appointment_ids.append(i + 1)

    # --- 5. INSERT 350 TREATMENTS (Linked to completed appointments) ---
    treatment_types = ["Blood Test", "X-Ray", "Physical Therapy", "Consultation", "Vaccination", "MRI"]
    
    # We need exactly 350. If we have fewer completed appts (rare due to our weighting), just use what we have.
    treatments_to_create = min(350, len(completed_appointment_ids))
    selected_appt_ids = random.sample(completed_appointment_ids, treatments_to_create)

    for appt_id in selected_appt_ids:
        t_name = random.choice(treatment_types)
        cost = round(random.uniform(50.0, 5000.0), 2) # Realistic costs
        duration = random.choice([15, 30, 45, 60, 90])
        
        cursor.execute("INSERT INTO treatments (appointment_id, treatment_name, cost, duration_minutes) VALUES (?, ?, ?, ?)",
                       (appt_id, t_name, cost, duration))

    # --- 6. INSERT 300 INVOICES ---
    invoice_statuses = ["Paid", "Pending", "Overdue"]
    
    for i in range(300):
        p_id = random.choices(patient_ids, weights=patient_weights, k=1)[0]
        inv_date = random_date_past_year()
        status = random.choice(invoice_statuses)
        
        total_amt = round(random.uniform(100.0, 5000.0), 2)
        paid_amt = total_amt if status == "Paid" else (round(total_amt / 2, 2) if status == "Pending" else 0.0)
        
        cursor.execute("INSERT INTO invoices (patient_id, invoice_date, total_amount, paid_amount, status) VALUES (?, ?, ?, ?, ?)",
                       (p_id, inv_date.strftime('%Y-%m-%d'), total_amt, paid_amt, status))

    # Commit and close
    conn.commit()
    conn.close()
    print("Database successfully generated with realistic, varied dummy data!")

if __name__ == "__main__":
    setup_db()