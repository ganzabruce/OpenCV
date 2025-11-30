

print("Were going to create a simple cracking password app")

account ={
    "username": "bakame",
    "password": "password123"
}

wordlist = ["password", "123456", "123456789", "12345678", "12345","password123"]

def crack_password():
    user_username=input("Enter a username to crack it's pass: ")
    if user_username == account["username"]:
        for word in wordlist:
            if word == account["password"]:
                print(f"Password found: {word}")
                return
    print("Password not found.")
    print("Cracking attempt finished.")
def main():
    print("Welcome to the Password Cracker App")
    print("1. Crack Password")
    print("00. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        crack_password()
    elif choice == "00":
        print("Exiting...")
    else:
        print("Invalid choice. Please try again.")

main()