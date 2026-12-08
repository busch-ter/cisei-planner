# CISEI Planning SDK 0.1.36+i18n.1

Development checkpoint of the multilingual Planning SDK
deployed in the CISEI JupyterHub DEV environment.

## Provenance

The package was reconstructed from the original
cisei-planning-sdk 0.1.36 wheel.

The multilingual variant adds Portuguese, English and
Spanish localization, including interactive network views,
metric reports, evaluation reports and link inspection.

The package source was verified against the deployed
0.1.36+i18n.1 wheel: all 14 Python files were identical.

Original package metadata is preserved in METADATA.original.

## Build

From this directory:

    python -m pip wheel --no-deps --no-build-isolation . -w dist

The build environment must provide setuptools and wheel.

SHA256SUMS records the checksum of the original deployed
multilingual wheel. Rebuilding the package does not
necessarily reproduce the same binary archive checksum.

## Compatibility

- Scenario SDK: 0.1.3.dev23
- Features SDK: 0.1.1
- Python: >=3.10

This variant is preserved independently from the newer
Planning SDK under network_service/client_sdk.

This is a development checkpoint, not a production release.
Remaining multilingual acceptance tests are pending.
