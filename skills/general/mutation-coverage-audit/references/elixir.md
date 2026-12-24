# Elixir notes for mutation-coverage-audit

Read the skill first. These commands find leads in an Elixir and Phoenix project; run them from the repository root.

## Find the mutation tool

The common tools are Mutare and Muzak.

```sh
rg -n 'mutare|muzak|muex|mutation' mix.exs .github bin scripts
rg --files --hidden -g '*mutare*' -g '*muzak*' -g '*mutation*'
```
