# StockFlow - Sales Order & Inventory Management System

## Overview
A RESTful API system for managing sales orders and inventory for auto parts distribution.

## Tech Stack
- Python 3.10+
- Django 4.2+
- Django REST Framework
- SQLite

## Setup Instructions
1. Clone the repository
   git clone <your-repo-url>
   cd stockflow

2. Create virtual environment
   python -m venv venv
   venv\Scripts\activate

3. Install dependencies
   pip install -r requirements.txt

4. Run migrations
   python manage.py migrate

5. Run server
   python manage.py runserver

## API Endpoints

### Products
- GET    /api/products/         - List all products
- POST   /api/products/         - Create product
- GET    /api/products/{id}/    - Get product
- PUT    /api/products/{id}/    - Update product
- DELETE /api/products/{id}/    - Delete product

### Dealers
- GET  /api/dealers/         - List all dealers
- POST /api/dealers/         - Create dealer
- GET  /api/dealers/{id}/    - Get dealer
- PUT  /api/dealers/{id}/    - Update dealer

### Orders
- GET  /api/orders/              - List all orders
- POST /api/orders/              - Create draft order
- GET  /api/orders/{id}/         - Get order details
- PUT  /api/orders/{id}/         - Update draft order
- POST /api/orders/{id}/confirm/ - Confirm order
- POST /api/orders/{id}/deliver/ - Mark as delivered

### Inventory
- GET /api/inventory/                  - List inventory
- PUT /api/inventory/{product_id}/     - Update stock

## Example Requests

### Create Product
POST /api/products/
{
    "name": "Brake Pad",
    "sku": "BP001",
    "price": "500.00",
    "description": "High quality brake pad"
}

### Create Dealer
POST /api/dealers/
{
    "name": "ABC Motors",
    "email": "abc@motors.com",
    "phone": "9876543210",
    "address": "Bangalore"
}

### Create Order
POST /api/orders/
{
    "dealer": 1,
    "items": [
        {
            "product": 1,
            "quantity": 10,
            "unit_price": "500.00"
        }
    ]
}

### Confirm Order
POST /api/orders/1/confirm/

### Deliver Order
POST /api/orders/1/deliver/

## Business Rules
- Stock is deducted only when order is confirmed
- Cannot confirm order if insufficient stock
- Order flow: Draft → Confirmed → Delivered
- Confirmed/Delivered orders cannot be edited

## Assumptions
- Single warehouse inventory system
- No authentication required (admin manages everything)
- SQLite used for simplicity