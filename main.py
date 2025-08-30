from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Boolean
import random

app = Flask(__name__)

# CREATE DB
class Base(DeclarativeBase):
    pass
# Connect to Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cafes.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)


# Cafe TABLE Configuration
class Cafe(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    map_url: Mapped[str] = mapped_column(String(500), nullable=False)
    img_url: Mapped[str] = mapped_column(String(500), nullable=False)
    location: Mapped[str] = mapped_column(String(250), nullable=False)
    seats: Mapped[str] = mapped_column(String(250), nullable=False)
    has_toilet: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_wifi: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_sockets: Mapped[bool] = mapped_column(Boolean, nullable=False)
    can_take_calls: Mapped[bool] = mapped_column(Boolean, nullable=False)
    coffee_price: Mapped[str] = mapped_column(String(250), nullable=True)


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")


# HTTP GET - Read Record
@app.route("/random")
def random_cafe():
    cafes = Cafe.query.all()  # query all cafes from DB
    cafes_list = []
    for cafe in cafes:
        cafes_list.append({
        "id": cafe.id,
        "name": cafe.name,
        "map_url": cafe.map_url,
        "img_url": cafe.img_url,
        "location": cafe.location,
        "seats": cafe.seats,
        "has_toilet": cafe.has_toilet,
        "has_wifi": cafe.has_wifi,
        "has_sockets": cafe.has_sockets,
        "can_take_calls": cafe.can_take_calls,
        "coffee_price": cafe.coffee_price})
    random_cafe = random.choice(cafes_list)
    return jsonify(random_cafe)
@app.route("/all")
def all_cafes():
    cafes = Cafe.query.all()  # query all cafes from DB
    cafes_list = []
    for cafe in cafes:
        cafes_list.append({
        "id": cafe.id,
        "name": cafe.name,
        "map_url": cafe.map_url,
        "img_url": cafe.img_url,
        "location": cafe.location,
        "seats": cafe.seats,
        "has_toilet": cafe.has_toilet,
        "has_wifi": cafe.has_wifi,
        "has_sockets": cafe.has_sockets,
        "can_take_calls": cafe.can_take_calls,
        "coffee_price": cafe.coffee_price})
    return jsonify(cafes_list)

@app.route("/search")
def search_cafe():
    place = request.args.get("loc")   # e.g. /search?loc=London
    cafes = Cafe.query.filter_by(location=place).all()
    if cafes:
        cafes_list = []
        for cafe in cafes:
            cafes_list.append({
                "id": cafe.id,
                "name": cafe.name,
                "map_url": cafe.map_url,
                "img_url": cafe.img_url,
                "location": cafe.location,
                "seats": cafe.seats,
                "has_toilet": cafe.has_toilet,
                "has_wifi": cafe.has_wifi,
                "has_sockets": cafe.has_sockets,
                "can_take_calls": cafe.can_take_calls,
                "coffee_price": cafe.coffee_price
            })
        return jsonify(cafes_list)
    else:
        return jsonify(error={"Not Found": "Sorry, no cafe at that location."})

    
# HTTP POST - Create Record
@app.route("/add", methods=["POST"])
def add_cafe():
    name = request.form.get("name")
    map_url = request.form.get("map_url")
    img_url = request.form.get("img_url")
    location = request.form.get("location") or request.form.get("loc")
    seats = request.form.get("seats")

    has_toilet = bool(int(request.form.get("has_toilet", 0)))
    has_wifi = bool(int(request.form.get("has_wifi", 0)))
    has_sockets = bool(int(request.form.get("has_sockets", 0)))
    can_take_calls = bool(int(request.form.get("can_take_calls", 0)))
    coffee_price = request.form.get("coffee_price")

    new_cafe = Cafe(
        name=name,
        map_url=map_url,
        img_url=img_url,
        location=location,
        seats=seats,
        has_toilet=has_toilet,
        has_wifi=has_wifi,
        has_sockets=has_sockets,
        can_take_calls=can_take_calls,
        coffee_price=coffee_price
    )
    db.session.add(new_cafe)
    db.session.commit()
    return jsonify(response={"success": "Successfully added the new cafe."})



# HTTP PUT/PATCH - Update Record
@app.route("/update-price/<int:cafe_id>", methods=["PATCH"])
def update_price(cafe_id):
    try:
        new_price = request.args.get("price")
        cafe = db.session.get(Cafe, cafe_id)  # works in SQLAlchemy 2.0+
        
        if cafe:
            cafe.coffee_price = new_price
            db.session.commit()
            return jsonify(response={"success": f"Successfully updated price for cafe id {cafe_id}."})
        else:
            return jsonify(error={"Not Found": f"Cafe with id {cafe_id} not found."}), 404
    except Exception as e:
        return jsonify(error={"failure": f"Something went wrong: {str(e)}"}), 500

# HTTP DELETE - Delete Record
@app.route("/report-closed/<int:cafe_id>", methods=["DELETE"])
def delete_cafe(cafe_id):
    try:
        api_key = request.args.get("api_key")
        if api_key != "TopSecretAPIKey":
            return jsonify(error={"Nice Try": "Wrong API Key"}), 403

        cafe = db.session.get(Cafe, cafe_id)
        if cafe:
            db.session.delete(cafe)
            db.session.commit()
            return jsonify(response={"success": f"Successfully deleted Cafe with id {cafe_id}."}), 200
        else:
            return jsonify(error={"Not Found": f"Cafe with id {cafe_id} not found."}), 404
    except Exception as e:
        return jsonify(error={"failure": f"Something went wrong: {str(e)}"}), 500


if __name__ == '__main__':
    app.run(debug=True)
