# Tong Quant 量化投资研究交接手册

交接对象：Claude 或后续开发者。更新日期：2026-12-07，Asia/Kuala_Lumpur。

Tong Quant 是“传统投资研究 + 确定性量化计算 + 数据与策略验证 + 风险约束”的个人研究框架，
不是已经盈利的自动交易机器人。先复用已有工程，补数据和规则，再验证；不要重新搭建平行系统。
当前优先事项是完善短线研究、成交额与机构/外资证据，并持续交付可从 GitHub 拉取的代码。

本文不包含账户、真实持仓、资金、券商导出或凭据。它可以随公开代码交接；私人资料另行授权。

## 一 项目定位与交付基线

| 项目 | 当前事实 |
| --- | --- |
| 所有者 | Tong Li，UPM 计算机学生 |
| 仓库 | https://github.com/TONGResearch/tong-quant-framework |
| 当前研究分支 | `codex/wp-launch-001-hardening`，不能默认 `main` 包含增量 |
| 本手册核对的运行代码基线 | `198ddf8e36aed3d3320172d4999dd042db284f88`，已发布的 13F 增量 |
| 技术栈 | Python 3.12、src 布局、类型化数据模型、TOML、SQLite、pytest/Ruff/mypy |
| 现有直接依赖 | AKShare、certifi、pandas、Tushare；Tushare 校准需要单独权限 |
| 市场范围 | A股、美股、港股、马股；不同市场和行业的完成程度不同 |
| Framework / Schema / Migration | `0.8.0` / `0.8.3` / `0011_refresh_ledger` |
| PIT / Production | `UNSUITABLE` / `NOT_READY` |
| 默认权限 | execution `disabled`；allow_live_orders `false`；notifications `disabled` |

本手册随后的文档提交可能具有更新的 HEAD；先运行 `git log -1` 核对，不把本表当作永久最新 SHA。
治理优先读 `AGENTS.md`、`PROJECT_STATUS.md`、`config/project-governance.toml` 和选定工作包。
本手册是导航和交接，不覆盖运行时约束；旧文档中的历史状态不能自动当成当前状态。

## 二 核心投资思想

### 中长线研究

基本面和生意质量 → 行业、市场与标的趋势 → 已定义的271条款 → 选合适技术方法 →
估值、组合敞口、持有逻辑及退出条件。长期价值研究同时考察 Survival、Cycle、Valuation、Growth。

好公司不等于任何价格都值得买；股价每股更高不等于估值更贵。长期投资不能只靠短线K线。
长期底仓重经营、现金流、估值、月线和组合风险；周线更多影响加仓节奏和调查优先级，
不因单次周线失守或KDJ超买就机械清仓。战术仓允许在预先定义的结构或经营逻辑失效时退出，
不强迫持满规划期限，也不无限等回本。

ETF、黄金及其他资产要按底层资产、穿透重叠、跟踪、费用和宏观传导分析，不能套公司利润标准。

### 做多短线研究

保留三个独立结论：短线策略条件、中长线支持程度、加入组合后的风险。

1. 用户最优先研究：自己已有长期持仓、长期逻辑仍成立，同时出现合格短线机会的股票。
2. 其次：尚未持有，但短线与中长线逻辑同时支持的股票。
3. 只有短线逻辑支持的候选仍可研究，不被统一否决；“长线不支持”与“长线证据未知”分开。

这是用户偏好和待验证假设，不是已经证明的最优排序或不会被套的保证。
用户愿意在部分已有长期持仓的短线失败后考虑转为长期补仓，这一思想已记录；
但自动转换规则尚未定义，也未启用。必须另行复核长期估值、合并敞口、资金期限、风险预算和
证伪条件。不能通过改名、移仓或延长持有掩盖原短线损失。核心仓与机动仓需分别归因。

### 长期增长与组合缓冲

看好某个国家或全球增长，是研究起点，不是每只股票都上涨的推论。希望组合长期螺旋增长、
资产此消彼长，要通过同币种的收益、股息、费用、汇率、回撤、恢复时间和压力情景检验。
分散不等于对冲；苹果与谷歌的产品竞争不等于投资收益负相关，也不能忽略共同科技因子。
黄金、债券、美元、股票不保证恒定反向。ETF与个股须穿透检查重叠。

完整原则见 [投资研究原则](investment-principles-v1.zh-CN.md)。

## 三 统一研究链与基本准则

```text
AI讨论 / 用户输入 / 将来获准的定时触发
  -> Discovery -> Hard Screening -> Research Queue
  -> 技术、基本面、行业、政策、重大新闻研究
  -> 唯一 ResearchReport：正论、反论、证据、时点、失效条件
  -> InvestmentAssessment / InvestmentScore
  -> 数据与策略 Validation -> PortfolioProposal / RiskAssessment
  -> 持有逻辑复核 / 将来另行获准的模拟与执行
```

- 硬失败不能被高分抵消；Research Score只是研究排序，不能混同Investment Score。
- priority、urgency、confidence分开；高分低置信度仍是低置信度。
- AI解释不能代替实际模型运行；实际运行应保留输入、来源、公式、参数、版本和截止时点。
- 不虚构“量化算出的价格”、胜率、最大亏损或持有期限。假设、计算观察、验证结果分开。
- 均线、MACD、KDJ、格兰维尔共享价格信息，不能重复计票或相乘成成功概率。
- 缺失、过期、失败、冲突保持可见，不填零、不填通过、不选择更早的有利结果冒充最新。
- 公告发生、披露、修订、获取与判断时刻分开；使用有时区的实际UTC时刻，处理夏令时。
- 原始响应、哈希和版本用于追溯，不是独立来源认证；同源网页/SDK不算两个独立证据。
- 无合格日历、状态和公司行动证据，不能把日历聚合叫完整交易所周/月K线。
- 未结束K线只是形成中；不能用收盘数据回填尾盘入场时刻，或猜测日内成交顺序。
- 策略/数据未准入时可以继续获准的软件开发，但不能据此升级实盘、PIT或生产状态。

## 四 七组技术与271

七组是研究分类，不是七套已验证盈利的自动策略。

| 组别 | 已有工程 | 重要缺口与解释 |
| --- | --- | --- |
| 改进海龟 | Donchian、量比、ATR、追踪/加仓几何 | 完整评估需要突破、量能、情绪、行业热度四确认；缺后两项不能拿价格观察代替 |
| 指标共振 | 趋势结构、动能家族及冲突诊断 | 不按指标数量投票，综合决策方法仍需验证 |
| MACD与KDJ | 参数化计算、交叉、预热保护；MACD柱为DIF-DEA，不乘二 | 超卖不等于见底；跨平台近零MACD差异仍未解决 |
| 大小市值 | 股本、市值及连续性证据检查 | 合格PIT市值、历史股票池及完整风格策略未完成 |
| 阴阳穿三线加均线 | SMA与蜡烛实体穿越事件 | 不用影线偷换实体；参数与交易效果未准入 |
| 启动状态与动态失效 | WATCH/ARMED/CONFIRMED/INVALIDATED/EXPIRED及结构/ATR参考 | 不是持仓感知止损或保证成交；状态还要结合方向与周期 |
| 格兰维尔 | 八类事件，区分延续/回踩与极端偏离回归 | 均值回归与趋势延续不能混成同方向确认 |

271是另一套待形式化方法：大趋势强、小回调弱不自动冲突，也不自动代表回调结束。
G1/D1、高低点序列、真突破、末期、动能1至10分、金K/信号K、T2等距、重试等完整定义仍待明确。
不得借同名网课或现有指标补写原规则；未定义就保持未评估。
“七加一”是另一项用户暂缓的要求，不要与271混淆。
见 [271登记](proposals/technical-routing-and-271-v1.zh-CN.md)。

## 五 韩国交易员短线模型

原始资料是用户提供的中文视频截图，不是已审计原作者系统。逻辑是强势主题/龙头上涨、
短暂回调、临近收盘观察入场、次日迅速验证，再用短均线跟随退出。

- 选股：成交金额前50、排除ETF、新题材龙头、一年新高、120日线上、回避跌势。
- 起点与回调：上涨有力、阴线或十字星、收于MA5上，并检查机构买入和前高压力。
- “突破前整理”和“突破后回踩”是两个研究变体，不能混用。
- 纪律：不追无回调的连涨；次日不涨应按事先定义的时间/结构退出；延续时跟随MA5。
- “高位5倍量”、高位、比较分母、盘中/收盘确认、次日最晚时间等尚需精确定义。

500亿韩元是50,000,000,000 KRW的成交金额，不是股数。不同市场要分别校准币种、股票池、
金额/分位数、点差与深度，不能简单按汇率照搬。没有完整同期截面不能认证全市场前50。

当前 `research/korean_pullback.py` 只提供手动观察，复用已有指标及统一RESEARCH/WATCH Signal，
强度为0；`config/research/korean_pullback.toml`保持disabled。显式activity附件可展示声明池排名
和各类资金证据，未认证身份或准入策略。尾盘回放、精确状态机、费用、跳空、样本外和真实成交
约束未完成，不能称为可实盘短线选股器。见 [规则档案](korean-pullback-short-term-v0.zh-CN.md)。

## 六 成交额与机构外资能力

| 证据 | 已有能力 | 不能推断 |
| --- | --- | --- |
| 报告成交额 | 对完整且一致的声明股票池做竞争排名，处理并列/缺失/冲突/过期 | 声明池不等于认证全市场；收盘价乘成交量不是报告成交额 |
| 大单/主力代理 | 显式读取Moomoo US/USD JSON导出的一种规模流量字段 | 大单不能证明机构或外资身份；重叠字段不累加 |
| 机构/外资净买卖 | 通用模型分别保存来源、定义、单位、窗口和可得时间 | 真实分类资金源仍未接通，不能说已知道今天谁在买 |
| SEC 13F | 读取两份显式原始13F-HR信息表，比较同一声明管理人、CUSIP、股类的单行股数 | 季度披露股数变化不是当日净买入、交易金额或外资流入 |

13F不把未披露当零；重复/共享管理行、期权、本金、过期及不支持的修订形式保留阻断。
元数据是调用方声明，封面/索引认证、最新修订链、证券映射、公司行动及全市场管理人覆盖
尚未核验。外资和机构可能重叠，不能把两者相加。新下载不使旧报告期变新鲜。

源码：`data/market_activity.py`、`data/providers/moomoo_activity.py`、
`data/providers/sec_13f_activity.py`。后者截至基线有一项真实Windows文件输入回归失败，
不能把Mac通过或Windows纯演示通过说成实际文件模式已兼容。
见 [资金证据边界](market-activity-observations-2026-12-04.md)。

## 七 技术实现地图

| 路径，默认相对 `src/tong_quant/` | 职责 |
| --- | --- |
| `domain/`、`core/` | Instrument、Bar、Signal、枚举、时钟、安全和基础接口 |
| `data/providers/`、`data/normalization/` | 提供商隔离、原始数据与有限格式适配 |
| `data/storage/`、`data/artifacts.py` | SQLite、迁移、原文/缓存、版本与血缘、备份恢复工具 |
| `data/*inputs.py`、证据/刷新模块 | 固定时点只读重建、来源/单位/期间/修订核对、刷新账本和恢复保护 |
| `markets/` | 市场规则、日历及能力边界；SSE主板是限定试点，不覆盖全部A股板块 |
| `screening/`、`market_regime/` | 硬筛、研究队列、排序、市场状态与置信度 |
| `research/` | ResearchContext、ResearchModule、引擎、统一ResearchReport、论点与投资评估 |
| `research/technical/`、`research/trend/` | 指标、技术事件和趋势观察；以实际文件为准 |
| `validation/` | 验证合同、数据快照、时间划分、历史重建和验证报告，不是订单级回测 |
| `portfolio/`、`risk/` | 研究型组合提案和风险评估，风险有最终否决权 |
| `notifications/` | 研究产物的outbox、去重和渠道适配，默认关闭，不消费订单 |
| `application/`、仓库根目录的 `scripts/` | 只读JSON/中文摘要、持仓备注复核、教授展示与检查入口 |
| `strategies/`、`ai/`、`events/` | 仍有占位/扩展接口，不能当作已完成的策略插件或新闻情绪引擎 |
| `execution/` | 订单模型只能在本层定义；现有guard/readiness边界不等于完整下单实现 |

以 `research/models.py` 的ResearchReport为唯一正式研究报告，不新增平行报告模型。
已有Portfolio/Risk/Notification合同不等于账户分配、模拟成交或实盘批准。

数据链保留原文、来源引用、血缘、版本、抓取/可得时刻和失效原因；SQLite更新须考虑
事务、重试、并发、文件与数据库一致性、迁移及恢复。不要绕开现有服务直接另建规范化仓库。

教授界面是已有结果的只读离线HTML快照，支持证据/架构和合成复现展示；不是实时全市场终端。
`scripts/export_academic_showcase.py` 的真实样本导出需要另行保留的私有数据库和原文，
仅克隆GitHub不能恢复这些样本。

## 八 当前可运行与尚未验收

已经存在：分层框架、配置/存储/迁移、采集与证据工具、筛选队列、研究报告及存储、
技术与多周期观察、有限原生财务/申报核对、验证/历史重建、组合/风险研究产物、
通知outbox、只读摘要和展示、韩国短线观察、成交额/资金证据及13F供给表解析。

仍未完成：合格全市场/全行业来源、历史股票池与公司行动连续性、正式财务评分/论点的全链条
准入、真实机构/外资分类源、完整分钟策略、策略注册加载/联合长短线评估、含成本成交回放、
时间外/分市场/分阶段验证、完整恢复与常驻部署、Paper账本及券商实盘认证。

R1至R6仍是规则口径、合格数据、真实研究链、策略验证、统一入口、部署恢复的部分交付，
不能用工程通过率改成整体验收。`WP-RESEARCH-005`和`WP-LAUNCH-001`保持ready，
不等于accepted；Paper/Broker包仍planned。治理允许将来受控模拟/沙盒，不代表现在已实现。

## 九 实际测试和跨平台问题

以下都是指定基线的结果，不能替代下一提交的验证。

| 环境/检查 | 已观察结果 |
| --- | --- |
| 本机Mac隔离候选，198ddf8对应源码 | 5,789 passed、6 skipped；Ruff、337文件mypy、194项治理、wheel隔离安装与包外调用通过 |
| GitHub Windows专项，CI第60轮 | 506 passed、7 failed；离线入口通过；其中1项是13F显式文件模式，另6项是期间摘要差异 |
| GitHub Linux全量，同轮 | 5,783 passed、6 failed、6 skipped；Ruff、治理、wheel构建/安装/包外调用通过 |
| 两端单独数值参照 | 各49 passed，不抵消整个作业失败 |
| Linux mypy | 2项no-any-return：`data/providers/cninfo.py:187`、`data/normalization/akshare.py:701` |

[CI第60轮原始记录](https://github.com/TONGResearch/tong-quant-framework/actions/runs/47656764300)。
Windows job为146104889801，Linux job为146104889853；本次已核对日志，而非推定成功。

六项期间差异涉及MACD约1e-14级近零符号，能改变交叉/动能家族/综合标签，并非纯序列化噪声。
单独的Decimal34参照是对照工具，未替换默认算法。不能改黄金预期值、加容差或跳过失败来变绿。
真实Windows文件读取失败的根因尚未隔离；不要通过移除文件身份/防链接检查“修复”。
Linux使用的mypy/pandas-stubs等与本机解析版本不同；类型错误要单独复现，不能直接归咎于硬件。

## 十 Claude 首次接手流程

1. 确认仓库、分支、当前HEAD、远端和脏工作区；保留他人的改动。
2. 读治理四件套和本文，再读对应规则/数据专题；一次推进一个ready工作包。
3. 建立本机Python 3.12环境，核对平台依赖；不复制另一台设备的 `.venv`。
4. 先运行离线演示和相关专项，再按变更风险运行全套质量/回归及独立审查。
5. 给出实际通过、失败、跳过、未执行及来源/策略缺口；不从Mac结果推断Windows成功。
6. 只提交明确选定的代码、配置、测试、文档；非强制推送当前对应分支，并核对远端SHA。

Mac示例，均在仓库根目录：

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m tong_quant status --project-root .
.venv/bin/python scripts/inspect_market_activity.py --demo
.venv/bin/python scripts/inspect_sec13f_holdings.py --demo
.venv/bin/python scripts/inspect_macd_reference.py --demo
.venv/bin/python scripts/verify_academic_reproduction.py
.venv/bin/python scripts/check_project_governance.py
.venv/bin/pytest
.venv/bin/ruff check .
.venv/bin/mypy src scripts
git diff --check
```

Windows示例，在PowerShell运行：

```powershell
git clone --branch codex/wp-launch-001-hardening https://github.com/TONGResearch/tong-quant-framework.git TongQuant
cd TongQuant
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,windows]"
.\.venv\Scripts\python.exe -m tong_quant status --project-root .
.\.venv\Scripts\python.exe scripts/inspect_market_activity.py --demo
.\.venv\Scripts\python.exe scripts/inspect_sec13f_holdings.py --demo
.\.venv\Scripts\python.exe scripts/inspect_macd_reference.py --demo
.\.venv\Scripts\python.exe scripts/verify_academic_reproduction.py
.\.venv\Scripts\python.exe scripts/check_project_governance.py
```

Windows的tzdata额外依赖解决IANA时区数据供应，不修复全部兼容性，也不构成平台哈希锁验收。
只运行 `--demo` 通过不足以覆盖文件输入；完整说明见 [Windows研究指南](windows-research-2026-12-04.zh-CN.md)。

## 十一 新策略接入方式

先明确市场、资产、策略版本、持有期限、规则、输入、可见时刻、风险与退出；再补原始来源适配。
复用Instrument/Bar/Signal、已有指标、ResearchModule、ResearchReport和Validation合同。
保留原策略、中长线背景和组合敞口各自结果；用合成边界、因果回放、成本、样本外和消融验证。
通过相应门槛后再考虑正式报告/展示/调度、Paper，实盘另行授权。

清晰日线规则且数据齐备，可以较快完成研究代码接入；新盘口、分钟资金或新市场需要额外工程。
教授页面、可复用接口和已实现验证合同，并不意味着自然语言策略可以直接部署成交。

## 十二 后续优先级

1. 复现13F Windows文件读取失败；保留安全约束，补跨平台和替换竞态测试，再看真实Windows结果。
2. 单独核对两项远端类型错误，以及MACD跨平台数值政策；不混入策略调参，不静默重写历史结果。
3. 分市场确定机构/外资分类定义、合法数据权限、原始单位、发布时刻、修订、历史覆盖和重叠关系。
4. 经现有证据合同接通最小只读真实数据源；补13F封面/索引绑定、修订和公司行动，不把它改成日流。
5. 冻结韩国短线各研究变体的精确定义，校准成交额/股票池和尾盘因果数据，再做含成本时间外对照。
6. 完善真实基本面、估值、重大新闻、持有论点和正式研究链，推进可复用新策略接入与只读展示。
7. 并行补齐恢复与运行证据；最后才按依赖考虑Paper/券商。不能停留在看盘，也不能跳数据和策略门槛。

新闻研究须覆盖实仓及明确关注标的的财报/指引、订单、融资、产品、监管/诉讼及有传导的宏观事件。
原文优先、发生/报道/获取时刻分开、同一事件去重；缺原文就标明，不能写成没有新闻。
定时聊天巡检与工程推进是分开的任务，不等于项目内实时行情或通知已启用。
不要在未知实际持仓、购买力、费用、汇率和未结订单时给可执行交易数量。

## 十三 隐私和发布规则

GitHub只交付代码、配置、测试、文档和明确合成样例；不是私有研究数据的备份。
账户、持仓、券商导出、真实原文缓存、数据库、日志、凭据、IDE和虚拟环境不随代码发布。
不要向Claude索要/转交密码、令牌或私钥；原始数据库与外部原文需另行获准的加密共保留恢复。
禁止 `git add .`、重置他人改动、强推、自动变基、回填披露时间或制造高可信标签。
新发布提交使用与账号相符的GitHub noreply身份，不关闭邮箱隐私保护。
聊天中的买入意向、限价、撤单不是成交；仓位更新只依据用户明确确认，并保留确认日期。

## 十四 Mac 与 Windows 建议

本机已核实为Apple M2、8核CPU、8GB系统内存。当前Python/pandas/SQLite/规则研究没有
启用PyTorch、CUDA或其他GPU路径；RTX 4060不会自动加速这些代码，也不会提高策略有效性。
M2可以继续承担当前开发、日线/周月线计算、资料处理与适量标的研究；8GB是后续大数据和并行的限制。

用户另有RTX 4060 8GB笔记本，但其CPU、系统内存、SSD与功耗尚未核实。若系统内存更大，
大截面/分钟数据和并行任务可能受益；若未来明确引入CUDA训练或本地推理，可考虑让Windows做计算节点。
8GB显存不等于8GB系统内存，也不保证大模型或深度学习任务能装下。
Apple平台也有PyTorch MPS后端，但它不是现有框架功能；不能为加速未经审查地降精度或改变公式。

当前建议保留Mac主开发，Windows先做独立拉取与兼容复现。未跑相同任务的双机基准前，
不承诺迁移快几倍。对比同commit、相同合成输入与配置，至少重复三次记录耗时、峰值内存、
失败率和输出一致性；下载/网络时间与计算时间分开。先正确，再判断是否值得迁移。

官方参考：[PyTorch MPS](https://docs.pytorch.org/docs/2.15/notes/mps.html)、
[NVIDIA RTX 40笔记本规格](https://www.nvidia.com/en-us/geforce/laptops/40-series/)。

## 十五 可直接交给 Claude 的接手要求

请基于这个仓库继续Tong Quant，不重建平行框架。先核对实际HEAD、治理和测试结果，
区分已实现、未验证、未部署、缺数据。当前以只读研究和机构/外资证据、韩国短线验证为重点。
保留用户的跨周期选股及组合风险缓冲思想，不把偏好改写成保证收益或自动长期接盘规则。
先列出本轮明确工作范围、采用已有合同、测试与验收条件，再实现小而完整的增量。
不要伪造数据、量化结果、当前行情或平台成功，不放宽PIT/风险/执行限制；每轮说明实际改动和剩余缺口。

其他入口：[现有跨设备交接](PROJECT_HANDOFF.zh-CN.md)、[架构](architecture.md)、
[AI与独立运行边界](ai-assisted-and-independent-operation.zh-CN.md)、
[工作包](work-packages/wp-research-005.md)。
