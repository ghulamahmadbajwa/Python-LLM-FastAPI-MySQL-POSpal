import pymysql

# Step 1: Open connection
connection = pymysql.connect(
    host="localhost",      # your hostname
    user="root",           # your username
    password="user",  # your password
    database="devpos_db",     # replace with your DB name (or create one in Workbench)
    port=3306              # default MySQL port
)

# Step 2: Create a cursor object
cursor = connection.cursor()

# Step 3: Run a simple query
cursor.execute("SELECT VERSION();")

# Step 4: Fetch result
data = cursor.fetchone()
print("Database version:", data)

# Step 5: Close connection
connection.close()
