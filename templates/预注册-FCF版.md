# 预注册（FCF 版）· G1 复合封装便携存储样机

> 本模板是 [garden-fcf](https://github.com/yimeng2026/garden-fcf)
> `falsifiable-claim-v1` schema 的 G1 线预填版：把本线主指标与零模型
> 预填为机器可读格式；提交前删除未用字段、写定占位门槛。

```json
{
 "claim_id": "G1-enclosure-thermal-e2",
 "statement": "复合封装外壳在合成热源等价标定下，稳态热阻相对原装基线的变化可控，且分级跌落后全盘 SHA-256 校验通过",
 "main_metric": {
  "name": "稳态热阻 R_th 与跌落后数据校验通过率",
  "direction": "lower_better",
  "threshold": "R_th ≤ 基线×1.0（占位）；校验通过率 100%"
 },
 "zero_model": {
  "type": "other",
  "definition": "原装外壳基线（同功耗、同测点、同姿态与地面）",
  "params": {
   "baseline_runs": 3
  }
 },
 "stop_conditions": [
  "热学方案使器件温度超规格",
  "跌落后数据校验失败率高于基线"
 ],
 "research_phase": "Confirmatory",
 "verdict": "未运行",
 "evidence": [
  {
   "name": "占位（实测未开始）",
   "sha256": "0000000000000000000000000000000000000000000000000000000000000000"
  }
 ]
}
```

## 使用规则
1. 提交（commit）即锁定；判定只对照本 JSON。
2. Exploratory 阶段数据不得用于阶段门晋级或专利实施例。
3. 判 null 结果同步登记到 garden-null-registry（H9）。
