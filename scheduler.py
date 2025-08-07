import logging
import requests
from bs4 import BeautifulSoup
from apscheduler.schedulers.blocking import BlockingScheduler

# --- ロギング設定 ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- 定数設定 ---
# ターゲットのURL（Yahoo!路線情報 - 関東エリア）
TARGET_URL = "https://transit.yahoo.co.jp/diainfo/area/4/"
# Webサイトにアクセスする際の身元情報
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# --- メインの処理関数 ---
def check_for_delays():
    """
    Yahoo!路線情報から遅延路線リストを取得し、ログに出力する関数
    """
    logging.info(f"ジョブ開始: 遅延情報の取得")
    
    try:
        response = requests.get(TARGET_URL, headers=HEADERS)
        response.raise_for_status() # エラーがあればここで例外を発生させる
        
        soup = BeautifulSoup(response.text, 'html.parser')
        delay_section = soup.find('div', class_='elmTblLstLine')

        if not delay_section:
            logging.info("遅延情報なし。")
            return

        lines = delay_section.find_all('a')
        delay_line_names = [line.text for line in lines]
        
        if delay_line_names:
            logging.info(f"遅延が見つかりました: {', '.join(delay_line_names)}")
        else:
            # セクションはあるが路線名がなかった場合
            logging.info("遅延情報セクション内に具体的な路線名が見つかりませんでした。")

    except requests.exceptions.RequestException as e:
        logging.error(f"ページの取得中にエラーが発生しました: {e}")
    except Exception as e:
        logging.error(f"予期せぬエラーが発生しました。", exc_info=True)
    finally:
        logging.info("ジョブ完了: 遅延情報の取得")


# --- スケジューラの本体 ---
scheduler = BlockingScheduler(timezone="Asia/Tokyo")

# 10分ごとに check_for_delays を実行するように設定
# (テスト中は 'seconds=10' など短くしてもOK)
scheduler.add_job(check_for_delays, 'interval', seconds=10, id='delay_check_job')

logging.info("自動遅延情報チェックシステムを開始します。(終了するには Ctrl+C を押してください)")
try:
    # 最初に一度だけ即時実行する
    check_for_delays()
    # スケジューラを開始
    scheduler.start()
except (KeyboardInterrupt, SystemExit):
    logging.info("システムを停止しました。")