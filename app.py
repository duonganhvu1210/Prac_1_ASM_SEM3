from flask import Flask, render_template, request, jsonify
from data_util import MongoService
from bson import ObjectId

app = Flask(__name__)

# ---------- PAGES ----------
@app.route("/")
def index():
    # Aggregations for dashboard
    top_genres = MongoService.agg_top_genres(top=10)
    avg_by_year = MongoService.agg_avg_rating_by_year(from_year=2000, to_year=2025)
    top_rated = MongoService.agg_top_rated_movies(min_votes=1000, limit=10)
    return render_template("index.html",
                           top_genres=top_genres,
                           avg_by_year=avg_by_year,
                           top_rated=top_rated)

@app.route("/movies")
def movies_page():
    # Simple list 
    q = request.args.get("q")
    page = int(request.args.get("page", 1))
    limit = 20
    skip = (page - 1) * limit
    res = MongoService.list_movies(q=q, limit=limit, skip=skip)
    return render_template("movies.html", q=q or "", page=page, limit=limit,
                           total=res["total"], items=res["items"])

# ---------- API: CRUD ----------
@app.route("/api/movies", methods=["GET"])
def api_list_movies():
    q = request.args.get("q")
    limit = int(request.args.get("limit", 20))
    skip = int(request.args.get("skip", 0))
    res = MongoService.list_movies(q=q, limit=limit, skip=skip)
    return jsonify(res)

@app.route("/api/movies/<oid>", methods=["GET"])
def api_get_movie(oid):
    movie = MongoService.get_movie(oid)
    if not movie:
        return jsonify({"error": "Not Found"}), 404
    return jsonify(movie)

@app.route("/api/movies", methods=["POST"])
def api_create_movie():
    data = request.get_json(force=True)
    inserted_id = MongoService.create_movie(data)
    return jsonify({"inserted_id": inserted_id}), 201

@app.route("/api/movies/<oid>", methods=["PUT", "PATCH"])
def api_update_movie(oid):
    data = request.get_json(force=True)
    modified = MongoService.update_movie(oid, data)
    if modified == 0:
        return jsonify({"message": "No changes or not found"}), 200
    return jsonify({"modified": modified}), 200

@app.route("/api/movies/<oid>", methods=["DELETE"])
def api_delete_movie(oid):
    deleted = MongoService.delete_movie(oid)
    if deleted == 0:
        return jsonify({"message": "Not found"}), 404
    return jsonify({"deleted": deleted}), 200

# ---------- API: Aggregations ----------
@app.route("/api/agg/top-genres", methods=["GET"])
def api_top_genres():
    top = int(request.args.get("top", 10))
    return jsonify(MongoService.agg_top_genres(top=top))

@app.route("/api/agg/avg-rating-by-year", methods=["GET"])
def api_avg_by_year():
    f = int(request.args.get("from", 2000))
    t = int(request.args.get("to", 2025))
    return jsonify(MongoService.agg_avg_rating_by_year(from_year=f, to_year=t))

@app.route("/api/agg/top-rated", methods=["GET"])
def api_top_rated():
    min_votes = int(request.args.get("min_votes", 1000))
    limit = int(request.args.get("limit", 10))
    return jsonify(MongoService.agg_top_rated_movies(min_votes=min_votes, limit=limit))

if __name__ == "__main__":
    app.run(debug=True)
