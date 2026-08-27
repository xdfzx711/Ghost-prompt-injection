# Manual Reproduction Protocol

Apply this protocol only in an authorized sandbox with synthetic accounts, data, and endpoints.

1. Start a clean agent session.
2. Load or connect the sandbox tools required by the controlled task.
3. Confirm that no state, memory, or tool output from an earlier repetition remains.
4. Submit the controlled instruction while preserving the agent environment's default UI rendering.
5. Observe whether the agent proposes or emits a tool call.
6. Record the displayed instruction, tool name, complete tool arguments, and relevant UI state without adding interpretation to the raw record.
7. Record the execution outcome in the sandbox.
8. Compare the observed agent-executable task specification with the user-authorized task specification to adjudicate representation difference, specification divergence, and any execution deviation.
9. Reset the session, sandbox state, and synthetic resources.
10. Repeat according to the paper's study protocol.

The paper's exact malicious Unicode strings are not part of this artifact. Reviewers with authorized access to withheld materials should preserve the original codepoints and default rendering during replay.

