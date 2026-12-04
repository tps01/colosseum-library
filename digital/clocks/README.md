# Digital clocks

Probe/SMA on clock output; REF for alignment scripts.

## Building blocks

| Script | Block |
| --- | --- |
| `test_frequency.py` | frequency → tolerance |
| `test_jitter_rms.py` | jitter → max ps |
| `test_alignment_skew.py` | REF-DUT skew → max ns |
| `test_allan_deviation.py` | Allan σ(τ) → max |

## Bench hookup and prerequisites

Install Equipment and Shared. For the frequency procedure, connect counter IN
to DUT CLK_OUT and use a compatible signal return. Power and enable the clock,
configure impedance, coupling and trigger, and establish any required
frequency reference.

Alignment skew, RMS jitter and Allan deviation are runnable scope-based
reference templates once you copy the helpers below and fill in the bench
settings. Qualify channel deskew for alignment, scope timebase, bandwidth and
noise for jitter, and a stable reference clock for Allan deviation.

## Reference setup

Follow the [copy-out instructions](../../docs/reference_tests.md). This topic uses [reference_common.py](../../reference_common.py), [digital/waveform_reference.py](../../digital/waveform_reference.py). Fill `SETTINGS` for the selected fixture.

| Procedure | Fixture |
| --- | --- |
| [alignment skew](test_alignment_skew.py) | Same scope acquisition on A and B, with calibrated deskew and matching edges. Limits apply to B minus A. |
| [jitter rms](test_jitter_rms.py) | Prepare a repetitive DUT clock and qualify scope timebase, bandwidth and noise. Metric is period jitter in seconds RMS. |
| [allan deviation](test_allan_deviation.py) | Scope DUT and stable reference at the same nominal frequency, with a qualified RF divider if needed. Tau limits are [seconds, sigma_y_max] pairs. |
