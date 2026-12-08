# 实验四报告：古诗词采集（Scrapy版）

- 班级：数据241
- 姓名：鲁嘉睿
- 学号：112404260130
- 实验总学时：4课时（每阶段1课时）
- 第1课时实验日期：2026-12-08
- 第2课时实验日期：2026-12-08
- 第3课时实验日期：2026-12-08
- 第4课时实验日期：2026-12-08
- Python、Scrapy、MySQL实际版本：Python 3.12.3、Scrapy 2.19.0、MySQL 8.4.11（另有 pymysql 1.2.0、pandas 3.0.5）
- GitHub原作业仓库链接：https://github.com/lujiarui135/bigdata-collection-labs-112404260130

对应[实验指导书](实验指导书-Scrapy版.md)。四阶段填写这一份报告，最后统一提交。截图放入 `images/`，显示文件名或Notebook单元位置，框出关键代码并用2—3句话解释。只填写真实结果；未完成时填写实际报错和原因。连接密码及认证信息打码。

> 本实验全部在课程 Docker 的 JupyterLab 中完成：Terminal 运行 Scrapy，`实验核对.ipynb` 负责 CSV/JSON/数据库回读核对。爬虫没有在 Notebook 中启动。

## 第一阶段：建立工程、分析列表（第1课时，单元1—3）

### 1. 环境与工程

- 启动方式：先启动 Docker Desktop，等引擎就绪；在课程环境目录双击 `start-course.bat` 打开 JupyterLab（`http://127.0.0.1:8888/lab?token=bigdata-course`），在 Launcher 中新建 Terminal。本实验直接请求 HTML，没有启动 visual 浏览器。
- Terminal中实际工作目录：`/home/pwuser/workspace/lab04/shici`
- `scrapy.cfg` 的位置：`/home/pwuser/workspace/lab04/shici/scrapy.cfg`，在外层工程目录，与内层同名 Python 包 `shici/` 区分
- 工程名与爬虫名：工程名 `shici`，爬虫名 `tangshi`
- `scrapy list` 的结果：`tangshi`

**截图：** 版本、工程目录和爬虫名称。

![终端中的目录、Python/Scrapy 版本与 scrapy list](images/13-terminal-env.png)

图中执行 `cd /home/pwuser/workspace/lab04/shici && pwd && python --version && scrapy version && scrapy list`：工作目录为外层工程目录，Python 3.12.3、Scrapy 2.19.0，`scrapy list` 只列出 `tangshi`，说明工程与爬虫已就位。

### 2. 网页分析与列表解析

列表页在浏览器中的真实结构（红框为“行宫”这一首诗的 `span` 节点）：

![列表页与一首诗的节点](images/00-site-list.png)

从页面保存下来的一条真实节点是：

```html
<span><a href="/gushiwen/ts/shiwenv_45c396367f59" target="_blank">行宫</a>(元稹)</span>
```

| 目标 | HTML位置或属性 | 实际使用的XPath | 为什么这样写 |
|---|---|---|---|
| 一首诗的节点 | `div.typecont` 容器内的 `span` | `//div[@class='typecont']/span` | 列表按诗体分组，每首诗占一个 `span`；先取全部节点再截 `[:10]`，把范围固定在本实验的前10首 |
| 名称 | `span` 内 `a` 标签的文字 | `./a/text()` | 诗名在 `a` 标签里，`text()` 取文字而不是链接 |
| 作者 | `span` 的直接文本（括号内） | `./text()` | 作者写在 `</a>` 之后、`span` 之内，不是 `a` 的子节点 |
| 详情链接 | `a` 的 `href` 属性 | `./a/@href` | `@href` 读属性；值是相对地址，需要补上域名 |

- 列表页实际地址、状态或跳转：`http://www.bspider.top/gushiwen/ts`，返回 200。`phase1.log` 的 `downloader/response_status_count/301` 为 1，是站点把地址自动补成末尾带 `/` 的正常跳转，最终仍拿到同一张列表页。
- 本轮找到的节点数：10。整个 `div.typecont` 下共有 320 个 `span`（五言绝句、七言绝句等分组），本实验只取前 10 个。
- 为什么作者不能用 `a/text()` 提取：作者在 `a` 标签外面，是 `span` 的直接文本节点 `(元稹)`；`a/text()` 只能取到诗名“行宫”，取不到作者。
- 为什么字段提取用 `row.xpath()` 而不是从整张页面重新取第一条：`row` 是当前这首诗的节点，在它内部取值，名称、作者、链接才会对应到同一首诗。如果每次都从 `response` 取，循环里的 10 次都会命中页面第一条，10 条记录会变成同一首诗。

**截图：** 一个真实HTML节点、关键XPath和10组名称作者输出。

![第一阶段运行输出：列表节点数与10组名称作者](images/07-phase1-output.png)

`phase1_console.log` 中先打印“列表节点数：10”，随后是 10 组名称与作者，例如“行宫 元稹”“登鹳雀楼 王之涣”，与网页逐条对应。

## 第二阶段：列表数据与CSV（第2课时，单元4—6）

### 1. Item与输出

- Item中声明的字段：`name`、`author`、`content`、`url`
- 本阶段实际赋值的字段：`name`、`author`（`content` 留给第三阶段，`url` 沿用教材声明，本阶段不填入、不导出）
- `yield item` 所在位置：`parse()` 中 `for row in rows` 循环内、`item["author"] = author` 之后
- 解释 `print()` 和 `yield` 的区别：`print()` 只把内容显示在终端，Scrapy 引擎不知道有数据；`yield` 把 Item 交给引擎，才会被 Feed Exporter 导出成 CSV/JSON、被管道处理。`yield` 写在循环里，每首诗输出一次；若用 `return`，第一首就结束整个函数。

**截图：** Item定义和输出代码。

![items.py 中的字段声明](images/02-items.png)

四个字段都用 `scrapy.Field()` 声明；声明字段不等于已经有值，`content` 要等第三阶段解析详情页后才赋值。

### 2. CSV保存与回读

- 实际运行命令：
  ```bash
  scrapy crawl tangshi -O data/tangshi_list.csv -s FEED_EXPORT_FIELDS=name,author -s FEED_EXPORT_ENCODING=utf-8-sig -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase2.log
  ```
- CSV路径：`/home/pwuser/workspace/lab04/shici/data/tangshi_list.csv`
- 编码与表头顺序：`utf-8-sig`（表格软件识别中文不乱码）；表头为 `name,author`
- CSV回读记录数（不含表头）：10
- 缺失数量与不同名称数量：`name`、`author` 两列缺失均为 0；不同名称数量为 10
- `phase2.log` 的 `item_scraped_count`：10

| 样本 | 诗名 | 作者 | 与网页是否一致 | 差异与处理 |
|---|---|---|---|---|
| 第一条 | 行宫 | 元稹 | 是 | 无 |
| 中间一条 | 鹿柴 | 王维 | 是 | 无 |
| 最后一条 | 哥舒歌 | 西鄙人 | 是 | 无 |

**截图：** 实际表头、pandas回读结果及统计。

![CSV 在 JupyterLab 中的表格视图](images/05-csv.png)

CSV 只有 `name,author` 两列、10 行数据，第 1 行是行宫/元稹，最后一行是哥舒歌/西鄙人，与网页列表顺序一致。

![Notebook 中 pandas 回读 CSV 的统计](images/09-notebook.png)

Notebook 单元 2 用 `pd.read_csv(..., encoding="utf-8-sig")` 回读，输出“记录数：10”“列顺序：['name', 'author']”“各列缺失数：{'name': 0, 'author': 0}”，四个 `assert` 全部通过。

## 第三阶段：详情请求与正文（第3课时，单元7—9）

### 1. 请求与数据传递

- 一条真实相对链接：`/gushiwen/ts/shiwenv_45c396367f59`
- 补全后的实际请求地址：`http://www.bspider.top/gushiwen/ts/shiwenv_45c396367f59`
- Request中meta的键名和保存的对象：键名 `kk`，保存当前这首诗的 `ShiciItem`
- callback指定的方法：`self.parse_detail`
- 接收Item的位置：`parse_detail()` 第一行 `item = response.meta["kk"]`
- 为什么callback后面不加括号：加括号会立刻执行 `parse_detail`，把返回值当成回调；不加括号才是把方法本身交给 Scrapy，等详情响应回来后再调用。
- 为什么不能用一个全局变量保存“当前诗名”：10 个详情请求是并发调度的，完成顺序与列表顺序不同；全局变量会被后完成的请求覆盖，导致正文配错诗名。让每个请求用 `meta` 携带自己的 Item，才能一一对应。
- 本阶段在哪里输出完整Item，列表回调中原有的 `yield item` 怎样处理：完整 Item 只在 `parse_detail()` 末尾 `yield item` 一次；`parse()` 里原来的 `yield item` 已删除，改为 `yield scrapy.Request(...)`，否则会同时导出“只有名称作者”和“含正文”的两组记录（共 20 条）。

**截图：** 发出Request、传递meta、接收meta及输出Item的代码。

![爬虫完整代码：列表 Request、meta 传递与详情回调](images/01-spider-code.png)

图中 `parse()` 组装 Item 后 `yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)`；`parse_detail()` 用 `response.meta["kk"]` 取回同一条 Item，补齐 `content` 后 `yield item`。

### 2. 正文与JSON核对

详情页正文容器的真实结构（红框）：

![详情页正文节点](images/01b-site-detail.png)

- 正文XPath：`response.xpath("string(//div[@class='contson'])").get()`
- 使用 `string(...)` 的原因：`string()` 取该节点及其全部后代节点的文字，会跨过 `<br>` 把前后两句连起来；若只用 `//div[@class='contson']/text()`，只能拿到 `<br>` 前面的第一句。
- 正文清洗去掉哪些字符，保留哪些内容：去掉 `\n` 和空格（页面排版产生的空白），保留诗句文字、标点，以及网站提供的异文注释（例如“山中送别”的“（明年一作：年年）”原样保留）。
- JSON路径：`/home/pwuser/workspace/lab04/shici/data/tangshi_detail.json`
- 实际记录数、缺失数、不同名称数量：记录数 10；`name`、`author`、`content` 缺失均为 0；不同名称数量为 10

| 诗名 | 作者是否正确 | 正文是否完整 | `<br>`前后诗句是否都保留 | 差异与处理 |
|---|---|---|---|---|
| 行宫 | 是（元稹） | 是 | 是（寥落古行宫，宫花寂寞红。/白头宫女在，闲坐说玄宗。） | 无 |
| 相思 | 是（王维） | 是 | 是（红豆生南国，春来发几枝。/愿君多采撷，此物最相思。） | 无 |
| 山中送别 | 是（王维） | 是 | 是（山中相送罢，日暮掩柴扉。/春草明年绿，王孙归不归？） | 保留网站异文注释“（明年一作：年年）”，未删除 |

**截图：** 正文HTML、解析代码、统计和3首诗的网页与结果对照。

![Notebook 中 JSON 核对与正文输出](images/10-notebook-json.png)

Notebook 单元 3 读取 `tangshi_detail.json`，输出“记录数：10”“各列缺失数：{'name': 0, 'author': 0, 'content': 0}”，并列出 10 首诗的正文；可见正文都是完整的两句，不是标题或半首。

## 第四阶段：MySQL入库与验证（第4课时，单元10—13）

### 1. 连接与建表

| 参数 | 实际值（密码打码） | 含义 |
|---|---|---|
| host | `mysql` | 课程 Docker 网络中的 MySQL 服务名 |
| port | `3306` | 容器网络中的 MySQL 端口 |
| user | `student` | 已有教学账号 |
| password | ****** | 当前课程教学账号密码 |
| database | `smartpark_lab` | 已有教学数据库 |

- 为什么host使用服务名而不是localhost：Notebook 和爬虫都跑在 `course-workspace` 容器里，`localhost` 指当前这个容器本身；MySQL 在另一个容器 `mysql` 中，只能通过 Docker 网络里的服务名 `mysql` 访问。
- 建表执行结果；已有表是否保留：`CREATE TABLE IF NOT EXISTS tangshi (...)` 执行成功；`IF NOT EXISTS` 保证已有表和历史数据都保留，不清空。本轮建表前条数为 0。
- 表中id的作用：`id INT PRIMARY KEY AUTO_INCREMENT` 是自增主键，唯一标识每条记录，INSERT 时不用自己填；它只保证行唯一，不代表诗词内容不重复。

**截图：** 配置（密码打码）、建表及本轮入库前条数。

![settings.py 中的数据库配置与管道启用](images/03-settings.png)

`sici/settings.py`（内层包）里集中保存 `MYSQL_DB_HOST/PORT/USER/PASSWORD/NAME`，`ITEM_PIPELINES` 只保留一份定义并启用 `MySQLPipeline`，顺序 300。

![Notebook 单元11：连接、建表并记录入库前条数](images/12-notebook-verify.png)

单元 11 用 `runpy.run_path()` 从 `settings.py` 读取同一份配置，输出“连接目标：mysql 3306 smartpark_lab”，建表后 `SELECT COUNT(*)` 得到“本轮入库前条数：0”。

### 2. 管道与字段对应

- 连接在哪个方法建立：`open_spider()`，爬虫启动时建立一次连接和游标
- 单条数据在哪个方法处理：`process_item()`
- 管道类怎样在settings.py中启用：`ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}`，300 是执行顺序，数字越小越先执行，不是采集数量
- `commit()` 和 `return item` 分别有什么作用：`commit()` 把本条 INSERT 真正提交到数据库；`return item` 把处理后的 Item 交回 Scrapy，让后面的 JSON 导出仍能拿到这条数据

| SQL列名（按顺序） | 对应Item键 | 对应values中第几个值 |
|---|---|---|
| name | `item["name"]` | 第 1 个 |
| author | `item["author"]` | 第 2 个 |
| content | `item["content"]` | 第 3 个 |

**截图：** 管道代码、参数化SQL及启用配置。

![pipelines.py：open_spider、process_item 与参数化 SQL](images/04-pipelines.png)

`values = (item["name"], item["author"], item["content"])` 与 `INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)` 的位置一一对应，用 `execute(sql, values)` 参数化传入，不手工拼接诗句。

### 3. 本轮入库核对

- 本轮实际运行命令：
  ```bash
  scrapy crawl tangshi -O data/tangshi_mysql.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase4.log
  ```
- 入库前条数：0
- 入库后条数：10
- 本轮新增条数：10
- 本轮JSON路径和条数：`data/tangshi_mysql.json`，10 条
- 最后10条数据库记录与JSON是否逐字段一致：是。`sorted(db_rows) == sorted(json_rows)` 断言通过，输出“验证通过：本轮新增10条，数据库与JSON逐字段一致”
- 是否出现ERROR或弃用警告，分别怎样处理：第一次运行遇到站点短时 `502 Bad Gateway`，`phase4.log` 中留下 1 条 ERROR（`Gave up retrying`，重试 3 次），该次运行导出 0 条、数据库没有写入；等站点恢复后重跑，`item_scraped_count` 为 10、`response_status_count/200` 为 11（1 个列表页 + 10 个详情页）。另有 6 条 `ScrapyDeprecationWarning`，提示管道方法的 `spider` 参数将被移除，属 Scrapy 2.19 的预期提示，不影响入库。
- 若误运行多次、站点变化或未达到10条，如实说明：第一轮 502 的失败运行没有产生任何记录（0 条），未清表；真正成功的入库只有一次，新增 10 条。

**截图：** 前后计数与逐字段比较结果。

![Notebook 单元13：本轮入库核对](images/12-notebook-verify.png)

单元 13 读取 `tangshi_mysql.json`，查询 `COUNT(*)` 与最后 10 条记录，输出“入库前：0 入库后：10”“本轮新增：10”“验证通过：本轮新增10条，数据库与JSON逐字段一致”，并打印每首诗的名称、作者与正文开头。

## 四个代码理解题

1. 找到获取所有诗词节点和提取名称、作者的代码，解释 `response.xpath()` 与 `row.xpath()` 的区别。

   答：取节点用 `rows = response.xpath("//div[@class='typecont']/span")[:10]`，名称用 `row.xpath("./a/text()").get()`，作者用 `row.xpath("./text()").get()`。`response.xpath()` 在整张列表页文档中定位，用来找到“所有诗”的节点集合；`row.xpath()` 只在当前这一首诗的 `span` 节点内部继续查找，路径以 `./` 开头。区别的关键在作用范围：如果在循环里仍用 `response.xpath()` 取名称，每次都会命中页面第一条，10 条记录会变成同一首诗；用 `row.xpath()` 才能让第 n 个节点的名称、作者、链接互相对应。

2. 找到详情Request和回调函数的代码，说明Item怎样从列表页传给详情页，以及完整Item在哪里输出。

   答：`parse()` 里先组装 `item`（name、author），再 `yield scrapy.Request(url, meta={"kk": item}, callback=self.parse_detail)`；`meta` 是这条请求自带的字典，键名 `kk` 保存当前 Item。详情响应回来后 Scrapy 调用 `parse_detail(response)`，第一行 `item = response.meta["kk"]` 把同一条 Item 取回来，补上 `content`，最后 `yield item`。完整 Item 只在 `parse_detail()` 末尾输出一次；列表回调里原来的 `yield item` 已删掉，改成输出 Request，否则会多出一倍“没有正文”的记录。用 `meta` 而不是全局变量，是因为 10 个请求并发完成、顺序不确定，每个请求携带自己的 Item 才能正确配对。

3. 找到正文XPath和清洗代码，解释为什么使用 `string(...)`，怎样验证没有漏掉后半首诗。

   答：`content = response.xpath("string(//div[@class='contson'])").get()`，随后 `content.replace("\n", "").replace(" ", "")`。正文容器里第一句和第二句之间是 `<br>`，如果取 `/text()`，只能拿到 `<br>` 前面那个文本节点；`string(节点)` 返回该节点及其所有后代的文字，会把 `<br>` 前后两句连成一串。验证方法是把结果与网页逐首对照：例如“行宫”应为“寥落古行宫，宫花寂寞红。白头宫女在，闲坐说玄宗。”，两句都在；Notebook 中对 `content` 做非空和 `str.strip().ne("")` 检查，并打印 10 首诗的正文，确认每首都以第二个句号结尾、不是半首。另外详情页有 4 个 `div.contson`（正文后面还有推荐诗词），`string()` 取文档顺序第一个，正好是本诗正文，这一点也用“行宫”的长度和内容核对过。

4. 找到INSERT和提交代码，说明三个字段怎样对应SQL占位符；解释为什么重复运行仍可能重复入库，以及 `-O` 是否会清空数据库。

   答：`values = (item["name"], item["author"], item["content"])`，SQL 是 `INSERT INTO tangshi(name,author,content) VALUES(%s,%s,%s)`，`values` 的第 1、2、3 个值分别对应 `name`、`author`、`content` 三个列和三个 `%s` 占位符，由 `self.db_cur.execute(sql, values)` 参数化传入，最后 `self.db_conn.commit()` 提交。重复运行会重复入库，因为 SQL 里没有唯一约束或 `ON DUPLICATE KEY`，每次运行都是一次新的 INSERT；Scrapy 的请求去重只在一次运行内生效，跨运行不会去重，数据库也不会自动识别重复的诗。`-O data/tangshi_mysql.json` 只覆盖同名 JSON 文件，它清空的是导出文件而不是 MySQL 表，表里的历史数据仍然保留。

## 问题处理与AI使用

| 实际问题或报错 | 定位证据 | 修改位置与原因 | 重新验证结果 |
|---|---|---|---|
| 站点返回 Cloudflare 530 / error 1033（隧道断线），首页也打不开 | 浏览器、Python `urllib`、以及境外代理访问均为 1033；报错页写明“Cloudflare Tunnel error” | 不是本机网络或代码问题，等站点恢复后重试 | 恢复后列表页返回 200，正常采集 |
| 第四阶段第一次运行 `Gave up retrying ... 502 Bad Gateway`，导出 0 条 | `logs/phase4.log`：`retry/count` 2、`response_status_count/502` 3、`item_scraped_count` 缺失 | 属源站短时故障；确认该次没有写入数据库（入库前 0、入库后仍 0），站点恢复后重跑同一条命令 | 重跑后 `item_scraped_count: 10`，入库 10 条，逐字段一致 |
| 担心 `span` 内换行缩进会让 `./text()` 取到空白文本节点 | 用空白缩进的样例 HTML 做对照测试，`./text()` 取到的是空白，`text()[normalize-space()]` 才取到“(元稹)” | 先确认真实页面是紧凑 HTML（`</a>(元稹)</span>` 在同一行），最终按教材写法用 `./text()`，并保留 `strip()` | 10 条作者全部正确（元稹、王之涣、王建、王维等） |

- 是否使用AI；用于哪些位置：使用了AI辅助梳理页面结构（`div.typecont` 下 `span` 中 `a` 与作者文本的位置）、核对 XPath 与 `string()` 的取法、检查管道与 SQL 占位符的对应关系，以及整理本报告的表述。
- 对AI建议怎样进行网页、代码或数据核对：所有 XPath 都在真实页面和保存下来的 HTML 上用 lxml 复核过（节点数 10、作者取值正确）；每一阶段都用 `item_scraped_count`、CSV/JSON 回读的 `assert`、以及数据库 `COUNT(*)` 前后差和逐字段 `sorted()` 比对确认，没有直接采信文字说明。截图均来自本次真实运行。

## 提交自查

- [x] 四阶段代码已补全，工程文件已保存。
- [x] CSV、两份JSON和必要日志完整。
- [x] Notebook保留真实统计与核对输出，未用手工数据冒充结果。
- [x] 截图与四阶段对应，解释了关键代码。
- [x] 保留已有数据库数据，没有清表凑数量。
- [x] 密码与认证信息已遮挡，未混入教师答案和无关文件。
- [x] 已推送到原GitHub作业仓库的 `main` 分支（`bigdata-collection-labs-112404260130/lab04`）。
- [ ] 向学习通提交原仓库链接（需本人登录学习通操作）。

未完成项及原因：只剩“向学习通提交原仓库链接”，这一步需要本人登录学习通操作。GitHub 仓库已推送，工程、数据、Notebook、日志和截图均已提交。
