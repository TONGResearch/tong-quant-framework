# Windows 研究调用与 GitHub 交付

2026-12-04，WP-RESEARCH-005。当前交付重点是审查代码可跨设备拉取调用，不要求先在
Mac 常驻部署。它不是已上线的云端接口，也不表示完整系统或策略已经验收。

## 初次使用

需要 Git 和 CPython 3.12。以下在 PowerShell 中执行，不需要修改执行策略或激活脚本。
使用当前研究分支，不能默认 main 已包含这些增量。

```powershell
git clone --branch codex/wp-launch-001-hardening https://github.com/TONGResearch/tong-quant-framework.git TongQuant
cd TongQuant
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev,windows]"
.\.venv\Scripts\python.exe -m tong_quant status --project-root .
.\.venv\Scripts\python.exe scripts/inspect_market_activity.py --demo
.\.venv\Scripts\python.exe scripts/verify_academic_reproduction.py
```

`windows` 额外依赖提供 tzdata，避免依赖 Windows 通常没有的系统 IANA 时区库。
时区规则缺失不能用固定时差替代。不要复制 Mac 的 .venv 或把 Mac 原生依赖锁作为
Windows 安装验证。当前 Windows 依赖由该设备解析，尚无 Windows 专用哈希锁验收。

`status` 应保留 execution/notification disabled。两个演示仅使用合成数据；运行成功
说明相应计算/输入保护可以复现，不证明真实数据、选股胜率或实盘能力。

## 成交额与大单导出检查

`inspect_market_activity.py` 只读取明确给定的 US/USD JSON 行列表，不连接券商或网络，
不写输出文件、不改原导出、不下单。导出文件放在设备私有目录，不能提交到公开仓库。
显式提供股票池与全部时点；没有完整指定池覆盖或数据过期时，输出不会给有效排名。
股票池清单哈希只是调用方声明，不是全市场资格认证。

示例参数格式如下。时间只是语法示例，必须使用该文件真实的窗口、获取和判断时点，
不能将下载后的数据回填成当时已经可见的记录。

```powershell
.\.venv\Scripts\python.exe scripts/inspect_market_activity.py --snapshot "$env:USERPROFILE\Documents\TongQuantPrivate\snapshot.json" --symbols AAA BBB --symbol AAA --window-start "2026-12-03T14:30:00+00:00" --window-end "2026-12-03T21:00:00+00:00" --captured-at "2026-12-03T21:00:01+00:00" --as-of "2026-12-03T21:00:01+00:00" --session regular --max-age-seconds 300
```

每行至少包含 `code`、`update_time`、`turnover`；代码形如 US.AAA，时钟使用源数据美东
时间。金额 null 保留未知，不按价格乘成交量补齐。可选 `--order-flow PATH` 必须同时
给 `--flow-field big_in_flow` 和 `--flow-period intraday` 等合法组合；需要对应的原始
起点与实时有效时间。大单只是代理，不会自动变成机构/外资确认买入。

输出包含实际采用的币种、窗口、判断时点、输入绑定和分类状态。所有结果仍是
OBSERVATION_ONLY，供应文件不等于验证过的市场事实。真实机构/外资来源尚未接通。
完整证据边界见 [成交与投资者证据](market-activity-observations-2026-12-04.md)。

## 更新与检查

### 12月7日核对的最新实际结果

198ddf8对应的[CI第60轮](https://github.com/TONGResearch/tong-quant-framework/actions/runs/47656764300)
已失败：Windows专项506通过、7失败，其中13F显式文件模式1项失败，另外6项为既有
期间摘要差异；离线演示通过不能证明真实文件输入已兼容。Linux全量5783通过、
6失败、6跳过；mypy另有CNInfo/AKShare日期读取器的2项no-any-return错误。
两端各49项独立数值参照通过，Linux的Ruff、治理、构建/安装/包外检查通过，但整个作业仍失败。
此次交接文档不修复这些问题；下方较早“待观察”属于历史。详见[Claude交接](CLAUDE_HANDOFF.zh-CN.md)。

### 13F 机构持仓读取（12月6日）

新增入口能读取显式提供的两份 SEC 13F 信息表 XML，并比较同一申报管理人、CUSIP
和股类的持股数量。它不是当日机构资金流：股数变化也可能涉及拆股、转移、修订等，
不能换算成买入金额或外资净买入。未披露不等于零；重复行、共享管理、过期数据会
保留缺口，期权和债券本金不计作普通股。全部数据/策略/交易资格仍未放行。

```powershell
.\.venv\Scripts\python.exe scripts/inspect_sec13f_holdings.py --demo
.\.venv\Scripts\python.exe -m pytest tests/test_sec13f_activity.py tests/test_sec13f_activity_cli.py
.\.venv\Scripts\python.exe scripts/inspect_sec13f_holdings.py --previous-table "$env:USERPROFILE\Documents\TongQuantPrivate\old.xml" --current-table "$env:USERPROFILE\Documents\TongQuantPrivate\current.xml" --declarations "$env:USERPROFILE\Documents\TongQuantPrivate\declarations.json"
```

声明文件结构如下，仅为合成语法示例，不是真实申报。真实使用时必须填写所选原文
及实际时刻，不能把当前下载回填成历史已可用。元数据尚未与申报封面/SEC索引认证，
也未核对最新修订；不支持 13F-HR/A，不能因此忽略已知修订来使用原始申报。

```json
{
  "previous": {
    "manager_cik": "0000000001", "accession": "0000000001-26-000001",
    "report_period": "2026-06-30", "accepted_at": "2026-08-14T00:00:00+00:00",
    "captured_at": "2026-08-15T00:00:00+00:00", "form": "13F-HR"
  },
  "current": {
    "manager_cik": "0000000001", "accession": "0000000001-26-000002",
    "report_period": "2026-09-30", "accepted_at": "2026-11-16T00:00:00+00:00",
    "captured_at": "2026-11-17T00:00:00+00:00", "form": "13F-HR"
  },
  "cusip": "000000AA1", "title_of_class": "COM",
  "as_of": "2026-11-17T00:00:00+00:00", "max_report_age_days": 120
}
```

120天只是调用方演示参数，未经策略校准；过期按报告期而不是下载时间判断。
该入口不写文件、不连接网络或券商，不自动附加到韩国短线策略。真实机构/外资
逐日分类数据源、修订链和市场覆盖仍需接入核验，不能以本演示代替。

### 12月5日实际结果与检查隔离

088c22e 对应的 [CI第58轮](https://github.com/TONGResearch/tong-quant-framework/actions/runs/47487152142)
已经返回：Windows研究专项411项通过、6项失败；Linux全量5687项通过、6项失败、
6项跳过。两端单独执行的数值参照测试均49项通过。旧算法的6项差异没有修复，
不能把独立参照通过说成整个检查或系统通过。

原Linux流程在测试失败后跳过了代码质量、类型、治理和安装包检查，这些项目不能
当成已通过。本次调整让独立检查在依赖安装成功、任务未取消时继续；安装包安装
依赖构建成功，包外调用依赖隔离安装成功。任何失败仍保留，不使用忽略错误。
新流程的真实Windows/Linux运行仍待验证，本地配置文本测试不能代替它。
下方旧提交的“待验证”说明保留为历史；以本段的实际提交和结果区分，不升级验收。

### MACD 跨平台对照入口（12月5日）

5e1acfc 的实际 Linux 与扩展 Windows 检查均剩6项失败；相同输入的约1e-14级
MACD差异会改变方向和综合判断，并非只是输出指纹不同。旧公式和预期值保留。
新增入口是单独的固定34位精度十进制参考方法，不代表旧问题已修复或策略已验证：

```powershell
.\.venv\Scripts\python.exe scripts/inspect_macd_reference.py --demo
.\.venv\Scripts\python.exe -m pytest tests/test_macd_reference.py
```

也可用 `--input PATH` 明确读取私有JSON文件，例如：
`{"closes":["100.01","100.02"],"fast":12,"slow":26,"signal":9}`。
示例只有2个价格，会明确显示历史不足；默认至少35个观测。价格必须是十进制字符串，
不接受JSON浮点数。文件不上传，不连接行情或券商，不写数据、不下单。
输出并列保留旧结果、参考结果及分歧；参考指纹不包含旧平台相关浮点结果。
固定精度不是数学绝对精确，也没有自动制定零附近的中性区间。新CI独立步骤即使
通过，也不能抵消原有失败或证明完整系统跨平台验收。

12月5日核对：ede9ff5 的原 Windows 专项通过，但 Ubuntu 全量检查有8项失败。
其中两项是错误时间戳测试构造受本机时区影响；另外六项是日周月摘要指纹差异，
原因未确认，不能据 Mac 通过就改写预期值。后续 Windows 专项扩大到以下三个测试
模块；新的远端结果未观察前仍属待验证。运行通过不等于整个系统或策略已验收。

先确认本地没有需要保留的未提交修改，再使用非强制拉取；冲突时停下来处理，不能
用 reset/强推覆盖另一台设备的工作。

```powershell
git fetch origin
git switch codex/wp-launch-001-hardening
git pull --ff-only origin codex/wp-launch-001-hardening
.\.venv\Scripts\python.exe -m pip install -e ".[dev,windows]"
.\.venv\Scripts\python.exe -m pytest tests/test_market_activity.py tests/test_market_activity_cli.py tests/test_korean_pullback.py tests/test_academic_verification.py tests/test_equity_period_changes.py tests/test_global_document_reviews.py tests/test_global_ratio_reviews.py
```

GitHub 新增 windows-2025/Python3.12 的限定研究检查，强制使用 tzdata 而非系统时区。
保留 Ubuntu 全量测试。Windows 检查只覆盖这些入口/研究用例，不是整个仓库的 Windows
验收。实际运行尚未完成时必须标明 pending，不能从 Mac 的测试通过推出 Windows 通过。

## 不随代码同步的内容

私人数据、原始公告/行情、账户持仓、数据库、密钥、.env、缓存、日志和 IDE 文件。
合法数据获取、设备本地配置、证据/PIT/OOS验证和将来部署/恢复仍需独立完成。
应用中的工程推进每4小时一次、GitHub审查同步每天马来西亚时间06:00；这仍依赖该
任务主机和应用可用，不是 GitHub 在云端自动继续开发或跟踪账户。

参考：[Python 时区数据说明](https://docs.python.org/3/library/zoneinfo.html#data-sources)、
[GitHub 官方运行镜像](https://github.com/actions/runner-images#available-images)。
