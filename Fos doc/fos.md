<!-- Generated from current content/docs by scripts/generate-doc-artifacts.py. -->

# FOS Protocol Overview

FOS offers **Fos Digital Collectibles** with protocol-defined **promotional distributions**, independent single-level referral plans, and optional authenticity certificates on **Robinhood Chain**. ProcessorV2 verifies the committed **drand evmnet** signature on-chain and deterministically selects eligible mint records.

## Components

| Component | Responsibility |
| :--- | :--- |
| FOSNFT | Mint collectibles, retain admin fees, and fund free positions |
| ProcessorV2 | Store cycles, verify beacon signatures, select records, and process allocations or eligible refunds |
| Referral | Register users, maintain their fixed direct referrer, and process plans and upgrades |
| Verify | Record authenticity without a second NFT in current FOSNFT and Referral integrations |

The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values.

## Collection accounting

| Collection | Type ID | Nominal label | Admin fee | Admin per paid mint | Pool contribution per position |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | 3 | $3 | 5% | $0.15 | $2.85 |
| Samurai | 13 | $13 | 3% | $0.39 | $12.61 |
| Noble | 25 | $25 | 2% | $0.50 | $24.50 |

Dollar labels are product examples. Contract payments, contributions, allocations, and refunds use native ETH at the configured prices, with integer rounding. Read the selected cycle's settings before signing.

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. FOSNFT supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient FOSNFT funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle. The first 100 mint records have two selection entries each; the other 400 have one, creating 600 weighted entries. After a record is selected, all copies of that record are removed. Each record can be selected once, while different records belonging to one wallet can receive separate allocations. Double weight does not guarantee selection or exactly double the final inclusion probability.

The first selected record receives 50% of the pool, six receive 5% each, and ten receive 2% each. Rounding residue goes to the primary recipient. Failed direct transfers remain owed through `pendingWithdrawals` and `claim()`.

## Cycle completion

The final mint closes the cycle and commits to a future drand beacon 20 rounds ahead. The next cycle opens immediately. Once the signature is published and eligible, anyone can finalize the closed cycle. The keeper normally submits it; the main app also supports mint-assisted and public user finalization. A closed, unfinalized cycle becomes eligible for pool-contribution refunds after seven days. See [complete mechanics](/docs/protocol/mechanics).

## Referral plans

| Referrer's active plan | Direct-referral payment share | Administrative allocation |
| :--- | ---: | ---: |
| $2 | 50% | 50% |
| $5 | 60% | 40% |
| $10 | 82% | 18% |

The referrer's own plan at payment time sets the percentage for registration and upgrades. The buyer's selected plan determines the payment amount. Without a direct referrer, 100% of the payment is the administrative allocation. This does not mean the complete allocation is transferred to one wallet. Upgrades 2→5, 2→10, and 5→10 pay the current configured price difference and keep the original referrer. Referral plans do not alter collectible selection weights.

The administrative allocation varies with the direct referrer’s active nominal $2, $5 or $10 plan: 50%, 40% or 18% of the payment, respectively, or 100% without a direct referrer. These are the amounts remaining after the direct-referral commission, not a statement that the complete allocation is transferred to one wallet. Campaign funding is limited to genuinely available funds after reserved contributions and liabilities.

## References

- [Networks and infrastructure](/docs/protocol/platform)
- [Collection mechanics](/docs/protocol/mechanics)
- [Referral](/docs/referral)
- [Technical reference](/docs/technical)
- [Operational funding](/docs/technical/operations)
- [Roadmap](/docs/roadmap)

The contract descriptions follow the supplied implementation summaries. This documentation repository does not contain verified Solidity source, a complete ABI bundle, or independent audit reports.

# Platform Infrastructure

## Networks

FOSNFT, ProcessorV2, Referral, and Verify interactions use **Robinhood Chain**. ProcessorV2 verifies a public **drand evmnet** beacon signature on Robinhood. Signature delivery uses ordinary public data retrieval followed by an on-chain transaction.

| Network | Chain ID | Native currency | Role |
| :--- | ---: | :--- | :--- |
| Robinhood Chain | 4663 | ETH | User-facing project network |
| Robinhood Chain Testnet | 46630 | Test ETH | Separate testing environment |

Network IDs and currency are corroborated by the [mainnet registry](https://github.com/ethereum-lists/chains/blob/master/_data/chains/eip155-4663.json) and [testnet registry](https://github.com/ethereum-lists/chains/blob/master/_data/chains/eip155-46630.json). Registry metadata does not verify a particular FOS deployment.

- Mainnet RPC: `https://rpc.mainnet.chain.robinhood.com`
- Mainnet explorer: [Robinhood Chain Blockscout](https://robinhoodchain.blockscout.com)
- Testnet RPC: `https://rpc.testnet.chain.robinhood.com/rpc`
- Testnet explorer: [Robinhood testnet explorer](https://explorer.testnet.chain.robinhood.com)
- Network documentation: [Robinhood Chain](https://docs.robinhood.com/chain)

Confirm `eth_chainId` and contract addresses for the selected environment before signing.

## Public randomness

The supplied ProcessorV2 configuration uses drand evmnet, with a beacon every three seconds and a deployment-fixed BLS public key. Closure records a future beacon 20 rounds ahead. A keeper, user, or independent client retrieves that exact signature from public drand infrastructure and submits it for on-chain verification. A delivery service cannot substitute its own random value. See [mechanics](/docs/protocol/mechanics).

## ETH pricing and gas

Dollar values are nominal product labels. Read exact ETH prices and stored cycle settings from the contract. Free positions require zero purchase value, but network gas applies. A caller who finalizes a cycle pays finalization gas; a mint-assisted finalization can therefore cost more than an ordinary mint. Gas price and execution cost vary.

## Wallet and repository boundaries

Use a compatible EVM wallet configured for Robinhood. MetaMask and Coinbase Wallet are integration targets; verify actual connector support in the main application. This repository serves documentation, search, and an informational AI assistant; it does not implement the transaction app or hold user private keys.

Contracts hold pool funds, free-position reserves, and deferred liabilities under their accounting rules. A wallet-based interface does not mean funds never enter a contract.

## Visibility

Distinguish active-cycle minting from closed cycles awaiting their committed beacons. Display the closure time, committed beacon round, finalization or refund transaction, selected records, and paid or deferred amounts. The next cycle can accept mints before a previous cycle is finalized.

# Collection & Protocol Mechanics

## Minting and configuration

Call `buyAndMint(collectionType, tokenURI)` on FOSNFT on Robinhood Chain using the verified ABI. Only FOSNFT may register the resulting mint record and matching pool contribution in ProcessorV2. The current FOSNFT and Referral integrations record authenticity through `certifyFromContract` without minting a second NFT. FOSNFT submits `ORIGIN_LOTTERY`, its token ID and the purchaser. Initial Referral registration submits `ORIGIN_REFERRAL`, `uint256(uint160(user))` and the user. Referral upgrades do not create a new registration certification in this path. Verify is a separate registry; its manual-issuance capabilities, read interfaces and revocation permissions must be checked against the verified registry ABI separately from these integration calls. Record existence does not establish current validity.

The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values.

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

Admin fees remain in FOSNFT. The configured pool contribution goes to ProcessorV2. No further admin fee is deducted from recipient allocations.

## Free positions in every cycle

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. FOSNFT supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient FOSNFT funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle.

Keep enough FOSNFT funding for each upcoming free contribution and an appropriate future-cycle reserve. Check timing and actual balances before minting or withdrawing; finalization gas is a separate keeper budget.

## Beacon commitment and cycle lifecycle

FOS uses **drand evmnet**, a public threshold-BLS randomness beacon operated by the League of Entropy. The reported beacon interval is **3 seconds**. ProcessorV2 stores the beacon public key at deployment; it cannot be changed.

1. Each successful mint adds the next numbered position to the active cycle for its collection.
2. The final position closes that cycle in the same transaction. ProcessorV2 commits to the current drand beacon round plus **20**, approximately **60 seconds** ahead at a three-second interval. That future signature is not available when the commitment is made.
3. The next collection cycle opens **immediately**, while the closed cycle awaits finalization.
4. After the committed beacon is published and its scheduled time has arrived, anyone can submit its signature through `finalizeDraw`.
5. ProcessorV2 checks the signature on-chain against its fixed deployment public key, the exact committed beacon round, the scheduled time, and the cycle's terminal status. Invalid, early, repeated, or refunded-cycle finalization is rejected.
6. Successful finalization selects the eligible mint records and attempts their ETH allocations in that transaction. Rejected transfers become deferred claims.

## Selection weights and reproducibility

```text
randomness = keccak256(drand signature)
seed       = keccak256(randomness, collectionType, roundId)
pick i     = keccak256(seed, i) mod remainingPoolSize
```

These formulas describe the selection sequence, not a complete ABI or byte-encoding specification. Exact encodings, integer types, pool ordering, and removal order must match verified ProcessorV2 code when independently reproducing a result. Use the contract's public `selectWinners` function with its verified ABI where appropriate. The FOS hash of the signature must not be replaced by an API field without checking the contract's exact hash rule.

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
| FOS keeper | Polls every 4 seconds, fetches the committed evmnet signature, and submits it when eligible; normal completion is approximately one minute after closure, not a deadline guarantee |
| Mint-assisted finalization | After 90 seconds from closure, the app attempts to include eligible finalization with a user's mint; that user pays the additional gas |
| Public app action | After 3 minutes from closure, the app exposes a finalization action when the exact signature is available; a connected user pays gas |
| Explorer or independent client | Anyone can call `finalizeDraw` with the correct signature using the verified ABI, as soon as the contract's beacon/time checks permit |

The 90-second and three-minute thresholds are application behavior, not permission restrictions on the public contract function. They are measured from cycle closure. The app polls every 30 seconds while in the foreground, so the action can appear about 30 seconds after its threshold. An unconnected user is prompted to connect a wallet. If another caller completes the cycle first, refresh the state and hide the action; a stale transaction may revert and still consume gas.

For mint-assisted completion, signature-fetch or preparation errors fall back to an ordinary mint. The application must handle finalization races and failures without making an eligible ordinary mint depend on successful finalization. This behavior belongs to the main application; this documentation website does not implement wallet transactions.

The caller cannot choose a different valid signature for the committed beacon. With the same stored cycle and signature, selection is deterministic regardless of caller or submission time. Delayed finalization does not create a new selection outcome. This does not remove beacon-availability, network, or contract risks.

## Seven-day pool-contribution recovery

`refundRound` is public and requires all three conditions: the cycle is closed, it has not been finalized, and at least **604,800 seconds (7 days)** have elapsed since closure. The delay is fixed at deployment. A separate transaction is required; there is no automatic execution and no dedicated app button in the supplied integration. The caller pays gas and can use the explorer or an independent client.

The transaction returns **each position's pool contribution** to that position's recorded purchaser. It does not return the purchase's admin fee or network gas. A free position's system-funded contribution is returned to that free position's purchaser too. Rejected transfers become claimable deferred balances through `claim()`.

A refunded cycle is terminal and cannot be finalized. A finalized cycle cannot be refunded. If both transactions compete after the deadline, the first valid terminal transition confirmed on-chain determines the state; the later incompatible transaction is rejected. No administrator can manually choose recipients or take the cycle pool through this recovery route.

The recovery conditions concern elapsed time and cycle state; they do not require anyone to prove a permanent drand outage. Temporary beacon or connectivity problems may also leave a cycle pending. Public finalization can proceed while its contract checks remain satisfied and the cycle has not been refunded.

See [contract processing](/docs/technical/allocation-contract), [application behavior](/docs/technical/application), [funding operations](/docs/technical/operations), and [economics](/docs/market-insights/economics).

# Referral Program

Referral is independent of NFT purchases and cycle allocations. Each wallet registers once with a plan and, optionally, an existing registered direct referrer.

## Plans and payment splits

| Referrer's active plan | Share of a direct referral's payment | Administrative allocation |
| :--- | ---: | ---: |
| $2 plan | 50% | 50% |
| $5 plan | 60% | 40% |
| $10 plan | 82% | 18% |

The **referrer's own active plan at payment time** determines the split, for both registration and upgrades. The buyer's plan determines the payment amount, not the commission percentage. Without a referrer, 100% is the administrative allocation. This allocation is an accounting share, the amount remaining after the direct-referral commission; it does not mean the complete allocation is transferred to one wallet. Dollar labels are nominal plan names, not ETH conversion quotes; exact payment is the configured ETH price.

## Register and share

Call `register(address referrer, uint256 tier)` with tier **2**, **5**, or **10** and exact configured payment. The referrer must already be registered and cannot be the registering wallet. Use the zero address to register without a referrer. The wallet address identifies the referral link; `referredBy` records the direct referrer permanently. A registration with a referrer increases that referrer's `referralCount` by one.

## Upgrade by paying the difference

Registered users may call `upgrade(uint256 newTier)` to move 2→5, 2→10, or 5→10. Downgrades and registering the same wallet again are prohibited.

```text
cost = tierPrice[newTier] - tierPrice[oldTier]
```

Read `getUpgradeCost` and the current prices before submitting. Nominal differences are $3, $8, and $5 respectively; actual payment uses the current configured ETH difference. The upgrade is split with the **same original direct referrer**. Without one, the full upgrade payment is the administrative allocation.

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

The owner can change plan prices, commission basis points, the admin wallet, and the Verify connection. Price ordering must remain `price(2) < price(5) < price(10)`. Initial documented rates are 5000, 6000, and 8200 basis points out of 10000. Read current settings rather than assuming those values are globally immutable.

Campaign funding is limited to genuinely available funds after reserved contributions and liabilities. Referral activity and commissions are not guaranteed. Referral participation and any tax obligations remain the user's responsibility. Payments depend on actual direct-referral activity and do not guarantee income.

See [Referral Contract](/docs/technical/referral-contract) and [Verify](/docs/technical/verification-contract).

# Community & Growth

## Recognition points

| Action | Product score |
| :--- | ---: |
| Valid direct referral registration | +1 |
| Buddy purchase | +2 |
| Samurai purchase | +4 |
| Noble purchase | +6 |

Referral `referralCount` records direct registrations; `purchaseCount[user][type]` records collection activity. The final app/indexer must define the ranking period, free-position treatment, and tie-breaking. Referral upgrades change the plan and commission rate, not the number of direct registrations; no new upgrade-points rule is supplied.

Points are recognition metrics and are distinct from collectible selection weight and referral commissions. Changing a referral plan does not change the first-five-position double-weight rule in a selection.

## Genesis access

The roadmap proposes social verification through X, Discord, YouTube, and Telegram, followed by a gas-only Genesis campaign for eligible wallets. Actual launch dates, quotas, proof format, and early-adopter benefits require campaign configuration. Genesis eligibility must not be confused with the two configured ordinary cycle positions that are free for the buyer.

## Growth campaign

The planned separate campaign targets 5,000 users and a 30-day window, with milestones and a top-three 50/30/20 split. Activation, funds, deployment, and snapshots are not verified by the supplied deployment evidence. Any funding must use available admin receipts after free-position reserves and deferred user liabilities, never ProcessorV2's cycle pool.

See [Leaderboard](/docs/leaderboard), [Campaigns](/docs/campaigns), [campaign design](/docs/technical/campaign-contract), and the [16-phase roadmap](/docs/roadmap).

# Leaderboard

The FOS product scoring design recognizes valid direct referral registrations (+1), Buddy mints (+2), Samurai mints (+4), and Noble mints (+6), including gas-only mints.

| Action | Points |
| :--- | ---: |
| Valid direct referral registration | +1 |
| Referral upgrade | 0 |
| Buddy mint, paid or gas-only | +2 |
| Samurai mint, paid or gas-only | +4 |
| Noble mint, paid or gas-only | +6 |

These are application/indexer scoring rules, not an on-chain global ranking. Count each successful mint once, including configured gas-only positions, and each valid direct registration once for its direct referrer. Referral upgrades add zero points. Use UTC boundaries for daily and weekly activity periods; publish the exact weekly cutoff and campaign snapshot rules before settlement.

The contract summary describes `referralCount` and `purchaseCount[user][type]`. These counters alone do not establish a ranking API, time-window attribution, tie-breaking, or campaign eligibility. The application/indexer must apply the scoring rules consistently to confirmed activity and avoid duplicate counting.

Campaign eligibility, snapshots, tie-breaks and funded allocations follow separately published campaign rules. Points do not guarantee an allocation.

## Separate mechanisms

- Referral plan level determines the share of future payments from direct referrals.
- Collectible position determines 2× or 1× selection weight in a collection cycle.
- Leaderboard points measure activity for recognition and any separately configured campaign.

None of these substitutes for another. A wallet may hold several cycle collectibles and receive multiple allocations through distinct collectibles; the leaderboard does not choose those recipients.

## Planned growth campaign

The roadmap describes top-three campaign allocations at funded milestones with a 50/30/20 split. The campaign remains a separate design whose deployment and funding are not confirmed by the supplied update. See [Growth Campaign](/docs/campaigns/growth) for targets and [technical constraints](/docs/technical/campaign-contract).

# Public Roadmap

This is a development roadmap, not evidence that every feature has launched. The current core specification places user-facing contracts on Robinhood Chain, uses drand evmnet signatures verified by ProcessorV2, and provides three referral plans. Genesis/campaign contracts, launch status, and future features need separate deployment confirmation.

## Phase 1 — Community Introduction & Whitelist Access Program

This phase focuses on onboarding the first members of the ecosystem and establishing a foundation of verified early supporters.

- Launch of the official website and ecosystem overview
- Introduction of the FOS Protocol across the community channels
- Opening of the Whitelist Access Program for early adopters
- Participation-based tasks designed to help users learn about the platform and engage with the community
- Whitelisted users receive priority access to the next participation stage

The Whitelist is a contribution-based access layer, not a financial feature. It is designed to recognize genuine community participation rather than speculation.

## Phase 2 — Genesis Free-Mint Access (Whitelisted Users Only)

Following the whitelist period, a dedicated Free-Mint Campaign is opened exclusively to verified members.

- Whitelisted users may mint selected FOS Digital Collectibles
- Participation requires network gas only (no protocol fee during this window)
- Genesis assets and any ProcessorV2 cycle eligibility must follow the separately published campaign configuration
- The objective of this phase is to reward early contributors and establish the first active user base

This phase reinforces our principle of accessibility and loyalty recognition, while remaining fully aligned with the protocol's product-first architecture.

## Phase 3 — Limited-Access Application Release (Stability Validation Stage)

Before enabling full public access, the platform enters a restricted availability period.

- The application is opened to a limited number of users
- System performance, UX behavior, and contract execution are monitored
- Feedback from real-world usage is incorporated
- Technical and operational stability are validated

Only after the protocol demonstrates reliability in this controlled environment does the platform proceed to full availability.

## Phase 4 — Public Launch & Open Access

After stability validation, the protocol becomes publicly accessible.

- Full public access to the application
- Ongoing onboarding of new participants
- Continued growth through community-driven initiatives
- Expansion of ecosystem transparency and engagement tools

Cycles follow their stored settings and asynchronous randomness lifecycle. Authorized owner controls and public-beacon delivery operations remain part of the documented architecture.

## Phase 5 — Growth Campaign (Activated at 5,000 Users)

Once the ecosystem reaches 5,000 verified participants, the protocol activates a time-limited Growth Campaign Layer as defined in the technical and economic documentation.

- The campaign operates for a predefined time window
- A separately configured campaign may receive available admin funds after free-position reserves and deferred-user liabilities
- Distributions occur based on milestone thresholds
- Allocation follows a published structure and is tied to leaderboard performance and contribution ranking

Participation in the campaign is optional, does not affect product purchase consideration, and remains strictly promotional in nature.

## Phase 6 — FOS Lab: Innovation Playground

FOS Lab is where new ideas are born, tested, and refined together with the community.

This is a controlled experimental environment where we introduce and test new participation mechanics, new pool structures, and new interaction models — without affecting the stability of the live system.

**What users get:**
- Early access to experimental features
- A safe testing space separate from the main platform
- Opportunities to share feedback and influence feature development
- A community-driven innovation loop

FOS Lab is where ideas evolve into real features.

## Phase 7 — Desktop Experience Upgrade

FOS expands beyond mobile with a fully-optimized desktop experience designed for active users and long session interaction.

**What users get:**
- A redesigned interface for large screens
- Enhanced navigation and workspace layout
- Better visibility of cycles, history, and activity
- A smoother, more efficient user workflow

Whether you're on mobile or desktop, FOS delivers a consistent, high-quality experience.

## Phase 8 — Expanded Wallet Support

FOS becomes even more accessible by supporting a wider range of Web3 wallets.

**What users get:**
- Support for more browser and mobile wallets
- WalletConnect integration for universal access
- Smoother onboarding for new users
- Future-ready design for smart-wallet standards

Our goal is simple: use the wallet you like — and connect instantly.

## Phase 9 — Multi-Chain Expansion

FOS expands to compatible EVM networks through a security-first rollout strategy.

**What users get:**
- Access to FOS across multiple chains
- Faster transaction options depending on network
- Broader ecosystem participation
- Seamless experience across supported networks

Expansion follows a careful, audit-guided deployment path to ensure stability and trust.

## Phase 10 — Dashboard V2: Transparency Reinvented

Dashboard V2 introduces a new level of clarity, insight, and system visibility.

**What users get:**
- Deeper participation and engagement analytics
- Clear contribution and cycle activity views
- Historical timeline of ecosystem behavior
- Real-time system and transaction insights

Dashboard V2 strengthens our commitment to openness, fairness, and transparency.

## Phase 11 — Advanced User Profile

Built on the foundation of Dashboard V2, the Advanced User Profile transforms the wallet into a living participation identity.

**What users get:**
- Profile identity with optional avatar
- Personal activity timeline
- Participation footprint and engagement history
- Non-financial reputation indicators

Profiles reflect how users grow inside the ecosystem, not just what they hold.

## Phase 12 — Priority Access Mode

Active and committed users gain access to exclusive early-entry opportunities in selected cycles.

**What users get:**
- Early participation windows for top contributors
- Access opportunities based on engagement and consistency
- Recognition through participation effort — not entitlement
- Occasional access to special pools and events

This feature celebrates loyal members who help grow and support the ecosystem.

## Phase 13 — Loyalty Framework

A structured loyalty layer that acknowledges long-term participation and positive ecosystem behavior.

**What users get:**
- Progression based on engagement consistency
- Recognition for holding collectibles
- Participation-based milestones
- Community-value alignment

The loyalty framework is built on trust, contribution, and continuity.

## Phase 14 — Time-Based Digital Collectibles

Collectibles that evolve over time through progressive engagement and responsible holding behavior.

**What users get:**
- Unlockable attributes over time
- Holding-based collectible progression
- Optional transformation mechanics
- A visual reflection of participation history

Time becomes part of the collectible's story and identity.

## Phase 15 — Missions & Group Participation Quests

Participation becomes collaborative and goal-driven through personal and group missions.

**Individual Missions:**
- Engage across cycles
- Complete activity milestones
- Unlock progression achievements

**Group (Squad) Missions:**
- Team-based participation journeys
- Shared targets and milestones
- Cooperative progress experiences

This transforms ecosystem participation into an interactive community adventure.

## Phase 16 — Community Voting & Participation Governance

A gradual introduction of responsible user-driven decision participation.

**What users get:**
- Voting on selected feature proposals
- Participation-aligned voting conditions
- Optional gated voting groups
- Feedback-guided evolution of the ecosystem

Governance is introduced thoughtfully — step-by-step, with stability first.

# Policies & Risk Disclosures

## Collectibles and promotional distributions

FOS offers Fos Digital Collectibles and protocol-defined promotional distributions. Paid mints fund the configured cycle contribution and admin fee. Eligible mint records undergo weighted, deterministic selection using a committed future drand beacon. A purchase does not guarantee an allocation, resale value, or financial return. Referral plans are a separate direct-attribution program.

Read [collection mechanics](/docs/protocol/mechanics), [referral rules](/docs/referral), and the [terms](/docs/terms) before participating. Applicable requirements depend on the actual product mechanics and jurisdiction; this documentation is not a legal determination or professional advice.

## Eligibility

The project access policy requires age 18 or older and excludes the United States, Canada, United Kingdom, European Economic Area, China, and sanctioned jurisdictions. Do not bypass restrictions. Actual access controls and their deployment require operational verification.

## Funds and authority

The interface does not require user private keys. Smart contracts hold cycle pools, free-position reserves, and deferred liabilities. Referral owner settings and Verify issuer/revocation controls remain part of the system. ProcessorV2's drand public key and seven-day recovery delay are fixed at deployment. Stored cycle settings define each cycle; supported changes generally affect future cycles.

No independent audit, complete ABI bundle, or verified deployment evidence is supplied by this documentation repository. Blockchain software, wallets, public beacon availability, RPC connectivity, and service operations carry risks.

## Network fees and completion

Users pay network gas for their own transactions. Mint-assisted finalization can add gas to a mint; a direct finalization caller pays its gas. Costs and timing vary. A submitted, reverted, or stale transaction can consume gas without completing its intended action. A successful final mint closes the cycle and opens the next one; the closed cycle still needs eligible finalization.

## Refund and claim scope

A closed, unfinalized cycle is eligible for `refundRound` seven days after closure. It requires an explicit transaction. The refund returns the pool contribution of each position to its recorded purchaser, including a free position's system-funded contribution. Admin fees and network gas are excluded. Finalized cycles cannot be refunded, and refunded cycles cannot be finalized.

Failed direct allocations, refunds, or referral payments remain owed through the specified deferred-claim mechanism. Protect wallet access: a documentation page cannot recover a lost private key or execute a claim for a user.

Completed blockchain transactions are not reversible through this interface. Contract-defined recovery and any applicable statutory rights must be considered separately. Read the [Terms of Service](/docs/terms) and [Privacy Policy](/docs/privacy); nothing here removes mandatory consumer rights.
