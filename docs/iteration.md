# Decide whether to keep a change

Copy the [experiment template](experiment-template.md) for each question.
People and agents can use the same record. Keep enough detail for someone
else to repeat the comparison without the original conversation.

## Freeze the comparison

1. Ask one question. What must improve, by how much, and under which conditions?
2. Identify the baseline revision, inputs, settings, and test procedure.
   Record the baseline result for each case, with units.
3. List the functions and limits every proposal must preserve. Set the
   rejection criteria before seeing results. If the question, inputs, or
   limits change, start a linked experiment and rerun the baseline.

## Compare independent proposals

Give each proposer the same frozen record. Collect predictions before
sharing proposals. Keep the unchanged baseline as an option. Consider
whether deleting a step or part could solve the problem.

For each proposal, name the function it changes and what takes over any
work it removes. Count what it adds and deletes, including parts, settings,
state, and failure modes. Count added tooling, assembly time, and discarded
material too. Describe how to restore the baseline and how to
verify the rollback. Flag any irreversible step.

## Test the claim

Start with the cheapest test that could rule out the proposal. State the
result that would disprove its prediction. Run the baseline and candidate
on the same cases. Save the command or procedure and the raw results.
If the candidate survives, run the relevant regression checks, including
cases that ruled out earlier proposals.

Report variation across runs and any missing cases. Separate observations
from estimates. A simulation can show how a model behaves. A claim about
physical fit, battery life, or field behavior needs measurements under
the stated conditions. Mark those claims unverified until that evidence
exists. An experiment record grants no permission for physical tests.

## Review and decide

Have a reviewer reproduce the deciding case and look for a failure hidden
by the aggregate. Record objections and how the evidence resolves them.
If no independent review occurred, say so.

- Reject a proposal that violates any frozen limit, even if the total improves.
- Keep the baseline if the gain falls short or the added complexity outweighs it.
- If uncertainty could change the decision, leave it open and name the next test.
- Adopt a candidate only within the scope the evidence supports.

Keep rejected proposals with their failing inputs and reasons. Link each
revision to its predecessor and explain what changed. Carry the failing
case forward so the next comparison tests it again.

## Worked example of lowering an activity threshold

Can lowering the threshold from 6 to 3 get at least one more case right
while keeping every correct case? The [example](../examples/iteration/example.py)
uses five invented scores and labels. A score at or above the threshold
counts as active. Changing one setting adds no parts, state, or steps.
It should catch slower movement, but it could also count a jostle as activity.

Run these commands from the repository root with Python 3.12 or newer. Only the
standard library is needed.

```sh
python3 -I examples/iteration/example.py
python3 -I -m unittest discover -s examples/iteration
```

| Case | Score | Expected | Control (6) | Candidate (3) |
| --- | ---: | --- | --- | --- |
| still | 0 | inactive | pass | pass |
| brief_jostle | 3 | inactive | pass | fail |
| slow_walk | 4 | active | fail | pass |
| steady_walk | 5 | active | fail | pass |
| run | 8 | active | pass | pass |

The total rises from 3/5 to 4/5. Check the boundary first. A score of 3
meets the new threshold exactly, so `brief_jostle` now counts as active.
That single regression decides the result. The program prints `REJECT`
and exits successfully because the comparison ran to completion.

Keep 6 as the control. To verify rollback, rerun it and match the control
column. Retain the jostle case for the next proposal. The
[tests](../examples/iteration/test_example.py) also try 4, which passes
all five cases. These invented cases tell us nothing about accuracy on
real animals.
