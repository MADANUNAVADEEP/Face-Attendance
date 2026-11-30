import os
import pandas as pd

# Create dataset folder if not exists
if not os.path.exists("dataset"):
    os.makedirs("dataset")

csv_file = "students.csv"

# Create CSV if not exists
if not os.path.exists(csv_file):
    df = pd.DataFrame(columns=["Roll_No", "Name"])
    df.to_csv(csv_file, index=False)

roll_no = input("Enter Roll Number: ")
name = input("Enter Student Name: ")

student_folder = f"dataset/{roll_no}_{name}"

if not os.path.exists(student_folder):
    os.makedirs(student_folder)

    df = pd.read_csv(csv_file)

    new_student = {
        "Roll_No": roll_no,
        "Name": name
    }

    df = pd.concat([df, pd.DataFrame([new_student])], ignore_index=True)
    df.to_csv(csv_file, index=False)

    print("\nStudent Registered Successfully!")
    print(f"Folder Created: {student_folder}")

else:
    print("\nStudent Already Exists!")
    