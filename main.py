
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import logging
from source import src_rbc


def main():
    logging.basicConfig(level=logging.INFO, filename="parser.log",filemode="w")
    scheduler = AsyncIOScheduler()
    src_rbc.start(scheduler)
    loop = asyncio.get_event_loop()
    loop.run_forever()


if __name__ == '__main__':
    main()


# python3 -m venv venv (запустить из папки проекта) https://pythonchik.ru/okruzhenie-i-pakety/virtualnoe-okruzhenie-python-venv
# https://firstvds.ru/technology/ustanovka-python-39-i-virtualnogo-okruzheniya-venv
# ssh root@31.128.45.103
# xlm7234_GCN
# cd exch
# source venv/bin/activate
# nohup python3 main.py
# pkill -f main.py
