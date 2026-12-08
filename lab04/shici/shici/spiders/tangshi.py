import scrapy

from shici.items import ShiciItem


class TangshiSpider(scrapy.Spider):
    name = "tangshi"
    allowed_domains = ["www.bspider.top"]
    start_urls = ["http://www.bspider.top/gushiwen/ts"]

    def parse(self, response):
        # ① 定位列表中的诗词节点；本实验只处理前 10 首。
        #    列表分组容器是 div.typecont，一首诗占一个 span。
        rows = response.xpath("//div[@class='typecont']/span")[:10]
        print("列表节点数：", len(rows))

        for row in rows:
            # 每首诗都要新建一个 Item。
            item = ShiciItem()
            # ② 在当前 row 内部取值，不能重新从整张 response 中取第一条。
            #    诗名在 a 标签里；作者是 span 的直接文本“(元稹)”，不在 a 标签里。
            item["name"] = row.xpath("./a/text()").get()
            author = row.xpath("./text()").get()
            if author is not None:
                author = author.replace("(", "").replace(")", "").strip()
            item["author"] = author

            # ③ 获取当前诗词的 href，按教材方式补全站点域名。
            url = row.xpath("./a/@href").get()
            url = "http://www.bspider.top" + url

            # ④ 这里输出 Request，暂时不输出缺少正文的 Item。
            #    每个请求携带自己对应的 Item，不依赖请求完成的先后顺序。
            yield scrapy.Request(
                url,
                meta={"kk": item},
                callback=self.parse_detail,
            )

    def parse_detail(self, response):
        # ⑤ 取回这条详情请求携带的 Item；键名必须与发送时相同。
        item = response.meta["kk"]

        # ⑥ 使用 string(...) 提取 contson 容器的完整正文，
        #    避免只读到 <br> 前半段。
        content = response.xpath("string(//div[@class='contson'])").get()
        if content is not None:
            content = content.replace("\n", "").replace(" ", "")
            item["content"] = content

        # ⑦ 三个字段在这里合并完成，再交给 Scrapy（完整 Item 只输出一次）。
        yield item
