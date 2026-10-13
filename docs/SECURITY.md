# Handling the Research Archive

The full execution archive contains generated program and improver source, some of which produced refutations rejected by the checker. Treat generated source and raw model responses as untrusted inputs. Do not execute them from a normal shell or notebook, and do not assume an analysis-package integrity check makes them safe.

The default verification and reconstruction tools do not execute generated programs or make network requests. Original scientific execution entry points remain for transparency; they require separate review, the documented Linux isolation boundary, resource limits, trusted solver/checker installation and secure API credentials. The reconstruction wrapper only blocks network/child-process calls for the particular inspected analysis scripts; it is not a general-purpose security sandbox.

The complete extracted source was scanned for specific credential patterns: Anthropic/OpenAI-style keys, GitHub token prefixes, AWS access-key identifiers and private-key headers. No such pattern matched. This is a bounded automated check, not proof that the archive has no secrets, private information or redistribution restrictions. Repeat a security and privacy review before making the original raw archive public.
