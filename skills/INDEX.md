# Studio Skills Catalog

Catalog of **307 skills** on `main`, grouped by folder. Each row gives the skill name, a one-line description, the responsible member, and its repository-relative folder and source file. Descriptions summarize the checked-in skill instructions or module docstrings; listing a skill does not assert that its tests were run or its dependencies are installed.

Scope: all seven folders under `skills/`, scanned recursively. `BATCHES.md`, `ROUND1.md`, README files, license notices and `.gitkeep` are documentation/support files, not separate skills. Vazir’s six routed modules are counted individually; its router and three example scripts are listed separately below without inflating the skill count.

## Counts

| Folder | Skills |
|---|---:|
| `skills/bijli/` | 48 |
| `skills/kohinoor/` | 48 |
| `skills/parwaaz/` | 48 |
| `skills/shaheen/` | 61 |
| `skills/sitara/` | 51 |
| `skills/toofan/` | 45 |
| `skills/vazir/` | 6 |
| **Total** | **307** |

## Bijli

| Skill | One-line description | Member | Folder path | Source |
|---|---|---|---|---|
| `audio_probe` | Report PCM WAV duration, codec, sample rate and channels. | Bijli | `skills/bijli/` | [source](bijli/audio_probe.py) |
| `autocorrelation_lags` | Compute raw finite mono autocorrelation for lags zero through max_lag. | Bijli | `skills/bijli/` | [source](bijli/autocorrelation_lags.py) |
| `beat_grid` | Map a constant-tempo musical grid to sample-accurate edit markers. | Bijli | `skills/bijli/` | [source](bijli/beat_grid.py) |
| `channel_router` | Reorder, duplicate or insert silent channels in interleaved PCM JSON frames. | Bijli | `skills/bijli/` | [source](bijli/channel_router.py) |
| `convolution_reverb` | Apply full finite convolution to mono audio with an explicit impulse response. **Convolution preference:** use [convolution_reverb](bijli/convolution_reverb.py) for mono audio: finite integer/float samples, up to 2,048 entries per array and a full wet-only tail without normalization. Use [linear_convolution](parwaaz/linear_convolution.py) for exact integer vectors (1–64 entries each, absolute values at most 10**9); these input contracts are not interchangeable. | Bijli | `skills/bijli/` | [source](bijli/convolution_reverb.py) |
| `crest_factor` | Peak-to-RMS amplitude ratio; silence returns null. | Bijli | `skills/bijli/` | [source](bijli/crest_factor.py) |
| `cue_sheet_parser` | Parse a restricted single-file AUDIO CD cue sheet into track offsets. | Bijli | `skills/bijli/` | [source](bijli/cue_sheet_parser.py) |
| `cumulative_energy` | Running sum of squared mono samples. | Bijli | `skills/bijli/` | [source](bijli/cumulative_energy.py) |
| `dc_offset_remove` | Remove constant DC bias from normalized PCM sample arrays, without peak normalization. | Bijli | `skills/bijli/` | [source](bijli/dc_offset_remove.py) |
| `dct_audio_transform` | Compute an orthonormal type-II discrete cosine transform of a mono block. | Bijli | `skills/bijli/` | [source](bijli/dct_audio_transform.py) |
| `energy_centroid` | Energy-weighted sample position; silence returns null. | Bijli | `skills/bijli/` | [source](bijli/energy_centroid.py) |
| `equal_power_pan` | Pan mono samples into stereo with equal-power gains. | Bijli | `skills/bijli/` | [source](bijli/equal_power_pan.py) |
| `goertzel_tone_power` | Measure unnormalized squared DFT magnitude at one requested audio frequency. | Bijli | `skills/bijli/` | [source](bijli/goertzel_tone_power.py) |
| `haar_wavelet` | Compute one orthonormal Haar analysis level of paired audio samples. | Bijli | `skills/bijli/` | [source](bijli/haar_wavelet.py) |
| `hadamard_audio_transform` | Compute an orthonormal Walsh-Hadamard transform of a short audio block. | Bijli | `skills/bijli/` | [source](bijli/hadamard_audio_transform.py) |
| `hann_window` | Apply a symmetric Hann taper to an audio block. | Bijli | `skills/bijli/` | [source](bijli/hann_window.py) |
| `linear_resample` | Interpolate mono samples at an explicit positive rate ratio. | Bijli | `skills/bijli/` | [source](bijli/linear_resample.py) |
| `loudness_report` | Report sample peak and possible clipping at the PCM rails (not LUFS or true peak). | Bijli | `skills/bijli/` | [source](bijli/loudness_report.py) |
| `median_despike` | Remove short audio impulses with an odd-width centered median filter. | Bijli | `skills/bijli/` | [source](bijli/median_despike.py) |
| `mid_side_codec` | Encode stereo L/R to mid/side, or decode mid/side back to stereo. | Bijli | `skills/bijli/` | [source](bijli/mid_side_codec.py) |
| `moving_average` | Apply a causal trailing-window boxcar smoother to mono samples. | Bijli | `skills/bijli/` | [source](bijli/moving_average.py) |
| `mu_law_compand` | Apply continuous mu-law amplitude compression to normalized mono audio. | Bijli | `skills/bijli/` | [source](bijli/mu_law_compand.py) |
| `pcm_quantizer` | Quantize normalized samples into signed PCM integers with clipping accounting. | Bijli | `skills/bijli/` | [source](bijli/pcm_quantizer.py) |
| `peak_decay_envelope` | Track instantaneous-attack peaks with multiplicative per-sample decay. Required decay: finite number 0..1. Starts at zero; no tail. Not RMS/LUFS or a compressor. | Bijli | `skills/bijli/` | [source](bijli/peak_decay_envelope.py) |
| `polarity_invert` | Invert mono polarity without changing sample order. | Bijli | `skills/bijli/` | [source](bijli/polarity_invert.py) |
| `pre_emphasis` | Apply first-order FIR pre-emphasis y[n]=x[n]-coefficient*x[n-1]. | Bijli | `skills/bijli/` | [source](bijli/pre_emphasis.py) |
| `rail_run_report` | Half-open spans of consecutive full-scale or over-range samples. | Bijli | `skills/bijli/` | [source](bijli/rail_run_report.py) |
| `ring_modulate` | Multiply input audio by a sinusoidal carrier for ring modulation. | Bijli | `skills/bijli/` | [source](bijli/ring_modulate.py) |
| `sample_crossfade` | Blend equal-length mono arrays with a linear fade. | Bijli | `skills/bijli/` | [source](bijli/sample_crossfade.py) |
| `sample_difference` | First differences between adjacent samples, with no boundary padding. | Bijli | `skills/bijli/` | [source](bijli/sample_difference.py) |
| `sample_reverse` | Reverse mono sample order for an offline reverse edit. | Bijli | `skills/bijli/` | [source](bijli/sample_reverse.py) |
| `schroeder_allpass` | Process mono audio through a feedback Schroeder all-pass delay section. | Bijli | `skills/bijli/` | [source](bijli/schroeder_allpass.py) |
| `sign_occupancy` | Counts of negative, zero and positive samples, not transitions. | Bijli | `skills/bijli/` | [source](bijli/sign_occupancy.py) |
| `silence_cutter` | Offline silence removal for signed 16-bit PCM WAV; no API, no dependencies. | Bijli | `skills/bijli/` | [source](bijli/silence_cutter.py) |
| `single_tap_echo` | Add one delayed dry-signal copy, retaining the full tail. | Bijli | `skills/bijli/` | [source](bijli/single_tap_echo.py) |
| `slew_limiter` | Limit consecutive output changes; first sample passes unchanged. Required max_step: finite positive number <=1000000. Not a peak ceiling or compressor. | Bijli | `skills/bijli/` | [source](bijli/slew_limiter.py) |
| `speech_cepstral_lifter` | Apply sinusoidal liftering to precomputed speech cepstral feature rows. | Bijli | `skills/bijli/` | [source](bijli/speech_cepstral_lifter.py) |
| `speech_delta_features` | Compute regression delta speech features using replicated edge frames. | Bijli | `skills/bijli/` | [source](bijli/speech_delta_features.py) |
| `speech_frames` | Split mono audio into zero-padded overlapping rectangular speech frames. | Bijli | `skills/bijli/` | [source](bijli/speech_frames.py) |
| `speech_mel_filterbank` | Build triangular Mel-spaced weights for an existing real-FFT power spectrum. | Bijli | `skills/bijli/` | [source](bijli/speech_mel_filterbank.py) |
| `speech_mel_scale` | Convert speech feature frequency coordinates between Hertz and HTK Mel units. | Bijli | `skills/bijli/` | [source](bijli/speech_mel_scale.py) |
| `speech_overlap_add` | Reconstruct rectangular speech frames by overlap-add and coverage normalization. | Bijli | `skills/bijli/` | [source](bijli/speech_overlap_add.py) |
| `srt_validator` | Flag invalid SRT timestamps, out-of-order cues and overlaps. | Bijli | `skills/bijli/` | [source](bijli/srt_validator.py) |
| `static_compressor` | Apply an instantaneous hard-knee amplitude-domain compressor. | Bijli | `skills/bijli/` | [source](bijli/static_compressor.py) |
| `tanh_waveshaper` | Apply a bounded monotonic tanh soft saturation curve. | Bijli | `skills/bijli/` | [source](bijli/tanh_waveshaper.py) |
| `transcript_srt` | Convert timestamped speech segments (JSON) to validated SRT, fully offline. | Bijli | `skills/bijli/` | [source](bijli/transcript_srt.py) |
| `wav_tools` | Offline PCM WAV inspection and frame-accurate trim (standard library only). **WAV trim preference:** use [wav_tools](bijli/wav_tools.py) for standalone PCM inspection and explicit frame-accurate start/end trimming, without loading the voice workflow. Use [vazir_voice](vazir/voice/vazir_voice.py) when trimming belongs with its suno/normalize/voice commands and bounded WAV reader (64 MiB, up to 8 channels). Both support integer PCM widths of 8/16/24/32 bits and refuse existing outputs; silence_cutter is threshold-based removal, not this explicit-range trim. | Bijli | `skills/bijli/` | [source](bijli/wav_tools.py) |
| `zero_crossing_rate` | Measure sign transitions while ignoring exact-zero samples. | Bijli | `skills/bijli/` | [source](bijli/zero_crossing_rate.py) |

## Kohinoor

| Skill | One-line description | Member | Folder path | Source |
|---|---|---|---|---|
| `adjacent_runs` | Summarize consecutive identical string labels as start/count runs without losing sequence position. This is not global deduplication or semantic similarity. **Run-length preference:** use [adjacent_runs](kohinoor/adjacent_runs.py) for organization/history work because each run retains label, start index and count. Use [run_length](parwaaz/run_length.py) for compact [value, count] pairs with an explicit 10,000-string input cap. Neither performs global deduplication or compression. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/adjacent_runs.py) |
| `alias_resolve` | Resolve an explicit alias chain to a canonical label; reject ambiguous maps and cycles. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/alias_resolve.py) |
| `ansi_note_clean` | Remove recognized ANSI terminal escape sequences from supplied log notes. **ANSI cleanup preference:** use [ansi_note_clean](kohinoor/ansi_note_clean.py) for agent JSON log-note workflows: validated string input capped at 200,000 characters and JSON output. Use [strip_ansi](shaheen/strip_ansi.py) for an imported function preserving str/bytes/bytearray types. Both preserve incomplete escapes; neither is a sanitizer. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/ansi_note_clean.py) |
| `boundary_trim` | Trim explicit placeholder labels only from note-stream boundaries. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/boundary_trim.py) |
| `capacity_batches` | Group an ordered supplied inventory into consecutive capacity-bounded batches using explicit integer weights. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/capacity_batches.py) |
| `checklist_audit` | Audit explicit Markdown checkboxes, retaining line numbers and flagging blank checkbox labels. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/checklist_audit.py) |
| `common_fields` | Find field names present in every supplied record. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/common_fields.py) |
| `context_windows` | Create overlapping context windows over supplied ordered memory records. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/context_windows.py) |
| `csv_records` | Import a supplied CSV text inventory into exact-header JSON records without touching files. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/csv_records.py) |
| `decision_register` | Number explicit decision and rationale pairs. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/decision_register.py) |
| `dependency_layers` | Layer explicit prerequisites without executing tasks. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/dependency_layers.py) |
| `field_coverage` | Count supplied non-null fields across records. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/field_coverage.py) |
| `field_rename` | Apply an explicit simultaneous top-level field rename map to one record. Refuse output key collisions; no aliases or nested migration. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/field_rename.py) |
| `handoff_digest` | Arrange supplied handoff entries by explicit status without rewriting claims. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/handoff_digest.py) |
| `hierarchy_paths` | Expand explicit single-parent records into root-to-node ID paths. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/hierarchy_paths.py) |
| `interval_coalesce` | Merge overlapping closed integer ranges in a supplied archival index. **Interval merge preference:** use [interval_coalesce](kohinoor/interval_coalesce.py) for JSON archival ranges: explicit integer-pair validation, boolean rejection and nonmutating list output. Use [interval_merge](parwaaz/interval_merge.py) for the lightweight imported merge function returning tuples. Both merge overlapping closed intervals, not merely adjacent disjoint ranges. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/interval_coalesce.py) |
| `inventory_counts` | Count occurrences of exact item labels. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/inventory_counts.py) |
| `json_pointer_read` | Read an exact RFC 6901 JSON Pointer from a supplied document. **JSON pointer preference:** use [json_pointer_read](kohinoor/json_pointer_read.py) when the selected JSON value is wanted directly; it validates escapes and canonical array indices. Use [json_pointer](toofan/json_pointer.py) when a {value: ...} output envelope is required. Both support the empty root pointer; neither performs fuzzy lookup. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/json_pointer_read.py) |
| `label_slug_plan` | Propose ASCII labels and report collisions without renaming. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/label_slug_plan.py) |
| `literal_note_replace` | Apply simultaneous literal label substitutions to supplied note text. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/literal_note_replace.py) |
| `markdown_sections` | Build a line-addressed ATX heading outline from supplied Markdown, ignoring fenced blocks. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/markdown_sections.py) |
| `matrix_transpose` | Transpose an explicit rectangular JSON table for alternate organization views. Reject ragged rows; no header inference. **Transpose preference:** use [Kohinoor matrix_transpose](kohinoor/matrix_transpose.py) for general JSON tables: preserves mixed cell values, handles empty tables and rejects ragged rows. Use [Parwaaz matrix_transpose](parwaaz/matrix_transpose.py) for its nonempty integer-matrix contract. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/matrix_transpose.py) |
| `memory_capture` | Propose memory from structured candidate notes without mutating existing records. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/memory_capture.py) |
| `memory_recall` | Recall records by exact case-insensitive key and retain provenance. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/memory_recall.py) |
| `milestone_offsets` | Compute signed day offsets from the first supplied ISO date. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/milestone_offsets.py) |
| `namespace_outline` | Group explicit names by the prefix before their last dot. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/namespace_outline.py) |
| `nested_note_flatten` | Flatten nested list containers in an explicit note bundle. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/nested_note_flatten.py) |
| `note_reflow` | Reflow a supplied plain-text note into bounded-width lines for display. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/note_reflow.py) |
| `notes_dedupe` | Group identical notes and flag similar same-deadline notes for review. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/notes_dedupe.py) |
| `project_index` | Index supplied source paths and cross-reference open tasks without reading files. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/project_index.py) |
| `queue_interleave` | Interleave supplied queues fairly in deterministic round-robin order. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/queue_interleave.py) |
| `record_diff` | Compare two supplied JSON record snapshots without applying a patch. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/record_diff.py) |
| `record_join` | Left-join two explicit record inventories by an exact string key, preserving both records. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/record_join.py) |
| `record_pages` | Split a supplied ordered record list into bounded pages, retaining order. No sorting, persistence or inferred cursor. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/record_pages.py) |
| `record_partition` | Split supplied records by an explicit positional boolean mask, retaining source indices. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/record_partition.py) |
| `record_projection` | Project explicit fields into minimal record views; distinguish absent from null. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/record_projection.py) |
| `record_sort` | Stable sort records by one explicit string field for an organized view. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/record_sort.py) |
| `record_unpivot` | Convert selected wide record fields into explicit long-form observations. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/record_unpivot.py) |
| `reference_integrity` | Audit explicit links against an ID inventory. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/reference_integrity.py) |
| `retention_plan` | Classify explicit record expiry dates into a non-destructive retention review plan. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/retention_plan.py) |
| `section_budget` | Compare counted words per supplied section against explicit limits. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/section_budget.py) |
| `separator_groups` | Split a supplied note stream at explicit separator labels. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/separator_groups.py) |
| `sequence_gaps` | Report absent integer ranges within explicit inclusive bounds. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/sequence_gaps.py) |
| `tag_rollup` | Aggregate explicit record tags into an inverted label index; do not infer tags from prose. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/tag_rollup.py) |
| `task_extract` | Extract commitments explicitly marked COMMIT:; do not infer from prose. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/task_extract.py) |
| `text_spans` | Locate all exact literal evidence spans in supplied source text. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/text_spans.py) |
| `transition_audit` | Audit explicit status histories against supplied allowed directed transitions. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/transition_audit.py) |
| `vocabulary_audit` | Flag explicit labels outside a controlled vocabulary. | Kohinoor | `skills/kohinoor/` | [source](kohinoor/vocabulary_audit.py) |

## Parwaaz

| Skill | One-line description | Member | Folder path | Source |
|---|---|---|---|---|
| `balanced_brackets` | Validate nested (), [] and {} while ignoring other characters (not code syntax). | Parwaaz | `skills/parwaaz/` | [source](parwaaz/balanced_brackets.py) |
| `business_days` | count_days("2026-12-28", "2027-01-02") returns weekdays in the half-open ISO date range. Invalid dates or reverse ranges raise ValueError. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/business_days.py) |
| `cartesian_rows` | Expand option axes into ordered combinations; cap output at 10000 rows. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/cartesian_rows.py) |
| `coin_change` | Find a minimum-count exact change plan with unlimited positive integer coins. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/coin_change.py) |
| `contingency_counts` | Build a two-way categorical frequency table with row and column totals. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/contingency_counts.py) |
| `edit_distance` | Compute unit-cost Levenshtein distance between two literal strings (Unicode code points, not graphemes). **Levenshtein preference:** use [edit_distance](parwaaz/edit_distance.py) for bounded agent inputs: JSON a/b strings, each limited to 500 code points. Use [levenshtein_distance](shaheen/levenshtein_distance.py) for its direct two-string library/CLI interface. Both measure unit-cost code-point edits, not grapheme or semantic similarity. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/edit_distance.py) |
| `fifo_queue` | Simulate a single-server first-in-first-out queue; equal arrivals retain input order. Return per-job start, finish and wait. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/fifo_queue.py) |
| `finite_differences` | Build successive forward-difference rows for a finite integer sequence; no extrapolation. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/finite_differences.py) |
| `first_unique_index` | Return the first nonrepeating code point index, or null. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/first_unique_index.py) |
| `grid_paths` | Count right/down lattice paths avoiding blocked cells. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/grid_paths.py) |
| `histogram_bins` | Count finite measurements into explicit numeric bins without estimating edges. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/histogram_bins.py) |
| `increasing_subsequence` | Return the indices of one longest strictly increasing subsequence. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/increasing_subsequence.py) |
| `integer_partitions` | Count unordered positive-integer partitions, not coin-change minimums. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/integer_partitions.py) |
| `interval_merge` | merge([(1, 3), (2, 4)]) returns sorted merged closed intervals. Reversed endpoints and incomplete pairs raise ValueError. **Interval merge preference:** use [interval_coalesce](kohinoor/interval_coalesce.py) for JSON archival ranges: explicit integer-pair validation, boolean rejection and nonmutating list output. Use [interval_merge](parwaaz/interval_merge.py) for the lightweight imported merge function returning tuples. Both merge overlapping closed intervals, not merely adjacent disjoint ranges. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/interval_merge.py) |
| `inversion_count` | Count out-of-order index pairs (strict greater-than; equal values are not inversions). | Parwaaz | `skills/parwaaz/` | [source](parwaaz/inversion_count.py) |
| `isotonic_fit` | Fit a nondecreasing sequence by exact unweighted least squares using pooled adjacent violators. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/isotonic_fit.py) |
| `josephus_order` | Return circular counting-out elimination order for labels 0..n-1; count starts at label zero. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/josephus_order.py) |
| `largest_remainder` | Allocate integer seats proportionally; stable input-order ties. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/largest_remainder.py) |
| `linear_convolution` | Compute full discrete linear convolution of two integer vectors. **Convolution preference:** use [convolution_reverb](bijli/convolution_reverb.py) for mono audio: finite integer/float samples, up to 2,048 entries per array and a full wet-only tail without normalization. Use [linear_convolution](parwaaz/linear_convolution.py) for exact integer vectors (1–64 entries each, absolute values at most 10**9); these input contracts are not interchangeable. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/linear_convolution.py) |
| `longest_unique_window` | Return the earliest longest substring with no repeated code points. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/longest_unique_window.py) |
| `majority_vote` | Find the integer occurring more than half the time, or null. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/majority_vote.py) |
| `matrix_multiply` | Multiply compatible nonempty rectangular integer matrices. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/matrix_multiply.py) |
| `matrix_transpose` | Swap rows and columns of a nonempty rectangular integer matrix. **Transpose preference:** use [Kohinoor matrix_transpose](kohinoor/matrix_transpose.py) for general JSON tables: preserves mixed cell values, handles empty tables and rejects ragged rows. Use [Parwaaz matrix_transpose](parwaaz/matrix_transpose.py) for its nonempty integer-matrix contract. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/matrix_transpose.py) |
| `max_subarray` | Find the maximum-sum nonempty contiguous integer slice; ties use earliest start then earliest end. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/max_subarray.py) |
| `minimal_rotation` | Return the lexicographically smallest cyclic rotation. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/minimal_rotation.py) |
| `missing_ranges` | Return inclusive missing integer ranges between the smallest and largest observed values. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/missing_ranges.py) |
| `next_warmer` | Return the distance to the next strictly larger value at each position, or zero. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/next_warmer.py) |
| `nth_combination` | Select a lexicographic combination by zero-based position, without enumeration. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/nth_combination.py) |
| `odd_occurrences` | Return sorted distinct integers whose counts are odd. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/odd_occurrences.py) |
| `palindrome_radii` | Return odd palindrome radii including the center, one per index. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/palindrome_radii.py) |
| `pareto_frontier` | Return nondominated row indices, minimizing every objective; retain equal rows. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/pareto_frontier.py) |
| `permutation_cycles` | Decompose an explicit zero-based permutation into canonical disjoint cycles, including fixed points. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/permutation_cycles.py) |
| `piecewise_linear` | Interpolate a scalar exactly between tabulated rational knots; no extrapolation. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/piecewise_linear.py) |
| `polynomial_derivative` | Differentiate descending integer coefficients; constants return [0]. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/polynomial_derivative.py) |
| `polynomial_eval` | Evaluate descending integer coefficients at an integer point. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/polynomial_eval.py) |
| `prefix_totals` | Return a leading zero followed by cumulative signed totals. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/prefix_totals.py) |
| `relation_properties` | Check reflexive, symmetric, antisymmetric and transitive finite relations. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/relation_properties.py) |
| `round_robin` | Create a single round-robin tournament; odd counts receive one bye each. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/round_robin.py) |
| `run_length` | Group adjacent equal strings into ordered [value, count] runs (not compression). **Run-length preference:** use [adjacent_runs](kohinoor/adjacent_runs.py) for organization/history work because each run retains label, start index and count. Use [run_length](parwaaz/run_length.py) for compact [value, count] pairs with an explicit 10,000-string input cap. Neither performs global deduplication or compression. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/run_length.py) |
| `seeded_pick` | pick(["a", "b"], 5) returns one item reproducibly for a fixed ordered sequence and integer seed. Empty input returns None; invalid seed raises ValueError. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/seeded_pick.py) |
| `spiral_order` | Traverse a rectangular integer matrix clockwise from its top-left corner without mutating input. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/spiral_order.py) |
| `stable_matching` | Find proposer-optimal stable one-to-one matching with complete strict preference lists (Gale-Shapley). | Parwaaz | `skills/parwaaz/` | [source](parwaaz/stable_matching.py) |
| `stats_basics` | summarize([1, 2, 2]) returns a dict of mean, median and all modes. Empty input returns None for mean and median and [] for modes. Non-finite values raise ValueError. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/stats_basics.py) |
| `topological_order` | order({"build": ["test"], "test": []}) returns prerequisites first. Missing nodes and cycles raise ValueError. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/topological_order.py) |
| `turning_points` | Return indices of strict local peaks or valleys; endpoints and ties are excluded. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/turning_points.py) |
| `units_convert` | convert(1, "km", "m") returns 1000. Unknown units or dimensions raise ValueError. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/units_convert.py) |
| `weighted_score` | Compute exact rational weighted scores, not statistical summaries. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/weighted_score.py) |
| `z_prefix_lengths` | Return the length of the matching prefix at each offset; offset zero is zero. | Parwaaz | `skills/parwaaz/` | [source](parwaaz/z_prefix_lengths.py) |

## Shaheen

| Skill | One-line description | Member | Folder path | Source |
|---|---|---|---|---|
| `a10n` | Build numeronym abbreviations such as internationalization -> i18n; not transliteration. | Shaheen | `skills/shaheen/` | [source](shaheen/a10n.py) |
| `acceptance_cases` | Turn each ledger row into a check with input, expected result, and pass condition. | Shaheen | `skills/shaheen/` | [source](shaheen/acceptance_cases.md) |
| `accessible_link_labels` | Review supplied Markdown link labels for understandable purpose outside surrounding prose. | Shaheen | `skills/shaheen/` | [source](shaheen/accessible_link_labels.md) |
| `affix_boundary_probe` | Separate a word into plausible productive morphemes only when the supplied language and context support them. | Shaheen | `skills/shaheen/` | [source](shaheen/affix_boundary_probe.md) |
| `assumption_register` | Record each open decision, the possible assumption, impact if wrong, and reversibility. | Shaheen | `skills/shaheen/` | [source](shaheen/assumption_register.md) |
| `brief_rescue` | Recover the latest task brief while preserving active constraints, corrections, unknowns and cancelled scope. | Shaheen | `skills/shaheen/` | [source](shaheen/brief_rescue.md) |
| `camel_to_snake` | Convert mixed-case identifiers to snake case. | Shaheen | `skills/shaheen/` | [source](shaheen/camel_to_snake.py) |
| `collocation_fit_check` | Review word combinations for conventional usage in the specified language and variety, separating comprehensible wording from idiomatic preference. | Shaheen | `skills/shaheen/` | [source](shaheen/collocation_fit_check.md) |
| `comparative_baseline_check` | Record the metric, reference group, units, and comparison window before restating a comparative claim. **Comparative review preference:** use [comparative_basis_probe](shaheen/comparative_basis_probe.md) for general comparative/superlative review: checks comparison class, dimension, reference, period and units, returning Claim/Stated basis/Missing basis/Safe revision with placeholders. Use [comparative_baseline_check](shaheen/comparative_baseline_check.md) for focused metric/denominator checks, especially percentage points versus relative percent. Neither verifies external facts. | Shaheen | `skills/shaheen/` | [source](shaheen/comparative_baseline_check.md) |
| `comparative_basis_probe` | Inspect comparative and superlative prose for the comparison class, measured dimension, reference point, time period and like-for-like units. **Comparative review preference:** use [comparative_basis_probe](shaheen/comparative_basis_probe.md) for general comparative/superlative review: checks comparison class, dimension, reference, period and units, returning Claim/Stated basis/Missing basis/Safe revision with placeholders. Use [comparative_baseline_check](shaheen/comparative_baseline_check.md) for focused metric/denominator checks, especially percentage points versus relative percent. Neither verifies external facts. | Shaheen | `skills/shaheen/` | [source](shaheen/comparative_basis_probe.md) |
| `conditional_direction_check` | Rewrite conditions as arrows without reversing them. | Shaheen | `skills/shaheen/` | [source](shaheen/conditional_direction_check.md) |
| `connective_relation_check` | Check that rewrites preserve stated causal, contrastive, concessive and sequential discourse relations. | Shaheen | `skills/shaheen/` | [source](shaheen/connective_relation_check.md) |
| `constraint_ledger` | Split active requirements into an evidence ledger while preserving units, bounds, dates and scope. | Shaheen | `skills/shaheen/` | [source](shaheen/constraint_ledger.md) |
| `countability_repair` | Repair count/mass noun constructions in the requested English variety using the surrounding sense. | Shaheen | `skills/shaheen/` | [source](shaheen/countability_repair.md) |
| `dasherize` | Replace literal underscores with hyphens, preserving all other text; not URL slug generation. | Shaheen | `skills/shaheen/` | [source](shaheen/dasherize.py) |
| `deictic_anchor_check` | Resolve context-dependent words only against an explicitly supplied speaker, place, document version and utterance time. | Shaheen | `skills/shaheen/` | [source](shaheen/deictic_anchor_check.md) |
| `ellipsis_recovery` | Recover omitted words only from text-supported antecedents; preserve competing readings. | Shaheen | `skills/shaheen/` | [source](shaheen/ellipsis_recovery.md) |
| `ellipsize` | Bound preview text length with an ellipsis; not summarization. | Shaheen | `skills/shaheen/` | [source](shaheen/ellipsize.py) |
| `evidence_matrix` | For every option and active requirement, record met, not met, or unverified. | Shaheen | `skills/shaheen/` | [source](shaheen/evidence_matrix.md) |
| `exception_binding` | Attach every exception to the exact rule and population it modifies. | Shaheen | `skills/shaheen/` | [source](shaheen/exception_binding.md) |
| `find_hashtags` | Extract Unicode hashtag words, excluding URL anchors; not social metadata generation. | Shaheen | `skills/shaheen/` | [source](shaheen/find_hashtags.py) |
| `focus_particle_scope` | Inspect only, even and also and identify their possible focus associates. | Shaheen | `skills/shaheen/` | [source](shaheen/focus_particle_scope.md) |
| `glossary_lock` | Given a text and an approved glossary, normalize only glossary-covered terms. | Shaheen | `skills/shaheen/` | [source](shaheen/glossary_lock.md) |
| `hamming_distance` | Count positional character mismatches plus unmatched trailing characters; not edit alignment. | Shaheen | `skills/shaheen/` | [source](shaheen/hamming_distance.py) |
| `heading_hierarchy_repair` | Audit Markdown heading levels for logical nesting while preserving exact heading text, order, body text, links and code fences. | Shaheen | `skills/shaheen/` | [source](shaheen/heading_hierarchy_repair.md) |
| `homograph_reading_probe` | Identify a written word with multiple lexical readings in the supplied sentence. | Shaheen | `skills/shaheen/` | [source](shaheen/homograph_reading_probe.md) |
| `human_readable_list` | Render a sequence using an Oxford comma and conjunction; not grammatical parallelism repair. | Shaheen | `skills/shaheen/` | [source](shaheen/human_readable_list.py) |
| `humanize` | Render underscore-delimited field labels, removing a trailing _id; not prose simplification. | Shaheen | `skills/shaheen/` | [source](shaheen/humanize.py) |
| `idiom_literalizer` | Identify idioms in supplied prose and replace them with literal wording for readers unfamiliar with the idiom. | Shaheen | `skills/shaheen/` | [source](shaheen/idiom_literalizer.md) |
| `inclusive_disjunction_check` | Distinguish one permitted option, either or both, and explicitly exclusive options. | Shaheen | `skills/shaheen/` | [source](shaheen/inclusive_disjunction_check.md) |
| `levenshtein_distance` | Count minimum character insertions, deletions and substitutions between two short strings. **Levenshtein preference:** use [edit_distance](parwaaz/edit_distance.py) for bounded agent inputs: JSON a/b strings, each limited to 500 code points. Use [levenshtein_distance](shaheen/levenshtein_distance.py) for its direct two-string library/CLI interface. Both measure unit-cost code-point edits, not grapheme or semantic similarity. | Shaheen | `skills/shaheen/` | [source](shaheen/levenshtein_distance.py) |
| `match_rating_codex` | Build an alphabetic Match Rating phonetic code; distinct from Soundex and not semantic matching. | Shaheen | `skills/shaheen/` | [source](shaheen/match_rating_codex.py) |
| `modifier_attachment_probe` | Find a supplied phrase whose modifier can attach to more than one constituent. | Shaheen | `skills/shaheen/` | [source](shaheen/modifier_attachment_probe.md) |
| `negation_scope_audit` | Compare an original passage and its rewrite only for semantic scope. | Shaheen | `skills/shaheen/` | [source](shaheen/negation_scope_audit.md) |
| `ordinal_label` | Label an ASCII nonnegative integer with an English ordinal; invalid input returns empty. | Shaheen | `skills/shaheen/` | [source](shaheen/ordinal_label.py) |
| `parallel_list_repair` | Align grammatical form across a supplied prose list using the least edits. | Shaheen | `skills/shaheen/` | [source](shaheen/parallel_list_repair.md) |
| `plain_language_rewrite` | Rewrite supplied prose for a general reader without changing its meaning. | Shaheen | `skills/shaheen/` | [source](shaheen/plain_language_rewrite.md) |
| `presupposition_audit` | Inspect supplied wording for triggers such as again, still, stop, too, factive verbs and loaded questions. | Shaheen | `skills/shaheen/` | [source](shaheen/presupposition_audit.md) |
| `pronoun_reference_repair` | Inspect a passage for pronouns or demonstratives with multiple plausible referents. | Shaheen | `skills/shaheen/` | [source](shaheen/pronoun_reference_repair.md) |
| `punctuation_tokens` | Split punctuation and whitespace into a list of tokens. | Shaheen | `skills/shaheen/` | [source](shaheen/punctuation_tokens.py) |
| `quote_fidelity_guard` | Compare a proposed direct quotation against a supplied source passage. | Shaheen | `skills/shaheen/` | [source](shaheen/quote_fidelity_guard.md) |
| `reduplication_reading` | Analyze repeated words in their supplied language and sentence context before deleting repetition. | Shaheen | `skills/shaheen/` | [source](shaheen/reduplication_reading.md) |
| `register_shift` | Adapt supplied prose to a requested social register, such as neutral professional or friendly informal. | Shaheen | `skills/shaheen/` | [source](shaheen/register_shift.md) |
| `release_handoff` | Compare requested outputs with actual artifacts and report delivery status, locations, checks and outstanding work. | Shaheen | `skills/shaheen/` | [source](shaheen/release_handoff.md) |
| `reported_certainty_check` | For each claim, label the speaker, reporting verb, and hedge. | Shaheen | `skills/shaheen/` | [source](shaheen/reported_certainty_check.md) |
| `restrictive_relative_guard` | Identify whether a relative clause selects a subset or adds supplementary information about an already identified referent. | Shaheen | `skills/shaheen/` | [source](shaheen/restrictive_relative_guard.md) |
| `scalar_implicature_guard` | Separate literal content from conversational inference for scalar words such as some, often, warm and possible. | Shaheen | `skills/shaheen/` | [source](shaheen/scalar_implicature_guard.md) |
| `sentence_boundary_repair` | Repair accidental sentence joins and fragments without changing facts. | Shaheen | `skills/shaheen/` | [source](shaheen/sentence_boundary_repair.md) |
| `sequence_dependency_check` | Extract explicit prerequisites and order constraints. | Shaheen | `skills/shaheen/` | [source](shaheen/sequence_dependency_check.md) |
| `snake_to_pascal` | Convert underscore-delimited identifiers to Pascal case, retaining empty segments. | Shaheen | `skills/shaheen/` | [source](shaheen/snake_to_pascal.py) |
| `soundex` | Build a four-character Soundex phonetic key; English-oriented and not transliteration. | Shaheen | `skills/shaheen/` | [source](shaheen/soundex.py) |
| `speech_act_mapper` | Classify contextual requests, offers, promises, permissions, refusals and statements without executing them. | Shaheen | `skills/shaheen/` | [source](shaheen/speech_act_mapper.md) |
| `strip_ansi` | Remove complete ANSI escape sequences; not a terminal emulator or general sanitizer. **ANSI cleanup preference:** use [ansi_note_clean](kohinoor/ansi_note_clean.py) for agent JSON log-note workflows: validated string input capped at 200,000 characters and JSON output. Use [strip_ansi](shaheen/strip_ansi.py) for an imported function preserving str/bytes/bytearray types. Both preserve incomplete escapes; neither is a sanitizer. | Shaheen | `skills/shaheen/` | [source](shaheen/strip_ansi.py) |
| `tense_aspect_guard` | Audit event time, tense, aspect and completion status across source text and rewrites. | Shaheen | `skills/shaheen/` | [source](shaheen/tense_aspect_guard.md) |
| `text_slug` | Generate a lowercase Unicode slug with hyphens. | Shaheen | `skills/shaheen/` | [source](shaheen/text_slug.py) |
| `tone_risk_spotter` | Review a supplied workplace message for wording likely to sound accusatory, dismissive or coercive. | Shaheen | `skills/shaheen/` | [source](shaheen/tone_risk_spotter.md) |
| `unwrap_text` | Join hard-wrapped lines while retaining paragraph breaks; not sentence segmentation. | Shaheen | `skills/shaheen/` | [source](shaheen/unwrap_text.py) |
| `use_mention_distinction` | Distinguish a word being used to refer to something from a word being mentioned as a linguistic object. | Shaheen | `skills/shaheen/` | [source](shaheen/use_mention_distinction.md) |
| `vocative_comma_guard` | Distinguish direct address from a noun functioning as a verb object. | Shaheen | `skills/shaheen/` | [source](shaheen/vocative_comma_guard.md) |
| `word_boundary_preview` | Limit a preview to 32 characters, keeping whole words and adding an ellipsis. | Shaheen | `skills/shaheen/` | [source](shaheen/word_boundary_preview.py) |
| `workstream_splitter` | Group outputs into distinct workstreams with prerequisites, parallel-readiness and a merge owner. | Shaheen | `skills/shaheen/` | [source](shaheen/workstream_splitter.md) |

## Sitara

| Skill | One-line description | Member | Folder path | Source |
|---|---|---|---|---|
| `anamorphic_desqueeze` | Calculate display width for anamorphic footage from stored width and squeeze factor. | Sitara | `skills/sitara/` | [source](sitara/anamorphic_desqueeze.py) |
| `animation_hold_sheet` | Expand cel holds into inclusive zero-based frame ranges; no rendering. | Sitara | `skills/sitara/` | [source](sitara/animation_hold_sheet.py) |
| `ascii_render` | Render images to plain ASCII offline, dependency-free for P3 PPM. | Sitara | `skills/sitara/` | [source](sitara/ascii_render.py) |
| `book_spine_bulk` | Estimate a perfect-bound book block spine from page count and measured paper caliper. | Sitara | `skills/sitara/` | [source](sitara/book_spine_bulk.py) |
| `color_contrast` | Audit opaque sRGB text/background WCAG contrast (not a full accessibility audit). | Sitara | `skills/sitara/` | [source](sitara/color_contrast.py) |
| `contact_sheet` | Build a PNG grid of fitted thumbnails with filename labels in input order. | Sitara | `skills/sitara/` | [source](sitara/contact_sheet.py) |
| `cross_stitch_canvas` | Plan Aida fabric size from stitch counts, holes per inch and framing margin. | Sitara | `skills/sitara/` | [source](sitara/cross_stitch_canvas.py) |
| `cyanotype_coating` | Budget equal-part prepared cyanotype stock solutions for a supplied coating rate. | Sitara | `skills/sitara/` | [source](sitara/cyanotype_coating.py) |
| `duotone_lut` | Build an encoded-sRGB duotone lookup table; no image decoding or color-managed printing. | Sitara | `skills/sitara/` | [source](sitara/duotone_lut.py) |
| `exposure_bracket` | Plan manual photographic exposure times; no camera control. | Sitara | `skills/sitara/` | [source](sitara/exposure_bracket.py) |
| `focal_crop` | Calculate a bounded focal-point crop rectangle without resizing or opening images. | Sitara | `skills/sitara/` | [source](sitara/focal_crop.py) |
| `fold_panels` | Plan three-panel roll-fold widths and crease positions in mm, left to right with tuck panel first; not printer imposition. | Sitara | `skills/sitara/` | [source](sitara/fold_panels.py) |
| `halftone_cell` | Plan non-overlapping circular halftone dots on a square screen. | Sitara | `skills/sitara/` | [source](sitara/halftone_cell.py) |
| `image_border` | Add a solid border and write a PNG. | Sitara | `skills/sitara/` | [source](sitara/image_border.py) |
| `image_convert` | Convert to PNG, JPEG or WebP from the output extension; flatten JPEG transparency. | Sitara | `skills/sitara/` | [source](sitara/image_convert.py) |
| `image_diff` | Measure exact per-channel RGB differences between two flat image arrays and bound changed pixels. | Sitara | `skills/sitara/` | [source](sitara/image_diff.py) |
| `image_resize` | Fit an image inside width and height without stretching or upscaling. | Sitara | `skills/sitara/` | [source](sitara/image_resize.py) |
| `img_palette` | Dominant RGB colors, offline; no API or keys. | Sitara | `skills/sitara/` | [source](sitara/img_palette.py) |
| `lenticular_columns` | Plan the source-view index for each output column of a lenticular interlace. | Sitara | `skills/sitara/` | [source](sitara/lenticular_columns.py) |
| `macro_bellows` | Calculate ideal macro bellows exposure compensation from extension and focal length. | Sitara | `skills/sitara/` | [source](sitara/macro_bellows.py) |
| `mask_central_moments` | Describe mask mass, centroid and central moments through order two on each axis. | Sitara | `skills/sitara/` | [source](sitara/mask_central_moments.py) |
| `mat_window` | Center a rectangular art-mat window in millimetres; planning, not cutting. | Sitara | `skills/sitara/` | [source](sitara/mat_window.py) |
| `mosaic_tile_budget` | Count square mosaic tiles on a rectangular grid; edge tiles count whole, no cutting optimization. | Sitara | `skills/sitara/` | [source](sitara/mosaic_tile_budget.py) |
| `otsu_mask_threshold` | Choose a grayscale mask threshold by maximum between-class variance. | Sitara | `skills/sitara/` | [source](sitara/otsu_mask_threshold.py) |
| `oval_mount_area` | Estimate exposed elliptical artwork area and remaining rectangular mount area. | Sitara | `skills/sitara/` | [source](sitara/oval_mount_area.py) |
| `panorama_overlap` | Plan image count for a single-row panorama from angular field of view and overlap fraction. | Sitara | `skills/sitara/` | [source](sitara/panorama_overlap.py) |
| `paper_grain_fold` | Compare fold-line direction to grain direction, modulo 180 degrees. | Sitara | `skills/sitara/` | [source](sitara/paper_grain_fold.py) |
| `photo_enlarger_scale` | Calculate linear enlargement factor from original and projected widths in matching units. | Sitara | `skills/sitara/` | [source](sitara/photo_enlarger_scale.py) |
| `pinhole_camera` | Estimate rectilinear pinhole-camera field of view and subject projection. | Sitara | `skills/sitara/` | [source](sitara/pinhole_camera.py) |
| `pixel_runs` | Encode bounded flat pixel-index sequences as lossless value/count runs for pixel-art transport. | Sitara | `skills/sitara/` | [source](sitara/pixel_runs.py) |
| `polygon_simplify` | Simplify a vector path with iterative Douglas-Peucker segment distances. | Sitara | `skills/sitara/` | [source](sitara/polygon_simplify.py) |
| `polygon_subdivide` | Smooth an open vector path with one quadratic B-spline corner-cutting pass. | Sitara | `skills/sitara/` | [source](sitara/polygon_subdivide.py) |
| `print_bleed` | Plan print trim, bleed and safe rectangles in millimetres and raster canvas pixels. | Sitara | `skills/sitara/` | [source](sitara/print_bleed.py) |
| `print_registration_error` | Calculate registration offset magnitude from two measured axis offsets in matching units. | Sitara | `skills/sitara/` | [source](sitara/print_registration_error.py) |
| `quilling_spiral` | Estimate paper length in a tightly wound quilling coil by annular area. | Sitara | `skills/sitara/` | [source](sitara/quilling_spiral.py) |
| `quote_card` | Create an offline Unicode quote card as SVG (standard library only). | Sitara | `skills/sitara/` | [source](sitara/quote_card.py) |
| `radial_repeat` | Plan motif centers and tangent rotations around a circle; outputs coordinates only, never draws or reads images. | Sitara | `skills/sitara/` | [source](sitara/radial_repeat.py) |
| `raster_entropy` | Measure grayscale tonal diversity in bits (not a perceptual quality score). | Sitara | `skills/sitara/` | [source](sitara/raster_entropy.py) |
| `running_stitch_thread` | Estimate running-stitch thread allowance along a straight path in mm. | Sitara | `skills/sitara/` | [source](sitara/running_stitch_thread.py) |
| `screen_mesh_budget` | Estimate ink screen open-area fraction from mesh pitch and thread width. | Sitara | `skills/sitara/` | [source](sitara/screen_mesh_budget.py) |
| `sign_visual_angle` | Compute geometric letter-height visual angle from viewing distance; not a guarantee of readability, accessibility or sign-code compliance. | Sitara | `skills/sitara/` | [source](sitara/sign_visual_angle.py) |
| `slit_scan_duration` | Estimate slit-scan capture duration from columns and scan speed in columns per second. | Sitara | `skills/sitara/` | [source](sitara/slit_scan_duration.py) |
| `spot_ink_coverage` | Estimate mean coverage and equivalent fully covered area for one supplied spot-ink mask; no RGB separation, ink-volume or cost prediction. | Sitara | `skills/sitara/` | [source](sitara/spot_ink_coverage.py) |
| `sprite_css` | Generate CSS background positions for an existing uniformly spaced sprite atlas; no image composition. | Sitara | `skills/sitara/` | [source](sitara/sprite_css.py) |
| `string_art_chord` | Calculate a single string-art chord and minor central angle on an equally pinned circular board. | Sitara | `skills/sitara/` | [source](sitara/string_art_chord.py) |
| `summed_area_table` | Create an inclusive summed-area table for grayscale region statistics. | Sitara | `skills/sitara/` | [source](sitara/summed_area_table.py) |
| `svg_badge` | Make a standalone SVG badge with a label and hex colors. | Sitara | `skills/sitara/` | [source](sitara/svg_badge.py) |
| `type_scale` | Plan a bounded modular typography scale; no font measurement or text rendering. | Sitara | `skills/sitara/` | [source](sitara/type_scale.py) |
| `watermark_overlay` | Overlay a text watermark and write lossless PNG; zero opacity preserves RGBA pixels. | Sitara | `skills/sitara/` | [source](sitara/watermark_overlay.py) |
| `weaving_warp_length` | Budget warp length from finished length and a combined allowance in the same units. | Sitara | `skills/sitara/` | [source](sitara/weaving_warp_length.py) |
| `zoetrope_slits` | Plan equally spaced viewing slit centers and angular openings on a zoetrope drum. | Sitara | `skills/sitara/` | [source](sitara/zoetrope_slits.py) |

## Toofan

| Skill | One-line description | Member | Folder path | Source |
|---|---|---|---|---|
| `claim_citations` | Audit supplied claims for source URLs and supporting quotes. Does not judge whether the quote proves the claim. | Toofan | `skills/toofan/` | [source](toofan/claim_citations.py) |
| `constraint_matrix` | Pivot previously adjudicated option verdicts into a requirement-by-option matrix. | Toofan | `skills/toofan/` | [source](toofan/constraint_matrix.py) |
| `cookie_flags` | Inventory security attributes on saved Set-Cookie lines without exposing cookie values. | Toofan | `skills/toofan/` | [source](toofan/cookie_flags.py) |
| `csv_blank_cells` | Count blank CSV cells per record without echoing data. | Toofan | `skills/toofan/` | [source](toofan/csv_blank_cells.py) |
| `csv_dialect_probe` | Probe comma, tab, semicolon and pipe delimiters in saved tabular text and report only consistent candidate widths. | Toofan | `skills/toofan/` | [source](toofan/csv_dialect_probe.py) |
| `csv_formula_audit` | Report spreadsheet formula-like CSV cells without executing or rewriting them. Heuristic, not a sanitizer. | Toofan | `skills/toofan/` | [source](toofan/csv_formula_audit.py) |
| `csv_header_duplicates` | Find repeated nonempty normalized header names in the first CSV record; ignore data rows. | Toofan | `skills/toofan/` | [source](toofan/csv_header_duplicates.py) |
| `data_uri_metadata` | Report media type, base64 flag and decoded byte length from a supplied data URI, without returning payload. | Toofan | `skills/toofan/` | [source](toofan/data_uri_metadata.py) |
| `dotenv_key_audit` | Audit dotenv key names and duplicate lines; never emit values. | Toofan | `skills/toofan/` | [source](toofan/dotenv_key_audit.py) |
| `email_mime_inventory` | Inventory MIME tree media types from saved email text without headers, addresses, filenames or payloads. | Toofan | `skills/toofan/` | [source](toofan/email_mime_inventory.py) |
| `freshness_check` | Report ages in calendar days for event, publication and check dates relative to explicit as_of dates. | Toofan | `skills/toofan/` | [source](toofan/freshness_check.py) |
| `gitignore_rules` | Inventory rule kinds in saved gitignore text without touching the filesystem. | Toofan | `skills/toofan/` | [source](toofan/gitignore_rules.py) |
| `har_timings` | Summarize saved HAR entry timings without URLs or headers. | Toofan | `skills/toofan/` | [source](toofan/har_timings.py) |
| `html_form_fields` | Inventory saved HTML form-control structure without field values. | Toofan | `skills/toofan/` | [source](toofan/html_form_fields.py) |
| `html_heading_outline` | Inventory heading start tags and levels from saved HTML without returning heading text. | Toofan | `skills/toofan/` | [source](toofan/html_heading_outline.py) |
| `html_lang_inventory` | Count explicit HTML lang attributes in saved markup. | Toofan | `skills/toofan/` | [source](toofan/html_lang_inventory.py) |
| `html_metadata` | Extract title, meta fields and canonical hrefs from saved HTML source. No JavaScript rendering or URL resolution; not a completeness validator. | Toofan | `skills/toofan/` | [source](toofan/html_metadata.py) |
| `http_headers` | Parse a saved HTTP header block, retaining repeated fields; no request is made. | Toofan | `skills/toofan/` | [source](toofan/http_headers.py) |
| `http_status_counts` | Count saved HTTP response status lines. | Toofan | `skills/toofan/` | [source](toofan/http_status_counts.py) |
| `ini_sections` | Inventory INI sections and explicitly declared option names without values. | Toofan | `skills/toofan/` | [source](toofan/ini_sections.py) |
| `json_array_lengths` | Count nested JSON arrays by length without echoing values. | Toofan | `skills/toofan/` | [source](toofan/json_array_lengths.py) |
| `json_depth_profile` | Count JSON containers and scalar leaves and maximum nesting depth without emitting keys or values. | Toofan | `skills/toofan/` | [source](toofan/json_depth_profile.py) |
| `json_duplicate_keys` | Detect repeated object member names in saved JSON without returning values. | Toofan | `skills/toofan/` | [source](toofan/json_duplicate_keys.py) |
| `json_pointer` | Resolve an RFC 6901 plain JSON Pointer in a supplied JSON envelope. **JSON pointer preference:** use [json_pointer_read](kohinoor/json_pointer_read.py) when the selected JSON value is wanted directly; it validates escapes and canonical array indices. Use [json_pointer](toofan/json_pointer.py) when a {value: ...} output envelope is required. Both support the empty root pointer; neither performs fuzzy lookup. | Toofan | `skills/toofan/` | [source](toofan/json_pointer.py) |
| `jsonl_shape` | Profile top-level field presence and JSON types in saved JSONL objects; no inference or data mutation. | Toofan | `skills/toofan/` | [source](toofan/jsonl_shape.py) |
| `link_health` | Classify recorded HTTP status codes without sending requests. | Toofan | `skills/toofan/` | [source](toofan/link_health.py) |
| `log_level_counts` | Count the first recognizable severity token per nonblank saved log line without emitting messages. | Toofan | `skills/toofan/` | [source](toofan/log_level_counts.py) |
| `markdown_fences` | Inventory fenced code blocks and identify unclosed fences in saved Markdown. | Toofan | `skills/toofan/` | [source](toofan/markdown_fences.py) |
| `markdown_link_refs` | Count Markdown link-reference definitions by normalized label. | Toofan | `skills/toofan/` | [source](toofan/markdown_link_refs.py) |
| `pdf_form_boxes` | Audit PDF form label/entry rectangles from saved JSON (not a PDF parser). | Toofan | `skills/toofan/` | [source](toofan/pdf_form_boxes.py) |
| `percent_escape_audit` | Locate malformed percent-escape starts in saved URI or form-encoded text. | Toofan | `skills/toofan/` | [source](toofan/percent_escape_audit.py) |
| `robots_inventory` | Inventory saved robots.txt groups and sitemap directives. Not an access-decision engine: no wildcard matching or permission verdicts. | Toofan | `skills/toofan/` | [source](toofan/robots_inventory.py) |
| `sitemap_locations` | Extract HTTP(S) loc entries from a saved XML sitemap or sitemap index, preserving order. No crawling. | Toofan | `skills/toofan/` | [source](toofan/sitemap_locations.py) |
| `source_conflicts` | Group disagreements between cited values for the same field. Values should already share units. | Toofan | `skills/toofan/` | [source](toofan/source_conflicts.py) |
| `source_dedupe` | Group HTTP URLs by canonical URL. | Toofan | `skills/toofan/` | [source](toofan/source_dedupe.py) |
| `text_indent_profile` | Count nonblank lines by their leading spaces and tabs. | Toofan | `skills/toofan/` | [source](toofan/text_indent_profile.py) |
| `text_newline_audit` | Count CRLF, lone LF and lone CR line terminators in saved text and detect mixed line endings. | Toofan | `skills/toofan/` | [source](toofan/text_newline_audit.py) |
| `tsv_width_audit` | Audit saved TSV record widths against its first nonempty record. | Toofan | `skills/toofan/` | [source](toofan/tsv_width_audit.py) |
| `unicode_controls` | Locate invisible Unicode formatting and control codepoints, without echoing text. | Toofan | `skills/toofan/` | [source](toofan/unicode_controls.py) |
| `unified_diff_stats` | Count hunk markers, added, removed and context lines in a saved unified diff. | Toofan | `skills/toofan/` | [source](toofan/unified_diff_stats.py) |
| `url_query_keys` | Inventory decoded query-key occurrences in a supplied absolute HTTP(S) URL; never output values. | Toofan | `skills/toofan/` | [source](toofan/url_query_keys.py) |
| `web_evidence` | Turn saved web observations into a condition-by-condition comparison. | Toofan | `skills/toofan/` | [source](toofan/web_evidence.py) |
| `webvtt_cues` | Inventory timing ranges in saved WebVTT caption text without caption bodies. | Toofan | `skills/toofan/` | [source](toofan/webvtt_cues.py) |
| `xlsx_cached_errors` | Inspect XLSX cached error cells and count formulas without recalculation. | Toofan | `skills/toofan/` | [source](toofan/xlsx_cached_errors.py) |
| `xml_namespaces` | Inventory namespace declarations in a saved XML document. | Toofan | `skills/toofan/` | [source](toofan/xml_namespaces.py) |

## Vazir

| Skill | One-line description | Member | Folder path | Source |
|---|---|---|---|---|
| `vazir_knowledge` | Index and search local UTF-8 text offline, with line-level citations. | Toofan | `skills/vazir/knowledge/` | [source](vazir/knowledge/vazir_knowledge.py) |
| `vazir_language` | Offline Hindi, Urdu and Hinglish text analysis and ranked lexical search. | Shaheen | `skills/vazir/language/` | [source](vazir/language/vazir_language.py) |
| `vazir_memory` | Offline JSON memory for user preferences, conversations and task history. | Kohinoor | `skills/vazir/memory/` | [source](vazir/memory/vazir_memory.py) |
| `vazir_planner` | Build deterministic, offline execution plans without running tasks. | Parwaaz | `skills/vazir/planner/` | [source](vazir/planner/vazir_planner.py) |
| `vazir_vision` | Vazir Vision v2: offline OCR for a single scanned page or image. | Sitara | `skills/vazir/vision/` | [source](vazir/vision/vazir_vision.py) |
| `vazir_voice` | Offline, approximate Hindi/Hinglish/English phoneme tokens and audible WAV cues. **WAV trim preference:** use [wav_tools](bijli/wav_tools.py) for standalone PCM inspection and explicit frame-accurate start/end trimming, without loading the voice workflow. Use [vazir_voice](vazir/voice/vazir_voice.py) when trimming belongs with its suno/normalize/voice commands and bounded WAV reader (64 MiB, up to 8 channels). Both support integer PCM widths of 8/16/24/32 bits and refuse existing outputs; silence_cutter is threshold-based removal, not this explicit-range trim. | Bijli | `skills/vazir/voice/` | [source](vazir/voice/vazir_voice.py) |

## Vazir integration and examples (not additional skills)

| Artifact | Description | Member / ownership | Folder path | Source |
|---|---|---|---|---|
| `vazir.py` | Route explicitly selected local requests to the six Vazir modules. | Vazir integration; module ownership listed above | `skills/vazir/` | [source](vazir/vazir.py) |
| `language_demo.py` | Offline synthetic-fixture language demonstration. | Shaheen | `skills/vazir/examples/` | [source](vazir/examples/language_demo.py) |
| `memory_demo.py` | Offline synthetic-fixture memory demonstration using a disposable directory. | Kohinoor | `skills/vazir/examples/` | [source](vazir/examples/memory_demo.py) |
| `planner_demo.py` | Offline synthetic-fixture planner demonstration. | Parwaaz | `skills/vazir/examples/` | [source](vazir/examples/planner_demo.py) |

Vazir member assignments follow the route ownership published in [its README](vazir/README.md). The six member-folder sections use their enclosing folder as ownership. Names are file stems so similarly named skills in different member folders remain distinct.
