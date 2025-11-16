import sys
import os
from flask import Flask, render_template, request, redirect

# Add db folder to system path to import dbhelper
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "db"))
from dbhelper import init_db, getall, getrecord, addrecord, updaterecord, deleterecord

app = Flask(__name__)
TABLE = "students"

# Initialize database
init_db()

@app.route("/")
def index():
    students = getall(TABLE)
    return render_template("index.html", studentlist=students)

@app.route("/save_student", methods=["POST"])
def save_student():
    idno = request.form.get("idno").strip()
    lastname = request.form.get("lastname").strip()
    firstname = request.form.get("firstname").strip()
    course = request.form.get("course").strip()
    level = request.form.get("level").strip()
    action = request.form.get("action")  # "ADD" or "UPDATE"

    # Check for empty fields
    if not idno or not lastname or not firstname or not course or not level:
        return "<script>alert('All fields are required!');window.history.back();</script>"

    # Only check duplicate ID when adding a new student
    if action == "ADD":
        if getrecord("students", idno=idno):
            return "<script>alert('This ID already exists! Please enter a unique ID.');window.history.back();</script>"
        addrecord("students", idno=idno, lastname=lastname, firstname=firstname, course=course, level=level)

    elif action == "UPDATE":
        updaterecord("students", idno=idno, lastname=lastname, firstname=firstname, course=course, level=level)

    return redirect("/")

@app.route("/delete_student/<idno>")
def delete_student(idno):
    deleterecord(TABLE, idno=idno)
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
