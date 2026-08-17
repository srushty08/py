import tkinter as tk
from tkinter import ttk, messagebox
from db import get_connection   # <-- shared connection module
import guests_module            # <-- full Add/View/Search/Update/Delete Guests module

#--- MAIN WINDOW

root = tk.Tk()
root.title("Hotel Management System")
root.geometry("1400x800")
root.state("zoomed")          # Full screen (Windows)
root.configure(bg="#F4F6F8")

#--- COLORS

HEADER = "#1F3A5F"
SIDEBAR = "#2C3E50"
CONTENT = "#ECF0F1"
BUTTON = "#34495E"

#--- HEADER

header = tk.Frame(root, bg=HEADER, height=60)
header.pack(side="top", fill="x")

title = tk.Label(
    header,
    text="HOTEL MANAGEMENT SYSTEM",
    bg=HEADER,
    fg="white",
    font=("Arial", 20, "bold")
)
title.pack(side="left", padx=20)

admin = tk.Label(
    header,
    text="Admin",
    bg=HEADER,
    fg="white",
    font=("Arial", 12, "bold")
)
admin.pack(side="right", padx=20)

#--- SIDEBAR

sidebar = tk.Frame(root, bg=SIDEBAR, width=220)
sidebar.pack(side="left", fill="y")

#--- CONTENT AREA

content = tk.Frame(root, bg=CONTENT)
content.pack(side="right", fill="both", expand=True)


# =====================================================
# GENERIC PLACEHOLDER PAGE
# Used for menu items that don't have a DB-connected
# page built yet (Dashboard, Settings, Logout, etc.)
# =====================================================
def show_page(name):
    for widget in content.winfo_children():
        widget.destroy()

    heading = tk.Label(
        content,
        text=name,
        font=("Arial", 26, "bold"),
        bg=CONTENT
    )
    heading.pack(pady=25)

    info = tk.Label(
        content,
        text=f"This is the {name} Module",
        font=("Arial", 16),
        bg=CONTENT
    )
    info.pack()


# =====================================================
# ROUTER
# Maps sidebar menu names to the correct page function.
# Add new entries here as more DB-connected pages are built
# (e.g. "Rooms": show_rooms_page, "Staff": show_staff_page)
# =====================================================
def open_page(name):
    if name == "Guests":
        guests_module.show_guests_page(content)
    else:
        show_page(name)


# ---------------- MENU

menus = [
    "Dashboard",
    "Guests",
    "Rooms",
    "Bookings",
    "Check In",
    "Check Out",
    "Billing",
    "Housekeeping",
    "Staff",
    "Reports",
    "Settings",
    "Logout"
]

for menu in menus:
    b = tk.Button(
        sidebar,
        text=menu,
        width=22,
        height=2,
        bg=BUTTON,
        fg="white",
        relief="flat",
        font=("Arial", 11, "bold"),
        command=lambda m=menu: open_page(m)
    )
    b.pack(pady=4)

# ---------------- DASHBOARD

open_page("Dashboard")

# ---------------- FOOTER

footer = tk.Frame(root, bg=HEADER, height=30)
footer.pack(side="bottom", fill="x")

label = tk.Label(
    footer,
    text="© 2026 Hotel Management System",
    bg=HEADER,
    fg="white"
)
label.pack()

root.mainloop()
