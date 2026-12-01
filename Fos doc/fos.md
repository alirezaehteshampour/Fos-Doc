<!-- Generated from current content/docs by scripts/generate-doc-artifacts.py. -->

# FOS Protocol Overview

FOS offers **Fos Digital Collectibles** with protocol-defined **promotional distributions**, independent single-level referral plans, and optional authenticity certificates on **Robinhood Chain** (4663). `ProcessorV3` verifies the committed **drand evmnet** signature on-chain and deterministically selects eligible mint records.

## Components

| Component | Responsibility |
| :--- | :--- |
| `FOSNFTV3` | Mint collectibles, route admin fees, and fund free positions |
| `ProcessorV3` | Store cycles, verify beacon signatures, select records, and process allocations or eligible refunds |
| `ReferralV3` | Register users, maintain their fixed direct referrer, and process plans and upgrades |
| `FOSPrize` | Count eligible wallets, track growth campaign points, and distribute campaign funds |
| Verify | Register authenticity for eligible mints, initial referral registrations, and campaign allocations |

The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values.

## Collection accounting

| Collection | Type ID | Nominal label | Admin fee | Admin per paid mint | Pool contribution per position |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | 3 | $3 | 5% | $0.15 | $2.85 |
| Samurai | 13 | $13 | 3% | $0.39 | $12.61 |
| Noble | 25 | $25 | 2% | $0.50 | $24.50 |

Dollar labels are product examples. Contract payments, contributions, allocations, and refunds use native ETH at the configured prices, with integer rounding. Read the selected cycle's settings before signing.

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. `FOSNFTV3` supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient `FOSNFTV3` funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle. The first 100 mint records have two selection entries each; the other 400 have one, creating 600 weighted entries. After a record is selected, all copies of that record are removed. Each record can be selected once, while different records belonging to one wallet can receive separate allocations. Double weight does not guarantee selection or exactly double the final inclusion probability.

The first selected record receives 50% of the pool, six receive 5% each, and ten receive 2% each. Rounding residue goes to the primary recipient. Failed direct transfers remain owed through `pendingWithdrawals` and `claim()`.

## Cycle completion

The last mint closes its cycle and opens the next immediately. Finalization is a separate transaction. At closure, the cycle commits to the current drand round plus 100. With three-second beacons, finalization normally occurs about 5 minutes after closure. The keeper checks every 8 seconds. From 6.5 minutes after closure the app attempts finalization with a mint, and from 7 minutes it offers manual finalization when the exact signature is available. Anyone can submit the committed signature once the contract’s time and state checks pass. The contract verifies the BLS signature on-chain. A closed, unfinalized cycle becomes eligible for pool-contribution refunds after seven days. See [complete mechanics](/docs/protocol/mechanics).

## Referral plans

| Referrer's active plan | Direct-referral payment share | Administrative allocation |
| :--- | ---: | ---: |
| $2 | 50% | 50% |
| $5 | 60% | 40% |
| $10 | 82% | 18% |

The referrer's own plan at payment time sets the percentage for registration and upgrades. The buyer's selected plan determines the payment amount. Without a direct referrer, 100% of the payment is the administrative allocation. This does not mean the complete allocation is transferred to one wallet. Upgrades 2→5, 2→10, and 5→10 pay the current configured price difference and keep the original referrer. Referral plans do not alter collectible selection weights.

The administrative allocation varies with the direct referrer’s active nominal $2, $5 or $10 plan: 50%, 40% or 18% of the payment, respectively, or 100% without a direct referrer. These are the amounts remaining after the direct-referral commission, not a statement that the complete allocation is transferred to one wallet. During the growth campaign, this administrative allocation funds `FOSPrize`.

## References

- [Networks and infrastructure](/docs/protocol/platform)
- [Collection mechanics](/docs/protocol/mechanics)
- [Referral](/docs/referral)
- [Launch contract addresses](/docs/technical/smart-contracts)
- [Growth campaign](/docs/campaigns/growth)
- [Technical reference](/docs/technical)
- [Operational funding](/docs/technical/operations)
- [Roadmap](/docs/roadmap)

The contract descriptions follow the supplied implementation summaries. This documentation repository does not contain verified Solidity source, a complete ABI bundle, or independent audit reports.

# Platform Infrastructure

## Networks

The FOS launch contracts use **Robinhood Chain**, chain ID **4663**. See the [contract overview](/docs/technical/smart-contracts) for addresses and Blockscout links.

- Chain ID: `4663`
- Native currency: ETH
- RPC: `https://rpc.mainnet.chain.robinhood.com`
- Explorer: [Robinhood Chain Blockscout](https://robinhoodchain.blockscout.com)
- Network documentation: [Robinhood Chain](https://docs.robinhood.com/chain)

Confirm `eth_chainId` and the contract address before signing.

## Public randomness

The final mint closes the active cycle and immediately opens the next. A separate transaction finalizes the closed cycle. At closure, the cycle commits to the current drand round plus 100. With three-second beacons, finalization normally occurs about 5 minutes after closure. The keeper checks every 8 seconds. From 6.5 minutes after closure the app attempts finalization with a mint, and from 7 minutes it offers manual finalization when the exact signature is available. Anyone can submit the committed signature once the contract’s time and state checks pass. The contract verifies the BLS signature on-chain. A delivery service cannot substitute its own random value. See [mechanics](/docs/protocol/mechanics).

## ETH pricing and gas

Dollar values are nominal product labels. Read exact ETH prices and stored cycle settings from the contract. Free positions require zero purchase value, but network gas applies. A caller who finalizes a cycle pays finalization gas; a mint-assisted finalization can therefore cost more than an ordinary mint. Gas price and execution cost vary.

## Wallet and repository boundaries

Use a compatible EVM wallet configured for Robinhood. MetaMask and Coinbase Wallet are integration targets; verify actual connector support in the main application. This repository serves documentation, search, and an informational AI assistant; it does not implement the transaction app or hold user private keys.

Contracts hold pool funds, free-position reserves, and deferred liabilities under their accounting rules. A wallet-based interface does not mean funds never enter a contract.

## Visibility

Distinguish active-cycle minting from closed cycles awaiting their committed beacons. Display the closure time, committed beacon round, finalization or refund transaction, selected records, and paid or deferred amounts. The next cycle can accept mints before a previous cycle is finalized.

# Collection & Protocol Mechanics

## Minting and configuration

Call `buyAndMint` with the collection and token URI on `FOSNFTV3` on Robinhood Chain using the verified ABI. Only `FOSNFTV3` may register the resulting mint record and matching pool contribution in `ProcessorV3`. The current `FOSNFTV3` and `ReferralV3` integrations record authenticity through `certifyFromContract` without minting a second NFT. `FOSNFTV3` submits `ORIGIN_LOTTERY`, its token ID and the purchaser. Initial `ReferralV3` registration submits `ORIGIN_REFERRAL`, `uint256(uint160(user))` and the user. Referral upgrades do not create a new registration certification in this path. Verify is a separate registry; its manual-issuance capabilities, read interfaces and revocation permissions must be checked against the verified registry ABI separately from these integration calls. Record existence does not establish current validity.

The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values.

Ownership transfers in two steps. The current owner proposes the new wallet, and that wallet accepts. A cycle can hold at most 1,000 mint positions and must select at least one mint record. The token URI is limited to 256 bytes. Verify failures do not block minting or registration. A failed report to `FOSPrize` does not revert either transaction.

## Prices and accounting

| Collection | Type ID | Nominal label | Admin fee | Admin per paid mint | Pool contribution per position |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | 3 | $3 | 5% | $0.15 | $2.85 |
| Samurai | 13 | $13 | 3% | $0.39 | $12.61 |
| Noble | 25 | $25 | 2% | $0.50 | $24.50 |

Dollar labels are product examples. Contract payments, contributions, allocations, and refunds use native ETH at the configured prices, with integer rounding. Read the selected cycle's settings before signing.

```text
adminCut = price * adminBps / 10000
prizeShare = price - adminCut
```

During the growth campaign, admin fees from paid mints fund `FOSPrize`. Outside that window, the mint contract retains the admin fee. The configured pool contribution goes to `ProcessorV3`. No further admin fee is deducted from recipient allocations.

## Free positions in every cycle

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. `FOSNFTV3` supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient `FOSNFTV3` funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle.

Keep enough `FOSNFTV3` funding for each upcoming free contribution and an appropriate future-cycle reserve. Check timing and actual balances before minting or withdrawing; finalization gas is a separate keeper budget.

## Beacon commitment and cycle lifecycle

FOS uses **drand evmnet**, a public threshold-BLS randomness beacon operated by the League of Entropy. The reported beacon interval is **3 seconds**. `ProcessorV3` stores the beacon public key at deployment; it cannot be changed.

1. Each successful mint adds the next numbered position to the active cycle for its collection.
2. The final position closes that cycle in the same transaction. `ProcessorV3` commits to the current drand beacon round plus **100**, approximately **5 minutes** ahead at a three-second interval. That future signature is not available when the commitment is made.
3. The next collection cycle opens **immediately**, while the closed cycle awaits finalization.
4. After the committed beacon is published and its scheduled time has arrived, anyone can submit its signature through `finalizeDraw`.
5. `ProcessorV3` checks the BLS signature on-chain against its fixed deployment public key, the exact committed beacon round, the scheduled time, and the cycle's terminal status. Invalid, early, repeated, or refunded-cycle finalization is rejected.
6. Successful finalization selects the eligible mint records and attempts their ETH allocations in that transaction. Rejected transfers become deferred claims.

## Selection weights and reproducibility

```text
randomness = keccak256(drand signature)
seed       = keccak256(randomness, collectionType, roundId)
pick i     = keccak256(seed, i) mod remainingPoolSize
```

These formulas describe the selection sequence, not a complete ABI or byte-encoding specification. Exact encodings, integer types, pool ordering, and removal order must match verified `ProcessorV3` code when independently reproducing a result. Use the contract's public `selectWinners` function with its verified ABI where appropriate. The FOS hash of the signature must not be replaced by an API field without checking the contract's exact hash rule.

The first 100 mint records have two selection entries each; the other 400 have one, creating 600 weighted entries. After a record is selected, all copies of that record are removed. Each record can be selected once, while different records belonging to one wallet can receive separate allocations. Double weight does not guarantee selection or exactly double the final inclusion probability.

## Allocations and claims

| Selection order | Records | Group share | Share per record |
| :--- | ---: | ---: | ---: |
| First | 1 | 50% | 50% plus integer-rounding residue |
| Next six | 6 | 30% | 5% |
| Next ten | 10 | 20% | 2% |

These are the protocol allocation groups; read the selected cycle’s stored settings before signing. Payments are attempted directly. Failed transfers are recorded in `pendingWithdrawals` and can be collected through `claim()`. A failed direct transfer does not erase the liability.

## Who completes a closed cycle?

| Route | Availability and behavior |
| :--- | :--- |
| FOS keeper | Polls every 8 seconds, fetches the committed evmnet signature, and submits it when eligible; normal completion is approximately 5 minutes after closure, not a deadline guarantee |
| Mint-assisted finalization | After 6.5 minutes from closure, the app attempts to include eligible finalization with a user's mint; that user pays the additional gas |
| Public app action | After 7 minutes from closure, the app exposes a finalization action when the exact signature is available; a connected user pays gas |
| Explorer or independent client | Anyone can call `finalizeDraw` with the correct signature using the verified ABI, as soon as the contract's beacon/time checks permit |

The app measures both thresholds from cycle closure. Independent callers can submit as soon as the contract checks pass. An unconnected user is prompted to connect a wallet. If another caller completes the cycle first, refresh the state and hide the action; a stale transaction may revert and still consume gas.

For mint-assisted completion, signature-fetch or preparation errors fall back to an ordinary mint. The application must handle finalization races and failures without making an eligible ordinary mint depend on successful finalization. This behavior belongs to the main application; this documentation website does not implement wallet transactions.

The caller cannot choose a different valid signature for the committed beacon. With the same stored cycle and signature, selection is deterministic regardless of caller or submission time. Delayed finalization does not create a new selection outcome. This does not remove beacon-availability, network, or contract risks.

## Seven-day pool-contribution recovery

`refundRound` is public and requires all three conditions: the cycle is closed, it has not been finalized, and at least **604,800 seconds (7 days)** have elapsed since closure. The delay is fixed at deployment. A separate transaction is required; there is no automatic execution and no dedicated app button in the supplied integration. The caller pays gas and can use the explorer or an independent client.

The transaction returns **each position's pool contribution** to that position's recorded purchaser. It does not return the purchase's admin fee or network gas. A free position's system-funded contribution is returned to that free position's purchaser too. Rejected transfers become claimable deferred balances through `claim()`.

A refunded cycle is terminal and cannot be finalized. A finalized cycle cannot be refunded. If both transactions compete after the deadline, the first valid terminal transition confirmed on-chain determines the state; the later incompatible transaction is rejected. No administrator can manually choose recipients or take the cycle pool through this recovery route.

The recovery conditions concern elapsed time and cycle state; they do not require anyone to prove a permanent drand outage. Temporary beacon or connectivity problems may also leave a cycle pending. Public finalization can proceed while its contract checks remain satisfied and the cycle has not been refunded.

See [contract processing](/docs/technical/allocation-contract), [application behavior](/docs/technical/application), [funding operations](/docs/technical/operations), and [economics](/docs/market-insights/economics).

# Referral Program

`ReferralV3` is independent of NFT purchases and cycle allocations. Each wallet registers once with a plan and, optionally, an existing registered direct referrer.

## Plans and payment splits

| Referrer's active plan | Share of a direct referral's payment | Administrative allocation |
| :--- | ---: | ---: |
| $2 plan | 50% | 50% |
| $5 plan | 60% | 40% |
| $10 plan | 82% | 18% |

The **referrer's own active plan at payment time** determines the split, for both registration and upgrades. The buyer's plan determines the payment amount, not the commission percentage. Without a referrer, 100% is the administrative allocation. This allocation is an accounting share, the amount remaining after the direct-referral commission; it does not mean the complete allocation is transferred to one wallet. The plan USD targets are $2, $5, and $10. A dedicated pricing wallet automatically updates the contract’s ETH prices based on the market price of ETH. The owner does not hold this pricing role. Each price can change at most once per day, by up to 10% per change, and must stay within 25% to 400% of its deployment-day ETH price. During the growth campaign, each price must also stay within 20% of its ETH price when the campaign started. The exact transaction amount is determined by the ETH price stored in the contract.

## Register and share

Call `register` with tier **2**, **5**, or **10** and exact configured payment. The referrer must already be registered and cannot be the registering wallet. Use the zero address to register without a referrer. The wallet address identifies the referral link; `referredBy` records the direct referrer permanently. A registration with a referrer increases that referrer's `referralCount` by one.

## Upgrade by paying the difference

Registered users may call `upgrade` to move 2→5, 2→10, or 5→10. Downgrades and registering the same wallet again are prohibited.

```text
cost = tierPrice[newTier] - tierPrice[oldTier]
```

Read `getUpgradeCost` and the current prices before submitting. Nominal differences are $3, $8, and $5 respectively; actual payment uses the current configured ETH difference. The upgrade is split with the **same original direct referrer**. Without one, the full upgrade payment is the administrative allocation.

## Referral points

Buddy, Samurai, and Noble mints award 2, 4, and 6 points respectively, including gas-only mints. On initial registration, the buyer and their direct referrer each receive 1, 2, or 3 points for a $2, $5, or $10 plan respectively. An upgrade awards only the buyer the difference between the two plans’ point values. The direct referrer receives no upgrade points. Deployer, keeper, and contract admin wallets receive no points and are excluded from the user count. A counted user is an eligible wallet with at least one point.

## Example

1. A has the $2 plan. B registers through A with the $2 plan. A receives 50% of that payment, nominally $1.
2. A upgrades to the $10 plan.
3. B later upgrades from $2 to $5 and pays the nominal $3 difference.
4. A receives a nominal $2.46 direct-referral commission and the remaining $0.54 is the administrative allocation.

If A had stayed on the $2 plan, even a $10 registration by B would use A's 50% rate. A's upgrade changes only subsequent payments; previous payments are never recalculated.

## Single-level accounting

If A refers B and B refers C, A can receive a share of B's registration and upgrades. C's registration and upgrades can pay B, not A. Plan levels are price/commission plans, not additional generations of referral compensation.

## Direct payment and deferred claims

The contract attempts direct ETH payment to the referrer. If that transfer fails, it records the amount in `pendingWithdrawals`; the referrer uses `claim()` to collect it. `withdraw()` is for the admin's available balance, not the referrer's claim function.

## Configuration and risk

Ownership transfers in two steps. The current owner proposes the new wallet, and that wallet accepts. The pricing wallet maintains strictly ordered ETH prices for the three plans. The admin wallet is locked during the growth campaign. Verify failures do not block minting or registration. A failed report to `FOSPrize` does not revert either transaction.

During the growth campaign, the administrative allocation funds `FOSPrize`. Referral payments depend on direct-referral activity. Any applicable tax obligations remain the user’s responsibility.

See [Referral Contract](/docs/technical/referral-contract) and [Verify](/docs/technical/verification-contract).

# Community & Incentives

Buddy, Samurai, and Noble mints award 2, 4, and 6 points respectively, including gas-only mints. On initial registration, the buyer and their direct referrer each receive 1, 2, or 3 points for a $2, $5, or $10 plan respectively. An upgrade awards only the buyer the difference between the two plans’ point values. The direct referrer receives no upgrade points. Deployer, keeper, and contract admin wallets receive no points and are excluded from the user count. A counted user is an eligible wallet with at least one point.

Points measure participation. Cycle selection weights and direct-referral commissions follow their own contract rules.

## Growth campaign

`FOSPrize` starts the 30-day growth campaign automatically when the eligible wallet count reaches 5,000. Campaign points start at zero and the triggering transaction contributes neither points nor funds. Eligible admin receipts fund milestone allocations at a 50/30/20 split. Ties favor the wallet that first reached the tied score.

See [Leaderboard](/docs/leaderboard), [Campaigns](/docs/campaigns), and the [growth campaign rules](/docs/campaigns/growth).

# Leaderboard

| Action | Buyer points | Direct referrer points |
| :--- | ---: | ---: |
| Buddy mint | 2 | 0 |
| Samurai mint | 4 | 0 |
| Noble mint | 6 | 0 |
| Initial $2 plan | 1 | 1 |
| Initial $5 plan | 2 | 2 |
| Initial $10 plan | 3 | 3 |
| Plan upgrade | Difference between the two plan point values | 0 |

Mint points include gas-only mints. A referral row awards direct referrer points only when the buyer registers with a direct referrer. Deployer, keeper, and contract admin wallets receive no points and are excluded from the user count. A counted user is an eligible wallet with at least one point.

Daily and weekly application/indexer views use UTC boundaries. Campaign points start at zero when the [growth campaign](/docs/campaigns/growth) starts, and the triggering transaction is excluded. In a campaign tie, the wallet that reached the tied score first ranks higher. Points do not guarantee an allocation.

# Growth Campaign

`FOSPrize` is deployed on Robinhood Chain (4663) with fixed growth campaign rules. The 30-day campaign starts automatically when the eligible user count reaches **5,000 wallets**. Live campaign status is available from the [contract](/docs/technical/smart-contracts).

## Start and scoring

Deployer, keeper, and contract admin wallets receive no points and are excluded from the user count. A counted user is an eligible wallet with at least one point. The transaction that starts the campaign contributes neither points nor funds to the campaign. Everyone starts with zero campaign points.

Buddy, Samurai, and Noble mints award 2, 4, and 6 points respectively, including gas-only mints. On initial registration, the buyer and their direct referrer each receive 1, 2, or 3 points for a $2, $5, or $10 plan respectively. An upgrade awards only the buyer the difference between the two plans’ point values. The direct referrer receives no upgrade points. Ties go to the wallet that reached the tied score first. Points do not guarantee an allocation.

## Funding and milestones

Initial funding is the nominal equivalent of **$1,000 in ETH**. During the campaign, admin fees from paid mints and the administrative allocation from referral plan payments flow into the campaign. Cycle pools and deferred user transfers stay outside campaign funding.

Milestones are based on cumulative campaign receipts. ETH thresholds were fixed at deployment using **$1,653.49 per ETH**. The ETH amounts below are rounded for display.

| Total campaign receipts | ETH |
| :--- | ---: |
| $1,000 | 0.6048 |
| $2,000 | 1.2096 |
| $5,000 | 3.0239 |
| $10,000 | 6.0478 |
| $20,000 | 12.0956 |
| $50,000 | 30.2391 |
| $100,000 | 60.4781 |
| $200,000 | 120.9563 |
| $500,000 | 302.3907 |
| $1,000,000 | 604.7814 |
| $2,000,000 | 1,209.5628 |

At a milestone, the unpaid amount is split **50%, 30%, and 20%** among the current first, second, and third ranked wallets. The first distribution requires all three wallets to have at least **10 campaign points each**. When a rank has no eligible recipient, its share carries forward to the next distribution.

## Settlement and deferred transfers

At the end of 30 days, the remaining distributable balance goes to the top three in the same proportions. With two eligible recipients, the balance is split in the ratio **50:30**. One eligible recipient receives the full balance. If nobody qualifies, the balance returns to the deployer.

A failed transfer stays recorded indefinitely for the original recipient. That recipient can withdraw it, and anyone can retry the transfer to the same recipient. Campaign recipients receive a Verify certificate with origin code `6`.

## Contract permissions

The deployer can recover only the initial principal, and only once six months have elapsed since deployment without the campaign starting. During the campaign, admin wallets, free positions, and collection settings are locked. The owner has no withdrawal path for campaign funds. [Pricing limits](/docs/market-insights/economics) also apply throughout the campaign.

See [Leaderboard](/docs/leaderboard) and [Campaign Contract](/docs/technical/campaign-contract).

# Public Roadmap

## Community access

See the [Whitelist](/docs/campaigns/whitelist) and [Free Mint](/docs/campaigns/free-mint) pages for Genesis participation rules.

## Public protocol

The launch contracts on Robinhood Chain (4663) support collectible minting, promotional distributions, direct referrals, and Verify authenticity records. Cycles use their stored settings, commit to future drand beacons when they close, and complete separately after on-chain verification. See the [protocol overview](/docs/protocol) and [contract addresses](/docs/technical/smart-contracts).

## Growth campaign

The deployed `FOSPrize` contract starts its 30-day growth campaign automatically when the eligible user count reaches 5,000 wallets. A wallet counts once it has at least one point. Deployer, keeper, and contract admin wallets are excluded.

The triggering transaction contributes neither points nor funds to the campaign. Campaign points start at zero. Paid mint admin fees and the administrative allocation from referral payments fund the campaign during the 30-day period. Milestone distributions use current campaign rankings and a 50%, 30%, and 20% split. See the [campaign rules and thresholds](/docs/campaigns/growth).

# Policies & Risk Disclosures

## Collectibles and promotional distributions

FOS offers Fos Digital Collectibles and protocol-defined promotional distributions. Paid mints fund the configured cycle contribution and admin fee. Eligible mint records undergo weighted, deterministic selection using a committed future drand beacon. A purchase does not guarantee an allocation, resale value, or financial return. Referral plans are a separate direct-attribution program.

Read [collection mechanics](/docs/protocol/mechanics), [referral rules](/docs/referral), and the [terms](/docs/terms) before participating. Applicable requirements depend on the actual product mechanics and jurisdiction; this documentation is not a legal determination or professional advice.

## Eligibility

The project access policy requires age 18 or older and excludes the United States, Canada, United Kingdom, European Economic Area, China, and sanctioned jurisdictions. Do not bypass restrictions. Actual access controls and their deployment require operational verification.

## Funds and authority

The interface does not require user private keys. Smart contracts hold cycle pools, free-position reserves, and deferred liabilities. `ReferralV3` owner settings and Verify issuer/revocation controls remain part of the system. `ProcessorV3`'s drand public key and seven-day recovery delay are fixed at deployment. Stored cycle settings define each cycle; supported changes generally affect future cycles.

No independent audit, complete ABI bundle, or verified deployment evidence is published by this documentation repository. Blockchain software, wallets, public beacon availability, RPC connectivity, and service operations carry risks.

## Network fees and completion

Users pay network gas for their own transactions. Mint-assisted finalization can add gas to a mint; a direct finalization caller pays its gas. Costs and timing vary. A submitted, reverted, or stale transaction can consume gas without completing its intended action. A successful final mint closes the cycle and opens the next one; the closed cycle still needs eligible finalization.

## Refund and claim scope

A closed, unfinalized cycle is eligible for `refundRound` seven days after closure. It requires an explicit transaction. The refund returns the pool contribution of each position to its recorded purchaser, including a free position's system-funded contribution. Admin fees and network gas are excluded. Finalized cycles cannot be refunded, and refunded cycles cannot be finalized.

Failed direct allocations, refunds, or referral payments remain owed through the specified deferred-claim mechanism. Protect wallet access: a documentation page cannot recover a lost private key or execute a claim for a user.

Completed blockchain transactions are not reversible through this interface. Contract-defined recovery and any applicable statutory rights must be considered separately. Read the [Terms of Service](/docs/terms) and [Privacy Policy](/docs/privacy); nothing here removes mandatory consumer rights.
