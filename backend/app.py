# app.py
# A simple backend for an airline reservation system using the Flask framework.
# To run this:
# 1. Install Flask: pip install Flask Flask-Cors
# 2. Run the file: python app.py
# 3. The server will start, usually at http://127.0.0.1:5000

from flask import Flask, jsonify, request
from flask_cors import CORS
import random
import threading

# --- Create the Flask Application ---
app = Flask(__name__)
# CORS allows the frontend (running on a different address) to talk to this backend.
CORS(app)

# --- In-Memory Database ---
# In a real application, this data would be in a proper database like PostgreSQL or MySQL.
# For this example, we'll store flights in a Python dictionary.
# The key is the flight number, and the value is another dictionary with flight details.
flights_db = {
    "AI202": {"origin": "Delhi", "destination": "Mumbai", "total_seats": 150, "available_seats": 120, "base_price": 5000.0},
    "UK810": {"origin": "Delhi", "destination": "Bangalore", "total_seats": 100, "available_seats": 5, "base_price": 6500.0},
    "6E555": {"origin": "Mumbai", "destination": "Chennai", "total_seats": 120, "available_seats": 80, "base_price": 4500.0},
}

# --- Thread Safety Lock ---
# This is the Python equivalent of a C++ mutex. It ensures that when we are
# checking and booking a seat, another request can't interfere, which is
# crucial for preventing overbooking the last seat.
booking_lock = threading.Lock()

# --- Helper Function for Dynamic Pricing ---
def calculate_dynamic_price(flight):
    """Calculates the ticket price based on demand."""
    # Demand Factor: Price increases as available seats decrease.
    # A value between 0.0 (full flight) and 1.0 (empty flight).
    occupancy = 1.0 - (flight['available_seats'] / flight['total_seats'])

    # Increase price by up to 75% based on how full the flight is.
    demand_multiplier = 1 + (occupancy * 0.75)

    # Add a small random element to simulate time-based urgency
    random_factor = 1 + (random.randint(-5, 10) / 100.0) # +/- 5-10%

    dynamic_price = flight['base_price'] * demand_multiplier * random_factor
    return round(dynamic_price, 2)


# --- API Endpoints ---

@app.route('/api/flights/search', methods=['GET'])
def search_flights():
    """
    API endpoint to search for flights.
    Accepts 'origin' and 'destination' as query parameters.
    Example URL: http://127.0.0.1:5000/api/flights/search?origin=Delhi&destination=Mumbai
    """
    origin = request.args.get('origin')
    destination = request.args.get('destination')

    if not origin or not destination:
        return jsonify({"error": "Origin and destination parameters are required"}), 400

    # Find all flights matching the search criteria
    found_flights = []
    for flight_num, details in flights_db.items():
        if details['origin'].lower() == origin.lower() and details['destination'].lower() == destination.lower():
            # For each found flight, calculate its current dynamic price
            current_price = calculate_dynamic_price(details)
            flight_info = {
                "flight_number": flight_num,
                "origin": details['origin'],
                "destination": details['destination'],
                "available_seats": details['available_seats'],
                "price": current_price
            }
            found_flights.append(flight_info)

    return jsonify(found_flights)


@app.route('/api/book', methods=['POST'])
def book_ticket():
    """
    API endpoint to book a ticket.
    Expects a JSON payload with 'flight_number' and 'passenger_name'.
    """
    data = request.get_json()
    flight_num = data.get('flight_number')
    passenger_name = data.get('passenger_name')

    if not flight_num or not passenger_name:
        return jsonify({"error": "Flight number and passenger name are required"}), 400

    # --- Critical Section Starts Here ---
    # We acquire the lock to ensure thread safety. Only one request can
    # execute this block of code at a time.
    with booking_lock:
        if flight_num not in flights_db:
            return jsonify({"error": "Flight not found"}), 404

        flight = flights_db[flight_num]

        if flight['available_seats'] > 0:
            # If seats are available, book one.
            flight['available_seats'] -= 1
            
            # In a real app, we would save this booking to a 'tickets' database table.
            booking_id = random.randint(10000, 99999)
            
            print(f"SUCCESS: Booked seat on {flight_num} for {passenger_name}. Seats left: {flight['available_seats']}")
            
            return jsonify({
                "message": "Booking successful!",
                "booking_id": booking_id,
                "flight_number": flight_num,
                "passenger_name": passenger_name
            }), 200
        else:
            # If no seats are available.
            print(f"FAILED: Booking failed for {passenger_name} on {flight_num}. No seats left.")
            return jsonify({"error": "Sorry, no seats available on this flight."}), 400
    # The lock is automatically released when the 'with' block exits.
    # --- Critical Section Ends Here ---


# --- Main execution ---
if __name__ == '__main__':
    # The host='0.0.0.0' makes the server accessible from other devices on your network.
    # The debug=True automatically reloads the server when you make code changes.
    app.run(host='0.0.0.0', port=5000, debug=True)
