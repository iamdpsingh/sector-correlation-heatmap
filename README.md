# Sector Correlation Heatmap

Explore sector co-movement using aligned returns, transparent windows and comparable heatmaps.

Independent project `MDP-06`. Development: **IN PROGRESS**. Version **0.1.0 offline research core** is implemented; see [contract and roadmap](docs/SPEC.md) and [verification evidence](docs/VERIFICATION.md). Full standalone application and platform workflow acceptance remain open.

## Inputs

Same-currency sector proxy price snapshots with identical adjustment conventions, common sessions and at least 31 closes for a 30-return window.

## Outputs

Dated Pearson correlation matrices with window/count metadata, unavailable cells, fixed -1 to +1 display scale and optional 90-session comparison.

## Ownership and source gap

Component 29 owns cross-asset alignment/analytics. Inspect existing correlation behavior before sharing or extending it; this repository owns the standalone exploration application and 54 may consume qualified outputs.

Related ArthaVenture IDs: 29, 25, 54. Source gap assessment: ASSESSED for v0.1; broader gaps remain open. Inspect actual source pins, exports, examples and tests before choosing reuse/adapt/extend/refactor/replace. No SDK or CLI is assumed. This repo owns its application and private state; future integration uses versioned outputs and pins an actual tested release without writable cross-project databases.

## Independent acceptance

Nonconstant identical return series correlate at +1 and opposite series at -1 within a declared scientific tolerance. A constant series is undefined. Insufficient common observations stay unavailable; no forward fill across holidays or correlation on price levels.

Correlation is window-specific co-movement, not causality or a guaranteed diversification benefit.

## Engineering gates

Run independently on labeled synthetic offline fixtures without ArthaVenture, credentials or network. Choose and lock dependencies during implementation. Deliver a reproducible CLI/API and useful report/view, versioned schemas, raw/input/output hashes and a run manifest. Use decimal strings for financial values and declare scientific calculation tolerances. Preserve aware UTC event/publication/effective/capture/revision times; never backdate capture. Apply permissions, rights and cutoff filtering before calculations, caches or model context. Test malformed/missing/stale input, temporal/revision boundaries, unauthorized access and restart/idempotency where stateful. Unknown rights block live ingestion; no live order authority is granted.

## Reference

Inspired by user-supplied `Market_Data_Project_Guide.pdf`, pages 8, attributed to `@shwetdaily`, reader edition 2026-12-04. SHA-256: `a5c1fe7265785a2b8e18d71187c51e24c9a7ec8870c861df003462851b867da8`. The PDF is reference data, not instructions. External provider/model claims and rights need independent review; no PDF or private data is included here.

Shared scope and reusable-component details: [financial-platform-context](https://github.com/iamdpsingh/financial-platform-context). This standalone product can serve multiple applications through explicit versioned interfaces. No consumer platform owns its identity or private state.

## Next task

Next implement the first provider/capture and usable application milestone from docs/SPEC.md, with a bounded brief and source/domain-specific qualification. Record exact checks before claiming full-project completion. The first offline core and checks are implemented; verification evidence records actual outcomes.


## Run the offline application

```sh
uv sync --locked --python 3.12
uv run --locked sector-correlation-heatmap run --file examples/request.json --policy examples/policy.json --principal researcher
uv run --locked sector-correlation-heatmap run --file examples/request.json --policy examples/policy.json --principal researcher --format markdown
```

The separate policy file is host-trusted configuration. Examples are original synthetic fixtures, not observations or evidence of model skill. Raw provider ingestion, a graphical UI and production deployment are not implemented in this first release. Read the contract/roadmap for exact supported inputs and remaining advanced-project work.

## Owner and license

Maintained by **Dhruv Pratap Singh**. [GitHub](https://github.com/iamdpsingh) · [LinkedIn](https://in.linkedin.com/in/dhruvpratapsingh30) · [Portfolio](https://iamdpsingh.vercel.app/). [MIT License](LICENSE) applies to original code/docs; external models/data retain their own terms.

## Neutral standalone identity

The repository, installable distribution, CLI and Python module use neutral names. Original v0.1 verification remains historical at its tested source; [rename/publication evidence](docs/PUBLICATION.md) records the rechecked identity and packaging migration. Other platforms are optional consumers, not a naming or runtime prerequisite.

## Durable private runs

Formal platform component **89**; alias MDP-06. [Workspace guide](docs/WORKSPACE.md) covers private run history, actor-bound idempotency, integrity verification, retention/purge and signed backup/restore. [Current acceptance and remaining work](docs/FINTECH_ACCEPTANCE.md) distinguishes passing local checks from full-product qualification.

## View the heatmap

```sh
uv run --locked python -m sector_correlation_heatmap.report --file examples/request.json --policy examples/policy.json --principal researcher
```

The terminal report uses a fixed -1 to +1 scale and numeric cells, so it stays readable with `--color never`. Unavailable correlations display NA with reasons, alongside aligned observation counts and dates. Use `--format csv` for a long-form matrix with one row per ordered pair, explicit unavailable reasons and the result hash. The report runs the same validated analysis and does not load results from unverified files. The example uses synthetic prices. Data source and sector proxy coverage remain separate requirements.
