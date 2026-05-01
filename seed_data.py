# ============================================================
# seed_data.py — Populate Database with 1200 Students
# Run: python seed_data.py
# ============================================================

import sqlite3
import random
from datetime import datetime, date, timedelta

DB_PATH = "school_management.db"

# ─────────────────────────────────────────────
# NAME POOLS
# ─────────────────────────────────────────────
FIRST_NAMES_MALE = [
    "Aarav", "Arjun", "Rohan", "Karan", "Vikram", "Amit", "Rahul", "Sanjay",
    "Deepak", "Nikhil", "Suresh", "Manish", "Rajesh", "Aditya", "Varun",
    "Harsh", "Kunal", "Prateek", "Ankit", "Mohit", "Vivek", "Gaurav",
    "Shivam", "Tushar", "Ravi", "Ajay", "Vijay", "Sachin", "Yash", "Dev",
    "Kabir", "Ishaan", "Arnav", "Rehan", "Zain", "Farhan", "Tarun", "Neeraj",
    "Aakash", "Sumit", "Piyush", "Kartik", "Pranav", "Siddharth", "Abhishek",
    "Dhruv", "Lakshay", "Mayank", "Nitin", "Paresh"
]

FIRST_NAMES_FEMALE = [
    "Priya", "Sneha", "Pooja", "Anjali", "Neha", "Kavya", "Riya", "Simran",
    "Divya", "Shreya", "Ananya", "Meera", "Nisha", "Tanya", "Isha",
    "Sonal", "Ritu", "Sunita", "Rekha", "Geeta", "Sakshi", "Khushi",
    "Muskan", "Swati", "Preeti", "Deepika", "Kritika", "Pallavi", "Shweta",
    "Tanvi", "Avni", "Diya", "Nandini", "Radhika", "Aisha", "Zara",
    "Sanya", "Parul", "Jyoti", "Lata", "Mamta", "Vandana", "Archana",
    "Bharti", "Charu", "Ekta", "Falguni", "Hema", "Indira", "Jhanvi"
]

LAST_NAMES = [
    "Sharma", "Verma", "Gupta", "Singh", "Kumar", "Patel", "Joshi", "Mehta",
    "Shah", "Yadav", "Mishra", "Tiwari", "Pandey", "Dubey", "Shukla",
    "Agarwal", "Saxena", "Srivastava", "Trivedi", "Chaturvedi", "Chauhan",
    "Rawat", "Negi", "Bisht", "Thakur", "Rajput", "Rathore", "Solanki",
    "Rao", "Reddy", "Naidu", "Pillai", "Nair", "Menon", "Iyer", "Iyengar",
    "Bose", "Das", "Mukherjee", "Banerjee", "Chatterjee", "Sen", "Roy",
    "Khan", "Ansari", "Siddiqui", "Sheikh", "Qureshi", "Ali", "Hussain"
]

GUARDIAN_PREFIXES_M = ["Mr.", "Mr.", "Mr.", "Dr.", "Prof."]
GUARDIAN_PREFIXES_F = ["Mrs.", "Mrs.", "Ms.", "Dr."]

SUBJECTS = ["Mathematics", "Science", "English", "Hindi",
            "Social Studies", "Computer Science", "Physical Education", "Art"]
EXAM_TYPES = ["Unit Test 1", "Unit Test 2", "Mid Term", "Final Exam"]
CLASSES = [f"Class {i}" for i in range(1, 13)]
SECTIONS = ["A", "B", "C", "D"]

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
def get_conn():
    return sqlite3.connect(DB_PATH)

def random_dob(class_num: int) -> str:
    """Generate realistic DOB based on class number."""
    age = 5 + class_num + random.randint(-1, 1)
    year = date.today().year - age
    month = random.randint(1, 12)
    day = random.randint(1, 28)
    return f"{year}-{month:02d}-{day:02d}"

def random_phone() -> str:
    prefixes = ["98", "97", "96", "95", "94", "93", "91", "90", "88", "87", "86", "85", "84", "83", "82", "81", "80", "79", "78", "77", "76", "75", "74", "73", "70"]
    return random.choice(prefixes) + str(random.randint(10000000, 99999999))

def random_address() -> str:
    streets = ["Gandhi Nagar", "Nehru Colony", "Shastri Marg", "MG Road",
               "Civil Lines", "Sector 12", "Lal Nagar", "Patel Colony",
               "Ram Nagar", "Shiv Vihar", "Indira Colony", "Ambedkar Marg"]
    cities = ["Lucknow", "Varanasi", "Allahabad", "Kanpur", "Agra",
              "Meerut", "Ghaziabad", "Noida", "Mathura", "Bareilly"]
    return f"{random.randint(1, 999)}, {random.choice(streets)}, {random.choice(cities)}, UP"

def calculate_grade(marks, total):
    if total == 0: return "N/A"
    pct = (marks / total) * 100
    if pct >= 90: return "A"
    elif pct >= 75: return "B"
    elif pct >= 50: return "C"
    else: return "Fail"

def generate_student_id(counter: int) -> str:
    return f"STU{counter:05d}"

# ─────────────────────────────────────────────
# STUDENT PERFORMANCE PROFILE
# ─────────────────────────────────────────────
def get_performance_profile():
    """Return a performance category with realistic distribution."""
    r = random.random()
    if r < 0.15:   return "excellent"   # 15% — A students
    elif r < 0.40: return "good"        # 25% — B students
    elif r < 0.75: return "average"     # 35% — C students
    elif r < 0.92: return "weak"        # 17% — borderline
    else:          return "failing"     # 8%  — failing

def marks_for_profile(profile: str, total: int) -> float:
    """Generate marks based on student profile."""
    ranges = {
        "excellent": (88, 100),
        "good":      (72, 89),
        "average":   (48, 71),
        "weak":      (35, 49),
        "failing":   (10, 34),
    }
    lo, hi = ranges[profile]
    raw = random.uniform(lo * total / 100, hi * total / 100)
    return round(min(raw, total), 1)

def attendance_for_profile(profile: str) -> str:
    """Generate attendance status based on profile."""
    if profile == "excellent":
        return random.choices(["Present", "Absent", "Late"], weights=[95, 3, 2])[0]
    elif profile == "good":
        return random.choices(["Present", "Absent", "Late"], weights=[88, 8, 4])[0]
    elif profile == "average":
        return random.choices(["Present", "Absent", "Late"], weights=[80, 14, 6])[0]
    elif profile == "weak":
        return random.choices(["Present", "Absent", "Late"], weights=[72, 20, 8])[0]
    else:  # failing
        return random.choices(["Present", "Absent", "Late"], weights=[60, 30, 10])[0]

# ─────────────────────────────────────────────
# SEED FUNCTIONS
# ─────────────────────────────────────────────
def seed_students():
    """Insert 1200 students: Class 1–12, Sections A & B, 50 students each."""
    conn = get_conn()
    c = conn.cursor()

    # Clear existing students
    c.execute("DELETE FROM students")
    conn.commit()
    print("✓ Cleared existing students.")

    counter = 1
    students_inserted = []

    for class_num in range(1, 13):
        class_name = f"Class {class_num}"
        for section in SECTIONS:
            roll = 1
            for _ in range(40):
                gender = random.choice(["Male", "Female"])
                if gender == "Male":
                    first = random.choice(FIRST_NAMES_MALE)
                    g_prefix = random.choice(GUARDIAN_PREFIXES_M)
                    g_first = random.choice(FIRST_NAMES_MALE)
                else:
                    first = random.choice(FIRST_NAMES_FEMALE)
                    g_prefix = random.choice(GUARDIAN_PREFIXES_F)
                    g_first = random.choice(FIRST_NAMES_FEMALE)

                last = random.choice(LAST_NAMES)
                g_last = random.choice(LAST_NAMES)

                name = f"{first} {last}"
                guardian = f"{g_prefix} {g_first} {g_last}"
                sid = generate_student_id(counter)
                dob = random_dob(class_num)
                contact = random_phone()
                email = f"{first.lower()}.{last.lower()}{random.randint(1,99)}@school.edu"
                address = random_address()
                enroll = f"{date.today().year - random.randint(0, 1)}-{random.randint(6,8):02d}-{random.randint(1,28):02d}"

                c.execute("""
                    INSERT INTO students
                    (student_id, name, class, section, roll_number, gender, dob,
                     guardian_name, contact, email, address, enrollment_date, is_active)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,1)
                """, (sid, name, class_name, section, roll, gender, dob,
                      guardian, contact, email, address, enroll))

                students_inserted.append({
                    "student_id": sid,
                    "name": name,
                    "class": class_name,
                    "class_num": class_num
                })
                counter += 1
                roll += 1

    conn.commit()
    conn.close()
    print(f"✓ Inserted {len(students_inserted)} students.")
    return students_inserted

def seed_marks(students):
    """Insert marks for each student across subjects and exam types."""
    conn = get_conn()
    c = conn.cursor()

    c.execute("DELETE FROM marks")
    conn.commit()

    # Assign a performance profile per student (consistent)
    profiles = {s["student_id"]: get_performance_profile() for s in students}

    total_marks_inserted = 0
    today = date.today()

    for s in students:
        sid = s["student_id"]
        cls = s["class"]
        profile = profiles[sid]

        # Subjects vary by class level
        class_num = s["class_num"]
        if class_num <= 5:
            subj_list = ["Mathematics", "Science", "English", "Hindi", "Art"]
        elif class_num <= 8:
            subj_list = ["Mathematics", "Science", "English", "Hindi", "Social Studies", "Art"]
        else:
            subj_list = SUBJECTS

        for subject in subj_list:
            for exam in EXAM_TYPES:
                # Exam dates spread across the year
                exam_offsets = {
                    "Unit Test 1": -270,
                    "Unit Test 2": -180,
                    "Mid Term": -120,
                    "Final Exam": -30,
                }
                exam_date = today + timedelta(days=exam_offsets[exam] + random.randint(-5, 5))
                total = 100
                obtained = marks_for_profile(profile, total)
                grade = calculate_grade(obtained, total)

                c.execute("""
                    INSERT INTO marks
                    (student_id, subject, exam_type, marks_obtained, total_marks, grade, entered_by, date, class)
                    VALUES (?,?,?,?,?,?,?,?,?)
                """, (sid, subject, exam, obtained, total, grade,
                      "system_seed", str(exam_date), cls))
                total_marks_inserted += 1

    conn.commit()
    conn.close()
    print(f"✓ Inserted {total_marks_inserted} mark records.")

def seed_attendance(students):
    """Insert 90 days of attendance for each student."""
    conn = get_conn()
    c = conn.cursor()

    c.execute("DELETE FROM attendance")
    conn.commit()

    profiles = {s["student_id"]: get_performance_profile() for s in students}
    today = date.today()

    # Generate school days (Mon–Sat) for last 90 days
    school_days = []
    for i in range(90):
        d = today - timedelta(days=i)
        if d.weekday() < 6:  # Mon–Sat (0–5)
            school_days.append(d)

    total_att = 0
    batch = []

    for s in students:
        sid = s["student_id"]
        cls = s["class"]
        profile = profiles[sid]

        for day in school_days:
            status = attendance_for_profile(profile)
            batch.append((sid, str(day), status, "system_seed", cls))
            total_att += 1

        # Insert in batches of 5000 for performance
        if len(batch) >= 5000:
            c.executemany("""
                INSERT OR IGNORE INTO attendance (student_id, date, status, marked_by, class)
                VALUES (?,?,?,?,?)
            """, batch)
            conn.commit()
            batch = []

    if batch:
        c.executemany("""
            INSERT OR IGNORE INTO attendance (student_id, date, status, marked_by, class)
            VALUES (?,?,?,?,?)
        """, batch)
        conn.commit()

    conn.close()
    print(f"✓ Inserted {total_att} attendance records.")

def seed_announcements():
    """Insert some sample announcements."""
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM announcements")

    announcements = [
        ("Annual Sports Day", "The Annual Sports Day will be held on 15th May 2025. All students must participate in at least one event. Registration forms available at the front office.", "Admin"),
        ("Parent-Teacher Meeting", "PTM scheduled for 5th May 2025 from 9 AM to 1 PM. All parents are requested to attend and collect their ward's progress report.", "Admin"),
        ("Summer Vacation Notice", "School will remain closed from 20th May to 30th June 2025 for summer vacation. Classes resume on 1st July.", "Admin"),
        ("Science Exhibition", "Inter-school Science Exhibition on 10th May 2025. Students interested in participating should register with their Science teacher by 30th April.", "Admin"),
        ("Fee Reminder", "Last date for payment of annual fees is 10th May 2025. Late payment will attract a fine of Rs. 100 per day.", "Admin"),
        ("New Library Books", "The school library has received 200 new books across all subjects. Students are encouraged to borrow and read during free periods.", "Admin"),
    ]

    for title, content, creator in announcements:
        c.execute("""
            INSERT INTO announcements (title, content, created_by, created_at, is_active)
            VALUES (?,?,?,?,1)
        """, (title, content, creator, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    conn.commit()
    conn.close()
    print(f"✓ Inserted {len(announcements)} announcements.")

def seed_assignments():
    """Insert sample assignments."""
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM assignments")

    assignments = [
        ("Chapter 5 Exercise", "Complete all exercises from Chapter 5 of your Mathematics textbook. Show all working.", "Class 10", "Mathematics", 7),
        ("Essay on Environment", "Write a 500-word essay on 'Save the Environment'. Use examples from daily life.", "Class 8", "English", 5),
        ("Science Project", "Prepare a working model on any topic from Chapter 3 - Light and Reflection.", "Class 9", "Science", 10),
        ("History Map Work", "Mark the important rivers, mountains and cities of Ancient India on the outline map.", "Class 6", "Social Studies", 4),
        ("Hindi Poem Recitation", "Learn and recite any poem from your Hindi textbook. Prepare for class presentation.", "Class 5", "Hindi", 3),
        ("Computer Program", "Write a Python program to calculate the area of different geometric shapes.", "Class 11", "Computer Science", 6),
        ("Art Portfolio", "Create a portfolio of 5 drawings on the theme of 'Indian Culture'.", "Class 7", "Art", 8),
        ("Algebra Problems", "Solve the 20 algebra problems given in the worksheet. Submit neatly on A4 sheets.", "Class 9", "Mathematics", 5),
        ("Book Review", "Read any English novel and write a 300-word review covering plot, characters and your opinion.", "Class 12", "English", 7),
        ("Physics Lab Report", "Submit the lab report for the pendulum experiment conducted last week.", "Class 11", "Science", 3),
    ]

    today = date.today()
    for title, desc, cls, subj, days_ahead in assignments:
        deadline = today + timedelta(days=days_ahead)
        c.execute("""
            INSERT INTO assignments (title, description, class, subject, deadline, created_by, created_at)
            VALUES (?,?,?,?,?,?,?)
        """, (title, desc, cls, subj, str(deadline), "system_seed",
              datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    conn.commit()
    conn.close()
    print(f"✓ Inserted {len(assignments)} assignments.")

# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
def main():
    import os
    if not os.path.exists(DB_PATH):
        print(f"❌ Database '{DB_PATH}' not found!")
        print("   Please run head_only.py first to initialise the database.")
        return

    print("\n🚀 Starting data seeding...")
    print("=" * 50)

    print("\n📚 Seeding students (1200)...")
    students = seed_students()

    print("\n📊 Seeding marks (this may take 30–60 seconds)...")
    seed_marks(students)

    print("\n📅 Seeding attendance (90 days × 1200 students)...")
    seed_attendance(students)

    print("\n📣 Seeding announcements...")
    seed_announcements()

    print("\n📋 Seeding assignments...")
    seed_assignments()

    print("\n" + "=" * 50)
    print("✅ ALL DONE! Database populated successfully.")
    print(f"   • Students  : 1,920")
    print(f"   • Classes   : 12 (Class 1 to Class 12)")
    print(f"   • Sections  : A, B, C & D per class")
    print(f"   • Per section: 40 students")
    print(f"   • Marks     : ~{1920 * 6 * 4:,} records")
    print(f"   • Attendance: ~{1920 * 75:,} records")
    print(f"\nNow run: streamlit run app.py")

if __name__ == "__main__":
    main()
