# Gravita loop settings (dot-sourced by loop.ps1)

# Model for each round. Empty string = Claude Code default.
$LoopModel        = "claude-opus-5-5"

# Max agent turns per round. Tune after reading the first logs:
# too low -> rounds get cut mid-task; too high -> runaway rounds.
$LoopMaxTurns     = 200

# Hard spend cap per round in USD (0 = no cap).
$LoopMaxBudgetUsd = 15

# Seconds to wait between rounds.
$LoopSleepSeconds = 20

# Stop after this many rounds (0 = unlimited, until loop/STOP appears).
$LoopMaxRounds    = 0

# Stop the loop after this many consecutive failed rounds (non-zero exit).
$LoopMaxConsecutiveFailures = 2

# Permission mode for headless rounds: auto | acceptEdits | bypassPermissions
# "auto" lets Claude Code's safety classifier approve routine actions.
$LoopPermissionMode = "auto"

# PATH for unattended runs (Task Scheduler does not inherit your terminal PATH).
$LoopExtraPath = @(
    "$env:APPDATA\npm",                 # claude CLI
    "C:\Program Files\Git\cmd",          # git
    "C:\Program Files\Git\bin"           # bash (used by loop/checks.sh)
)

# Temperature watchdog (loop.ps1): above LoopHotC (deg C) cap max CPU at LoopHotCpuPct until
# it cools to LoopCoolC. Polled every LoopTempPollSeconds while a round runs.
# 2026-12-10 (human): 95/85/5s was too slow - numba sims reached the ACPI critical trip
# (_TZ.THRM _CRT = 100 C, hard power-off) within seconds of 95 C. Now 85/75/1s.
$LoopHotC             = 85
$LoopCoolC            = 75
$LoopHotCpuPct        = 60
$LoopTempPollSeconds  = 1

# Numba threads for stage_sim (sim23/sim24), exported as NUMBA_NUM_THREADS to every round.
# 2026-12-10 (human): 8 -> 4 after two power-offs during 8-thread sim23 runs.
$LoopNumbaThreads     = 4
