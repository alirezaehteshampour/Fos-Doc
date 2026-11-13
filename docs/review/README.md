# Review the current FOS documentation

Cloud production-build review dated November 13, 2026. The screenshots show the documentation mounted under `/document`, current drand mechanics, recurring free positions, reserve accounting, and the PDF-only whitepaper presentation. They are implementation review captures, not a public hosted preview or proof of live deployment.

## Current artifacts

- [Current PDF](../../public/whitepaper.pdf)
- [Repository LaTeX source](../../whitepaper/whitepaper.tex)
- [Source and reproduction instructions](../../whitepaper/README.md)

The public whitepaper view displays and downloads only the current PDF. LaTeX is maintained in Git, with no public source download. GitHub access follows repository permissions. The 25-page PDF reproduces byte-for-byte from the committed LaTeX using the documented build metadata.

## Cloud validation

The production build, TypeScript, lint, documentation checks, reference-cycle reserve arithmetic, source integrity, and chat route/provider-mock checks pass. The production deployment check covers 34 documentation pages and five application pages, exact PDF/image assets, PDF content type/disposition, current search content, removed-source/history 404s, and research redirects.

Browser validation uses a local proxy that serves main-website HTML outside `/document`, to exercise the deployment boundary. It checks logos, scoped navigation, drand search navigation, current mechanics and economics, PDF-only controls and exact downloaded bytes, chat input/status handling and conversation context with a mock, mobile layouts, and browser errors. No external Gemini response is asserted by a mock.

Google Gemini 2.5 Flash requires `GEMINI_API_KEY` in the deployed documentation server. The key was absent in this cloud runtime, so a live model response was not tested. The main site's deployment, live application behavior, contract code, and operational balances are not verified by these documentation checks. All work was performed in the cloud.

## Captures

![Documentation homepage](homepage.png)

![Referral documentation](referral.png)

![Current whitepaper cover](whitepaper-cover.png)

![PDF-only whitepaper viewer](whitepaper.png)

![Current market research](market.png)

![drand cycle mechanics](mechanics.png)

![Reserve accounting](economics.png)

![Keeper operations](operations.png)

![Mobile homepage](mobile-homepage.png)

![Mobile whitepaper](mobile-whitepaper.png)

![Mobile mechanics](mobile-mechanics.png)

![Mobile economics](mobile-economics.png)
