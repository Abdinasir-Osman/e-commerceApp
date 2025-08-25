# KaboMart Backend API

Backend API for KaboMart - Somali E-commerce Shoe Store built with FastAPI and MySQL.

## Features

- 🔐 **Authentication & Authorization**: JWT-based authentication with role-based access control
- 👥 **User Management**: Customer registration, login, profile management
- 📦 **Product Management**: Categories, products, variants with stock management
- 🛒 **Shopping Cart**: Add, update, remove items with validation
- 📋 **Order Management**: Complete order lifecycle with tracking
- ⭐ **Reviews & Ratings**: Product reviews with admin moderation
- 📍 **Address Management**: Multiple addresses with default selection
- 🔍 **Search & Filtering**: Advanced product search and filtering
- 📊 **Admin Dashboard**: Order statistics and management tools

## Tech Stack

- **Framework**: FastAPI
- **Database**: MySQL with SQLAlchemy ORM
- **Authentication**: JWT tokens
- **Password Hashing**: bcrypt
- **Validation**: Pydantic
- **Documentation**: Auto-generated OpenAPI/Swagger

## Installation

### Prerequisites

- Python 3.8+
- MySQL 8.0+
- pip

### Setup

1. **Clone the repository**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Database Setup**
   - Create MySQL database: `kabomart_db`
   - Update database connection in `config.py` or create `.env` file

5. **Environment Variables**
   Create `.env` file based on `env_example.txt`:
   ```env
   DATABASE_URL=mysql+pymysql://username:password@localhost:3306/kabomart_db
   SECRET_KEY=your-secret-key-here
   ```

6. **Run Database Migrations**
   ```bash
   python main.py
   ```

7. **Seed Database (Optional)**
   ```bash
   python seed_data.py
   ```

8. **Start the Server**
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:8000`

## API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Default Users

After running the seeder:

### Admin User
- Email: `admin@kabomart.com`
- Password: `admin123`

### Test Customer
- Email: `customer@test.com`
- Password: `customer123`

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login
- `GET /api/v1/auth/me` - Get current user profile
- `PUT /api/v1/auth/me` - Update user profile

### Categories
- `GET /api/v1/categories` - Get all categories
- `GET /api/v1/categories/tree` - Get category tree
- `POST /api/v1/categories` - Create category (Admin)
- `PUT /api/v1/categories/{id}` - Update category (Admin)
- `DELETE /api/v1/categories/{id}` - Delete category (Admin)

### Products
- `GET /api/v1/products` - Get products with filtering
- `GET /api/v1/products/search` - Search products
- `GET /api/v1/products/{id}` - Get product by ID
- `POST /api/v1/products` - Create product (Admin)
- `PUT /api/v1/products/{id}` - Update product (Admin)
- `DELETE /api/v1/products/{id}` - Delete product (Admin)

### Cart
- `GET /api/v1/cart` - Get cart items
- `POST /api/v1/cart/add` - Add item to cart
- `PUT /api/v1/cart/{item_id}` - Update cart item
- `DELETE /api/v1/cart/{item_id}` - Remove item from cart
- `DELETE /api/v1/cart` - Clear cart
- `GET /api/v1/cart/summary` - Get cart summary

### Orders
- `GET /api/v1/orders` - Get user orders
- `POST /api/v1/orders` - Create order
- `GET /api/v1/orders/{id}` - Get order details
- `PUT /api/v1/orders/{id}` - Update order (Admin)
- `GET /api/v1/orders/{id}/tracking` - Get order tracking
- `POST /api/v1/orders/{id}/cancel` - Cancel order

### Reviews
- `GET /api/v1/reviews/product/{product_id}` - Get product reviews
- `POST /api/v1/reviews` - Create review
- `PUT /api/v1/reviews/{id}` - Update review
- `DELETE /api/v1/reviews/{id}` - Delete review

### Addresses
- `GET /api/v1/addresses` - Get user addresses
- `POST /api/v1/addresses` - Create address
- `PUT /api/v1/addresses/{id}` - Update address
- `DELETE /api/v1/addresses/{id}` - Delete address
- `POST /api/v1/addresses/{id}/set-default` - Set default address

## Database Schema

### Core Tables
- `users` - User accounts and authentication
- `categories` - Product categories with hierarchy
- `products` - Product information
- `product_variants` - Product variants (size, color, price, stock)
- `cart_items` - Shopping cart items
- `orders` - Order information
- `order_items` - Order line items
- `reviews` - Product reviews and ratings
- `addresses` - User shipping addresses

## Features in Detail

### Authentication
- JWT token-based authentication
- Password hashing with bcrypt
- Role-based access control (Admin/Customer)
- Token expiration (7 days by default)

### Product Management
- Hierarchical categories (parent/child relationships)
- Product variants with size, color, price, and stock
- Image management
- Tags and search functionality
- Stock validation

### Order Management
- Complete order lifecycle: Pending → Confirmed → Shipped → Delivered
- Order cancellation with stock restoration
- Order tracking with timeline
- Payment method support (COD, Mobile Money)
- Shipping fee calculation based on region

### Cart System
- Add/remove items with quantity validation
- Stock checking
- Cart validation
- Automatic price calculation

### Reviews System
- Rating system (1-5 stars)
- Review moderation (admin approval required)
- Only customers who purchased can review
- Automatic product rating updates

## Development

### Running in Development Mode
```bash
python main.py
```

### Running Tests
```bash
# Add test files and run with pytest
pytest
```

### Code Formatting
```bash
# Install black and format code
pip install black
black .
```

## Production Deployment

### Environment Variables
Set these in production:
- `DATABASE_URL` - Production database URL
- `SECRET_KEY` - Strong secret key
- `DEBUG=False`
- `CORS_ORIGINS` - Allowed frontend domains

### Database
- Use production MySQL server
- Set up proper backups
- Configure connection pooling

### Security
- Use HTTPS
- Set up proper CORS origins
- Use strong secret keys
- Enable rate limiting
- Set up monitoring

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License.

