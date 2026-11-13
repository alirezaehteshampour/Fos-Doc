# Referral and Verify specification scope

The supplied project contract specification defines the independent Referral and Verify components. Canonical English details are in `content/docs/referral.mdx`, `content/docs/technical/referral-contract.mdx`, and `content/docs/technical/verification-contract.mdx`.

Referral permits one registration per wallet on plan 2, 5, or 10. A registered non-self direct referrer is fixed at registration; zero address means no referrer. The referrer's active plan sets 50%, 60%, or 82% of the buyer's initial or upgrade payment. Upgrades 2 to 5, 2 to 10, and 5 to 10 pay the current configured difference. There is no downstream compensation or retroactive recalculation. Direct transfer failure creates a deferred claim. Admin withdrawal is a separate operation. Owner controls include prices, basis-point splits, admin wallet, and Verify connection.

Verify issues a separate ERC-721 certificate through authorized sources. Status 0 means absent, 1 active, 2 revoked. isOfficial checks record existence, so it may be true for revoked records. Revocation preserves the token and ownership. Origin 2 links an authorized collectible mint to its source token, while origin 5 can certify initial Referral registration with origin ID 0 and empty URI. Referral upgrade certificate issuance is not specified. ProcessorV2 has no direct Verify integration in the supplied summary.

The source notes do not establish an independent audit, verified deployment code, full ABI, or operational state. Full addresses are omitted until verified for the selected environment.
