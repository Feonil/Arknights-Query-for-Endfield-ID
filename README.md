# 鹰角网络扫码登录工具

用于鹰角网络游戏(明日方舟、森空岛、明日方舟：终末地)的扫码登录及UID查询工具。

## 功能特性

- 扫码登录获取token
- 自动保存长token和短token
- 查询绑定游戏UID
- 支持多游戏账号管理

## 安装依赖

```bash
pip install requests qrcode[pil] urllib3
```

## 使用方法

### 1. 扫码登录获取token

```bash
python hypergryph_login.py
```

程序会执行以下步骤：
1. 生成二维码图片 `qrcode.png`
2. 等待手机扫码确认(支持森空岛/明日方舟/终末地)
3. 自动保存token到 `token.txt` 文件

### 2. 查询游戏UID

```bash
python 查uid.py
```

程序会自动读取 `token.txt` 中的token并显示您的游戏UID列表。

## 文件说明

| 文件名 | 说明 |
|--------|------|
| `hypergryph_login.py` | 扫码登录脚本，生成二维码并获取token |
| `查uid.py` | UID查询脚本，使用token查询绑定游戏 |
| `token.txt` | 自动生成的配置文件，包含token和shortToken |
| `qrcode.png` | 扫码登录时自动生成的二维码图片(可删除) |

## token.txt格式

```
token=<长token>
shortToken=<短token>
```

- **token**: 用于访问鹰角网络API的长token
- **shortToken**: 用于OAuth2认证的短token

## 部署说明

独立部署到其他环境只需：

1. 复制 `hypergryph_login.py` 和 `查uid.py` 两个文件
2. 安装依赖库：`pip install requests qrcode[pil] urllib3`
3. 运行即可使用

## 注意事项

- token会过期，过期后需要重新扫码登录
- token文件请妥善保管，不要泄露给他人
- Windows环境下已自动修复控制台编码问题
