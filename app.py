from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

assets = []
debts = []

@app.route("/")
def index():
    total_assets = sum(item['value'] for item in assets)
    total_debts = sum(item['value'] for item in debts)
    net_worth = total_assets - total_debts
    return render_template("index.html", assets=assets, debts=debts, net_worth=net_worth)

@app.route("/add", methods=["POST"])
def add_entry():
    entry_type = request.form["type"]
    name = request.form["name"]
    value = float(request.form["value"])

    entry = {"name": name, "value": value}

    if entry_type == "asset":
        assets.append(entry)
    elif entry_type == "debt":
        debts.append(entry)

    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
