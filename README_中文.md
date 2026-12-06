# ToStar / 至星

![ToStar icon](icon.png)

令知识化作星辰点亮夜空，收集、分享知识编织的星座，与ai携手遨游星海——我们终将抵达群星。

ToStar 是一个**本地优先的桌面知识星图工具**：用星点表示知识，用前置关系构成知识树，用“点亮 / 熄灭”记录掌握状态。
它适合整理课程、考试、理工科知识体系，也可以作为个人知识地图长期维护。
> 知识包已移动到另一个repo方便项目管理：https://github.com/Yinhe2332767/To-Star_Default_Knowledge_Pack
> 当前主要面向 Windows 10/11 x64；项目仍在持续开发中。  
> 使用DeepSeek辅助开发。

![In-program snapshot](snapshot.png)

## 功能一览

### 知识星图

* root 节点固定存在并始终点亮；
* 创建、编辑、删除知识星；
* 标题、简介、作者、分类、别名、坐标和前置关系；
* 有向图/循环图的前置遍历；
* 多选、框选、拖拽、复制、剪切和粘贴；
* 完整 Undo / Redo；
* 按标题、别名搜索并定位。

### 亮灭与 To Star 追踪

* 单星点亮 / 熄灭；
* 点亮到此、熄灭到此、熄灭此后、全部点亮、全部熄灭；
* 批量亮灭逐步动画，可 Undo / Redo；
* 追踪目标星尚未点亮的前置链；
* 追踪列表实时跟随亮灭状态变化；
* 亮灭与 Arrange 可自动聚焦到作用范围；
* 聚焦时长可配置，设为 `0` 时禁用。

### 排布与视图

* 一键 Arrange 全部星；
* `radial` 与 `legacy` 两种排布算法；
* Arrange 调试步进模式；
* 自动聚焦全部星，并以 root 作为视图中心；
* InfoPanel 打开/关闭时，自动使用左侧地图区域或全屏中心；
* 缩放、平移、标题显隐和视口裁剪。

### 信息面板

* 查看/编辑选中星；
* root 字段只读，root 简介来自语言文本；
* 前置节点和别名列表支持行内 `×` 删除、二次确认和 Undo；
* 分类选择、追踪、亮灭快捷操作；
* 编辑后自动保存，关闭面板不会丢失修改。

### 存档与恢复

* 新建存档、打开存档、存档另存为；
* 回档到当前存档的历史备份；
* 相对保存路径；
* 自动备份、崩溃恢复文件；
* 自动/询问式关闭保存；
* 当前存档路径与最近备份提示。

存档是用户数据：除非明确确认，程序不会静默覆盖。

### 知识包导入 / 导出

* 默认使用 `packs/` 目录；
* 导入支持 `.zip`：自动读取压缩包内所有 `.json` 知识包（只读，不落盘解压）；
* zip 读取上限可在 Settings → Advanced → Import Archive 调整；
* 导出选中/追踪范围的知识包，root 永不导出；
* 目标文件名已存在时弹窗询问是否覆盖；取消则放弃本次导出；
* 导出内容不包含亮灭状态；
* 导入前校验格式；
* 知识包强制携带整包校验值（字段 `sha256`，校验时忽略该字段自身）；
* 版本号低于当前版本不会直接拒绝，继续检查内容、未知字段和校验值；更高版本仍拒绝；
* 缺少 SHA 的知识包直接视为无效；
* 出现本版本不认识的字段时，先警告“可能是更新版本或被植入代码”；选择继续后才进入 SHA 校验；
* SHA 校验失败会询问是否继续导入；
* 无效包跳过并报告；
* 重名星覆盖时继承当前图中同名星的亮灭；
* 其他导入星默认为熄灭；
* 原图中找不到同名目标的外部前置会保留黄色占位星，并显示为 `[未链接] 原名`；
* 导入后自动按图关系重新排布。

### Agent

* 支持 DeepSeek、OpenAI、Anthropic、Google Gemini、xAI Grok（按已配置的 API Key 和可用模型）；
* OpenAI 兼容流式调用；
* 可折叠的 reasoning / thinking 展示；
* 右上角停止按钮可中断当前思考/请求并立即恢复输入；
* Agent 工具调用经过本地白名单桥接；
* 支持查询、创建、修改、删除星，添加/删除前置，排布、保存等工具；
* `agent_max_loop`、`agent_max_tokens`、reasoning effort 可配置；
* 模型列表按 provider 存在 `config.json` 的 `agent_models` 中；
* 模型下拉最后一项 `+ Add model` 可添加模型；
* 每个模型行右侧 `×` 可删除模型，至少保留一个；
* 未来模型（例如 `deepseek-v4.1-pro`）可以直接通过配置接入。

### 设置与国际化

* General / Advanced 设置；
* 数值字段逐项校验，非法值会提示具体字段和范围；
* 外部手改 `config.json` 后，加载阶段会回退非法值到默认值；
* 英文 `en_us` / 中文 `zh_cn`；
* root 简介和系统提示词均使用语言目录下的独立文本文件；
* 启动幕布、Logo 和开屏动画可配置。

\---

## 快速开始（源码，发布版包里另带）

### 环境要求

* Python 3.10+（当前验证环境为 Python 3.13）
* Windows 10/11 x64
* PySide6

安装依赖：

```bash
pip install -r requirements.txt
```

从源码运行：

```bash
python Main.py
```

## 数据与目录

```text
ToStar/
├─ Main.py                  # 程序入口
├─ requirements.txt         # 运行/构建依赖
├─ config.json              # 本地配置（包含 API Key，勿提交）
├─ assets/                  # 贴图、动画、Logo
├─ lang/                    # 界面语言、root 简介、系统提示词
├─ save/                    # 用户存档、备份和恢复文件
├─ packs/                   # 知识包导入/导出默认目录
├─ exports/                 # 旧导出目录（兼容保留）
├─ BackgroundGroup/         # 主窗口、相机、存档、导入导出
├─ Basics/                  # 配置、Agent、布局、日志等
├─ StarGroup/               # 星与图元
├─ SupportiveComps/         # 面板、对话框、追踪、启动动画
└─ CustomQidgets/           # 自定义 Qt 控件
```

### 存档

* 默认：`save/lastData.json`；
* 当前路径由 `config.json` 的 `save_path` 决定；
* 每次打开存档自动备份，备份在存档同目录的 `backups/`；
* 崩溃恢复文件在 `save/recovery/`。

### 配置

`config.json` 包含：

* 当前存档路径；
* 语言；
* Agent provider、API Key、当前模型和模型列表；
* 界面比例、动画时长、排布参数；
* 亮灭聚焦时长 `chain_focus_ms`；
* 启动动画和备份数量等。

模型列表示例：

```json
{
  "agent_models": {
    "deepseek": ["deepseek-flash", "deepseek-v4-pro", "deepseek-v4.1-pro"],
    "openai": ["gpt-5.2"],
    "anthropic": ["claude-opus-4-8"],
    "google": ["gemini-3.1-pro-preview"],
    "xai": ["grok-4.7"]
  }
}
```

添加模型也可以在 AgentPanel 的模型下拉中选择 `+ Add model`。

### 语言文本

```text
lang/en_us.json
lang/zh_cn.json
lang/root_brief_en.txt
lang/root_brief_zh_cn.txt
lang/system_prompt.txt
```

root 简介按语言文件引用读取；系统提示词从 `lang/system_prompt.txt` 读取。

\---

## Agent 使用提示

1. 在 Settings 中选择 Agent provider；
2. 填入对应 API Key；
3. 在 AgentPanel 选择模型，或通过 `+ Add model` 添加；
4. 输入请求后发送。

Agent 可以操作当前知识图，但所有工具调用都经过本地白名单和参数校验。执行大规模操作前建议先保存。

\---

## 已知限制

* 正式支持 Windows；其他平台未完整验证。
* 并未测试过DeepSeek以外的模型提供商。
* 模型 ID 和 provider API 可能随服务方变化。
* Agent 输出质量取决于所选模型和 API 服务。

\---

## 安全提醒

`config.json` 中的 `agent_api_key` 是明文配置，**不要把含有真实API key的 `config.json` 提交到公开仓库或分享压缩包**。

* 建议分享前人工确认 `config.example.json`的api-key字段为空；
* 如果您已意外分享 API key，请立即到模型提供商后台停用该key；

\---

## 贡献与许可证

欢迎提交 issue 和 PR。较大的行为变更建议先开 issue 讨论。
使用Apache II许可证，分发请注明原作。