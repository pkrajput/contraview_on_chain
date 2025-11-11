#!/usr/bin/env python3
from ape import accounts, project

def main():
    owner = accounts.test_accounts[0]
    user  = accounts.test_accounts[1]

    # Deploy token (1,000,000 DAOG)
    initial_supply = 1_000_000 * 10**18
    token = owner.deploy(project.GovernanceToken, initial_supply)
    print(f"Token: {token.address}")

    # Balances
    print("Owner balance:", token.balanceOf(owner.address))
    print("User  balance:", token.balanceOf(user.address))

    # Delegate to enable voting power
    token.delegate(owner.address, sender=owner)
    print("Owner votes (after delegate):", token.getVotes(owner.address))

    # Transfer some tokens to user
    token.transfer(user.address, 10_000 * 10**18, sender=owner)
    print("Owner balance:", token.balanceOf(owner.address))
    print("User  balance:", token.balanceOf(user.address))

    # User must delegate to have votes
    print("User votes (before delegate):", token.getVotes(user.address))
    token.delegate(user.address, sender=user)
    print("User votes (after delegate):", token.getVotes(user.address))

    # Owner-only mint
    token.mint(user.address, 1 * 10**18, sender=owner)
    print("Minted 1 token to user. New user balance:", token.balanceOf(user.address))

    print("\n✅ Smoke test finished OK.")