#1.导包

"""
#查看所有数据
show databases;
#创建数据库
create database if not exists  subjects_kg;
#切库
use subjects_kg;
#查看当前库下所有的表
show tables;

"""
import pymysql
import pandas as pd
import sys,os

from config import Config
from logger import logger

# todo 1 定义mysql客户端类
class MySQLClient:

    def __init__(self):
        # 设置日志记录器
        self.logger = logger

        conf = Config()
        try:
            self.conn = pymysql.connect(
                 host=conf.MYSQL_HOST,
                 port=conf.MYSQL_PORT,
                 user=conf.MYSQL_USER,
                 password=conf.MYSQL_PASSWORD,
                 database=conf.MYSQL_DATABASE
                )
            # 创建游标对象
            self.cursor = self.conn.cursor()
            # 记录INFO级别日志:确定数据库连接成功
            self.logger.info("MySQL数据库连接成功")
        except Exception as e:
            self.logger.error(e)
            raise

    def create_table(self):
        # 定义创建表的SQL语句
        create_table_sql = """
                           create table if not exists subjects_kg
                           (
                               id \
                               int \
                               primary \
                               key \
                               auto_increment,
                               subject_name \
                               varchar \
                           ( \
                               20 \
                           ),
                               question varchar \
                           ( \
                               5000 \
                           ),
                               answer varchar \
                           ( \
                               5000 \
                           )
                               ); \
                           """
        # 2.建表
        try:
            self.cursor.execute(create_table_sql)  # 建表
            self.conn.commit()  # 提交
            self.logger.info("创建表成功!")

        except Exception as e:
            self.logger.error(f"创建表失败:{e}")
    def insert_data(self, csv_path):
        try:
            data = pd.read_csv(csv_path)
            for _,row in data.iterrows():
                insert_query = "insert into subjects_kg values (null,%s, %s, %s)"
                self.cursor.execute(insert_query, (row['学科名称'], row['问题'], row['答案']))
                self.conn.commit()  # 提交
                self.logger.info(f"插入数据成功:{row}")
        except Exception as e:
            self.logger.error(f"插入数据失败:{e}")
            self.conn.rollback()
            raise

    def fetch_questions(self):
        try:
            self.cursor.execute("select question from subjects_kg")
            res = self.cursor.fetchall()
            print(f"result:{list(res)}")
            self.logger.info(f"查询问题成功:{list(res)}")
        except Exception as e:
            self.logger.error(f"查询问题失败:{e}")
    # answer 回答
    def fetch_answer(self, question):
        try:
            self.cursor.execute("select answer from subjects_kg where question=%s",(question,))
            res = self.cursor.fetchone()
            print(f"result:{list(res)}")
            self.logger.info(f"查询回答成功:{list(res)}")
            return res[0] if res else None
        except Exception as e:
            self.logger.error(f"查询回答失败:{e}")
            return None

    def close(self):
        try:
            self.conn.close()
            self.logger.info("MySQL数据库连接关闭")
        except Exception as e:
            self.logger.error(f"关闭数据库连接失败:{e}")

if __name__ == '__main__':
    # 1.创建mysql_client对象
    mysql_client = MySQLClient()
    # 2.创建表
    # mysql_client.create_table()
    # 3.插入数据
    # mysql_client.insert_data("./data/JP学科知识问答.csv")
    # 4.查询问题
    mysql_client.fetch_questions()
