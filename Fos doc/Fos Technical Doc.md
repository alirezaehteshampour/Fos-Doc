<!-- Generated from current content/docs by scripts/generate-doc-artifacts.py. -->

# Technical Documentation

## Repository scope

This Next.js/Fumadocs site implements documentation, search, and a Google Gemini chat route. The transaction application, Solidity contracts, keeper, and monitoring services are separate components. Function names here are references; exact signatures and deployment settings must come from verified source and ABI.

## System

`FOSNFTV3` funds per-position contributions in `ProcessorV3`. `ProcessorV3` verifies BLS signatures on-chain and selects mint records. A new cycle opens as soon as the preceding one closes. Anyone may submit eligible finalization or invoke seven-day recovery. `ReferralV3` manages referral plans, `FOSPrize` runs the growth campaign, and Verify records authenticity.

## References

| Section | Scope |
| :--- | :--- |
| [Smart Contracts](/docs/technical/smart-contracts) | Component boundaries, stored settings, and authority |
| [`FOSNFTV3` & `ProcessorV3`](/docs/technical/allocation-contract) | Contributions, signatures, selection, terminal states, and claims |
| [Referral](/docs/technical/referral-contract) | Registration, direct attribution, plan rates, and upgrades |
| [Verify](/docs/technical/verification-contract) | Certificate origins, roles, and status |
| [Free Mint](/docs/technical/free-mint-contract) | Per-cycle funded positions and separate campaign plans |
| [Campaign Contract](/docs/technical/campaign-contract) | Growth campaign activation, points, milestones, and settlement |
| [Application](/docs/technical/application) | Wallet interactions, finalization controls, and refresh behavior |
| [Operations](/docs/technical/operations) | `FOSNFTV3` reserves, keeper gas, polling, and monitoring |
| [Security](/docs/technical/security) | Signature, timing, state, funds, and role checks |
| [APIs](/docs/technical/apis) | Documentation endpoints and indexing models |

## Site workflow and AI

Use Node.js >=20.9: `npm ci`, `npx fumadocs-mdx`, and `npm run dev`. Build with `npm run build`. Inter is vendored with its license. The chat provider is Google Gemini, model `gemini-2.5-flash`, with current generated documentation and bounded conversation context. Real responses require a server-side `GEMINI_API_KEY` and access to `generativelanguage.googleapis.com`; configuration in one deployment does not configure another. Never place the key in client code or source control.

# Smart Contracts

The launch contracts operate on Robinhood Chain, chain ID **4663**. Blockscout lists the four contracts below as **Exact Match**. Use their linked contract pages for Solidity and ABI details.

| Contract | Responsibility | Address on Robinhood Chain |
| :--- | :--- | :--- |
| `FOSPrize` | Growth campaign | [`0x2e833e8Ed8ad6773F89530E1e9fd6CfA3c886887`](https://robinhoodchain.blockscout.com/address/0x2e833e8Ed8ad6773F89530E1e9fd6CfA3c886887?tab=contract) |
| `ProcessorV3` | Cycles, drand verification, and allocations | [`0x56a8Cb2C78Fc82941314728Aeb83C84D2f7096aA`](https://robinhoodchain.blockscout.com/address/0x56a8Cb2C78Fc82941314728Aeb83C84D2f7096aA?tab=contract) |
| `FOSNFTV3` | Collections and minting | [`0xA5f8d39fF1a94C28F63cbeDdb4dfE7c9601DDcCA`](https://robinhoodchain.blockscout.com/address/0xA5f8d39fF1a94C28F63cbeDdb4dfE7c9601DDcCA?tab=contract) |
| `ReferralV3` | Referral plans | [`0xC67a34db1118345a82534A9CFF9e0E7939b001b8`](https://robinhoodchain.blockscout.com/address/0xC67a34db1118345a82534A9CFF9e0E7939b001b8?tab=contract) |
| Verify | Authenticity registry | See the [Verify contract reference](/docs/technical/verification-contract) |

Only `FOSNFTV3` registers mint records with `ProcessorV3`. Verify records eligible mints, initial referral registrations, and growth campaign allocations. Verify failures do not block minting or registration. A failed report to `FOSPrize` does not revert either transaction.

## Collection parameters

The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values.

| Collection | Type ID | USD target | Admin fee | Admin per paid mint | Pool contribution per position |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | 3 | $3 | 5% | $0.15 | $2.85 |
| Samurai | 13 | $13 | 3% | $0.39 | $12.61 |
| Noble | 25 | $25 | 2% | $0.50 | $24.50 |

The USD targets are $3/$13/$25 for Buddy, Samurai, and Noble, and $2/$5/$10 for referral plans. A dedicated pricing wallet automatically updates the contract’s ETH prices based on the market price of ETH. The owner does not hold this pricing role. Each price can change at most once per day, by up to 10% per change, and must stay within 25% to 400% of its deployment-day ETH price. During the growth campaign, each price must also stay within 20% of its ETH price when the campaign started. The exact transaction amount is determined by the ETH price stored in the contract.

## Authority and standards

`ProcessorV3` fixes the drand public key and seven-day refund delay at deployment. Capacity, contribution, allocation groups, and weighted-position settings are stored per cycle. Supported setting changes generally affect future cycles; an empty active cycle can be updated where the implementation permits. The administrator cannot supply an arbitrary random value, manually choose recipients, or withdraw the cycle pool.

Ownership transfers in two steps. The current owner proposes the new wallet, and that wallet accepts. A cycle can hold at most 1,000 mint positions and must select at least one mint record. The token URI is limited to 256 bytes. During the growth campaign, admin wallets, free positions, and collection configuration are locked. The owner has no path to withdraw campaign funds. See the [Verify contract reference](/docs/technical/verification-contract) for registry permissions and integration behavior.

## Deployment validation

Before integration, confirm the verified ABI, constructor values, roles, and stored settings for the intended contract on chain ID 4663.

# `FOSNFTV3` & `ProcessorV3`

## Responsibilities and configuration

`FOSNFTV3` mints the collectible and funds free-position contributions. Only its authorized path registers records with `ProcessorV3`. `ProcessorV3` stores collection-scoped cycles, holds allocation pools and deferred liabilities, verifies the committed drand signature on-chain, selects records, and processes allocations or eligible refunds. `ReferralV3` is independent. `ProcessorV3` has no direct Verify connection in the supplied structure.

The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values.

| Collection | Type ID | Nominal label | Admin fee | Admin per paid mint | Pool contribution per position |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | 3 | $3 | 5% | $0.15 | $2.85 |
| Samurai | 13 | $13 | 3% | $0.39 | $12.61 |
| Noble | 25 | $25 | 2% | $0.50 | $24.50 |

Dollar labels are product examples. Contract payments, contributions, allocations, and refunds use native ETH at the configured prices, with integer rounding. Read the selected cycle's settings before signing.

Ownership transfers in two steps. The current owner proposes the new wallet, and that wallet accepts. A cycle can hold at most 1,000 mint positions and must select at least one mint record. The token URI is limited to 256 bytes. Verify failures do not block minting or registration. A failed report to `FOSPrize` does not revert either transaction.

During the growth campaign, paid mint admin fees fund `FOSPrize`.

## Free-position reserve

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. `FOSNFTV3` supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient `FOSNFTV3` funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle.

Keep enough `FOSNFTV3` funding for each upcoming free contribution and an appropriate future-cycle reserve. Check timing and actual balances before minting or withdrawing; finalization gas is a separate keeper budget.

## Commitment and verification

1. Each successful mint adds the next numbered position to the active cycle for its collection.
2. The final position closes that cycle in the same transaction. `ProcessorV3` commits to the current drand beacon round plus **100**, approximately **5 minutes** ahead at a three-second interval. That future signature is not available when the commitment is made.
3. The next collection cycle opens **immediately**, while the closed cycle awaits finalization.
4. After the committed beacon is published and its scheduled time has arrived, anyone can submit its signature through `finalizeDraw`.
5. `ProcessorV3` checks the BLS signature on-chain against its fixed deployment public key, the exact committed beacon round, the scheduled time, and the cycle's terminal status. Invalid, early, repeated, or refunded-cycle finalization is rejected.
6. Successful finalization selects the eligible mint records and attempts their ETH allocations in that transaction. Rejected transfers become deferred claims.

The deployment fixes the evmnet public key and seven-day recovery delay. The three-second beacon interval and 100-beacon offset give an approximately five-minute wait. The contract rejects a signature for another beacon, an invalid signature, submission before the committed time, and a repeated or incompatible terminal operation. See the [contract overview](/docs/technical/smart-contracts) for deployment addresses and verified code links.

## Deterministic selection

```text
randomness = keccak256(drand signature)
seed       = keccak256(randomness, collectionType, roundId)
pick i     = keccak256(seed, i) mod remainingPoolSize
```

These formulas describe the selection sequence, not a complete ABI or byte-encoding specification. Exact encodings, integer types, pool ordering, and removal order must match verified `ProcessorV3` code when independently reproducing a result. Use the contract's public `selectWinners` function with its verified ABI where appropriate. The FOS hash of the signature must not be replaced by an API field without checking the contract's exact hash rule.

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
| FOS keeper | Polls every 8 seconds, fetches the committed evmnet signature, and submits it when eligible; normal completion is approximately 5 minutes after closure, not a deadline guarantee |
| Mint-assisted finalization | After 6.5 minutes from closure, the app attempts to include eligible finalization with a user's mint; that user pays the additional gas |
| Public app action | After 7 minutes from closure, the app exposes a finalization action when the exact signature is available; a connected user pays gas |
| Explorer or independent client | Anyone can call `finalizeDraw` with the correct signature using the verified ABI, as soon as the contract's beacon/time checks permit |

The app measures both thresholds from cycle closure. Independent callers can submit as soon as the contract checks pass. An unconnected user is prompted to connect a wallet. If another caller completes the cycle first, refresh the state and hide the action; a stale transaction may revert and still consume gas.

For mint-assisted completion, signature-fetch or preparation errors fall back to an ordinary mint. The application must handle finalization races and failures without making an eligible ordinary mint depend on successful finalization. This behavior belongs to the main application; this documentation website does not implement wallet transactions.

The caller cannot choose a different valid signature for the committed beacon. With the same stored cycle and signature, selection is deterministic regardless of caller or submission time. Delayed finalization does not create a new selection outcome. This does not remove beacon-availability, network, or contract risks.

`refundRound` is public and requires all three conditions: the cycle is closed, it has not been finalized, and at least **604,800 seconds (7 days)** have elapsed since closure. The delay is fixed at deployment. A separate transaction is required; there is no automatic execution and no dedicated app button in the supplied integration. The caller pays gas and can use the explorer or an independent client.

The transaction returns **each position's pool contribution** to that position's recorded purchaser. It does not return the purchase's admin fee or network gas. A free position's system-funded contribution is returned to that free position's purchaser too. Rejected transfers become claimable deferred balances through `claim()`.

A refunded cycle is terminal and cannot be finalized. A finalized cycle cannot be refunded. If both transactions compete after the deadline, the first valid terminal transition confirmed on-chain determines the state; the later incompatible transaction is rejected. No administrator can manually choose recipients or take the cycle pool through this recovery route.

The recovery conditions concern elapsed time and cycle state; they do not require anyone to prove a permanent drand outage. Temporary beacon or connectivity problems may also leave a cycle pending. Public finalization can proceed while its contract checks remain satisfied and the cycle has not been refunded.

## Interface references

The supplied implementation summary names `finalizeDraw`, `selectWinners`, `getPendingDraws`, `refundRound`, and `claim`. These are exact technical names. Parameter and return types are not supplied here; use verified contract code and ABI rather than guessing signatures. Independently validate the mint record's recorded purchaser and refund recipient mapping, rounding, liability accounting, and terminal-state transitions.

# Referral Contract

`ReferralV3` manages registered wallets and independent paid plans on Robinhood Chain. It does not mint `FOSNFTV3` collectibles, select recipients, or calculate their allocations.

## Referral payment splits

| Referrer's active plan | Share of a direct referral's payment | Administrative allocation |
| :--- | ---: | ---: |
| $2 plan | 50% | 50% |
| $5 plan | 60% | 40% |
| $10 plan | 82% | 18% |

The **referrer's own active plan at payment time** determines the split, for both registration and upgrades. The buyer's plan determines the payment amount, not the commission percentage. Without a referrer, 100% is the administrative allocation. This allocation is an accounting share, the amount remaining after the direct-referral commission; it does not mean the complete allocation is transferred to one wallet. The plan USD targets are $2, $5, and $10. A dedicated pricing wallet automatically updates the contract’s ETH prices based on the market price of ETH. The owner does not hold this pricing role. Each price can change at most once per day, by up to 10% per change, and must stay within 25% to 400% of its deployment-day ETH price. During the growth campaign, each price must also stay within 20% of its ETH price when the campaign started. The exact transaction amount is determined by the ETH price stored in the contract.

## Points

Buddy, Samurai, and Noble mints award 2, 4, and 6 points respectively, including gas-only mints. On initial registration, the buyer and their direct referrer each receive 1, 2, or 3 points for a $2, $5, or $10 plan respectively. An upgrade awards only the buyer the difference between the two plans’ point values. The direct referrer receives no upgrade points. Deployer, keeper, and contract admin wallets receive no points and are excluded from the user count. A counted user is an eligible wallet with at least one point.

## Write interface references

Use the deployed ABI to confirm callable signatures and return types.

| Function | Behavior |
| :--- | :--- |
| `register` | Register once with tier 2/5/10 and exact configured ETH payment |
| `upgrade` | Upgrade 2→5, 2→10, or 5→10 for the current price difference |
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

Without a direct referrer, `refAmount = 0`. The referrer's active plan at payment time applies to registration and upgrade payments. Later plan changes never recalculate already processed payments. Admin funds must exclude `pendingWithdrawals` liabilities. During the growth campaign, the administrative allocation funds `FOSPrize`.

## Authority and Verify integration

Ownership transfers in two steps. The current owner proposes the new wallet, and that wallet accepts. The dedicated pricing wallet maintains strictly ordered ETH prices for the $2, $5, and $10 plans. The admin wallet is locked during the growth campaign. An authorized initial registration records authenticity through Verify’s `certifyFromContract` with `ORIGIN_REFERRAL`, `uint256(uint160(user))`, and the registering `user`, without minting a second NFT. Upgrades do not create a new registration certificate. Verify failures do not block minting or registration. A failed report to `FOSPrize` does not revert either transaction.

See [public referral examples](/docs/referral) and the [growth campaign rules](/docs/campaigns/growth).

# Verify Contract

Verify records authenticity and origin certifications for supported official events. `FOSNFTV3` and `ReferralV3` call `certifyFromContract` without minting a second NFT. Verify does not hold allocation pools, run referrals, pay allocations, or perform recipient selection.

## Origins

| ID | Constant | Use |
| ---: | :--- | :--- |
| 1 | `ORIGIN_FREE_MINT` | Free mint/campaign |
| 2 | `ORIGIN_LOTTERY` | Official `FOSNFTV3` cycle mint |
| 3 | `ORIGIN_STORY` | Story/content |
| 4 | `ORIGIN_ADMIN` | Manual admin issuance |
| 5 | `ORIGIN_REFERRAL` | Initial referral registration |
| 6 | | Growth campaign allocations from `FOSPrize` |

Origin configuration and source authorization must follow the verified registry ABI and deployed permissions.

## Contract certification

Connected and authorized source contracts call `certifyFromContract`. Use the verified registry ABI for its complete parameter types and ordering; the values below describe the certification data, not a full function signature.

| Source event | Origin | Origin ID | Certified purchaser |
| :--- | :--- | :--- | :--- |
| `FOSNFTV3` mint | `ORIGIN_LOTTERY` (2) | `FOSNFTV3` `tokenId` | Purchaser recorded for that mint |
| Initial Referral registration | `ORIGIN_REFERRAL` (5) | `uint256(uint160(user))` | Registering `user` |

Growth campaign recipients receive a Verify certificate with origin code `6`. Referral upgrades do not create a new registration certificate. Verify failures do not block minting or registration. `ProcessorV3` has no direct Verify integration in the supplied design. A registry record does not establish a second token or a guarantee of an allocation.

## Manual issuance

Manual administrative issuance is separate from the `FOSNFTV3` and `ReferralV3` certification paths. Use only the manual issuance capability, caller permissions, and arguments established by the verified registry ABI. If that manual path supports issuing a separate NFT, that token behavior applies only to manual issuance; it must not be inferred for `certifyFromContract`. No manual issuance signature is specified here.

## Registry reads

Read the registry's origin, source contract, source identifier, certified purchaser, existence, and current validity using the capabilities exposed by the verified registry ABI. Exact accessor names, parameter types, return layouts, and status encodings must be confirmed against that ABI. A recorded purchaser identifies the certified event participant; it does not establish current ERC-721 ownership. Read `FOSNFTV3` ownership separately when a current holder is needed.

Record existence and current validity are distinct. A record may remain present after revocation, so an existence-only check must not be presented as proof of active certification. Do not infer a verification result from a wallet address or token ID alone.

## Revocation

Revocation is a separate registry capability restricted to the authority established by the verified registry ABI and deployed permissions. Confirm its callable interface and validity semantics before integration; no revoke signature or reason-code format is specified here. Revocation concerns certification validity and must not be presented as burning or transferring the linked `FOSNFTV3`. Manual issuance permission alone does not establish revocation authority.

## Registry ABI reference

The following manual issuance, read, and revocation APIs are specified separately from contract certification. Confirm their availability, exact signatures, return layouts, permissions, and semantics against the verified registry ABI and deployed code before integration. Their inclusion here does not establish deployment verification or imply that these capabilities have been removed or changed.

| Specified API | Specified capability, subject to ABI confirmation |
| :--- | :--- |
| `adminMint(to, originTypeId, originId, uri)` | Manual issuance by the owner or `adminWallet`; separate from `FOSNFTV3` and Referral certification |
| `getNftInfo` | Read the registered record and its origin information; confirm the returned fields and types |
| `getStatus` | Read current validity: 0 `NOT_REGISTERED`, 1 `OFFICIAL_ACTIVE`, 2 `OFFICIAL_REVOKED` |
| `isOfficial(tokenId)` | Check record existence only; may remain true for a revoked record and does not establish current validity |
| `revoke(tokenId, reasonCode)` | Owner-only revocation, setting `active = false` while preserving the record and history |

The specified record fields are `exists`, `active`, `originType`, `originContract`, `originId`, `minter`, and `createdAt`; confirm their availability and layout in the verified ABI. Interpret the recorded participant separately from current ownership of any linked NFT.

Under the specified revocation semantics, revocation does not burn a manually issued NFT, transfer ownership, or erase the record or history. It does not burn or transfer the linked `FOSNFTV3` either. Manual issuance permission for `adminWallet` does not grant owner-only revocation authority. Use `getStatus` for current validity rather than relying on `isOfficial` alone. Any separate NFT issuance or ownership behavior described for `adminMint` applies only to that supported manual path, not to `certifyFromContract`.

## Registry interface reference

The registry specification describes the following capabilities independently of the current integration calls. Confirm each signature, return encoding and permission against the verified deployed registry ABI before use. These references do not establish that a `FOSNFTV3` mint or Referral registration creates an ERC-721 certificate.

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

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. `FOSNFTV3` supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient `FOSNFTV3` funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle.

Keep enough `FOSNFTV3` funding for each upcoming free contribution and an appropriate future-cycle reserve. Check timing and actual balances before minting or withdrawing; finalization gas is a separate keeper budget.

These positions use the normal `FOSNFTV3` mint entry point with zero purchase value and are not a Genesis allowlist feature. Their records enter the same configured selection process as other cycle records. If an eligible cycle is refunded, each free position's funded pool contribution goes to its recorded purchaser.

## Separate Genesis campaign

The roadmap includes a social allowlist and a gas-only Genesis mint window. Publish its contract, eligibility proof format, quotas, dates, metadata, and any cycle eligibility before use. A Verify free-mint origin category does not itself implement a campaign. Do not infer ordinary cycle participation or a particular allocation from a Genesis asset.

See [campaign information](/docs/campaigns/free-mint), [cycle mechanics](/docs/protocol/mechanics), and [operations](/docs/technical/operations).

# Campaign Contract

`FOSPrize` is deployed on Robinhood Chain (4663) with fixed growth campaign rules. The 30-day campaign starts automatically when the eligible user count reaches **5,000 wallets**. See the [contract address and explorer](/docs/technical/smart-contracts).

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

## Integration and indexing

Verify failures do not block minting or registration. A failed report to `FOSPrize` does not revert either transaction. Count each successful scoring event once and use UTC boundaries for daily and weekly application/indexer views. Campaign ranking and distributions follow the on-chain state. Read the verified ABI before integrating campaign calls. See [Leaderboard](/docs/leaderboard).

# Main Application Integration

The wallet transaction application and its keeper are separate from this documentation website. The behavior below follows the supplied implementation summary and must be checked against the deployed app and verified ABI.

## Wallet and minting

1. Confirm Robinhood Chain ID 4663 and match the [launch addresses](/docs/technical/smart-contracts).
2. Read the selected collection's active cycle, stored capacity, next position, and exact ETH purchase value.
3. Display zero purchase value at positions 10, 100, 200, 300 and 400 under the protocol specification, plus gas. If `FOSNFTV3` reserves are insufficient, explain that the contract needs funding; paying the ordinary price cannot bypass the position.
4. Submit the normal `FOSNFTV3` mint call using its verified ABI. Refresh state after a receipt and handle next-position races.
5. At the final position the cycle closes, commits to the current drand round plus 100, and immediately opens the next cycle. The keeper checks every 8 seconds. At three seconds per beacon, separate finalization normally occurs about 5 minutes after closure.

A cycle can hold at most 1,000 mint positions and must select at least one mint record. The token URI is limited to 256 bytes. Verify failures do not block minting or registration. A failed report to `FOSPrize` does not revert either transaction.

## Mint-assisted finalization

After 6.5 minutes from cycle closure, the app attempts to retrieve the eligible committed signature and include finalization with a user's mint. Explain any additional gas before signing. Signature-fetch, preparation, race, or completion failures must fall back safely so a valid ordinary mint can still proceed. Do not present successful finalization as guaranteed by a successful ordinary mint.

## Public finalization action

After 7 minutes from closure, show the action only when the exact signature is available. A user without a connected wallet is prompted to connect. After another caller or the current user completes the cycle, refresh allocations and hide the action. Recheck terminal status before submission; stale transactions can revert and spend gas.

The contract permits anyone to finalize once the committed signature and time checks are satisfied. The app measures its presentation and assistance thresholds from closure. The contract verifies the committed BLS signature on-chain. Use the verified ABI for `finalizeDraw`; do not guess parameter types from its name.

## Refund and deferred payments

Show the closed cycle's seven-day eligibility time and terminal state. `refundRound` requires closure, no finalization, and elapsed delay. It has no dedicated button in the supplied app; callers use the explorer or an independent client. Return amounts are per-position pool contributions, including free-position funding, not the full purchase price. Refunded cycles cannot be finalized.

Show direct transfer receipts separately from deferred `pendingWithdrawals`. Rejected allocation or refund transfers remain claimable through `claim()`.

## Referral and certificates

Read current plan prices and rates. Offer registration once per wallet, valid direct attribution or zero address, and upgrades only to higher plans. Read `getUpgradeCost` before signing. Preserve `referredBy` and show that the referrer's active plan determines the share of each payment. Referral `claim()` differs from admin `withdraw()`.

The current `FOSNFTV3` and `ReferralV3` integrations record authenticity through `certifyFromContract` without minting a second NFT. `FOSNFTV3` submits `ORIGIN_LOTTERY`, its token ID and the purchaser. Initial `ReferralV3` registration submits `ORIGIN_REFERRAL`, `uint256(uint160(user))` and the user. Referral upgrades do not create a new registration certification in this path. Verify is a separate registry; its manual-issuance capabilities, read interfaces and revocation permissions must be checked against the verified registry ABI separately from these integration calls. Record existence does not establish current validity.

## Operational views

Expose collection/cycle IDs, stored settings, closure time, committed drand round and scheduled time, signature availability, finalization/refund receipts, selected records, direct payments, and deferred claims. Display free-position funding separately from keeper gas. Use the [leaderboard rules](/docs/leaderboard) for scoring and on-chain [campaign state](/docs/technical/campaign-contract) for distributions.

# Keeper & Funding Operations

## Two separate ETH budgets

| Location | Purpose | Effect of insufficient funds |
| :--- | :--- | :--- |
| `FOSNFTV3` contract | Pay the pool contribution of each free position | The affected cycle stops at the free position until `FOSNFTV3` is funded |
| Keeper transaction wallet | Pay network gas for finalization transactions | Automatic submission pauses; other callers can still finalize with their own gas |

Cycle contributions already reside in `ProcessorV3`. Routine finalization does not require an extra deposit into `ProcessorV3`. Do not use allocation pools or deferred liabilities as an operating budget.

## `FOSNFTV3` reserve management

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. `FOSNFTV3` supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient `FOSNFTV3` funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle. Keep enough `FOSNFTV3` funding for each upcoming free contribution and an appropriate future-cycle reserve. Check timing and actual balances before minting or withdrawing; finalization gas is a separate keeper budget.

## Keeper cycle

Every 8 seconds the keeper checks `getPendingDraws` and retrieves the exact committed evmnet signature to submit via `finalizeDraw`. Closure opens the next cycle immediately and commits to the current drand round plus 100. Three-second beacons put normal completion about 5 minutes after closure. Any caller can submit a separate finalization transaction with the same signature once BLS, time, and cycle-state checks pass. The caller pays gas.

If another caller completes the cycle first, refresh the terminal state. Temporary RPC or beacon-access failures can delay delivery; the public signature does not let the caller choose recipients.

## Gas budget

Finalization gas depends on the deployed code path, cycle configuration, network conditions and transaction gas price. Estimate the exact call before signing and budget the keeper using live estimates. No fixed ETH charge or completion time is guaranteed.

## Public completion and recovery

From 6.5 minutes after closure, the app attempts completion with a mint. From 7 minutes, it shows manual finalization when the exact signature is available. Independent clients can finalize as soon as the contract conditions are met.

After seven days, a closed and unfinalized cycle is eligible for `refundRound`, which returns pool contributions rather than admin fees or gas. It requires an explicit transaction and has no dedicated app button in the supplied implementation. Once refunded, the cycle cannot be finalized. See [mechanics](/docs/protocol/mechanics) for exact conditions and deferred claims.

# Security & Validation

This reference describes the supplied `ProcessorV3` implementation summary and other project specifications. The repository does not include verified Solidity source, a deployment ABI bundle, or independent audit reports. Validate the deployed implementation and constructor values separately.

## Beacon and selection checks

- Verify the immutable evmnet public key, network identity, three-second period, beacon schedule, and 100-round future commitment.
- Bind verification to the exact beacon committed at cycle closure; reject invalid signatures and submission before its scheduled time.
- Match the contract's exact hash encodings, collection/cycle identifiers, pool order, and entry-removal rules when reproducing selection.
- Remove every weighted copy of a selected mint record; allow separate records with the same recipient wallet.
- Verify 1/6/10 group counts, 50/30/20 shares, integer-rounding residue, and stored settings for the actual cycle.
- Confirm that a caller cannot supply an arbitrary seed or manually select recipients. Unique threshold signatures rely on the beacon's cryptographic and threshold-security assumptions.

## State transitions and recovery

The final mint closes the cycle, stores the future beacon commitment, and opens the next cycle immediately. A closed cycle can remain pending while later cycles accept mints. Verify independent pool accounting and commitment storage for every pending cycle.

Finalization must be exactly once. A refund requires closure, no finalization, and at least 604,800 seconds since closure. The deployment-fixed delay cannot be changed. Finalized and refunded states are mutually exclusive; test competing callers, finalization/refund races, repeated requests, early calls, and unsupported cycle IDs. Recovery returns contributions, including system-funded free contributions, to recorded purchasers; it excludes admin fees and gas.

## Funds, permissions, and claims

- Only authorized `FOSNFTV3` registrations may create cycle records with matching contributions.
- Free positions require zero purchase value and enough `FOSNFTV3` funding. Paid value cannot skip them.
- Current-cycle reserve protection does not budget future cycles; retain additional operating reserves.
- Pool funds and pending user liabilities cannot be treated as available admin or campaign funds.
- Rejected direct allocations or refunds must create correct deferred balances, and claims must resist reentrancy and double collection.
- Referral registration is once per wallet, with fixed non-self direct attribution, exact pricing, higher-plan-only upgrades, and the referrer's current rate.
- Verify issuance requires approval, and revoked certificates preserve existence and ownership while reporting inactive status.

Ownership transfers in two steps. The current owner proposes the new wallet, and that wallet accepts. A cycle can hold at most 1,000 mint positions and must select at least one mint record. The token URI is limited to 256 bytes. Verify failures do not block minting or registration. A failed report to `FOSPrize` does not revert either transaction.

During the growth campaign, admin wallets, free positions, and collection settings are locked. The owner has no path to withdraw campaign funds.

## Delivery and application behavior

The contract verifies the committed BLS signature on-chain. Beacon outages, RPC failures, or insufficient sender gas can delay finalization. The keeper checks every 8 seconds. Check mint-assisted finalization from 6.5 minutes and manual finalization with an available signature from 7 minutes after closure. A stale finalization must still allow an eligible ordinary mint.

Keep unavailable signatures and pending cycles visible. Do not substitute a server-selected result. Monitor `FOSNFTV3` reserves separately from keeper gas. Independent callers can finalize eligible cycles, but someone still has to send and pay for a transaction. Network fees, completion time, and service uptime are variable.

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
