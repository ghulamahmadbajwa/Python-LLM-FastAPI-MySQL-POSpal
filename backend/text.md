project/
│── main.py                # 🚪 Entry point (runs FastAPI app)
│── app/
│   ├── __init__.py        # marks folder as a Python package
│   ├── config.py          # ⚙️ Loads environment + DB settings
│   ├── schema.py          # 📑 Database schema text for LLM
│   ├── llm.py             # 🧠 Functions to talk with LLM (SQL + summaries)
│   ├── db.py              # 🗄️ Functions to connect & run queries on SQL Server
│   ├── api.py             # 🌐 FastAPI endpoints (routes)
│   └── utils.py           # 🔧 Helpers (table formatting, stripping SQL fences, etc.)
│── .env                   # 🔑 Secrets (DB + API keys)
│── requirements.txt       # 📦 Python dependencies
│── venv/                  # 🐍 Virtual environment
│── __pycache__/           # ⚡ Auto-generated compiled Python files



.\venv\Scripts\activate
uvicorn main:app --reload



==================================================================================================================================================================================



👥 Passengers Questions
"Show me all passengers"

"List passengers from New York"

"How many female passengers are there?"

"Find passengers born after 2000"

"Show passengers with passport numbers"

✈️ Flights & Aircraft Questions
"List all aircraft models"

"Show flights departing today"

"Which aircraft has the highest capacity?"

"Find flights from New York to London"

"Show upcoming flights"

🎫 Bookings & Tickets Questions
"Show all bookings"

"Find bookings with credit card payment"

"Show expensive tickets (over $500)"

"List business class tickets"

"Find bookings for flight ABC123"

👨‍✈️ Staff & Crew Questions
"List all crew staff"

"Show pilots only" (assuming Designation field)

"Find staff from California"

"How many male crew members?"

"Show staff assignments for tomorrow"

📊 Aggregate Questions
"Total revenue from ticket sales"

"Average ticket price"

"Number of bookings per flight"

"Most common payment method"

"Count of passengers per city"

🔗 Join Questions
"Show passengers with their bookings"

"List flights with aircraft details"

"Show crew assignments with staff names"

"Passengers with their ticket information"

"Flights with assigned crew members"

📅 Date-Based Questions
"Bookings made this month"

"Flights scheduled for next week"

"Passengers born in January"

"Today's departures"

"Bookings from last 7 days"

🔍 Advanced Questions
"Find available seats on flight XYZ789"

"Passengers without bookings"

"Most popular destination"

"Flights with no crew assigned"

"Duplicate passport numbers"

💰 Financial Questions
"Total amount paid per passenger"

"Revenue by payment method"

"Average booking amount"

"Highest priced ticket"

"Total sales this year"

🏆 Top N Questions
"Top 5 most expensive flights"

"10 most recent bookings"

"3 largest aircraft by capacity"

"Top spending passengers"

"Most booked flights"

🧪 Start with these 5 simple tests:
"Show me all passengers"

"List all aircraft models"

"How many bookings are there?"

"Find flights tomorrow"

"Show crew staff from New York"