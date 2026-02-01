import firebase_admin
from firebase_admin import credentials, firestore

cred = credentials.Certificate("firebase-key.json")
firebase_admin.initialize_app(cred)

db = firestore.client()

db.collection("bins").document("bin_001").update({
    "sub_bins.recycle.count": firestore.Increment(1),
    "sub_bins.recycle.count_updated_at": firestore.SERVER_TIMESTAMP
})

print("✅ count +1 สำเร็จ")
