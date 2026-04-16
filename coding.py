
from flask import Flask, request, jsonify
import requests

import os
import logging
logger=logging.getLogger(__name__)
#hardcoded string updated
API_URL="http://127.0.0.1:5000/bookings"
import threading
lock = threading.Lock()

app = Flask(__name__)

# Mock database for booked rooms
booked_rooms = set()  # Postgre/sql database can be used for production

@app.route('/bookings', methods=['POST'])
def book_room():
    data = request.get_json()
    if not data:
        logger.error('No data provided in the request.')
        return jsonify({'success': False, 'message': 'No data provided.'}), 400
    room_number = data.get('roomNumber')

    if not room_number:
        logger.error('Room number is not present in the request data.')
        return jsonify({'success': False, 'message': 'Room number is not present in data.'}), 400
    if not isinstance(room_number, int) or room_number <= 0 or room_number > 100:
        logger.error('Invalid room number provided.')
        return jsonify({'success': False, 'message': 'Invalid room number. Please enter a positive integer between 1 and 100.'}), 400
    if room_number in booked_rooms:
        logger.warning(f'Room number {room_number} is already booked.')
        return jsonify({'success': False, 'message': f'Room number {room_number} is already booked.'}), 400
    return room_booking_status(room_number)

def room_booking_status(room_number):
    with lock:
        booked_rooms.add(room_number)
    logger.info(f'Room number {room_number} has been successfully booked.')
    return jsonify({'success': True, 'message': f'Successfully booked room number {room_number}.'}), 200

if __name__ == '__main__':
    app.run()


class HotelRoomBooking:
    def __init__(self):
        self.api_url = os.getenv('API_URL')  # Update this URL as needed

    def book_room(self, room_number):
        """Send a POST request to book a room."""
        try:
            logger.info(f'Attempting to book room number {room_number} by sending a POST request to {self.api_url}.')
            response = requests.post(self.api_url, json={"roomNumber": room_number}, timeout=5)
        except requests.RequestException as e:
            logger.error(f'Error occurred while sending request: {e}')
            return {"success": False, "message": "An error occurred while sending the request."}
        # Check if the request was successful
        if response.status_code == 200:
            return response.json()
        else:
            logger.error(f'Failed to book room: {response.json().get("message", "An error occurred.")}')
            return {"success": False, "message": response.json().get("message", "An error occurred.")}

    def handle_booking(self, room_number):
        """Handle the booking process."""
        if room_number <= 0:
            logger.error('Please enter a valid room number.')
            return
        booking_response = self.book_room(room_number)
        if booking_response["success"]:
            logger.info(f'Successfully booked room number {room_number}.')
        else:
            logger.error(f'Failed to book room: {booking_response["message"]}')