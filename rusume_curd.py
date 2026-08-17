import mysql.connector
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os 
from tkinter import Tk, filedialog

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Shubham@1978",
    database="db3_link_code"
)
cursor = conn.cursor()

"""
cursor.execute(CREATE TABLE files (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fullname VARCHAR(100),
    position VARCHAR(100),
    filename VARCHAR(255),
    filedata LONGBLOB
);)
"""

# to pick file from system
def pick_file(title="Select a PDF file", filetypes=(("PDF files", "*.pdf"), ("All files", "*.*"))):
    root = Tk()
    root.withdraw()          # hide the empty tkinter root window
    root.attributes("-topmost", True)  # bring dialog to front
    filepath = filedialog.askopenfilename(title=title, filetypes=filetypes)
    root.destroy()
    return filepath  # empty string "" if user cancels


def pick_save_location(default_name="downloaded_file.pdf", title="Save file as"):
    root = Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    save_path = filedialog.asksaveasfilename(
        title=title,
        initialfile=default_name,
        defaultextension=".pdf",
        filetypes=(("PDF files", "*.pdf"), ("All files", "*.*"))
    )
    root.destroy()
    return save_path  

def upload_resume(fullname, position):
    filepath = pick_file(title="Select resume PDF to upload")

    if not filepath:
        print("no file selected, upload cancelled")
        return

    filename = os.path.basename(filepath) 

    try:
        with open(filepath, "rb") as f:
            filedata = f.read()
    except FileNotFoundError:
        print("file not found, check the path and try again")
        return

    cursor.execute(
        "insert into files (fullname, position, filename, filedata) values (%s,%s,%s,%s)",
        (fullname, position, filename, filedata)
    )
    conn.commit()
    print("resume uploaded successfully")


def download_resume(id):
    cursor.execute("select * from files where id=%s", (id,))
    record = cursor.fetchone()

    if record:
        stored_filename = record[3]
        filedata = record[4]

        save_path = pick_save_location(default_name=stored_filename)

        if not save_path:
            print("no location selected, download cancelled")
            return

        with open(save_path, "wb") as file:
            file.write(filedata)
        print(f"downloaded to: {save_path}")
    else:
        print("record not found")


def update_name(id, new_name):
    cursor.execute("select * from files where id=%s", (id,))
    record = cursor.fetchone()

    if record:
        cursor.execute(
            "update files set fullname=%s where id=%s",
            (new_name, id)
        )
        conn.commit()
        print("name updated successfully")
    else:
        print("record not found")


def delete_resume(id):
    cursor.execute("select * from files where id=%s", (id,))
    record = cursor.fetchone()

    if record:
        cursor.execute("delete from files where id=%s", (id,))
        conn.commit()
        print("resume deleted successfully")
    else:
        print("record not found")

#Option to perfrom the operation
def menu():
    while True:
        print("\nResume File Operations")
        print("1. Upload resume")
        print("2. Download resume")
        print("3. Update name")
        print("4. Delete resume")
        print("5. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            fullname = input("Enter full name: ")
            position = input("Enter position: ")
            upload_resume(fullname, position)  # file picker opens automatically

        elif choice == "2":
            id = input("Enter record id: ")
            download_resume(id)  # save-location picker opens automatically

        elif choice == "3":
            id = input("Enter record id: ")
            new_name = input("Enter new name: ")
            update_name(id, new_name)

        elif choice == "4":
            id = input("Enter record id: ")
            delete_resume(id)

        elif choice == "5":
            print("Exiting...")
            break

        else:
            print("Invalid choice, try again")


if __name__ == "__main__":
    menu()

cursor.close()
conn.close()