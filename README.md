# Logo Design Studio — MCP Server 包装项目

这是将 `kaankiziltug/logo-design-skill` 包装为 MCP 工具服务的部署项目。它不是一个可以直接上传到 ChatGPT 安卓版的 ZIP 插件；需要先部署为可访问的 MCP 服务，再在支持自定义 MCP 连接的 ChatGPT 环境中添加服务地址。

## 设计依据

上游项目：
https://github.com/kaankiziltug/logo-design-skill

本包装项目在启动时使用上游仓库的 `skills/logo-design` 目录，尽量保留其原始 Skill、Python 脚本、参考文档、模板和 SVG 参考库，不重新实现或伪造这些内容。

## 提供的 MCP 工具

- `logo_skill_info`：读取上游 Skill 的核心工作流和能力说明。
- `logo_search_library`：按行业、主题、技术、类型等搜索参考库。
- `logo_write_svg`：将助手生成的 SVG 写入工作目录。\n- `logo_audit_svg`：调用上游 `svg_audit.py` 审查 SVG。
- `logo_render_png`：调用上游 `render_png.py` 渲染 PNG。
- `logo_make_concept_sheet`：调用上游 `concept_sheet.py` 生成概念总览。
- `logo_preview_sheet`：调用上游 `preview_sheet.py` 生成测试页。
- `logo_export_variants`：调用上游 `export_variants.py` 导出变体。

## 本地运行

需要 Python 3.11+、Git，以及上游脚本需要的可选 SVG 渲染器（如 CairoSVG、Inkscape 或 Chromium）。

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
git clone --depth 1 https://github.com/kaankiziltug/logo-design-skill.git upstream
export LOGO_SKILL_DIR="$PWD/upstream/skills/logo-design"
python app/server.py
```

服务默认使用 MCP Streamable HTTP，监听 `0.0.0.0:8000`。部署到云主机后，请配置 HTTPS、访问控制和稳定域名。不要将未加认证的服务暴露到公网。

## Docker

```bash
docker build -t logo-design-studio .
docker run --rm -p 8000:8000 logo-design-studio
```

Docker 镜像构建时会拉取上游公开仓库的 main 分支。生产部署建议将 Dockerfile 中的分支固定到经审核的 commit SHA。

## 接入 ChatGPT

1. 将本 MCP 服务部署到可从互联网访问的 HTTPS 地址。
2. 在支持自定义 MCP 连接的 ChatGPT 网页端，添加远程 MCP 服务。
3. 填入服务的 MCP endpoint（通常为部署域名下的 `/mcp`，以服务运行日志/平台配置为准）。
4. 检查工具是否出现，再用 `logo_skill_info` 验证。

ChatGPT 不会因为上传这个 ZIP 就自动部署服务器。安卓 App 是否显示自定义 MCP 工具，取决于账号、工作区和客户端的功能开放情况。

## 重要限制

- 上游参考库中的真实品牌 Logo 属于各自权利人；仅供研究参考，不应复制或重新发布为客户商标。
- 不能保证商标可注册；正式发布前仍需进行商标检索。
- 这个 MCP 包装层负责执行原始 Python 工具。创意简报、策略判断和视觉方向仍由 AI 助手与用户共同完成。
