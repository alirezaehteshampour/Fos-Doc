<!-- Generated from current content/docs by scripts/generate-doc-artifacts.py. -->

# Technical Documentation

## Repository scope

This Next.js/Fumadocs site implements documentation, search, and a Google Gemini chat route. The transaction application, Solidity contracts, keeper, and monitoring services are separate components. Function names here are references; exact signatures and deployment settings must come from verified source and ABI.

## System

FOSNFT funds per-position contributions in ProcessorV2 on Robinhood Chain. ProcessorV2 commits closed cycles to future drand evmnet beacons, verifies BLS signatures on-chain, and deterministically selects mint records. A new cycle opens as soon as the preceding one closes. Anyone may submit eligible finalization or invoke the specified seven-day recovery. Referral and optional Verify certificates have separate responsibilities.

## References

| Section | Scope |
| :--- | :--- |
| [Smart Contracts](/docs/technical/smart-contracts) | Component boundaries, stored settings, and authority |
| [FOSNFT & ProcessorV2](/docs/technical/allocation-contract) | Contributions, signatures, selection, terminal states, and claims |
| [Referral](/docs/technical/referral-contract) | Registration, direct attribution, plan rates, and upgrades |
| [Verify](/docs/technical/verification-contract) | Certificate origins, roles, and status |
| [Free Mint](/docs/technical/free-mint-contract) | Per-cycle funded positions and separate campaign plans |
| [Campaign](/docs/technical/campaign-contract) | Planned growth incentives and funding constraints |
| [Application](/docs/technical/application) | Wallet interactions, finalization controls, and refresh behavior |
| [Operations](/docs/technical/operations) | FOSNFT reserves, keeper gas, polling, and monitoring |
| [Security](/docs/technical/security) | Signature, timing, state, funds, and role checks |
| [APIs](/docs/technical/apis) | Documentation endpoints and indexing models |

## Site workflow and AI

Use Node.js >=20.9: `npm ci`, `npx fumadocs-mdx`, and `npm run dev`. Build with `npm run build`. Inter is vendored with its license. The chat provider is Google Gemini, model `gemini-2.5-flash`, with current generated documentation and bounded conversation context. Real responses require a server-side `GEMINI_API_KEY` and access to `generativelanguage.googleapis.com`; configuration in one deployment does not configure another. Never place the key in client code or source control.

# Smart Contracts

| Component | Responsibility | Network |
| :--- | :--- | :--- |
| FOSNFT | Minting, exact payment, retained admin funds, funded free positions | Robinhood |
| ProcessorV2 | Authorized records, stored cycles, drand verification, allocations, recovery | Robinhood |
| Referral | Independent plans, fixed direct attribution, upgrades, and payments | Robinhood |
| Verify | Separate ERC-721 origin certificates and active/revoked status | Robinhood |

Only FOSNFT registers mint records with ProcessorV2. Verify is optional for FOSNFT and Referral and requires approval. ProcessorV2 does not directly issue Verify certificates in the supplied structure.

## Collection parameters

The reported reference configuration has **20 positions**, **17 selected mint records**, **double weight for positions 1–5**, and **zero purchase value at positions 5 and 10** in every cycle of each collection. Capacity, recipient group counts and percentages, contribution per position, and weighted positions are stored for each cycle. Read that cycle's actual on-chain settings; do not assume a universal capacity or apply these reference amounts to a differently configured deployment.

| Collection | Type ID | Nominal label | Admin fee | Admin per paid mint | Pool contribution per position |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | 3 | $3 | 5% | $0.15 | $2.85 |
| Samurai | 13 | $13 | 3% | $0.39 | $12.61 |
| Noble | 25 | $25 | 2% | $0.50 | $24.50 |

Dollar labels are product examples. Contract payments, contributions, allocations, and refunds use native ETH at the configured prices, with integer rounding. Read the selected cycle's settings before signing.

## Authority and standards

ProcessorV2 fixes the drand public key and seven-day refund delay at deployment. Capacity, contribution, allocation groups, and weighted-position settings are stored per cycle. Supported setting changes generally affect future cycles; an empty active cycle can be updated where the implementation permits. The administrator cannot supply an arbitrary random value, manually choose recipients, or withdraw the cycle pool.

Referral owner controls include plan prices, split rates, admin wallet, and Verify connection. Verify owner controls approved issuers, origin types, metadata configuration, and revocation. ERC-721 ownership and certificate status are distinct. This reference does not establish proxy architecture, timelocks, multisigs, or an independent audit.

## Deployment validation

Confirm complete addresses, chain ID, bytecode, verified ABI, constructor values, roles, and cycle settings in the selected environment. Shortened addresses are unsuitable for configuration. External protocol descriptions and the supplied implementation summary are not independent verification of deployed FOS code. Mainnet is chain 4663; testnet is 46630.

# FOSNFT & ProcessorV2

## Responsibilities and configuration

FOSNFT mints the collectible, retains admin fees, and funds free-position contributions. Only its authorized path registers records with ProcessorV2. ProcessorV2 stores collection-scoped cycles, holds allocation pools and deferred liabilities, verifies the committed drand signature on-chain, selects records, and processes allocations or eligible refunds. Referral is independent. ProcessorV2 has no direct Verify connection in the supplied structure.

The reported reference configuration has **20 positions**, **17 selected mint records**, **double weight for positions 1–5**, and **zero purchase value at positions 5 and 10** in every cycle of each collection. Capacity, recipient group counts and percentages, contribution per position, and weighted positions are stored for each cycle. Read that cycle's actual on-chain settings; do not assume a universal capacity or apply these reference amounts to a differently configured deployment.

| Collection | Type ID | Nominal label | Admin fee | Admin per paid mint | Pool contribution per position |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | 3 | $3 | 5% | $0.15 | $2.85 |
| Samurai | 13 | $13 | 3% | $0.39 | $12.61 |
| Noble | 25 | $25 | 2% | $0.50 | $24.50 |

Dollar labels are product examples. Contract payments, contributions, allocations, and refunds use native ETH at the configured prices, with integer rounding. Read the selected cycle's settings before signing.

## Free-position reserve

Positions **5 and 10** in the reported configuration are free to the purchaser in **every cycle of Buddy, Samurai, and Noble**. The purchaser sends zero purchase value and pays network gas. FOSNFT supplies the full configured pool contribution from its own balance. Position 5 also has double selection weight; position 10 has ordinary weight.

If FOSNFT cannot fund the next free position, that mint fails. Paying the ordinary purchase price does not bypass a free position. That collection cycle cannot advance past the position until FOSNFT receives enough ETH. The first four paid mints do not generate enough admin fees to fund position 5, so a new cycle needs a carried reserve.

The contract's withdrawable amount protects remaining free positions in currently active cycles, not all future cycles. Operations must also leave a reserve for several upcoming cycles across all three collections. Funding FOSNFT resolves a free-position shortage; funding the keeper wallet serves a separate purpose.

## Commitment and verification

1. Each successful mint adds the next numbered position to the active cycle for its collection.
2. The final position closes that cycle in the same transaction. ProcessorV2 commits to the current drand beacon round plus **20**, approximately **60 seconds** ahead at a three-second interval. That future signature is not available when the commitment is made.
3. The next collection cycle opens **immediately**, while the closed cycle awaits finalization.
4. After the committed beacon is published and its scheduled time has arrived, anyone can submit its signature through `finalizeDraw`.
5. ProcessorV2 checks the signature on-chain against its fixed deployment public key, the exact committed beacon round, the scheduled time, and the cycle's terminal status. Invalid, early, repeated, or refunded-cycle finalization is rejected.
6. Successful finalization selects the eligible mint records and attempts their ETH allocations in that transaction. Rejected transfers become deferred claims.

The deployment fixes the evmnet public key and seven-day recovery delay. The three-second beacon interval and 20-beacon offset give an approximately one-minute wait. The contract rejects a signature for another beacon, an invalid signature, submission before the committed time, and a repeated or incompatible terminal operation. Full deployed addresses, constructor data, and ABI must be verified before integration.

## Deterministic selection

```text
randomness = keccak256(drand signature)
seed       = keccak256(randomness, collectionType, roundId)
pick i     = keccak256(seed, i) mod remainingPoolSize
```

These formulas describe the selection sequence, not a complete ABI or byte-encoding specification. Exact encodings, integer types, pool ordering, and removal order must match verified ProcessorV2 code when independently reproducing a result. Use the contract's public `selectWinners` function with its verified ABI where appropriate. The FOS hash of the signature must not be replaced by an API field without checking the contract's exact hash rule.

The first five positions each contribute two selection entries; the remaining positions contribute one. A 20-position reference cycle therefore begins with **25 weighted entries**. After a record is selected, all its entries are removed. Each mint record can be selected at most once per cycle. One wallet can receive multiple allocations through different records. Double weight describes relative selection weight, not a guaranteed allocation or an exact doubling of final inclusion probability.

## Allocation accounting

| Selection order | Records | Group share | Share per record |
| :--- | ---: | ---: | ---: |
| First | 1 | 50% | 50% plus integer-rounding residue |
| Next six | 6 | 30% | 5% |
| Next ten | 10 | 20% | 2% |

These are the reported group settings. Payments are attempted directly. Failed transfers are recorded in `pendingWithdrawals` and can be collected through `claim()`. A failed direct transfer does not erase the liability.

## Public finalization and recovery

| Route | Availability and behavior |
| :--- | :--- |
| FOS keeper | Polls every 4 seconds, fetches the committed evmnet signature, and submits it when eligible; normal completion is approximately one minute after closure, not a deadline guarantee |
| Mint-assisted finalization | After 90 seconds from closure, the app attempts to include eligible finalization with a user's mint; that user pays the additional gas |
| Public app action | After 3 minutes from closure, the app exposes a finalization action when the exact signature is available; a connected user pays gas |
| Explorer or independent client | Anyone can call `finalizeDraw` with the correct signature using the verified ABI, as soon as the contract's beacon/time checks permit |

The 90-second and three-minute thresholds are application behavior, not permission restrictions on the public contract function. They are measured from cycle closure. The app polls every 30 seconds while in the foreground, so the action can appear about 30 seconds after its threshold. An unconnected user is prompted to connect a wallet. If another caller completes the cycle first, refresh the state and hide the action; a stale transaction may revert and still consume gas.

For mint-assisted completion, signature-fetch or preparation errors fall back to an ordinary mint. The application must handle finalization races and failures without making an eligible ordinary mint depend on successful finalization. This behavior belongs to the main application; this documentation website does not implement wallet transactions.

The caller cannot choose a different valid signature for the committed beacon. With the same stored cycle and signature, selection is deterministic regardless of caller or submission time. Delayed finalization does not create a new selection outcome. This does not remove beacon-availability, network, or contract risks.

`refundRound` is public and requires all three conditions: the cycle is closed, it has not been finalized, and at least **604,800 seconds (7 days)** have elapsed since closure. The delay is fixed at deployment. A separate transaction is required; there is no automatic execution and no dedicated app button in the supplied integration. The caller pays gas and can use the explorer or an independent client.

The transaction returns **each position's pool contribution** to that position's recorded purchaser. It does not return the purchase's admin fee or network gas. A free position's system-funded contribution is returned to that free position's purchaser too. Rejected transfers become claimable deferred balances through `claim()`.

A refunded cycle is terminal and cannot be finalized. A finalized cycle cannot be refunded. If both transactions compete after the deadline, the first valid terminal transition confirmed on-chain determines the state; the later incompatible transaction is rejected. No administrator can manually choose recipients or take the cycle pool through this recovery route.

The recovery conditions concern elapsed time and cycle state; they do not require anyone to prove a permanent drand outage. Temporary beacon or connectivity problems may also leave a cycle pending. Public finalization can proceed while its contract checks remain satisfied and the cycle has not been refunded.

## Interface references

The supplied implementation summary names `finalizeDraw`, `selectWinners`, `getPendingDraws`, `refundRound`, and `claim`. These are exact technical names. Parameter and return types are not supplied here; use verified contract code and ABI rather than guessing signatures. Independently validate the mint record's recorded purchaser and refund recipient mapping, rounding, liability accounting, and terminal-state transitions.

# Referral Contract

Referral manages registered wallets and independent paid plans on Robinhood Chain. It does not mint FOSNFT collectibles, select recipients, or calculate their allocations.

## Initial rates

| Referrer's active plan | Share of a direct referral's payment | Admin share |
| :--- | ---: | ---: |
| $2 plan | 50% | 50% |
| $5 plan | 60% | 40% |
| $10 plan | 82% | 18% |

The **referrer's own active plan at payment time** determines the split, for both registration and upgrades. The buyer's plan determines the payment amount, not the commission percentage. Without a referrer, 100% goes to the admin. Dollar labels are nominal plan names; exact payment is the configured ETH price.

## Specified write interfaces

| Function | Behavior |
| :--- | :--- |
| `register(address referrer, uint256 tier)` | Register once with tier 2/5/10 and exact configured ETH payment |
| `upgrade(uint256 newTier)` | Upgrade 2→5, 2→10, or 5→10 for the current price difference |
| `claim()` | Withdraw a referrer's deferred transfer balance |
| `withdraw()` | Withdraw available admin funds without taking deferred user liabilities |

The direct referrer must be registered, cannot be self, and cannot be changed after registration. Zero address means no referrer. A referred registration increments `referralCount`; the specification does not describe upgrades as new referral registrations.

## State and reads

| State | Meaning |
| :--- | :--- |
| `isRegistered` | Wallet registration status |
| `userTier` | Wallet's current plan |
| `referredBy` | Fixed direct referrer |
| `referralCount` | Direct registrations referred |
| `totalEarned` | Recorded cumulative referral commissions |
| `pendingWithdrawals` | Deferred ETH owed to the wallet |
| `tierPrice` | Configured ETH price for each plan |
| `tierReferrerBps` | Plan's commission rate in basis points |
| `adminWallet` | Admin beneficiary |

Useful reads are `getUpgradeCost`, `getUserInfo`, `getReferralLink`, and `adminWithdrawable`. The supplied summary does not provide their complete ABI types, so use the verified ABI rather than inventing return tuple layouts. Main specified events are `Registered`, `Upgraded`, and `PaymentDeferred`; event argument signatures are not supplied.

## Accounting

```text
cost = tierPrice[newTier] - tierPrice[oldTier]
refAmount = floor(payment * tierReferrerBps[userTier[directReferrer]] / 10000)
adminAmount = payment - refAmount
```

Without a direct referrer, `refAmount = 0`. The referrer's active plan at payment time applies to registration and upgrade payments. Later plan changes never recalculate already processed payments. Admin funds must exclude `pendingWithdrawals` liabilities.

## Authority and Verify integration

Owner controls include prices, percentages, admin wallet, and Verify connection. Prices must remain strictly ordered 2 < 5 < 10. When Verify is connected and Referral is an approved minter, initial registration issues a certificate with origin type 5, origin ID 0, and empty URI. Upgrade certificate issuance is not defined.

See [public referral examples](/docs/referral). Test ETH prices reported in the specification are not production prices. Validate exact amount enforcement, unauthorized reconfiguration, rejected receiver claims, and reentrancy before deployment.

# Verify Contract

Verify issues a separate ERC-721 certificate for supported official events. It does not hold allocation pools, run referrals, pay allocations, or perform recipient selection.

## Origins

| ID | Constant | Use |
| ---: | :--- | :--- |
| 1 | `ORIGIN_FREE_MINT` | Free mint/campaign |
| 2 | `ORIGIN_LOTTERY` | Official FOSNFT cycle mint |
| 3 | `ORIGIN_STORY` | Story/content |
| 4 | `ORIGIN_ADMIN` | Manual admin issuance |
| 5 | `ORIGIN_REFERRAL` | Initial referral registration |

Owner may define or enable/disable origin types using `setOriginType`.

## Issuance and authorization

- `adminMint(to, originTypeId, originId, uri)` is limited to owner or `adminWallet`.
- `mintFromContract(to, originTypeId, originId, uri)` requires `approvedMinters[msg.sender] == true`.
- Owner authorizes a source with `setApprovedMinter`; the source sets its Verify connection with `setVerifyContract` under its own access controls.
- Ordinary wallets cannot directly mint certificates.

FOSNFT's connected mint path issues origin type 2, `originId = fosTokenId`, and the supplied URI. Referral's connected registration path issues origin type 5, origin ID 0, and empty URI. The specification does not issue a new certificate on referral upgrade. ProcessorV2 has no direct Verify integration in the supplied design.

## Records

Token IDs begin at 1 and increase. `getNftInfo` exposes the record; `totalMinted` gives the issuance count.

| Field | Meaning |
| :--- | :--- |
| `exists` | Record is registered |
| `active` | Current validity flag |
| `originType` | Origin category |
| `originContract` | Source contract or issuing caller |
| `originId` | Source event/asset identifier |
| `minter` | Initial recipient of the Verify NFT |
| `createdAt` | Issuance timestamp |

`minter` records the initial recipient and does not identify the current owner. Read ERC-721 ownership for the current holder. A certificate and its linked FOSNFT are separate tokens.

## Check current status

| Code | Status | Meaning |
| ---: | :--- | :--- |
| 0 | `NOT_REGISTERED` | No record |
| 1 | `OFFICIAL_ACTIVE` | Official and currently active |
| 2 | `OFFICIAL_REVOKED` | Officially issued but revoked |

**`isOfficial(tokenId)` checks existence only. It may return true for a revoked token.** Interfaces must use `getStatus` to display current validity.

Only owner may `revoke(tokenId, reasonCode)`. Revocation sets `active = false`; it does not burn the NFT, transfer ownership, or erase the record/history. Owner also manages approved minters, origins, admin wallet, and URI configuration. `adminWallet` can issue manual certificates but is not described as having owner-only revocation authority.

# Free Mint Architecture

## Free positions in each collection cycle

Positions **5 and 10** in the reported configuration are free to the purchaser in **every cycle of Buddy, Samurai, and Noble**. The purchaser sends zero purchase value and pays network gas. FOSNFT supplies the full configured pool contribution from its own balance. Position 5 also has double selection weight; position 10 has ordinary weight.

If FOSNFT cannot fund the next free position, that mint fails. Paying the ordinary purchase price does not bypass a free position. That collection cycle cannot advance past the position until FOSNFT receives enough ETH. The first four paid mints do not generate enough admin fees to fund position 5, so a new cycle needs a carried reserve.

The contract's withdrawable amount protects remaining free positions in currently active cycles, not all future cycles. Operations must also leave a reserve for several upcoming cycles across all three collections. Funding FOSNFT resolves a free-position shortage; funding the keeper wallet serves a separate purpose.

These positions use the normal FOSNFT mint entry point with zero purchase value and are not a Genesis allowlist feature. Their records enter the same configured selection process as other cycle records. If an eligible cycle is refunded, each free position's funded pool contribution goes to its recorded purchaser.

## Separate Genesis campaign

The roadmap includes a social allowlist and a gas-only Genesis mint window. Publish its contract, eligibility proof format, quotas, dates, metadata, and any cycle eligibility before use. A Verify free-mint origin category does not itself implement a campaign. Do not infer ordinary cycle participation or a particular allocation from a Genesis asset.

See [campaign information](/docs/campaigns/free-mint), [cycle mechanics](/docs/protocol/mechanics), and [operations](/docs/technical/operations).

# Campaign & Leaderboard Design

The roadmap describes a separate growth campaign targeting 5,000 users, a 30-day window, milestones $20k/$50k/$100k/$200k/$500k/$1M/$2M, and 50/30/20 allocations to the top three leaderboard accounts. The supplied specification does not supply a campaign ABI, deployment, automatic activation proof, or funded milestone state. Those remain design targets rather than live guarantees.

## Funding boundary

Only available admin funds may be committed to a campaign. Referral admin receipts vary with the direct referrer's current $2/$5/$10 plan (50%/40%/18%), or 100% without a referrer. FOSNFT retains collection-specific admin fees (5%/3%/2%) but must reserve funding for remaining free positions. Neither ProcessorV2 pools nor deferred user payments may be redirected as campaign revenue.

The supplied summary does not establish automatic routing to a campaign vault. Publish that adapter/funding implementation before treating it as active.

## Required campaign specification

Confirm the user-count source, activation authority/date, funding window, incremental versus cumulative milestone funding, unique snapshots, tie-break rules, rounding, claim eligibility, and recovery behavior. A dollar milestone table is arithmetic, not evidence that funds exist. Do not allocate the same funded balance again at multiple milestones.

## Leaderboard

Product scoring is direct referral +1, Buddy purchase +2, Samurai +4, Noble +6. The supplied summary provides `referralCount` and `purchaseCount`; it does not establish an on-chain global ranking or new points for referral upgrades. Verify the app/indexer scoring and snapshots before making allocation settlement claims.

The campaign is separate from the collection cycle's 17-record selection. Its planned three-account 50/30/20 split must not be confused with the cycle's 1/6/10 collectible groups. See [Growth Campaign](/docs/campaigns/growth).

# Main Application Integration

The wallet transaction application and its keeper are separate from this documentation website. The behavior below follows the supplied implementation summary and must be checked against the deployed app and verified ABI.

## Wallet and minting

1. Confirm Robinhood chain ID: mainnet 4663 or testnet 46630. Use the matching verified addresses.
2. Read the selected collection's active cycle, stored capacity, next position, and exact ETH purchase value.
3. Display zero purchase value at positions 5 and 10 in the reported configuration, plus gas. If FOSNFT reserves are insufficient, explain that the contract needs funding; paying the ordinary price cannot bypass the position.
4. Submit the normal FOSNFT mint call using its verified ABI. Refresh state after a receipt and handle next-position races.
5. At the final position, show that the cycle closed and its future beacon was committed. The next cycle is immediately open; completion of the closed cycle is a separate action.

## Mint-assisted finalization

After 90 seconds from cycle closure, the app attempts to retrieve the eligible committed signature and include finalization with a user's mint. Explain any additional gas before signing. Signature-fetch, preparation, race, or completion failures must fall back safely so a valid ordinary mint can still proceed. Do not present successful finalization as guaranteed by a successful ordinary mint.

## Public finalization action

After three minutes from closure, show the action only when the exact signature is available. Poll every 30 seconds while the page is in the foreground, and refresh on return. A user without a connected wallet is prompted to connect. After another caller or the current user completes the cycle, refresh allocations and hide the action. Recheck terminal status before submission; stale transactions can revert and spend gas.

The contract permits anyone to finalize once the committed signature and time checks are satisfied. The app thresholds control presentation and assistance, not exclusive execution rights. Use the verified ABI for `finalizeDraw`; do not guess parameter types from its name.

## Refund and deferred payments

Show the closed cycle's seven-day eligibility time and terminal state. `refundRound` requires closure, no finalization, and elapsed delay. It has no dedicated button in the supplied app; callers use the explorer or an independent client. Return amounts are per-position pool contributions, including free-position funding, not the full purchase price. Refunded cycles cannot be finalized.

Show direct transfer receipts separately from deferred `pendingWithdrawals`. Rejected allocation or refund transfers remain claimable through `claim()`.

## Referral and certificates

Read current plan prices and rates. Offer registration once per wallet, valid direct attribution or zero address, and upgrades only to higher plans. Read `getUpgradeCost` before signing. Preserve `referredBy` and show that the referrer's active plan determines the share of each payment. Referral `claim()` differs from admin `withdraw()`.

For Verify use `getStatus` for current validity, `getNftInfo` for origin, and ERC-721 ownership for the current holder. `isOfficial` can remain true after revocation. Initial referral registration may issue a certificate; upgrade issuance is not specified.

## Operational views

Expose collection/cycle IDs, stored settings, closure time, committed drand round and scheduled time, signature availability, finalization/refund receipts, selected records, direct payments, and deferred claims. Display FOSNFT free-position funding separately from keeper gas. Use the configured indexer rules for leaderboard points and campaign snapshots; referral upgrades do not create another direct registration.

# Keeper & Funding Operations

## Two separate ETH budgets

| Location | Purpose | Effect of insufficient funds |
| :--- | :--- | :--- |
| FOSNFT contract | Pay the pool contribution of each free position | The affected cycle stops at the free position until FOSNFT is funded |
| Keeper transaction wallet | Pay network gas for finalization transactions | Automatic submission pauses; other callers can still finalize with their own gas |

Cycle contributions already reside in ProcessorV2. Routine finalization does not require an extra deposit into ProcessorV2. Do not use allocation pools or deferred liabilities as an operating budget.

## FOSNFT reserve management

In the reported configuration, positions 5 and 10 of every cycle in each collection require funded contributions. The first four paid mints cannot cover position 5 by themselves. Keep a carried reserve and enough additional funding for several future cycles across all three collections. The contract's withdrawable display protects remaining free positions in active cycles only.

The supplied Buddy test example records **0.00000018 ETH** in admin fees from 18 paid positions and **0.00000038 ETH** in contributions for two free positions: a **0.00000020 ETH shortfall per cycle**. These are test-configuration amounts, not production prices. A reported initial top-up is not a verified current balance. Inspect current prices, contribution settings, active cycles, and actual FOSNFT balance before withdrawing or topping up. See [economics](/docs/market-insights/economics).

## Keeper cycle

The supplied service is a Node.js program, `keeper.js`, run as a persistent system service. It starts with the server and restarts five seconds after exit. Every four seconds it:

1. Reads `getPendingDraws` for closed cycles and their committed beacon rounds.
2. Requests the exact evmnet signature from public drand infrastructure such as `api.drand.sh`.
3. Waits and retries when the beacon is not published or the chain's time check is not satisfied.
4. Submits `finalizeDraw` with the signature, paying network gas from its configured wallet.
5. Records pending count, last completion, errors, wallet balance, and estimated funded finalizations in its status file for the admin panel and monitor.

Another caller may finish a cycle first. Treat that race as a state refresh, not a different selection. Temporary RPC/API failures retry in later cycles. Repeated identical per-cycle errors are deduplicated in the supplied logging behavior. The keeper transports public data; it cannot choose a different valid signature or recipient result.

## Gas budget and monitoring

The supplied observations estimate **1.3–1.6 million gas** per finalization and roughly **0.000026–0.000033 ETH** at the observed gas price. These are reported samples, not independently reproduced measurements or fixed charges. A working reserve for about 20 finalizations was estimated at approximately **0.0007 ETH**. Calculate the actual budget from live estimates and gas price.

The admin panel shows wallet balance and estimated remaining finalizations. A monitoring script checks the status file every five minutes and sends configured operator alerts for stale keeper status, repeated completion errors, fewer than five funded finalizations, and unusually old pending cycles. Alert delivery depends on the deployed monitoring and mail configuration; these services are outside this documentation repository.

## Public completion and recovery

A funded keeper is the usual delivery path. After 90 seconds, the main app attempts mint-assisted completion; after three minutes, it exposes a user action when the signature exists. Any independent client may call the public finalization function once its contract conditions are met. All callers pay their own gas and obtain the same deterministic selection for the same committed signature and stored cycle.

After seven days, a closed and unfinalized cycle is eligible for `refundRound`, which returns pool contributions rather than admin fees or gas. It requires an explicit transaction and has no dedicated app button in the supplied implementation. Once refunded, the cycle cannot be finalized. See [mechanics](/docs/protocol/mechanics) for exact conditions and deferred claims.

# Security & Validation

This reference describes the supplied ProcessorV2 implementation summary and other project specifications. The repository does not include verified Solidity source, a deployment ABI bundle, or independent audit reports. Validate the deployed implementation and constructor values separately.

## Beacon and selection checks

- Verify the immutable evmnet public key, network identity, three-second period, beacon schedule, and 20-round future commitment.
- Bind verification to the exact beacon committed at cycle closure; reject invalid signatures and submission before its scheduled time.
- Match the contract's exact hash encodings, collection/cycle identifiers, pool order, and entry-removal rules when reproducing selection.
- Remove every weighted copy of a selected mint record; allow separate records with the same recipient wallet.
- Verify 1/6/10 group counts, 50/30/20 shares, integer-rounding residue, and stored settings for the actual cycle.
- Confirm that a caller cannot supply an arbitrary seed or manually select recipients. Unique threshold signatures rely on the beacon's cryptographic and threshold-security assumptions.

## State transitions and recovery

The final mint closes the cycle, stores the future beacon commitment, and opens the next cycle immediately. A closed cycle can remain pending while later cycles accept mints. Verify independent pool accounting and commitment storage for every pending cycle.

Finalization must be exactly once. A refund requires closure, no finalization, and at least 604,800 seconds since closure. The deployment-fixed delay cannot be changed. Finalized and refunded states are mutually exclusive; test competing callers, finalization/refund races, repeated requests, early calls, and unsupported cycle IDs. Recovery returns contributions, including system-funded free contributions, to recorded purchasers; it excludes admin fees and gas.

## Funds, permissions, and claims

- Only authorized FOSNFT registrations may create cycle records with matching contributions.
- Free positions require zero purchase value and enough FOSNFT funding. Paid value cannot skip them.
- Current-cycle reserve protection does not budget future cycles; retain additional operating reserves.
- Pool funds and pending user liabilities cannot be treated as available admin or campaign funds.
- Rejected direct allocations or refunds must create correct deferred balances, and claims must resist reentrancy and double collection.
- Referral registration is once per wallet, with fixed non-self direct attribution, exact pricing, higher-plan-only upgrades, and the referrer's current rate.
- Verify issuance requires approval, and revoked certificates preserve existence and ownership while reporting inactive status.

## Delivery and application behavior

A compromised public API must not make an invalid beacon signature acceptable. Beacon outages, RPC failures, or insufficient sender gas can delay finalization. Check the app's 90-second mint-assisted path, three-minute public action, foreground polling, and ordinary-mint fallback. Verify that a stale finalization does not block ordinary minting.

Keep unavailable signatures and pending cycles visible. Do not substitute a server-selected result. Monitor FOSNFT reserves separately from keeper gas. Independent callers can finalize eligible cycles, but someone still has to send and pay for a transaction. Network fees, completion time, and service uptime are variable.

Use audited source, verified roles, appropriate key protection, and meaningful contract tests before relying on deployment claims. These are validation requirements, not certifications provided by the documentation site.

# APIs & Data Models

## Implemented documentation routes

All paths below are relative to the documentation mount, normally `/document`.

| Endpoint | Method | Behavior |
| :--- | :--- | :--- |
| `/api/search` | GET | Fumadocs/Orama current-document search index |
| `/api/chat` | POST | Google Gemini answer using current FOS documentation and bounded conversation context |

Chat accepts a nonempty `message` of up to 2,000 characters and optional `history` containing up to 10 user/assistant messages, each up to 2,000 characters and at most 12,000 characters together. The provider model is `gemini-2.5-flash`. `GEMINI_API_KEY` must be configured server-side, with HTTPS access to `generativelanguage.googleapis.com`. Invalid input returns 400, missing configuration 503, and provider failure 502. The assistant cannot sign transactions, inspect live balances, verify a deployment, or replace professional advice.

## Main-application indexing models

These fields describe information to expose, not a complete contract tuple layout or a published REST API.

| Model | Fields |
| :--- | :--- |
| Referral user | chain, wallet, registration, plan, fixed direct referrer, direct count, cumulative commissions, deferred balance |
| Collectible | contract, token ID, collection/cycle, position, recorded purchaser, weight, mint transaction |
| Cycle | stored capacity/contribution/groups, weighted positions, count, closure time, committed beacon round, scheduled time, pending/finalized/refunded state |
| Allocation or refund | cycle, mint record, recorded recipient, amount, direct-transfer result, deferred amount, claim receipt |
| Certificate | Verify contract, token, origin, initial recipient, current owner, status |

Confirm receipts on the correct chain and contract. Deduplicate events and do not combine a refund with allocations for the same cycle. Distinguish nominal dollar labels from actual ETH amounts.

## Public beacon and contract references

The keeper reads `getPendingDraws`, fetches the exact committed evmnet signature from drand infrastructure, and submits `finalizeDraw`. `selectWinners` supports result reproduction, while `refundRound` and `claim` handle their specified recovery paths. Exact parameters and byte encodings must come from verified code and ABI.

The beacon's deployment-fixed public key and on-chain verification authenticate a signature; an HTTP response alone is not proof of a valid finalization. A failed signature fetch should leave the cycle pending and permit later retry by any caller.
