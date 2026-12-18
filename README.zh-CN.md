# InDesign 出版制作

用于杂志、纪念册、目录和摄影集。可规划版式、映射 DOCX 段落样式、计算五种图片布局、核验图注与实际裁切，并保护已确认页面。

## 第一次使用

1. 将本地 ZIP 解压到项目的 .agents/skills/indesign-publication-production 目录。Claude Code 用 .claude/skills 下的同名目录。确认直接可见 SKILL.md，重启客户端。
2. 打开目标 InDesign，在 Skill 目录使用 Python 3.10 以上虚拟环境执行下列命令。macOS 可用 python3。
3. 提供源稿副本、图片及锁定页清单。告诉助手“只改第四页日期，保留封面和原样式，检查文字溢出及受影响页面”。检查新 INDD 和 PDF。

~~~sh
python -m pip install -r requirements.txt
python scripts/indesign_runtime.py doctor
python scripts/indesign_runtime.py run scripts/runtime_probe.jsx --expect-prefix PASS
python scripts/indesign_runtime.py run scripts/tide.jsx --expect-prefix PASS
~~~

前两条完成安装和只读检测，第三条验证桌面连接，第四条在 .artifacts 下生成英文示例。若返回 RUNNING 或 QUEUED，用 python scripts/indesign_runtime.py status 加任务目录查询。不要重复发起。

推荐 Windows + InDesign 2026 的 21.5.1.73 构建。旧版、更新版及 macOS 先跑探针和示例。仅能处理文件时仍可计算图片布局、检查 PDF 并准备 Scripts 面板交接。中英混排请按文稿检查中文字形、拉丁字符、标点、数字与实际断行。中文可先试思源黑体、微软雅黑或苹方，替换已批准字体前先核对授权范围和换行。

[兼容性和故障处理](references/compatibility.md) · [英文说明](README.md) · [问题反馈](https://github.com/KQ-KUN/indesign-publication-production/issues)
