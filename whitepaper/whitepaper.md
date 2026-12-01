# Executive Summary

FOS offers Fos Digital Collectibles with protocol-defined promotional distributions, independent single-level referrals, and authenticity registration on Robinhood Chain (4663). The `FOSNFTV3` and `ReferralV3` integrations use Verify’s `certifyFromContract` registry path without minting a second NFT. Manual issuance is a separate capability whose ABI and permissions must be verified independently. `ProcessorV3` verifies public drand evmnet BLS signatures on-chain. A closed cycle commits to a future beacon, and anyone can submit the eligible signature for deterministic selection and allocation processing.

The public protocol specification uses 500 mint positions, 17 selected mint records, double weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual stored settings are authoritative for execution. Nominal product labels are not configured ETH price quotes.

The final mint closes its cycle and immediately opens the next. The closed cycle commits to the current drand beacon round plus 100. At three seconds per beacon, separate finalization normally occurs about 5 minutes after closure. The keeper checks every 8 seconds. The app attempts finalization with a mint from 6.5 minutes after closure and offers manual finalization from 7 minutes when the exact signature is available. Anyone may submit the committed signature once contract checks pass. After seven days, a closed, unfinalized cycle becomes eligible for a pool-contribution refund. Failed direct transfers remain deferred liabilities.

The deployed `FOSPrize` contract starts its 30-day growth campaign automatically when user count reaches 5,000 eligible wallets. Paid-mint admin fees and the referral administrative allocation fund the campaign during the 30-day window. Cycle pools and deferred transfers keep their existing accounting.

## Product and operational principles

- Collectibles, referral plans, and authenticity status have separate responsibilities.
- Stored cycle rules, future beacon commitments, and on-chain verification make selection inspectable.
- Selection is weighted and probabilistic before the signature is available; a purchase does not guarantee an allocation.
- Free positions have zero purchase value for the user but require system-funded contributions and user gas.
- FOSNFTV3 reserves and keeper gas are separate budgets; neither may consume user pool or deferred liabilities.
- Public finalization does not eliminate the need for an eligible signature, network access, transaction submission, and gas.

# Market Context

Pinned Robinhood metadata, the ERC-721 standard, and drand cryptographic source support the infrastructure discussion. Product settings follow the public protocol specification. Proposed user segments and adoption measures are hypotheses rather than observed market share, user counts, or financial forecasts.

Per-paid-mint pool fractions are 95%, 97%, and 98%. These are accounting flows rather than individual returns. The public cycle model has 495 paid positions and five gas-only positions, or 1% of its 500 positions. Outside the growth campaign, net reserve change is paid-position admin fees minus the five system-funded contributions. A positive full-cycle net reserve change does not guarantee liquidity at the next free position: available FOSNFTV3 funds must cover that contribution when due. Keeper gas requires a separate budget.


# Platform Infrastructure

## Networks

The FOS launch contracts use **Robinhood Chain**, chain ID **4663**. See the [contract overview](https://fos.ooo/document/docs/technical/smart-contracts) for addresses and Blockscout links.

- Chain ID: `4663`
- Native currency: ETH
- RPC: `https://rpc.mainnet.chain.robinhood.com`
- Explorer: [Robinhood Chain Blockscout](https://robinhoodchain.blockscout.com)
- Network documentation: [Robinhood Chain](https://docs.robinhood.com/chain)

Confirm `eth_chainId` and the contract address before signing.

## Public randomness

The final mint closes the active cycle and immediately opens the next. A separate transaction finalizes the closed cycle. At closure, the cycle commits to the current drand round plus 100. With three-second beacons, finalization normally occurs about 5 minutes after closure. The keeper checks every 8 seconds. From 6.5 minutes after closure the app attempts finalization with a mint, and from 7 minutes it offers manual finalization when the exact signature is available. Anyone can submit the committed signature once the contract’s time and state checks pass. The contract verifies the BLS signature on-chain. A delivery service cannot substitute its own random value. See [mechanics](https://fos.ooo/document/docs/protocol/mechanics).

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
\node[box] (mint) at (0,0) {FOSNFTV3\\Robinhood Chain};
\node[box] (processor) at (5.3,0) {ProcessorV3\\Robinhood Chain};
\node[box] (beacon) at (10.6,0) {drand evmnet\\Public BLS beacon};
\node[box] (caller) at (10.6,-2.3) {Keeper or any caller\\Pays gas};
\draw[->,thick] (mint) -- node[above,font=\footnotesize] {Record + funds} (processor);
\draw[->,dashed] (beacon) -- node[right,font=\footnotesize] {Signature} (caller);
\draw[->,thick] (caller.west) -| node[pos=.3,below,font=\footnotesize] {Submit for verification} (processor.south);
\node[box] (referral) at (0,-4.5) {ReferralV3\\Independent plans};
\node[box] (verify) at (5.3,-4.5) {Verify\\Authenticity registry};
\draw[->,dashed] (mint.south) -- ++(0,-2.5) -| node[pos=.7,right,font=\footnotesize] {Optional} (verify.north);
\draw[->,dashed] (referral) -- node[above,font=\footnotesize] {Optional} (verify);
\node[box] (campaign) at (10.6,-4.5) {FOSPrize\\Growth campaign};
\draw[->,dashed] (campaign) -- node[above,font=\footnotesize] {Origin 6} (verify);
\end{tikzpicture}
\caption{Public signature delivery is separate from on-chain verification. FOSNFTV3 reserves and caller gas serve different purposes.}
\end{figure}
```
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

See [contract processing](https://fos.ooo/document/docs/technical/allocation-contract), [application behavior](https://fos.ooo/document/docs/technical/application), [funding operations](https://fos.ooo/document/docs/technical/operations), and [economics](https://fos.ooo/document/docs/market-insights/economics).



## Cycle state and terminal outcomes

```{=latex}
\begin{figure}[H]
\centering
\begin{tikzpicture}[box/.style={draw,rounded corners,align=center,text width=3.2cm,minimum height=1cm,font=\small},>=Stealth]
\node[box] (close) at (0,0) {Final mint closes cycle\\Beacon commitment: +100};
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

See [Referral Contract](https://fos.ooo/document/docs/technical/referral-contract) and [Verify](https://fos.ooo/document/docs/technical/verification-contract).

# Smart Contracts

The launch contracts operate on Robinhood Chain, chain ID **4663**. Blockscout lists the four contracts below as **Exact Match**. Use their linked contract pages for Solidity and ABI details.

| Contract | Responsibility | Address on Robinhood Chain |
| :--- | :--- | :--- |
| `FOSPrize` | Growth campaign | [`0x2e833e8Ed8ad6773F89530E1e9fd6CfA3c886887`](https://robinhoodchain.blockscout.com/address/0x2e833e8Ed8ad6773F89530E1e9fd6CfA3c886887?tab=contract) |
| `ProcessorV3` | Cycles, drand verification, and allocations | [`0x56a8Cb2C78Fc82941314728Aeb83C84D2f7096aA`](https://robinhoodchain.blockscout.com/address/0x56a8Cb2C78Fc82941314728Aeb83C84D2f7096aA?tab=contract) |
| `FOSNFTV3` | Collections and minting | [`0xA5f8d39fF1a94C28F63cbeDdb4dfE7c9601DDcCA`](https://robinhoodchain.blockscout.com/address/0xA5f8d39fF1a94C28F63cbeDdb4dfE7c9601DDcCA?tab=contract) |
| `ReferralV3` | Referral plans | [`0xC67a34db1118345a82534A9CFF9e0E7939b001b8`](https://robinhoodchain.blockscout.com/address/0xC67a34db1118345a82534A9CFF9e0E7939b001b8?tab=contract) |
| Verify | Authenticity registry | See the [Verify contract reference](https://fos.ooo/document/docs/technical/verification-contract) |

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

Ownership transfers in two steps. The current owner proposes the new wallet, and that wallet accepts. A cycle can hold at most 1,000 mint positions and must select at least one mint record. The token URI is limited to 256 bytes. During the growth campaign, admin wallets, free positions, and collection configuration are locked. The owner has no path to withdraw campaign funds. See the [Verify contract reference](https://fos.ooo/document/docs/technical/verification-contract) for registry permissions and integration behavior.

## Deployment validation

Before integration, confirm the verified ABI, constructor values, roles, and stored settings for the intended contract on chain ID 4663.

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

# Main Application Integration

The wallet transaction application and its keeper are separate from this documentation website. The behavior below follows the supplied implementation summary and must be checked against the deployed app and verified ABI.

## Wallet and minting

1. Confirm Robinhood Chain ID 4663 and match the [launch addresses](https://fos.ooo/document/docs/technical/smart-contracts).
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

Expose collection/cycle IDs, stored settings, closure time, committed drand round and scheduled time, signature availability, finalization/refund receipts, selected records, direct payments, and deferred claims. Display free-position funding separately from keeper gas. Use the [leaderboard rules](https://fos.ooo/document/docs/leaderboard) for scoring and on-chain [campaign state](https://fos.ooo/document/docs/technical/campaign-contract) for distributions.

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

After seven days, a closed and unfinalized cycle is eligible for `refundRound`, which returns pool contributions rather than admin fees or gas. It requires an explicit transaction and has no dedicated app button in the supplied implementation. Once refunded, the cycle cannot be finalized. See [mechanics](https://fos.ooo/document/docs/protocol/mechanics) for exact conditions and deferred claims.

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

# Collection Economics

## Per-position amounts

| Collection | Type ID | Nominal label | Admin fee | Admin per paid mint | Pool contribution per position |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | 3 | $3 | 5% | $0.15 | $2.85 |
| Samurai | 13 | $13 | 3% | $0.39 | $12.61 |
| Noble | 25 | $25 | 2% | $0.50 | $24.50 |

The USD targets are $3/$13/$25 for Buddy, Samurai, and Noble and $2/$5/$10 for referral plans. A dedicated pricing wallet automatically updates the contract’s ETH prices based on the market price of ETH. The owner does not hold this pricing role. Each price can change at most once per day, by up to 10% per change, and must stay within 25% to 400% of its deployment-day ETH price. During the growth campaign, each price must also stay within 20% of its ETH price when the campaign started. The exact transaction amount is determined by the ETH price stored in the contract. Pool contributions, allocations, and refunds use native ETH with integer rounding.



Pool contribution percentages describe payment accounting, not an individual financial return. Network gas, operations, and keeper submission costs are separate.

## Protocol cycle accounting

The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values.

Outside the growth campaign, the following illustration assumes the collection retains its admin fees. A 500-position cycle contains 495 paid positions and five gas-only positions, or 1% of positions. At the nominal product labels, the following accounting illustration excludes gas, operating costs and integer rounding. It does not quote a live ETH price or promise USD value.

| Collection | Paid inflow | Admin fees | Free funding | Net reserve increase | Cycle pool |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Buddy | $1,485.00 | $74.25 | $14.25 | $60.00 | $1,425.00 |
| Samurai | $6,435.00 | $193.05 | $63.05 | $130.00 | $6,305.00 |
| Noble | $12,375.00 | $247.50 | $122.50 | $125.00 | $12,250.00 |

Paid inflow = cycle pool + net reserve increase. A positive full-cycle net reserve increase does not guarantee enough cash at the next free position. `FOSNFTV3` must hold the required contribution when each free position is reached. Existing liabilities, reserve protection, gas and operating needs remain separate.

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

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. `FOSNFTV3` supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient `FOSNFTV3` funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle.

Keep enough `FOSNFTV3` funding for each upcoming free contribution and an appropriate future-cycle reserve. Check timing and actual balances before minting or withdrawing; finalization gas is a separate keeper budget.

## Refund accounting

After eligible seven-day recovery, each position's recorded purchaser receives its stored pool contribution. This includes system-funded free positions. Admin fees and gas are excluded. Refunds and completed selection allocations are mutually exclusive terminal outcomes. Rejected transfers remain deferred liabilities.

## Independent referral accounting

The direct referrer's active $2/$5/$10 plan determines 50%/60%/82% of a registration or upgrade payment. Upgrade cost is the current configured price difference; the original referrer remains fixed. Without a direct referrer, 100% is the administrative allocation. The administrative allocation is the amount remaining after the direct-referral commission, not a statement that it is all transferred to one wallet. These payments do not change collectible weights or fund an individual's cycle position.

The administrative allocation varies with the direct referrer’s active nominal $2, $5 or $10 plan: 50%, 40% or 18% of the payment, respectively, or 100% without a direct referrer. These are the amounts remaining after the direct-referral commission, not a statement that the complete allocation is transferred to one wallet. Campaign funding is limited to genuinely available funds after reserved contributions and liabilities.

During the growth campaign, admin fees from paid mints and the administrative allocation from referral plan payments flow into `FOSPrize`. Cycle pools and deferred user transfers stay outside campaign funding. For the reserve illustration above, a collection retains paid-mint admin fees outside the campaign. See [growth campaign rules](https://fos.ooo/document/docs/campaigns/growth) and [operations](https://fos.ooo/document/docs/technical/operations).

# Community & Incentives

Buddy, Samurai, and Noble mints award 2, 4, and 6 points respectively, including gas-only mints. On initial registration, the buyer and their direct referrer each receive 1, 2, or 3 points for a $2, $5, or $10 plan respectively. An upgrade awards only the buyer the difference between the two plans’ point values. The direct referrer receives no upgrade points. Deployer, keeper, and contract admin wallets receive no points and are excluded from the user count. A counted user is an eligible wallet with at least one point.

Points measure participation. Cycle selection weights and direct-referral commissions follow their own contract rules.

## Growth campaign

`FOSPrize` starts the 30-day growth campaign automatically when the eligible wallet count reaches 5,000. Campaign points start at zero and the triggering transaction contributes neither points nor funds. Eligible admin receipts fund milestone allocations at a 50/30/20 split. Ties favor the wallet that first reached the tied score.

See [Leaderboard](https://fos.ooo/document/docs/leaderboard), [Campaigns](https://fos.ooo/document/docs/campaigns), and the [growth campaign rules](https://fos.ooo/document/docs/campaigns/growth).

# Campaign Contract

`FOSPrize` is deployed on Robinhood Chain (4663) with fixed growth campaign rules. The 30-day campaign starts automatically when the eligible user count reaches **5,000 wallets**. See the [contract address and explorer](https://fos.ooo/document/docs/technical/smart-contracts).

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

The deployer can recover only the initial principal, and only once six months have elapsed since deployment without the campaign starting. During the campaign, admin wallets, free positions, and collection settings are locked. The owner has no withdrawal path for campaign funds. [Pricing limits](https://fos.ooo/document/docs/market-insights/economics) also apply throughout the campaign.

## Integration and indexing

Verify failures do not block minting or registration. A failed report to `FOSPrize` does not revert either transaction. Count each successful scoring event once and use UTC boundaries for daily and weekly application/indexer views. Campaign ranking and distributions follow the on-chain state. Read the verified ABI before integrating campaign calls. See [Leaderboard](https://fos.ooo/document/docs/leaderboard).

# Public Roadmap

## Community access

See the [Whitelist](https://fos.ooo/document/docs/campaigns/whitelist) and [Free Mint](https://fos.ooo/document/docs/campaigns/free-mint) pages for Genesis participation rules.

## Public protocol

The launch contracts on Robinhood Chain (4663) support collectible minting, promotional distributions, direct referrals, and Verify authenticity records. Cycles use their stored settings, commit to future drand beacons when they close, and complete separately after on-chain verification. See the [protocol overview](https://fos.ooo/document/docs/protocol) and [contract addresses](https://fos.ooo/document/docs/technical/smart-contracts).

## Growth campaign

The deployed `FOSPrize` contract starts its 30-day growth campaign automatically when the eligible user count reaches 5,000 wallets. A wallet counts once it has at least one point. Deployer, keeper, and contract admin wallets are excluded.

The triggering transaction contributes neither points nor funds to the campaign. Campaign points start at zero. Paid mint admin fees and the administrative allocation from referral payments fund the campaign during the 30-day period. Milestone distributions use current campaign rankings and a 50%, 30%, and 20% split. See the [campaign rules and thresholds](https://fos.ooo/document/docs/campaigns/growth).

# Digital Collectibles & Loyalty Research

**Source review: November 13, 2026.** This report distinguishes externally checked network and protocol facts, supplied FOS implementation details, and proposed adoption measures. It does not present an unmeasured market-size forecast or claim observed demand without a dataset.

## Infrastructure evidence

| Observation | Source | Relevance |
| :--- | :--- | :--- |
| Robinhood mainnet uses chain ID 4663 and native ETH | Mainnet registry [1] | Wallets and accounting must use the correct environment |
| Robinhood testnet uses separate chain ID 46630 | Testnet registry [2] | Exclude test traffic from production adoption measures |
| ERC-721 specifies non-fungible ownership and transfers | ERC-721 standard [3] | Asset ownership and certificate status can be inspected separately |
| drand implements threshold-signature verification and an EVM-compatible BN254 scheme | Cryptographic implementation [4] | Public signature verification is a documented protocol capability; FOS constructor settings still require verification |

FOS uses drand evmnet with three-second beacons, a deployment-fixed BLS public key, and a commitment to a beacon 100 rounds ahead of cycle closure. See [platform infrastructure](https://fos.ooo/document/docs/protocol/platform) and the [launch contract overview](https://fos.ooo/document/docs/technical/smart-contracts) for FOS deployment details.

## User segments and product fit

| Segment | Need | FOS design | Measure of actual demand |
| :--- | :--- | :--- | :--- |
| Digital collectors | Visible assets and provenance | Collectibles and optional origin certificates | Successful acquisitions, distinct production minters, repeat participation |
| Community participants | Inspectable allocation rules | Stored cycle rules, public beacon verification, public finalization, and recovery | Cycle completion, finalization latency, completed allocations and claims |
| Community advocates | Direct attribution | Independent plans with a fixed direct referrer | Valid registrations, paid upgrades, and active referrers |
| Integrators | Reliable public state | Separate contract responsibilities and explicit terminal states | Verified ABI integrations, event reconciliation, signature verification tests |

These segments are product-fit hypotheses. Network registries, standards, and cryptographic source code do not report FOS users, sales, market share, or revenue.

## Accessibility and sustainability

Nominal collection labels are $3, $13, and $25; actual amounts use configured ETH prices. The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values. A cycle contains 495 paid positions and five gas-only positions, or 1% of positions. `FOSNFTV3` pays the full contribution for each gas-only position.

Pool fractions per paid mint are 95%, 97%, and 98%. These are accounting shares, not individual returns. Outside the growth campaign, paid inflow equals the cycle pool plus net reserve increase. A positive full-cycle net reserve increase does not guarantee enough cash at the next free position. `FOSNFTV3` must hold the required contribution when each free position is reached. Existing liabilities, reserve protection, gas and operating needs remain separate. See [economics](https://fos.ooo/document/docs/market-insights/economics).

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
| How was the cycle committed? | Stored rules, closure time, exact future beacon round | `ProcessorV3` cycle state and verified code |
| How was selection reproduced? | Public signature, fixed key, exact hash encodings, pool ordering, selected records | On-chain verification and public selection function; drand scheme context [4] |
| Can anyone complete it? | Eligible beacon, pending cycles, public finalization, transaction costs | Verified ABI, current state, and finalization receipts |
| Was the allocation or refund paid? | Amount, transfer result, deferred liability, claim receipt | Contract accounting and confirmed transactions |
| Is a certificate active? | Origin record and current status | Verify state, independently of mere token existence |

## User journey and failure visibility

The final mint closes its cycle, records a future beacon, and immediately opens the next cycle. Allocation processing follows a separate eligible finalization. Show these stages separately. The first 100 positions are double-weighted under the protocol specification, and each mint record is selected at most once. One wallet can have multiple selected records.

Make the zero purchase value and gas cost of positions 10, 100, 200, 300 and 400 clear in every collection cycle. If `FOSNFTV3` cannot fund a free contribution, disclose the funding block rather than inviting an ordinary paid mint. A keeper gas shortage affects automatic submission and can be covered by another caller; it does not fund free positions.

Show the seven-day refund eligibility and terminal state. A refund returns each position's contribution, not its admin fee or gas. Failed direct transfers remain visible as claimable liabilities. Finalized and refunded cycles are mutually exclusive.

## Measure actual reliability

Measure closure-to-beacon, beacon-to-finalization, caller type, gas usage, transfer outcomes, deferred claims, and refunds with a stated observation window and sample size. Distinguish unavailable beacon data, RPC failures, reserve shortages, insufficient sender gas, and rejected recipient transfers. Usability claims need task completion data or a documented study.

## Sources

1. [Robinhood mainnet network registry](https://raw.githubusercontent.com/ethereum-lists/chains/4a2f1946a185a3e218f7f0b16a9d2f3746c2b40b/_data/chains/eip155-4663.json) — pinned source, checked November 13, 2026.
2. [Robinhood testnet network registry](https://raw.githubusercontent.com/ethereum-lists/chains/4a2f1946a185a3e218f7f0b16a9d2f3746c2b40b/_data/chains/eip155-46630.json) — pinned source, checked November 13, 2026.
3. [ERC-721 token standard](https://raw.githubusercontent.com/ethereum/ercs/48dc87a2897c1d412d6df688c2d7df1229f2b30c/ERCS/erc-721.md) — pinned source, checked November 13, 2026.
4. [drand cryptographic scheme implementation](https://raw.githubusercontent.com/drand/drand/e8dd607147c676086312b21c22d923dd6a07209a/crypto/schemes.go) — pinned source, checked November 13, 2026.


# Governance, Risks, and Eligibility

A dedicated pricing wallet updates ETH prices within the limits in this paper. Ownership transfers in two steps, with a proposal from the current owner and acceptance by the new wallet. Verify permissions, manual issuance, reads, and revocation follow the deployed registry ABI. `ProcessorV3` fixes the beacon public key and seven-day refund delay at deployment. Stored settings govern each cycle. The growth campaign locks admin wallets, free positions, and collection configuration for its duration.

Users face contract, wallet, network, public-beacon availability, service-operation, ETH volatility, and regulatory risks. An informational interface does not guarantee contract correctness, transaction completion, allocations, resale liquidity, or financial returns. Funds enter contracts and remain subject to their accounting and state transitions.

The project access policy requires age 18 or older and excludes the United States, Canada, United Kingdom, EEA, China, and sanctioned jurisdictions. Do not bypass restrictions. Applicable requirements depend on product mechanics and jurisdiction. Obtain qualified advice and read the current Terms of Service and Privacy Policy. This document does not waive mandatory consumer rights.

# Appendix: Failure and Recovery Cases

| Event | Documented behavior |
| :--- | :--- |
| Ordinary mint has incorrect value | Contract exact-price checks reject it |
| Free position has insufficient funding | Mint cannot advance until FOSNFTV3 is funded; ordinary paid value cannot bypass it |
| Future beacon is not published | Cycle remains pending; later delivery can retry |
| Invalid or early signature | On-chain verification/time checks reject finalization |
| Keeper stops or lacks gas | Another caller can submit the same eligible signature and pay its own gas |
| Caller loses a finalization race | Refresh terminal state; an already submitted stale transaction may revert and consume gas |
| Closed cycle remains unfinalized for seven days | Anyone can explicitly request contribution refunds under the contract checks |
| Refund races with finalization | First valid confirmed terminal transition governs; the incompatible operation is rejected |
| Recipient rejects ETH | Cycle liabilities remain recorded for `claim()`. Growth campaign liabilities remain assigned to the original recipient, who can withdraw. Anyone can retry sending to that recipient. |
| Referral registration has no referrer | Full initial or upgrade payment is the administrative allocation; this does not mean a transfer to one wallet |
| Authenticity registration is revoked | Record existence does not establish current validity; consult the verified registry read interface |

# Appendix: Glossary

| Term | Meaning |
| :--- | :--- |
| Cycle | Collection-scoped mint records with stored configuration and independent completion state |
| drand evmnet | Public threshold-BLS beacon used by `ProcessorV3` |
| Beacon commitment | Future drand round stored when a cycle closes |
| Finalization | Public submission and verification of the eligible signature followed by selection and allocations |
| Weight | Number of selection entries assigned to a mint record; the first 100 have two entries each and the other 400 have one, giving 600 weighted entries; all copies of a selected record are removed so each record is selected at most once |
| Free position | Zero purchase value for the user, gas still applies, and FOSNFTV3 supplies the full contribution |
| Contribution refund | Terminal return of per-position pool funding after the seven-day eligibility delay |
| Deferred claim | Recorded ETH liability after a direct transfer fails |
| Verify registration | `FOSNFTV3` and `ReferralV3` call `certifyFromContract` to record authenticity without a second NFT; manual issuance requires separate ABI verification |

# References

1. [Public protocol specification](https://fos.ooo/document/docs/protocol) and [collection mechanics](https://fos.ooo/document/docs/protocol/mechanics).
2. [Referral contract reference](https://fos.ooo/document/docs/technical/referral-contract) and [Verify registry reference](https://fos.ooo/document/docs/technical/verification-contract).
3. Current protocol, integration, operational, and research pages linked throughout this document.
4. Pinned external sources cited in the research reports; source integrity and verification boundaries are recorded in `manifest.json`.

The complete editable LaTeX source is maintained in the project repository. The whitepaper page displays and downloads the current PDF.
