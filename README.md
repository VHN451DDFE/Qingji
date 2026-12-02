# 轻记 QingJi

轻记是一款个人效率管理微信小程序。前端使用 uni-app、Vue 3 和 JavaScript，后端使用 FastAPI、SQLAlchemy、Alembic 和 MySQL。V1.0 范围为微信登录、待办、习惯、纯文本笔记和统计。

## 项目目录

| 目录 | 用途 |
| --- | --- |
| [`frontend/`](frontend/) | uni-app、Vue 3、JavaScript 源码，HBuilderX 项目根目录 |
| [`backend/`](backend/) | FastAPI 后端、数据库模型、迁移和接口测试 |
| [`docs/`](docs/) | [开发总文档](docs/开发总文档.md)和[开发进度](docs/开发进度.md) |

## 准备工具

安装 [HBuilderX](https://www.dcloud.io/hbuilderx.html) 和 [微信开发者工具](https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html)。HBuilderX 首次提示安装 uni-app（Vue 3）编译插件时，按提示安装。当前项目使用 HBuilderX 自带的编译器，直接导入即可开始，省去单独安装 npm 依赖的步骤。

## 前后端本地启动

先为后端创建 Python 虚拟环境并安装依赖。在仓库根目录打开 PowerShell：

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements-dev.txt
$env:JWT_SECRET = '请替换为至少 32 字节的随机秘密值'
$env:DATABASE_URL = 'sqlite:///./qingji.db'
backend\.venv\Scripts\python.exe -m alembic -c backend\alembic.ini upgrade head
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

微信登录还需要在后端环境变量中设置 `WECHAT_APP_ID` 和 `WECHAT_APP_SECRET`。前端不会模拟登录，也不会使用假业务数据。登录接口在缺少微信配置时会明确失败。

小程序 API 基址当前配置为 `https://qingyv.bond`。只有当该域名下的 FastAPI 服务已部署、HTTPS 可访问、并在微信公众平台配置为合法请求域名后，业务请求才可用。DNS 托管或指向 Vercel 本身不会自动部署本仓库的后端。后端还须配置 MySQL 8 `DATABASE_URL`、JWT 密钥和微信登录凭据。若部署目标变更，在 `frontend/services/config.js` 更新 `getApiBaseUrl()` 后重新编译。正式环境不得使用 localhost、内网 IP 或临时域名。

后端自动化测试：

```powershell
backend\.venv\Scripts\python.exe -m pytest backend\tests -q
```

## 部署 FastAPI 到 Vercel

后端已增加 Vercel Python 函数入口。创建 Vercel 项目时将 Root Directory 设为 `backend`，并在部署前配置外部 MySQL 8 的 `DATABASE_URL`、至少 32 个字符的随机 `JWT_SECRET`，以及微信登录所需的 `WECHAT_APP_ID`、`WECHAT_APP_SECRET`。Vercel 文件系统不用于持久化业务数据，缺少 MySQL 配置时应用会拒绝启动。

部署前数据库需要执行 Alembic 迁移。完整步骤、变量说明和部署后检查见[部署文档](docs/部署文档.md)。本仓库不会自动执行生产数据库迁移，也不会代替账号所有者发布 Vercel 项目。

## 方式 A：从 HBuilderX 运行

1. 在 HBuilderX 选择「文件 → 导入 → 从本地目录导入」，选择仓库里的 `frontend`，并在左侧项目列表选中独立导入的 `frontend`。
2. 如首次运行提示找不到微信开发者工具，在 HBuilderX 的「设置 → 运行配置」中填写微信开发者工具安装路径。若提示微信开发者工具服务端口未开启，在微信开发者工具的「设置 → 安全设置」中开启服务端口。
3. [`frontend/manifest.json`](frontend/manifest.json) 已配置小程序 AppID `wxd05973e4b32a2cb4` 和调试基础库 `3.18.0`。重新编译后，使用有开发权限的微信账号登录微信开发者工具，打开 HBuilderX 新生成的 `frontend/unpackage/dist/dev/mp-weixin`，选中 frontend 项目，再选择「运行 → 运行到小程序模拟器 → 微信开发者工具」。
4. 微信开发者工具首次打开时可能要求确认项目作者。确认是你刚编译的轻记项目后，点击「信任并运行」。若看不到预览画面，在顶部「视图」菜单中启用「模拟器」面板；也可以从「项目」菜单执行「编译」。确认首页显示「轻记」，底部有「首页、待办、习惯、笔记、我的」入口，并检查「调试器 → Console」里是否有页面运行错误。

## 方式 B：在微信开发者工具独立导入

1. 在 HBuilderX 完成一次微信小程序编译。开发构建默认输出到 `frontend/unpackage/dist/dev/mp-weixin`，发行构建默认输出到 `frontend/unpackage/dist/build/mp-weixin`。实际目录以 HBuilderX 控制台为准。
2. 单独打开微信开发者工具，选择「小程序 → 导入项目」，目录选择上一步生成的 `mp-weixin`。确认该目录下有 `project.config.json` 和 `app.json`。
3. 使用配置正式 AppID 后重新生成的产物。首次导入若出现项目作者确认，确认是你刚编译的项目后点击「信任并运行」。真机预览须使用有开发权限的微信账号，再点击「预览」并扫码。
4. 修改页面时编辑 `frontend` 下的 Vue 源码，再用 HBuilderX 重新编译。微信开发者工具读取生成的 `mp-weixin` 目录。

微信 AppSecret 和数据库密码使用后端环境变量。项目许可证见 [LICENSE](LICENSE)。

## 编译排查

- 如出现「更改 AppID 失败 touristappid」，检查本地源文件中的 `mp-weixin.appid` 是否为空，以及是否导入了旧产物。保存 AppID 后，用 HBuilderX 重新编译，再打开这次生成的目录。
- 如 Console 的堆栈指向微信工具的 WARemoteDebugForLib3.js，且提示 Trace is not defined 和「可使用大于等于 3.0.2 的基础库」，这是基础库兼容问题。当前 manifest.json 已将 mp-weixin.libVersion 配置为 3.18.0。重新编译并导入新的 dev 目录后，确认启动日志显示 lib: 3.18.0。若仍显示 lib: 2.30.4，检查是否打开了旧生成目录，或检查微信开发者工具「详情 → 本地设置 → 调试基础库」。若出现 addListener 错误，记录该条报错前的第一条异常和堆栈，再确认实际运行基础库版本。
