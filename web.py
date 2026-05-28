import requests
from bs4 import BeautifulSoup
import os
import json
import firebase_admin
from firebase_admin import credentials, firestore
from flask import Flask, render_template, request, make_response, jsonify
from datetime import datetime
import random 

from google import genai
from google.genai import types


if os.path.exists('serviceAccountKey.json'):
    # 本地環境：讀取檔案
    cred = credentials.Certificate('serviceAccountKey.json')
else:
    # 雲端環境：從環境變數讀取 JSON 字串
    firebase_config = os.getenv('FIREBASE_CONFIG')
    cred_dict = json.loads(firebase_config)
    cred = credentials.Certificate(cred_dict)

firebase_admin.initialize_app(cred)

app = Flask(__name__)

#client = genai.Client()

client = genai.Client()



def internal_search_movie(keyword):
    db = firestore.client()
    docs = db.collection("電影2A").get()
    found_movies = []
    clean_keyword = keyword.lower().strip()
    
    for doc in docs:
        movie = doc.to_dict()
        title = movie.get("title", "").lower()
        if clean_keyword in title:
            found_movies.append(movie)
    return found_movies

@app.route("/")
def index():
    link = "<h1>歡迎進入黃婉凌的網站首頁</h1>"
    link += "<a href=/mis>課程</a><hr>"
    link += "<a href=/today>今天日期</a><hr>"
    link += "<a href=/about>關於黃婉凌</a><hr>"
    link += "<a href=/welcome?u=婉凌&dep=靜宜資管>GET傳值</a><hr>"
    link += "<a href=/account>POST傳值(帳號密碼)</a><hr>"
    link += "<a href=/math>數學運算</a><hr>"
    link += "<a href=/cup>擲茭</a><hr>"
    link += "<a href=/read>讀取Firestore資料(全列)</a><hr>"
    link += "<a href=/search>🔍 查詢老師研究室</a><hr>"
    link += "<a href=/movie2>🎬 執行電影爬蟲並存檔(movie2)</a><hr>"
    link += "<a href=/movie3>🍿 電影關鍵字查詢(movie3)</a><hr>"
    link += "<a href=/road>十大肇事路口查詢(road)</a><hr>"
    link += "<a href=/weather>🌤️ 縣市天氣查詢(weather)</a><hr>"
    link += "<a href=/rate>本週新片進DB</a><hr>"
    link += "<a href=/demo>聊天機器人</a><hr>"
    link += "<a href=/message>聊天機器人Messenger</a><hr>"
    return link


@app.route("/message")
def message():
    return render_template("message.html")


@app.route("/movie2")
def movie_save():
    url = "http://www.atmovies.com.tw/movie/next/"
    try:
        Data = requests.get(url)
        Data.encoding = "utf-8"
        sp = BeautifulSoup(Data.text, "html.parser")
        update_tag = sp.find("div", class_="smaller09")
        updateDate = update_tag.text.replace("更新時間:", "").strip() if update_tag else "未知時間"

        result = sp.select(".filmListAllX li")
        db = firestore.client()

        for item in result:
            try:
                img_tag = item.find("img")
                picture = img_tag.get("src").replace(" ", "") if img_tag else ""
                title_tag = item.find("div", class_="filmtitle").find("a")
                title = title_tag.text.strip()
                href = title_tag.get("href")
                movie_id = href.replace("/", "").replace("movie", "")
                hyperlink = "http://www.atmovies.com.tw" + href
                
                show = item.find("div", class_="runtime").text.replace("上映日期：", "")
                showDate = show[0:10].strip()
                showLength = show.replace("片長：", "").replace("分", "")[13:].strip() if "片長" in show else "尚無資訊"

                doc = {
                    "title": title, "picture": picture, "hyperlink": hyperlink,
                    "showDate": showDate, "showLength": showLength, "lastUpdate": updateDate
                }
                db.collection("電影").document(movie_id).set(doc)
            except: continue
        return f"🎬 movie2 執行成功！資料已存入『電影2A』集合。<br><a href='/'>回首頁</a>"
    except Exception as e:
        return f"❌ 執行失敗：{str(e)}"

@app.route("/movie3", methods=["GET", "POST"])
def movie_search_page():
    if request.method == "POST":
        keyword = request.form.get("movie_keyword")
        results = internal_search_movie(keyword)
        
        result_html = f"<h2>🔍 關鍵字『{keyword}』的查詢結果：</h2>"
        if results:
            for movie in results:
                result_html += f"""
                    <div style='border:1px solid #ddd; padding:15px; margin-bottom:10px; border-radius:8px;'>
                        <img src='{movie.get("picture")}' width='120' style='float:left; margin-right:15px;'>
                        <p><b>片名：</b>{movie.get("title")}</p>
                        <p><b>上映日期：</b>{movie.get("showDate")}</p>
                        <p><b>片長：</b>{movie.get("showLength")} 分鐘</p>
                        <a href='{movie.get("hyperlink")}' target='_blank'>查看詳情</a>
                        <div style='clear:both;'></div>
                    </div>
                """
        else:
            result_html += "<p style='color:red;'>找不到相關電影資訊，請確認是否已先點過 movie2 存檔。</p>"
        return result_html + "<br><a href='/movie3'>重新查詢</a> | <a href='/'>回首頁</a>"

    return """
        <h1>🍿 電影關鍵字查詢 (movie3)</h1>
        <form method="POST">
            <input type="text" name="movie_keyword" placeholder="輸入關鍵字，如：名偵探" required>
            <button type="submit">查詢</button>
        </form><br><a href='/'>回首頁</a>
    """

@app.route("/mis")
def course(): return "<h1>資訊管理導論</h1><a href=/>回到網站首頁</a>"

@app.route("/today")
def today():
    date_str = datetime.now().strftime("%Y年%m月%d日")
    return render_template("today.html", datetime = date_str)

@app.route("/about")
def about(): return render_template("about.html") 

@app.route("/welcome", methods=["GET"])
def welcome():
    x, y = request.values.get("u"), request.values.get("dep")
    return render_template("welcome.html", name = x, dep = y)

@app.route("/account", methods=["GET", "POST"])
def account():
    if request.method == "POST":
        user, pwd = request.form["user"], request.form["pwd"]
        return f"帳號：{user}; 密碼：{pwd} <br><a href='/'>回首頁</a>"
    return render_template("account.html")

@app.route("/math", methods=["GET", "POST"])
def math():
    if request.method == "POST":
        try:
            x, y = float(request.form.get("x")), float(request.form.get("y"))
            opt = request.form.get("opt")
            if opt == "+": res = x + y
            elif opt == "-": res = x - y
            elif opt == "*": res = x * y
            elif opt == "/": res = x / y if y != 0 else "除數不能為0"
            return render_template("math_result.html", x=x, y=y, opt=opt, res=res)
        except: return "請輸入正確數字！<a href='/math'>返回</a>"
    return render_template("math.html")

@app.route('/cup', methods=["GET"])
def cup():
    action = request.values.get("action")
    result = None
    if action == 'toss':
        x1, x2 = random.randint(0, 1), random.randint(0, 1)
        msg = "聖筊" if x1 != x2 else ("笑筊" if x1 == 0 else "陰筊")
        result = {"cup1": f"/static/{x1}.jpg", "cup2": f"/static/{x2}.jpg", "message": msg}
    return render_template('cup.html', result=result)

@app.route("/search", methods=["GET", "POST"])
def search():
    if request.method == "POST":
        keyword = request.form["teacher_name"]
        db = firestore.client()
        docs = db.collection("靜宜資管").get()
        res = f"<h2>查詢：{keyword}</h2>"
        found = False
        for doc in docs:
            u = doc.to_dict()
            if keyword in u["name"]:
                res += f"<p><b>{u['name']}</b> 老師研究室：<b>{u['lab']}</b></p>"; found = True
        if not found: res += "<p>找不到老師</p>"
        return res + "<br><a href='/search'>重新查詢</a> | <a href='/'>回首頁</a>"
    return render_template("search.html")

@app.route("/read")
def read():
    db = firestore.client()
    Temp = "<h3>目前資料庫前四筆資料：</h3>"
    docs = db.collection("靜宜資管").order_by("lab", direction=firestore.Query.DESCENDING).limit(4).get()
    for doc in docs:
        Temp += str(doc.to_dict()) + "<br>"
    return Temp + "<br><a href='/'>回首頁</a>"

@app.route("/road")
def road():
    R = ""
    url = "https://newdatacenter.taichung.gov.tw/api/v1/no-auth/resource.download?rid=a1b899c0-511f-4e3d-b22b-814982a97e41"
    Data = requests.get(url)

    JsonData = json.loads(Data.text)
    for item in JsonData:
        R += item["路口名稱"] + ",總共發生" + item["總件數"] + "件事故<br>"

    return R

@app.route("/weather", methods=["GET", "POST"])
def weather():
    R = ""
    if request.method == "POST":
        city = request.form.get("city")
        url = "https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-C0032-001?Authorization=rdec-key-123-45678-011121314"
        
        try:
            Data = requests.get(url)
            Data_json = json.loads(Data.text)
            locations = Data_json["records"]["location"]
            
            city_query = city.replace("台", "臺")
            for loc in locations:
                if city_query in loc["locationName"]:
                    elements = loc["weatherElement"]
                    desc = elements[0]["time"][0]["parameter"]["parameterName"]
                    rain = elements[1]["time"][0]["parameter"]["parameterName"]
                    R += f"{loc['locationName']}預報：{desc}，降雨機率：{rain}%<br>"
                    
            if not R:
                R = "找不到該縣市的預報資料。<br>"
        except Exception as e:
            R = f"發生錯誤：{e}<br>"

    return f"""
        <h1>🌤️ 縣市天氣查詢</h1>
        <form method="POST">
            <input type="text" name="city" placeholder="輸入縣市，例如：臺中市" required>
            <button type="submit">查詢</button>
        </form>
        <br>{R}
        <br><a href='/'>回首頁</a>
    """

@app.route("/rate")
def rate():
    #本週新片
    url = "https://www.atmovies.com.tw/movie/new/"
    Data = requests.get(url)
    Data.encoding = "utf-8"
    sp = BeautifulSoup(Data.text, "html.parser")
    lastUpdate = sp.find(class_="smaller09").text[5:]
    print(lastUpdate)
    print()

    result=sp.select(".filmList")

    for x in result:
        title = x.find("a").text
        introduce = x.find("p").text

        movie_id = x.find("a").get("href").replace("/", "").replace("movie", "")
        hyperlink = "http://www.atmovies.com.tw/movie/" + movie_id
        picture = "https://www.atmovies.com.tw/photo101/" + movie_id + "/pm_" + movie_id + ".jpg"

        r = x.find(class_="runtime").find("img")
        rate = ""
        if r != None:
            rr = r.get("src").replace("/images/cer_", "").replace(".gif", "")
            if rr == "G":
                rate = "普遍級"
            elif rr == "P":
                rate = "保護級"
            elif rr == "F2":
                rate = "輔12級"
            elif rr == "F5":
                rate = "輔15級"
            else:
                rate = "限制級"

        t = x.find(class_="runtime").text

        t1 = t.find("片長")
        t2 = t.find("分")
        showLength = t[t1+3:t2]

        t1 = t.find("上映日期")
        t2 = t.find("上映廳數")
        showDate = t[t1+5:t2-8]

        doc = {
            "title": title,
            "introduce": introduce,
            "picture": picture,
            "hyperlink": hyperlink,
            "showDate": showDate,
            "showLength": int(showLength),
            "rate": rate,
            "lastUpdate": lastUpdate
        }

        db = firestore.client()
        doc_ref = db.collection("本週新片含分級").document(movie_id)
        doc_ref.set(doc)
    return "本週新片已爬蟲及存檔完畢，網站最近更新日期為：" + lastUpdate

@app.route("/webhook", methods=["POST"])
def webhook():
    # build a request object
    req = request.get_json(force=True)
    # fetch queryResult from json
    action =  req["queryResult"]["action"]
    #msg =  req["queryResult"]["queryText"]
    #info = "我是黃婉凌設計的電影聊天機器人, 動作：" + action + "； 查詢內容：" + msg
    if (action == "rateChoice"):
        rate =  req["queryResult"]["parameters"]["rate"]
        info = "我是黃婉凌設計的電影聊天機器人,您選擇的電影分級是：" + rate + "，相關電影：\n"

        db = firestore.client()
        collection_ref = db.collection("本週新片含分級")
        docs = collection_ref.get()
        result = ""
        for doc in docs:
            dict = doc.to_dict()
            if rate in dict["rate"]:
                result += "片名：" + dict["title"] + ";\n"
                result += "連結：" + dict["hyperlink"] + "\n\n"

        info += result


    elif (action == "input.unknown"):

        instruction_text = (
            "你是一個熱心且知識豐富的專業智慧助理。"
            "對於使用者的提問，請回覆重點的關鍵字，不要重述問題。"         
        )


        ai_config = types.GenerateContentConfig(
            max_output_tokens=500, 
            system_instruction=instruction_text
        )

        response = client.models.generate_content(
            model='gemini-3.1-flash-lite', 
            contents=req["queryResult"]["queryText"],
            config=ai_config,
        )

        if response.text:
            info = response.text
        else:
            info = "抱歉，我現在無法生成回應，請稍後再試。"

    return make_response(jsonify({"fulfillmentText": info}))


@app.route("/AI")
def AI():
    # 每次使用者拜訪該路徑時，直接使用全域的 client 呼叫模型
    response = client.models.generate_content(
        model='gemini-3.5-flash',
        contents='我想查詢靜宜大學資管系的評價？',
    )
    
    return response.text


@app.route('/ask', methods=['GET', 'POST']) 
def ask():
    if request.method == "POST":
        user_prompt = request.form.get('prompt', '')
        if not user_prompt:
            return "請輸入內容", 400
        try:
            response = client.models.generate_content(
                model='gemini-3.5-flash',
                contents=user_prompt,
            )
            return response.text
        except Exception as e:
            return f"發生錯誤: {str(e)}", 500

    else:    
        return render_template("ask.html")


@app.route("/webdemo")
def webdemo():
    return render_template("webdemo.html")


@app.route("/demo")
def demo():
    return render_template("demo.html")

if __name__ == "__main__":
    app.run(debug=True)

