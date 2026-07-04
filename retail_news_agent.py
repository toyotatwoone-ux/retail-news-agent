import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import datetime
import os

# --- 設定項目 ---
# 検索したいキーワード
KEYWORDS = ["スーパーマーケット", "ホームセンター", "ドラッグストア", "小売業"]

# メール設定 (環境変数から取得。ローカルでテストする場合は直接文字列を入れてもOKです)
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "your_email@gmail.com") # 送信元のGmailアドレス
APP_PASSWORD = os.environ.get("APP_PASSWORD", "your_app_password")    # Gmailのアプリパスワード
RECEIVER_EMAIL = os.environ.get("RECEIVER_EMAIL", "receiver_email@example.com") # 受信したいアドレス

def fetch_news(keyword):
    """Google News (RSS) からキーワードでニュースを取得する"""
    encoded_keyword = urllib.parse.quote(keyword)
    url = f"https://news.google.com/rss/search?q={encoded_keyword}&hl=ja&gl=JP&ceid=JP:ja"
    
    req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req) as response:
            xml_data = response.read()
        root = ET.fromstring(xml_data)
        
        articles = []
        # 各キーワードにつき最新の5件を取得
        for item in root.findall('./channel/item')[:5]:
            title = item.find('title').text
            link = item.find('link').text
            articles.append({'title': title, 'link': link})
        return articles
    except Exception as e:
        print(f"[{keyword}] のニュース取得中にエラーが発生しました: {e}")
        return []

def create_email_body(all_news):
    """取得したニュースからメールの本文（HTML形式）を作成する"""
    today_str = datetime.datetime.now().strftime("%Y年%m月%d日")
    
    html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: sans-serif; line-height: 1.6; color: #333; }}
            h2 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 5px; }}
            ul {{ padding-left: 20px; }}
            li {{ margin-bottom: 10px; }}
            a {{ color: #2980b9; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
        </style>
    </head>
    <body>
        <h1>📊 本日の小売業界ニュース ({today_str})</h1>
        <p>おはようございます。本日の業界動向をお届けします。</p>
    """
    
    for keyword, articles in all_news.items():
        html += f"<h2>🛒 {keyword}</h2>"
        if not articles:
            html += "<p>新しいニュースはありませんでした。</p>"
        else:
            html += "<ul>"
            for article in articles:
                html += f"<li><a href='{article['link']}'>{article['title']}</a></li>"
            html += "</ul>"
            
    html += """
        <hr>
        <p><small>このメールはAIエージェントによって自動生成・送信されています。</small></p>
    </body>
    </html>
    """
    return html

def send_email(html_body):
    """GmailのSMTPサーバーを使ってメールを送信する"""
    if SENDER_EMAIL == "your_email@gmail.com":
        print("メール設定が行われていないため、送信をスキップし結果をコンソールに表示します。")
        print(html_body)
        return

    msg = MIMEMultipart('alternative')
    msg['Subject'] = f"【朝刊】小売業界ニュース ({datetime.datetime.now().strftime('%m/%d')})"
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECEIVER_EMAIL

    # HTML本文をセット
    part = MIMEText(html_body, 'html')
    msg.attach(part)

    try:
        # GmailのSMTPサーバーに接続
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.send_message(msg)
        server.quit()
        print("✅ メールを正常に送信しました。")
    except Exception as e:
        print(f"❌ メールの送信に失敗しました: {e}")

def main():
    print("ニュースを収集しています...")
    all_news = {}
    for keyword in KEYWORDS:
        articles = fetch_news(keyword)
        all_news[keyword] = articles
    
    print("メールを作成・送信しています...")
    html_body = create_email_body(all_news)
    send_email(html_body)

if __name__ == "__main__":
    main()