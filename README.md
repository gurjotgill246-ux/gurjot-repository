# Blood Donor Registry

A Class XII Computer Science demonstration project using Python and MySQL.

## Features
- Register donors with basic input validation
- Search donors by blood group or city
- Record donation history
- Change donor contact availability
- View blood-group counts and list all donors
- Demonstrate a 90-day date calculation rule

## Requirements
- Python 3.8+
- MySQL Server 8.0+
- `mysql-connector-python`

## Setup

1. Install and start MySQL Server.
2. Open `setup.sql` in MySQL Workbench and execute it.
3. Open a terminal in this project folder.
4. Install the Python dependency:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Configure the database connection. The defaults are `localhost`, user `root`,
   an empty password, and database `blood_donor_db`. If your MySQL root account
   has a password, set it before running:

   **Windows Command Prompt**
   ```bat
   set DB_HOST=localhost
   set DB_USER=root
   set DB_PASSWORD=your_mysql_password
   set DB_NAME=blood_donor_db
   ```

   **PowerShell**
   ```powershell
   $env:DB_HOST="localhost"
   $env:DB_USER="root"
   $env:DB_PASSWORD="your_mysql_password"
   $env:DB_NAME="blood_donor_db"
   ```

6. Run:

   ```bash
   python blood_donor.py
   ```

## Important limitations
This is a classroom demonstration, not a real blood-donation or medical system.
The 90-day rule is a simplified project rule and must not be used to determine
real donor eligibility. Never enter or publish real people's personal details.
The included sample records are fictional.

## Reference and attribution
The accompanying `blood-donor-registry-report.pdf` is a reference document by
KV Coders. This code is a runnable learning implementation prepared separately;
review it, understand it, and adapt it according to your teacher's requirements.
