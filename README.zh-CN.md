# cornerapi-skills

一键查询 [CornerAPI](https://cornerapi.com) 实时模型价格与官方原价对比、验证 API Key 连通性，并自动配置 OpenAI 兼容客户端。

[English](./README.md)

## 安装

**Claude Code 插件：**

```text
/plugin marketplace add xuduo178-cmd/cornerapi-skills
/plugin install cornerapi@cornerapi-skills
```

**通用 Skills CLI：**

```bash
npx skills add xuduo178-cmd/cornerapi-skills
```

## 示例提示词

1. `“帮我查一下 CornerAPI 当前所有可用模型的实时价格和官方对比，列出最便宜的 DeepSeek 和 GLM 模型。”`
2. `“验证我的 CORNERAPI_KEY，并用 CornerAPI 跑一条测试对话。”`
3. `“把我的 Codex CLI / Cursor / OpenAI Python SDK 配置到 CornerAPI（https://cornerapi.com/v1）。”`

## 本地脚本（零第三方依赖）

```bash
# 无需 Key，直接拉取 https://cornerapi.com/en/pricing 实时价格表
python3 scripts/prices.py --available-only

# 验证 CORNERAPI_KEY 并执行一次测试调用
export CORNERAPI_KEY="你的密钥"
./scripts/check_key.sh --test
```

## 获取 API Key

前往 [cornerapi.com/zh/sign-up](https://cornerapi.com/zh/sign-up) 使用邮箱注册并获取 API Key。

## 目录结构

```text
SKILL.md                        # Agent Skill 入口（分流引导、60 秒快速上手、安全边界）
references/
  api.md                        # 已实测验证的 HTTP 接口文档与错误码
  setup.md                      # 各客户端配置指南（OpenAI SDK、Codex CLI、Cursor、Cline、Continue）
scripts/
  prices.py                     # 实时价格拉取脚本（仅用 Python 3 标准库）
  check_key.sh                  # Key 验证与测试调用脚本
.claude-plugin/
  plugin.json                   # Claude Code 插件清单
  marketplace.json              # 插件市场元数据
```

## 开源协议

[MIT](./LICENSE)
