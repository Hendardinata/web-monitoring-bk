from bson import ObjectId

def to_object_id(val):
    if val is None:
        return None
    if isinstance(val, ObjectId):
        return val
    try:
        return ObjectId(val)
    except Exception:
        return None
