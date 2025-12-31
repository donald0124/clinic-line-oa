import os
from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, FlexSendMessage

app = Flask(__name__)

# 從環境變數取得憑證 (等等會在 Zeabur 設定)
line_bot_api = LineBotApi(os.environ.get('CHANNEL_ACCESS_TOKEN'))
handler = WebhookHandler(os.environ.get('CHANNEL_SECRET'))

# --- 定義 Flex Message 資料 (Python Dictionary 格式) ---
clinic_flex_json = {
  "type": "bubble",
  "size": "mega",
  "header": {
    "type": "box",
    "layout": "vertical",
    "contents": [
      {"type": "text", "text": "🏥 謝明福復健科診所", "weight": "bold", "color": "#ffffff", "size": "xxl"},
      {"type": "text", "text": "聯絡資訊與交通指南", "color": "#ffffff", "size": "md", "margin": "sm"}
    ],
    "backgroundColor": "#00BFB3",
    "paddingAll": "25px"
  },
  "body": {
    "type": "box",
    "layout": "vertical",
    "contents": [
      {
        "type": "box",
        "layout": "vertical",
        "spacing": "md",
        "contents": [
          {
            "type": "box",
            "layout": "baseline",
            "spacing": "sm",
            "contents": [
              {"type": "text", "text": "☎️", "size": "lg", "flex": 0},
              {"type": "text", "text": "(02) 2671-8910", "weight": "bold", "size": "xl", "color": "#333333", "flex": 1, "action": {"type": "uri", "label": "撥打電話", "uri": "tel:0226718910"}}
            ]
          },
          {
            "type": "box",
            "layout": "baseline",
            "spacing": "sm",
            "contents": [
              {"type": "text", "text": "📍", "size": "lg", "flex": 0},
              {"type": "text", "text": "新北市三峽區中華路22號2樓", "weight": "bold", "size": "lg", "wrap": True, "color": "#333333", "flex": 1}
            ]
          }
        ]
      },
      {"type": "separator", "margin": "xl"},
      {
        "type": "box",
        "layout": "vertical",
        "margin": "xl",
        "spacing": "sm",
        "contents": [
          {"type": "text", "text": "位置與周邊", "weight": "bold", "size": "lg", "color": "#00BFB3"},
          {
            "type": "box",
            "layout": "vertical",
            "spacing": "sm",
            "margin": "md",
            "contents": [
              {"type": "text", "text": "🛗 附設電梯 (可搭至2樓)", "size": "md", "color": "#555555"},
              {"type": "text", "text": "🅿️ 附近有收費停車場", "size": "md", "color": "#555555"},
              {"type": "text", "text": "🏢 位在龍門社區大樓", "size": "md", "color": "#555555"},
              {"type": "text", "text": "👉 三峽黃昏市場附近、小北百貨隔壁", "size": "md", "color": "#555555", "wrap": True, "margin": "sm"}
            ]
          }
        ]
      },
      {"type": "separator", "margin": "xl"},
      {
        "type": "box",
        "layout": "vertical",
        "margin": "xl",
        "spacing": "md",
        "contents": [
          {"type": "text", "text": "🚌 行經公車與轉乘", "weight": "bold", "size": "lg", "color": "#00BFB3"},
          {
            "type": "box",
            "layout": "vertical",
            "margin": "md",
            "contents": [
              {"type": "text", "text": "▪️ 910：「中華路」站", "weight": "bold", "size": "lg"},
              {"type": "text", "text": "(可經🚇捷運新埔、板橋、府中站轉乘)", "size": "md", "color": "#777777", "wrap": True, "margin": "sm"}
            ]
          },
          {
            "type": "box",
            "layout": "vertical",
            "margin": "lg",
            "contents": [
              {"type": "text", "text": "▪️ 705、706：「礁溪里」站", "weight": "bold", "size": "lg"},
              {"type": "text", "text": "(可經🚇捷運頂埔站轉乘)", "size": "md", "color": "#777777", "wrap": True, "margin": "sm"}
            ]
          }
        ]
      }
    ]
  },
  "footer": {
    "type": "box",
    "layout": "vertical",
    "spacing": "sm",
    "contents": [
      {"type": "button", "style": "primary", "height": "sm", "action": {"type": "uri", "label": "📞 撥打電話", "uri": "tel:0226718910"}, "color": "#00BFB3"},
      {"type": "button", "style": "secondary", "height": "sm", "action": {"type": "uri", "label": "🗺️ 開啟 Google 地圖導航", "uri": "https://www.google.com/maps/search/?api=1&query=新北市三峽區中華路22號2樓"}, "margin": "md"}
    ],
    "paddingAll": "20px"
  }
}

# --- Webhook 路由 ---
@app.route("/callback", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return 'OK'

# --- 訊息處理邏輯 ---
@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    msg = event.message.text.strip()
    
    if msg == "診所資訊":
        flex_message = FlexSendMessage(
            alt_text='🏥 謝明福復健科診所-聯絡資訊與交通指南',
            contents=clinic_flex_json
        )
        line_bot_api.reply_message(event.reply_token, flex_message)
    else:
        # 可選：回應其他訊息
        pass

if __name__ == "__main__":
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)