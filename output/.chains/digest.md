* — 2026-12-10*

_TL;DR: Regulated U.S. bank stablecoins now have a final rulebook effective Jan 18, 2027, while Coinbase and Ethereum core devs publish dated post-quantum migration plans._

1. *FDIC finalizes GENIUS Act stablecoin rule for bank subsidiaries*
   Approved today — second federal regulator after the OCC (Oct 21). State nonmember banks may issue payment stablecoins via subsidiaries: 1:1 reserves, 40% single-counterparty cap, monthly accountant-examined reports, 2-business-day redemption, no yield solely for holding, no pass-through deposit insurance. Effective Jan 18, 2027.
   Why it matters: every U.S. bank-stablecoin pathway is now defined; applications deemed approved after 120 days.
   https://www.disruptionbanking.com/2026/12/10/fdic-finalizes-genius-act-stablecoin-rule-for-bank-subsidiaries/

2. *Coinbase: 100% of custodied Bitcoin quantum-resistant by Jan 19, 2027*
   Migrating to single-use wallets (keys stay hidden until spend): begun Dec 4, custodied BTC done by Jan 19, 2027; 85% of assets by end-Feb; 100% by end-2027. Expect large on-chain BTC flows from known Coinbase wallets; no customer action. Hash-hiding, not post-quantum signatures.
   Why it matters: first dated, fleet-wide custody migration — large Coinbase wallet movements through January are planned rotation, not outflows.
   https://www.coinbase.com/blog/coinbases-product-readiness-for-post-quantum-and-other-cryptography-updates

3. *Ethereum core devs descope Hegotá for fast-path post-quantum consensus*
   At the latest ACD, devs agreed to strip non-critical EIPs from Hegotá to clear a fast path to a post-quantum/AI-era consensus upgrade. Lead spec pq-orbit tiers attestation by balance (top ~4,000–8,000 every slot; smaller validators sampled), capping signature overhead ~125x below a naive swap; devnets targeted Q1 2027.
   Why it matters: Ethereum now has a resourced PQ plan on a clock — finality-cost trade-offs are the open debate.
   https://cryptobriefing.com/ethereum-hegota-quantum-safe-consensus-orbit/

4. *ClickFix campaign abuses OpenCode AI agent to steal crypto-user data*
   Microsoft Threat Intelligence (Dec 8): a fake "cryptocurrency prices" CAPTCHA lures users to paste a PowerShell command in Win+R. Payload: browser-stealer extension + hourly task that downloads OpenCode and runs it auto-approved on attacker prompts — cookies confirmed live; wallet/seed prompts present but unobserved. Removing the extension alone does not kill persistence.
   Why it matters: first documented abuse of a legitimate AI coding agent as payload executor — allow-all agent permissions now equal arbitrary code execution.
   https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/

*Also worth a glance:* NYSE-affiliated tokenized equity venue — Clear Street clearing, Avalanche settlement, pre-year-end launch pending approval · Nasdaq Latitude ATS planned Q2 2027 (BNY, Kraken settlement).