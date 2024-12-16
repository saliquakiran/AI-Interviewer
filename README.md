# AI Interview Platform Backend

A Flask-based backend service that powers an AI-driven interview platform. This system facilitates automated interviews, user management, and AI-powered analytics.
Demo Video: https://www.loom.com/share/fe7175954d924d62be659587a5b3cf27?sid=6c6ec4b7-d65e-4195-894f-db882ca1d56f

## Features

- **Authentication System**
  - User registration and login
  - OAuth integration with Google
  - Password reset functionality
  - JWT-based authentication

- **Interview Management**
  - Create and manage interview sessions
  - Real-time interview interactions using WebSocket
  - AI-powered response analysis
  - Follow-up question generation

- **Product Management**
  - Product creation and management
  - Category organization
  - Product-specific interview customization

- **Invitation System**
  - Generate and manage interview invitations
  - Track participant responses
  - Automated email notifications

- **Analytics**
  - Interview response analysis
  - AI-powered insights

- **AI Integration**
  - Google Gemini Pro integration
  - Real-time response processing
  - Dynamic conversation handling

## Technical Stack

- **Framework**: Flask 3.1.0
- **Database**: SQLAlchemy with Flask-SQLAlchemy
- **Authentication**: Flask-JWT-Extended
- **Real-time Communication**: Flask-SocketIO
- **Documentation**: Swagger/OpenAPI
- **Email Service**: SendGrid
- **AI Models**: Google Gemini Pro

## Project Structure

```
backend/
├── api/                   # Main application package
│   ├── models/            # Database models
│   ├── services/          # Business logic and routes
│   ├── templates/         # HTML templates
│   ├── static/            # Static files
│   └── utils/             # Utility functions
├── migrations/            # Database migrations
├── tests/                 # Test suite
└── config.py              # Configuration settings
```

## Setup and Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables in `.env`:
```env
DATABASE_URI=sqlite:///app.db
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret
SENDGRID_API_KEY=your-sendgrid-key
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GEMINI_API_KEY=your-gemini-api-key
```

3. Initialize the database:
```bash
python reset_db.py
```

4. Run the application:
```bash
python run.py
```

## API Documentation

The API documentation is available at `/docs` endpoint using Swagger UI. Key endpoints include:

- `/auth/*` - Authentication endpoints
- `/interview/*` - Interview management
- `/product/*` - Product management
- `/invitation/*` - Invitation handling
- `/analytics/*` - Analytics and reporting
- `/ai_integration/*` - AI interaction endpoints

## Error Handling

The application implements comprehensive error handling with:
- Custom error classes
- Standardized error responses
- Detailed logging
- Transaction management

## WebSocket Integration

Real-time features are implemented using Flask-SocketIO:
- Connection management
- Error handling
- Event broadcasting
- Client synchronization

## Security Features

- JWT-based authentication
- Password hashing
- CORS protection
- OAuth 2.0 integration
- Rate limiting
- Input validation

## Database Models

- User: Authentication and profile management
- Interview: Interview session management
- Product: Product information storage
- Invitation: Interview invitation tracking
- Conversation: AI interaction history
- Response: Interview response storage

## Testing

To be updated

## Error Codes

Common error codes returned by the API:
- `AUTH_ERROR`: Authentication related errors
- `INVALID_REQUEST`: Invalid input data
- `NOT_FOUND`: Resource not found
- `INTERACTION_ERROR`: AI interaction failures
- `CONFIG_ERROR`: Configuration issues
