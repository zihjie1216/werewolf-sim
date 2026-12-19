# results.csv 欄位說明
共 390 列,每列一個設定,每格 20,000 場。

| 欄位 | 意思 |
|---|---|
| scenario | skills = 有技能;plain = 白板對照;sens = 預言家參數敏感度 |
| n_players | 人數(6、9、12) |
| q | 好人推理能力,0 到 1 |
| tau | 有查殺時,好人投該狼的機率 |
| w_seer | 狼人刀已公開預言家的權重(1 = 與其他好人相同) |
| games | 該格模擬場數 |
| seed | 亂數種子,由 `scenario|n|q|tau|w_seer` 字串用固定公式算出 |
| good_win_rate | 好人勝率 |
| ci_low、ci_high | Wilson 95% 信賴區間 |
| mean_days | 平均遊戲天數 |
| end_wolves_out、end_civ_out、end_gods_out | 結束原因場數:狼全出局、民全死、神全死 |
