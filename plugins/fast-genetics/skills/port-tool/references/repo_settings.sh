#!/usr/bin/env bash
# The settings every repository of the organisation has, made by one command. Run by an
# owner, on their own machine, once when a repository is created (and again whenever: it
# replaces what it made before). Needs `gh` logged in as an owner or admin, and `jq`.
#
#   repo_settings.sh fast-genetics/susie_fast                 # a tool: requires the check `test`
#   repo_settings.sh fast-genetics/fast_core 'ubuntu-24.04, Rust stable' 'ubuntu-24.04, Rust 1.89'
#   repo_settings.sh fast-genetics/skills --no-check          # a repository without CI
#
# What it sets:
#   * head branches are deleted when their pull request is merged;
#   * one ruleset named `main` on the default branch: no deletion, no force push, a pull
#     request before merging (no approval needed), and the named checks passing. Admins may
#     bypass it. The checks are not required for the push that creates the branch.
# Organisation-wide rulesets would do this for every repository at once, but GitHub enforces
# those only on a paid plan; rulesets of a public repository are free.
set -euo pipefail
repo=${1:?usage: repo_settings.sh OWNER/REPO [--no-check | CHECK ...]}
shift
if [ "${1:-}" = "--no-check" ]; then checks='[]'
elif [ $# -eq 0 ]; then checks='["test"]'
else checks=$(printf '%s\n' "$@" | jq -R . | jq -s .)
fi

body=$(jq -n --argjson checks "$checks" '
  {name: "main", target: "branch", enforcement: "active",
   bypass_actors: [{actor_id: 5, actor_type: "RepositoryRole", bypass_mode: "always"}],
   conditions: {ref_name: {include: ["~DEFAULT_BRANCH"], exclude: []}},
   rules: ([{type: "deletion"}, {type: "non_fast_forward"},
            {type: "pull_request", parameters: {
               required_approving_review_count: 0, dismiss_stale_reviews_on_push: false,
               require_code_owner_review: false, require_last_push_approval: false,
               required_review_thread_resolution: false}}]
           + (if ($checks | length) > 0 then
                [{type: "required_status_checks", parameters: {
                    strict_required_status_checks_policy: false, do_not_enforce_on_create: true,
                    required_status_checks: ($checks | map({context: .}))}}]
              else [] end))}')

gh api -X PATCH "repos/$repo" -F delete_branch_on_merge=true --silent
id=$(gh api "repos/$repo/rulesets" --jq '.[] | select(.name == "main") | .id' | head -1)
if [ -n "$id" ]; then
  echo "$body" | gh api -X PUT "repos/$repo/rulesets/$id" --input - --silent
else
  echo "$body" | gh api -X POST "repos/$repo/rulesets" --input - --silent
fi

echo "$repo: head branches deleted on merge; rules on the default branch:"
gh api "repos/$repo/rules/branches/$(gh api "repos/$repo" --jq .default_branch)" \
  --jq '.[] | "  " + .type + (if .type == "required_status_checks"
        then ": " + (.parameters.required_status_checks | map(.context) | join(" | ")) else "" end)'
other=$(gh api "repos/$repo/rulesets" --jq '[.[] | select(.name != "main") | .name] | join(", ")')
if [ -n "$other" ]; then echo "  other rulesets here, which this script leaves alone: $other"; fi
