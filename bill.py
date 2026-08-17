from db import get_connection
from datetime import date
import os

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


RECEIPT_DIR = "receipts"


def generate_receipt_pdf(bill_id, booking_id, room_charges, extra_charges,
                          total_amount, payment_method, bill_date):
    """Generate a PDF receipt for a paid bill using reportlab."""
    os.makedirs(RECEIPT_DIR, exist_ok=True)
    filepath = os.path.join(RECEIPT_DIR, f"receipt_{bill_id}.pdf")

    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter

    # Title
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width / 2, height - 80, "Payment Receipt")

    c.setFont("Helvetica", 10)
    c.drawCentredString(width / 2, height - 100, "Hotel Billing & Payment Module")

    c.line(60, height - 115, width - 60, height - 115)

    # Details
    c.setFont("Helvetica", 12)
    y = height - 150
    line_height = 22

    details = [
        ("Bill ID:", str(bill_id)),
        ("Booking ID:", str(booking_id)),
        ("Bill Date:", str(bill_date)),
        ("Room Charges:", f"{room_charges:.2f}"),
        ("Extra Service Charges:", f"{extra_charges:.2f}"),
        ("Total Amount:", f"{total_amount:.2f}"),
        ("Payment Method:", str(payment_method)),
        ("Payment Status:", "Paid"),
    ]

    for label, value in details:
        c.setFont("Helvetica-Bold", 12)
        c.drawString(80, y, label)
        c.setFont("Helvetica", 12)
        c.drawString(260, y, value)
        y -= line_height

    c.line(60, y - 10, width - 60, y - 10)

    c.setFont("Helvetica-Oblique", 10)
    c.drawCentredString(width / 2, y - 30, "Thank you for your payment!")

    c.save()
    return filepath


def create_bill():
    bill_id = input("Enter Bill ID: ")
    booking_id = input("Enter Booking ID: ")

    try:
        room_charges = float(input("Enter Room Charges: "))
        extra_charges = float(input("Enter Extra Service Charges: "))
    except ValueError:
        print("Please enter valid numbers for charges.")
        return

    total_amount = room_charges + extra_charges
    bill_date = date.today()

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    INSERT INTO billing
    (bill_id, booking_id, room_charges, extra_charges, total_amount, payment_status, bill_date)
    VALUES (%s,%s,%s,%s,%s,%s,%s)
    """

    try:
        cursor.execute(query, (bill_id, booking_id, room_charges, extra_charges, total_amount, "Pending", bill_date))
        conn.commit()
        print("Bill Created Successfully!")
        print("Total Amount =", total_amount)
    except Exception as e:
        print("Error:", e)
    finally:
        cursor.close()
        conn.close()

def view_bills():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM billing")
        records = cursor.fetchall()

        if len(records) == 0:
           print("No Bills Found.")
        else:
            print("\n===== Bills List =====")
            for data in records:
                print("Bill ID :", data[0])
                print("Booking ID :", data[1])
                print("Room Charges :", data[2])
                print("Extra Charges :", data[3])
                print("Total Amount :", data[4])
                print("Payment Method:", data[5])
                print("Payment Status:", data[6])
                print("Bill Date :", data[7])
                print("----------------------------")

        cursor.close()
        conn.close()
    except Exception as e:
        print("error in view_bills:",e)

def make_payment():
    bill_id = input("Enter Bill ID: ")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM billing WHERE bill_id=%s", (bill_id,))
    data = cursor.fetchone()

    if data:
        if data[6] == "Paid":
            print("This bill is already Paid.")
            cursor.close()
            conn.close()
            return

        print("Payment Methods:")
        print("1. Cash")
        print("2. Card")
        print("3. UPI")

        method = input("Select Payment Method: ")

        if method == "1":
            payment = "Cash"
        elif method == "2":
            payment = "Card"
        elif method == "3":
            payment = "UPI"
        else:
            payment = "Unknown"

        query = "UPDATE billing SET payment_status=%s, payment_method=%s WHERE bill_id=%s"
        cursor.execute(query, ("Paid", payment, bill_id))
        conn.commit()

        print("Payment Received Successfully!")

        # Generate PDF receipt
        try:
            receipt_path = generate_receipt_pdf(
                bill_id=data[0],
                booking_id=data[1],
                room_charges=data[2],
                extra_charges=data[3],
                total_amount=data[4],
                payment_method=payment,
                bill_date=data[7],
            )
            print(f"Receipt Generated: {receipt_path}")
        except Exception as e:
            print("Payment recorded, but failed to generate PDF receipt:", e)
    else:
        print("Bill Not Found!")

    cursor.close()
    conn.close()

def search_bill():
    search = input("Enter Bill ID or Booking ID: ")

    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM billing WHERE bill_id=%s OR booking_id=%s"
    cursor.execute(query, (search, search))
    records = cursor.fetchall()

    if records:
        print("\nBill Found")
        for data in records:
            print("Bill ID :", data[0])
            print("Booking ID :", data[1])
            print("Room Charges :", data[2])
            print("Extra Charges :", data[3])
            print("Total Amount :", data[4])
            print("Payment Method:", data[5])
            print("Payment Status:", data[6])
            print("Bill Date :", data[7])
            print("----------------------------")
    else:
        print("Bill Not Found!")

    cursor.close()
    conn.close()

def update_bill():
    bill_id = input("Enter Bill ID: ")

    try:
        room_charges = float(input("Enter New Room Charges: "))
        extra_charges = float(input("Enter New Extra Charges: "))
    except ValueError:
        print("Please enter valid numbers.")
        return

    total_amount = room_charges + extra_charges

    conn = get_connection()
    cursor = conn.cursor()

    query = """
    UPDATE billing
    SET room_charges=%s, extra_charges=%s, total_amount=%s
    WHERE bill_id=%s
    """

    cursor.execute(query, (room_charges, extra_charges, total_amount, bill_id))
    conn.commit()

    if cursor.rowcount > 0:
        print("Bill Updated Successfully!")
    else:
        print("Bill ID Not Found.")

    cursor.close()
    conn.close()

def delete_bill():
    bill_id = input("Enter Bill ID to Delete: ")

    conn = get_connection()
    cursor = conn.cursor()

    query = "DELETE FROM billing WHERE bill_id=%s"
    cursor.execute(query, (bill_id,))
    conn.commit()

    if cursor.rowcount > 0:
        print("Bill Deleted Successfully!")
    else:
        print("Bill ID Not Found.")

    cursor.close()
    conn.close()

# ===== MAIN MENU =====
while True:
    print("\n===== Billing and Payment Module =====")
    print("1. Create Bill")
    print("2. View Bills")
    print("3. Payment")
    print("4. Search Bill")
    print("5. Update Bill")
    print("6. Delete Bill")
    print("7. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        create_bill()
    elif choice == "2":
        view_bills()
    elif choice == "3":
        make_payment()
    elif choice == "4":
        search_bill()
    elif choice == "5":
        update_bill()
    elif choice == "6":
        delete_bill()
    elif choice == "7":
        print("Thank You!")
        break
    else:
        print("Invalid Choice!")