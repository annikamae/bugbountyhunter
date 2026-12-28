# Bug Bounty AI Copilot

A local-first, privacy-preserving AI assistant for bug bounty hunters.

## Features
- **Chrome Side Panel**: Persistent assistant UI alongside your browser tabs.
- **Local Inference**: Uses Ollama to run models (Llama, Qwen, DeepSeek) locally.
- **Audit Mode**: Analyze DOM, source code, and HTTP logs.
- **Report Mode**: Synthesize raw notes into professional vulnerability reports.

## Getting Started

### Prerequisites
- [Ollama](https://ollama.com/) installed and running.
- Pull a coding model: `ollama pull deepseek-coder:6.7b`
- Python 3.x

### Backend Setup
1. `cd backend`
2. `pip install -r requirements.txt`
3. `uvicorn app.main:app --reload`

### Extension Setup
1. Open Chrome and go to `chrome://extensions/`.
2. Enable "Developer mode".
3. Click "Load unpacked" and select the `extension/` folder.
4. Pin the extension and click the icon to open the side panel.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
