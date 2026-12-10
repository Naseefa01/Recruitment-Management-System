import bcrypt
from main import UserDetails
from database import insert_user

user_name = input("Enter HR username: ")
email = input("Enter HR email: ")
password = input("Enter HR password: ")

user = UserDetails(
    user_name = user_name,
    email = email,
    password= password)

hased_password = bcrypt.hashpw(password.encode("UTF-8"), bcrypt.gensalt()).decode("UTF-8")

result = insert_user(user, hased_password, "HR")

if result:
    print("HR account created successfully")
else:
    print("HR account creation failed")