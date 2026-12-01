# `ProcessorV3` launch specification

Deployment addresses and explorer links are in the [contract overview](../../content/docs/technical/smart-contracts.mdx). Use the verified ABI for exact types and encodings.

The protocol cycle specification uses 500 mint positions, 17 selected mint records, double selection weight for positions 1–100, and gas-only positions 10, 100, 200, 300 and 400 in every collection cycle. Each cycle’s actual on-chain configuration is authoritative for its execution. Read its stored capacity, contribution, recipient groups and weighted positions before signing; the interface must display the selected cycle’s values.

## Beacon and lifecycle

The beacon network is drand evmnet, operated by the League of Entropy, with a three-second beacon interval and a deployment-fixed BLS public key.

1. Each successful mint adds the next numbered position to the active cycle for its collection.
2. The final position closes that cycle in the same transaction. `ProcessorV3` commits to the current drand beacon round plus **100**, approximately **5 minutes** ahead at a three-second interval. That future signature is not available when the commitment is made.
3. The next collection cycle opens **immediately**, while the closed cycle awaits finalization.
4. After the committed beacon is published and its scheduled time has arrived, anyone can submit its signature through `finalizeDraw`.
5. `ProcessorV3` checks the BLS signature on-chain against its fixed deployment public key, the exact committed beacon round, the scheduled time, and the cycle's terminal status. Invalid, early, repeated, or refunded-cycle finalization is rejected.
6. Successful finalization selects the eligible mint records and attempts their ETH allocations in that transaction. Rejected transfers become deferred claims.

## Selection

```text
randomness = keccak256(drand signature)
seed       = keccak256(randomness, collectionType, roundId)
pick i     = keccak256(seed, i) mod remainingPoolSize
```

These formulas describe the selection sequence, not a complete ABI or byte-encoding specification. Exact encodings, integer types, pool ordering, and removal order must match verified `ProcessorV3` code when independently reproducing a result. Use the contract's public `selectWinners` function with its verified ABI where appropriate. The FOS hash of the signature must not be replaced by an API field without checking the contract's exact hash rule.

The first 100 mint records have two selection entries each; the other 400 have one, creating 600 weighted entries. After a record is selected, all copies of that record are removed. Each record can be selected once, while different records belonging to one wallet can receive separate allocations. Double weight does not guarantee selection or exactly double the final inclusion probability.

| Selection order | Records | Group share | Share per record |
| :--- | ---: | ---: | ---: |
| First | 1 | 50% | 50% plus integer-rounding residue |
| Next six | 6 | 30% | 5% |
| Next ten | 10 | 20% | 2% |

These are the protocol allocation groups; read the selected cycle’s stored settings before signing. Payments are attempted directly. Failed transfers are recorded in `pendingWithdrawals` and can be collected through `claim()`. A failed direct transfer does not erase the liability.

## Completion

| Route | Availability and behavior |
| :--- | :--- |
| FOS keeper | Polls every 8 seconds, fetches the committed evmnet signature, and submits it when eligible; normal completion is approximately 5 minutes after closure, not a deadline guarantee |
| Mint-assisted finalization | After 6.5 minutes from closure, the app attempts to include eligible finalization with a user's mint; that user pays the additional gas |
| Public app action | After 7 minutes from closure, the app exposes a finalization action when the exact signature is available; a connected user pays gas |
| Explorer or independent client | Anyone can call `finalizeDraw` with the correct signature using the verified ABI, as soon as the contract's beacon/time checks permit |

The app measures both thresholds from cycle closure. Independent callers can submit as soon as contract checks pass. The app prompts for a wallet if needed and refreshes the cycle after completion. A stale transaction may revert and consume gas.

For mint-assisted completion, signature-fetch or preparation errors fall back to an ordinary mint. The application must handle finalization races and failures without making an eligible ordinary mint depend on successful finalization. This behavior belongs to the main application; this documentation website does not implement wallet transactions.

The caller cannot choose a different valid signature for the committed beacon. With the same stored cycle and signature, selection is deterministic regardless of caller or submission time. Delayed finalization does not create a new selection outcome. This does not remove beacon-availability, network, or contract risks.

Ownership transfers in two steps. The current owner proposes the new wallet, and that wallet accepts. A cycle can hold at most 1,000 mint positions and must select at least one mint record. The token URI is limited to 256 bytes. Verify failures do not block minting or registration. A failed report to `FOSPrize` does not revert either transaction.

## Free-position funding

Positions 10, 100, 200, 300 and 400 have zero purchase value in every cycle under the protocol specification. The purchaser still pays network gas. `FOSNFTV3` supplies the full configured pool contribution from its balance. Positions 10 and 100 are also double-weighted. A free mint cannot proceed without sufficient `FOSNFTV3` funding; sending the ordinary purchase price cannot bypass it. Withdrawal protection for active-cycle free positions does not budget every future cycle.

Keep enough `FOSNFTV3` funding for each upcoming free contribution and an appropriate future-cycle reserve. Check timing and actual balances before minting or withdrawing; finalization gas is a separate keeper budget.

## Recovery

`refundRound` is public and requires all three conditions: the cycle is closed, it has not been finalized, and at least **604,800 seconds (7 days)** have elapsed since closure. The delay is fixed at deployment. A separate transaction is required; there is no automatic execution and no dedicated app button in the supplied integration. The caller pays gas and can use the explorer or an independent client.

The transaction returns **each position's pool contribution** to that position's recorded purchaser. It does not return the purchase's admin fee or network gas. A free position's system-funded contribution is returned to that free position's purchaser too. Rejected transfers become claimable deferred balances through `claim()`.

A refunded cycle is terminal and cannot be finalized. A finalized cycle cannot be refunded. If both transactions compete after the deadline, the first valid terminal transition confirmed on-chain determines the state; the later incompatible transaction is rejected. No administrator can manually choose recipients or take the cycle pool through this recovery route.

The recovery conditions concern elapsed time and cycle state; they do not require anyone to prove a permanent drand outage. Temporary beacon or connectivity problems may also leave a cycle pending. Public finalization can proceed while its contract checks remain satisfied and the cycle has not been refunded.

## Finalization delivery

A keeper or any independent caller retrieves the committed public evmnet signature and submits `finalizeDraw` when eligible. Finalization gas depends on the deployed code path, cycle configuration, network conditions and transaction gas price. Estimate the exact call before signing and budget the keeper using live estimates. No fixed ETH charge or completion time is guaranteed.
