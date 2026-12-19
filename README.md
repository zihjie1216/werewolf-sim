# 狼人殺板子平衡模擬(第 23 組)

程式設計與統計軟體(115-1)期末專題。用蒙地卡羅模擬比較 6、9、12 人局狼人殺在不同「好人推理能力 q」下的好人勝率。

- 成果網站:https://infostat.nccu.edu.tw/StatSoft115/23/
- 版本:交件版本標籤 `final-v1.0`(commit SHA:**待填**)

## 成員與責任
| 成員 | 責任 |
|---|---|
| 蔡予晨(組長) | 與翁子捷共同:引擎與測試執行、R 精確解與圖表、實驗重跑與比對、網站、報告與簡報;手算 5 人局;主持使用者甲的試用 |
| 翁子捷 | 與蔡予晨共同:同上;手算 5 人局;主持使用者乙的試用 |

兩人都參與程式與文件,面對面一起進行並互相審查。各人的具體貢獻見 `docs/contributions.md`。

## 專案在做什麼
- 規則:狼人佔 1/3、屠邊勝利。6 人(預言家、女巫)、9 人(預言家、女巫、獵人)、12 人(預言家、女巫、獵人、守衛)。
- 模型:白天投票時,每位好人以機率 q 直接投中活著的狼人,否則亂投。q 是假設值,不是實測的玩家能力。
- 每個設定模擬 20,000 場,報告好人勝率與 Wilson 95% 信賴區間。公平範圍在跑實驗前定為好人勝率 45% 到 55%。

## 檔案
| 檔案 | 用途 |
|---|---|
| `engine.py` | 模擬引擎(`play_game`、`simulate`、`wilson`) |
| `tests.py` | 規則與基準測試 T01 到 T09 |
| `exact.py`、`exact.R` | 白板、全隨機情況的精確解(遞迴),用來驗證引擎 |
| `run_experiment.py` | 跑完整實驗(390 格),輸出 `results.csv` |
| `plot_results.R` | 讀 `results.csv`,畫 `figure1_win_vs_q.png`、`figure2_skills_vs_plain.png`,輸出 `balance_table.csv` |
| `build_site_data.py` | 把 `results.csv` 轉成網站用的 `assets/data.js` |
| `check_numbers.py` | 檢查文件裡的數字是否和 `results.csv` 一致(見 `docs/SKILL.md`) |
| `results.csv` | 實驗結果。欄位說明見 `docs/data_dictionary.md` |

## 環境
- Python 3.12 到 3.15 都測試過(Linux 與 Windows),只用標準函式庫,不需要安裝套件(`requirements.txt` 為空)。
- R 只用 base R。R 版本與 `sessionInfo()`:**待填**(請在自己的 R 執行 `sessionInfo()` 後貼到 `docs/sessionInfo.txt`)。
- Windows 畫圖用字型 Microsoft JhengHei;其他系統請改 `plot_results.R` 裡的字型名稱。

## 最小範例(約 1 秒)
```
python tests.py
```
預期輸出最後一行:
```
總結: {'T01': '通過', 'T02': '通過', ..., 'T09': '通過'}
```
```
python -c "import engine; print(engine.simulate(9, 0.2, 2000, 1))"
```
預期:9 人局 q=0.2,`p` 約 0.34(此例 2000 場、種子 1,得 0.3375,信賴區間約 0.317 到 0.359)。

## 完整重跑
全部檔案放在同一個資料夾,在該資料夾執行:
```
python tests.py            # 規則與基準測試
python run_experiment.py   # 約 1 分鐘(2 核心),輸出 results.csv
Rscript plot_results.R     # 圖與 balance_table.csv
python build_site_data.py results.csv assets/data.js
```
種子由設定字串算出,固定不變:同一份程式在不同電腦跑,`results.csv` 逐位元相同(Windows/Python 3.15 與 Linux/Python 3.12 已比對 390 格,無差異)。

## 已知問題與限制
- 參數與規則是假設。6 人預女板是自訂板子,6、12 人局由 9 人局外推。
- 模型沒有發言、警長、悍跳、自爆;預言家的查驗一定公開且被相信。
- 真人局好人會越推越準,模型的 q 是固定值。9 人局真人資料好人勝率 49.31%(FanLang-9),本模型 q=0.2 為 34.1%、q=0.35 為 48.6%;這是事後比對,沒有用來調參。
- 公平範圍以點估計判斷;例如 12 人局 q=0.45 的點估計 45.4% 在範圍內,但 95% 信賴區間(44.7% 到 46.1%)下緣略低於 45%。
- 網頁的 q 滑桿只有 0.05 的格子,不能輸入任意 q。

## 引用
- Wu 等(2024)。Enhance Reasoning for Large Language Models in the Game Werewolf。arXiv:2402.02330。
- Multi-agent KTO。arXiv:2501.14225。
