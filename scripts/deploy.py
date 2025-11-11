#!/usr/bin/env python3
from ape import accounts, project

def main():
    # Use test accounts for local network, or load account for real network
    try:
        deployer = accounts.load("dev")
    except Exception:
        deployer = accounts.test_accounts[0]

    print("🚀 Deploying Governance System...")

    # 1) Deploy Governance Token
    initial_supply = 1_000_000 * 10**18
    token = deployer.deploy(project.GovernanceToken, initial_supply)
    print(f"✅ Token deployed: {token.address}")

    # 2) Deploy Timelock (2 day delay)
    min_delay = 2 * 24 * 60 * 60  # seconds
    proposers: list[str] = []  # grant to Governor below
    executors = [deployer.address]
    admin = deployer.address

    # Local wrapper so Ape exposes it under `project.*`
    timelock = deployer.deploy(
        project.Timelock,
        min_delay,
        proposers,
        executors,
        admin,
    )
    print(f"✅ Timelock deployed: {timelock.address}")

    # 3) Deploy Governor (OZ v5-compatible)
    governor = deployer.deploy(
        project.AutonomousGovernor,
        token.address,
        timelock.address,
    )
    print(f"✅ Governor deployed: {governor.address}")

    # 4) Setup roles
    PROPOSER_ROLE = timelock.PROPOSER_ROLE()
    EXECUTOR_ROLE = timelock.EXECUTOR_ROLE()
    ADMIN_ROLE    = timelock.DEFAULT_ADMIN_ROLE()

    timelock.grantRole(PROPOSER_ROLE, governor.address, sender=deployer)
    timelock.grantRole(EXECUTOR_ROLE, "0x0000000000000000000000000000000000000000", sender=deployer)
    timelock.revokeRole(ADMIN_ROLE, deployer.address, sender=deployer)

    # 5) Distribute tokens for testing (no delegate() calls here)
    accounts_to_fund = getattr(accounts, "test_accounts", [])[:5]
    for acc in accounts_to_fund:
        token.transfer(acc.address, 100_000 * 10**18, sender=deployer)

    print(
        f"\n📋 Deployment Summary:\n"
        f"=====================\n"
        f"Token:     {token.address}\n"
        f"Timelock:  {timelock.address}\n"
        f"Governor:  {governor.address}\n"
    )

    return token, timelock, governor

if __name__ == "__main__":
    main()