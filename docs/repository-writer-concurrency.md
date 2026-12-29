# GitHub main-writer serialization

All GitHub Actions workflows that commit or push repository data/assets to `main` use the same concurrency group:

`simulazionario-main-writer`

with `cancel-in-progress: false`.

This prevents independent collectors and artifact generators from running concurrent Git writers and racing on a non-fast-forward push. It covers the equity collector, YEAR_ZERO, daily market archive, BNP intraday archive, fake-move archive and TOP outcomes. The CONSOB/FINRA archive workflow must use the same group when its PR is integrated. Character zoom variants are uploaded as Actions review artifacts only; they do not push generated binaries to the branch or compete with data writers.

Do not give a new main-writing workflow a private group. Read-only tests and PR validation keep their own cancellable groups.

GitHub concurrency allows one running and one pending job per group; therefore workflows should retain their idempotent/no-change checks and retry a rejected push rather than force-pushing or resetting history. No writer may use `git push --force`, rewrite the ledger, or delete prior observations.
