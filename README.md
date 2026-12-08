
# URL Shortener

A URL Shortener REST API built using Django REST Framework and PostgreSQL.

## Tech Stack

- Python
- Django
- Django REST Framework
- PostgreSQL

## Current Features

- Generate unique short codes
- Create short URLs through a REST API

## Planned Features

- URL redirection
- Custom aliases
- URL expiration
- User authentication
- Click analytics
- Redis caching

## Setup

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Configure PostgreSQL database settings.
5. Run migrations:

   ```bash
   python manage.py migrate
   ```

6. Start the server:

   ```bash
   python manage.py runserver
   ```
