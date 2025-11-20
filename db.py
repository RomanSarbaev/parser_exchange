from datetime import datetime
import sqlite3
import logging
import json

DIR_DB= "db.sqlite"

class Cities():
    def __init__(self, datetime_utc, datetime, **city):
        self.datetime_utc = datetime_utc
        self.datetime = datetime
        # self.city_id = **city['city_id']
        # city_name = self.city_name
        # has_active_packages = self.has_active_packages


def execute(sql_script: str):
    with sqlite3.connect(DIR_DB) as connection:
        cursor = connection.cursor()
        cursor.execute(sql_script)
        result = cursor
    return result


def delete_cities() -> None:
    execute(f"DELETE FROM cities")

def delete_exchanges() -> None:
    execute(f"DELETE FROM exchanges")


def delete_currencies() -> None:
    execute(f"DELETE FROM currencies")


def insert_currencies(currencies: list, timestamp, datetime_msk) -> None:
    with sqlite3.connect(DIR_DB) as connection:
        cursor = connection.cursor()
        for cur in currencies:
            cursor.execute(f"INSERT INTO currencies(id, country, name, timestamp, datetime_msk)\n" 
                           f"SELECT {cur['id']}, '{cur['country']}', '{cur['name']}', {timestamp}, '{datetime_msk}';\n")


def insert_cities(cities: list, timestamp, datetime_msk) -> None:
    with sqlite3.connect(DIR_DB) as connection:
        cursor = connection.cursor()
        for city in cities:
            cursor.execute(f"INSERT INTO cities(city_id, city_name, has_active_packages, timestamp, datetime_msk)\n" 
                           f"SELECT {city['city_id']}, '{city['city_name']}', {city['has_active_packages']}, {timestamp}, '{datetime_msk}';\n")


def insert_exchanges(exchanges: list, timestamp, datetime_msk, city_id, currency_id) -> None:
    with sqlite3.connect(DIR_DB) as connection:
        cursor = connection.cursor()
        for exch in exchanges:
            bank_id = convert_value(exch['id'],'int')
            bank_name = convert_value(exch['name'], 'str')
            phones = convert_value(exch['phones'], 'list')
            premium_type = convert_value(exch['premium_type'], 'str')
            coordinates = convert_value(exch['coordinates'], 'list')
            mark = convert_value(exch['mark'], 'str')
            dt_last_published = convert_value(exch['dt_last_published'], 'str')
            currency = convert_value(exch['rate']['currency'], 'int')
            sell = convert_value(exch['rate']['sell'], 'float')
            buy = convert_value(exch['rate']['buy'], 'float')
            volume_id = convert_value(exch['rate']['volume_id'], 'int')
            volume = convert_value(exch['rate']['volume'], 'float')
            summa = convert_value(exch['rate']['summa'], 'float')
            commiss = convert_value(exch['rate']['commiss'], 'int')
            timestamp = timestamp

            cursor.execute(f"INSERT INTO exchanges(city_id, bank_id, bank_name, phones, premium_type, coordinates, mark, dt_last_published, currency, currency_id, sell, buy, volume_id, volume, summa, commiss, timestamp, datetime_msk)\n"
                           f"SELECT {city_id},"
                           f"{bank_id},\n"
                           f"{bank_name},\n"
                           f"{phones},\n"
                           f"{premium_type},\n"
                           f"{coordinates},\n"
                           f"{mark},\n"
                           f"{dt_last_published},\n"
                           f"{currency},\n"
                           f"{currency_id},\n"
                           f"{sell},\n"
                           f"{buy},\n"
                           f"{volume_id},\n"
                           f"{volume},\n"
                           f"{summa},\n"
                           f"{commiss},\n"
                           f"{timestamp},\n"
                           f"'{datetime_msk}';\n")
        # cursor.execute(f"INSERT INTO exchanges_hist SELECT * FROM exchanges")


def insert_exchange_top() -> None:
    with sqlite3.connect(DIR_DB) as connection:
        cursor = connection.cursor()
        cursor.execute(f"INSERT INTO exchanges_top(datetime, city_id, currency_id, volume_id, buy_1, buy_10, buy_all, sell_1, sell_10, sell_all)\n"
                       f"SELECT datetime_msk,\n"
                       f"city_id,\n"
                       f"currency_id,\n"
                       f"volume_id,\n"
                       f"round(max(buy),2),\n"
                       f"(SELECT round(avg(buy),2) FROM (SELECT buy FROM exchanges t WHERE t.city_id=e.city_id and t.currency_id=e.currency_id and t.volume_id=e.volume_id and buy>0 ORDER BY buy DESC LIMIT 10)),\n"
                       f"round(avg(buy),2),\n"
                       f"round(min(sell),2),\n"
                       f"(SELECT round(avg(sell),2) FROM (SELECT sell FROM exchanges t WHERE t.city_id=e.city_id and t.currency_id=e.currency_id and t.volume_id=e.volume_id and sell>0 ORDER BY sell LIMIT 10)),\n"
                       f"round(avg(sell),2)\n"
                       f"FROM exchanges e \n"
                       f"GROUP BY datetime_msk,\n"
                       f"city_id,\n"
                       f"currency_id,\n"
                       f"volume_id;")


def insert_exch_show() -> None:
    with sqlite3.connect(DIR_DB) as connection:
        cursor = connection.cursor()
        cursor.execute(f"INSERT INTO exch_show(city, currency, description, sell, buy, timestamp)\n"
                       f"SELECT c.city_name,\n"
                       f"case when e.currency_id = 2 then 'EUR'\n"
                       f"when e.currency_id = 3 then 'USD'\n"
                       f"when e.currency_id = 423 then 'CNY' end,\n"
                       f"'до 50 тыс. у.е.',\n"
                       f"(SELECT round(avg(sell),2) FROM (SELECT sell FROM exchanges t WHERE t.city_id=e.city_id and t.currency_id=e.currency_id and sell>0 ORDER BY sell LIMIT 10)),\n"
                       f"(SELECT round(avg(buy),2) FROM (SELECT buy FROM exchanges t WHERE t.city_id=e.city_id and t.currency_id=e.currency_id and buy>0 ORDER BY buy DESC LIMIT 10)),\n"
                       f"(SELECT min(e.timestamp) FROM exchanges t WHERE t.city_id=e.city_id and t.currency_id=e.currency_id)\n"
                       f"FROM exchanges e \n"
                       f"left join cities c on e.city_id = c.city_id\n"
                       f"left join currencies c2 on e.currency_id = c2.id\n"
                       f"GROUP BY c.city_name,\n"
                       f"case when e.currency_id = 2 then 'USD'\n"
                       f"when e.currency_id = 3 then 'EUR'\n"
                       f"when e.currency_id = 423 then 'CNY' end\n")

        cursor.execute(f"INSERT INTO exch_show(city, currency, description, sell, buy, timestamp)\n"
                       f"SELECT c.city_name,\n"
                       f"case when e.currency_id = 2 then 'EUR'\n"
                       f"when e.currency_id = 3 then 'USD'\n"
                       f"when e.currency_id = 423 then 'CNY' end,\n"
                       f"'от 50 тыс. у.е.',\n"
                       f"(SELECT round(avg(sell),2) FROM (SELECT sell FROM exchanges t WHERE t.city_id=e.city_id and t.currency_id=e.currency_id and sell>0 ORDER BY sell LIMIT 10))*0.999,\n"
                       f"(SELECT round(avg(buy),2) FROM (SELECT buy FROM exchanges t WHERE t.city_id=e.city_id and t.currency_id=e.currency_id and buy>0 ORDER BY buy DESC LIMIT 10))*1.001,\n"
                       f"(SELECT min(e.timestamp) FROM exchanges t WHERE t.city_id=e.city_id and t.currency_id=e.currency_id)\n"
                       f"FROM exchanges e \n"
                       f"left join cities c on e.city_id = c.city_id\n"
                       f"left join currencies c2 on e.currency_id = c2.id\n"
                       f"GROUP BY c.city_name,\n"
                       f"case when e.currency_id = 2 then 'USD'\n"
                       f"when e.currency_id = 3 then 'EUR'\n"
                       f"when e.currency_id = 423 then 'CNY' end\n")




def delete_exch_show() -> None:
    with sqlite3.connect(DIR_DB) as connection:
        cursor = connection.cursor()
        cursor.execute(f"delete from exch_show")

def convert_value(value, type: str) -> str:
    try:
        if type == 'str':
            result = "'" + str(value) + "'"
        if type == 'int':
            result = int(value)
        if type == 'float':
            result = float(value)
        if type == 'list':
            result = "'" + ", ".join(str(n) for n in value) + "'"
    except:
        result = "null"
    return result
