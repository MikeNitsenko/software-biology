# E001 generation adapter

This single-turn OpenAI Responses API adapter prepares final Python submissions for the [isolated evaluator](HARNESS.md). It supports pilot and confirmatory manifests. Each allocation uses the same model, instructions and request settings with a fresh request. Only the files from that allocation are sent. The B and C documents use the same path and prompt treatment. The adapter supplies no tools and never runs candidate code or receives the evaluator suite. Treat conclusions as scoped to this one-request workflow.

## Freeze and estimate offline

Use a dated model snapshot supported by the Responses API and its input token count endpoint. Pin the snapshot in the manifest's model field, set agent to e001-openai-single-turn-v1 and record the adapter Git revision with the frozen manifest. The adapter verifies the model reported by the provider. The scheduler records seeds for allocation, and the Responses requests contain no model seed.

An example of the adapter configuration shape follows. The values are illustrative and carry no approval or pricing claim.

    {
      "max_input_tokens": 1200,
      "max_output_tokens": 1000,
      "input_rate": 2000000,
      "cached_input_rate": 1000000,
      "cache_write_surcharge": 0,
      "output_rate": 8000000
    }

Rates are integer microdollars per million tokens at the default service tier. Use the actual project rate card. Set the cache-write surcharge to zero where writes carry no separate charge. The configuration digest binds the settings, prompt instructions and request policy. Put that digest in the manifest, then calculate the complete allocation and the maximum reserved generation cost.

    python openai_pilot.py configuration-digest adapter.json
    python openai_pilot.py estimate pilot.json adapter.json

These two commands are offline and require no key. The estimate reserves the worst-case input, output and cache-write charges for every allocation. The per-trial token and cost caps must cover an entire reserved request. Inferred cost uses reported usage and the pinned rate card. The project invoice supplies final billing evidence.

## Generate only after approval

Use a trusted coordinator with an approved API project and separate evaluator runner. The maintainer must approve the exact manifest digest and maximum generation budget for the phase, and verify the disposable evaluator runner and its independent shutdown deadline. Keep private tasks, suites, credentials and results outside the public repository. The API receives task materials, so use approved synthetic inputs. The request disables response storage with store=false. Apply the project's approved provider retention settings independently.

On the approved coordinator, supply OPENAI_API_KEY through its secret configuration, then run:

    python openai_pilot.py generate pilot.json adapter.json \
      --output <new-private-generation-directory> \
      --approved-manifest-digest <digest> --approved-maximum-microusd <limit>

The worker sends the frozen prompt to the input token count endpoint before inference, then allows one Responses request with the approved output cap. Count and response calls share a per-trial wall deadline. Cached input counts toward total tokens. A timed-out, interrupted or unmetered inference can still be billed by the provider. The adapter halts the batch on that ambiguity and records usage as unknown. Reconcile provider records before authorizing recovery. The adapter performs no automatic retry.

Every allocated attempt has a terminal or pending entry in submissions.json, including allocations left unstarted after a stop. The adapter writes an unevaluable checkpoint before dispatch and replaces it with observed usage and the pinned artifact digest after a usable response. The companion generation-report.json records provider receipt IDs and deviations when available. Copy the private submissions file to the independent evaluator and use the existing evaluate command with the frozen manifest and suite. Keep the generation coordinator out of evaluator-only material.

The CI tests use fake provider responses. They check parity across A/B/C, accounting, artifact validation, phase-specific approval and early-stop behavior. Verify provider compatibility, charges and the runner under the separately authorized collection plan.

[Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create) · [Input token counts](https://developers.openai.com/api/reference/resources/responses/subresources/input_tokens/methods/count) · [OpenAI spending controller example](https://developers.openai.com/cookbook/articles/per_run_spending_controller_responses_api)
