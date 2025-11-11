# AI-Powered Autonomous DAO

Fully on-chain DAO with LLM-based proposal analysis and generation.

---

## Quick Start (Virtual Environment)

```bash
# 1) Setup virtual environment (installs deps from requirements.txt)
chmod +x setup_env.sh
./setup_env.sh

# 2) Activate environment
source venv/bin/activate

# 3) (One-time) ensure the Solidity plugin is installed
ape plugins install solidity

# 4) Set your OpenAI API key (optional; demos still run without it)
export OPENAI_API_KEY="sk-your-key-here"

# 5) Compile contracts
ape compile