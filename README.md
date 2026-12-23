# Agent Business Workflow｜发给你的 Dot 一键体检与训练业务流程

一套面向 **Dot** 以及所有支持网页读取 / `SKILL.md` 的 AI Agent 的**通用业务执行与训练手册**。

不管你要做的是 **BOSS直聘谈合作、智联/猎聘/前程无忧找工作、自由职业接单、社群/邮件拓展客户，还是参加官方有奖活动**——不需要先懂代码或改模板，**直接把这个仓库地址发给你的 Dot**，它就会自动：

1. 帮你做一次**缺口体检**（已有什么 / 缺什么 / 怎么补）；
2. **一次只问 3～5 个最关键的问题**，不甩长问卷；
3. 按你的具体业务和平台生成专属配置与话术边界；
4. 在后续运行中把你的每一次纠偏沉淀进长期规则，越训越顺手。

> [!IMPORTANT]
> **给 Dot / AI Agent 的直接指令（先读这一段）**
>
> 如果用户把本仓库地址发给你，请你**先读取 [DOT_START_HERE.md](DOT_START_HERE.md)**（单文件已汇总完整体检表、提问脚本、4 大业务场景预设、任意新平台映射卡、纠偏闭环与合规边界；需要细分细则时再按 [llms.txt](llms.txt) 读取 `skills/independent-business-operator/references/`）。
> 读完后**不要泛泛复述文档，也不要立刻替用户对外发消息**；请结合你已经掌握的用户背景与历史对话，直接输出：**「已确认 / 缺什么 / 怎么补」三栏体检表 + 3～5 个最关键的追问**。

---

## 最快用法（直接复制发给你的 Dot）

> 你读一下这个地址：`https://github.com/junhez9945-art/agent-business-workflow`（优先看里面的 `DOT_START_HERE.md`）。  
> 结合你现在已经知道我的情况和正在跑的任务，直接告诉我：  
> 1. 缺什么信息、材料或权限；  
> 2. 分别怎么补最省事；  
> 3. 按我现在要做的事（比如：智联找工作 / BOSS 谈合作 / 自由职业接单 / 参加官方活动），流程和规矩应该怎么改。  
> 一次最多问我 5 个最关键的问题，先不要对外发任何消息。

---

## 能套哪些业务？（不绑死单一平台）

| 业务场景 | 典型平台示例 | 核心目标 | 体检重点 |
| :--- | :--- | :--- | :--- |
| **求职找工作** | BOSS直聘、智联招聘、前程无忧、猎聘、牛客、LinkedIn | 面试邀约 / Offer | 岗位匹配、简历版本防误发、薪资/城市/到岗、禁编造履历 |
| **谈合作 / 商务 BD** | 招聘平台外包、脉脉、行业社群、邮件、社媒私信 | 有效需求 → 确认合作 | 服务边界、作品集/案例、报价与合同权限、结算周期 |
| **自由职业接单 / 小服务** | 各类接单/兼职平台、私域、社群 | 有偿试单 → 实际到账 | 最小交付包、格式与修改轮次、是否允许 AI 演示 |
| **官方有奖活动 / 征集** | 创作者后台、开发者社区、品牌赛事、开源活动 | 正式收稿 → 实际领奖 | 官方链接核验、截止时间、AI 与版权限制、奖励分类 |
| **任意其他平台/业务** | 闲鱼、小红书、线下本地服务、客户回访等 | 由你定义 | 套用「任意新平台 4 问映射卡」即可扩展 |

完整流程闭环：

```mermaid
flowchart LR
    A["发仓库地址给 Dot"] --> B["缺口体检（已确认 / 缺什么 / 怎么补）"]
    B --> C["按业务选预设（求职 / 合作 / 接单 / 活动）"]
    C --> D["生成私人配置与授权边界"]
    D --> E["恢复 → 跟进 → 拓新 → 核验结果"]
    E --> F["主人纠偏 → 写入禁忌表（越训越稳）"]
    F --> E
```

---

## 仓库结构

```text
agent-business-workflow/
├── README.md                          # 首页入口与复制即用指令
├── DOT_START_HERE.md                  # 单文件全量启动包（只读 1 份也能跑通体检与训练）
├── llms.txt                           # AI Agent 自动索引文件
├── LICENSE                            # MIT 开源许可证
├── .gitignore                         # 防误传私人配置、真实流水、简历与作品集
├── .gitattributes                     # 统一 LF 换行
├── examples/
│   └── sample-events.jsonl            # 纯合成示例流水（可直接试跑统计脚本）
├── .github/workflows/ci.yml           # 自动单元测试与示例校验
└── skills/independent-business-operator/
    ├── SKILL.md                       # 标准 Agent Skill 主定义
    ├── assets/
    │   ├── operator-config.example.yaml  # 私人配置模板（默认无发送授权）
    │   └── training-log.example.md       # Dot 纠偏记录与场景禁忌表模板
    ├── references/
    │   ├── onboarding-audit.md        # 缺口体检表、分层提问脚本与上线验收
    │   ├── scenarios.md               # 4 大业务场景预设 + 任意新平台 4 问映射卡
    │   ├── outreach.md                # 自然短句沟通、多场景示例与材料防误发
    │   ├── activity-hunter.md         # 官方有奖活动核验、排序与状态机
    │   └── operations.md              # 调度、复盘模板、纠偏沉淀与流水口径
    └── scripts/
        ├── audit_ledger.py            # 可选：离线 JSONL 流水审计脚本
        └── test_audit_ledger.py       # 合成数据单元测试
```

---

## 两种进阶用法（可选，不懂代码可跳过）

### 1. 作为标准 `SKILL.md` 安装
将 `skills/independent-business-operator` 整夹复制到支持 `SKILL.md` 的 Agent 技能目录中，并依据 `assets/operator-config.example.yaml` 在本地建立**私人配置**（切勿提交到公开仓库）。

### 2. 可选的离线流水审计脚本
不访问网络、不发消息、不上传文件，仅用于把真实发生的事件（`JSONL`）去重统计，避免把「筛选/草稿/发送请求」误算成「已送达/已收款」。

- 环境要求：**Python 3.9+**（Windows 若报 `ZoneInfoNotFoundError`，请先运行 `pip install tzdata`；命令里的 `python3` 在 Windows 上通常写作 `python`）。

```bash
# 用自带纯合成示例试跑（可直接验证）
python3 skills/independent-business-operator/scripts/audit_ledger.py examples/sample-events.jsonl

# 按指定日期和时区统计当天
python3 skills/independent-business-operator/scripts/audit_ledger.py examples/sample-events.jsonl --date 2030-01-02 --timezone Asia/Shanghai

# 运行单元测试
python3 skills/independent-business-operator/scripts/test_audit_ledger.py
# 或从仓库根目录使用 unittest discover
python3 -m unittest discover -s skills/independent-business-operator/scripts
```

> 说明：脚本校验格式、唯一 ID、冲突、币种金额与日期归属，**不**校验外部凭证真伪，也**不**强制拦截前置状态顺序（例如允许预付款场景），且暂不含退款/撤单等逆向冲销事件；详见 [operations.md](skills/independent-business-operator/references/operations.md)。

---

## 隐私与合规边界

- 本仓库**全部示例均为虚构/合成数据**，不含任何真实业绩、客户、账号或个人材料。
- 请勿把你填好的配置、真实流水、简历、作品集、客户聊天截图或联系方式提交到公开仓库或 Issue。
- 本流程不是自动群发器：**不规避平台风控、验证码或访问限制，不伪造履历/案例/互动，不擅自报价、接单、签合同、付费或公开隐私**。平台条款与用户当前授权永远优先，不保证面试、订单、奖项或收入。

## 相关技能合集

更多 Dot / AI Agent 开源技能见总导航：[junhez-agent-skills](https://github.com/junhez9945-art/junhez-agent-skills)。

## 许可证

[MIT License](LICENSE) © 2026 junhez9945-art
