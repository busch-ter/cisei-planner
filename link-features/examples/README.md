# Link-features notebooks

1. Download `/setup/prepare_notebooks.py` from the running service.
2. Run it with `--base-url http://localhost:8080 --directory ./features_examples`
   when Jupyter is in the same container. Use `http://features:8080` from another
   container on the Docker network.
3. Restart the kernel and open `notebooks/features_quickstart.ipynb`.

`Untitled.ipynb` provides notebook-based installation using that same script.
The LTE notebooks retain their original coordinates, heights, and workflows.
`links_fase_1-checkpoint.ipynb` reads local JSON links; `testes-checkpoint.ipynb`
reads local JSONL records. Both have illustrative data in `data/`; override
`CISEI_LINKS_FILE`, `CISEI_LINK_ID`, or `CISEI_RESULTS_FILE` for your real inputs.
The sample record format is a notebook convention, not an API schema.
The removed legacy `eval_link` helper was not available in the supplied module;
the migrated notebook retrieves raw features without inventing an LTE metric.

All notebooks use `cisei_features_sdk`, optional `JUPYTERHUB_USER`, and dedicated
sessions. Outputs are cleared for distribution. Historical checkpoint filenames
are retained so existing references still work. Old exported HTML and Python
checkpoint files remain local but are excluded from public distribution.

Repeat preparation preserves existing local files. Choose a new download folder
to obtain these refactored notebooks if older copies already exist.
