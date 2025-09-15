SCHEMA = """
Tables:
Admins(Admin_id TEXT PRIMARY KEY, FName TEXT, LName TEXT, Email TEXT, Phone TEXT, Address TEXT, DateOfBirth DATE, Gender TEXT)
Aircrafts(Ac_id TEXT PRIMARY KEY, Aircraft_Name TEXT, Model TEXT, Capacity INT)
Bookings(Bk_id TEXT PRIMARY KEY, Passenger_id TEXT, Tkt_id TEXT, PaymentMethod TEXT, AmountPaid NUMERIC, 
         Flight_id TEXT, Seat_No TEXT, BookingDate DATETIME, Status TEXT)
Crew_Staff(Staff_id TEXT PRIMARY KEY, FName TEXT, LName TEXT, Designation TEXT, DateOfBirth DATE, Gender TEXT, 
           Email TEXT, Phone TEXT, Address TEXT)
Flight_Schedule(Flight_id TEXT PRIMARY KEY, DepartureTime DATETIME, ArrivalTime DATETIME, 
                Ac_id TEXT, Admin_id TEXT)
Passengers(Passenger_id TEXT PRIMARY KEY, FName TEXT, LName TEXT, Email TEXT, Phone TEXT, Address TEXT, 
           DateOfBirth DATE, Gender TEXT, Cnic TEXT, passport_no TEXT)
StaffAssignments(Assg_id TEXT PRIMARY KEY, Flight_id TEXT, Staff_id TEXT, AssignmentDate DATETIME)
Tickets(Tkt_id TEXT PRIMARY KEY, Class TEXT, Ticket_from TEXT, Ticket_to TEXT, Price NUMERIC)

Relationships:
- Flight_Schedule.Ac_id → Aircrafts.Ac_id
- Flight_Schedule.Admin_id → Admins.Admin_id
- StaffAssignments.Flight_id → Flight_Schedule.Flight_id
- StaffAssignments.Staff_id → Crew_Staff.Staff_id
- Bookings.Passenger_id → Passengers.Passenger_id
- Bookings.Tkt_id → Tickets.Tkt_id
- Bookings.Flight_id → Flight_Schedule.Flight_id
"""
