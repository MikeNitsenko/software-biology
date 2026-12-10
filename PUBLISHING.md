# Publishing

The repository is initialized. In Settings → Pages choose Deploy from a branch, main, /docs, Save. Check the Pages workflow and visit the published URL shown in Settings. Do not treat the expected URL as live until verified.

Enable Discussions if desired. Use Issues for trackable work and PRs for reviewed changes. Keep experimental protocols and reports in the repository; site pages link to them.

The expected project URL is https://mikenitsenko.github.io/software-biology/. See [GitHub Pages documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## Verifying the deployed site

The Pages deployment workflow proves build/deployment completion. The separate **Public Pages smoke** workflow checks the actual public URL on a GitHub-hosted Chromium runner. It waits for `build-info.json` to serve the triggering main SHA, crawls same-site links, checks the stylesheet and browser errors, and saves `report.json` plus desktop/mobile screenshots as a short-lived Actions artifact. The PR-triggered run checks the already deployed production site only, not the proposed changes. Manual runs from main check the current main revision. See the [Actions page](https://github.com/MikeNitsenko/software-biology/actions).

A passed smoke test is not a comprehensive visual, accessibility or functional audit. Add specific interaction assertions for new Playground experiences; review screenshots where available. If the revision marker cannot be read, the run must fail rather than certify stale content.

The **Playground preview** workflow builds the proposed Jekyll site and checks it on a loopback HTTP server in CI before merge. It is not a public preview or deployment. The shared P001 interaction checks run again in the revision-specific public smoke after merge. Both produce screenshots; a successful automated test does not imply manual visual or comprehensive accessibility review.
