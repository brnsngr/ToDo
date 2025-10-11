# ToDo App

---

A simple ToDo application built with FastAPI, SQLModel, and JWT authentication.

## Features

- User registration and login (JWT-based)
- Deadline and emergency system
- ToDo CRUD operations

- SQLİTE database

- Cookie-based authentication



## Requirements

- Python 3.13+

- FastAPI

- SQLModle

- passlib[bcrypt]

- pytyon-dotnev

- PyJWT

- uvicorn
- APScheduler
## Installation

1. ### Clone the repository:
   
   ```bash
   git clone https://github.com/brnsngr/todo.git
   cd todo
   ```

2. ### Create a virtual environment:
   
   ```bash
   python -m venv .venv
   source .venv/bin/activate #Linux/Unix
   .venv\Scripts\activate #Windows
   ```

3. ### Install dependencies:
   
   ```bash
   pip install -r requirements.txt
   ```

4. ### Create  .env file in backend directory
   
   ```.env
   SECRET_KEY=super_secret_key
   ALGORITHM=HS256
   DATABASE_URL=sqlite:///./database.db
   ```

5. ### Running the application
   
   ```bash
   uvicorn main:app --reload
   ```

---

## API Endpoints

| Method | Endpoint     | Description                          |
|:------ | ------------ | ------------------------------------ |
| POST   | /register    | Register a new user                  |
| POST   | /login       | Login and get JWT token              |
| GET    | /dashboard   | Get user info(requires cookie token) |
| POST   | /create-todo | Create a new ToDo                    |
| GET    | /todos       | List all Todos of User               |

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.




