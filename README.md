# KaboMart - E-Commerce Application

A full-stack e-commerce application built with FastAPI (Backend) and Flutter (Frontend).

## 🚀 Features

### Backend (FastAPI)
- **Authentication & Authorization**: JWT-based authentication with role-based access control
- **Product Management**: CRUD operations for products with variants
- **Category Management**: Hierarchical category system
- **Order Management**: Complete order lifecycle management
- **Cart System**: Shopping cart functionality
- **Review System**: Product reviews and ratings
- **Search & Filtering**: Advanced search with multiple filters
- **Analytics**: Sales and performance analytics
- **Notifications**: Real-time notifications system
- **Address Management**: User address management

### Frontend (Flutter)
- **Multi-Platform**: Web, Android, and iOS support
- **Role-Based UI**: Different interfaces for Admin, Customer, and Guest users
- **Responsive Design**: Modern and intuitive user interface
- **State Management**: Provider pattern for state management
- **Real-time Updates**: Live data synchronization
- **Offline Support**: Basic offline functionality

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI
- **Database**: MySQL
- **ORM**: SQLAlchemy
- **Authentication**: JWT (JSON Web Tokens)
- **Validation**: Pydantic
- **Server**: Uvicorn

### Frontend
- **Framework**: Flutter
- **State Management**: Provider
- **Navigation**: GoRouter
- **HTTP Client**: Dio
- **Local Storage**: SharedPreferences
- **Image Caching**: Cached Network Image
- **UI Components**: Material Design

## 📁 Project Structure

```
app_e-comerce/
├── backend/                 # FastAPI Backend
│   ├── Controllers/        # Business logic
│   ├── Models/            # Database models
│   ├── Routers/           # API endpoints
│   ├── Schemas/           # Pydantic schemas
│   ├── Utilities/         # Helper functions
│   ├── main.py           # Application entry point
│   ├── database.py       # Database configuration
│   ├── config.py         # Configuration settings
│   └── requirements.txt  # Python dependencies
│
└── e_app/                 # Flutter Frontend
    ├── lib/
    │   ├── models/       # Data models
    │   ├── providers/    # State management
    │   ├── screens/      # UI screens
    │   ├── services/     # API services
    │   ├── utils/        # Utilities
    │   ├── widgets/      # Reusable widgets
    │   └── main.dart     # App entry point
    └── pubspec.yaml      # Flutter dependencies
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Flutter 3.0+
- MySQL 8.0+
- Git

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Abdinasir-Osman/e-commerceApp.git
   cd e-commerceApp/backend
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

4. **Configure database**
   - Create a MySQL database named `e-comerce`
   - Update `.env` file with your database credentials:
     ```
     DATABASE_URL=mysql+mysqlconnector://username:password@localhost:3306/e-comerce
     SECRET_KEY=your-secret-key
     ALGORITHM=HS256
     ACCESS_TOKEN_EXPIRE_MINUTES=30
     ```

5. **Run database migrations**
   ```bash
   python test_setup.py
   ```

6. **Add sample data**
   ```bash
   python seed_data.py
   python add_sample_products.py
   ```

7. **Start the server**
   ```bash
   python -m uvicorn main:app --host localhost --port 8000 --reload
   ```

### Frontend Setup

1. **Navigate to Flutter project**
   ```bash
   cd ../e_app
   ```

2. **Install dependencies**
   ```bash
   flutter pub get
   ```

3. **Run the app**
   ```bash
   # For web
   flutter run -d chrome
   
   # For Android
   flutter run -d android
   
   # For iOS
   flutter run -d ios
   ```

## 📱 User Roles

### Admin
- Dashboard with analytics
- Product management
- Order management
- User management
- Analytics and reports

### Customer
- Browse products
- Search and filter
- Shopping cart
- Order placement
- Profile management
- Reviews and ratings

### Guest
- Browse products
- Search functionality
- View product details

## 🔧 API Endpoints

### Authentication
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/register` - User registration
- `GET /api/v1/auth/profile` - Get user profile

### Products
- `GET /api/v1/products/` - Get all products
- `GET /api/v1/products/{id}` - Get product by ID
- `GET /api/v1/products/search` - Search products

### Categories
- `GET /api/v1/categories/` - Get all categories
- `GET /api/v1/categories/{id}` - Get category by ID

### Cart
- `GET /api/v1/cart/` - Get cart items
- `POST /api/v1/cart/add` - Add item to cart
- `PUT /api/v1/cart/update/{id}` - Update cart item
- `DELETE /api/v1/cart/remove/{id}` - Remove from cart

### Orders
- `GET /api/v1/orders/` - Get user orders
- `POST /api/v1/orders/create` - Create new order
- `GET /api/v1/orders/{id}` - Get order by ID

### Search
- `GET /api/v1/search/products` - Advanced product search
- `GET /api/v1/search/suggestions` - Search suggestions
- `GET /api/v1/search/filters` - Available filters

### Analytics (Admin only)
- `GET /api/v1/analytics/dashboard` - Dashboard stats
- `GET /api/v1/analytics/sales` - Sales analytics
- `GET /api/v1/analytics/top-products` - Top products

## 🔐 Environment Variables

Create a `.env` file in the backend directory:

```env
DATABASE_URL=mysql+mysqlconnector://username:password@localhost:3306/e-comerce
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## 📊 Database Schema

The application uses the following main tables:
- `users` - User accounts and authentication
- `categories` - Product categories
- `products` - Product information
- `product_variants` - Product variants (size, color, etc.)
- `cart_items` - Shopping cart items
- `orders` - Order information
- `order_items` - Order line items
- `reviews` - Product reviews
- `addresses` - User addresses
- `notifications` - User notifications

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Abdinasir Osman**
- GitHub: [@Abdinasir-Osman](https://github.com/Abdinasir-Osman)

## 🙏 Acknowledgments

- FastAPI documentation and community
- Flutter team and community
- All contributors and testers

## 📞 Support

For support, email support@kabomart.com or create an issue in this repository.
