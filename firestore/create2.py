import firebase_admin
from firebase_admin import credentials, firestore

cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred)

db = firestore.client()

doc = {
  "name": "黃婉凌",
  "mail": "huangwanling154@gmail.com",
  "lab": 580
}

doc_ref = db.collection("靜宜資管").document("huangwanling")
doc_ref.set(doc)
