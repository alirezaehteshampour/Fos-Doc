# Executive Summary

FOS offers Fos Digital Collectibles with protocol-defined promotional distributions, independent single-level referrals, and authenticity registration on Robinhood Chain. Current FOSNFT and Referral integrations use Verify’s `certifyFromContract` registry path without minting a second NFT. Manual issuance is a separate capability whose ABI and permissions must be verified independently. ProcessorV2 verifies public drand evmnet signatures on-chain. A closed cycle commits to a future beacon, and anyone can submit the eligible signature for deterministic selection and allocation processing.

The public protocol specification uses 500 mint positions, 17 selected mint records, double weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual stored settings are authoritative for execution. Nominal product labels are not configured ETH price quotes.

The final mint closes its cycle and immediately opens the next. Finalization is separate. The keeper normally delivers the signature; public submission and application assistance provide additional completion paths. A closed, unfinalized cycle becomes eligible for a contribution refund after seven days. Failed direct transfers remain deferred liabilities.

This paper describes the public protocol specification. It does not provide independently verified Solidity, a complete deployment ABI, an audit certification, live operational measurements, or professional advice. It does not publish shortened or unverified operational addresses.

## Product and operational principles

- Collectibles, referral plans, and authenticity status have separate responsibilities.
- Stored cycle rules, future beacon commitments, and on-chain verification make selection inspectable.
- Selection is weighted and probabilistic before the signature is available; a purchase does not guarantee an allocation.
- Free positions have zero purchase value for the user but require system-funded contributions and user gas.
- FOSNFT reserves and keeper gas are separate budgets; neither may consume user pool or deferred liabilities.
- Public finalization does not eliminate the need for an eligible signature, network access, transaction submission, and gas.

# Market Context

The research source review is dated November 13, 2026. Pinned Robinhood metadata, the ERC-721 standard, and drand cryptographic source support the infrastructure discussion. Product settings follow the public protocol specification. Proposed user segments and adoption measures are hypotheses rather than observed market share, user counts, or financial forecasts. Direct public-beacon access and deployed FOS code were not independently verified in this review.

Per-paid-mint pool fractions are 95%, 97%, and 98%. These are accounting flows rather than individual returns. The public cycle model has 495 paid positions and five gas-only positions, or 1% of its 500 positions. Net reserve change is paid-position admin fees minus the five system-funded contributions. A positive full-cycle net reserve change does not guarantee liquidity at the next free position: available FOSNFT funds must cover that contribution when due. Keeper gas requires a separate budget.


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

The supplied ProcessorV2 configuration uses drand evmnet, with a beacon every three seconds and a deployment-fixed BLS public key. Closure records a future beacon 20 rounds ahead. A keeper, user, or independent client retrieves that exact signature from public drand infrastructure and submits it for on-chain verification. A delivery service cannot substitute its own random value. See [mechanics](https://fos.ooo/document/docs/protocol/mechanics).

## ETH pricing and gas

Dollar values are nominal product labels. Read exact ETH prices and stored cycle settings from the contract. Free positions require zero purchase value, but network gas applies. A caller who finalizes a cycle pays finalization gas; a mint-assisted finalization can therefore cost more than an ordinary mint. Gas price and execution cost vary.

## Wallet and repository boundaries

Use a compatible EVM wallet configured for Robinhood. MetaMask and Coinbase Wallet are integration targets; verify actual connector support in the main application. This repository serves documentation, search, and an informational AI assistant; it does not implement the transaction app or hold user private keys.

Contracts hold pool funds, free-position reserves, and deferred liabilities under their accounting rules. A wallet-based interface does not mean funds never enter a contract.

## Visibility

Distinguish active-cycle minting from closed cycles awaiting their committed beacons. Display the closure time, committed beacon round, finalization or refund transaction, selected records, and paid or deferred amounts. The next cycle can accept mints before a previous cycle is finalized.



## Components and signature delivery

```{=latex}
\begin{figure}[H]
\centering
\begin{tikzpicture}[box/.style={draw,rounded corners,align=center,text width=3.1cm,minimum height=1.1cm,font=\small},>=Stealth]
\node[box] (mint) at (0,0) {FOSNFT\\Robinhood Chain};
\node[box] (processor) at (5.3,0) {ProcessorV2\\Robinhood Chain};
\node[box] (beacon) at (10.6,0) {drand evmnet\\Public BLS beacon};
\node[box] (caller) at (10.6,-2.3) {Keeper or any caller\\Pays gas};
\draw[->,thick] (mint) -- node[above,font=\footnotesize] {Record + funds} (processor);
\draw[->,dashed] (beacon) -- node[right,font=\footnotesize] {Signature} (caller);
\draw[->,thick] (caller.west) -| node[pos=.3,below,font=\footnotesize] {Submit for verification} (processor.south);
\node[box] (referral) at (0,-4.5) {Referral\\Independent plans};
\node[box] (verify) at (5.3,-4.5) {Verify\\Authenticity registry};
\draw[->,dashed] (mint.south) -- ++(0,-2.5) -| node[pos=.7,right,font=\footnotesize] {Optional} (verify.north);
\draw[->,dashed] (referral) -- node[above,font=\footnotesize] {Optional} (verify);
\end{tikzpicture}
\caption{Public signature delivery is separate from on-chain verification. FOSNFT reserves and caller gas serve different purposes.}
\end{figure}
```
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

See [contract processing](https://fos.ooo/document/docs/technical/allocation-contract), [application behavior](https://fos.ooo/document/docs/technical/application), [funding operations](https://fos.ooo/document/docs/technical/operations), and [economics](https://fos.ooo/document/docs/market-insights/economics).



## Cycle state and terminal outcomes

```{=latex}
\begin{figure}[H]
\centering
\begin{tikzpicture}[box/.style={draw,rounded corners,align=center,text width=3.2cm,minimum height=1cm,font=\small},>=Stealth]
\node[box] (close) at (0,0) {Final mint closes cycle\\Beacon commitment: +20};
\node[box] (next) at (5.3,0) {Next cycle opens\\Immediately};
\node[box] (signature) at (0,-2.2) {Committed signature\\Published and eligible};
\node[box] (final) at (5.3,-2.2) {Anyone finalizes\\Verify, select, allocate};
\node[box] (refund) at (10.6,0) {Closed, unfinalized\\After seven days};
\node[box] (terminal) at (10.6,-2.2) {Anyone refunds\\Contributions only};
\node[box] (claims) at (5.3,-4.4) {Rejected ETH transfers\\Deferred claim()};
\draw[->,thick] (close) -- (next);
\draw[->,thick] (close) -- (signature);
\draw[->,thick] (signature) -- (final);
\draw[->,thick] (refund) -- (terminal);
\draw[->,thick] (final) -- (claims);
\draw[->,thick] (terminal.south) -- ++(0,-1) -| (claims.east);
\end{tikzpicture}
\caption{Finalized and refunded are mutually exclusive terminal states. Every completion or recovery requires an explicit transaction.}
\end{figure}
```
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

See [Referral Contract](https://fos.ooo/document/docs/technical/referral-contract) and [Verify](https://fos.ooo/document/docs/technical/verification-contract).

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

After seven days, a closed and unfinalized cycle is eligible for `refundRound`, which returns pool contributions rather than admin fees or gas. It requires an explicit transaction and has no dedicated app button in the supplied implementation. Once refunded, the cycle cannot be finalized. See [mechanics](https://fos.ooo/document/docs/protocol/mechanics) for exact conditions and deferred claims.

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

# Collection Economics

## Per-position amounts

| Collection | Type ID | Nominal label | Admin fee | Admin per paid mint | Pool contribution per position |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | 3 | $3 | 5% | $0.15 | $2.85 |
| Samurai | 13 | $13 | 3% | $0.39 | $12.61 |
| Noble | 25 | $25 | 2% | $0.50 | $24.50 |

Dollar labels are product examples. Contract payments, contributions, allocations, and refunds use native ETH at the configured prices, with integer rounding. Read the selected cycle's settings before signing.



Pool contribution percentages describe payment accounting, not an individual financial return. Network gas, operations, and keeper submission costs are separate.

## Protocol cycle accounting

The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values.

A 500-position cycle contains 495 paid positions and five gas-only positions, or 1% of positions. At the nominal product labels, the following accounting illustration excludes gas, operating costs and integer rounding. It does not quote a live ETH price or promise USD value.

| Collection | Paid inflow | Admin fees | Free funding | Net reserve increase | Cycle pool |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | $1,485.00 | $74.25 | $14.25 | $60.00 | $1,425.00 |
| Samurai | $6,435.00 | $193.05 | $63.05 | $130.00 | $6,305.00 |
| Noble | $12,375.00 | $247.50 | $122.50 | $125.00 | $12,250.00 |

Paid inflow = cycle pool + net reserve increase. A positive full-cycle net reserve increase does not guarantee enough cash at the next free position. FOSNFT must hold the required contribution when each free position is reached. Existing liabilities, reserve protection, gas and operating needs remain separate.

For a cycle with capacity `N`, `F` free positions, configured price `P`, and admin fraction `a`, before integer rounding:

```text
paidInflow       = (N - F) * P
adminFees        = (N - F) * P * a
freeFunding      = F * P * (1 - a)
cyclePool        = N * P * (1 - a)
netReserveIncrease = adminFees - freeFunding
```

A negative reserve change requires carried funding or top-ups. Read each cycle's stored contribution and actual ETH prices rather than inferring them from a dollar label.

## Recurring free positions and liquidity

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. FOSNFT supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient FOSNFT funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle.

Keep enough FOSNFT funding for each upcoming free contribution and an appropriate future-cycle reserve. Check timing and actual balances before minting or withdrawing; finalization gas is a separate keeper budget.

## Refund accounting

After eligible seven-day recovery, each position's recorded purchaser receives its stored pool contribution. This includes system-funded free positions. Admin fees and gas are excluded. Refunds and completed selection allocations are mutually exclusive terminal outcomes. Rejected transfers remain deferred liabilities.

## Independent referral accounting

The direct referrer's active $2/$5/$10 plan determines 50%/60%/82% of a registration or upgrade payment. Upgrade cost is the current configured price difference; the original referrer remains fixed. Without a direct referrer, 100% is the administrative allocation. The administrative allocation is the amount remaining after the direct-referral commission, not a statement that it is all transferred to one wallet. These payments do not change collectible weights or fund an individual's cycle position.

The administrative allocation varies with the direct referrer’s active nominal $2, $5 or $10 plan: 50%, 40% or 18% of the payment, respectively, or 100% without a direct referrer. These are the amounts remaining after the direct-referral commission, not a statement that the complete allocation is transferred to one wallet. Campaign funding is limited to genuinely available funds after reserved contributions and liabilities.

Campaign funding must use genuinely available admin funds after user liabilities and appropriate current/future reserve budgets. It cannot consume ProcessorV2 pools. See [operations](https://fos.ooo/document/docs/technical/operations).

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

See [Leaderboard](https://fos.ooo/document/docs/leaderboard), [Campaigns](https://fos.ooo/document/docs/campaigns), [campaign design](https://fos.ooo/document/docs/technical/campaign-contract), and the [16-phase roadmap](https://fos.ooo/document/docs/roadmap).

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

The campaign is separate from the collection cycle's 17-record selection. Its planned three-account 50/30/20 split must not be confused with the cycle's 1/6/10 collectible groups. See [Growth Campaign](https://fos.ooo/document/docs/campaigns/growth).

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

# Digital Collectibles & Loyalty Research

**Source review: November 13, 2026.** This report distinguishes externally checked network and protocol facts, supplied FOS implementation details, and proposed adoption measures. It does not present an unmeasured market-size forecast or claim observed demand without a dataset.

## Infrastructure evidence

| Observation | Source | Relevance |
| :--- | :--- | :--- |
| Robinhood mainnet uses chain ID 4663 and native ETH | Mainnet registry [1] | Wallets and accounting must use the correct environment |
| Robinhood testnet uses separate chain ID 46630 | Testnet registry [2] | Exclude test traffic from production adoption measures |
| ERC-721 specifies non-fungible ownership and transfers | ERC-721 standard [3] | Asset ownership and certificate status can be inspected separately |
| drand implements threshold-signature verification and an EVM-compatible BN254 scheme | Cryptographic implementation [4] | Public signature verification is a documented protocol capability; FOS constructor settings still require verification |

The supplied FOS summary specifies evmnet, three-second beacons, an immutable public key, and commitment to a beacon 20 rounds ahead. Those deployment details are project-supplied information; upstream protocol code does not independently confirm them. Direct public-beacon API access and deployed FOS code were not verified in this review.

## User segments and product fit

| Segment | Need | FOS design | Measure of actual demand |
| :--- | :--- | :--- | :--- |
| Digital collectors | Visible assets and provenance | Collectibles and optional origin certificates | Successful acquisitions, distinct production minters, repeat participation |
| Community participants | Inspectable allocation rules | Stored cycle rules, public beacon verification, public finalization, and recovery | Cycle completion, finalization latency, completed allocations and claims |
| Community advocates | Direct attribution | Independent plans with a fixed direct referrer | Valid registrations, paid upgrades, and active referrers |
| Integrators | Reliable public state | Separate contract responsibilities and explicit terminal states | Verified ABI integrations, event reconciliation, signature verification tests |

These segments are product-fit hypotheses. Network registries, standards, and cryptographic source code do not report FOS users, sales, market share, or revenue.

## Accessibility and sustainability

Nominal collection labels are $3, $13, and $25; actual amounts use configured ETH prices. The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values. A cycle contains 495 paid positions and five gas-only positions, or 1% of positions. FOSNFT pays the full contribution for each gas-only position.

Pool fractions per paid mint are 95%, 97%, and 98%. These are accounting shares, not individual returns. Paid inflow equals the cycle pool plus net reserve increase. A positive full-cycle net reserve increase does not guarantee enough cash at the next free position. FOSNFT must hold the required contribution when each free position is reached. Existing liabilities, reserve protection, gas and operating needs remain separate. See [economics](https://fos.ooo/document/docs/market-insights/economics).

## Comparative criteria

Compare asset ownership, fees, eligibility, selection evidence, operator authority, completion availability, and recovery paths across platforms. FOS's stated design offers public signature verification and permissionless completion; it still depends on beacon availability, valid contracts, a funded submitting wallet, and network access. These are design properties and dependencies, not a measured competitor ranking.

## Adoption measurement

Record reporting period, network, verified addresses, successful receipts, and deduplication rules. Distinguish wallets from people, registrations from active participation, allocations from settled payments, and refunds from completed distributions. Exclude test activity, failed transactions, repeated events, and self-transfers from production demand totals. Publish actual datasets and methods before presenting numerical adoption or market-share claims.

## Sources

1. [Robinhood mainnet network registry](https://raw.githubusercontent.com/ethereum-lists/chains/4a2f1946a185a3e218f7f0b16a9d2f3746c2b40b/_data/chains/eip155-4663.json) — pinned source, checked November 13, 2026.
2. [Robinhood testnet network registry](https://raw.githubusercontent.com/ethereum-lists/chains/4a2f1946a185a3e218f7f0b16a9d2f3746c2b40b/_data/chains/eip155-46630.json) — pinned source, checked November 13, 2026.
3. [ERC-721 token standard](https://raw.githubusercontent.com/ethereum/ercs/48dc87a2897c1d412d6df688c2d7df1229f2b30c/ERCS/erc-721.md) — pinned source, checked November 13, 2026.
4. [drand cryptographic scheme implementation](https://raw.githubusercontent.com/drand/drand/e8dd607147c676086312b21c22d923dd6a07209a/crypto/schemes.go) — pinned source, checked November 13, 2026.

# Promotional Distribution Trust Research

**Source review: November 13, 2026.** This report evaluates observable controls. It does not invent survey results or equate on-chain automation with independent security certification.

## What a user can inspect

| Question | Information to expose | Verification basis |
| :--- | :--- | :--- |
| Which collectible did I receive? | Token, collection, position, recorded purchaser, current ownership | Successful mint receipt and ERC-721 ownership [3] |
| How was the cycle committed? | Stored rules, closure time, exact future beacon round | ProcessorV2 cycle state and verified code |
| How was selection reproduced? | Public signature, fixed key, exact hash encodings, pool ordering, selected records | On-chain verification and public selection function; drand scheme context [4] |
| Can anyone complete it? | Eligible beacon, pending cycles, public finalization, transaction costs | Verified ABI, current state, and finalization receipts |
| Was the allocation or refund paid? | Amount, transfer result, deferred liability, claim receipt | Contract accounting and confirmed transactions |
| Is a certificate active? | Origin record and current status | Verify state, independently of mere token existence |

## User journey and failure visibility

The final mint closes its cycle, records a future beacon, and immediately opens the next cycle. Allocation processing follows a separate eligible finalization. Show these stages separately. The first 100 positions are double-weighted under the protocol specification, and each mint record is selected at most once. One wallet can have multiple selected records.

Make the zero purchase value and gas cost of positions 10, 100, 200, 300 and 400 clear in every collection cycle. If FOSNFT cannot fund a free contribution, disclose the funding block rather than inviting an ordinary paid mint. A keeper gas shortage affects automatic submission and can be covered by another caller; it does not fund free positions.

Show the seven-day refund eligibility and terminal state. A refund returns each position's contribution, not its admin fee or gas. Failed direct transfers remain visible as claimable liabilities. Finalized and refunded cycles are mutually exclusive.

## Measure actual reliability

Measure closure-to-beacon, beacon-to-finalization, caller type, gas usage, transfer outcomes, deferred claims, and refunds with a stated observation window and sample size. Distinguish unavailable beacon data, RPC failures, reserve shortages, insufficient sender gas, and rejected recipient transfers. Usability claims need task completion data or a documented study.

## Sources

1. [Robinhood mainnet network registry](https://raw.githubusercontent.com/ethereum-lists/chains/4a2f1946a185a3e218f7f0b16a9d2f3746c2b40b/_data/chains/eip155-4663.json) — pinned source, checked November 13, 2026.
2. [Robinhood testnet network registry](https://raw.githubusercontent.com/ethereum-lists/chains/4a2f1946a185a3e218f7f0b16a9d2f3746c2b40b/_data/chains/eip155-46630.json) — pinned source, checked November 13, 2026.
3. [ERC-721 token standard](https://raw.githubusercontent.com/ethereum/ercs/48dc87a2897c1d412d6df688c2d7df1229f2b30c/ERCS/erc-721.md) — pinned source, checked November 13, 2026.
4. [drand cryptographic scheme implementation](https://raw.githubusercontent.com/drand/drand/e8dd607147c676086312b21c22d923dd6a07209a/crypto/schemes.go) — pinned source, checked November 13, 2026.


# Governance, Risks, and Eligibility

Supported owner powers, stored cycle settings, and deployment-fixed values must be distinguished. Referral prices and split rates are configurable. Verify registry permissions, manual issuance, read interfaces, and revocation must be checked against the verified ABI separately from the current certifyFromContract integrations. ProcessorV2 fixes the beacon public key and seven-day refund delay at deployment, while cycle configuration must be read for the actual cycle. Independent audits, administrative key protections, and deployment evidence require their own published support.

Users face contract, wallet, network, public-beacon availability, service-operation, ETH volatility, and regulatory risks. An informational interface does not guarantee contract correctness, transaction completion, allocations, resale liquidity, or financial returns. Funds enter contracts and remain subject to their accounting and state transitions.

The project access policy requires age 18 or older and excludes the United States, Canada, United Kingdom, EEA, China, and sanctioned jurisdictions. Do not bypass restrictions. Applicable requirements depend on product mechanics and jurisdiction. Obtain qualified advice and read the current Terms of Service and Privacy Policy. This document does not waive mandatory consumer rights.

# Appendix: Failure and Recovery Cases

| Event | Documented behavior |
| :--- | :--- |
| Ordinary mint has incorrect value | Contract exact-price checks reject it |
| Free position has insufficient funding | Mint cannot advance until FOSNFT is funded; ordinary paid value cannot bypass it |
| Future beacon is not published | Cycle remains pending; later delivery can retry |
| Invalid or early signature | On-chain verification/time checks reject finalization |
| Keeper stops or lacks gas | Another caller can submit the same eligible signature and pay its own gas |
| Caller loses a finalization race | Refresh terminal state; an already submitted stale transaction may revert and consume gas |
| Closed cycle remains unfinalized for seven days | Anyone can explicitly request contribution refunds under the contract checks |
| Refund races with finalization | First valid confirmed terminal transition governs; the incompatible operation is rejected |
| Recipient rejects ETH | Liability remains recorded for claim() |
| Referral registration has no referrer | Full initial or upgrade payment is the administrative allocation; this does not mean a transfer to one wallet |
| Authenticity registration is revoked | Record existence does not establish current validity; consult the verified registry read interface |

# Appendix: Glossary

| Term | Meaning |
| :--- | :--- |
| Cycle | Collection-scoped mint records with stored configuration and independent completion state |
| drand evmnet | Public threshold-BLS beacon used by the supplied ProcessorV2 configuration |
| Beacon commitment | Future drand round stored when a cycle closes |
| Finalization | Public submission and verification of the eligible signature followed by selection and allocations |
| Weight | Number of selection entries assigned to a mint record; the first 100 have two entries each and the other 400 have one, giving 600 weighted entries; all copies of a selected record are removed so each record is selected at most once |
| Free position | Zero purchase value for the user, gas still applies, and FOSNFT supplies the full contribution |
| Contribution refund | Terminal return of per-position pool funding after the seven-day eligibility delay |
| Deferred claim | Recorded ETH liability after a direct transfer fails |
| Verify registration | Current FOSNFT and Referral integrations call certifyFromContract to record authenticity without a second NFT; manual issuance requires separate ABI verification |

# References

1. [Public protocol specification](https://fos.ooo/document/docs/protocol) and [collection mechanics](https://fos.ooo/document/docs/protocol/mechanics).
2. [Referral contract reference](https://fos.ooo/document/docs/technical/referral-contract) and [Verify registry reference](https://fos.ooo/document/docs/technical/verification-contract).
3. Current protocol, integration, operational, and research pages linked throughout this document.
4. Pinned external sources cited in the research reports; source integrity and verification boundaries are recorded in `manifest.json`.

The complete editable LaTeX source is maintained in the project repository. The whitepaper page displays and downloads the current PDF.
