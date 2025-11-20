import asyncio
from datetime import datetime
import aiohttp
import json
import db
import pytz
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import logging

# https://www.youtube.com/watch?v=87A1Rq0CGtE

CURRENCIES = [2, 3, 423]  # [3, 2, 423]
DIAPASON = 'all'  # [1, 2, 3]
HEADERS = {
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "Accept-Encoding": "gzip, deflate, br, zstd",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 YaBrowser/24.6.0.0 Safari/537.36"
}
DOCTYPE = 'lxml'
INTERVAL_UPDATE_DATA = 5  # минуты
URL_CITIES = 'https://cash.rbc.ru/cash/json/cash_cities/'
URL_CURRENCIES = 'https://cash.rbc.ru/cash/json/cash_currencies/'


class DateTime():
    def __init__(self):
        self.dttm = datetime.now().replace(microsecond=0)
        self.timestamp = datetime.timestamp(self.dttm)


async def get_exchanges(currency, city):
    dttm_start = DateTime()
    logging.info(f"TABLE: exchanges (currency={currency}, city={city}). START: {dttm_start.dttm}.")

    url_exchange = f'https://cash.rbc.ru/cash/json/cash_rates_with_volumes/?currency={currency}&city={city}'
    async with aiohttp.ClientSession(trust_env=True) as session:
        async with session.get(url=url_exchange, headers=HEADERS) as response:
            text = await response.text()
    exchanges = json.loads(text)
    exchanges = exchanges['banks']
    db.insert_exchanges(exchanges, dttm_start.timestamp, dttm_start.dttm, city, currency)

    dttm_end = DateTime()
    logging.info(
        f"TABLE: exchanges (currency={currency}, city={city}). FINISH: {dttm_end.dttm}, DURATION: {dttm_end.timestamp - dttm_start.timestamp}")


async def get_currencies():
    dttm_start = DateTime()
    logging.info(f"TABLE: currencies (START: {dttm_start.dttm}.")

    async with aiohttp.ClientSession(trust_env=True) as session:
        async with session.get(url=URL_CURRENCIES, headers=HEADERS) as response:
            text = await response.text()
    currencies = json.loads(text)
    db.delete_currencies()
    db.insert_currencies(currencies, dttm_start.timestamp, dttm_start.dttm)
    dttm_end = DateTime()
    logging.info(f"TABLE: currencies FINISH: {dttm_end.dttm}, DURATION: {dttm_end.timestamp - dttm_start.timestamp}")


async def get_cities():
    dttm_start = DateTime()
    logging.info(f"TABLE: cities. START: {dttm_start.dttm}.")

    async with aiohttp.ClientSession(trust_env=True) as session:
        async with session.get(url=URL_CITIES, headers=HEADERS) as response:
            text = await response.text()

    cities = json.loads(text)
    cities = cities['data']

    db.delete_cities()
    db.delete_exchanges()
    db.insert_cities(cities, dttm_start.timestamp, dttm_start.dttm)

    dttm_end = DateTime()
    logging.info(f"TABLE: cities. FINISH: {dttm_start.dttm}. DURATION: {dttm_end.timestamp - dttm_start.timestamp}.")

    tasks = []

    tasks.append(asyncio.create_task(get_currencies()))

    for city in cities:
        if city['has_active_packages'] == True:
            for cur in CURRENCIES:
                tasks.append(asyncio.create_task(get_exchanges(cur, city['city_id'])))
    for task in tasks:
        await task

    db.insert_exchange_top()
    db.delete_exch_show()
    db.insert_exch_show()

def start(scheduler: AsyncIOScheduler):
    datetime_now = datetime.now()
    datetime_start = datetime_now.replace(minute=datetime_now.minute - datetime_now.minute % 5, second=0, microsecond=0)
    scheduler.add_job(get_cities, trigger='interval', minutes=INTERVAL_UPDATE_DATA, start_date=datetime_start)
    scheduler.start()


if __name__ == '__main__':
    start()
