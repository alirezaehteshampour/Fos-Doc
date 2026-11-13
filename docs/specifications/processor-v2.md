# ProcessorV2 implementation summary

Source: project-supplied technical summary dated November 13, 2026. This English reference records supplied behavior; it is not independently verified Solidity, ABI, deployment data, or operational measurements.

The reported reference configuration has **20 positions**, **17 selected mint records**, **double weight for positions 1–5**, and **zero purchase value at positions 5 and 10** in every cycle of each collection. Capacity, recipient group counts and percentages, contribution per position, and weighted positions are stored for each cycle. Read that cycle's actual on-chain settings; do not assume a universal capacity or apply these reference amounts to a differently configured deployment.

## Beacon and lifecycle

The supplied network is drand evmnet, operated by the League of Entropy, with a three-second beacon interval and a deployment-fixed BLS public key.

1. Each successful mint adds the next numbered position to the active cycle for its collection.
2. The final position closes that cycle in the same transaction. ProcessorV2 commits to the current drand beacon round plus **20**, approximately **60 seconds** ahead at a three-second interval. That future signature is not available when the commitment is made.
3. The next collection cycle opens **immediately**, while the closed cycle awaits finalization.
4. After the committed beacon is published and its scheduled time has arrived, anyone can submit its signature through `finalizeDraw`.
5. ProcessorV2 checks the signature on-chain against its fixed deployment public key, the exact committed beacon round, the scheduled time, and the cycle's terminal status. Invalid, early, repeated, or refunded-cycle finalization is rejected.
6. Successful finalization selects the eligible mint records and attempts their ETH allocations in that transaction. Rejected transfers become deferred claims.

## Selection

```text
randomness = keccak256(drand signature)
seed       = keccak256(randomness, collectionType, roundId)
pick i     = keccak256(seed, i) mod remainingPoolSize
```

These formulas describe the selection sequence, not a complete ABI or byte-encoding specification. Exact encodings, integer types, pool ordering, and removal order must match verified ProcessorV2 code when independently reproducing a result. Use the contract's public `selectWinners` function with its verified ABI where appropriate. The FOS hash of the signature must not be replaced by an API field without checking the contract's exact hash rule.

The first five positions each contribute two selection entries; the remaining positions contribute one. A 20-position reference cycle therefore begins with **25 weighted entries**. After a record is selected, all its entries are removed. Each mint record can be selected at most once per cycle. One wallet can receive multiple allocations through different records. Double weight describes relative selection weight, not a guaranteed allocation or an exact doubling of final inclusion probability.

| Selection order | Records | Group share | Share per record |
| :--- | ---: | ---: | ---: |
| First | 1 | 50% | 50% plus integer-rounding residue |
| Next six | 6 | 30% | 5% |
| Next ten | 10 | 20% | 2% |

These are the reported group settings. Payments are attempted directly. Failed transfers are recorded in `pendingWithdrawals` and can be collected through `claim()`. A failed direct transfer does not erase the liability.

## Completion

| Route | Availability and behavior |
| :--- | :--- |
| FOS keeper | Polls every 4 seconds, fetches the committed evmnet signature, and submits it when eligible; normal completion is approximately one minute after closure, not a deadline guarantee |
| Mint-assisted finalization | After 90 seconds from closure, the app attempts to include eligible finalization with a user's mint; that user pays the additional gas |
| Public app action | After 3 minutes from closure, the app exposes a finalization action when the exact signature is available; a connected user pays gas |
| Explorer or independent client | Anyone can call `finalizeDraw` with the correct signature using the verified ABI, as soon as the contract's beacon/time checks permit |

The 90-second and three-minute thresholds are application behavior, not permission restrictions on the public contract function. They are measured from cycle closure. The app polls every 30 seconds while in the foreground, so the action can appear about 30 seconds after its threshold. An unconnected user is prompted to connect a wallet. If another caller completes the cycle first, refresh the state and hide the action; a stale transaction may revert and still consume gas.

For mint-assisted completion, signature-fetch or preparation errors fall back to an ordinary mint. The application must handle finalization races and failures without making an eligible ordinary mint depend on successful finalization. This behavior belongs to the main application; this documentation website does not implement wallet transactions.

The caller cannot choose a different valid signature for the committed beacon. With the same stored cycle and signature, selection is deterministic regardless of caller or submission time. Delayed finalization does not create a new selection outcome. This does not remove beacon-availability, network, or contract risks.

## Free-position funding

Positions **5 and 10** in the reported configuration are free to the purchaser in **every cycle of Buddy, Samurai, and Noble**. The purchaser sends zero purchase value and pays network gas. FOSNFT supplies the full configured pool contribution from its own balance. Position 5 also has double selection weight; position 10 has ordinary weight.

If FOSNFT cannot fund the next free position, that mint fails. Paying the ordinary purchase price does not bypass a free position. That collection cycle cannot advance past the position until FOSNFT receives enough ETH. The first four paid mints do not generate enough admin fees to fund position 5, so a new cycle needs a carried reserve.

The contract's withdrawable amount protects remaining free positions in currently active cycles, not all future cycles. Operations must also leave a reserve for several upcoming cycles across all three collections. Funding FOSNFT resolves a free-position shortage; funding the keeper wallet serves a separate purpose.

## Recovery

`refundRound` is public and requires all three conditions: the cycle is closed, it has not been finalized, and at least **604,800 seconds (7 days)** have elapsed since closure. The delay is fixed at deployment. A separate transaction is required; there is no automatic execution and no dedicated app button in the supplied integration. The caller pays gas and can use the explorer or an independent client.

The transaction returns **each position's pool contribution** to that position's recorded purchaser. It does not return the purchase's admin fee or network gas. A free position's system-funded contribution is returned to that free position's purchaser too. Rejected transfers become claimable deferred balances through `claim()`.

A refunded cycle is terminal and cannot be finalized. A finalized cycle cannot be refunded. If both transactions compete after the deadline, the first valid terminal transition confirmed on-chain determines the state; the later incompatible transaction is rejected. No administrator can manually choose recipients or take the cycle pool through this recovery route.

The recovery conditions concern elapsed time and cycle state; they do not require anyone to prove a permanent drand outage. Temporary beacon or connectivity problems may also leave a cycle pending. Public finalization can proceed while its contract checks remain satisfied and the cycle has not been refunded.

## Service operations

Keeper polls every four seconds using getPendingDraws, retrieves the exact evmnet signature, submits finalizeDraw, and records status for monitoring. The Node.js service starts with its host and restarts five seconds after exit. The app polls every 30 seconds in the foreground. A monitor reads status every five minutes and alerts on stale status, errors, old pending cycles, or fewer than five funded finalizations.

Reported gas samples are 1.3–1.6 million gas, approximately 0.000026–0.000033 ETH at the observed gas price; about 0.0007 ETH was suggested for 20 finalizations. These are variable operational observations. The Buddy test example reports 0.00000018 ETH in admin fees versus 0.00000038 ETH in free-position costs. Initial top-up amounts, completed-cycle counts, and reported successful selections do not independently establish current balances, uptime, or verified security. No shortened contract or keeper address is published as configuration.
