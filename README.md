# City Blue — Project Moon Trilogy Fan PV (Python Kinetic Typography & Assembly Pipeline)

> **《City Blue》月计三部曲（脑叶公司 × 废墟图书馆 × 边狱巴士）同人 PV 开源工程**  
> A non-commercial fan tribute PV built with Python (`OpenCV`, `Pillow`, `NumPy`, `FFmpeg`) for frame-accurate kinetic typography, optical-flow retiming, surgical video fixes, chroma-keying, and audio-locked master assembly.

![Full Trilogy 12-Frame QC](assets/previews/full_trilogy_12frame_qc.jpg)

---

## ✨ 亮点 / Highlights

- **0.00 ms 音画零漂移总装**：全片 `2:57.58`（`1280×720 @ 60fps`）统一挂载在单条无损原声轨上，通过音频互相关校验全片 5 节点误差均为 `+0.00 ms`。
- **双字体极简电影级动态排版**：全片严格统一 `Playfair Display Black Italic` + `Anton` 双字体，逐帧对标实测人声/底鼓峰值（`F102 MOON` 瞬间硬切、`F107–F121 TU TU TI LI LA`、`F134 CITY`、`F141 BLUE`、`F018 TRUTH`）。
- **OpenCV 像素级圆心对齐**：实测满月轮廓 `(474, 308, R=304)`，实现飞月巴士满月到 `CITY BLUE` 电光蓝圆环 0 像素偏移的匹配剪辑。
- **剧场版电影谢幕表 + 绿幕无溢色抠像**：三作经典日常名场面（脑叶第一声号角 / 废墟图书馆艺术层啤酒罐“劲啊”&安吉拉 / 边狱《地狱鸡》）+ 右侧平滑滚动制作声明 + 5.29 秒零绿边抠像作者熬夜头像彩蛋。

| Climax (`Dive → Moon → CITY BLUE`) | End Credits + Keyed Avatar Outro |
| :---: | :---: |
| ![Climax QC](assets/previews/climax_dive_moon_cityblue_qc.jpg) | ![End Credits QC](assets/previews/end_credits_v5_avatar_qc.jpg) |

---

## 📁 仓库结构 / Repository Structure

```text
CityBlue_GitHub_Release/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── docs/
│   └── TIMELINE_AND_BEATS.md        # 全片时间轴、节拍表与技术细节
├── assets/
│   └── previews/                    # 轻量化质检图与极简封面预览
└── scripts/
    ├── 01_act3_assembly/            # 第三幕 10 罪人音频互相关总装脚本
    ├── 02_subtitles/                # 罪人动态歌词排版脚本（小唐 v5 / 默尔索 v9 等）
    └── 03_climax_dive_to_moon/      # 落水→飞月→CITY BLUE 光流重定时与故障切片脚本
```

---

## 🛠️ 环境依赖 / Requirements

```bash
pip install -r requirements.txt
```

> **说明 / Note**：出于版权合规与 GitHub 文件体积限制，本仓库**不包含**受版权保护的原曲音频（`Mili - City Blue`）、官方游戏商标 PNG、字体文件及大于 100MB 的成片视频。如需本地复现，请自行准备合法来源的音频、字体（`Anton.ttf`、`PlayfairDisplay-BlackItalic.ttf`）及自制素材并按脚本顶部路径配置即可。

---

## 💙 特别鸣谢 / Special Thanks

感谢一路陪伴把一个个幼稚不成熟的想法变成现实的魔法师们：
- **`fable5.2`**
- **`gemini Neon`**
- **`gpt dot`**
- **`happywan`**

---

## ⚖️ 版权声明 / Copyright & Production Notice

- 本项目为**非营利性质粉丝同人二创（Non-Commercial Fan Tribute）**，与官方无任何关联。
- 《脑叶公司（Lobotomy Corporation）》、《废墟图书馆（Library of Ruina）》、《边狱巴士（Limbus Company）》之角色、剧情与商标版权均归 **Project Moon** 所有。
- 背景音乐《City Blue》版权归 **Mili** 及相关版权方所有。
- 本仓库内的 Python 渲染与合成代码采用 **MIT License** 开源。
