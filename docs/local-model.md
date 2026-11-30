# Choose and run a local worker

Start with a model that fits your available memory with headroom for your editor, browser and operating system. Watch memory pressure and swap under real load. Download size is not total runtime memory. Avoid automatic cache deletion or disabling operating-system protections to make a model fit.

## Tested example: Apple Silicon, 16 GB

The source setup used LM Studio 0.4.29, MLX runtime 1.14.0, and `lmstudio-community/Qwen3.5-9B-MLX-4bit`. These are historical evaluation details, not required current versions. Install LM Studio from [the official site](https://lmstudio.ai/), open it once, and use its model browser to download the model. Review the publisher/model license before use. No model weights are bundled here.

Find the CLI, then inspect your actual downloaded model key:

```sh
export PATH="$HOME/.lmstudio/bin:$PATH"
lms ls
lms load qwen3.5-9b-mlx --context-length 8192 --parallel 1 --identifier local-coder --ttl 900 --yes
lms server start --bind 127.0.0.1 --port 1234
```

If that key differs, use the value from `lms ls` and set `LOCAL_CODER_MODEL` accordingly before using `--ensure`. Check `lms load --help` for the installed version's flags. The API alias defaults to `local-coder`; override it with `LOCAL_CODER_ALIAS`. Set `LMS_BIN` if the CLI is elsewhere.

`./local-code` calls `http://127.0.0.1:1234/v1/completions`, returns a proposal and logs measured tokens. It never edits files or runs tests. `--ensure` starts the server and loads an already-downloaded model; it does not download anything. The context is fixed at 8192, one concurrent request, with a 900-second idle unload.

## Model-specific framing

This helper is specific to Qwen's ChatML/direct-answer framing: it closes the optional reasoning segment before generation. In the source installation the artifact's reasoning toggle was ignored, so ordinary chat requests exhausted the budget thinking. This is an observed workaround, not a generic template for every model. Do not point this helper at a different model family without adapting and evaluating the prompt format. The weights and downloaded model metadata are left unchanged.

Use a compact task and explicit source files. A 22,000-character input limit is a guardrail, not a token-budget guarantee; multilingual text and large output budgets can still exceed context. Reduce the input if the runtime rejects it. Treat `finish_reason=length` as incomplete output.

## Evaluation before wider use

Start with a self-contained function and independent edge-case tests. Then try one real, low-impact patch. Record accepted, revised, rejected or failed. Include review time when deciding whether delegation helps. Retain the stronger guide for architecture, security, migrations, unfamiliar interfaces and final acceptance.

Stop the server with `lms server stop`; inspect loaded models with `lms ps` and use the installed CLI's unload command when needed. Do not unload another task's active model blindly.

See the [official load](https://lmstudio.ai/docs/cli/local-models/load) and [server](https://lmstudio.ai/docs/cli/serve/server-start) documentation for supported controls.
