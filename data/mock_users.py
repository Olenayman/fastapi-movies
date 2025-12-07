import bcrypt

users = [
    {
        "id": 1,
        "username": "john",
        "password_hash": bcrypt.hashpw("password123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    },
    {
        "id": 2,
        "username": "maria",
        "password_hash": bcrypt.hashpw("mypassword".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    }
]

next_id = 3

def get_next_user_id():
    global next_id
    current = next_id
    next_id += 1
    return current