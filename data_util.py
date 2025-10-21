import os
from pymongo import MongoClient
from bson import ObjectId
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DB = os.getenv("MONGODB_DB", "sample_mflix")
MONGODB_COLLECTION = os.getenv("MONGODB_COLLECTION", "movies")

class MongoService:
    _client = None

    @classmethod
    def client(cls):
        if cls._client is None:
            cls._client = MongoClient(MONGODB_URI)
        return cls._client

    @classmethod
    def db(cls):
        return cls.client()[MONGODB_DB]

    @classmethod
    def col(cls):
        return cls.db()[MONGODB_COLLECTION]

    # ---------- CRUD ----------
    @classmethod
    def list_movies(cls, q=None, limit=20, skip=0):
        query = {}
        if q:
            query = {"title": {"$regex": q, "$options": "i"}}
        cursor = cls.col().find(query, {
            "title": 1, "year": 1, "genres": 1, "imdb.rating": 1
        }).skip(skip).limit(limit)
        items = []
        for doc in cursor:
            doc["_id"] = str(doc["_id"])
            items.append(doc)
        total = cls.col().count_documents(query)
        return {"items": items, "total": total}

    @classmethod
    def get_movie(cls, oid: str):
        doc = cls.col().find_one({"_id": ObjectId(oid)})
        if not doc: return None
        doc["_id"] = str(doc["_id"])
        return doc

    @classmethod
    def create_movie(cls, data: dict):
        # Chuẩn hoá dữ liệu tối thiểu
        payload = {
            "title": data.get("title"),
            "year": int(data.get("year")) if data.get("year") else None,
            "genres": data.get("genres") or [],
            "imdb": {
                "rating": float(data.get("rating")) if data.get("rating") else None,
                "votes": int(data.get("votes")) if data.get("votes") else None
            }
        }
        result = cls.col().insert_one(payload)
        return str(result.inserted_id)

    @classmethod
    def update_movie(cls, oid: str, data: dict):
        update_doc = {}
        if "title" in data: update_doc["title"] = data["title"]
        if "year" in data:
            update_doc["year"] = int(data["year"]) if data["year"] not in [None, ""] else None
        if "genres" in data:
            update_doc["genres"] = data["genres"]
        imdb_updates = {}
        if "rating" in data:
            imdb_updates["imdb.rating"] = float(data["rating"]) if data["rating"] not in [None, ""] else None
        if "votes" in data:
            imdb_updates["imdb.votes"] = int(data["votes"]) if data["votes"] not in [None, ""] else None

        set_doc = {}
        if update_doc: set_doc.update(update_doc)
        if imdb_updates: set_doc.update(imdb_updates)

        if not set_doc:
            return 0

        res = cls.col().update_one({"_id": ObjectId(oid)}, {"$set": set_doc})
        return res.modified_count

    @classmethod
    def delete_movie(cls, oid: str):
        res = cls.col().delete_one({"_id": ObjectId(oid)})
        return res.deleted_count

    # ---------- Aggregations ----------
    @classmethod
    def agg_top_genres(cls, top=10):
        pipeline = [
            {"$unwind": "$genres"},
            {"$group": {"_id": "$genres", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": top}
        ]
        data = list(cls.col().aggregate(pipeline))
        return [{"genre": d["_id"], "count": d["count"]} for d in data]

    @classmethod
    def agg_avg_rating_by_year(cls, from_year=2000, to_year=2025):
        pipeline = [
            {"$match": {"year": {"$gte": from_year, "$lte": to_year}, "imdb.rating": {"$ne": None}}},
            {"$group": {"_id": "$year", "avg_rating": {"$avg": "$imdb.rating"}, "n": {"$sum": 1}}},
            {"$sort": {"_id": 1}}
        ]
        data = list(cls.col().aggregate(pipeline))
        return [{"year": d["_id"], "avg_rating": round(d["avg_rating"], 2), "n": d["n"]} for d in data]

    @classmethod
    def agg_top_rated_movies(cls, min_votes=1000, limit=10):
        pipeline = [
            {"$match": {"imdb.votes": {"$gte": min_votes}, "imdb.rating": {"$ne": None}}},
            {"$sort": {"imdb.rating": -1}},
            {"$limit": limit},
            {"$project": {"title": 1, "year": 1, "imdb.rating": 1, "_id": 0}}
        ]
        data = list(cls.col().aggregate(pipeline))
        # Normalize field
        return [{"title": d["title"], "year": d.get("year"), "rating": d["imdb"]["rating"]} for d in data]
