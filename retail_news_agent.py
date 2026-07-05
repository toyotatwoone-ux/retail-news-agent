import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import datetime
import os

# --- 設定項目 ---
# 検索したい業界（画面表示用）と、検索エンジンに渡すキーワード
# 経営状況（決算・業績）や新しい取り組み（戦略・新規事業など）に絞り込んでいます。
SEARCH_TARGETS = {
    "スーパーマーケット": "スーパーマーケット (決算 OR 業績 OR 戦略 OR 新規事業 OR 実証実験 OR 買収)",
    "ホームセンター": "ホームセンター (決算 OR 業績 OR 戦略 OR 新規事業 OR 実証実験 OR 買収)",
    "ドラッグストア": "ドラッグストア (決算 OR 業績 OR 戦略 OR 新規事業 OR 実証実験 OR 買収)",
    "小売業全般": "小売業 (DX OR 提携 OR 買収 OR 新事業 OR 経営)"
}

# メール設定 (環境変数から取得)
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "your_email@gmail.com") 
APP_PASSWORD = os.environ.get("APP_PASSWORD", "your_app_password")    
RECEIVER_EMAIL = os.environ.get("RECEIVER_EMAIL", "receiver_email@example.com") 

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
        print(f"ニュース取得中にエラーが発生しました: {e}")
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
        <h1>📊 本日の小売業界ビジネス動向 ({today_str})</h1>
        <p>おはようございます。各社の経営状況および新しい取り組みのニュースをお届けします。</p>
    """
    
    for display_name, articles in all_news.items():
        html += f"<h2>🛒 {display_name}</h2>"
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
    # メールのタイトルもビジネス向けに変更
    msg['Subject'] = f"【朝刊】小売業界ビジネス動向 ({datetime.datetime.now().strftime('%m/%d')})"
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECEIVER_EMAIL

    part = MIMEText(html_body, 'html')
    msg.attach(part)

    try:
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
    for display_name, search_query in SEARCH_TARGETS.items():
        articles = fetch_news(search_query)
        all_news[display_name] = articles
    
    print("メールを作成・送信しています...")
    html_body = create_email_body(all_news)
    send_email(html_body)

if __name__ == "__main__":
    main()
