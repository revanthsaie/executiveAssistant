# Lessons

| Date | What happened | Root cause | How to avoid |
|---|---|---|---|
| 2026-11-26 | `conda create` failed: couldn't write `~/.conda/tos/...` | `~/.conda` was owned by root, likely from an earlier `sudo conda ...` | Never run conda with `sudo`. If it happens: `sudo chown -R $(whoami) ~/.conda` |
| 2026-11-29 | The work laptop blocked the unsigned `.exe`, so stack A can't be delivered there | Plan v1 took "unsigned `.exe` is OK" as a fact. The packaging was chosen before anyone asked what the laptop may run | Before choosing a stack, ask "may unsigned or self-written code run on the target machine?", then run a trivial build there. M0 did the second part, so it cost 3 days, not weeks |
