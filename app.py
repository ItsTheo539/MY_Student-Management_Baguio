import sys
import os
from flask import Flask, render_template, request, redirect, url_for
import random  # For cache-busting in templates

# Add db folder to system path to import dbhelper
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "db"))
from dbhelper import init_db, getall, getrecord, addrecord, updaterecord, deleterecord

app = Flask(__name__)
TABLE = "students"

# Initialize database
init_db()

@app.context_processor
def inject_random():
    """Add a random number for cache-busting in templates."""
    return dict(random=random.randint(1, 1000000))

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

    # Get uploaded file
    photo = request.files.get("photo")
    image_filename = None
    if photo and photo.filename != "":
        image_filename = photo.filename
        upload_path = os.path.join("static", "image", image_filename)
        photo.save(upload_path)

    # checks if there is an empty fields
    if not idno or not lastname or not firstname or not course or not level:
        return "<script>alert('All fields are required!');window.history.back();</script>"

    # checks duplicate ID when adding a new student
    if action == "ADD":
        if getrecord("students", idno=idno):
            return "<script>alert('This ID already exists!');window.history.back();</script>"
        addrecord(
            "students",
            idno=idno,
            lastname=lastname,
            firstname=firstname,
            course=course,
            level=level,
            image=image_filename if image_filename else ""
        )

    elif action == "UPDATE":
        # Keep previous image if no new file uploaded
        existing = getrecord(TABLE, idno=idno)
        existing_image = existing[0]["image"] if existing else ""
        updaterecord(
            "students",
            idno=idno,
            lastname=lastname,
            firstname=firstname,
            course=course,
            level=level,
            image=image_filename if image_filename else existing_image
        )

    return redirect("/")

@app.route("/delete_student/<idno>")
def delete_student(idno):
    deleterecord(TABLE, idno=idno)
    return redirect("/")

if __name__ == "__main__":
    # Enable debug mode with auto-reload
    app.run(debug=True, use_reloader=True)
