---
name: qrcode-gen
description: 将文本内容生成二维码图片, 支持网址, 密码, 文本等
---

# qrcode-gen
将文本内容生成二维码图片, 支持网址, 密码, 文本等

## 安装依赖
此skill需要依赖python的qrcode库, 首次使用前必须安装
```bash
pip install qrcode[pil]
```

## 何时使用这个技能
当用户想要生成二维码时, 可以使用这个技能. 支持将网址, 文本, 密码等内容转换为二维码图片

## 如何使用这个技能
生成二维码

```python
python scripts/make_qr.py "https://openclaw.ai/"
```
生成的二维码图片会保存在 /qrcode/output 目录下

