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
| Verify | Separate authenticity registry; current integrations do not mint a second NFT | Robinhood |

Only FOSNFT registers mint records with ProcessorV2. Verify is optional for FOSNFT and Referral and requires approval. ProcessorV2 does not directly issue Verify certificates in the supplied structure.

## Collection parameters

The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values.

| Collection | Type ID | Nominal label | Admin fee | Admin per paid mint | Pool contribution per position |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | 3 | $3 | 5% | $0.15 | $2.85 |
| Samurai | 13 | $13 | 3% | $0.39 | $12.61 |
| Noble | 25 | $25 | 2% | $0.50 | $24.50 |

Dollar labels are product examples. Contract payments, contributions, allocations, and refunds use native ETH at the configured prices, with integer rounding. Read the selected cycle's settings before signing.

## Authority and standards

ProcessorV2 fixes the drand public key and seven-day refund delay at deployment. Capacity, contribution, allocation groups, and weighted-position settings are stored per cycle. Supported setting changes generally affect future cycles; an empty active cycle can be updated where the implementation permits. The administrator cannot supply an arbitrary random value, manually choose recipients, or withdraw the cycle pool.

Referral owner controls include plan prices, split rates, admin wallet, and Verify connection. Verify owner controls approved issuers, origin types, metadata configuration, and revocation. The current FOSNFT and Referral integrations use `certifyFromContract` to record authenticity without minting a second NFT. FOSNFT supplies `ORIGIN_LOTTERY`, its token ID and purchaser; initial Referral registration supplies `ORIGIN_REFERRAL`, `uint256(uint160(user))` and the user. Referral upgrades do not create a new registration certification. Verify manual issuance and status interfaces must be described separately from its verified registry ABI. Record existence and current validity are distinct. This reference does not establish proxy architecture, timelocks, multisigs, or an independent audit.

## Deployment validation

Confirm complete addresses, chain ID, bytecode, verified ABI, constructor values, roles, and cycle settings in the selected environment. Shortened addresses are unsuitable for configuration. External protocol descriptions and the supplied implementation summary are not independent verification of deployed FOS code. Mainnet is chain 4663; testnet is 46630.

# FOSNFT & ProcessorV2

## Responsibilities and configuration

FOSNFT mints the collectible, retains admin fees, and funds free-position contributions. Only its authorized path registers records with ProcessorV2. ProcessorV2 stores collection-scoped cycles, holds allocation pools and deferred liabilities, verifies the committed drand signature on-chain, selects records, and processes allocations or eligible refunds. Referral is independent. ProcessorV2 has no direct Verify connection in the supplied structure.

The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values.

| Collection | Type ID | Nominal label | Admin fee | Admin per paid mint | Pool contribution per position |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | 3 | $3 | 5% | $0.15 | $2.85 |
| Samurai | 13 | $13 | 3% | $0.39 | $12.61 |
| Noble | 25 | $25 | 2% | $0.50 | $24.50 |

Dollar labels are product examples. Contract payments, contributions, allocations, and refunds use native ETH at the configured prices, with integer rounding. Read the selected cycle's settings before signing.

## Free-position reserve

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. FOSNFT supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient FOSNFT funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle.

Keep enough FOSNFT funding for each upcoming free contribution and an appropriate future-cycle reserve. Check timing and actual balances before minting or withdrawing; finalization gas is a separate keeper budget.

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

The first 100 mint records have two selection entries each; the other 400 have one, creating 600 weighted entries. After a record is selected, all copies of that record are removed. Each record can be selected once, while different records belonging to one wallet can receive separate allocations. Double weight does not guarantee selection or exactly double the final inclusion probability.

## Allocation accounting

| Selection order | Records | Group share | Share per record |
| :--- | ---: | ---: | ---: |
| First | 1 | 50% | 50% plus integer-rounding residue |
| Next six | 6 | 30% | 5% |
| Next ten | 10 | 20% | 2% |

These are the protocol allocation groups; read the selected cycle’s stored settings before signing. Payments are attempted directly. Failed transfers are recorded in `pendingWithdrawals` and can be collected through `claim()`. A failed direct transfer does not erase the liability.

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

| Referrer's active plan | Share of a direct referral's payment | Administrative allocation |
| :--- | ---: | ---: |
| $2 plan | 50% | 50% |
| $5 plan | 60% | 40% |
| $10 plan | 82% | 18% |

The **referrer's own active plan at payment time** determines the split, for both registration and upgrades. The buyer's plan determines the payment amount, not the commission percentage. Without a referrer, 100% is the administrative allocation. This allocation is an accounting share, the amount remaining after the direct-referral commission; it does not mean the complete allocation is transferred to one wallet. Dollar labels are nominal plan names, not ETH conversion quotes; exact payment is the configured ETH price.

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
administrativeAllocation = payment - refAmount
```

Without a direct referrer, `refAmount = 0`. The referrer's active plan at payment time applies to registration and upgrade payments. Later plan changes never recalculate already processed payments. Admin funds must exclude `pendingWithdrawals` liabilities.

## Authority and Verify integration

Owner controls include prices, percentages, admin wallet, and Verify connection. Prices must remain strictly ordered 2 < 5 < 10. When Verify is connected and Referral is authorized, initial registration calls `certifyFromContract` with `ORIGIN_REFERRAL`, `originId = uint256(uint160(user))`, and the registering `user` as the certified purchaser. This records certification in the registry without minting a second NFT. Upgrades do not create a new certification.

See [public referral examples](/docs/referral). Validate exact amount enforcement, unauthorized reconfiguration, rejected receiver claims, and reentrancy before deployment.

# Verify Contract

Verify records authenticity and origin certifications for supported official events. FOSNFT and Referral call `certifyFromContract` without minting a second NFT. Verify does not hold allocation pools, run referrals, pay allocations, or perform recipient selection.

## Origins

| ID | Constant | Use |
| ---: | :--- | :--- |
| 1 | `ORIGIN_FREE_MINT` | Free mint/campaign |
| 2 | `ORIGIN_LOTTERY` | Official FOSNFT cycle mint |
| 3 | `ORIGIN_STORY` | Story/content |
| 4 | `ORIGIN_ADMIN` | Manual admin issuance |
| 5 | `ORIGIN_REFERRAL` | Initial referral registration |

Origin configuration and source authorization must follow the verified registry ABI and deployed permissions.

## Contract certification

Connected and authorized source contracts call `certifyFromContract`. Use the verified registry ABI for its complete parameter types and ordering; the values below describe the certification data, not a full function signature.

| Source event | Origin | Origin ID | Certified purchaser |
| :--- | :--- | :--- | :--- |
| FOSNFT mint | `ORIGIN_LOTTERY` (2) | FOSNFT `tokenId` | Purchaser recorded for that mint |
| Initial Referral registration | `ORIGIN_REFERRAL` (5) | `uint256(uint160(user))` | Registering `user` |

Referral upgrades do not create a new certification. ProcessorV2 has no direct Verify integration in the supplied design. A registry record does not establish a second token or a guarantee of an allocation.

## Manual issuance

Manual administrative issuance is separate from the FOSNFT and Referral certification paths. Use only the manual issuance capability, caller permissions, and arguments established by the verified registry ABI. If that manual path supports issuing a separate NFT, that token behavior applies only to manual issuance; it must not be inferred for `certifyFromContract`. No manual issuance signature is specified here.

## Registry reads

Read the registry's origin, source contract, source identifier, certified purchaser, existence, and current validity using the capabilities exposed by the verified registry ABI. Exact accessor names, parameter types, return layouts, and status encodings must be confirmed against that ABI. A recorded purchaser identifies the certified event participant; it does not establish current ERC-721 ownership. Read FOSNFT ownership separately when a current holder is needed.

Record existence and current validity are distinct. A record may remain present after revocation, so an existence-only check must not be presented as proof of active certification. Do not infer a verification result from a wallet address or token ID alone.

## Revocation

Revocation is a separate registry capability restricted to the authority established by the verified registry ABI and deployed permissions. Confirm its callable interface and validity semantics before integration; no revoke signature or reason-code format is specified here. Revocation concerns certification validity and must not be presented as burning or transferring the linked FOSNFT. Manual issuance permission alone does not establish revocation authority.

## Registry ABI reference

The following manual issuance, read, and revocation APIs are specified separately from contract certification. Confirm their availability, exact signatures, return layouts, permissions, and semantics against the verified registry ABI and deployed code before integration. Their inclusion here does not establish deployment verification or imply that these capabilities have been removed or changed.

| Specified API | Specified capability, subject to ABI confirmation |
| :--- | :--- |
| `adminMint(to, originTypeId, originId, uri)` | Manual issuance by the owner or `adminWallet`; separate from FOSNFT and Referral certification |
| `getNftInfo` | Read the registered record and its origin information; confirm the returned fields and types |
| `getStatus` | Read current validity: 0 `NOT_REGISTERED`, 1 `OFFICIAL_ACTIVE`, 2 `OFFICIAL_REVOKED` |
| `isOfficial(tokenId)` | Check record existence only; may remain true for a revoked record and does not establish current validity |
| `revoke(tokenId, reasonCode)` | Owner-only revocation, setting `active = false` while preserving the record and history |

The specified record fields are `exists`, `active`, `originType`, `originContract`, `originId`, `minter`, and `createdAt`; confirm their availability and layout in the verified ABI. Interpret the recorded participant separately from current ownership of any linked NFT.

Under the specified revocation semantics, revocation does not burn a manually issued NFT, transfer ownership, or erase the record or history. It does not burn or transfer the linked FOSNFT either. Manual issuance permission for `adminWallet` does not grant owner-only revocation authority. Use `getStatus` for current validity rather than relying on `isOfficial` alone. Any separate NFT issuance or ownership behavior described for `adminMint` applies only to that supported manual path, not to `certifyFromContract`.

## Registry interface reference

The registry specification describes the following capabilities independently of the current integration calls. Confirm each signature, return encoding and permission against the verified deployed registry ABI before use. These references do not establish that a FOSNFT mint or Referral registration creates an ERC-721 certificate.

| Capability | Registry specification |
| :--- | :--- |
| Manual issuance | `adminMint(to, originTypeId, originId, uri)`, restricted to owner or `adminWallet` |
| Source authorization | Owner-managed `setApprovedMinter`; verify the authorization required by `certifyFromContract` |
| Origin configuration | Owner-managed `setOriginType` |
| Record reads | `getNftInfo` exposes certification information; confirm the lookup key and returned fields |
| Issuance count | `totalMinted` describes NFT issuance where supported; it is not a count of integration certifications |
| Current validity | `getStatus`: specified codes 0 (`NOT_REGISTERED`), 1 (`OFFICIAL_ACTIVE`), 2 (`OFFICIAL_REVOKED`); confirm deployed semantics |
| Record existence | `isOfficial` checks existence; an existing revoked record does not establish current validity |
| Revocation | Owner-only `revoke(tokenId, reasonCode)` in the registry specification; verify the deployed identifier and authority |

For a separately issued manual ERC-721 certificate, the specification retains the token and ownership after revocation while changing its active status. Read ERC-721 ownership separately from the recorded initial recipient. Owner controls also include the admin wallet and URI configuration. Manual issuance permission alone does not grant owner-only revocation authority.

# Free Mint Architecture

## Free positions in each collection cycle

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. FOSNFT supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient FOSNFT funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle.

Keep enough FOSNFT funding for each upcoming free contribution and an appropriate future-cycle reserve. Check timing and actual balances before minting or withdrawing; finalization gas is a separate keeper budget.

These positions use the normal FOSNFT mint entry point with zero purchase value and are not a Genesis allowlist feature. Their records enter the same configured selection process as other cycle records. If an eligible cycle is refunded, each free position's funded pool contribution goes to its recorded purchaser.

## Separate Genesis campaign

The roadmap includes a social allowlist and a gas-only Genesis mint window. Publish its contract, eligibility proof format, quotas, dates, metadata, and any cycle eligibility before use. A Verify free-mint origin category does not itself implement a campaign. Do not infer ordinary cycle participation or a particular allocation from a Genesis asset.

See [campaign information](/docs/campaigns/free-mint), [cycle mechanics](/docs/protocol/mechanics), and [operations](/docs/technical/operations).

# Campaign & Leaderboard Design

The roadmap describes a separate growth campaign targeting 5,000 users, a 30-day window, milestones $20k/$50k/$100k/$200k/$500k/$1M/$2M, and 50/30/20 allocations to the top three leaderboard accounts. The supplied specification does not supply a campaign ABI, deployment, automatic activation proof, or funded milestone state. Those remain design targets rather than live guarantees.

## Funding boundary

Only available admin funds may be committed to a campaign. The administrative allocation is an accounting share distinct from its configured receiving wallet. The referral administrative allocation varies with the direct referrer's active nominal $2/$5/$10 plan (50%/40%/18%), or 100% without a referrer. FOSNFT retains collection-specific admin fees (5%/3%/2%) but must reserve funding for remaining free positions. Neither ProcessorV2 pools nor deferred user payments may be redirected as campaign revenue.

The supplied summary does not establish automatic routing to a campaign vault. Publish that adapter/funding implementation before treating it as active.

## Required campaign specification

Confirm the user-count source, activation authority/date, funding window, incremental versus cumulative milestone funding, unique snapshots, tie-break rules, rounding, claim eligibility, and recovery behavior. A dollar milestone table is arithmetic, not evidence that funds exist. Do not allocate the same funded balance again at multiple milestones.

## Leaderboard

Application/indexer scoring is valid direct referral registration +1 to the direct referrer, referral upgrade 0, Buddy mint +2, Samurai mint +4, and Noble mint +6. Mint points include gas-only positions. Count successful activity once; apply UTC boundaries to daily and weekly periods. Publish the exact weekly cutoff, snapshot, and tie-break rules for the campaign.

The supplied summary provides `referralCount` and `purchaseCount`; those counters do not establish an on-chain global ranking, time-window attribution, or campaign settlement. Campaign eligibility, snapshots, tie-breaks and funded allocations follow separately published campaign rules. Points do not guarantee an allocation.

The campaign is separate from the collection cycle's 17-record selection. Its planned three-account 50/30/20 split must not be confused with the cycle's 1/6/10 collectible groups. See [Growth Campaign](/docs/campaigns/growth).

# Main Application Integration

The wallet transaction application and its keeper are separate from this documentation website. The behavior below follows the supplied implementation summary and must be checked against the deployed app and verified ABI.

## Wallet and minting

1. Confirm Robinhood chain ID: mainnet 4663 or testnet 46630. Use the matching verified addresses.
2. Read the selected collection's active cycle, stored capacity, next position, and exact ETH purchase value.
3. Display zero purchase value at positions 10, 100, 200, 300 and 400 under the protocol specification, plus gas. If FOSNFT reserves are insufficient, explain that the contract needs funding; paying the ordinary price cannot bypass the position.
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

The current FOSNFT and Referral integrations record authenticity through `certifyFromContract` without minting a second NFT. FOSNFT submits `ORIGIN_LOTTERY`, its token ID and the purchaser. Initial Referral registration submits `ORIGIN_REFERRAL`, `uint256(uint160(user))` and the user. Referral upgrades do not create a new registration certification in this path. Verify is a separate registry; its manual-issuance capabilities, read interfaces and revocation permissions must be checked against the verified registry ABI separately from these integration calls. Record existence does not establish current validity.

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

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. FOSNFT supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient FOSNFT funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle. Keep enough FOSNFT funding for each upcoming free contribution and an appropriate future-cycle reserve. Check timing and actual balances before minting or withdrawing; finalization gas is a separate keeper budget.

## Keeper cycle

A keeper reads `getPendingDraws`, retrieves the exact committed evmnet signature, and submits `finalizeDraw` once eligible. The caller pays transaction gas. Any independent caller can submit the same eligible signature and obtain the same deterministic result for the stored cycle.

If another caller completes the cycle first, refresh the terminal state. Temporary RPC or beacon-access failures can delay delivery; the public signature does not let the caller choose recipients.

## Gas budget

Finalization gas depends on the deployed code path, cycle configuration, network conditions and transaction gas price. Estimate the exact call before signing and budget the keeper using live estimates. No fixed ETH charge or completion time is guaranteed.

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
