export function aggregateLocal(events) {
  events = events ?? [];
  const result = { calls: 0, completed: 0, failed: 0, running: 0 };
  const outcomes = { accepted: 0, revised: 0, rejected: 0 };
  let inputTokens = 0;
  let outputTokens = 0;
  let totalTokens = 0;
  let measuredCalls = 0;
  let completedElapsedSum = 0;
  let completedCountForAvg = 0;

  const isSetupEvaluation = (e) => e.source === 'setup evaluation';
  const isValidTokenCount = (val) => typeof val === 'number' && Number.isFinite(val) && val >= 0;
  const isValidElapsed = (val) => typeof val === 'number' && Number.isFinite(val) && val >= 0;

  for (const event of events) {
    if (!event || isSetupEvaluation(event)) continue;

    result.calls++;

    // Status counts
    if (event.status === 'completed') {
      result.completed++;
      if (isValidElapsed(event.elapsed)) {
        completedElapsedSum += event.elapsed;
        completedCountForAvg++;
      }
    } else if (event.status === 'failed') {
      result.failed++;
    } else if (event.status === 'running') {
      result.running++;
    }

    // Outcome counts (only if status is not 'failed' for rejected/revised? Prompt implies outcome counts generally)
    // Clarification: "failed" is a status. Outcomes are separate. We count outcomes regardless of status unless specified otherwise.
    // Prompt says: "failed (status only)". So 'failed' status goes to result.failed.
    // Outcomes: accepted, revised, rejected.
    if (event.outcome === 'accepted') outcomes.accepted++;
    else if (event.outcome === 'revised') outcomes.revised++;
    else if (event.outcome === 'rejected') outcomes.rejected++;

    // Token counts
    const i = event.input;
    const o = event.output;
    const t = event.total;

    if (isValidTokenCount(i)) inputTokens += i;
    if (isValidTokenCount(o)) outputTokens += o;
    if (isValidTokenCount(t)) totalTokens += t;

    // Measured calls: all three token fields are finite nonnegative
    if (isValidTokenCount(i) && isValidTokenCount(o) && isValidTokenCount(t)) {
      measuredCalls++;
    }
  }

  const averageSeconds = completedCountForAvg > 0 ? completedElapsedSum / completedCountForAvg : null;

  return {
    calls: result.calls,
    completed: result.completed,
    failed: result.failed,
    running: result.running,
    accepted: outcomes.accepted,
    revised: outcomes.revised,
    rejected: outcomes.rejected,
    inputTokens,
    outputTokens,
    totalTokens,
    measuredCalls,
    averageSeconds
  };
}
