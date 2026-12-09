# Shared settings for the Mewije branch-protection hooks.
# OWNER'S RULE: nothing goes straight to "production".
# All work is committed on "Development"; production is only ever
# updated by merging Development into it (later: a GitHub Pull Request).
PROD_BRANCH="production"
DEV_BRANCH="Development"
current_branch() { git symbolic-ref --short -q HEAD; }
