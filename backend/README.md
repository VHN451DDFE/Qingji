# 轻记后端

FastAPI 模块化单体，为 uni-app 小程序提供微信登录、待办、习惯、笔记和统计 API。技术要求与业务约束见[开发总文档](../docs/开发总文档.md)。

## 本地运行

在仓库根目录执行：

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements-dev.txt
$env:JWT_SECRET = '本地随机长密钥'
$env:DATABASE_URL = 'sqlite:///./qingji.db'
backend\.venv\Scripts\python.exe -m alembic -c backend\alembic.ini upgrade head
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

将微信 `AppID` 和 `AppSecret` 仅设置为本机环境变量 `WECHAT_APP_ID`、`WECHAT_APP_SECRET`。登录接口未配置这两个变量时会返回服务未配置错误，不会创建模拟用户。

## 测试

```powershell
backend\.venv\Scripts\python.exe -m pytest backend\tests -q
```

本地测试使用 SQLite。Vercel 部署说明见[部署文档](../docs/部署文档.md)。Vercel 环境必须设置外部 MySQL 8 的 `DATABASE_URL` 和至少 32 个字符的高熵 `JWT_SECRET`，应用会使用不保留连接的连接池。微信真实登录还需配置 `WECHAT_APP_ID` 和 `WECHAT_APP_SECRET`。
