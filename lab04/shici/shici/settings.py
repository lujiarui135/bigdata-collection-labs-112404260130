# Scrapy settings for shici project
#
# 本文件同时被 Scrapy 和 Notebook（runpy.run_path）读取，
# 因此数据库连接参数只在这里维护一份。

BOT_NAME = "shici"

SPIDER_MODULES = ["shici.spiders"]
NEWSPIDER_MODULE = "shici.spiders"

# 前三个阶段不连接 MySQL，避免数据库问题影响页面分析。
# 本次练习站沿用教材设置，仅用于课堂指定站点。
ROBOTSTXT_OBEY = False
LOG_LEVEL = "INFO"
FEED_EXPORT_ENCODING = "utf-8"

# 第四阶段：课程 Docker 网络中的 MySQL 服务名、教学账号和库名。
MYSQL_DB_HOST = "mysql"
MYSQL_DB_PORT = 3306
MYSQL_DB_USER = "student"
MYSQL_DB_PASSWORD = "123456"
MYSQL_DB_NAME = "smartpark_lab"

# 第四阶段启用入库管道（前三个阶段这里是 ITEM_PIPELINES = {}）。
# 300 是管道执行顺序，不是采集数量；整个文件只保留这一份定义。
ITEM_PIPELINES = {
    "shici.pipelines.MySQLPipeline": 300,
}
