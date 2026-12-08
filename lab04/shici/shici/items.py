import scrapy


class ShiciItem(scrapy.Item):
    # 四个字段用 Field() 声明；声明字段不等于已经有值。
    name = scrapy.Field()
    author = scrapy.Field()
    content = scrapy.Field()
    url = scrapy.Field()
