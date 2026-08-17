from flask import Flask, request, render_template_string

app = Flask(__name__)

page = """
<!DOCTYPE html>
<html>
<head>
    <title>Dummy Profile Form</title>
</head>
<body>
    <h2>Enter Your Details</h2>

    <form method="POST">
        <label>Name:</label><br>
        <input type="text" name="name" required><br><br>

        <label>Instagram ID:</label><br>
        <input type="text" name="insta_id" required><br><br>

        <button type="submit">Submit</button>
    </form>

    {% if name %}
        <hr>
        <h3>Submitted Details</h3>
        <p><b>Name:</b> {{ name }}</p>
        <p><b>Instagram ID:</b> {{ insta_id }}</p>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    name = None
    insta_id = None

    if request.method == "POST":
        name = request.form.get("name")
        insta_id = request.form.get("insta_id")

    return render_template_string(page, name=name, insta_id=insta_id)

if __name__ == "__main__":
    app.run(debug=True)