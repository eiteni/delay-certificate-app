import requests
from bs4 import BeautifulSoup
import logging

# ロギング設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# ターゲットのURL（Yahoo!路線情報 - 関東エリア）
TARGET_URL = "https://transit.yahoo.co.jp/diainfo/area/4/"

# Webサイトにアクセスする際の身元情報。これを入れないとブロックされることがある。
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def get_delay_lines():
    """
    Yahoo!路線情報から遅延路線リストを取得する関数
    """
    logging.info(f"遅延情報の取得を開始します。ターゲットURL: {TARGET_URL}")
    
    try:
        # requestsを使ってWebページを取得する
        response = requests.get(TARGET_URL, headers=headers)
        # HTTPステータスコードが200（成功）以外の場合はエラーとする
        response.raise_for_status()
        logging.info("ページの取得に成功しました。")

        # BeautifulSoupでHTMLを解析する
        soup = BeautifulSoup(response.text, 'html.parser')

        # 遅延情報が掲載されているセクションを探す（2025年8月時点の構造）
        # <div class="elmTblLstLine"> の中にある情報を探す
        delay_section = soup.find('div', class_='elmTblLstLine')

        if not delay_section:
            logging.info("遅延情報セクションが見つかりませんでした。現在、遅延はないようです。")
            return []

        # 路線名が書かれている <a> タグを全て見つける
        # <dd><a>路線名</a></dd> という構造になっている
        lines = delay_section.find_all('a')
        
        # <a>タグからテキスト（路線名）だけを抜き出してリストにする
        delay_line_names = [line.text for line in lines]
        
        return delay_line_names

    except requests.exceptions.RequestException as e:
        logging.error(f"ページの取得中にエラーが発生しました: {e}")
        return None


if __name__ == "__main__":
    # このファイルが直接実行された時だけ、以下の処理を行う
    delayed_lines = get_delay_lines()

    if delayed_lines is not None:
        if delayed_lines:
            print("\n--- 現在の遅延路線 ---")
            for line in delayed_lines:
                print(line)
            print("----------------------")
        else:
            print("\n現在、関東エリアに遅延情報はありません。")