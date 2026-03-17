# 🖼️ AI 智能清理重复照片

> 利用感知哈希 + AI 特征向量，智能识别并清理重复/相似照片，释放存储空间。

## ✨ 功能特性

- **精确去重**：MD5 哈希快速识别完全相同的照片
- **相似识别**：感知哈希（pHash）识别视觉相似图片（缩放、轻微编辑等）
- **AI 语义去重**：基于图像特征向量的深度相似度分析
- **安全删除**：移入回收站而非直接删除，支持一键恢复
- **批量处理**：支持递归扫描整个照片库
- **可视化报告**：生成 HTML 报告，直观展示重复组

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 基本用法

```bash
# 扫描指定目录
python dedup.py --dir ~/Pictures

# 扫描并自动删除（移入回收站）
python dedup.py --dir ~/Pictures --auto-clean

# 仅预览，不删除
python dedup.py --dir ~/Pictures --dry-run

# 生成 HTML 报告
python dedup.py --dir ~/Pictures --report report.html
```

## 📦 项目结构

```
ai-photo-dedup/
├── dedup.py          # 主程序入口
├── hasher.py         # 哈希计算模块（MD5 + pHash）
├── similarity.py     # AI 相似度分析模块
├── cleaner.py        # 安全删除模块
├── reporter.py       # HTML 报告生成
├── requirements.txt  # 依赖列表
└── tests/            # 单元测试
    ├── test_hasher.py
    └── test_similarity.py
```

## 🔧 配置项

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `--threshold` | `10` | pHash 汉明距离阈值（越小越严格） |
| `--min-size` | `10KB` | 忽略小于此大小的文件 |
| `--extensions` | `jpg,jpeg,png,gif,bmp,webp` | 扫描的文件类型 |
| `--keep` | `largest` | 保留策略：largest/newest/oldest |

## 📊 支持格式

JPEG、PNG、GIF、BMP、WebP、HEIC、RAW (CR2/NEF/ARW)

## 🛡️ 安全说明

- 默认使用**移入回收站**而非永久删除
- 操作前自动备份文件路径列表到 `dedup_backup_YYYYMMDD.txt`
- 支持 `--dry-run` 预览模式，不做任何实际操作

## 📄 License

MIT License
