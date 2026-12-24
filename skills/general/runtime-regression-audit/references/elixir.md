# Elixir notes for runtime-regression-audit

Evaluate in the verified local runtime (Tidewave `project_eval` when the project has it, otherwise IEx attached to the server). Verify `{File.cwd!(), System.get_env("PORT"), Mix.env(), System.schedulers_online()}` against the checkout. A tool list alone proves no connectivity. If unavailable, report the missing runtime evidence separately. Keep AST parsing out of the app VM.
