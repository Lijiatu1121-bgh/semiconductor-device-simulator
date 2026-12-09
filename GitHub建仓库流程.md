# GitHub 建仓库流程（用于填「代码仓库链接」）

> 目标：把作品源码放到一个 **Public** 仓库，拿到链接填进提交表单的「代码仓库链接」；顺手用 GitHub Pages 把 `index.html` 变成在线作品，再填「在线访问链接」。
> 两个选填项一次搞定，而且 git 提交历史本身就是「开发迭代」的证据。

---

## 一、先说判断：为什么值得做

表单里这两个都是**选填**，不填也能交。但填了有两个实际好处：

1. **佐证个人贡献**。PPT 里说「全部代码由本人完成」是一句话，公开仓库的提交记录是证据链。评审点开就能看源码。
2. **作品可在线演示**。GitHub Pages 免费把 `index.html` 发布成网页，评委不用下载就能玩。数智马拉松看的是「可运行 / 可演示」，这一项比截图有力得多。

**边界条件**：仓库必须是 Public，Private 评委打不开；仓库里绝对不能出现 API Key、内部笔记、教程视频。

---

## 二、三条路，选哪条

| 方式 | 优点 | 缺点 | 适合 |
|---|---|---|---|
| **A. 命令行 git push（推荐）** | 有提交历史、以后能同步、不受网页改版影响 | 需要装 Git、配一次认证 | 想留「开发迭代」证据 |
| B. 网页拖拽上传 | 零安装，5 分钟 | 没有提交历史，文件一多要来回点 | 只想快点拿到链接 |
| C. 让我用已连接的 GitHub 直接建 | 最省事 | 会在你账号下创建公开仓库，需要你明确同意 | 你不想动手 |

我推荐 **A**。下面按 A 写；B 和 C 放在最后一节。

---

## 三、前置检查

```bash
git --version
```

- 有版本号 → 已装，直接下一步。
- 提示找不到 → 到 https://git-scm.com/download/win 下载安装，一路默认即可，装完**重开终端**。

还需要一个 GitHub 账号（github.com 注册）。**认证要注意**：GitHub 从 2021 年 8 月起不再接受账号密码推送，必须用 Personal Access Token（PAT）或 SSH。下面用 PAT，最不容易踩坑。

---

## 四、第 1 步：网页上建一个「空」仓库

1. 登录 github.com → 右上角 `+` → **New repository**
2. 填写：
   - **Repository name**：`semiconductor-device-simulator`
   - **Description**（可选）：`半导体器件特性交互式仿真台 | 武汉大学数智马拉松`
   - **Public** ← 必须选这个
   - **不要勾选** `Add a README file` / `.gitignore` / `license`
     > 为什么：勾了之后远程仓库会有一个本地没有的初始提交，等下 `git push` 会被拒绝，要多做一次 `git pull --rebase`。空仓库最省事。
3. 点 **Create repository**，记下页面给出的地址：
   `https://github.com/<你的用户名>/semiconductor-device-simulator.git`

---

## 五、第 2 步：本地准备并提交

工作目录里我已经放好了 `.gitignore` 和 `README.md`，直接用。

```bash
cd "D:/学习/大学/集成电路学院/实践/2026数智马拉松"

git init
git config user.name "你的GitHub用户名"
git config user.email "你GitHub账号绑定的邮箱"

git add .

# 提交前必看：确认没有敏感文件、没有 .workbuddy、没有 mp4
git status

git commit -m "feat: 半导体器件特性交互式仿真台 v1.0"
git branch -M main
git remote add origin https://github.com/<你的用户名>/semiconductor-device-simulator.git
git push -u origin main
```

`git status` 里应该看到：`index.html`、`README.md`、`.gitignore`、`作品说明.md`、`提交信息.md`、`api_check.py`、`API接入速查.md`、`源码_半导体器件特性仿真台.zip`、`半导体器件特性仿真台/` 等。**不应该**看到 `.workbuddy/`、`*.mp4`、任何 `*.key` / `.env`。

> 我已经扫过整个工作目录，没有明文 API Key；但 `.workbuddy/memory/` 里有项目日志，`.gitignore` 已把它排除，别手动 `git add -f`。

---

## 六、第 3 步：认证（push 时会弹窗）

`git push` 会弹出 **Git Credential Manager** 登录窗口：

- 用户名：GitHub 用户名
- 密码：**粘贴 PAT，不是账号密码**

PAT 生成路径：

1. GitHub → 右上角头像 → **Settings**
2. 左侧最下 **Developer settings** → **Personal access tokens** → **Tokens (classic)**
3. **Generate new token (classic)** → Note 填 `whu-marathon` → 勾选 `repo`
4. **Generate token** → **立刻复制**（只显示这一次，关掉就看不到了）

> 不要把 PAT 写进任何文件或命令里。让凭据管理器记住即可。

如果不想碰 PAT，也可以装 GitHub CLI 后跑 `gh auth login`，按提示在浏览器里授权。

---

## 七、第 4 步：开 GitHub Pages，拿到在线链接

仓库页面 → **Settings** → 左侧 **Pages** →

- **Source**：`Deploy from a branch`
- **Branch**：`main` / 目录选 `/ (root)` → **Save**

等 1–2 分钟，页面顶部会出现：

```
https://<你的用户名>.github.io/semiconductor-device-simulator/
```

因为根目录正好有 `index.html`，这个地址打开就是作品本体，无需额外配置。浏览器打开验证一下：能拖动滑块、参数提取面板有数字，就成功了。

> 作品核心计算全在浏览器里，Pages 是纯静态托管，不需要后端、不消耗任何模型额度。

---

## 八、第 5 步：回填提交表单

| 表单字段 | 填什么 |
|---|---|
| 代码仓库链接 | `https://github.com/<用户名>/semiconductor-device-simulator` |
| 在线访问链接 | `https://<用户名>.github.io/semiconductor-device-simulator/` |

两项都是选填，但填完这一套，评委能看到源码、能在线玩、能看到提交历史。

---

## 九、常见报错对照

| 报错 | 原因 | 解法 |
|---|---|---|
| `Support for password authentication was removed` | 用了账号密码 | 改用 PAT |
| `remote: Repository not found` | 用户名/仓库名写错，或仓库是 Private 而你没权限 | 核对 `git remote -v`，必要时改 `git remote set-url origin ...` |
| `! [rejected] main -> main (fetch first)` | 建仓时勾了 README | `git pull --rebase origin main` 后再 `git push` |
| `fatal: not a git repository` | 没在正确目录 | 重新 `cd` 到项目根目录 |
| 中文文件名显示成 `\344\270\255...` | Git 默认转义非 ASCII | `git config --global core.quotepath false` |
| Pages 打开 404 | 还在构建，或 root 下没有 index.html | 等 2 分钟；确认 `index.html` 在仓库根目录 |

---

## 十、方式 B：网页拖拽（不想装 Git）

1. 建好空仓库后，点 **Add file → Upload files**
2. 把 `index.html`、`README.md`、`作品说明.md`、`提交信息.md`、`.gitignore` 拖进去（PPT 和 zip 也可以，但注意 GitHub 单文件上限 100 MB）
3. 下方填 Commit message → **Commit changes**
4. 一样可以去 Settings → Pages 开在线访问

缺点：没有提交历史，「开发迭代」这一项少一份佐证。

---

## 十一、方式 C：让我来建

当前会话的 GitHub 连接器是已连接状态，我可以直接在你账号下创建 Public 仓库、推送全部文件、开 Pages，然后把两个链接填进草稿。

**但这会在你的 GitHub 账号下创建一个公开仓库**，属于对外动作，需要你明确说一句「建吧」我才做。

---

## 安全检查清单（提交前过一遍）

- [ ] 仓库是 **Public**
- [ ] `git status` 里没有 `.workbuddy/`、没有 `.mp4`、没有 `.key` / `.env`
- [ ] README 里写清了「双击 index.html 即可运行」
- [ ] Pages 链接浏览器实测能打开
- [ ] 两个链接分别填进表单对应字段，**别填反**
