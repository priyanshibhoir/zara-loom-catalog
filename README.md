# Zara & Loom Studio — D2C Product Catalog & Admin Inventory System

A full-stack D2C storefront and inventory management system built with HTML5, CSS3, JavaScript, FastAPI, and SQLite.

## Key Features
- Filterable Product Catalog: Category filtering (Apparel, Jewelry, Skincare, Accessories, Home Decor) with live stock badges.
- Shopping Bag & WhatsApp Checkout: Live quantity controls, 1-click WhatsApp itemized order summary, and direct database order capture.
- Owner Admin Panel (/admin): Passcode-protected dashboard (admin123) to publish new products, toggle In Stock / Out of Stock status, and manage customer orders.

## Quick Start
1. python -m venv venv
2. .\venv\Scripts\Activate.ps1
3. pip install fastapi uvicorn
4. python -m uvicorn backend.main:app --port 8002
