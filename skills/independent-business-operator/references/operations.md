# 调度、纠偏沉淀、复盘与流水口径

## 可重复而不中断

- 用可查看/暂停/更新的定时安排替代口头“会一直运行”。根据用户时区、工作时段、授权频率和平台限频设置。实际运行时不要补记错过的批次。
- 每轮：读待办、去重账本与 `training-log.md` 最近纠偏 → 优先有效回复 → 一对一拓新 → 回查重要回复 → 更新流水。每轮数量是目标，不是突破平台规则的理由；平台限频就停止新发，改做允许的跟进或准备。
- 任务类型并行调度，但明确每个平台、账号、任务的负责者与用途标签。不挪用其他 Agent 正在做的工作，不重复沟通同一个主体。
- 用户纠正后**必须同步三处**：更新私人配置 `operator-config.yaml`、更新定时任务指令、往私人 [training-log.example.md](../assets/training-log.example.md)（复制为 `training-log.md`）追加 1 行并标明适用场景/平台（防串台）。暂停只暂停，不删除原历史、证明、模板与联系人；恢复时从现有会话与记录开始。
- 连续低转化：区分候选不足、平台限制、开场不匹配、未及时回、材料不合适、薪资/价格不匹配、无法交付、结算不明确，针对瓶颈调整；不盲目加大发送量。

## 每日复盘模板

| 指标 | 实际 | 备注 |
| :--- | ---: | :--- |
| 筛选去重的合格候选 | | 不计为已联系 |
| 真实新首聊送达 | | 同一主体/项目只计一次 |
| 个性化介绍送达 | | 默认招呼和补介绍不算两家 |
| 跟进的旧会话 | | 另计，不算拓新 |
| 有效回复 | | 具体需求、岗位匹配、材料或预算意向 |
| 材料共享请求 / 已交付 | | 分开记录（简历/作品集防误发） |
| 确认的面试邀约或订单 | | 报价/意向不算 |
| 交付 / 验收（或面试完成 / Offer） | | 分开 |
| 实际到账及币种 | | 实收，不是合同金额 |
| 活动发现 / 官方收稿 / 获奖 / 领取 | | 分开，奖励分类 |
| 阻塞、新纠偏与下轮措施 | | 记录原因、场景与负责人 |

私下汇报重要线索：主体、真实需求/岗位、确认的价格或条件、已发什么、下一步；未知明确标注待确认。只汇报有效变化或用户必须决策的事项，不重复发无变化消息。

## 可选 JSONL 流水格式与脚本边界

JSON Lines，每行一个事件，对应一次实际状态变化：
- 全局唯一 `event_id`；
- `opportunity_id` 为去重后稳定的主体/项目/活动 ID，不用联系人隐私作为公开 ID；
- `at`（含时区 ISO 8601 时间戳）、`type`、`evidence`（私人回执/账单的简短引用或可验证编号）。

支持类型：`qualified`、`first_contact_delivered`、`tailored_delivered`、`followup_delivered`、`effective_reply`、`portfolio_requested`、`portfolio_shared`、`order_confirmed`、`delivered`、`accepted`、`payment_received`、`activity_verified`、`activity_submitted`、`activity_approved`、`activity_won`、`reward_received`。

- 订单/收款分别带稳定 `order_id`、`payment_id`；收款需正数 `amount` 和三位大写 ASCII `currency`（如 `CNY` / `USD`）。
- 活动奖励带 `reward_id` 和 `reward_kind`（`cash` / `gift_card` / `points` / `item` / `traffic`）；仅 `cash` 计入现金奖励总额，绝不把积分、流量或礼品折算为现金。
- **统计口径说明**：
  - `FIRST` 类事件（`qualified` / `first_contact_delivered` / `tailored_delivered` / `portfolio_requested` / `portfolio_shared` / `activity_*`）按 `(type, opportunity_id)` 仅在最早日期计 1 次；
  - `ORDER` 类事件（`order_confirmed` / `delivered` / `accepted`）按 `(type, order_id)` 仅在最早日期计 1 次；
  - `followup_delivered` 与 `effective_reply` 按 **`(type, opportunity_id, local_day)`** 计次（同一商机同一天多次跟进计 1 次；跨天则每天各计 1 次），确保 **按日结果相加 === 总计结果**。
- **脚本校验边界**：`scripts/audit_ledger.py` 只负责离线校验格式、唯一 ID、重复冲突、币种金额与日期归属；**不**核验外部凭证真伪，**不**强制拦截前置状态顺序（例如支持预付款先于验收或订单确认记录的场景），且暂不含退款/撤单/未中奖等逆向事件类型。生产数据请先备份再审计，出现校验错误须人工核对，绝不自动篡改金额。
- 跨天重放保留全部历史；仅查单日加 `--date YYYY-MM-DD --timezone Asia/Shanghai`。测试示例见仓库根目录 `examples/sample-events.jsonl`。
