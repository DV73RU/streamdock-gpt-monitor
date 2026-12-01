# GPT Usage Monitor for Stream Dock

A Stream Dock plugin for monitoring ChatGPT and Codex usage limits directly on your device.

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