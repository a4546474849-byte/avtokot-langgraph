# Hello World Web Application

## Description
Simple web application that displays "Hello, World!" on the main page.

## Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Run the application: `python app.py`
3. Visit `http://localhost:3000`

## Testing
Run tests using: `pytest tests/`

## Docker
Build and run with Docker:
```
docker build -t hello-world-app .
docker run -p 3000:3000 hello-world-app
```