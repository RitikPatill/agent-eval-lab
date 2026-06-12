# Roadmap

## v0.2 — Multi-judge ensembling

Running a single judge call per trace introduces variance: a borderline answer might score 3 on one call and 4 on the next. Multi-judge ensembling mitigates this by running N independent judge calls (varying temperature, model, or both) and aggregating the results statistically.

- Run N judge calls per trace (configurable, default 3) and store each score row with a `judge_run` index
- Aggregate per-axis scores by mean; surface the standard deviation alongside the score in the dashboard
- Flag any task where the per-axis standard deviation exceeds a threshold (default 0.75) with an "uncertain" badge in the compare view, signalling that the score difference may not be meaningful

## v0.3 — OpenTelemetry export

AgentEval Lab captures rich trace data internally, but teams already have observability stacks (Jaeger, Zipkin, Grafana Tempo). OTEL export makes run traces visible in whatever backend the team already uses — without replacing AgentEval's own storage.

- Add `aelab/otel.py` shim that wraps the standard `opentelemetry-sdk` and maps `trace_events` rows to OTEL spans (agent step = span, tool call = child span with attributes for tool name and input/output)
- Add `--otel-endpoint <url>` flag to `aelab run` that enables export; when omitted, the shim is a no-op so existing workflows are unaffected
- Ship a `docker-compose.otel.yml` with a preconfigured Jaeger instance for local testing

## v0.4 — Langfuse sink

Teams using Langfuse for production observability want their evaluation scores alongside their production traces. A Langfuse sink posts completed runs and rubric scores to a self-hosted or cloud Langfuse instance so evaluations live next to the traces that triggered them.

- Add `--sink langfuse` flag to `aelab run`; reads `LANGFUSE_HOST`, `LANGFUSE_PUBLIC_KEY`, and `LANGFUSE_SECRET_KEY` from environment
- Map each `task_run` to a Langfuse `generation`, attach rubric scores as `scores`, and link to the parent `session` representing the full run
- Provide a `langfuse_sink.py` module with a clean `post_run(run_id)` function so teams can also trigger uploads after the fact from scripts
