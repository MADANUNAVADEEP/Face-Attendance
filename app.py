from flask import Flask, render_template, redirect, url_for, request
import pandas as pd
import os

app = Flask(__name__)

@app.route("/")
def dashboard():
    total_students = len(pd.read_csv("students.csv"))

    attendance_folder = "attendance"
    present_students = 0
    records = []

    if os.path.exists(attendance_folder):
        files = [f for f in os.listdir(attendance_folder) if f.endswith(".csv")]

        if files:
            latest_file = sorted(files)[-1]
            df = pd.read_csv(os.path.join(attendance_folder, latest_file))
            present_students = len(df)
            records = df.to_dict(orient="records")

    absent_students = total_students - present_students

    return render_template(
        "dashboard.html",
        total_students=total_students,
        present_students=present_students,
        absent_students=absent_students,
        records=records
    )
@app.route("/profile/<roll_no>")
def profile(roll_no):

    students = pd.read_csv("students.csv")
    student = students[students["Roll_No"].astype(str) == str(roll_no)].iloc[0]

    attendance_folder = "attendance"

    present = 0
    total_classes = 0
    last_attendance = "No Attendance"

    if os.path.exists(attendance_folder):

        files = sorted(
            [f for f in os.listdir(attendance_folder) if f.endswith(".csv")]
        )

        if files:

            latest_file = files[-1]

            df = pd.read_csv(
                os.path.join(attendance_folder, latest_file)
            )

            # Total classes conducted
            total_classes = (
                df[["Date", "Period"]]
                .drop_duplicates()
                .shape[0]
            )

            # Attendance of this student
            student_df = df[
                df["Roll_No"].astype(str) == str(roll_no)
            ]

            present = len(student_df)

            if not student_df.empty:

                last = student_df.iloc[-1]

                last_attendance = (
                    f"{last['Date']} | "
                    f"Period {last['Period']} | "
                    f"{last['Time']}"
                )

    absent = total_classes - present

    if total_classes == 0:
        attendance_percentage = 0
    else:
        attendance_percentage = round(
            (present / total_classes) * 100,
            2
        )

    photo_file = f"photos/{roll_no}.jpg"

    if not os.path.exists(os.path.join("static", photo_file)):
        photo_file = "default.png"

    return render_template(
        "profile.html",
        student=student,
        present=present,
        absent=absent,
        total_classes=total_classes,
        attendance_percentage=attendance_percentage,
        last_attendance=last_attendance,
        photo_file=photo_file
    )
@app.route("/search")
def search():

    search_by = request.args.get("search_by")
    keyword = request.args.get("keyword", "").strip()
    period = request.args.get("period", "").strip()

    total_students = len(pd.read_csv("students.csv"))

    attendance_folder = "attendance"
    records = []
    present_students = 0
    if os.path.exists(attendance_folder):

        files = [f for f in os.listdir(attendance_folder) if f.endswith(".csv")]

        if files:

            latest_file = sorted(files)[-1]

            df = pd.read_csv(   
                os.path.join(attendance_folder, latest_file)
            )

            # -------- Search --------

            if keyword:

                if search_by == "roll_no":

                    df = df[
                        df["Roll_No"].astype(str)
                        .str.contains(keyword, case=False)
                    ]

                elif search_by == "name":

                    df = df[
                        df["Name"]
                        .astype(str)
                        .str.contains(keyword, case=False)
                    ]

                elif search_by == "date":

                    df = df[
                        df["Date"]
                        .astype(str)
                        .str.contains(keyword)
                    ]

            # -------- Period Filter --------

            if period != "":

                df = df[
                    df["Period"].astype(str) == period
                ]

            records = df.to_dict(orient="records")

            present_students = len(df)

    absent_students = total_students - present_students

    return render_template(
        "dashboard.html",
        total_students=total_students,
        present_students=present_students,
        absent_students=absent_students,
        records=records
    )
@app.route("/start_attendance")
def start_attendance():

    period = request.args.get("period", "1")

    time_slots = {
        "1": "09:30-10:25",
        "2": "10:25-11:20",
        "3": "11:20-12:15",
        "4": "01:00-01:55"
    }

    time_slot = time_slots.get(period, "Unknown")

    os.environ["ATTENDANCE_PERIOD"] = period
    os.environ["TIME_SLOT"] = time_slot

    print(f"Selected Period: {period}")
    print(f"Time Slot: {time_slot}")

    os.system("py -3.11 dataset/database/modules/recognize_faces.py")

    return redirect(url_for("dashboard"))   
@app.route("/reset_today")
def reset_today():
    from datetime import datetime

    attendance_folder = "attendance"
    files = [f for f in os.listdir(attendance_folder) if f.endswith(".csv")]

    if files:
        latest_file = sorted(files)[-1]
        file_path = os.path.join(attendance_folder, latest_file)

        df = pd.read_csv(file_path)
        today = datetime.now().strftime("%Y-%m-%d")

        df = df[df["Date"] != today]
        df.to_csv(file_path, index=False)

    return redirect(url_for("dashboard"))


@app.route("/delete_period")
def delete_period():

    from datetime import datetime

    period = request.args.get("delete_period")   # <- IMPORTANT

    print("Selected Period:", period)

    attendance_folder = "attendance"

    files = [f for f in os.listdir(attendance_folder) if f.endswith(".csv")]

    if files:
        latest_file = sorted(files)[-1]
        file_path = os.path.join(attendance_folder, latest_file)

        df = pd.read_csv(file_path)

        print(df.head())

        today = datetime.now().strftime("%Y-%m-%d")

        df = df[
            ~(
                (df["Date"] == today) &
                (df["Period"].astype(str) == str(period))
            )
        ]

        df.to_csv(file_path, index=False)

    return redirect(url_for("dashboard"))
if __name__ == "__main__":
    app.run(debug=True)
    