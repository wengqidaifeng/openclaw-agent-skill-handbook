# 发布到 GitHub

本地仓库已经准备好，路径：

```powershell
D:\openclaw\openclaw-agent-skill-handbook
```

如果还没有登录 GitHub CLI，先运行：

```powershell
gh auth login
```

登录完成后，在仓库目录运行：

```powershell
cd D:\openclaw\openclaw-agent-skill-handbook
gh repo create openclaw-agent-skill-handbook --public --source=. --remote=origin --push
```

创建成功后，访问链接通常是：

```text
https://github.com/<你的 GitHub 用户名>/openclaw-agent-skill-handbook
```
