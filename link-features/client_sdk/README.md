# CISEI features SDK

Independent HTTP SDK for **link-features**, nickname **features**. No RF engine,
GDAL, or network SDK is imported. Install `cisei-features-sdk[notebook]` for Jupyter.

Import `FeaturesClient` from `cisei_features_sdk`; optional display adapter:
`FeaturesNotebook` from `cisei_features_sdk.notebook`.
Both accept a service base URL. The default inside Docker is `http://features:8080`.
Outside Docker supply the published address, such as `http://localhost:8080`.

## Sessions and optional user

Pass `user` to associate a client with a notebook account. This is a local label,
not account authentication; the current hub does not persist a separate account.
Each connection creates a random session ID, sent in the hub's legacy `user_id`
field. Two clients with the same user have independent workers. Save `session_id`
and `token` to attach to an existing registration without resetting it. Never
publish the token. `register()` explicitly creates a fresh registration; stop the
old worker first with `close_worker()` when replacing a live session.

Workers start on demand. Closing a worker stops its process but retains its
registration. Idle expiry or service restart can discard prepared link state;
select and prepare the link again. Automatic reconnect does not restore analysis.

## Link workflow

Select a link with `link(tx, rx, tx_ha=..., rx_ha=..., freq_mhz=...)`; coordinates
are `(latitude, longitude)`. This sets the link and prepares its profiles.
Then use `link_features()`, `link_profile()`, `link_area()` and DEM helpers.
Building inspection uses `bldg_prepare()`, `bldg_filter()`, `bldg_invasions()` and
the building profile/browser methods as required by the service workflow.
Changing the link replaces that session's analysis state.

Methods return `APIResult`; `.payload` exposes the service data, `.data` preserves
the parsed response, and `.response` preserves HTTP metadata. Failures raise
`FeaturesError`. The notebook adapter displays results and also returns them;
pass `display_result=False` to suppress display. HTTP 503 is surfaced for the
caller to retry, without an indefinite retry loop.

## Distribution

Build from the service root: `python -m pip wheel --no-deps --wheel-dir dist ./client_sdk`.
The hub serves `/sdk/simple/cisei-features-sdk/` and versioned wheels under `/dist`.
Install with `--extra-index-url http://features:8080/sdk/simple` so dependencies
remain available from the normal package index. For HTTP pip indexes, configure
the appropriate trusted host for your Docker environment.

## Prepare notebooks and examples

Run `python scripts/prepare_notebooks.py --base-url http://features:8080 --directory ./features_examples`
from the service checkout, or copy that standalone script to the Jupyter host.
It downloads only this SDK from the service package index, installs the wheel
with notebook extras using the normal dependency index, and downloads examples
in a fresh Python process. Restart existing notebook kernels after upgrading.

The SDK also exposes `download_examples(path, base_url=...)`. It creates no
planning workspace directories and never overwrites existing files. Choose a
dedicated folder inside a network workspace to keep both collections together.
Public examples endpoints: `/examples/manifest.json` and `/examples/<file>`.
The setup script itself is downloadable at `/setup/prepare_notebooks.py`.
