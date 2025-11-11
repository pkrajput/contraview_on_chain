#!/usr/bin/env python3
import sys
from pathlib import Path
import json
from eth_utils import keccak

# Add scripts directory to path
scripts_dir = Path(__file__).parent
sys.path.insert(0, str(scripts_dir))

from ape import accounts, project, chain
from ai_proposal_agent import AIProposalAgent


def main():
    print("🤖 AI-Powered DAO Demo\n")

    # ---------------------------------------------------------------------
    # Setup test accounts
    # ---------------------------------------------------------------------
    deployer = accounts.test_accounts[0]
    voter1   = accounts.test_accounts[1]
    voter2   = accounts.test_accounts[2]

    # ---------------------------------------------------------------------
    # Deploy contracts (token, timelock, governor)
    # ---------------------------------------------------------------------
    print("📦 Deploying contracts...")
    from deploy import main as deploy_main
    token, timelock, governor = deploy_main()

    # Ensure treasury has funds to transfer on execution
    print("🏦 Funding treasury (timelock) with 60,000 tokens...")
    token.transfer(timelock.address, 60_000 * 10**18, sender=deployer)

    # ---------------------------------------------------------------------
    # Initialize AI agent (tolerate missing OPENAI_API_KEY)
    # ---------------------------------------------------------------------
    ai = AIProposalAgent()

    print("\n🧠 AI generating proposal...")
    dao_state = {
        "treasury": str(timelock.address),
        "token_supply": "1,000,000",
        "members": 5,
    }

    try:
        ai_proposal = ai.generate_proposal(
            "Create a community fund of 50,000 tokens for ecosystem grants",
            dao_state,
        )
    except Exception:
        ai_proposal = {
            "title": "Community Grants Fund",
            "description": "Transfer 50,000 tokens from the treasury to bootstrap ecosystem grants.",
            "action": {"function": "transfer", "params": {"to": deployer.address, "amount": 50_000 * 10**18}},
            "justification": "Kickstart grants to grow participation and tooling.",
        }

    try:
        print(f"AI Proposal:\n{json.dumps(ai_proposal, indent=2)}")
    except Exception:
        print(f"AI Proposal (raw): {ai_proposal}")

    # ---------------------------------------------------------------------
    # Create on-chain proposal (transfer 50,000 tokens from treasury)
    # ---------------------------------------------------------------------
    print("\n📝 Creating on-chain proposal...")

    targets   = [token.address]
    values    = [0]
    amount    = 50_000 * 10**18
    calldatas = [token.transfer.encode_input(deployer.address, amount)]
    description = (
        ai_proposal.get("description")
        if isinstance(ai_proposal, dict) and ai_proposal.get("description")
        else "AI-generated community fund proposal (transfer 50,000 tokens to deployer)"
    )

    # Propose (tx returns no value on-chain)
    governor.propose(targets, values, calldatas, description, sender=deployer)

    # Compute proposalId per OZ v5: hashProposal(..., keccak256(bytes(description)))
    desc_hash = keccak(text=description)
    proposal_id = governor.hashProposal(targets, values, calldatas, desc_hash)
    print(f"✅ Proposal created: #{proposal_id}")

    # Mine to start voting (votingDelay = 1 block)
    chain.mine(2)

    # ---------------------------------------------------------------------
    # AI recommendation (optional)
    # ---------------------------------------------------------------------
    print("\n🔍 AI analyzing proposal for voters...")
    proposal_data = {
        "id": int(proposal_id),
        "description": description,
        "targets": targets,
        "values": values,
    }
    try:
        recommendation1 = ai.voting_recommendation(int(proposal_id), proposal_data)
        print(f"AI Recommendation for Voter 1:\n{recommendation1}\n")
    except Exception:
        print("AI Recommendation skipped (no API key / offline).")

    # ---------------------------------------------------------------------
    # Voting: 0 = Against, 1 = For, 2 = Abstain
    # ---------------------------------------------------------------------
    print("🗳️  Voting phase...")
    governor.castVote(int(proposal_id), 1, sender=deployer)
    print("✅ Deployer voted FOR")

    governor.castVote(int(proposal_id), 1, sender=voter1)
    print("✅ Voter 1 voted FOR")

    governor.castVote(int(proposal_id), 1, sender=voter2)
    print("✅ Voter 2 voted FOR")

    # Tally
    votes = governor.proposalVotes(int(proposal_id))
    print(f"\nVote tally: Against={votes[0]} For={votes[1]} Abstain={votes[2]}")

    # ---------------------------------------------------------------------
    # Fast-forward and execute (queue/execute via Governor in OZ v5)
    # ---------------------------------------------------------------------
    print("\n⏩ Fast forwarding voting period...")
    chain.mine(45_005)  # past voting period (GovernorSettings: 45,000)

    state = governor.state(int(proposal_id))
    print(f"Proposal state: {state} (4=Succeeded)")

    if state == 4:
        print("\n⚡ Queueing proposal via Governor...")
        governor.queue(targets, values, calldatas, desc_hash, sender=deployer)

        print("⏳ Waiting for timelock delay...")
        # deploy.py used a 2-day timelock
        chain.pending_timestamp += 2 * 24 * 60 * 60 + 1
        chain.mine()

        print("✅ Executing proposal via Governor...")
        governor.execute(targets, values, calldatas, desc_hash, sender=deployer)

        print("\n🎉 Proposal executed! Treasury transferred 50,000 tokens")
        print(f"Deployer balance: {token.balanceOf(deployer.address) / 10**18:,.0f} tokens")
    else:
        print("❌ Proposal not successful; cannot queue/execute.")

    # ---------------------------------------------------------------------
    # Post-execution analysis
    # ---------------------------------------------------------------------
    print("\n📊 AI post-execution analysis...")
    try:
        post_analysis = ai.analyze_proposal(
            f"Executed: {description}",
            {"status": "executed" if state == 7 else "attempted",
             "outcome": "50k tokens transferred" if state == 7 else "not executed"},
        )
        print(f"Post-execution analysis:\n{post_analysis}")
    except Exception:
        print("Post-execution analysis skipped (no API key / offline).")

    print("\n✨ Demo complete!")


if __name__ == "__main__":
    main()