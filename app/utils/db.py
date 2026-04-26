from pymongo import MongoClient

client = None
_db = None

def init_db(app):
    global client, _db

    client = MongoClient(app.config["MONGO_URI"])
    _db = client[app.config["DB_NAME"]]

    print("✅ MongoDB Connected")


def get_db():
    return _db