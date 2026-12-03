# dateset-work

> 两个彼此独立的数据集预处理脚本：将 Vaihingen 遥感影像裁切成训练图块，或将 DDXPlus 患者证据整理为 JSON。

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&labelColor=555)](requirements.txt)
[![OpenCV](https://img.shields.io/badge/OpenCV-Image%20Processing-5C3EE8?style=flat-square&labelColor=555)](split_vaihingen.py)
[![NumPy](https://img.shields.io/badge/NumPy-Array-013243?style=flat-square&labelColor=555)](requirements.txt)
[![pandas](https://img.shields.io/badge/pandas-Data%20Processing-150458?style=flat-square&labelColor=555)](requirements.txt)

**快速入口**：[核心功能](#核心功能) · [安装](#安装) · [Vaihingen 裁剪](#vaihingen-裁剪) · [DDXPlus 转换](#ddxplus-转换) · [注意事项](#注意事项)

## 项目简介

dateset-work 包含两个用途不同的命令行脚本：

- `split_vaihingen.py`：读取 Vaihingen 遥感图像和标签，按照固定窗口裁切成 512 × 512 图块。
- `split_ddxplus.py`：读取 DDXPlus 的患者、证据和条件数据，将前最多 200 条患者记录整理为单独的 JSON 文件。

两个脚本相互独立，输入路径、输出目录和处理逻辑也不同。

## 核心功能

| 能力 | 说明 |
|---|---|
| 同步裁剪 | 对原始遥感图像和标签使用相同坐标窗口进行裁剪 |
| 边缘补齐 | 图像或标签不足 512 × 512 时使用黑色背景补齐 |
| 自动整理目录 | 自动创建输出目录，并按区域和坐标生成文件名 |
| DDXPlus 证据提取 | 解析患者证据 ID，关联证据详情和条件详情 |
| 批量输出 | 将 DDXPlus 前最多 200 条记录分别保存为 JSON |

## 安装

### 环境要求

- Python 3.11 或更高版本，与 `requirements.txt` 中 NumPy 2.3.2 的要求一致。
- `split_vaihingen.py` 额外需要 OpenCV 和 tqdm。

### 安装依赖

```bash
python -m pip install -r requirements.txt
python -m pip install opencv-python tqdm
```

`requirements.txt` 当前固定了 NumPy、pandas、python-dateutil、pytz、six 和 tzdata 的版本，但没有列出 OpenCV 与 tqdm，因此需要单独安装。

## Vaihingen 裁剪

### 输入结构

脚本使用相对路径，默认从仓库根目录读取以下文件：

```text
data/vaihingen/
├── image/                         # 原始彩色 .tif 图像
│   └── top_mosaic_09cm_area1.tif
└── label/                         # 灰度标签 .tif 图像
    └── top_mosaic_09cm_area1_noBoundary.tif
```

图像文件匹配 `*.tif`，标签文件匹配 `*_noBoundary.tif`。脚本分别排序后按位置配对，并检查两者数量是否一致。

### 输出结构

```text
result/new_vaihingen/
├── new_image/
│   └── area_1_0_0.jpg
└── new_label/
    └── area_1_0_0.png
```

### 裁剪规则

- 窗口大小由 `tile_size` 控制，当前为 `512`。
- 步长等于 `tile_size`，因此相邻图块不重叠。
- 文件名为 `area_<区域编号>_<y>_<x>`。
- 图像保存为 JPG，标签保存为 PNG。
- 边缘不足一个窗口时，图像和标签都会补齐到 512 × 512。

### 运行

```bash
python split_vaihingen.py
```

## DDXPlus 转换

### 输入结构

```text
data/DDXPlus/
├── release_train_patients.csv
├── release_evidences.json
└── release_conditions.json
```

脚本读取 CSV 中的 `EVIDENCES` 和 `PATHOLOGY` 字段：

- `EVIDENCES` 通过 `ast.literal_eval` 解析，并去掉证据 ID 中 `_@_` 后的值。
- 证据 ID 用于关联 `release_evidences.json`。
- `PATHOLOGY` 用于关联 `release_conditions.json`。

### 输出结构

```text
result/participants_output/
├── participant_0.json
├── participant_1.json
└── ...
```

每个 JSON 包含三部分：

```json
{
  "patient_info": {},
  "evidence_details": [],
  "condition_details": []
}
```

脚本只处理 CSV 的前最多 200 行，文件名使用从 `0` 开始的序号。

### 运行

```bash
python split_ddxplus.py
```

## 文件结构

```text
dateset-work/
├── requirements.txt
├── split_ddxplus.py
├── split_vaihingen.py
└── README.md
```

## 注意事项

- 两个脚本都使用相对路径，请在仓库根目录运行，或先修改脚本顶部的输入、输出路径。
- Vaihingen 脚本按排序后的位置配对图像和标签，而不是逐字校验文件名；请确保排序后两者仍一一对应。
- DDXPlus 脚本遇到无法解析的证据列表时按空列表处理，条件或证据 ID 未命中时对应详情为空。
- 仓库未附带 LICENSE 文件，再分发前请确认授权。
