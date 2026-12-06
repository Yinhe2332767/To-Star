# ToStar / 至星

![ToStar icon](icon.png)

Lit up the night with stars of your knowledge, collect and share clusters of knowledge stars, travel through the starry sky with AI -- together, we will reach the stars. 

ToStar is a **local-first desktop knowledge star-map tool**: stars represent pieces of knowledge, prerequisite relations form a knowledge tree, and "lighting up / dimming" records whether you have mastered something.

It is well suited to organizing coursework, exam preparation, and STEM knowledge systems, and can also serve as a personal knowledge map maintained over the long term.

> Packs have moved to a separate repo for better management: https://github.com/Yinhe2332767/To-Star_Default_Knowledge_Pack

> Currently targeted mainly at Windows 10/11 x64; the project is still under active development.  

> Vibe-coded with DeepSeek. 

![In-program snapshot](snapshot.png)

## Feature Overview

### Knowledge star map

* A `root` node always exists and is permanently lit;
* Create, edit, and delete knowledge stars;
* Title, brief, author, category, aliases, coordinates, and prerequisite relations;
* Prerequisite traversal over directed graphs and cyclic graphs;
* Multi-select, box-select, drag, copy, cut, and paste;
* Full Undo / Redo;
* Search and navigate by title or alias.

### Lighting state and To Star tracking

* Light up / dim a single star;
* Light up to here, dim up to here, dim from here on, light up all, dim all;
* Animated step-by-step batch lighting, with Undo / Redo;
* Track the not-yet-lit prerequisite chain of a target star;
* The tracking list updates in real time as lighting states change;
* Lighting and Arrange can auto-focus the affected range;
* The focus duration is configurable; set it to `0` to disable it.

### Layout and view

* One-click Arrange of all stars;
* Two layout algorithms: `radial` and `legacy`;
* Arrange debug stepping mode;
* Auto-focus all stars, using `root` as the center of the view;
* When the InfoPanel opens or closes, automatically use the left-hand map area or the full-screen center;
* Zoom, pan, title visibility, and viewport clipping.

### Info panel

* View and edit the selected star;
* `root` fields are read-only; the `root` brief comes from the language text;
* Prerequisite node and alias lists support inline `×` deletion, a second confirmation, and Undo;
* Category selection, tracking, and quick lighting actions;
* Edits are saved automatically; closing the panel does not lose changes.

### Save files and recovery

* Create a new save, open a save, and Save As;
* Roll back to a historical backup of the current save;
* Relative save paths;
* Automatic backups and crash-recovery files;
* Automatic or prompt-based save on close;
* Hints showing the current save path and the most recent backup.

Save files are user data: the program never silently overwrites them without explicit confirmation.

### Knowledge pack import / export

* Uses the `packs/` directory by default;
* Import supports `.zip`: all `.json` knowledge packs inside the archive are read automatically (read-only, no extraction to disk);
* The zip read limit can be adjusted in Settings → Advanced → Import Archive;
* Export knowledge packs for the selected or tracked range; `root` is never exported;
* If the target file name already exists, a dialog asks whether to overwrite; cancelling abandons this export;
* Exported content does not include lighting states;
* Format is validated before import;
* Knowledge packs are required to carry a whole-pack checksum (field `sha256`; the field itself is ignored during verification);
* A version number lower than the current version is not rejected outright — content, unknown fields, and the checksum are still checked; higher versions are still rejected;
* Knowledge packs missing a SHA are treated as invalid;
* When fields unknown to this version appear, the user is first warned that "it may be a newer version or injected code"; only after choosing to continue does SHA verification run;
* If SHA verification fails, the user is asked whether to continue importing;
* Invalid packs are skipped and reported;
* When overwriting a star with the same name, the lighting state of the same-named star in the current graph is inherited;
* Other imported stars default to dimmed;
* External prerequisites whose same-named target cannot be found in the current graph are kept as yellow placeholder stars, displayed as `[unlinked] original name`;
* After import, the graph is automatically re-laid out according to its relations.

### Agent

* Supports DeepSeek, OpenAI, Anthropic, Google Gemini, and xAI Grok (depending on the configured API key and available models);
* OpenAI-compatible streaming calls;
* Collapsible reasoning / thinking display;
* The stop button in the top-right corner interrupts the current thinking/request and immediately restores input;
* Agent tool calls are bridged through a local allowlist;
* Tools for querying, creating, modifying, and deleting stars, adding/removing prerequisites, laying out, saving, and more;
* `agent_max_loop`, `agent_max_tokens`, and reasoning effort are configurable;
* The model list for each provider lives in `agent_models` in `config.json`;
* The last item in the model dropdown, `+ Add model`, lets you add a model;
* The `×` at the right of each model row deletes that model; at least one is always kept;
* Future models (for example `deepseek-v4.1-pro`) can be connected directly through configuration.

### Settings and internationalization

* General / Advanced settings;
* Numeric fields are validated one by one; invalid values report the specific field and range;
* If `config.json` is edited externally, invalid values fall back to defaults at load time;
* English `en_us` / Chinese `zh_cn`;
* The `root` brief and the system prompt each use a separate text file in the language directory;
* The startup curtain, logo, and splash animation are configurable.

\---

## Quick Start

### Requirements

* Python 3.10+ (the currently verified environment is Python 3.13)
* Windows 10/11 x64
* PySide6

Install dependencies:

```bash
pip install -r requirements.txt
```

Run from source:

```bash
python Main.py
```

## Data and Directories

```text
ToStar/
├─ Main.py                  # Program entry point
├─ requirements.txt         # Runtime/build dependencies
├─ config.json              # Local configuration (contains API key, do not commit)
├─ assets/                  # Textures, animations, logo
├─ lang/                    # UI language, root brief, system prompt
├─ save/                    # User saves, backups, and recovery files
├─ packs/                   # Default directory for knowledge pack import/export
├─ exports/                 # Legacy export directory (kept for compatibility)
├─ BackgroundGroup/         # Main window, camera, saves, import/export
├─ Basics/                  # Configuration, Agent, layout, logging, etc.
├─ StarGroup/               # Stars and graphics items
├─ SupportiveComps/         # Panels, dialogs, tracking, splash animation
└─ CustomQidgets/           # Custom Qt widgets
```

### Saves

* Default: `save/lastData.json`;
* The current path is determined by `save_path` in `config.json`;
* Every time a save is opened it is backed up automatically, into `backups/` alongside the save;
* Crash-recovery files go in `save/recovery/`.

### Configuration

`config.json` contains:

* The current save path;
* Language;
* Agent provider, API key, current model, and model list;
* UI scale, animation durations, layout parameters;
* Lighting focus duration `chain_focus_ms`;
* Splash animation, number of backups, and so on.

Example model list:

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

Models can also be added by choosing `+ Add model` in the model dropdown of the AgentPanel.

### Language text

```text
lang/en_us.json
lang/zh_cn.json
lang/root_brief_en.txt
lang/root_brief_zh_cn.txt
lang/system_prompt.txt
```

The `root` brief is read according to the language file reference; the system prompt is read from `lang/system_prompt.txt`.

\---

## Agent Usage Tips

1. Select the Agent provider in Settings;
2. Enter the corresponding API key;
3. Choose a model in the AgentPanel, or add one via `+ Add model`;
4. Type a request and send it.

The Agent can operate on the current knowledge graph, but all tool calls pass through a local allowlist and parameter validation. Saving first is recommended before large-scale operations.

\---

## Known Limitations

* Windows is officially supported; other platforms have not been fully verified.
* Model providers other than DeepSeek have not been tested.
* Model IDs and provider APIs may change with the service vendor.
* Agent output quality depends on the selected model and the API service.

\---

## Security Notice

`agent_api_key` in `config.json` is stored in plaintext — **do not commit a `config.json` containing a real API key to a public repository or share it in an archive**.

* Providing a `config.example.json` containing only an empty key is recommended;
* If you have accidentally shared an API key, deactivate it in the model provider's console immediately;

\---

## Contributing and License

Issues and PRs are welcome. For larger behavioral changes, please open an issue to discuss first.
Licensed with Apache II. Please recognize the author when re-distributing.