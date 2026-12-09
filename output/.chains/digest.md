ℹ️ Digest — 2026-12-09

**Digest — 2026-12-09**

_TL;DR: Anthropic and OpenAI found flaws in widely used cryptography; browsers drop P-256 trust by March 2027, and nine firms funded Bitcoin's post-quantum upgrade for January._

1. **Bitcoin Security Consortium formed to fund post-quantum signatures**
   BlackRock, Coinbase, Fidelity, Galaxy, Strategy, Anchorage, ARK, Block, and Blockstream will fund and review post-quantum proposals; Bitcoin Core developers committed to draft BIPs with code by January 31, 2027.
   Why it matters: ~1/3 of Bitcoin has exposed public keys; the upgrade now has named funders and a deadline.
   https://unchainedcrypto.com/blackrock-coinbase-and-seven-other-firms-back-bitcoin-developers-post-quantum-signature-plan/

2. **Chrome stops trusting P-256 CA certificates on March 15, 2027**
   Google will revoke all P-256 intermediates by March 15, 2027 and show a full-page interstitial for sites chaining to a P-256 CA; Mozilla follows. (Follow-up to our Dec 4 lead.) GTS is pausing ECDSA issuance meanwhile.
   Why it matters: Sites still chaining to a P-256 CA break in Chrome after the deadline unless reissued.
   https://blog.google/security/keeping-https-connections-safe-in-chrome/

3. **Anthropic bans Claude from cryptanalysis research**
   Anthropic updated its Usage Policy on Dec 8 to prohibit using Claude (Opus 5.5, Fable 5.2, Mythos 5.2) to develop methods to break widely used cryptography; safeguards affect <0.006% of Opus sessions.
   Why it matters: Anthropic found an elliptic-curve flaw in October and OpenAI reproduced one in November — AI capability is now driving crypto policy.
   https://claude.com/changelog/cyber-safeguards-cryptanalysis

4. **LLM-assisted attacks breach Apereo CAS; ~9,000 MFA seeds stolen**
   CrowdStrike observed three successive LLM-assisted compromises of Apereo CAS (Oct 4–9) via an unauthenticated Spring Expression Language injection; one victim lost ~9,000 TOTP seeds plus SAML and Kerberos keys.
   Why it matters: Stolen seeds forge authentication across every federated system; upgrade to 7.3.8.3+ — use of the material is unconfirmed.
   https://www.crowdstrike.com/en-us/blog/crowdstrike-observed-llm-assisted-campaign-against-apereo-cas/

5. **State Department payment system SHIFTS breached, offline ~2 weeks**
   SHIFTS, which pays housing, transport, schooling, and payroll for U.S. embassies, was breached and taken offline ~2 weeks before Dec 7; the flaw is patched with a payment workaround live, attacker and data accessed unknown.
   Why it matters: SHIFTS also processes interagency payments; account listings could expose personnel not publicly tied to State.
   https://therecord.media/state-department-confirms-cyberattack-on-diplomat-payment-system

*Also worth a glance:* MiniMax M4 — 2.74T-parameter open-weight MoE, 1M-token context, top open-weight scores on 27 of 30 benchmarks; weights not yet released. https://www.minimax.io/blog/m4