# 1001 Spikes 汉化术语表（初版）

> 所有翻译统一使用 **简体中文**。专有名词按下表处理；表中没有的名字请音译并在提交说明里列出，便于统一。

## 作品名 / 专有名词
| English | 中文 | 备注 |
|---|---|---|
| 1001 Spikes | 1001颗尖刺 | 游戏标题；标题 Logo 图片保留英文 |
| Aban Hawkins | 阿班·霍金斯 | 主角 |
| Tina | 蒂娜 | 阿班的妹妹/姐姐（Sis） |
| Jim | 吉姆 | 阿班的父亲；老冒险家 |
| Nyx | 妮克斯 | 来自《NyxQuest》 |
| Curly Brace | 卡莉·布莱斯 | 来自《洞窟物语》 |
| Sugimoto | 杉本 | 来自《The Tempura of the Dead》 |
| President Thompson / Thompson | 汤普森总统 / 汤普森 | |
| Juni | 朱妮 | |
| El Testigo | 见证者 | 西班牙语“见证者”；可保留“El Testigo（见证者）”首次出现 |
| Commander | 指挥官 | |
| Commander Video | 指挥官Video | 客串角色；UI 中保持此写法 |
| Zombie | 僵尸 | |
| Conseil | 康塞尔 | 阿班的损友/中间人 |
| Silver | 西尔弗 | |
| Edward | 爱德华 | |
| Hasis | 哈西斯 | 如文中出现 |
| Gigante | 吉甘特 | 如文中出现 |

## 地名 / 物品
| English | 中文 |
|---|---|
| Ukampa / Ukampa ruins | 乌坎帕 / 乌坎帕遗迹 |
| Antarctic | 南极 |
| Paulet Island | 保莱特岛 |
| Tower of Nannar | 南纳尔之塔 |
| The Golden Vase | 金花瓶 |
| Key of Ukampa | 乌坎帕之钥 |
| Key of Serpentis | 塞彭提斯之钥 |
| Key of Beggar / Peddler / Fair Lady / Sovereign / Ukampa | 乞丐之钥 / 小贩之钥 / 淑女之钥 / 君王之钥 / 乌坎帕之钥 |
| South America | 南美洲 |
| Shanghai | 上海 |

## 客串作品
| English | 中文 |
|---|---|
| Cave Story | 洞窟物语 |
| NyxQuest: Kindred Spirits | 妮克丝任务：同源之灵 |
| Knytt Stories | 克尼特物语 |
| BIT.TRIP Runner 2 | BIT.TRIP 奔跑者2 |
| The Tempura of the Dead | 死亡天妇罗 |

## 风格
- 语气：活泼、口语化，保留原作的吐槽、夸张和黑色幽默。
- 感叹、骂人话可以意译，但不要低俗到出戏。
- 角色名后的冒号统一用全角 `：`。
- 标点使用中文全角；英文缩写、数字、按键名保留半角。
- 保留所有标记，例如 `<color=-1>`、`</color>`、`\n`。不改变标记顺序和数量。
- 不要添加原文没有的剧情信息。
- 角色卡会把多词名字按空格拆成单词逐个绘制；除完整角色名外，还需在 `extra_translations.tsv` 中为每个单词维护译名（如 `Aban`、`Hawkins`、`Space`、`Marine`）。
- 提示框会把字面量 `\n` 拆成独立行再绘制；除完整多行条目外，还需在 `extra_translations.tsv` 中为每个非空行维护译名（丢失神器、Jim's Keepsake 拾取、确认/购买提示等）。
