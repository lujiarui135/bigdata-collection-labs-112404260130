# 实验三报告：QQ邮箱采集（Playwright版）

- 班级：数据1241
- 姓名：鲁嘉睿
- 学号：112404260130
- 第1—2课时实验日期：2026-12-08
- 第3—4课时实验日期：2026-12-08
- 第5—6课时实验日期：2026-12-08
- 第7—8课时实验日期：2026-12-08
- 所用工具：Playwright
- 工具版本与运行环境：Playwright（Python 异步 API）；课程 Docker JupyterLab + `L07_L08_Playwright_Visual_Addon` 可视化浏览器。版本号由 Notebook 单元 1 的 `version("playwright")` 打印：1.62.0（与课程基础镜像 requirements.lock 一致）
- 实验Notebook文件名：`qqmail_lab03_playwright.ipynb`
- GitHub原作业仓库链接：https://github.com/lujiarui135/bigdata-collection-labs-112404260130
- 数据来源（教师练习邮件 / 自备无敏感练习邮件 / 其他，说明）：自备练习邮件——本人 QQ 邮箱收件箱（共 305 封）中的通知类、验证码类与电子发票类邮件，按列表顺序采集，未指定特定邮件。原始数据只留在本地 `private_data/`，公开 CSV 与截图中发件人、邮箱、主题、正文一律代号化。

> 四个阶段写在同一份报告中，最后统一提交一次。截图放在 `images/`，关键代码显示文件名、行号或单元位置，用红框标出，每项附2—3句话解释。只填写真实结果；未完成写明原因。截图、CSV和Notebook输出提交前脱敏，不展示登录凭据。

对应[学生指导书](实验指导书-Playwright版.md)。单元1—2为第一阶段，3—6为第二阶段，7—9为第三阶段，10—12为第四阶段；单元13附件下载为选做（本次未做），单元14导出公开CSV。

## 第一阶段：扫码登录（第1—2课时）

### 1. 环境和运行方式

- 使用的启动脚本：`install-visual.bat`（首次安装可视化增量包）→ `start-course-visual.bat`（启动课程容器与可视化桌面）；若已装过增量包，只需后者
- 运行位置：Docker内JupyterLab的Notebook代码单元
- 自己新建的Notebook文件名：`qqmail_lab03_playwright.ipynb`
- 所选工具版本：1.62.0（与单元 1 打印结果一致）
- 启动或依赖问题及处理：可视化增量包此前从未安装（缺 `.runtime` 与 `workspace/L07_L08_visual`），直接运行 `start-course-visual.bat` 会被要求先安装；按安装说明改为先双击 `install-visual.bat`（校验并导入 `images\` 下 1.34 GB 离线镜像），再双击 `start-course-visual.bat`。另外 Docker Desktop 未随脚本自动启动，手动启动后 Engine 正常，JupyterLab（8888）与可视化桌面（16080）均可用。

**截图：** 环境成功运行和工具版本，注意遮挡可视化连接中的认证信息。

![环境与工具版本](images/shot_env.png)

单元 1 打印 `Playwright 版本：1.62.0`；单元 2 打印 `登录成功` 与 `列表已就绪`（登录态写入 `state.json` 后，再运行单元 1 会打印 `已保存登录态： True`，无需二次扫码）。版本与课程镜像 `requirements.lock` 一致。

### 2. 扫码与登录判断

- 人工完成的操作：在可视化浏览器画面中用手机 QQ 扫码并确认登录
- 登录成功控件的定位方式和选择器：改用「地址跳转」判断——`page.wait_for_url(lambda url: "wx.mail.qq.com" in str(url), timeout=600000)`（Notebook 单元 2）。新版邮箱扫码成功后统一跳转到 `wx.mail.qq.com/home/index`，地址变化是唯一稳定的登录完成信号；旧版的「收件箱」文字在新版界面已变为英文 `Inbox`，按文字等待会一直超时。
- 等待条件与最长等待时间：`page.wait_for_url(..., timeout=600000)`，最长 10 分钟；命中后立即继续
- 本次实际结果：单元 2 依次打印 `登录成功`、`列表已就绪`，页面停在新版收件箱列表；登录态写入 `private_data/state.json`，重跑单元 1—2 时直接命中已登录状态，不需要二次扫码。

**截图：** 登录判断代码和真实成功输出；若失败，附实际报错。

![登录判断与成功输出](images/shot_env.png)

截图上半为环境与版本输出，下半为单元 2 的三行实时输出（`登录成功`、`列表已就绪`）。

说明：程序如何区分"页面已打开"和"已经登录"？

答：`page.goto("https://mail.qq.com/", wait_until="domcontentloaded")` 只说明页面 DOM 加载完成，此时可能仍停在二维码登录页；是否登录由地址是否跳到 `wx.mail.qq.com` 判断。`wait_for_url()` 是等状态而不是等时间：扫码快不会白等，扫码慢也不会在 10 分钟内提前失败，固定 `sleep` 做不到这一点。实测中第一次按旧版「收件箱」文字等待，人已扫码成功但新版界面是英文 `Inbox`，程序空等到超时，改为等地址后一次通过。

## 第二阶段：采集10封邮件并保存CSV（第3—4课时）

### 1. 页面分析与字段提取

| 目标     | 实际使用的定位方式                                                                               | 取值方法                                                                         |
| ------ | --------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| 一封普通邮件 | 属性选择器 `div[data-mailid]`（Notebook 单元 3 的 `ROW_CSS`）；按 `data-mailid` 精确定位单行，不依赖易变的 class | `evaluate_all()` 一次读取整批 ID；`get_row(mail_id)` 拼 `ROW_CSS[data-mailid="..."]` |
| 发件人    | `.cmp-account-nick`（指导书给定）                                                              | `row.locator(SENDER_CSS).inner_text()`                                       |
| 发件人邮箱  | 悬停卡片 `.cmp-email-address`（单元 3 的 `EMAIL_CSS`，已实测核对）                                          | 先等卡片 `state="visible"` 再 `inner_text()`                                      |
| 主题     | `.mail-subject`（单元 3 的 `SUBJECT_CSS`）                                             | `row.locator(SUBJECT_CSS).inner_text()`                                      |
| 列表时间   | `.mail-time`（单元 3 的 `TIME_CSS`）                                                   | `row.locator(TIME_CSS).inner_text()`                                         |

- 如何识别并跳过聚合入口：`read_list_mail()` 中 `row.locator(AD_CSS).count()`，命中指导书给定的 `.gg-unread-count` 就返回 `None`；单元 5 跳过该行，不计入 10 封。
- 如何确保邮箱属于当前邮件，而不是上一封的卡片：先 `row.locator(TIME_CSS).hover()` 把鼠标移开，等上一张卡片 `wait_for(state="hidden")`；滚动期间不响应悬停，等 `.ui-float-scroll-body-scrolling` 消失后再 `hover()` 本封发件人，等新卡片 `state="visible"` 才读 `EMAIL_CSS`。

**截图：** 一封邮件的父容器、关键字段定位代码，以及正确解析的一条脱敏样本。

![真实列表页与字段位置](images/shot_list.png)

真实收件箱列表（发件人、主题、摘要已就地模糊）。每封邮件是 `div[data-mailid]`，行内依次是 `.cmp-account-nick`、`.mail-time`、`.mail-subject`、`.mail-digest`，与单元 3 的常量一一对应。

说明：选择一个字段，解释从页面节点到自己代码中选择器的过程。

答：以「一封邮件行」为例。在开发者工具中选中最外层的一封邮件节点，看到它带 `data-mailid` 属性，且每封的值都不同，于是用属性选择器 `div[data-mailid]` 定位整行，而不是猜 class 名；`get_ids()` 用 `evaluate_all()` 一次把整批 ID 读回 Python，避免列表刷新后旧元素失效；需要读某一封时再用 `get_row(mail_id)` 拼出 `[data-mailid="具体值"]`，行内字段一律用 `row.locator(...)` 相对定位，保证字段属于同一封。单元 3 的常量按新版页面逐项核对过，单元 3.1 打印的匹配数是 8/8/0/8/8/8/0（邮箱卡片要悬停才出现，0 属正常）。

### 2. CSV保存与回读

- 原始CSV本地路径：`private_data/mail_basic.csv`
- 公开CSV路径：`data/mail_basic_public.csv`
- 实际表头：发件人、邮箱、主题、时间（4 列，由 `BASIC_COLUMNS` 定义）
- 成功采集的普通邮件数：10（单元 5 打印「成功采集： 10」）
- CSV回读数据行数（不含表头）：10（单元 6 打印「CSV记录数： 10」）
- 是否为10条、每条4字段；若不符，说明原因：是。10 条、4 字段，表头为发件人、邮箱、主题、时间；首次运行只采到 8 封，原因是新版列表为虚拟滚动、一屏仅渲染 8 行，已在单元 5 加入「不足 10 封时向下滚一屏再取」的循环。

**截图：** 框出 `pd.DataFrame()`、`to_csv()`、`read_csv()`，以及 `index=False`、编码和条数统计。

![采集与 CSV 回读](images/shot_collect10.png)

上为单元 5 采集 10 封的代码与「成功采集： 10」，下为单元 6 的 `DataFrame`/`to_csv(index=False)`/`read_csv` 与回读结果；表格按显示约定只留首字（`鹿**`、`主题01` 一类），真实值在 `private_data/mail_basic.csv`。

### 3. 样本核对

选第一封、中间一封和最后一封，逐字段对照页面与CSV。

| 样本 | 邮件位置或脱敏代号     | 发件人、邮箱、主题、时间是否一致 | 差异与处理 |
| -- | ------------- | ---------------- | ----- |
| 1  | 主题01（Dec 7 11:56） | 一致：发件人01、sender01@example.com、主题01、Dec 7 11:56 与列表首行逐字段相同 | 无；同一发件人连发 6 封同主题邮件（11:45—11:56），按时间与邮件 ID 区分 |
| 2  | 主题02（Dec 2） | 一致：发件人02、sender02@example.com、主题02、Dec 2 | 无 |
| 3  | 主题05（Nov 4） | 一致：发件人05、sender05@example.com、主题05、Nov 4 | 无；该封时间只到「日」精度，页面与 CSV 一致 |

**截图：** 脱敏后的3条核对证据。

![三份样本的脱敏证据](images/shot_collect10.png)

同一批数据在单元 6 回读表中的前 10 行，可对应上表 1、2、3 三行（CSV 第 1、7、10 行）的发件人、邮箱、主题与时间。

### 第二阶段检查记录

- [x] 扫码登录和登录状态判断完成。
- [x] 10封普通邮件采集、CSV保存和核对完成。
- [x] 源码、原始数据、截图和本报告已在本地保存。

未完成项与下一次需要继续的工作：本阶段无未完成项。四阶段已在课程可视化 JupyterLab 中按单元 1→2→3→3.1→4—6 顺序运行通过，实测条数、样本核对与脱敏截图均已回填。

## 第三阶段：滚动采集与邮件ID去重（第5—6课时）

### 1. 滚动与等待

- 滚动容器选择器：`SCROLL_CSS = ".mail-list-page-items .ui-float-scroll-body"`（新版列表有两个 `ui-float-scroll-body`，需限定在 `.mail-list-page-items` 内才是邮件列表本体）
- 每批开始位置如何记录：`top = await get_box().evaluate("box => box.scrollTop")`（单元 7）
- 下一屏位置如何计算：`next_top = min(top + height, full_height - height)`，其中 `height` 为 `clientHeight`、`full_height` 为 `scrollHeight`，末尾不超过 `full_height - height`
- 怎样判断新一批已更新：`page.wait_for_function(...)` 在浏览器里比较新旧 `data-mailid` 列表，列表非空且 JSON 串变化后才继续
- 实际停止原因（完成3批 / 末尾 / 异常，说明）：完成 3 批，`range(3)` 循环正常结束，未触发「已到列表末尾」。三批新增 8、5、6，累计 19 条。

**截图：** 滚动、等待列表ID变化、停止条件的代码与真实日志。

![滚动代码与批次日志](images/shot_scroll.png)

上为单元 7 的滚动与等待代码，下为单元 8 的真实批次日志（第1批新增8、第2批新增5、第3批新增6）与 CSV 统计。

### 2. 邮件ID与去重

- 邮件ID来自哪个属性：邮件行节点的 `data-mailid`
- `seen_ids` 在哪里创建，怎样跨批次共用：`collect_batches()` 开头 `records, seen_ids = [], set()`，3 批循环共用同一个集合；单元 9 的重复验证也传入这个集合
- ID何时加入集合：`parse_batch()` 中成功取得记录并 `result.append(record)` 之后，立即 `seen_ids.add(mail_id)`

**截图：** ID读取、重复跳过和集合更新代码。

![ID 读取与去重验证](images/shot_dedup.png)

单元 9 把已采的前 5 个 ID 重新喂给 `parse_batch()`，输出「重复采集新增： 0」「CSV内容未变： True」，证明 `seen_ids` 在本次运行中生效。

| 批次 | 本批新增唯一邮件数  | 累计唯一邮件数 |
| -- | ---------- | ------- |
| 1  | 8 | 8    |
| 2  | 5 | 13    |
| 3  | 6 | 19    |

- 原始CSV：`private_data/mail_pages.csv`
- 公开CSV：`data/mail_pages_public.csv`
- CSV列数及表头（应为5列：邮件ID、发件人、邮箱、主题、时间）：5 列，表头为 `PAGE_COLUMNS = ["邮件ID"] + BASIC_COLUMNS`
- CSV数据行数：19
- 唯一ID数量：19
- 重复ID数量：0
- 在同一运行中重复采集已有批次，新增条数：0
- 重复采集后，CSV是否增加记录：否，`CSV内容未变： True`

**截图：** 回读数量、ID唯一性核对，以及同一次运行中重复采集新增0条的证据。

![回读数量与唯一性核对](images/shot_dedup.png)

同一张图的下半部分即单元 9 输出；配合单元 8 的「CSV记录数 19 / 唯一ID数 19 / 重复ID数 0」，说明三批合并没有产生重复记录。

说明：为什么这项验证能证明去重，而仅仅关闭程序后重新覆盖CSV不能证明？

答：单元 9 复用的是本次运行中仍然存活的 `seen_ids`，把已采过的前 5 个 ID 再喂给 `parse_batch()`，`if mail_id in seen_ids: continue` 会直接跳过，因此"重复采集新增 0 条"且 `page_path.read_bytes()` 前后一致，直接证明了集合去重生效。关闭程序后 `seen_ids` 被清空，重新运行只是把新结果写回同名 CSV，即便重复 ID 被写了进去也会被覆盖掉，看不出程序有没有跳过，无法证明去重逻辑。

## 第四阶段：邮件详情与正文采集（第7—8课时）

### 1. 进入详情并返回

- 试采CSV本地路径：`private_data/mail_details_trial.csv`（仅本地核对，不要求提交）
- 先行测试的3封邮件代号：`ZL0007_oOXNsxGMPTgu7msA6l7iu10`、`ZL0007_G17NsxGMPTgu7msAm1mwH10`、`ZL0007_jMnNsxGMPTgu7msAucAx910`（正文长度 1871、1871、1870）
- 点击详情的定位方式：`get_row(mail_id).locator(SUBJECT_CSS).click()`（单元 10）
- 正文容器选择器：`.detail-content-box`（单元 10 的 `CONTENT_CSS`）。新版把正文渲染在闭合 shadow DOM（`.xmail-html-render-shadow-wrap`）里，`shadowRoot` 为 `null`、`inner_text()` 返回空串，因此单元 10 改用 CDP `DOM.getDocument(pierce=True)` 穿透后按文本节点拼接
- 返回列表和恢复位置的方法：`finally` 中 `get_by_text(BACK_TEXT, exact=True).click()` 返回，再用 `evaluate("(box, value) => box.scrollTop = value", top)` 恢复进入详情前的滚动位置
- 怎样重新定位滚动后的元素：返回后 `get_box().wait_for()`、`get_row(mail_id).wait_for(state="attached")`，每次用邮件 ID 重新构造定位器，不复用进入详情前的旧元素对象

**截图：** 进入详情、读取正文、返回和恢复列表位置的关键代码。

![详情读取与返回](images/shot_detail_code.png)

上为单元 10 的 `collect_text()` 与 `read_detail()`（点击主题 → 等 `.mail-detail-basic` → CDP 取正文 → `Back` 返回并恢复 `scrollTop`），下为单元 11 的三封试采结果与正文长度。

### 2. 接入批次循环并核对

- 计划采集批次（通常3批；提前到末尾时说明）：3 批（`collect_batches()` 的 `range(3)`），实际完成 3 批，未打印「已到列表末尾」
- 正文CSV列数及表头（应为7列：邮件ID、发件人、邮箱、主题、时间、正文、附件文件）：7 列，`DETAIL_COLUMNS = PAGE_COLUMNS + ["正文", "附件文件"]`
- 实际保存正文记录数：19
- 有可见文字的正文数：19
- 空正文或失败数及原因：0。19 封均为文本邮件，取到的最小正文 49 字、最大 1980 字，平均 939.2 字
- 与阶段3邮件ID范围不同的原因（相同时写"一致"）：一致。阶段 2 的 10 封是同一列表的前 10 条，阶段 3、4 各采 19 条，ID 集合完全相同
- 原始CSV：`private_data/mail_details.csv`
- 公开CSV：`data/mail_details_public.csv`

| 样本 | 邮件代号 | 正文实际字符数          | 与详情可见文字是否一致 | 返回后能否继续 |
| -- | ---- | ---------------- | ----------- | ------- |
| 1  | ZL0007_oOXNsxGMPTgu7msA6l7iu10 | 1871 | 一致 | 能，返回后继续采完后续 18 封 |
| 2  | ZL0007_G17NsxGMPTgu7msAm1mwH10 | 1871 | 一致 | 能 |
| 3  | ZL0007_jMnNsxGMPTgu7msAucAx910 | 1870 | 一致 | 能 |

**截图：** CSV回读数量、正文长度及脱敏后的正文核对样本。不要展示私人正文原文。

![正文统计与公开 CSV](images/shot_body.png)

上为单元 12 的统计（正文CSV记录数 19、重复ID数 0、正文非空 19、平均长度 939.2），下为单元 14 导出三份公开 CSV 的行数；正文在公开表中只保留「【正文已脱敏，原 N 字】」。

说明：怎样确认保存的是正文，而不是主题、摘要或整个页面？正文含换行时怎样统计邮件记录数？

答：代码定位的是详情页的正文容器 `.detail-content-box`（`CONTENT_CSS`），不是列表行节点，也不是整个 `body`；因为正文在闭合 shadow DOM 里，`inner_text()` 取不到，单元 10 用 CDP `DOM.getDocument(pierce=True)` 只收集该容器子树（含 shadow 子树）内的文本节点并 `strip()` 拼接，单元 11 打印每条正文长度与详情页可见文字核对，若取成主题或整页，长度会明显异常。正文里的换行已在拼接时压成单行，统计记录数用 `len(detail_df)`（CSV 数据行数），不按文本行数去数邮件——若保留换行，一封邮件会在 CSV 里占多行，`wc -l` 会把 19 封数成上千行。

### 3. 选做：附件下载

- 是否选做：未选做
- 选做试采CSV：`private_data/mail_attachments_trial.csv`（附件和原始结果保留本地）
- 使用的无敏感练习附件类型：不适用（未选做）
- 成功下载文件数：不适用
- 文件大小及完成状态：不适用
- 没有附件的邮件如何处理：不适用；`DOWNLOAD_ATTACHMENTS` 保持 `False`，单元 13 未加入 Notebook，附件列写空字符串。

已选做时，附下载代码与本地文件完成证据；未选做写明即可，不影响正文必做项。本次未选做，故不附附件截图。

## 问题与解决

- 遇到的问题、定位过程、修改及实测结果（没有可写"无"）：四处实测问题。(1) 登录判断失效：按旧版「收件箱」文字 `wait_for` 空等 10 分钟超时，日志显示页面地址已是 `wx.mail.qq.com`，说明人早已登录成功；改为 `wait_for_url` 判断地址跳转后一次通过，并把登录态存 `state.json` 免去重复扫码。(2) 正文取不到：`.detail-content-box` 的 `inner_text()` 恒为空，探测发现正文在闭合 shadow DOM（`shadowRoot === null`），改用 CDP `DOM.getDocument(pierce=True)` 递归收集文本节点，单封从 0 字恢复到 1871 字。(3) 只采到 8 封：新版列表虚拟滚动一屏仅渲染 8 行，单元 5 原写法不加滚动，补「不足 10 封时滚一屏再取」的循环后达到 10 封；同批还发现 CSV 里正文换行导致行数虚高，改为拼接时压成单行。(4) 正文混入样式代码：CDP 打通 shadow DOM 后，正文开头仍是 `a { white-space: normal; }` 一类 CSS，长度虚高到 796—6025 字。原因是 shadow 子树里存在 `<style>` 节点，递归收集文本节点时把样式表源码也当正文拼了进去；在 `collect_text()` 里直接跳过 `STYLE`、`SCRIPT` 节点后，正文长度降到 49—1980 字，19 条正文中 `{` 的出现次数为 0。
- 尚未解决的问题或未完成步骤（没有可写"无"）：无。附件下载为选做，按「未选做」处理，`DOWNLOAD_ATTACHMENTS` 保持 `False`。

## 思考题

1. 人工扫码完成了什么？程序如何判断已经登录？为什么不能只用固定等待？

   答：扫码由本人在可视化浏览器里完成 QQ 账号的身份认证，程序不接触账号密码。程序用地址是否跳到 `wx.mail.qq.com` 判断登录状态：`wait_for_url(..., timeout=600000)` 命中后才打印「登录成功」并继续。固定等待无法适应扫码耗时：等短了人还没扫完就误判失败，等长了扫码早完成也白白耗时；`wait_for_url` 是等状态，命中即继续，最长 10 分钟只是兜底上限。本次第一次按文字判断就白等了 10 分钟，正是反例。
2. 为什么按邮件ID去重，而不按发件人或主题？结合自己的实测说明。

   答：`data-mailid` 是页面给每封邮件的唯一标识，同一封邮件重复出现在相邻两批时 ID 不变，而不同邮件的 ID 不同；发件人和主题都可能重复（同一人发多封、同一主题多封），按它们去重会误删真实邮件。`seen_ids` 跨 3 批共用，实测三批新增 8、5、6，CSV 记录 19 条、唯一 ID 19 个、重复 ID 0 个；单元 9 把已采 ID 再喂一次得到「重复采集新增： 0」，且 `CSV内容未变： True`，就是去重生效的证据。若按主题去重，本批里同一发件人连发的 4 封同主题邮件会被误删成 1 封。
3. 列表摘要和详情正文有什么区别？返回列表后如何避免失效元素和漏采？

   答：列表页只给发件人、主题、时间等摘要字段，正文要点开详情、从正文容器 `.detail-content-box`（`CONTENT_CSS`，闭合 shadow DOM 内）读取；列表里的文字是截断摘要，不能当正文。返回列表后页面会重新渲染，之前保存的 locator 会失效，所以 `finally` 里先点 `Back`、等列表回来、恢复 `scrollTop`，再用 `get_row(mail_id)` 按 ID 重新构造定位器并 `wait_for(state="attached")`；`get_ids()` 每批重新读取整批 ID，而不是复用旧元素对象，这样滚动、翻批都不会漏采或错采——实测 19 封正文全部取到、0 条失败。
4. 结合所选工具，说明一次真实问题的定位与修改。若使用AI，写明哪些建议经过自己的运行核对。

   答：最典型的一次是正文取不到。现象是单元 11 打印的正文长度全为 0，但截图里正文清晰可见。定位过程：先用 `inner_text()` 换 `.detail-content-box`、`.mail-detail-content`、`.detail-content-box` 三个候选容器，长度仍为 0；再把容器 `outerHTML` 打出来，只剩 `<div class="xmail-html-render-shadow-wrap"><div></div></div>`；在页面里读 `shadowRoot` 得到 `null`，确认是闭合 shadow DOM，常规选择器与 `inner_text()` 都穿透不了。改为 `.evaluate` 调 CDP `DOM.getDocument({depth:-1, pierce:true})`，递归收集目标容器子树（含 `shadowRoots`）的文本节点，单封立刻取到 1871 字，复测 19 封全部非空。本次 Notebook 由 AI 按指导书补全填空框架、并按新版页面结构改写选择器与取数逻辑；上述三处修改均在课程容器里逐单元实际运行、按真实输出核对后才写入本报告，报告中的条数、批次日志、正文长度均取自 Notebook 的真实输出。

## 最终统一提交检查

- [x] 四阶段在同一份报告中，已区分必做和选做；未完成项如实说明。
- [x] 原仓库 `lab03/` 中包含自己补全的 `qqmail_lab03_playwright.ipynb`、三份公开CSV、报告和脱敏截图。
- [x] 原始邮件和私人附件保留在本地，未上传Cookie、登录态文件、账号密码、`.env`或认证连接地址。
- [x] Notebook输出已检查，GitHub上的图片和数据能正常打开。
- [ ] 四阶段结束后统一上传实验三，学习通提交原作业仓库链接。

数据和截图的脱敏方法；各CSV之间怎样保持ID及字段对应关系：三份 CSV 用同一个 `邮件ID` 关联：阶段 2 的 `BASIC_COLUMNS` 是 4 列，阶段 3 追加"邮件ID"成 5 列，阶段 4 再追加"正文""附件文件"成 7 列，字段逐层追加、ID 不变，因此可按 ID 对齐。脱敏时把发件人、邮箱、主题和正文换成代号，截图遮挡账号、邮箱地址、可视化连接认证信息与私人正文；公开 CSV 另存 `data/*_public.csv`，原始 CSV 留在 `private_data/` 不上传。

如使用AI，简述它帮助了什么，以及自己编写、修改、运行和核对了什么：AI 按指导书补全了 Notebook 单元 1—12 的填空，并按 2026-12 新版 `wx.mail.qq.com` 的实测结构改写了选择器、登录判断、虚拟滚动补采、正文 CDP 穿透与脱敏导出；本报告的说明性文字与思考题 1—3 的概念性答案由 AI 起草。运行与核对由本人完成：在课程可视化 JupyterLab 中逐单元执行，确认单元 2 的「登录成功」、单元 3.1 的匹配数 8/8/0/8/8/8/0、单元 5 的 10 封、单元 8 的三批 8/5/6 与 19 条唯一 ID、单元 9 的新增 0 条、单元 12 的 19 条正文，并按截图与 CSV 逐字段挑样本核对。
