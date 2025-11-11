import sys
from pathlib import Path

# Add scripts directory to path
scripts_dir = Path(__file__).parent
sys.path.insert(0, str(scripts_dir))

from ape import accounts, project, chain
from ai_proposal_agent import AIProposalAgent, generate_response
import json
from typing import List, Dict

def main():
    print("=" * 70)
    print("🤖 AI-Powered DAO - Interactive Voting Session")
    print("=" * 70)
    print()
    
    # Deploy contracts
    print("📦 Deploying governance contracts...")
    deployer = accounts.test_accounts[0]
    
    # Deploy Token
    initial_supply = 1_000_000 * 10**18
    token = deployer.deploy(project.GovernanceToken, initial_supply)
    
    # Deploy Timelock (shorter delay for demo)
    min_delay = 60  # 1 minute for demo
    timelock = deployer.deploy(
        project.TimelockController,
        min_delay,
        [],
        [deployer.address],
        deployer.address
    )
    
    # Deploy Governor
    governor = deployer.deploy(
        project.AutonomousGovernor,
        token.address,
        timelock.address
    )
    
    # Setup roles
    PROPOSER_ROLE = timelock.PROPOSER_ROLE()
    EXECUTOR_ROLE = timelock.EXECUTOR_ROLE()
    ADMIN_ROLE = timelock.DEFAULT_ADMIN_ROLE()
    
    timelock.grantRole(PROPOSER_ROLE, governor.address, sender=deployer)
    timelock.grantRole(EXECUTOR_ROLE, "0x0000000000000000000000000000000000000000", sender=deployer)
    timelock.revokeRole(ADMIN_ROLE, deployer.address, sender=deployer)
    
    print("✅ Contracts deployed\n")
    
    # Get number of voters
    while True:
        try:
            num_voters = int(input("👥 How many voters in the DAO? (1-10): "))
            if 1 <= num_voters <= 10:
                break
            print("❌ Please enter a number between 1 and 10")
        except ValueError:
            print("❌ Please enter a valid number")
    
    print(f"\n✅ Creating DAO with {num_voters} voters...\n")
    
    # Setup voters
    voters = []
    voter_names = []
    tokens_per_voter = 100_000 * 10**18
    
    for i in range(num_voters):
        voter_acc = accounts.test_accounts[i + 1]
        voters.append(voter_acc)
        voter_name = f"Voter_{i+1}"
        voter_names.append(voter_name)
        
        # Transfer tokens and delegate
        token.transfer(voter_acc.address, tokens_per_voter, sender=deployer)
        token.delegate(voter_acc.address, sender=voter_acc)
        
        print(f"  ✓ {voter_name}: {tokens_per_voter / 10**18:,.0f} tokens")
    
    token.delegate(deployer.address, sender=deployer)
    
    # Create proposal
    print("\n" + "=" * 70)
    print("📋 PROPOSAL")
    print("=" * 70)
    
    proposal_question = "Is gene editing via CRISPR for cancer looking likely to be solved this year?"
    print(f"\n💡 Question: {proposal_question}\n")
    
    # AI analyzes the proposal
    ai = AIProposalAgent()
    print("🧠 AI is analyzing the proposal...\n")
    
    ai_analysis = ai.analyze_proposal(
        proposal_question,
        {"context": "Scientific research proposal", "domain": "biotechnology"}
    )
    
    print("📊 AI Initial Analysis:")
    print("-" * 70)
    try:
        analysis_json = json.loads(ai_analysis)
        print(json.dumps(analysis_json, indent=2))
    except:
        print(ai_analysis)
    print("-" * 70)
    print()
    
    # Create on-chain proposal
    targets = [token.address]
    values = [0]
    # Symbolic action - transfer 1 token if passes
    calldatas = [token.transfer.encode_input(deployer.address, 1 * 10**18)]
    description = f"Research Proposal: {proposal_question}"
    
    tx = governor.propose(targets, values, calldatas, description, sender=deployer)
    proposal_id = tx.return_value
    
    print(f"✅ Proposal #{proposal_id} created on-chain\n")
    
    # Start voting
    chain.mine(2)
    
    print("=" * 70)
    print("🗳️  VOTING PHASE")
    print("=" * 70)
    print("\nVoting Options:")
    print("  0 = AGAINST")
    print("  1 = FOR")
    print("  2 = ABSTAIN")
    print()
    
    votes_cast = []
    vote_labels = {0: "AGAINST", 1: "FOR", 2: "ABSTAIN"}
    
    for i, (voter, name) in enumerate(zip(voters, voter_names)):
        print(f"\n👤 {name}'s turn to vote:")
        
        # Show AI recommendation for this voter
        recommendation = ai.voting_recommendation(
            proposal_id,
            {
                "question": proposal_question,
                "voter_id": i + 1,
                "voting_power": tokens_per_voter / 10**18
            }
        )
        
        print(f"\n🤖 AI Recommendation for {name}:")
        print("-" * 50)
        try:
            rec_json = json.loads(recommendation)
            print(json.dumps(rec_json, indent=2))
        except:
            print(recommendation)
        print("-" * 50)
        
        # Get vote from user
        while True:
            try:
                vote_input = input(f"\n{name}, enter your vote (0/1/2): ").strip()
                vote = int(vote_input)
                if vote in [0, 1, 2]:
                    break
                print("❌ Please enter 0 (AGAINST), 1 (FOR), or 2 (ABSTAIN)")
            except ValueError:
                print("❌ Please enter a valid number")
        
        # Cast vote on-chain
        governor.castVote(proposal_id, vote, sender=voter)
        votes_cast.append({
            "voter": name,
            "vote": vote_labels[vote],
            "voting_power": tokens_per_voter / 10**18
        })
        
        print(f"✅ {name} voted {vote_labels[vote]}")
    
    # Get final vote tally
    print("\n" + "=" * 70)
    print("📊 VOTE TALLY")
    print("=" * 70)
    print()
    
    proposal_votes = governor.proposalVotes(proposal_id)
    against_votes = proposal_votes[0] / 10**18
    for_votes = proposal_votes[1] / 10**18
    abstain_votes = proposal_votes[2] / 10**18
    total_votes = against_votes + for_votes + abstain_votes
    
    print(f"AGAINST: {against_votes:,.0f} tokens ({against_votes/total_votes*100:.1f}%)")
    print(f"FOR:     {for_votes:,.0f} tokens ({for_votes/total_votes*100:.1f}%)")
    print(f"ABSTAIN: {abstain_votes:,.0f} tokens ({abstain_votes/total_votes*100:.1f}%)")
    print(f"\nTotal:   {total_votes:,.0f} tokens")
    
    # Fast forward and check result
    chain.mine(45_005)
    
    state = governor.state(proposal_id)
    state_labels = {
        0: "Pending",
        1: "Active", 
        2: "Canceled",
        3: "Defeated",
        4: "Succeeded",
        5: "Queued",
        6: "Expired",
        7: "Executed"
    }
    
    result = state_labels.get(state, "Unknown")
    print(f"\n🎯 Proposal Result: {result}")
    
    # Generate AI final report
    print("\n" + "=" * 70)
    print("📄 AI-GENERATED FINAL REPORT")
    print("=" * 70)
    print("\n🧠 Generating comprehensive analysis...\n")
    
    report_prompt = f"""You are an AI governance analyst. Generate a comprehensive final report for this DAO voting session.

PROPOSAL:
{proposal_question}

VOTING RESULTS:
- Total Voters: {num_voters}
- Against: {against_votes:,.0f} tokens ({against_votes/total_votes*100:.1f}%)
- For: {for_votes:,.0f} tokens ({for_votes/total_votes*100:.1f}%)
- Abstain: {abstain_votes:,.0f} tokens ({abstain_votes/total_votes*100:.1f}%)
- Outcome: {result}

INDIVIDUAL VOTES:
{json.dumps(votes_cast, indent=2)}

Generate a professional report with:
1. Executive Summary (2-3 sentences)
2. Voting Analysis (breakdown of results)
3. Key Insights (why voters may have voted this way)
4. Scientific Assessment (on the CRISPR question itself)
5. Governance Observations (voting patterns, participation)
6. Recommendations for Future Proposals

Format as markdown with clear sections."""

    final_report = generate_response(report_prompt, max_tokens=3000)
    
    print(final_report)
    
    # Save report to file
    report_path = "dao_voting_report.md"
    with open(report_path, "w") as f:
        f.write(f"# DAO Voting Session Report\n\n")
        f.write(f"**Proposal:** {proposal_question}\n\n")
        f.write(f"**Date:** {chain.blocks.head.timestamp}\n")
        f.write(f"**Proposal ID:** {proposal_id}\n\n")
        f.write("---\n\n")
        f.write(final_report)
    
    print("\n" + "=" * 70)
    print(f"✅ Report saved to: {report_path}")
    print("=" * 70)
    print("\n🎉 Voting session complete!\n")

if __name__ == "__main__":
    main()
