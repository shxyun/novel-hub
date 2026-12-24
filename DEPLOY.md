# 部署说明：novel.shenlijun.cn

## 现状

| 项 | 值 |
|---|---|
| 平台 | GitHub Pages（Actions 构建） |
| 仓库 | `git@github.com:shxyun/novel-hub.git` |
| 分支 | `main` |
| 构建 | `python3 build.py --lang en` |
| 产物 | `dist/en` |
| 域名 | `novel.shenlijun.cn`（CNAME 由 config 自动生成） |
| HTTPS | Let's Encrypt，自动续期 |

## 归因结构

1. 页面正文只给开篇，结尾落在悬念处。
2. 每页固定展示口令 **G19088**，并提供复制按钮。
3. 下载按钮指向 Goodnovel KOC 锚点，锚点只负责安装，不作为归因。
4. 文案明确要求用户在 App 内搜索口令，否则不计入推广。

## 更新流程

```bash
cd /home/debian/projects/novel-hub
# 1. 改 data/story.en.json 或 config/en.json
python3 build.py --lang en          # 本地构建自检
# 2. 本地预览 http://127.0.0.1:8765
git add -A && git commit -m "content: ..."
git push origin main                # 触发 Actions 部署
# 3. 等 1-2 分钟后逐页验证线上 200
```

## 上线前检查

```bash
bash scripts/precommit-check.sh   # 手机号、元数据标识、口令三项检查
bash scripts/precommit-check.sh
grep -c "G19088" dist/en/index.html           # 口令必须在
```

## 禁止项

- 不写入手机号、账号 ID、个人联系方式。
- 不写收益承诺、不写虚假评分、不搬运第三方原文。
- 不使用机刷、任务平台、激励诱导等非自然流量。
