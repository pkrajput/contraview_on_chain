# Launch Token - AI-Powered DAO

An autonomous DAO that uses AI agents to generate, analyze, and execute governance proposals on-chain.

## Overview

This project integrates OpenAI's GPT models with OpenZeppelin governance contracts to create an AI-augmented DAO. The system demonstrates how LLMs can participate in decentralized governance while maintaining on-chain execution guarantees.

**Key Components:**

- **GovernanceToken** (ERC20Votes): Voting power delegation
- **Timelock**: Treasury + execution delay (security buffer)
- **AutonomousGovernor**: Proposal lifecycle management
- **AI Agents**: Proposal generation, voting analysis, post-execution review

## Technical Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│ AI Agents   │─────▶│  Governor    │─────▶│  Timelock   │
│ (Off-chain) │      │  (On-chain)  │      │  (Treasury) │
└─────────────┘      └──────────────┘      └─────────────┘
       │                     │                      │
       │                     ▼                      │
       │              GovernanceToken               │
       │              (Voting Power)                │
       │                                            │
       └────────── State Analysis ──────────────────┘
```

### Contract Flow

1. **Proposal Creation**: AI generates proposal → Governor.propose()
2. **Voting Delay**: 1 block (configurable)
3. **Voting Period**: 50 blocks (configurable)
4. **Quorum**: 4% of total supply
5. **Queue**: Succeeded proposals → Timelock queue
6. **Execution**: After timelock delay → execute on-chain action

### AI Agent Pipeline

```python
# 1. Proposal Generation
context = {
    "treasury_balance": timelock.balance(),
    "token_supply": token.totalSupply(),
    "dao_state": analyze_current_state()
}
proposal = ai_generate_proposal(context)

# 2. Voting Analysis
for voter in voters:
    recommendation = ai_analyze_proposal(proposal, voter.profile)
    voter.cast_vote(recommendation)

# 3. Post-Execution
result = execute_proposal()
analysis = ai_post_execution_review(result)
```

## Quick Start

```bash
# Setup
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY='sk-...'

# Run full demo (local network)
ape run scripts/demo_dao.py

# Deploy to testnet
ape run deploy --network ethereum:sepolia:alchemy
```

## Demo Output

```
📦 Deploying contracts...
✅ Token:     0x5FbDB2315678afecb367f032d93F642f64180aa3
✅ Timelock:  0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512
✅ Governor:  0x9fE46736679d2D9a65F0992F2272dE9f3c7fa6e0

🧠 AI Proposal: "Establishment of Community Fund for Ecosystem Grants"
   Action: Transfer 50,000 tokens to community fund
   
🗳️  Voting: Against=0 For=540,000 Abstain=0
⚡ Status: Succeeded → Queued → Executed

📊 Post-execution Risk: Medium
   Recommendation: Add grant allocation criteria
```

## Configuration

### Governor Parameters (`AutonomousGovernor.sol`)

```solidity
votingDelay()      // 1 block
votingPeriod()     // 50 blocks  
quorum()           // 4% of supply
proposalThreshold()// 0 tokens
```

### AI Prompts (`contracts/ai/`)

- `proposal_generator.py`: Proposal creation logic
- `voting_agent.py`: Vote recommendation engine
- `post_execution_analyzer.py`: Risk assessment

### Network Config (`ape-config.yaml`)

```yaml
ethereum:
  local:
    default_provider: foundry
  sepolia:
    default_provider: alchemy
```

## Project Structure

```
launch_token/
├── contracts/
│   ├── GovernanceToken.sol      # ERC20Votes implementation
│   ├── Timelock.sol             # TimelockController
│   ├── AutonomousGovernor.sol   # Governor + extensions
│   └── ai/
│       ├── proposal_generator.py
│       ├── voting_agent.py
│       └── post_execution_analyzer.py
├── scripts/
│   ├── deploy.py
│   └── demo_dao.py              # Full lifecycle demo
├── tests/
├── ape-config.yaml
└── requirements.txt
```

## Key Features

- **On-chain Execution**: All governance actions via smart contracts
- **AI Reasoning**: Structured JSON responses with justifications
- **Timelock Security**: Configurable delay for intervention
- **Delegation Support**: ERC20Votes with vote delegation
- **Modular Agents**: Swap OpenAI for local LLMs

## Technical Notes

**Gas Optimization:**

- Uses OpenZeppelin's Governor contracts (battle-tested)
- Timelock batches multiple actions efficiently
- Vote delegation reduces on-chain operations

**Security:**

- Timelock acts as proposal executor (not EOA)
- AI outputs are sanitized before on-chain submission
- Quorum prevents low-participation attacks

**Limitations:**

- AI costs scale with proposal frequency
- Requires off-chain infrastructure for AI agents
- Experimental - not audited for production

## Development

```bash
# Compile contracts
ape compile

# Run tests
ape test

# Console (interactive)
ape console --network ::foundry
```

## License

MIT
