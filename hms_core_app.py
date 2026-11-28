# ==========================================================
# Hospital Management System (HMS) - Core Application (OOP)
# Features: RBAC Security, Inpatient Wards, Pharmacy, Billing
# ==========================================================

from datetime import datetime


class User:
    def __init__(self, user_id, full_name, role, department):
        self.user_id = user_id
        self.full_name = full_name
        self.role = role
        self.department = department


class Patient:
    def __init__(self, patient_id, full_name, blood_type, phone):
        self.patient_id = patient_id
        self.full_name = full_name
        self.blood_type = blood_type
        self.phone = phone
        self.medical_records = []


class WardBed:
    def __init__(self, bed_id, ward_name, room_number, daily_rate):
        self.bed_id = bed_id
        self.ward_name = ward_name
        self.room_number = room_number
        self.daily_rate = daily_rate
        self.is_occupied = False


class HospitalManagementSystem:
    def __init__(self, hospital_name):
        self.hospital_name = hospital_name
        self.users = {}
        self.patients = {}
        self.beds = {}
        self.pharmacy_stock = {}
        self.admissions = []
        self.invoices = []

    def add_staff(self, user):
        self.users[user.user_id] = user

    def register_patient(self, staff_user, patient):
        if staff_user.role not in ["Hospital Admin", "Receptionist", "Doctor"]:
            raise PermissionError(f"Access Denied: {staff_user.role} cannot register patients.")
        self.patients[patient.patient_id] = patient
        print(f"[PATIENT REGISTERED] {patient.full_name} (ID: {patient.patient_id}, Blood: {patient.blood_type})")

    def add_bed(self, bed):
        self.beds[bed.bed_id] = bed

    def admit_patient(self, staff_user, patient_id, bed_id, diagnosis):
        if staff_user.role not in ["Hospital Admin", "Doctor"]:
            raise PermissionError(f"Access Denied: {staff_user.role} cannot admit inpatients.")
        if patient_id not in self.patients or bed_id not in self.beds:
            raise ValueError("Invalid Patient ID or Bed ID.")
        bed = self.beds[bed_id]
        if bed.is_occupied:
            raise ValueError(f"Bed {bed.room_number} is already occupied.")

        bed.is_occupied = True
        admission = {
            "patient": self.patients[patient_id],
            "bed": bed,
            "doctor": staff_user.full_name,
            "diagnosis": diagnosis,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        self.admissions.append(admission)
        print(f"[INPATIENT ADMITTED] {self.patients[patient_id].full_name} -> {bed.ward_name} ({bed.room_number})")

    def add_medicine(self, med_name, quantity, unit_price):
        self.pharmacy_stock[med_name] = {"quantity": quantity, "price": unit_price}

    def dispense_medicine(self, staff_user, patient_id, med_name, qty):
        if staff_user.role not in ["Hospital Admin", "Pharmacist"]:
            raise PermissionError(f"Access Denied: {staff_user.role} cannot dispense medications.")
        if med_name not in self.pharmacy_stock:
            raise ValueError("Medication not found in pharmacy.")
        if self.pharmacy_stock[med_name]["quantity"] < qty:
            raise ValueError(f"Insufficient stock for {med_name}.")

        self.pharmacy_stock[med_name]["quantity"] -= qty
        cost = qty * self.pharmacy_stock[med_name]["price"]
        print(f"[PHARMACY] Dispensed {qty}x {med_name} to {self.patients[patient_id].full_name} (${cost:.2f})")
        return cost

    def generate_invoice(self, staff_user, patient_id, consultation_fee, days_admitted=0, bed_id=None, pharmacy_cost=0.0):
        if staff_user.role not in ["Hospital Admin", "Accountant", "Receptionist"]:
            raise PermissionError(f"Access Denied: {staff_user.role} cannot generate invoices.")

        room_cost = 0.0
        if days_admitted > 0 and bed_id in self.beds:
            room_cost = days_admitted * self.beds[bed_id].daily_rate

        total = consultation_fee + room_cost + pharmacy_cost
        invoice = {
            "patient": self.patients[patient_id].full_name,
            "consultation": consultation_fee,
            "room_charges": room_cost,
            "pharmacy": pharmacy_cost,
            "total_amount": total
        }
        self.invoices.append(invoice)
        print(f"[INVOICE GENERATED] Patient: {invoice['patient']} | Total Due: ${total:.2f}")
        return invoice


# --- System Execution & Simulation ---
if __name__ == "__main__":
    hms = HospitalManagementSystem("Al-Amal Modern Hospital")

    # 1. Setup Staff (RBAC)
    admin = User(1, "Dr. Tariq Mansour", "Hospital Admin", "Administration")
    doctor = User(2, "Dr. Layla Hassan", "Doctor", "Cardiology")
    pharmacist = User(3, "Sami Al-Harbi", "Pharmacist", "Pharmacy")
    accountant = User(4, "Noura Al-Qahtani", "Accountant", "Finance")

    for u in [admin, doctor, pharmacist, accountant]:
        hms.add_staff(u)

    # 2. Setup Wards & Pharmacy Inventory
    hms.add_bed(WardBed("B101", "ICU Ward", "Room-101", 250.00))
    hms.add_medicine("Amoxicillin 500mg", 100, 12.50)

    # 3. Execute Clinical & Financial Workflow
    p1 = Patient("P001", "Ahmed Al-Rawhani", "O+", "+967-770000000")
    hms.register_patient(doctor, p1)
    hms.admit_patient(doctor, "P001", "B101", "Post-operative cardiac monitoring")
    med_cost = hms.dispense_medicine(pharmacist, "P001", "Amoxicillin 500mg", 2)
    hms.generate_invoice(accountant, "P001", consultation_fee=80.00, days_admitted=2, bed_id="B101", pharmacy_cost=med_cost)
