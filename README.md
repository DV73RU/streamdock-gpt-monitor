# GPT Usage Monitor for Stream Dock


[![Tests](https://github.com/DV73RU/streamdock-gpt-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/DV73RU/streamdock-gpt-monitor/actions)

[![Release](https://img.shields.io/github/v/release/DV73RU/streamdock-gpt-monitor)](https://github.com/DV73RU/streamdock-gpt-monitor/releases/latest)

![Downloads](https://img.shields.io/github/downloads/DV73RU/streamdock-gpt-monitor/total)

![Platform](https://img.shields.io/badge/platform-Windows-blue)

![Python](https://img.shields.io/badge/Python-3.13-blue)


A Stream Dock plugin for monitoring ChatGPT and Codex usage limits directly on your device.

## Preview

GPT Usage Monitor running on Stream Dock 293S-R.

<p align="center">
  <img src="screenshots/streamdock-preview.jpg"
       alt="GPT Usage Monitor on Stream Dock"
       width="800">
</p>


## Usage Indicator

<p align="center">
  <img src="screenshots/usage-button.webp"
       alt="GPT Usage Indicator"
       width="195">
</p>

| Indicator | Description |
|-----------|-------------|
| 5H | Remaining 5-hour usage limit |
| 7D | Remaining weekly usage limit |
| CR | Additional credits balance |
| R | Available free usage resets |

### Color indication

- 🟢 Green — 50% or more remaining
- 🟡 Yellow — 20–49% remaining
- 🔴 Red — less than 20% remaining
- 🔵 Blue — additional credits

Indicator colors can be customized through
the Property Inspector.


## Features

- 5-hour usage limit
- Weekly usage limit
- Additional credits balance
- Free reset counter
- Real-time segmented indicators
- Automatic usage updates
- Configurable refresh interval
- Custom indicator colors
- Configurable button actions
- Cached data during connection failures
- Automatic connection recovery
- Property Inspector settings panel

## Requirements

- Windows 10 or Windows 11
- Stream Dock software
- Compatible Stream Dock device
- Installed Codex CLI
- Authenticated ChatGPT account

## Installation

1. Download the latest plugin archive from GitHub Releases.
2. Close Stream Dock.
3. Extract the plugin directory into:

   `%APPDATA%\HotSpot\StreamDock\plugins\`

4. Start Stream Dock.
5. Add the GPT Usage action to your device.

## Development

Create a Python virtual environment and install dependencies.

```bash
python -m venv .venv
pip install -r requirements.txt
```

## Testing

```bash
python -m pytest -v
```

Latest confirmed test results: 116 passed.

## Architecture

- Codex App Server JSON-RPC client
- Usage data parser
- Background usage service
- Pillow-based image renderer
- Stream Dock Python SDK
- HTML/CSS/JavaScript Property Inspector

## Disclaimer

This is an unofficial community project and is not affiliated with OpenAI or Mirabox.

Usage data is retrieved through the locally installed Codex CLI. The plugin does not require users to provide their account passwords or API keys directly.

## Version

Current version: 1.2.2

## Third-party components

This project includes components from the official
Mirabox StreamDock Plugin SDK, licensed under the MIT License.

https://github.com/MiraboxSpace/StreamDock-Plugin-SDK

See licenses/StreamDock-SDK-LICENSE for details.

## Download

[![Download latest release](https://img.shields.io/badge/Download-Latest%20Release-brightgreen?style=for-the-badge&logo=github)](https://github.com/DV73RU/streamdock-gpt-monitor/releases/latest)


## License

This project's original source code is licensed
under the MIT License.

Copyright (c) 2026 Barsukov D.I..

See the [LICENSE](LICENSE) file for details.

Third-party components are distributed under
their respective licenses.

The StreamDock Plugin SDK is licensed under
the MIT License.

Copyright (c) 2024 MiraboxSpace.

See [third-party licenses](licenses/).
