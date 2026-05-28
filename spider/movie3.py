import firebase_admin
from firebase_admin import firestore

def search_movie(keyword):
    # 取得 Firestore 客戶端
    db = firestore.client()
    
    # 讀取「電影2A」集合（請確保與 movie2 存檔的名稱一致）
    docs = db.collection("電影").get()
    
    found_movies = []
    # 處理關鍵字：去掉空白並轉小寫
    clean_keyword = keyword.lower().strip()
    
    for doc in docs:
        movie = doc.to_dict()
        title = movie.get("title", "").lower()
        
        # 比對標題是否包含關鍵字
        if clean_keyword in title:
            found_movies.append(movie)
            
    return found_movies