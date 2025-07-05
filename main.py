from fastapi import FastAPI, Request, Query
from pydantic import BaseModel
from pymongo import MongoClient
from dotenv import load_dotenv
import os
from datetime import datetime
from typing import List, Any
import requests

load_dotenv()

# MongoDB setup
client = MongoClient(os.getenv("MONGO_URI"))
db = client[os.getenv("DB_NAME")]
collection = db[os.getenv("COLLECTION_NAME")]
class SensorData(BaseModel):
    device: int = 1
    suhu: float = 0
    kelembapan: float = 0
    ph: float = 0
    nitrogen: int = 0
    kalium: int = 0
    fosfor: int = 0
    konduktivitas: int = 0
collection2 = db["soilsensor2"]

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello from FastAPI"}


@app.get("/get")
async def get_data(
    items: int = Query(10, gt=0),
    page: int = Query(1, gt=0),
    suhu: float = Query(None),
    kelembapan: float = Query(None),
    ph: float = Query(None),
    nitrogen: int = Query(None),
    kalium: int = Query(None),
    fosfor: int = Query(None),
    konduktivitas: int = Query(None)
):
    skip = (page - 1) * items
    query = {}
    if suhu is not None:
        query["suhu"] = suhu
    if kelembapan is not None:
        query["kelembapan"] = kelembapan
    if ph is not None:
        query["ph"] = ph
    if nitrogen is not None:
        query["nitrogen"] = nitrogen
    if kalium is not None:
        query["kalium"] = kalium
    if fosfor is not None:
        query["fosfor"] = fosfor
    if konduktivitas is not None:
        query["konduktivitas"] = konduktivitas

    cursor = collection.find(query).sort("inputed_at", -1).skip(skip).limit(items)
    data = []
    for doc in cursor:
        doc["_id"] = str(doc["_id"])
        data.append(doc)
    total = collection.count_documents(query)
    return {
        "page": page,
        "items": items,
        "total": total,
        "data": data
    }

@app.post("/kirim-data")
async def kirim_data(data: SensorData):
    document = {
        "device": data.device,
        "suhu": data.suhu,
        "kelembapan": data.kelembapan,
        "ph": data.ph,
        "nitrogen": data.nitrogen,
        "kalium": data.kalium,
        "fosfor": data.fosfor,
        "konduktivitas": data.konduktivitas,
        "inputed_at": datetime.now()
    }
    # Pilih collection berdasarkan device
    if data.device == 2:
        result = collection2.insert_one(document)
    else:
        result = collection.insert_one(document)
    return {"status": "OK", "id": str(result.inserted_id)}
