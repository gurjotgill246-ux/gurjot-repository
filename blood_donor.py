"""
Blood Donor Registry — Class XII Computer Science project
Educational demonstration only. Uses fictional sample data.
Do not use this program to make real medical or donor-eligibility decisions.
"""

import os
from datetime import date
import mysql.connector
from mysql.connector import Error

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "blood_donor_db")

BLOOD_GROUPS = ("A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-")
GAP_DAYS = 90  # Demonstration rule from the reference project; not medical guidance.

COLUMNS = (
    "donor_id, name, age, blood_group, city, phone, "
    "last_donation, available"
)


def get_connection():
    """Open a connection to the configured MySQL database."""
    return mysql.connector.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
    )


def read_int(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Please enter a whole number.")


def read_group():
    group = input(
        "Blood group (A+, A-, B+, B-, O+, O-, AB+, AB-): "
    ).strip().upper()
    if group not in BLOOD_GROUPS:
        print("Invalid blood group.")
        return None
    return group


def can_donate(last_donation, available):
    """Apply the project's demonstration availability rule."""
    if available != "Y":
        return False
    if last_donation is None:
        return True
    return (date.today() - last_donation).days >= GAP_DAYS


def print_donors(rows):
    print(
        "\n{:<4} {:<18} {:<4} {:<5} {:<15} {:<12} {:<12} {:<8}".format(
            "ID", "Name", "Age", "Group", "City", "Phone",
            "Last given", "Can give"
        )
    )
    print("-" * 98)
    for donor_id, name, age, group, city, phone, last, available in rows:
        status = "Yes*" if can_donate(last, available) else "No"
        print(
            "{:<4} {:<18} {:<4} {:<5} {:<15} {:<12} {:<12} {:<8}".format(
                donor_id, name[:18], age, group, city[:15], phone,
                str(last) if last else "-", status
            )
        )
    print(f"{len(rows)} donor(s)")
    print("*Eligibility is only a project demonstration, not medical advice.")


def register_donor():
    name = input("Donor name: ").strip()
    age = read_int("Age: ")
    if not 18 <= age <= 65:
        print("For this project, donor age must be between 18 and 65.")
        return

    group = read_group()
    if group is None:
        return

    city = input("City: ").strip().title()
    phone = input("Phone (10 digits): ").strip()
    if not name or not city or len(phone) != 10 or not phone.isdigit():
        print("Name and city are required; phone must contain 10 digits.")
        return

    with get_connection() as con:
        cur = con.cursor()
        cur.execute(
            "INSERT INTO donors "
            "(name, age, blood_group, city, phone, available) "
            "VALUES (%s, %s, %s, %s, %s, 'Y')",
            (name, age, group, city, phone),
        )
        con.commit()
        print("Donor registered. Donor ID is", cur.lastrowid)


def search_by_group():
    group = read_group()
    if group is None:
        return
    with get_connection() as con:
        cur = con.cursor()
        cur.execute(
            f"SELECT {COLUMNS} FROM donors "
            "WHERE blood_group = %s ORDER BY city, name",
            (group,),
        )
        print_donors(cur.fetchall())


def search_by_city():
    city = input("City: ").strip()
    if not city:
        print("City cannot be empty.")
        return

    group = input("Blood group (press Enter for all groups): ").strip().upper()
    if group and group not in BLOOD_GROUPS:
        print("Invalid blood group.")
        return

    with get_connection() as con:
        cur = con.cursor()
        if group:
            cur.execute(
                f"SELECT {COLUMNS} FROM donors "
                "WHERE city = %s AND blood_group = %s "
                "ORDER BY blood_group, name",
                (city, group),
            )
        else:
            cur.execute(
                f"SELECT {COLUMNS} FROM donors "
                "WHERE city = %s ORDER BY blood_group, name",
                (city,),
            )
        print_donors(cur.fetchall())


def record_donation():
    donor_id = read_int("Donor ID: ")
    with get_connection() as con:
        cur = con.cursor()
        cur.execute(
            "SELECT name, last_donation, available "
            "FROM donors WHERE donor_id = %s",
            (donor_id,),
        )
        row = cur.fetchone()
        if row is None:
            print("No donor with this ID.")
            return

        name, last_donation, available = row
        if not can_donate(last_donation, available):
            print("The project rule does not allow recording this donation now.")
            return

        place = input("Place of donation (blood bank / camp): ").strip()
        if not place:
            print("Place cannot be empty.")
            return

        cur.execute(
            "INSERT INTO donations (donor_id, donation_date, place) "
            "VALUES (%s, %s, %s)",
            (donor_id, date.today(), place),
        )
        cur.execute(
            "UPDATE donors SET last_donation = %s WHERE donor_id = %s",
            (date.today(), donor_id),
        )
        con.commit()
        print("Donation recorded for", name)


def change_availability():
    donor_id = read_int("Donor ID: ")
    value = input("Available to be contacted? (Y/N): ").strip().upper()
    if value not in ("Y", "N"):
        print("Enter Y or N.")
        return

    with get_connection() as con:
        cur = con.cursor()
        cur.execute(
            "UPDATE donors SET available = %s WHERE donor_id = %s",
            (value, donor_id),
        )
        con.commit()
        print("Availability updated." if cur.rowcount else "No donor with this ID.")


def donation_history():
    donor_id = read_int("Donor ID: ")
    with get_connection() as con:
        cur = con.cursor()
        cur.execute(
            "SELECT d.name, n.donation_date, n.place "
            "FROM donations AS n "
            "JOIN donors AS d ON d.donor_id = n.donor_id "
            "WHERE n.donor_id = %s ORDER BY n.donation_date",
            (donor_id,),
        )
        rows = cur.fetchall()

    if not rows:
        print("No donations recorded for this donor.")
        return
    print("\nDonation history for", rows[0][0])
    for name, donation_date, place in rows:
        print(f"{donation_date} - {place}")


def group_report():
    with get_connection() as con:
        cur = con.cursor()
        cur.execute(
            "SELECT blood_group, COUNT(*), "
            "SUM(CASE WHEN available = 'Y' THEN 1 ELSE 0 END) "
            "FROM donors GROUP BY blood_group ORDER BY blood_group"
        )
        rows = cur.fetchall()

    print("\n{:<8} {:>10} {:>12}".format("Group", "Donors", "Available"))
    print("-" * 32)
    for group, total, available in rows:
        print("{:<8} {:>10} {:>12}".format(group, total, available or 0))


def list_all():
    with get_connection() as con:
        cur = con.cursor()
        cur.execute(f"SELECT {COLUMNS} FROM donors ORDER BY donor_id")
        print_donors(cur.fetchall())


def delete_donor():
    donor_id = read_int("Donor ID to remove: ")
    confirm = input(f"Delete donor {donor_id}? (Y/N): ").strip().upper()
    if confirm != "Y":
        print("Deletion cancelled.")
        return

    with get_connection() as con:
        cur = con.cursor()
        cur.execute("DELETE FROM donations WHERE donor_id = %s", (donor_id,))
        cur.execute("DELETE FROM donors WHERE donor_id = %s", (donor_id,))
        deleted = cur.rowcount
        con.commit()
        print("Donor removed." if deleted else "No donor with this ID.")


def main():
    while True:
        print("\n========== BLOOD DONOR REGISTRY ==========")
        print("1. Register donor          2. Search by blood group")
        print("3. Search by city          4. Record a donation")
        print("5. Change availability     6. Donation history")
        print("7. Blood group report      8. List all donors")
        print("9. Remove donor            0. Exit")
        choice = input("Enter your choice: ").strip()

        actions = {
            "1": register_donor,
            "2": search_by_group,
            "3": search_by_city,
            "4": record_donation,
            "5": change_availability,
            "6": donation_history,
            "7": group_report,
            "8": list_all,
            "9": delete_donor,
        }
        if choice == "0":
            print("Thank you.")
            break
        action = actions.get(choice)
        if action:
            action()
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    try:
        main()
    except Error as error:
        print("\nMySQL error:", error)
        print("Check that MySQL Server is running and DB settings are correct.")
